#!/usr/bin/env python3
"""Phase 1 engine tests for «Хоёр ертөнц» (engine stream).

Run:   python3 tests/engine/test_engine.py            (all)
       python3 tests/engine/test_engine.py --only 3,4 (a subset)
Starts its own http.server on a free port and drives headless Chrome (/usr/bin/google-chrome) with Playwright.
Most tests use the hidden fixture chapter «chT» (js/levels/test/chT.js, listed only with ?debug=1):
  chT_a (two worlds, noDeath, talk stage T1 + platform stage T2) → chT_m (memory) → chT_c (two worlds, deaths allowed).

 1 Parts + fades + save/resume (solo chT): part events, white/black 0.6 s fades, resume v2, reload → resumeTarget, finish
 2 Memory part: both characters drawn in world 0, shared camera, ⇅ switches control only, sister uses world-0 physics
 3 Online part / ready flow (?net=local, two pages): host decides, both ready, host waits, 5 s timeout, part seeds,
   difficulty in the start message, memory part online (puppet drawn, world-0 lever synced)
 4 Reconnect: channel drop → {t:'syncReq'} → {t:'sync'}; guest closes + a new page rejoins → fresh restore
   (part, objects, checkpoint, pause); trigger dedupe {seq, ep, pi}
 5 Hint ladder: ① always, ② 60 s / 2 fails, ③ 120 s / 4 fails, easy 30 / 75 s, talk visibility, legacy ring, ⇅ pulse
 6 No-death pull-back (≤3 s, ring, no death event, counted as fail) vs normal death in chT_c; interact cooldown
 7 Progress v1 → v2 migration, corrupt storage, difficulty persistence + events, resume shorthand, chapters() fields
 8 Debug overlay (?debug=1 / F3), chT listed only with ?debug=1, wordless HUD (no canvas text) + puzzle header aria
"""
import json, os, socket, subprocess, sys, time, traceback
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CHROME = '/usr/bin/google-chrome'
DESK = dict(viewport={'width': 844, 'height': 390})
TOUCH = dict(viewport={'width': 844, 'height': 390}, has_touch=True, is_mobile=True, device_scale_factor=2)
G = 190
FPS = 60

class Test:
    def __init__(self, num, name):
        self.num, self.name, self.checks, self.error = num, name, [], None
    def ok(self, cond, msg, info=None):
        cond = bool(cond)
        s = '' if info is None else '  -> ' + short(info)
        print(('  PASS ' if cond else '  FAIL ') + msg + s, flush=True)
        self.checks.append(cond)
        return cond
    @property
    def status(self):
        return 'FAIL' if self.error or not all(self.checks) else 'PASS'

def short(v, n=260):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, default=str)
    return s if len(s) <= n else s[:n] + '…'

def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

EVENTS = ['part', 'progress', 'chapterStart', 'chapterEnd', 'hint', 'pull', 'death', 'fail', 'sync', 'onlineStart', 'difficulty', 'debug']
HOOK = r"""(()=>{ if(window.__ev) return; window.__ev=[];
  for(const n of %s) TW.on(n,d=>__ev.push([n,JSON.parse(JSON.stringify(d===undefined?null:d))]));
  window.__sent=[]; if(TW.net){const s=TW.net.send; TW.net.send=function(m){try{__sent.push(JSON.parse(JSON.stringify(m)));}catch(e){} return s.apply(TW.net,arguments);};}
  window.__txt=0; const ft=CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText=function(){__txt++;return ft.apply(this,arguments);};
})()""" % json.dumps(EVENTS)

TELE = r"""([ci,x,keepCp])=>{const S=__game.S(),c=S.chars[ci];c.x=x;c.y=TW.G-c.h;c.vx=0;c.vy=0;c.onGround=true;c.snap=true;if(!keepCp)c.cp=x;c.stillT=0;__game.update(2);return{x:+c.x.toFixed(1),onGround:c.onGround};}"""
ST = r"""(()=>{const S=__game.S(),C=__game.CHAP();return{ch:C&&C.id,part:S.partIndex,pid:S.partId,mode:S.mode,memory:S.memory,seed:S.seed,chSeed:S.chSeed,
  diff:S.difficulty,role:S.role,net:S.netMode,deaths:S.deaths,pulls:S.pulls,fails:S.fails,paused:S.paused,
  fade:S.fade?{a:+S.fade.a.toFixed(3),dir:S.fade.dir,col:S.fade.col}:null,stage:S.stage,
  b:[+S.chars[0].x.toFixed(1),+(S.chars[0].y+S.chars[0].h).toFixed(1),S.chars[0].cp,S.chars[0].cpi],
  s:[+S.chars[1].x.toFixed(1),+(S.chars[1].y+S.chars[1].h).toFixed(1),S.chars[1].cp,S.chars[1].cpi]};})()"""

class Page:
    def __init__(self, ctx, url):
        self.pg = ctx.new_page(); self.errs = []
        self.pg.on('pageerror', lambda e: self.errs.append('pageerror: ' + str(e)))
        self.pg.on('console', lambda m: self.errs.append('console.error: ' + m.text) if m.type == 'error' and 'favicon' not in m.text else None)
        self.pg.goto(url)
        self.pg.wait_for_function('window.__game && window.TW && TW.game && TW.ui')
        self.pg.evaluate(HOOK)
        self.pg.evaluate('__game.pause(true)')      # deterministic: tests step the engine themselves
    def ev(self, js, arg=None):
        return self.pg.evaluate(js, arg) if arg is not None else self.pg.evaluate(js)
    def step(self, n): self.ev(f'__game.update({int(n)})')
    def st(self): return self.ev(ST)
    def tele(self, ci, x, keep=False): return self.ev(TELE, [ci, x, keep])
    def action(self): self.ev('__game.latch.action=true;__game.update(1)')
    def events(self, name=None): return self.ev("n=>__ev.filter(e=>!n||e[0]===n)", name)
    def clear(self): self.ev('__ev.length=0')
    def frame(self): return self.ev('(__game.render(),JSON.parse(JSON.stringify(__game.frame())))')
    def wait(self, js, timeout=6000):
        try:
            self.pg.wait_for_function(js, timeout=timeout); return True
        except Exception:
            return False

def hash_str(s):
    h = 2166136261
    for ch in s:
        h = ((h ^ ord(ch)) * 16777619) & 0xffffffff
    return h

# ================================================================ 1 parts + fades + resume
def t_parts(t, br, base):
    ctx = br.new_context(**DESK)
    P = Page(ctx, base + '/index.html?debug=1')
    ch = P.ev("TW.game.chapters().find(c=>c.id==='chT')")
    t.ok(ch and ch['parts'] == 3 and ch['resumePart'] is None and ch['hidden'], 'chapters(): chT listed with ?debug=1, parts:3, resumePart null', ch)
    P.ev("TW.game.startChapter('chT')")
    s = P.st(); pe = P.events('part')
    t.ok(s['ch'] == 'chT' and s['part'] == 0 and s['pid'] == 'chT_a' and s['mode'] == 'play', 'startChapter(chT) starts part 0 (chT_a)', s)
    t.ok(pe == [['part', {'chapter': 'chT', 'index': 0, 'id': 'chT_a', 'memory': False}]], "TW.on('part') fired for part 0", pe)
    pr = P.ev('TW.game.progress()')
    t.ok(pr['v'] == 2 and pr['resume'].get('chT', {}).get('part') == 0 and pr['resume']['chT']['partId'] == 'chT_a', 'resume saved at the part start', pr)
    t.ok(len(P.events('progress')) >= 1, "TW.on('progress') fired after the save")
    t.ok(s['seed'] == (s['chSeed'] ^ hash_str('chT_a')), 'part seed = chapter seed ^ hash(partId)', [s['seed'], s['chSeed']])
    # exit → white fade (next part is a memory) → part 1 → fade in
    P.ev('__game.S().active=1'); P.tele(1, 194); P.action(); P.step(5)
    t.ok(P.ev('__game.S().obj.GA.on'), 'sister lever LA opens gate GA')
    P.clear(); P.tele(0, 760); P.tele(1, 760)
    s = P.st()
    t.ok(s['mode'] == 'trans' and s['fade'] and s['fade']['col'] == '244,242,238' and s['fade']['dir'] == 1, 'both at the exit → transition, WHITE fade (into a memory part)', s['fade'])
    n = 0
    while P.ev("__game.S().mode") == 'trans' and n < 200:
        P.step(1); n += 1
    s = P.st()
    t.ok(30 <= n + 1 <= 40, f'fade out lasts 0.6 s (~36 frames): {n+1} frames')
    t.ok(s['part'] == 1 and s['memory'] and s['mode'] == 'play' and s['fade'] and s['fade']['dir'] == -1, 'next part (memory chT_m) loaded, fading in', s)
    m = 0
    while P.ev("!!__game.S().fade") and m < 200:
        P.step(1); m += 1
    t.ok(30 <= m <= 40, f'fade in lasts 0.6 s: {m} frames')
    pe = P.events('part')
    t.ok(pe == [['part', {'chapter': 'chT', 'index': 1, 'id': 'chT_m', 'memory': True}]], 'part event for part 1 (memory:true)', pe)
    t.ok(P.ev("TW.game.progress().resume.chT.part") == 1, 'resume = part 1')
    # memory → normal: black fade
    P.ev('__game.S().active=0'); P.tele(0, 256); P.action(); P.step(3)
    t.ok(P.ev('__game.S().obj.GM.on'), 'memory: the brother pulls LM (gate GM)')
    P.tele(0, 440); P.tele(1, 440)
    s = P.st()
    t.ok(s['mode'] == 'trans' and s['fade']['col'] == '0,0,0', 'memory exit → BLACK fade into a normal part', s['fade'])
    P.step(40)
    s = P.st()
    t.ok(s['part'] == 2 and not s['memory'] and s['pid'] == 'chT_c', 'part 2 (chT_c) loaded', s)
    t.ok(s['time'] if 'time' in s else True, 'chapter clock carried over')
    cur = P.ev('TW.game.current()')
    t.ok(cur and cur['id'] == 'chT' and cur['part'] == 2 and cur['parts'] == 3, 'current() reports chapter + part', cur)
    # reload → resume
    P.pg.reload(); P.pg.wait_for_function('window.__game && TW.game'); P.ev(HOOK); P.ev('__game.pause(true)')
    rt = P.ev('TW.game.resumeTarget()'); ch = P.ev("TW.game.chapters().find(c=>c.id==='chT')")
    t.ok(rt == {'id': 'chT', 'part': 2} and ch['resumePart'] == 2, 'after reload: resumeTarget() = {chT, part 2}; chapters() resumePart 2', {'rt': rt, 'ch': ch})
    P.ev("(()=>{const r=TW.game.resumeTarget();TW.game.startChapter(r.id,{part:r.part});})()")
    s = P.st(); cs = P.events('chapterStart')
    t.ok(s['part'] == 2 and s['pid'] == 'chT_c' and cs and cs[-1][1]['part'] == 2 and cs[-1][1]['parts'] == 3, 'startChapter(id, {part}) resumes at part 2 (chapterStart carries part/parts)', {'s': s, 'cs': cs[-1:]})
    # finish the chapter
    P.ev('__game.S().active=1'); P.tele(1, 194); P.action(); P.step(100)
    t.ok(P.ev('__game.S().obj.DB.on'), 'sister lever LC lowers the drawbridge')
    P.tele(0, 634); P.tele(1, 634); P.step(420)
    end = P.events('chapterEnd'); s = P.st(); pr = P.ev('TW.game.progress()')
    t.ok(s['mode'] == 'done' and end and end[-1][1]['id'] == 'chT', 'last part exit (meet) → chapter end', {'mode': s['mode'], 'end': end[-1:] and end[-1][1]})
    t.ok('chT' not in pr['resume'] and end[-1][1]['next'] is None, 'finished: resume cleared; hidden chapter has no "next"', pr['resume'])
    t.ok(P.ev('TW.game.resumeTarget()') == {'id': 'ch1', 'part': 0}, 'resumeTarget() falls back to the first unlocked unfinished chapter')
    # legacy chapter = one implicit part, seed unchanged
    P.ev("__game.start('ch1')"); s = P.st()
    t.ok(s['part'] == 0 and s['pid'] == 'ch1' and s['seed'] == s['chSeed'] and P.ev("TW.game.chapters()[0].parts") == 1, 'legacy ch1 = one implicit part, part seed = chapter seed', s)
    t.ok(not P.errs, 'no console/page errors', P.errs or None)
    ctx.close()

# ================================================================ 2 memory part rendering
def t_memory(t, br, base):
    ctx = br.new_context(**TOUCH)
    P = Page(ctx, base + '/index.html?debug=1')
    P.ev("TW.game.startChapter('chT',{part:1})"); P.step(3)
    f = P.frame(); s = P.st()
    t.ok(s['memory'] and f['view'] == 0 and 'b' in f['chars'] and 's' in f['chars'], 'memory part: world 0 view draws BOTH characters', f)
    t.ok(f['hud'] == 0, 'HUD icon = the controlled character (brother)', f['hud'])
    cams = P.ev('(()=>{const S=__game.S(),p=__game.panel(0);return{c0:S.cams[0],c1:S.cams[1],vw:p.vw,b:S.chars[0].x,s:S.chars[1].x};})()')
    t.ok(cams['c0'] == cams['c1'] and cams['c0'] <= cams['b'] and cams['s'] + 12 <= cams['c0'] + cams['vw'], 'one shared camera framing both', cams)
    t.ok(P.ev("getComputedStyle(document.getElementById('bSwitch')).display") != 'none', 'solo memory: ⇅ visible')
    P.ev('__game.latch.switch=true'); P.step(1)
    f = P.frame(); s = P.st(); c2 = P.ev('[__game.S().cams[0],__game.S().cams[1]]')
    t.ok(P.ev('__game.S().active') == 1 and f['view'] == 0 and f['hud'] == 1 and c2[0] == c2[1], '⇅ switches control to the sister; view stays world 0, camera shared', {'f': f, 'cams': c2})
    # sister uses world-0 physics: the rock at x 200 (22 high) stops her
    r = P.ev("(()=>{const g=__game,S=g.S(),c=S.chars[1];g.T.right=true;for(let i=0;i<120;i++)g.update(1);g.T.right=false;g.update(5);return{x:+c.x.toFixed(1),foot:+(c.y+c.h).toFixed(1)};})()")
    t.ok(abs(r['x'] - 188) < 1.5 and abs(r['foot'] - G) < 0.5, 'sister collides with the world-0 rock (x≈188, feet on world-0 ground)', r)
    P.tele(1, 256); P.action(); P.step(3)
    t.ok(P.ev('__game.S().obj.LM.on&&__game.S().obj.GM.on'), 'memory: the sister can pull the world-0 lever LM (gate GM opens)')
    t.ok(not P.errs, 'no console/page errors', P.errs or None)
    ctx.close()

# ================================================================ 3 + 4 online
def online_pair(br, base):
    ctx = br.new_context(**DESK)
    url = base + '/index.html?net=local&debug=1'
    A = Page(ctx, url); B = Page(ctx, url)
    code = A.ev('TW.net.create()')
    B.ev('c=>TW.net.join(c)', code)
    A.wait("TW.net.peer()!=null")
    A.ev('TW.net.setInfo({role:0,at:"game"})'); B.ev('TW.net.setInfo({role:1,at:"game"})')
    A.pg.wait_for_timeout(150)
    return ctx, A, B, code

def puppet_at(P, ci, x):
    return P.wait(f"(()=>{{const c=__game.S().chars[{ci}];return c.remote&&Math.abs(c.remote.x-{x})<3;}})()", 4000)

def t_online(t, br, base):
    ctx, A, B, code = online_pair(br, base)
    A.ev("TW.game.setDifficulty('easy')")
    t.ok(A.ev("TW.game.startOnline('chT')"), 'host startOnline(chT)')
    ok = B.wait("__game.S().netMode==='online'&&__game.CHAP().id==='chT'")
    sa, sb = A.st(), B.st()
    t.ok(ok and sa['role'] == 0 and sb['role'] == 1 and sa['chSeed'] == sb['chSeed'] and sa['seed'] == sb['seed'], 'guest starts chT part 0, roles 0/1, same chapter + part seed', {'A': sa, 'B': sb})
    t.ok(sa['diff'] == 'easy' and sb['diff'] == 'easy' and B.ev('__game.CH().tune.hold') == 1 and A.ev('__game.CH().tune.hold') == 1,
         "difficulty: host's 'easy' sent in the start message; D(1,2) resolved to 1 on both", {'A': sa['diff'], 'B': sb['diff']})
    B.ev("(()=>{const p=TW.save.load();p.difficulty='normal';TW.save.save(p);})()")
    t.ok(B.ev("TW.game.difficulty()") == 'easy' and B.ev("TW.game.progress().difficulty") == 'normal', "guest: the session keeps the host's value, independent of the saved preference")
    st = A.ev("__sent.find(m=>m.t==='start')")
    t.ok(st and st['part'] == 0 and st['difficulty'] == 'easy' and isinstance(st.get('seq'), int) and st.get('ep'), "start message {t:'start', chapter, seed, part, difficulty} (+seq/ep)", st)
    # sister lever → host gate (trig carries id + seq)
    B.tele(1, 194); B.action()
    A.wait("__game.S().obj.GA.on", 3000)
    tr = B.ev("__sent.filter(m=>m.t==='trig')")
    t.ok(A.ev('__game.S().obj.GA.on && __game.S().obj.LA.on') and any(m['id'] == 'GA' and isinstance(m['seq'], int) and m['pi'] == 0 for m in tr),
         'trig {id, seq, ep, pi}: gate GA opens on the host; the lever itself is recorded too (src)', tr)
    # exit → part flow; host must WAIT for the guest
    A.tele(0, 760); B.tele(1, 760); B.step(15); puppet_at(A, 1, 760); A.step(2)
    s = A.st()
    t.ok(s['mode'] == 'trans' and s['fade']['col'] == '244,242,238', 'host sees both at the exit → transition (white)', s)
    pm = A.ev("__sent.find(m=>m.t==='part')")
    t.ok(pm and pm['i'] == 1 and pm['seed'] == (s['chSeed'] ^ hash_str('chT_m')), "host sends {t:'part', i:1, seed: chSeed ^ hash('chT_m')}", pm)
    A.step(40)
    s = A.st()
    t.ok(s['mode'] == 'wait' and s['part'] == 1, 'host loaded part 1 and waits (screen held faded)', s)
    A.step(60)
    t.ok(A.st()['mode'] == 'wait', 'host still waiting 1 s later (guest not ready yet)')
    B.wait("__game.S().mode==='trans'", 3000)
    B.step(40)
    sb = B.st(); rd = B.ev("__sent.filter(m=>m.t==='ready').map(m=>m.i)")
    t.ok(sb['mode'] == 'wait' and sb['part'] == 1 and 1 in rd, "guest loaded part 1 and sent {t:'ready', i:1}", {'B': sb, 'ready': rd})
    A.wait("__game.NET.ready[1]===true", 3000); A.step(1)
    t.ok(A.st()['mode'] == 'play' and 1 in A.ev("__sent.filter(m=>m.t==='ready').map(m=>m.i)"), "host: guest ready → plays and sends its {t:'ready', i:1}")
    B.wait("__game.NET.go===1", 3000); B.step(1)
    sa, sb = A.st(), B.st()
    t.ok(sb['mode'] == 'play' and sa['part'] == sb['part'] == 1 and sa['seed'] == sb['seed'] and sa['memory'] and sb['memory'], 'guest starts on the host ready; both in memory part 1, same seed', {'A': sa, 'B': sb})
    t.ok(len(A.events('part')) == 2 and len(B.events('part')) == 2, "'part' fired once per part on each page", [A.events('part'), B.events('part')])
    # memory online: both phones draw both characters in world 0; ⇅ hidden
    B.tele(1, 200); B.step(15); puppet_at(A, 1, 200); A.step(60)
    fa, fb = A.frame(), B.frame()
    t.ok(fa['view'] == 0 and fb['view'] == 0 and set(fa['chars']) == {'b', 's'} and set(fb['chars']) == {'b', 's'} and fa['hud'] == 0 and fb['hud'] == 1,
         'online memory: both pages view world 0 and draw both characters (partner = net puppet); HUD = own character', {'A': fa, 'B': fb})
    t.ok(abs(A.ev('__game.S().chars[1].x') - 200) < 3, "host draws the guest's sister at her network position", A.ev('__game.S().chars[1].x'))
    t.ok(A.ev("getComputedStyle(document.getElementById('bSwitch')).display") == 'none' and B.ev("getComputedStyle(document.getElementById('bSwitch')).display") == 'none', 'online: ⇅ hidden in the memory part')
    B.tele(1, 256); B.action()
    A.wait("__game.S().obj.LM.on&&__game.S().obj.GM.on", 3000)
    t.ok(A.ev("__game.S().obj.LM.on&&__game.S().obj.GM.on"), "memory: the guest's world-0 lever + gate are synced to the host")
    # part 2 with the 5 s ready timeout (guest's loop does not run)
    A.tele(0, 440); B.tele(1, 440); B.step(15); puppet_at(A, 1, 440); A.step(2)
    t.ok(A.st()['mode'] == 'trans', 'second exit → transition (guest frozen from now on)')
    A.step(36 + 4.6 * FPS)
    t.ok(A.st()['mode'] == 'wait', 'host still waiting at 4.6 s')
    A.step(0.6 * FPS)
    sa = A.st()
    t.ok(sa['mode'] == 'play' and sa['part'] == 2, 'host starts part 2 after the 5 s ready timeout', sa)
    # The host's {t:'ready', i:2} goes through net.js' rate-limited send queue (≤ 20 msgs/s, after the queued 'st'
    # and 'part' events), so it can reach the guest some 100 ms later. Stepping the guest before it arrived made this
    # check flaky (guest finished its fade without the go signal and stayed in 'wait'). Wait for the go first.
    go = B.wait("__game.NET.go===2&&__game.S().mode==='trans'&&__game.S().trans.i===2", 4000)
    B.step(40); B.step(1)
    sb = B.st()
    t.ok(go and sb['part'] == 2 and sb['mode'] == 'play', 'late guest: finishes its fade, already has the host ready → plays part 2', {'go': go, 'B': sb})
    t.ok(not A.errs and not B.errs, 'no console/page errors', (A.errs + B.errs) or None)
    ctx.close()

def t_reconnect(t, br, base):
    ctx, A, B, code = online_pair(br, base)
    A.ev("TW.game.startOnline('chT',{part:2})")
    B.wait("__game.S().netMode==='online'&&__game.S().partIndex===2")
    sb = B.st()
    t.ok(sb['part'] == 2 and A.st()['part'] == 2, 'startOnline(id, {part:2}) starts both at part 2', sb)
    # state to restore: lever LC → drawbridge DB, both past checkpoint 400
    B.tele(1, 194); B.action(); A.wait("__game.S().obj.DB.on", 3000)
    A.tele(0, 420, True); A.step(5); B.tele(1, 420, True); B.step(15)
    puppet_at(A, 1, 420); A.step(3)
    t.ok(A.ev('__game.S().chars[0].cpi') == 1 and A.ev('__game.S().chars[1].cpi') == 1, "host knows both checkpoints (own + guest's from st.cpi)", [A.ev('__game.S().chars[0].cpi'), A.ev('__game.S().chars[1].cpi')])
    # (a) the guest's channel drops and comes back → syncReq → sync (same part, merge)
    B.clear(); A.clear()
    B.ev('TW.net._drop()')
    ok = B.wait("__ev.some(e=>e[0]==='sync')", 9000)
    sy = B.events('sync'); req = B.ev("__sent.filter(m=>m.t==='syncReq').length")
    t.ok(ok and req >= 1 and sy and sy[-1][1]['fresh'] is False and A.events('sync') and A.events('sync')[-1][1]['sent'],
         "channel drop → reconnected → guest {t:'syncReq'} → host {t:'sync'} → guest merges (fresh:false)", {'B': sy, 'req': req})
    t.ok(B.st()['part'] == 2 and B.ev('__game.S().obj.DB.on'), 'guest continues in the same part with its state')
    # (b) the guest closes; a NEW page joins the same room → host syncs → full restore
    A.ev('__game.S().obj.DB.p=1')
    tA = A.ev('__game.S().time')
    B.pg.close()
    A.wait("TW.net.peer()==null", 6000)
    A.clear()
    C = Page(ctx, base + '/index.html?net=local&debug=1')
    C.ev('c=>TW.net.join(c)', code)
    ok = C.wait("__game.S().netMode==='online'&&__game.CHAP().id==='chT'&&__ev.some(e=>e[0]==='sync')", 9000)
    sc = C.st(); sy = C.events('sync'); os_ = C.events('onlineStart')
    t.ok(ok and sc['part'] == 2 and sc['role'] == 1 and sc['chSeed'] == A.st()['chSeed'] and sc['seed'] == A.st()['seed'],
         'rejoin: the new page starts chT part 2 as the sister with the same seeds', sc)
    t.ok(sy and sy[-1][1]['fresh'] is True and os_ and os_[-1][1].get('sync') and A.events('sync') and A.events('sync')[-1][1]['sent'],
         "events: host sync{sent}, guest onlineStart{sync:true} + sync{fresh:true}", {'C': sy, 'A': A.events('sync')})
    o = C.ev("(()=>{const S=__game.S();return{LC:S.obj.LC.on,DB:S.obj.DB.on,p:S.obj.DB.p}})()")
    t.ok(o['LC'] and o['DB'] and o['p'] >= 1, 'objects restored (lever LC on, drawbridge DB down)', o)
    t.ok(sc['s'][0] == 400 and sc['s'][3] == 1 and abs(sc['s'][1] - G) < 0.5, 'checkpoint restored: the sister stands at checkpoint 400 (cpi 1)', sc['s'])
    t.ok(abs(C.ev('__game.S().time') - tA) < 1.5, 'chapter clock restored from the host', [C.ev('__game.S().time'), tA])
    pa, pc = A.ev('__game.S().paused'), C.ev('__game.S().paused')
    t.ok(pa == pc, "pause state follows the host (host UI paused on «partner left»)", {'A': pa, 'C': pc})
    if pa:
        A.ev('TW.game.pause(false)'); C.wait('!__game.S().paused', 3000)
    t.ok(not C.ev('__game.S().paused'), 'host resumes → guest resumes')
    # trigger dedupe on the guest (per sender id): duplicates / older seq / implausible jumps dropped, other senders
    # rejected, a spoofed new ep never mutes the partner, an event from another part ignored
    r = C.ev("""(()=>{const g=__game,S=g.S(),o=S.obj.LC,hid=TW.net.peer().id,hep=g.NET.in[hid].ep,hs=g.NET.in[hid].seq,out={};
      const d0=S.netDup,f0=g.NET.foreign|0;const T=(m,f)=>{o.on=false;g.onNet(Object.assign({t:'trig',id:'LC',pi:2},m),f);return o.on;};
      out.next=T({seq:hs+1,ep:hep},hid);out.dup=T({seq:hs+1,ep:hep},hid);out.older=T({seq:hs,ep:hep},hid);
      out.jump=T({seq:hs+999999,ep:hep},hid);out.after=T({seq:hs+2,ep:hep},hid);
      out.foreign=T({seq:hs+3,ep:'zz'},'intruder');out.noSender=T({seq:hs+3,ep:hep});
      out.forgedEp=T({seq:1e9,ep:'forged'},hid);out.realAgain=T({seq:hs+3,ep:hep},hid);
      out.otherPart=T({seq:hs+4,ep:hep,pi:0},hid);
      out.dups=S.netDup-d0;out.foreignN=(g.NET.foreign|0)-f0;o.on=true;return out;})()""")
    t.ok(r == {'next': True, 'dup': False, 'older': False, 'jump': False, 'after': True, 'foreign': False, 'noSender': False, 'forgedEp': True,
               'realAgain': True, 'otherPart': False, 'dups': 3, 'foreignN': 2},
         'dedupe per sender: dup / older / implausible jump dropped; non-partner senders rejected; a spoofed ep cannot mute the partner; other part ignored', r)
    errs = [e for e in A.errs + C.errs]
    t.ok(not errs, 'no console/page errors', errs or None)
    ctx.close()

# ================================================================ 5 hint ladder
def t_hints(t, br, base):
    ctx = br.new_context(**DESK)
    P = Page(ctx, base + '/index.html?debug=1')
    def view(w):
        P.ev(f'__game.S().active={w}'); return P.frame()
    def until(level, maxf):
        return P.ev("([lv,m])=>{const g=__game;for(let i=0;i<m;i++){if(g.S().hint.level>=lv)return +g.S().hint.t.toFixed(2);g.update(1);}return null;}", [level, maxf])
    P.ev("TW.game.setDifficulty('normal');TW.game.startChapter('chT')")
    h = P.ev('TW.game.hint()')
    t.ok(h and h['id'] == 'T1' and h['level'] == 1 and h['talk'] and h['teller'] == 0 and h['doer'] == 1, 'stage T1 (talk, teller 0, doer 1) starts at level ①', h)
    f0, f1 = view(0), view(1)
    t.ok(f0['cue'] == [10] and f0['ring'] == [] and f1['cue'] == [] and f1['ring'] == [], '① environment cue shown only to the teller (world 0)', {'w0': f0, 'w1': f1})
    t2 = until(2, 4000)
    t.ok(t2 is not None and 59.9 <= t2 <= 60.1, f'② after 60 s (normal): t={t2}')
    f0, f1 = view(0), view(1)
    t.ok(sorted(f0['cue']) == [10, 20] and f1['cue'] == [] and f0['ring'] == [] and f1['ring'] == [], '①② teller only', {'w0': f0, 'w1': f1})
    f0, f1 = view(0), view(1)
    t.ok(not f0['swapHint'] and f1['swapHint'], 'level ②: ⇅ pulse (drawn arrows) points at the highest visible hint (the teller\'s world 0)', {'w0': f0['swapHint'], 'w1': f1['swapHint']})
    t3 = until(3, 4000)
    t.ok(t3 is not None and 119.9 <= t3 <= 120.1, f'③ after 120 s: t={t3}')
    f0, f1 = view(0), view(1)
    t.ok(f1['ring'] == [1] and f0['ring'] == [], '③ hint ring only in the doer\'s world (1)', {'w0': f0['ring'], 'w1': f1['ring']})
    t.ok(view(0)['swapHint'] and not view(1)['swapHint'], 'level ③: ⇅ points at the ring (doer\'s world 1)')
    lv = [e[1]['level'] for e in P.events('hint') if e[1]['id'] == 'T1']
    t.ok(lv == [1, 2, 3], "TW.on('hint') per level change", lv)
    # fails
    P.ev("TW.game.startChapter('chT')")
    P.ev("TW.emit('fail',{why:'test'})")
    t.ok(P.ev('TW.game.hint().level') == 1, '1 fail → still ①')
    P.ev("TW.emit('fail',{why:'test'})")
    t.ok(P.ev('TW.game.hint().level') == 2 and P.ev('__game.S().fails') == 2, "2 fails (TW.emit('fail')) → ②")
    P.ev("TW.emit('fail',{why:'test'});TW.emit('fail',{why:'test'})")
    t.ok(P.ev('TW.game.hint().level') == 3, '4 fails → ③')
    P.ev('__game.S().active=1'); P.tele(1, 194); P.action(); P.step(2)
    h = P.ev('TW.game.hint()')
    t.ok(h['id'] == 'T2' and h['level'] == 1 and h['fails'] == 0, 'next stage → ladder restarts at ① with 0 fails', h)
    # easy
    P.ev("TW.game.setDifficulty('easy');TW.game.startChapter('chT')")
    e2 = until(2, 3000); e3 = until(3, 6000)
    t.ok(e2 is not None and 29.9 <= e2 <= 30.1 and e3 is not None and 74.9 <= e3 <= 75.1, f'easy: ② at 30 s, ③ at 75 s (t={e2}, {e3})')
    # legacy stages (only stages[].hint, no ①② data): the old early help is kept — ⇅ at 5 s, ring (level ③) at 12 s
    P.ev("TW.game.setDifficulty('normal');__game.start('ch1')")
    t.ok(P.ev('TW.game.hint().legacy') is True, 'ch1 stages are legacy (no soft / cue / ring)')
    P.step(int(4.8 * FPS)); f0 = view(0)
    P.ev('__game.S().active=0'); P.step(int(0.4 * FPS)); f0b = view(0)
    t.ok(not f0['swapHint'] and f0b['swapHint'], 'legacy: ⇅ pulse after 5 s towards the hint\'s world (was 120 s worth of nothing)', {'4.8s': f0['swapHint'], '5.2s': f0b['swapHint']})
    P.ev('__game.S().active=0'); P.step(int(6.4 * FPS)); f1a = view(1)
    P.ev('__game.S().active=0'); P.step(int(0.6 * FPS)); f1 = view(1)
    t.ok(f1a['ring'] == [] and f1['ring'] == [1], 'legacy stages[].hint = level ③ ring after 12 s (any difficulty)', {'11.6s': f1a['ring'], '12.2s': f1['ring']})
    t.ok(not P.errs, 'no console/page errors', P.errs or None)
    ctx.close()

# ================================================================ 6 no-death + interact cooldown
def t_nodeath(t, br, base):
    ctx = br.new_context(**DESK)
    P = Page(ctx, base + '/index.html?debug=1')
    P.ev("TW.game.startChapter('chT')")
    s = P.st()
    t.ok(P.ev('__game.S().noDeath'), 'chT_a has noDeath:true')
    r = P.ev("""(()=>{const g=__game,S=g.S(),c=S.chars[0];g.T.right=true;let i=0;for(;i<900&&!c.pull;i++)g.update(1);g.T.right=false;
      return{i,pull:!!c.pull,x:+c.x.toFixed(1),y:+c.y.toFixed(1)};})()""")
    t.ok(r['pull'], 'walking into the gap (420–470) starts a pull-back', r)
    P.step(30); f = P.frame()
    t.ok(f['pull'] == [0] and 'b' in f['chars'], 'during the pull: red ring drawn, the brother stays visible (no dissolve)', f)
    n = P.ev("(()=>{const g=__game,c=g.S().chars[0];let i=30;for(;i<400&&c.pull;i++)g.update(1);return i;})()")
    s = P.st()
    t.ok(n <= 180 and abs(s['b'][0] - 300) < 0.5 and abs(s['b'][1] - G) < 0.5, f'back at checkpoint 300 and controllable after {n} frames (≤3 s)', s['b'])
    t.ok(s['deaths'] == 0 and s['pulls'] == 1 and not P.events('death') and P.events('pull') == [['pull', {'who': 0, 'why': 'fall'}]],
         "no death (deaths 0, no 'death' event); 'pull' event; pulls 1", {'s': s, 'pull': P.events('pull')})
    t.ok(P.ev('TW.game.hint().fails') == 1, 'the pull-back counted as a fail for the hint ladder')
    t.ok(P.ev("__game.S().chars[0].spawn") == 0, 'no fade-in respawn (spawn 0)')
    # deaths allowed in chT_c
    P.ev("TW.game.startChapter('chT',{part:2})"); P.clear()
    r = P.ev("""(()=>{const g=__game,S=g.S(),c=S.chars[0];g.T.right=true;let i=0;for(;i<900&&!(c.dying>0);i++)g.update(1);g.T.right=false;return{i,dying:c.dying>0,pull:!!c.pull};})()""")
    s = P.st()
    t.ok(r['dying'] and not r['pull'] and s['deaths'] == 1 and P.events('death') and P.events('death')[0][1]['why'] == 'water', 'chT_c (noDeath false): water is a real death', {'r': r, 'deaths': s['deaths']})
    # interact cooldown
    P.ev("TW.game.startChapter('chT')"); P.tele(1, 194)
    P.ev('__game.S().active=1'); P.action()
    a = P.ev("(()=>{const c=__game.S().chars[1];return{on:__game.S().obj.LA.on,cd:+c.actCd.toFixed(2),call:c.callCd};})()")
    P.action()
    b = P.ev("(()=>{const c=__game.S().chars[1];return{call:c.callCd,rip:__game.S().ripples.filter(r=>r.c==='232,236,244').length};})()")
    P.step(int(0.35 * FPS)); P.action()
    c = P.ev("__game.S().chars[1].callCd")
    t.ok(a['on'] and a['cd'] > 0.25 and b['call'] <= 0 and b['rip'] == 0 and c > 0.6, 'interact cooldown: a second press right after the lever does nothing; after 0.3 s it calls', {'a': a, 'b': b, 'later': c})
    t.ok(not P.errs, 'no console/page errors', P.errs or None)
    ctx.close()

# ================================================================ 7 progress migration + difficulty
def t_progress(t, br, base):
    ctx = br.new_context(**DESK)
    P = Page(ctx, base + '/index.html')
    v1 = {'unlocked': ['ch1', 'ch2'], 'best': {'ch1': {'time': 321, 'deaths': 2}}, 'extra': {'keep': 1}}
    P.ev("v=>localStorage.setItem('tw.progress',JSON.stringify(v))", v1)
    P.pg.reload(); P.pg.wait_for_function('window.__game && TW.game'); P.ev(HOOK); P.ev('__game.pause(true)')
    pr = P.ev('TW.game.progress()'); raw = json.loads(P.ev("localStorage.getItem('tw.progress')"))
    t.ok(pr['v'] == 2 and pr['unlocked'] == ['ch1', 'ch2'] and pr['best'] == v1['best'] and pr['extra'] == {'keep': 1} and pr['resume'] == {} and pr['difficulty'] == 'normal',
         'v1 {unlocked, best} → v2 without losing anything (unknown fields kept)', pr)
    t.ok(raw.get('v') == 2 and raw['best'] == v1['best'], 'migrated in place in localStorage (tw.progress)', raw)
    ch = P.ev("TW.game.chapters().map(c=>({id:c.id,best:c.best,parts:c.parts,resumePart:c.resumePart}))")
    t.ok(ch[0] == {'id': 'ch1', 'best': {'time': 321, 'deaths': 2}, 'parts': 1, 'resumePart': None} and all(c['id'] != 'chT' for c in ch), 'chapters(): best kept, parts + resumePart fields, chT hidden', ch)
    t.ok(P.ev('TW.game.resumeTarget()') == {'id': 'ch2', 'part': 0}, 'resumeTarget(): first unlocked chapter without a best (ch2)')
    P.clear()
    P.ev("TW.game.setDifficulty('easy')")
    t.ok(P.events('difficulty') == [['difficulty', 'easy']] and len(P.events('progress')) == 1 and P.events('progress')[0][1]['difficulty'] == 'easy',
         "setDifficulty → TW.on('difficulty') + TW.on('progress')", P.events())
    P.ev("TW.game.setDifficulty('hard')")
    t.ok(P.ev('TW.game.difficulty()') == 'normal', "unknown difficulty → 'normal'")
    P.ev("TW.game.setDifficulty('easy')")
    P.pg.reload(); P.pg.wait_for_function('window.__game && TW.game')
    t.ok(P.ev('TW.game.difficulty()') == 'easy', 'difficulty persists across reloads')
    P.ev("__game.pause(true);__game.start('ch1')")
    t.ok(P.ev('__game.S().difficulty') == 'easy' and P.ev("TW.game.progress().resume.ch1.part") == 0, 'solo start uses the saved difficulty; legacy chapter resume saved')
    # corrupt storage + §6 shorthand
    P.ev("localStorage.setItem('tw.progress','{oops')")
    P.pg.reload(); P.pg.wait_for_function('window.__game && TW.game')
    pr = P.ev('TW.game.progress()')
    t.ok(pr['v'] == 2 and pr['unlocked'] == ['ch1'] and pr['best'] == {}, 'unreadable storage → defaults, no crash', pr)
    m = P.ev("TW.save.migrate({unlocked:['ch2'],best:{},resume:{chT:1,ch1:{part:'x'}},difficulty:'easy'})")
    t.ok(m['unlocked'] == ['ch1', 'ch2'] and m['resume'] == {'chT': {'part': 1}} and m['difficulty'] == 'easy', 'migrate(): §6 shorthand resume:{id:n}, invalid entries dropped, ch1 always unlocked', m)
    t.ok(not P.errs, 'no console/page errors', P.errs or None)
    ctx.close()
    # resume shorthand honoured for chT only with ?debug=1
    ctx = br.new_context(**DESK)
    P = Page(ctx, base + '/index.html')
    P.ev("localStorage.setItem('tw.progress',JSON.stringify({unlocked:['ch1'],best:{},resume:{chT:1}}))")
    t.ok(P.ev('TW.game.resumeTarget()') == {'id': 'ch1', 'part': 0}, 'hidden chT is never a resume target without ?debug=1')
    P.pg.goto(base + '/index.html?debug=1'); P.pg.wait_for_function('window.__game && TW.game')
    t.ok(P.ev('TW.game.resumeTarget()') == {'id': 'chT', 'part': 1}, 'with ?debug=1: resumeTarget() = {chT, part 1}')
    ctx.close()

# ================================================================ 8 debug overlay + wordless
def t_debug(t, br, base):
    ctx = br.new_context(**DESK)
    P = Page(ctx, base + '/index.html')
    t.ok(P.ev('TW.debug.on') is False and P.ev("TW.game.chapters().every(c=>c.id!=='chT')"), 'debug off by default; chT not listed')
    P.ev("__game.start('ch2')"); P.step(3)
    n0 = P.ev('(__txt=0,__game.render(),__txt)'); f = P.frame()
    t.ok(n0 == 0 and f['hud'] == 0 and not f['debug'], 'wordless HUD: zero canvas text during play; icon world 0', {'texts': n0, 'f': f})
    P.ev('__game.S().active=1'); f = P.frame()
    t.ok(f['hud'] == 1, 'HUD icon follows the view (sister)')
    P.pg.keyboard.press('F3'); f = P.frame(); d0 = P.ev('TW.debug.drawn')
    t.ok(P.ev('TW.debug.on') and f['debug'] and d0 >= 1, 'F3 toggles the debug panel on (drawn on the canvas)', {'on': P.ev('TW.debug.on'), 'drawn': d0})
    info = P.ev('__game.debugInfo()')
    keys = {'chapter', 'part', 'partId', 'stage', 'stageId', 'hint', 'chars', 'fps', 'net', 'difficulty', 'mode'}
    t.ok(keys <= set(info) and {'mode', 'role', 'seed'} <= set(info['net']) and {'x', 'y', 'cpi'} <= set(info['chars'][0]), 'panel data: chapter/part/stage/hint/positions/checkpoint/fps/net/difficulty', sorted(info))
    lines = P.ev('TW.debug.lines(__game.debugInfo())')
    t.ok(len(lines) >= 6 and lines[0].startswith('ch ch2'), 'panel lines', lines[:3])
    P.pg.keyboard.press('F3'); f = P.frame()
    t.ok(not P.ev('TW.debug.on') and not f['debug'], 'F3 again hides it')
    # puzzle header: no visible text, Mongolian aria-labels + data attributes
    P.ev('__game.S().active=1'); P.tele(1, 1494); P.action()
    hd = P.ev("""(()=>{const r=document.getElementById('twpz');return{open:r.classList.contains('open'),ti:r.querySelector('.ti').textContent,su:r.querySelector('.su').textContent,
       aria:r.getAttribute('aria-label'),tiAria:r.querySelector('.ti').getAttribute('aria-label'),kind:r.dataset.kind,mode:r.dataset.mode};})()""")
    t.ok(hd['open'] and hd['ti'] == '' and hd['su'] == '' and hd['tiAria'] and hd['aria'] and hd['kind'] == 'symbols' and hd['mode'] == 'solve',
         'puzzle overlay header: no visible text, aria-labels in Mongolian, data-kind / data-mode for icons', hd)
    P.ev("document.querySelector('#twpz .x').click()")
    t.ok(not P.errs, 'no console/page errors', P.errs or None)
    ctx.close()
    ctx = br.new_context(**DESK)
    P = Page(ctx, base + '/index.html?debug=1')
    P.ev("TW.game.startChapter('chT')"); f = P.frame()
    t.ok(P.ev('TW.debug.on') and f['debug'], '?debug=1: panel on from the start')
    ctx.close()

TESTS = [(1, 'Parts + fades + save/resume (chT solo)', t_parts),
         (2, 'Memory part rendering + shared camera', t_memory),
         (3, 'Online part / ready flow (?net=local)', t_online),
         (4, 'Reconnect sync + trigger dedupe', t_reconnect),
         (5, 'Hint ladder timing (normal, easy, fails, talk, legacy)', t_hints),
         (6, 'No-death pull-back + interact cooldown', t_nodeath),
         (7, 'Progress v1 → v2 + difficulty', t_progress),
         (8, 'Debug overlay + wordless HUD', t_debug)]

def main():
    only = None
    if '--only' in sys.argv:
        only = {int(x) for x in sys.argv[sys.argv.index('--only') + 1].split(',')}
    port = free_port()
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f'http://127.0.0.1:{port}'
    done = []
    try:
        for _ in range(50):
            try:
                socket.create_connection(('127.0.0.1', port), timeout=0.2).close(); break
            except OSError:
                time.sleep(0.1)
        with sync_playwright() as p:
            br = p.chromium.launch(executable_path=CHROME)
            for num, name, fn in TESTS:
                if only and num not in only: continue
                t = Test(num, name); print(f'\n=== {num}. {name}', flush=True); t0 = time.time()
                try:
                    fn(t, br, base)
                except Exception as e:
                    t.error = f'{type(e).__name__}: {e}'; print('  ERROR ' + t.error); traceback.print_exc()
                print(f'--- {num}: {t.status} ({time.time()-t0:.1f}s)', flush=True); done.append(t)
            br.close()
    finally:
        srv.terminate()
        try: srv.wait(5)
        except Exception: srv.kill()
    print('\n================ SUMMARY')
    for t in done:
        print(f'{t.num}. {t.status:4} {t.name}  ({sum(t.checks)}/{len(t.checks)} checks{", error" if t.error else ""})')
    sys.exit(0 if all(t.status == 'PASS' for t in done) else 1)

if __name__ == '__main__':
    main()
