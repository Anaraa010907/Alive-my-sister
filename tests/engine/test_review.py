#!/usr/bin/env python3
"""Regression tests for the Phase 1 review (docs/design/phase1-review.md), engine stream.

Run:   python3 tests/engine/test_review.py            (all)
       python3 tests/engine/test_review.py --only 2,6 (a subset)
Starts its own http.server and drives headless Chrome with Playwright, ?net=local for the online cases.
R1–R7 are the reviewer's reproduction scripts (/tmp/review/t1…t7) turned into assertions of the FIXED behaviour.
Message loss / delay is simulated by detaching the engine's net handler (TW.net.off('message', __game.onNet)) and
holding or dropping what arrives; held messages are replayed with their sender id (onNet(msg, senderId)).

 R1 (t1) B1  partner H1 → H2 → H1 again without reloads: every start reaches the guest; a stray / forged message
             cannot mute the real partner
 R2 (t2) B2  host's {t:'part'} crosses the guest's {t:'restart'}: nobody stays in 'wait'
 R3 (t3) M1  the guest pulls a lever while its channel reconnects: the event is queued, the host's gate opens
 R4 (t4) m6  '__proto__' / 'constructor' ids in sync / trig / held / start / state: no prototype pollution
 R5 (t5) m1  best time only for whole runs; resume and part restart keep the chapter clock; end-screen replay = fresh
 R6 (t6) B2  the host's ready is lost: the guest's ready resend releases it; with every ready lost, its syncReq → sync does
 R7 (t7) M1  ch2: the brother (guest) solves PZ2 → G2, reloads, rejoins → G2 open; ch1 crate position restored (m5)
 R8      M1  host blip: events the host missed come back with the guest's {t:'state'} reply to the host's sync
 R9      B2  a guest that missed {t:'exit'}: its syncReq is answered with exit → it ends too
 R10     m2  online play never writes the solo resume; replays never take over «Үргэлжлүүлэх»
 R11  m3 m4  legacy ⇅ 5 s / ring 12 s; ladders survive stage regressions and part restarts; memory-part talk stages
 R12     nit noDeath flag for the end screen; no pause flash after a rejoin sync; save after a failed write
"""
import json, os, socket, subprocess, sys, time, traceback
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CHROME = '/usr/bin/google-chrome'
DESK = dict(viewport={'width': 844, 'height': 390})
FPS = 60

class Test:
    def __init__(self, num, name):
        self.num, self.name, self.checks, self.error = num, name, [], None
    def ok(self, cond, msg, info=None):
        cond = bool(cond)
        print(('  PASS ' if cond else '  FAIL ') + msg + ('' if info is None else '  -> ' + short(info)), flush=True)
        self.checks.append(cond); return cond
    @property
    def status(self):
        return 'FAIL' if self.error or not all(self.checks) else 'PASS'

def short(v, n=300):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, default=str)
    return s if len(s) <= n else s[:n] + '…'

def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

HOOK = r"""(()=>{ if(window.__ev) return; window.__ev=[];
  for(const n of ['part','sync','onlineStart','chapterStart','pull','death','fail','hint','progress','chapterEnd','pause']) TW.on(n,d=>__ev.push([n,JSON.parse(JSON.stringify(d===undefined?null:d))]));
  window.__sent=[]; if(TW.net){const s=TW.net.send; TW.net.send=function(m){try{__sent.push(JSON.parse(JSON.stringify(m)));}catch(e){} return s.apply(TW.net,arguments);};}
})()"""
TELE = r"""([ci,x,keepCp])=>{const S=__game.S(),c=S.chars[ci];c.x=x;c.y=TW.G-c.h;c.vx=0;c.vy=0;c.onGround=true;c.snap=true;if(!keepCp)c.cp=x;c.stillT=0;__game.update(2);return{x:+c.x.toFixed(1)};}"""
ST = r"""(()=>{const S=__game.S(),C=__game.CHAP();return{ch:C&&C.id,part:S.partIndex,mode:S.mode,role:S.role,net:S.netMode,paused:S.paused,
  fade:S.fade?+S.fade.a.toFixed(2):null,time:+S.time.toFixed(2),deaths:S.deaths,pulls:S.pulls,fails:S.fails,whole:S.whole,seed:S.seed,run:__game.NET.run};})()"""
# lossy network on one page: 'hold' keeps arriving messages (with sender) for a later replay, 'drop' loses them,
# 'noready' loses only {t:'ready'}; 'live' restores the engine handler (and replays what was held)
NETCTL = r"""(mode)=>{const g=__game;if(!window.__nc){window.__nc={buf:[],lost:[],h:null};}const N=window.__nc;
  if(N.h){TW.net.off('message',N.h);N.h=null;}else TW.net.off('message',g.onNet);
  if(mode==='live'){TW.net.on('message',g.onNet);const b=N.buf.slice();N.buf.length=0;for(const [m,f] of b)g.onNet(m,f);return b.map(a=>a[0].t);}
  N.h=mode==='hold'?(m,f)=>N.buf.push([m,f]):mode==='drop'?(m,f)=>N.lost.push(m.t):(m,f)=>{if(m.t==='ready'){N.lost.push(m.t);return;}g.onNet(m,f);};
  TW.net.on('message',N.h);return mode;}"""

class Page:
    def __init__(self, ctx, url):
        self.pg = ctx.new_page(); self.errs = []
        self.pg.on('pageerror', lambda e: self.errs.append('pageerror: ' + str(e)))
        self.pg.on('console', lambda m: self.errs.append('console.error: ' + m.text) if m.type == 'error' and 'favicon' not in m.text else None)
        self.pg.goto(url)
        self.pg.wait_for_function('window.__game && window.TW && TW.game && TW.ui')
        self.pg.evaluate(HOOK); self.pg.evaluate('__game.pause(true)')
    def ev(self, js, arg=None): return self.pg.evaluate(js, arg) if arg is not None else self.pg.evaluate(js)
    def step(self, n): self.ev(f'__game.update({int(n)})')
    def st(self): return self.ev(ST)
    def tele(self, ci, x, keep=False): return self.ev(TELE, [ci, x, keep])
    def action(self): self.ev('__game.latch.action=true;__game.update(1)')
    def net(self, mode): return self.ev(NETCTL, mode)
    def objs(self, *ids): return self.ev("ids=>{const S=__game.S(),o={};for(const i of ids)o[i]=!!(S.obj[i]&&S.obj[i].on);return o;}", list(ids))
    def wait(self, js, timeout=6000):
        try:
            self.pg.wait_for_function(js, timeout=timeout); return True
        except Exception:
            return False

def pair(ctx, base, roles=(0, 1)):
    url = base + '/index.html?net=local&debug=1'
    A = Page(ctx, url); B = Page(ctx, url)
    code = A.ev('TW.net.create()')
    B.ev('c=>TW.net.join(c)', code)
    A.wait('TW.net.peer()!=null')
    A.ev(f'TW.net.setInfo({{role:{roles[0]},at:"game"}})'); B.ev(f'TW.net.setInfo({{role:{roles[1]},at:"game"}})')
    A.pg.wait_for_timeout(200)
    return A, B, code

def started(P, ch, part=None):
    extra = '' if part is None else f'&&__game.S().partIndex==={part}'
    return P.wait(f"__game.S().netMode==='online'&&__game.CHAP().id==='{ch}'{extra}", 5000)

def puppet_at(P, ci, x):
    return P.wait(f"(()=>{{const c=__game.S().chars[{ci}];return c.remote&&Math.abs(c.remote.x-{x})<3;}})()", 4000)

def both_at_exit(A, B, x):
    A.tele(0, x); B.tele(1, x); B.step(15); puppet_at(A, 1, x); A.step(2)

# ================================================================ R1
def r1(t, br, base):
    ctx = br.new_context(**DESK); url = base + '/index.html?net=local&debug=1'
    H1, H2, G = Page(ctx, url), Page(ctx, url), Page(ctx, url)
    def play(H):
        code = H.ev('TW.net.create()'); G.ev('c=>TW.net.join(c)', code); H.wait('TW.net.peer()!=null')
        H.ev('TW.net.setInfo({role:0,at:"game"})'); G.ev('TW.net.setInfo({role:1,at:"game"})'); H.pg.wait_for_timeout(250)
        H.ev("TW.game.startOnline('chT')")
        ok = started(G, 'chT')
        G.tele(1, 194); G.action()                        # the guest's events reach the host too
        ok2 = H.wait('__game.S().obj.GA.on', 3000)
        G.ev('TW.game.leaveOnline()'); H.ev('TW.game.leaveOnline()'); G.pg.wait_for_timeout(300)
        return ok, ok2
    res = [play(H1), play(H2), play(H1)]
    t.ok(all(a and b for a, b in res), 'H1 → H2 → H1 (no reloads): every start reaches the guest and every guest event reaches the host', res)
    # stray / forged messages cannot mute the current partner
    code = H1.ev('TW.net.create()'); G.ev('c=>TW.net.join(c)', code); H1.wait('TW.net.peer()!=null')
    H1.ev('TW.net.setInfo({role:0,at:"game"})'); G.ev('TW.net.setInfo({role:1,at:"game"})'); H1.pg.wait_for_timeout(250)
    H1.ev("TW.game.startOnline('chT')"); started(G, 'chT')
    G.ev("(()=>{const g=__game,hid=TW.net.peer().id;g.onNet({t:'fail',why:'x',seq:1,ep:'forged',pi:0},'intruder');g.onNet({t:'fail',why:'x',seq:1,ep:'forged',pi:0});g.onNet({t:'fail',why:'x',seq:9e8,ep:'forged',pi:0},hid);})()")
    f0 = G.ev('__game.S().fails')
    H1.ev("TW.emit('fail',{why:'real'})")
    ok = G.wait(f'__game.S().fails>{f0}', 3000)
    t.ok(ok, 'after an intruder message, a sender-less one and a spoofed-ep one, the real host\'s next event is still delivered', {'fails before': f0, 'after': G.ev('__game.S().fails')})
    t.ok(not (H1.errs + H2.errs + G.errs), 'no console/page errors', (H1.errs + H2.errs + G.errs) or None)
    ctx.close()

# ================================================================ R2
def r2(t, br, base):
    ctx = br.new_context(**DESK); A, B, code = pair(ctx, base)
    A.ev("TW.game.startOnline('chT')"); started(B, 'chT')
    B.net('hold')                                         # the guest's incoming messages are delayed
    both_at_exit(A, B, 760)
    t.ok(A.st()['mode'] == 'trans', 'host saw both at the exit and sent {t:part}')
    B.ev('TW.game.restart()')                             # the guest presses «Хэсгийг дахин эхлэх» before it sees the part
    ok = A.wait("__game.S().mode==='play'&&__game.S().partIndex===0", 4000)
    t.ok(ok and A.st()['run'] == B.st()['run'], "host takes the guest's restart (newer run) and restarts part 0", {'A': A.st(), 'B': B.st()})
    held = B.net('live')                                  # the delayed host messages arrive now (part from the old run)
    B.step(60); A.step(60); B.pg.wait_for_timeout(1200)
    B.step(20 * FPS); A.step(20 * FPS)
    sa, sb = A.st(), B.st()
    t.ok('part' in held and sa['part'] == 0 and sb['part'] == 0 and sa['mode'] == 'play' and sb['mode'] == 'play',
         "the stale {t:'part'} of the old run is dropped: 20 s later both play part 0 (nobody waits forever)", {'held': held, 'A': sa, 'B': sb})
    t.ok(not (A.errs + B.errs), 'no console/page errors', (A.errs + B.errs) or None)
    ctx.close()

# ================================================================ R3
def r3(t, br, base):
    ctx = br.new_context(**DESK); A, B, code = pair(ctx, base)
    A.ev("TW.game.startOnline('chT')"); started(B, 'chT')
    B.ev('__sent.length=0;__ev.length=0'); B.ev('TW.net._drop()')
    t.ok(B.ev('TW.net.connected') is False, 'guest channel dropped (reconnecting)')
    B.tele(1, 194); B.action()                            # sister pulls LA → GA (brother's world) while reconnecting
    ok = B.wait("__ev.some(e=>e[0]==='sync')", 9000)
    A.wait('__game.S().obj.GA.on', 3000); A.step(3); B.step(3)
    oa, ob = A.objs('LA', 'GA'), B.objs('LA', 'GA')
    sent = B.ev("__sent.map(m=>m.t+(m.id?':'+m.id:''))")
    t.ok(ok and 'trig:GA' in sent and oa == {'LA': True, 'GA': True} and ob == {'LA': True, 'GA': True},
         'events sent during the reconnect are queued and delivered: host gate GA opens, both pages agree after the sync', {'host': oa, 'guest': ob, 'sent': sent})
    t.ok(not (A.errs + B.errs), 'no console/page errors', (A.errs + B.errs) or None)
    ctx.close()

# ================================================================ R4
def r4(t, br, base):
    ctx = br.new_context(**DESK); A, B, code = pair(ctx, base)
    A.ev("TW.game.startOnline('chT')"); started(B, 'chT')
    r = B.ev("""(()=>{const g=__game,S=g.S(),hid=TW.net.peer().id,hep=g.NET.in[hid].ep;let q=g.NET.in[hid].seq;const m=o=>Object.assign(o,{seq:++q,ep:hep,pi:0,run:g.NET.run});
      g.onNet(m({t:'sync',ch:'chT',i:0,seed:S.chSeed,pseed:S.seed,difficulty:'normal',role:1,mode:'play',paused:false,
        objs:[['__proto__',1,1,1],['constructor',1,1,1],['toString',1,1,1]],crates:[['__proto__',5,5]],pz:['__proto__'],cp:[],time:0,deaths:0,pulls:0,fails:0}),hid);
      g.onNet(m({t:'trig',id:'__proto__'}),hid);g.onNet(m({t:'held',id:'constructor',v:1}),hid);
      g.onNet(m({t:'sync',ch:'__proto__',i:0,role:1,mode:'play',objs:[]}),hid);
      g.onNet(m({t:'start',chapter:'constructor',seed:1,part:0}),hid);
      const out={on:({}).on,held:({}).held,p:({}).p,chapter:g.CHAP().id,objProto:Object.getPrototypeOf(S.obj)===null};
      delete Object.prototype.on;delete Object.prototype.held;delete Object.prototype.p;return out;})()""")
    t.ok(r == {'on': None, 'held': None, 'p': None, 'chapter': 'chT', 'objProto': True} or (r['on'] is None and r['held'] is None and r['p'] is None and r['chapter'] == 'chT' and r['objProto']),
         "'__proto__' / 'constructor' ids from the network: no prototype pollution, no chapter from Object.prototype", r)
    r2_ = A.ev("""(()=>{const g=__game,gid=TW.net.peer().id,ge=g.NET.in[gid]?g.NET.in[gid].ep:'x';let q=(g.NET.in[gid]||{seq:0}).seq;
      g.onNet({t:'state',objs:[['__proto__',1,1,1]],tg:['__proto__','constructor'],seq:++q,ep:ge,pi:0,run:g.NET.run},gid);
      const out={on:({}).on,held:({}).held};delete Object.prototype.on;delete Object.prototype.held;return out;})()""")
    t.ok(r2_.get('on') is None and r2_.get('held') is None, "host: a {t:'state'} with '__proto__' ids is harmless", r2_)
    t.ok(not (A.errs + B.errs), 'no console/page errors', (A.errs + B.errs) or None)
    ctx.close()

# ================================================================ R5
def r5(t, br, base):
    ctx = br.new_context(**DESK); P = Page(ctx, base + '/index.html?debug=1')
    P.ev("localStorage.removeItem('tw.progress')")
    def finish_c():
        P.ev("__game.S().active=1"); P.tele(1, 194); P.action(); P.step(100)
        P.tele(0, 634); P.tele(1, 634); P.step(480)
    # (a) a part-2-only run never becomes «Шилдэг»
    P.ev("TW.game.startChapter('chT',{part:2})"); P.step(30); finish_c()
    end = P.ev("(__ev.filter(e=>e[0]==='chapterEnd').pop()||[])[1]")
    t.ok(end and end['whole'] is False and 'chT' not in P.ev('TW.game.progress().best'), 'a run that started at part 2 is not recorded as the chapter best', end)
    # (b) whole run with a save + reload + resume and a part restart: the clock continues
    P.ev("TW.game.startChapter('chT')"); P.step(3 * FPS)
    P.ev("__game.S().active=1"); P.tele(1, 194); P.action(); P.tele(0, 760); P.tele(1, 760); P.step(40)
    r = P.ev("TW.game.progress().resume.chT"); seeds0 = P.ev('[__game.S().chSeed,__game.S().seed]')
    t.ok(r and r['part'] == 1 and r['time'] >= 3 and r['whole'] is True and r['seed'] == seeds0[0], 'the saved resume keeps the elapsed time and the chapter seed', r)
    P.pg.reload(); P.pg.wait_for_function('window.__game && TW.game'); P.ev(HOOK); P.ev('__game.pause(true)')
    P.ev("(()=>{const x=TW.game.resumeTarget();TW.game.startChapter(x.id,{part:x.part});})()")
    s = P.st(); seeds1 = P.ev('[__game.S().chSeed,__game.S().seed]')
    t.ok(s['part'] == 1 and s['time'] >= 3 and s['whole'], 'resume continues the chapter clock (whole run)', s)
    t.ok(seeds1 == seeds0, 'resume after a reload keeps the chapter and part seed', {'before': seeds0, 'after': seeds1})
    P.step(2 * FPS); t0 = P.st()['time']
    P.ev('TW.game.restart()'); s = P.st()
    t.ok(s['part'] == 1 and abs(s['time'] - t0) < 0.1 and s['whole'], 'part restart keeps the clock', {'before': t0, 'after': s})
    P.tele(0, 256); P.action(); P.tele(0, 440); P.tele(1, 440); P.step(40)
    finish_c()
    best = P.ev('TW.game.progress().best.chT'); end = P.ev("(__ev.filter(e=>e[0]==='chapterEnd').pop()||[])[1]")
    t.ok(best and best['time'] >= 5 and end['whole'] and abs(end['time'] - best['time']) < 1, 'the whole run (resumed, restarted) sets «Шилдэг» with the full chapter time', {'best': best, 'end': end and end['time']})
    # (c) replay from the end screen = fresh run from part 0
    P.ev('TW.game.restart()'); s = P.st()
    t.ok(s['part'] == 0 and s['time'] < 0.1 and s['whole'], 'restart from the end screen replays from part 0 with a fresh clock', s)
    # legacy ch2: «Үргэлжлүүлэх» after a reload keeps the seed (the PZ1 clue already read still matches)
    P.ev("__game.start('ch2')"); a = P.ev("(()=>{const S=__game.S();return{seed:S.chSeed,pz:TW.puzzles.symbols.gen?JSON.stringify(__game.S().pzData):''}})()")
    P.pg.reload(); P.pg.wait_for_function('window.__game && TW.game'); P.ev(HOOK); P.ev('__game.pause(true)')
    P.ev("(()=>{const x=TW.game.resumeTarget();TW.game.startChapter(x.id,{mode:'solo',part:x.part});})()")
    t.ok(P.ev('__game.CHAP().id') == 'ch2' and P.ev('__game.S().chSeed') == a['seed'], 'ch2 continue after reload: same chapter seed', [a['seed'], P.ev('__game.S().chSeed')])
    # (d) legacy chapter restart keeps the clock too
    P.ev("__game.start('ch1')"); P.step(2 * FPS); P.ev('TW.game.restart()')
    t.ok(abs(P.st()['time'] - 2) < 0.1, 'ch1 restart keeps the chapter clock', P.st()['time'])
    t.ok(not P.errs, 'no console/page errors', P.errs or None)
    ctx.close()

# ================================================================ R6
def r6(t, br, base):
    ctx = br.new_context(**DESK); A, B, code = pair(ctx, base)
    A.ev("TW.game.startOnline('chT')"); started(B, 'chT')
    both_at_exit(A, B, 760); B.wait("__game.S().mode==='trans'", 3000)
    B.net('drop')                                         # everything the host sends is lost from now on
    B.step(40); A.step(40)
    A.wait('__game.NET.ready[1]===true', 3000); A.step(1)
    B.step(5 * FPS)
    sa, sb = A.st(), B.st()
    t.ok(sa['mode'] == 'play' and sb['mode'] == 'wait', 'setup: host plays part 1, the guest (all host messages lost) is still waiting', {'A': sa, 'B': sb})
    rs = B.ev("__sent.filter(m=>m.t==='ready').length")
    t.ok(rs >= 5, f'the waiting guest resends {{t:ready}} about once a second ({rs} sent)')
    B.net('live'); B.step(70)                             # network back: the next resend is answered by the host
    ok = B.wait('__game.NET.go===1', 3000); B.step(1)
    t.ok(ok and B.st()['mode'] == 'play' and B.st()['part'] == 1, "host answers any ready for the part it plays → the guest is released", B.st())
    # only the ready answers are lost: the guest's syncReq (after 6 s) → sync (mode play) releases it
    both_at_exit(A, B, 440); B.wait("__game.S().mode==='trans'", 3000)
    B.net('noready'); B.step(40); A.step(40)
    A.wait('__game.NET.ready[2]===true', 3000); A.step(1)
    B.ev('__ev.length=0')
    B.step(7 * FPS)
    ok = B.wait("__ev.some(e=>e[0]==='sync')", 4000); B.step(1)
    sb = B.st()
    t.ok(ok and sb['mode'] == 'play' and sb['part'] == 2 and B.ev("__sent.filter(m=>m.t==='syncReq').length") >= 1,
         "with every ready lost: guest syncReq after 6 s → host sync (play) → the guest leaves 'wait'", sb)
    B.net('live')
    t.ok(not (A.errs + B.errs), 'no console/page errors', (A.errs + B.errs) or None)
    ctx.close()

# ================================================================ R7
def r7(t, br, base):
    ctx = br.new_context(**DESK); url = base + '/index.html?net=local&debug=1'
    A, B, code = pair(ctx, base, roles=(1, 0))            # host = sister, guest = brother
    A.ev("TW.game.startOnline('ch2')"); started(B, 'ch2')
    t.ok(A.st()['role'] == 1 and B.st()['role'] == 0, 'host plays the sister, guest the brother')
    B.tele(0, 2293); B.ev("__game.S().obj.PZ2.kind='zz'"); B.action()
    clicked = B.ev("(()=>{const b=document.querySelector('#twpz .twpz-fallback');if(!b)return false;b.click();return true;})()")
    B.step(60); A.wait('__game.S().obj.G2.on', 3000)
    t.ok(clicked and A.objs('PZ2', 'G2') == {'PZ2': True, 'G2': True}, 'same-world target G2 is recorded by the host too', A.objs('PZ2', 'G2'))
    A.ev('__ev.length=0;__sent.length=0')
    B.pg.close(); A.wait('TW.net.peer()==null', 6000)
    C = Page(ctx, url); C.ev('c=>TW.net.join(c)', code)
    ok = C.wait("__game.S().netMode==='online'&&__game.CHAP().id==='ch2'&&__ev.some(e=>e[0]==='sync')", 9000)
    t.ok(ok and C.objs('PZ2', 'G2') == {'PZ2': True, 'G2': True} and C.st()['role'] == 0, 'the rejoined brother has PZ2 solved AND G2 open (ch2 can be finished)', C.objs('PZ2', 'G2'))
    sm = A.ev("__sent.find(m=>m.t==='sync')")
    t.ok(sm and sm['paused'] is False and not any(e[0] == 'pause' and e[1]['paused'] for e in C.ev('__ev')),
         'no pause flash: the host UI resumed before the sync was taken (sync paused:false, guest never paused)', {'sync.paused': sm and sm['paused']})
    C.pg.close(); A.ev('TW.game.leaveOnline()')
    # crates (m5): host = sister, guest = brother (crate owner) moves C1, reloads, rejoins → C1 where it was
    A2, B2, code2 = pair(ctx, base, roles=(1, 0))
    A2.ev("TW.game.startOnline('ch1')"); started(B2, 'ch1')
    B2.ev("(()=>{const o=__game.S().obj.C1;o.x=1490;})()"); B2.step(20)
    A2.wait("Math.abs(__game.S().obj.C1.x-1490)<1", 3000)
    B2.pg.close(); A2.wait('TW.net.peer()==null', 6000)
    C2 = Page(ctx, url); C2.ev('c=>TW.net.join(c)', code2)
    ok = C2.wait("__game.S().netMode==='online'&&__game.CHAP().id==='ch1'&&__ev.some(e=>e[0]==='sync')", 9000)
    t.ok(ok and abs(C2.ev('__game.S().obj.C1.x') - 1490) < 1, 'sync includes crates: the rejoined crate owner gets C1 back at x 1490', C2.ev('__game.S().obj.C1.x'))
    errs = A.errs + C.errs + A2.errs + C2.errs
    t.ok(not errs, 'no console/page errors', errs or None)
    ctx.close()

# ================================================================ R8
def r8(t, br, base):
    ctx = br.new_context(**DESK); A, B, code = pair(ctx, base)
    A.ev("TW.game.startOnline('chT')"); started(B, 'chT')
    A.net('drop')                                         # host misses everything for a while (its own blip)
    B.tele(1, 194); B.action(); A.pg.wait_for_timeout(500)
    t.ok(A.objs('LA', 'GA') == {'LA': False, 'GA': False}, 'setup: the host missed the lever events', A.objs('LA', 'GA'))
    A.net('live'); B.ev('__sent.length=0'); A.ev('TW.net._drop()')
    ok = A.wait("__game.S().obj.GA.on&&__game.S().obj.LA.on", 9000)
    st_ = B.ev("__sent.find(m=>m.t==='state')")
    t.ok(ok and st_ and 'GA' in st_['tg'], "host reconnect → host sync → guest {t:'state', objs, tg} → the host's gate GA opens", st_)
    t.ok(not (A.errs + B.errs), 'no console/page errors', (A.errs + B.errs) or None)
    ctx.close()

# ================================================================ R9
def r9(t, br, base):
    ctx = br.new_context(**DESK); A, B, code = pair(ctx, base)
    A.ev("TW.game.startOnline('chT',{part:2})"); started(B, 'chT', 2)
    B.net('drop')
    B.tele(1, 194); B.action(); A.wait('__game.S().obj.DB.on', 3000)
    both_at_exit(A, B, 634); A.step(420)
    t.ok(A.st()['mode'] == 'done' and B.st()['mode'] == 'play', 'setup: host finished, the guest missed {t:exit}', {'A': A.st()['mode'], 'B': B.st()['mode']})
    B.net('live'); B.ev('TW.net._drop()')
    ok = B.wait("__game.S().mode==='ending'||__game.S().mode==='done'", 9000)
    B.step(420)
    t.ok(ok and B.st()['mode'] == 'done', "guest syncReq after its reconnect → host in 'done' answers {t:'exit'} → the guest ends too", B.st())
    t.ok(not (A.errs + B.errs), 'no console/page errors', (A.errs + B.errs) or None)
    ctx.close()

# ================================================================ R10
def r10(t, br, base):
    ctx = br.new_context(**DESK); A, B, code = pair(ctx, base)
    A.ev("localStorage.removeItem('tw.progress')")
    A.ev("TW.game.startOnline('chT')"); started(B, 'chT')
    pa = A.ev('TW.game.progress()')
    t.ok('chT' not in pa['resume'] and pa.get('resumeOnline', {}).get('chT', {}).get('part') == 0, 'online play writes resumeOnline only, never the solo resume', {'resume': pa['resume'], 'resumeOnline': pa.get('resumeOnline')})
    ctx.close()
    ctx = br.new_context(**DESK); P = Page(ctx, base + '/index.html?debug=1')
    P.ev("TW.save.save({unlocked:['ch1','ch2'],best:{ch1:{time:9,deaths:0}},resume:{ch1:{part:0,t:2000},ch2:{part:0,t:1000}}})")
    t.ok(P.ev('TW.game.resumeTarget()') == {'id': 'ch2', 'part': 0}, 'a newer replay of a finished chapter (ch1) does not take over the unfinished one (ch2)')
    P.ev("TW.save.save({unlocked:['ch1','ch2'],best:{ch1:{time:9,deaths:0},ch2:{time:9,deaths:0}},resume:{ch1:{part:0,t:2000}}})")
    t.ok(P.ev('TW.game.resumeTarget()') == {'id': 'ch1', 'part': 0}, 'everything finished: the replay is the continue target')
    P.ev("TW.save.save({unlocked:['ch1'],best:{},resume:{}})"); P.ev("TW.game.startChapter('chT')")
    t.ok(P.ev('TW.game.progress().resume.chT.part') == 0, 'solo play writes the solo resume')
    t.ok(not P.errs, 'no console/page errors', P.errs or None)
    ctx.close()

# ================================================================ R11
def r11(t, br, base):
    ctx = br.new_context(**DESK); P = Page(ctx, base + '/index.html?debug=1')
    def frame(w): P.ev(f'__game.S().active={w}'); return P.ev('(__game.render(),JSON.parse(JSON.stringify(__game.frame())))')
    # ladder survives a stage regression (ch1 stage 1 = crate C1 at x ≥ 1470)
    P.ev("__game.start('ch1')"); P.ev('__game.S().obj.B1.on=true'); P.step(2)
    t.ok(P.ev('TW.game.hint().stage') == 1, 'ch1 stage 1 (crate)')
    P.step(8 * FPS); h1 = P.ev('TW.game.hint()')
    P.ev('__game.S().obj.C1.x=1480'); P.step(2); h2 = P.ev('TW.game.hint()')
    P.ev('__game.S().obj.C1.x=1300'); P.step(2); h3 = P.ev('TW.game.hint()')
    t.ok(h2['stage'] == 2 and h3['stage'] == 1 and h3['t'] >= h1['t'] and h3['level'] == h1['level'] == 2, 'stage goes 1 → 2 → back to 1: its ladder keeps its time and level (not reset to ①)', {'h1': h1, 'h2': h2, 'h3': h3})
    # restart of the same part keeps the ladder; a new part starts fresh
    P.ev("TW.game.startChapter('chT')"); P.step(61 * FPS); h = P.ev('TW.game.hint()')
    P.ev('TW.game.restart()'); hr = P.ev('TW.game.hint()')
    t.ok(h['level'] == 2 and hr['level'] == 2 and hr['t'] >= h['t'], 'part restart keeps the ladder (restart = "I am stuck", not back to ①)', {'before': h, 'after': hr})
    P.ev("__game.S().active=1"); P.tele(1, 194); P.action(); P.tele(0, 760); P.tele(1, 760); P.step(40)
    t.ok(P.ev('TW.game.hint().t') < 1 and P.ev('TW.game.hint().level') == 1, 'next part: fresh ladder')
    # talk stage in a memory part: teller / doer = the controlled character
    P.ev("""TW.parts.chT_m.__st=TW.parts.chT_m.stages;TW.parts.chT_m.stages=[{id:'MT',talk:true,teller:1,doer:0,done:()=>false,
      soft:{world:0,x:100,h:10},cue:{world:0,x:100,h:20},ring:{world:0,x:200,h:10}}]""")
    P.ev("TW.game.startChapter('chT',{part:1})")
    fs, fb = frame(1), frame(0)
    t.ok(10 in fs['cue'] and fb['cue'] == [], 'memory talk stage: ① shown when controlling the teller (sister), not the brother', {'sister': fs['cue'], 'brother': fb['cue']})
    P.ev("for(let i=0;i<4;i++)TW.emit('fail',{why:'t'})")
    fs, fb = frame(1), frame(0)
    t.ok(fb['ring'] == [0] and fs['ring'] == [], 'memory talk stage: ③ ring only for the doer (brother)', {'sister': fs['ring'], 'brother': fb['ring']})
    P.ev("TW.parts.chT_m.stages=TW.parts.chT_m.__st")
    t.ok(not P.errs, 'no console/page errors', P.errs or None)
    ctx.close()

# ================================================================ R12
def r12(t, br, base):
    ctx = br.new_context(**DESK); P = Page(ctx, base + '/index.html')
    ch = P.ev("TW.game.chapters().map(c=>[c.id,c.noDeath])")
    t.ok(['ch1', True] in ch and ['ch2', False] in ch, 'chapters(): noDeath per chapter (UI can hide the deaths line)', ch)
    P.ev("__game.start('ch1')"); P.tele(0, 2893); P.tele(1, 2894); P.step(420)
    end = P.ev("(__ev.filter(e=>e[0]==='chapterEnd').pop()||[])[1]")
    t.ok(end and end['noDeath'] is True and end['deaths'] == 0, "chapterEnd for ch1 carries noDeath:true", end)
    # save.js: a failed write (quota) must not make load() return the older stored value
    r = P.ev("""(()=>{const s=Storage.prototype.setItem;TW.save.save({unlocked:['ch1'],best:{},resume:{},difficulty:'normal'});
      Storage.prototype.setItem=function(){throw new Error('quota');};
      TW.save.save({unlocked:['ch1','ch2'],best:{},resume:{},difficulty:'easy'});const a=TW.save.load();Storage.prototype.setItem=s;return{d:a.difficulty,u:a.unlocked};})()""")
    t.ok(r == {'d': 'easy', 'u': ['ch1', 'ch2']}, 'save.js: after a failed write load() returns the in-memory value', r)
    t.ok(not P.errs, 'no console/page errors', P.errs or None)
    ctx.close()

TESTS = [(1, 'R1 dedupe per room / sender (t1)', r1), (2, 'R2 part crosses restart (t2)', r2), (3, 'R3 lever during reconnect (t3)', r3),
         (4, 'R4 prototype-safe network ids (t4)', r4), (5, 'R5 chapter clock / best time (t5)', r5), (6, 'R6 lost ready → released (t6)', r6),
         (7, 'R7 rejoin: same-world target + crates + no pause flash (t7)', r7), (8, 'R8 host blip → state reply', r8),
         (9, 'R9 missed exit → syncReq → exit', r9), (10, 'R10 solo vs online resume', r10), (11, 'R11 hint ladder fixes', r11),
         (12, 'R12 noDeath end data, save write failure', r12)]

def main():
    only = None
    if '--only' in sys.argv:
        only = {int(x) for x in sys.argv[sys.argv.index('--only') + 1].split(',')}
    port = free_port()
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f'http://127.0.0.1:{port}'; done = []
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
