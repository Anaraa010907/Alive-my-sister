#!/usr/bin/env python3
"""Adversarial Phase 1 QA tests for «Хоёр ертөнц» (QA stream, after the engine + UI streams' own suites).

Run:   python3 tests/qa/phase1_qa.py             (all)
       python3 tests/qa/phase1_qa.py --only 4,5  (a subset)
Starts its own http.server on a free port and drives headless Chrome (/usr/bin/google-chrome) with Playwright,
phone landscape 844x390 (touch, mobile, dpr 2) unless stated. Screenshots -> tests/qa/phase1_shots/,
results -> tests/qa/phase1_results.json. Reuses the page helpers of tests/qa/run_all.py.

 1 Resume: reload mid-part, then «Ганцаараа тоглох» (= continue) lands in the same part with the same seed and
   continues the saved clock (hidden chT part 1; the legacy ch2, whose puzzle answers depend on the seed);
   «Шилдэг» only for whole runs (began at part 0), not for a run started at a later part
 2 Progress v1 -> v2 without loss: odd v1 data, the UI's pre-engine difficulty key, idempotent reloads, extra
   fields survive later saves (part start, difficulty, a chapter end)
 3 Difficulty: easy ②30/③75 vs normal ②60/③120 on a stage with ①② data (chT T1); legacy ch1/ch2 stages keep the
   old ⇅ 5 s / ring 12 s on both; switching mid-stage, fail thresholds; the ladder carries across a restart of the
   same part, a new part starts fresh; online the guest follows the host (start, mid-game {t:'diff'}, own choice ignored)
 4 Reconnect: during a puzzle (overlay open through the reconnect; host solves while the guest is cut off;
   guest solves while its own channel is down) and during a part fade (the host's ready lost)
 5 Same-frame triggers: both players pull the same lever in the same frame (online memory part), solo ⇅ press
   on a pulled lever, both at the exit in the same frame -> one transition; online writes only resumeOnline
 6 No-death pull-back in ch1 (brother fall + drowning, sister fall): never a dissolve on any frame, never a death
   (event / count / sound), ≤ 3 s, each pull counts as a fail for the hint ladder (2 pulls -> ② on a ladder
   stage); noDeath chapters show no death count in the chapter list
 7 Memory part on two phones: both characters in world 0 and inside both cameras; solo ⇅ keeps the shared camera
 8 Debug overlay: off by default, ?debug=1 on, F3 toggles (also in a puzzle / paused), not persisted, near-miss URLs
 9 Wordless: zero canvas text in every play state (both worlds, dark/ghost map, hints ①-③ + ⇅ pulse, puzzle
   devices, fade, wait, memory, ending, paused, online); no letters in any ch2 puzzle overlay (clue, solve, fail,
   success); other visible DOM text during play is listed
10 Resize 844x390 -> 1280x720 -> portrait 390x844 (rotate overlay) -> 844x390: canvas, scale, controls, walking,
   puzzle overlay fit, pause/resume (solo and online pause sync)
11 Console errors: zero console.error / page errors over every page of this suite
"""
import json, os, socket, subprocess, sys, time, traceback
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from run_all import Page as QPage, WALK, WAIT, TELE, free_port, short   # noqa: E402

SHOTS = os.path.join(HERE, 'phase1_shots')
CHROME = '/usr/bin/google-chrome'
MOBILE = dict(viewport={'width': 844, 'height': 390}, has_touch=True, is_mobile=True, device_scale_factor=2)
DESK = dict(viewport={'width': 844, 'height': 390})
G = 190
FPS = 60
ALL_ERRS = []          # test 11

class Test:
    def __init__(self, num, name):
        self.num, self.name, self.checks, self.notes, self.error = num, name, [], [], None
    def ok(self, cond, msg, info=None):
        cond = bool(cond)
        print(('  PASS ' if cond else '  FAIL ') + msg + ('' if info is None else '  -> ' + short(info)), flush=True)
        self.checks.append({'ok': cond, 'msg': msg, 'info': None if info is None else short(info, 500)})
        return cond
    def note(self, msg):
        print('  .... ' + msg, flush=True); self.notes.append(msg)
    @property
    def status(self):
        return 'FAIL' if self.error or not all(c['ok'] for c in self.checks) else 'PASS'

EVENTS = ['part', 'progress', 'chapterStart', 'chapterEnd', 'hint', 'pull', 'death', 'fail', 'sync', 'onlineStart', 'difficulty', 'debug', 'pause']
HOOK = r"""(()=>{ if(window.__p1) return; window.__p1=true;
  window.__ev=[]; for(const n of %s) TW.on(n,d=>__ev.push([n,JSON.parse(JSON.stringify(d===undefined?null:d))]));
  window.__txt=[]; const P=CanvasRenderingContext2D.prototype;
  for(const f of ['fillText','strokeText']){const o=P[f];P[f]=function(t){__txt.push(String(t).slice(0,40));return o.apply(this,arguments);};}
  window.__sfx=[]; TW.sfxExt=TW.sfxExt||{};
  for(const n of ['death','jump','splash','callB','callS','fail']){const prev=TW.sfxExt[n];TW.sfxExt[n]=function(A,v){__sfx.push(n);if(prev)return prev.apply(this,arguments);};}
  window.__sent=[]; if(TW.net){const s=TW.net.send;TW.net.send=function(m){try{__sent.push(JSON.parse(JSON.stringify(m)));}catch(e){} return s.apply(TW.net,arguments);};}
  window.__buf=null;   // same-frame tests: hold incoming net messages, then replay them
  window.__hold=()=>{if(__buf)return;__buf=[];TW.net.off('message',__game.onNet);window.__bufFn=(m,f)=>__buf.push([m,f]);TW.net.on('message',__bufFn);};
  window.__flush=()=>{if(!__buf)return 0;TW.net.off('message',__bufFn);TW.net.on('message',__game.onNet);const b=__buf;__buf=null;for(const [m,f] of b)__game.onNet(m,f);return b.length;};
})()""" % json.dumps(EVENTS)

ST = r"""(()=>{const S=__game.S(),C=__game.CHAP();return{ch:C&&C.id,part:S.partIndex,pid:S.partId,mode:S.mode,memory:S.memory,seed:S.seed,chSeed:S.chSeed,
  diff:S.difficulty,role:S.role,net:S.netMode,deaths:S.deaths,pulls:S.pulls,fails:S.fails,paused:S.paused,active:S.active,stage:S.stage,
  fade:S.fade?{a:+S.fade.a.toFixed(3),dir:S.fade.dir,col:S.fade.col}:null,
  b:[+S.chars[0].x.toFixed(1),+(S.chars[0].y+S.chars[0].h).toFixed(1)],s:[+S.chars[1].x.toFixed(1),+(S.chars[1].y+S.chars[1].h).toFixed(1)]};})()"""

# visible letters in a subtree (digits and signs allowed) — same rule as tests/ui/test_phase1.py
VIS_TEXT = r"""(sel) => {
  const root = document.querySelector(sel), out = [];
  if (!root) return ['<no ' + sel + '>'];
  const hiddenEl = x => { for (; x && x !== document.body; x = x.parentElement) {
      const cs = getComputedStyle(x), r = x.getBoundingClientRect();
      if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return true;
      if (r.width <= 1 || r.height <= 1) return true;
      if (cs.clipPath === 'inset(50%)' || cs.clip === 'rect(0px, 0px, 0px, 0px)') return true; }
    return false; };
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    const t = n.nodeValue.trim();
    if (!t || !/[A-Za-zА-Яа-яЁёӨөҮү]/.test(t)) continue;
    if (!hiddenEl(n.parentElement)) out.push(t);
  }
  return out;
}"""
MENUS = '.twui-title,.twui-chapters,.twui-lobby,.twui-pause,.twui-end,.twui-peerleft,.twui-rotate,#twpz'
DOM_TEXT = r"""(menus) => {
  // size is checked on the text's own element only: UI roots that hold position:fixed children are 0x0
  const out = [], hiddenEl = x => { const r0 = x.getBoundingClientRect(); if (r0.width <= 1 || r0.height <= 1) return true;
    for (; x && x !== document.body; x = x.parentElement) { const cs = getComputedStyle(x);
      if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < 0.05) return true;
      if (cs.clipPath === 'inset(50%)' || cs.clip === 'rect(0px, 0px, 0px, 0px)') return true; } return false; };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { const t = n.nodeValue.trim(), p = n.parentElement;
    if (!t || !/[A-Za-zА-Яа-яЁёӨөҮү]/.test(t) || !p || p.closest('script,style,video') || p.closest(menus)) continue;
    if (!hiddenEl(p)) out.push((p.className || p.tagName) + ': ' + t.slice(0, 60)); }
  return out; }"""

class P(QPage):
    def __init__(self, pg, tag=''):
        super().__init__(pg); self.tag = tag
    def st(self): return self.ev(ST)
    def frame(self): return self.ev('(__game.render(),JSON.parse(JSON.stringify(__game.frame())))')
    def events(self, name=None): return self.ev("n=>__ev.filter(e=>!n||e[0]===n)", name)
    def clear(self): self.ev('__ev.length=0')
    def tele(self, ci, x, keep=False):
        return self.ev(r"""([ci,x,keep])=>{const S=__game.S(),c=S.chars[ci];c.x=x;c.y=TW.G-c.h;c.vx=0;c.vy=0;c.onGround=true;c.snap=true;if(!keep)c.cp=x;c.stillT=0;__game.update(2);return{x:+c.x.toFixed(1)};}""", [ci, x, keep])
    def waitfn(self, js, timeout=6000):
        try:
            self.pg.wait_for_function(js, timeout=timeout); return True
        except Exception:
            return False
    def close_overlay(self):          # works in touch and desktop contexts
        self.ev("document.querySelector('#twpz .x').click()")
    def until_level(self, lv, maxf):
        return self.ev("([lv,m])=>{const g=__game;for(let i=0;i<m;i++){const h=g.S().hint;if(h&&h.level>=lv)return +h.t.toFixed(2);g.update(1);}return null;}", [lv, maxf])

def watch(pg, tag, errs):
    def on_console(m):
        if m.type != 'error': return
        url = (m.location or {}).get('url', '') if hasattr(m, 'location') else ''
        if 'favicon' in url: return
        errs.append(f'{tag} console.error: {m.text}')
    pg.on('console', on_console)
    pg.on('pageerror', lambda e: errs.append(f'{tag} pageerror: {e}'))

def open_page(ctx, url, tag, errs, intro_seen=True):
    pg = ctx.new_page(); watch(pg, tag, errs)
    pg.goto(url)
    pg.wait_for_function('window.__game && window.TW && TW.ui && document.querySelector(".twui-title")')
    if intro_seen: pg.evaluate("localStorage.setItem('tw.introSeen','1')")
    pg.evaluate(HOOK); pg.evaluate('__game.pause(true)')
    return P(pg, tag)

def reload(Pg):
    Pg.pg.reload(); Pg.pg.wait_for_function('window.__game && window.TW && TW.ui && document.querySelector(".twui-title")')
    Pg.ev(HOOK); Pg.ev('__game.pause(true)')

def shot(t, Pg, name):
    os.makedirs(SHOTS, exist_ok=True)
    try: Pg.ev('__game.render()')
    except Exception: pass
    Pg.pg.screenshot(path=os.path.join(SHOTS, name + '.png'))

def pair(br, base, opts=MOBILE, extra='', errs=None):
    """two pages in one context, joined over ?net=local; A = host (brother), B = guest (sister)"""
    ctx = br.new_context(**opts)
    url = base + '/index.html?net=local' + extra
    A = open_page(ctx, url, 'A', errs); B = open_page(ctx, url, 'B', errs)
    code = A.ev('TW.net.create()'); B.ev('c=>TW.net.join(c)', code)
    A.waitfn('TW.net.peer()!=null', 8000)
    A.ev('TW.net.setInfo({role:0,at:"game"})'); B.ev('TW.net.setInfo({role:1,at:"game"})')
    A.pg.wait_for_timeout(200)
    return ctx, A, B, code

def puppet_at(Pg, ci, x):
    return Pg.waitfn(f"(()=>{{const c=__game.S().chars[{ci}];return c.remote&&Math.abs(c.remote.x-{x})<3;}})()", 4000)

def chT_finish_from(Pg, part):
    """solo chT from `part` to the chapter end (memory lever LM, then lever LC + drawbridge, meet exit)"""
    if part == 0: chT_to_part1(Pg)
    if part <= 1:
        Pg.ev('__game.S().active=0'); Pg.tele(0, 256); Pg.action(); Pg.tele(0, 440); Pg.tele(1, 440); Pg.step(80)
    Pg.ev('__game.S().active=1'); Pg.tele(1, 194); Pg.action(); Pg.step(100); Pg.tele(0, 634); Pg.tele(1, 634); Pg.step(420)

def chT_to_part1(Pg):
    """solo chT: sister lever LA -> gate GA, both at the exit, through the white fade into the memory part"""
    Pg.ev('__game.S().active=1'); Pg.tele(1, 194); Pg.action(); Pg.step(5)
    Pg.tele(0, 760); Pg.tele(1, 760); Pg.step(80)

# ================================================================ 1 resume
def t_resume(t, br, base):
    errs = []
    ctx = br.new_context(**MOBILE)
    A = open_page(ctx, base + '/index.html?debug=1', 'resume', errs)
    A.ev("TW.game.startChapter('chT')"); chT_to_part1(A)
    A.ev('__game.S().active=0'); A.tele(0, 256); A.action(); A.step(5)    # mid-part progress: brother pulls LM
    b = A.st(); lm = A.ev('__game.S().obj.LM.on'); res = A.ev('TW.game.progress().resume.chT')
    t.ok(b['part'] == 1 and b['pid'] == 'chT_m' and lm and res and res.get('part') == 1, 'setup: chT part 1 (memory) reached through the fade, lever LM pulled, resume saved', {'st': b, 'resume': res})
    reload(A)
    cap = A.ev("(document.getElementById('twui-cont')||{}).textContent||''")
    t.ok('2/3' in cap, 'after reload the title caption names the part to continue (2/3)', cap)
    A.pg.tap('.twui-title [data-act=solo]')
    a = A.st(); lm2 = A.ev('__game.S().obj.LM.on'); cs = A.events('chapterStart')
    t.ok(a['ch'] == 'chT' and a['part'] == 1 and a['pid'] == 'chT_m' and a['mode'] == 'play', '«Ганцаараа тоглох» lands in the same part (chT part 1, chT_m)', a)
    t.ok(not lm2, 'the part restarts from its beginning (resume is part level: LM back off)', lm2)
    t.ok(a['chSeed'] == b['chSeed'] and a['seed'] == b['seed'], 'same seed after the reload (chapter seed and part seed)',
         {'before': [b['chSeed'], b['seed']], 'after': [a['chSeed'], a['seed']], 'resume entry': res, 'startChapter opts': cs[-1:] and cs[-1][1]})
    ta = A.ev('__game.S().time'); wh = A.ev('__game.S().whole')
    t.ok(res.get('seed') == b['chSeed'] and isinstance(res.get('time'), (int, float)) and abs(ta - res['time']) < 0.1 and wh,
         'the resume entry stores seed + elapsed time; the resumed run continues that clock (still a whole run: it began at part 0)', {'entry': res, 'clock now': ta, 'whole': wh})
    # finish the resumed run -> «Шилдэг» recorded (whole run), with the carried clock
    A.ev('__game.S().active=0'); A.tele(0, 256); A.action(); A.tele(0, 440); A.tele(1, 440); A.step(80)
    A.ev('__game.S().active=1'); A.tele(1, 194); A.action(); A.step(100); A.tele(0, 634); A.tele(1, 634); A.step(420)
    e1 = A.events('chapterEnd'); b1 = A.ev('TW.game.progress().best.chT')
    t.ok(e1 and e1[-1][1]['whole'] and b1 and b1['time'] >= round(res['time']) and 'chT' not in A.ev('TW.game.progress().resume'),
         'finishing the resumed whole run records «Шилдэг» with the carried clock; resume cleared', {'end': e1[-1:] and {k: e1[-1][1][k] for k in ('time', 'whole', 'noDeath')}, 'best': b1})
    # a run started straight at part 2 (no resume there) is not whole: no «Шилдэг», even if faster
    A.ev("TW.game.startChapter('chT',{part:2})"); t0 = A.ev('__game.S().time')
    A.ev('__game.S().active=1'); A.tele(1, 194); A.action(); A.step(100); A.tele(0, 634); A.tele(1, 634); A.step(420)
    e2 = A.events('chapterEnd'); b2 = A.ev('TW.game.progress().best.chT')
    t.ok(t0 == 0 and e2 and e2[-1][1]['whole'] is False and b2 == b1 and e2[-1][1]['time'] < b1['time'],
         'a run started at part 2 is not whole: faster, but «Шилдэг» unchanged', {'end time': e2[-1:] and round(e2[-1][1]['time'], 1), 'best': b2})
    # legacy ch2: the seed decides every puzzle answer
    A.ev("TW.game.startChapter('ch2')"); A.ev('__game.S().active=1'); A.tele(1, 1494); A.action()
    q1 = A.ev("__game.S().pzData.PZ1&&__game.S().pzData.PZ1.seq"); s1 = A.st(); A.close_overlay()
    reload(A)
    A.pg.tap('.twui-title [data-act=solo]')
    s2 = A.st(); A.ev('__game.S().active=1'); A.tele(1, 1494); A.action()
    q2 = A.ev("__game.S().pzData.PZ1&&__game.S().pzData.PZ1.seq"); A.close_overlay()
    t.ok(s2['ch'] == 'ch2' and s2['part'] == 0, 'ch2 (legacy, one part): continue after a reload restarts ch2', s2)
    t.ok(s2['seed'] == s1['seed'] and q1 == q2, 'ch2: same seed -> the clue the player already read still matches (PZ1 symbols)',
         {'seed': [s1['seed'], s2['seed']], 'PZ1 before': q1, 'after': q2})
    t.ok(not errs, 'no console/page errors', errs or None)
    ALL_ERRS.extend(errs); ctx.close()

# ================================================================ 2 progress v1 -> v2
def t_migrate(t, br, base):
    errs = []
    ctx = br.new_context(**MOBILE)
    A = open_page(ctx, base + '/index.html', 'migrate', errs)
    v1 = {'unlocked': ['ch2', 'ch1', 'ch9'], 'best': {'ch1': {'time': 321, 'deaths': 2}, 'ch2': {'time': 900, 'deaths': 0, 'note': 'старый'}},
          'stats': {'plays': 7, 'nested': {'a': [1, 2, {'b': None}]}}, 'player': 'p1'}
    A.ev("v=>{localStorage.setItem('tw.progress',JSON.stringify(v));localStorage.setItem('tw.ui.difficulty','easy');}", v1)
    reload(A)
    pr = A.ev('TW.game.progress()'); raw = json.loads(A.ev("localStorage.getItem('tw.progress')")); key = A.ev("localStorage.getItem('tw.ui.difficulty')")
    lost = [k for k in v1 if k not in pr or (k != 'unlocked' and pr[k] != v1[k])]
    t.ok(pr['v'] == 2 and pr['unlocked'] == v1['unlocked'] and not lost and pr['resume'] == {},
         'v1 with odd data -> v2 keeps every field (order of unlocked, unknown chapter ids, nested extras, non-ASCII text)', {'lost': lost, 'progress': pr})
    t.ok(raw == pr, 'stored in place as v2 (tw.progress) and equal to progress()', raw)
    t.ok(pr['difficulty'] == 'easy' and key is None, "the UI's pre-engine difficulty key (tw.ui.difficulty) is handed to the engine once and removed", {'difficulty': pr['difficulty'], 'key': key})
    ch = A.ev("TW.game.chapters().map(c=>[c.id,c.best])")
    t.ok(['ch1', v1['best']['ch1']] in ch and ['ch2', v1['best']['ch2']] in ch, 'chapters() shows the migrated best records', ch)
    reload(A); reload(A)
    t.ok(json.loads(A.ev("localStorage.getItem('tw.progress')")) == raw, 'two more reloads change nothing (idempotent)')
    # later saves keep everything
    A.ev("TW.game.startChapter('ch1')"); A.ev("TW.game.setDifficulty('normal')")
    A.ev("TW.game.startChapter('chT')"); chT_finish_from(A, 0)     # a whole run: records «Шилдэг»
    end = A.events('chapterEnd'); pr2 = A.ev('TW.game.progress()')
    keep = all(pr2.get(k) == v1[k] for k in ('stats', 'player')) and pr2['best']['ch1'] == v1['best']['ch1'] and pr2['best']['ch2'] == v1['best']['ch2']
    t.ok(end and keep and pr2['unlocked'][:3] == v1['unlocked'] and 'chT' in pr2['best'] and pr2['difficulty'] == 'normal',
         'after a part start (resume), setDifficulty and a chapter end the v1 data is still all there', pr2)
    # v1 without ch1
    A.ev("localStorage.setItem('tw.progress',JSON.stringify({unlocked:['ch2'],best:{ch2:{time:5,deaths:1}}}))"); reload(A)
    p3 = A.ev('TW.game.progress()')
    t.ok(p3['unlocked'] == ['ch1', 'ch2'] and p3['best'] == {'ch2': {'time': 5, 'deaths': 1}}, 'v1 without ch1: ch1 added, nothing else changed', p3)
    t.ok(not errs, 'no console/page errors', errs or None)
    ALL_ERRS.extend(errs); ctx.close()

# ================================================================ 3 difficulty
def t_difficulty(t, br, base):
    errs = []
    ctx = br.new_context(**DESK)
    A = open_page(ctx, base + '/index.html?debug=1', 'diff', errs)
    A.ev("TW.debug.toggle(false)")
    # stages WITH ①② data (chT stage T1: soft / cue / ring): the 30/75 vs 60/120 ladder
    res = {}
    for d in ('normal', 'easy'):
        A.ev(f"TW.game.setDifficulty('{d}');TW.game.startChapter('chT')")
        h = A.ev('TW.game.hint()')
        res[d] = (A.until_level(2, 5000), A.until_level(3, 9000), h['id'], h['legacy'])
    n2, n3, nid, nleg = res['normal']; e2, e3, _, _ = res['easy']
    t.ok(nid == 'T1' and nleg is False and n2 and 59.9 <= n2 <= 60.1 and n3 and 119.9 <= n3 <= 120.1, f'chT T1 (has ①② data) normal: ② at {n2} s, ③ at {n3} s (60 / 120)', res['normal'])
    t.ok(e2 and 29.9 <= e2 <= 30.1 and e3 and 74.9 <= e3 <= 75.1, f'chT T1 easy: ② at {e2} s, ③ at {e3} s (30 / 75)', res['easy'])
    # legacy stages (ch1 / ch2: only stage.hint): the old early help on both difficulties
    leg = {}
    for ch in ('ch1', 'ch2'):
        for d in ('normal', 'easy'):
            A.ev(f"TW.game.setDifficulty('{d}');TW.game.startChapter('{ch}')")
            l2 = A.until_level(2, 600); A.ev('__game.S().active=0'); f2 = A.frame()
            l3 = A.until_level(3, 900)
            ring = A.ev("(()=>{const S=__game.S(),h=__game.CH().stages[S.stage].hint(S);S.active=h.world;__game.render();const r=__game.frame().ring.slice();S.active=0;return{w:h.world,ring:r};})()")
            leg[f'{ch}/{d}'] = {'②': l2, '③': l3, 'swapHint': f2['swapHint'], 'ring': ring, 'legacy': A.ev('TW.game.hint().legacy')}
    ok_leg = all(v['legacy'] and v['②'] and 4.9 <= v['②'] <= 5.1 and v['③'] and 11.9 <= v['③'] <= 12.1 and v['ring']['ring'] == [v['ring']['w']] for v in leg.values())
    t.ok(ok_leg, 'legacy ch1 / ch2 stages (no ①② data): ⇅ level at 5 s, ring at 12 s, on easy and normal alike', leg)
    t.ok(leg['ch1/normal']['swapHint'] and leg['ch1/easy']['swapHint'], 'ch1: at 5 s the ⇅ pulse points to the other world (desktop: drawn arrows)', {k: v['swapHint'] for k, v in leg.items()})
    # switch mid-stage (ladder stage)
    A.ev("TW.game.setDifficulty('normal');TW.game.startChapter('chT')"); A.step(40 * FPS)
    l40 = A.ev('TW.game.hint().level')
    A.ev("TW.game.setDifficulty('easy')"); A.step(1); l41 = A.ev('TW.game.hint()')
    m3 = A.until_level(3, 3000)
    A.ev("TW.game.setDifficulty('normal')"); A.step(5); l80 = A.ev('TW.game.hint().level')
    t.ok(l40 == 1 and l41['level'] == 2 and m3 and 74.9 <= m3 <= 75.1 and l80 == 3,
         'chT: switching to easy at 40 s raises the running ladder to ② at once and ③ at 75 s; back to normal never lowers it', {'40s': l40, 'after switch': l41, '③ at': m3, 'normal again': l80})
    # fail thresholds do not depend on the difficulty
    fl = {}
    for d in ('easy', 'normal'):
        A.ev(f"TW.game.setDifficulty('{d}');TW.game.startChapter('chT')")
        A.ev("TW.emit('fail',{why:'qa'})"); a1 = A.ev('TW.game.hint().level'); A.ev("TW.emit('fail',{why:'qa'})"); a2 = A.ev('TW.game.hint().level')
        A.ev("TW.emit('fail',{why:'qa'});TW.emit('fail',{why:'qa'})"); a4 = A.ev('TW.game.hint().level'); fl[d] = [a1, a2, a4]
    t.ok(fl['easy'] == fl['normal'] == [1, 2, 3], 'fails: 1 -> ①, 2 -> ②, 4 -> ③ on both difficulties', fl)
    # the ladder is kept per stage across a restart of the SAME part; a new part starts fresh
    A.ev("TW.game.setDifficulty('normal');TW.game.startChapter('chT')"); A.step(40 * FPS); A.ev("TW.emit('fail',{why:'qa'})")
    h0 = A.ev('TW.game.hint()'); c0 = A.ev('__game.S().time')
    A.ev('TW.game.restart()'); A.step(1); h1 = A.ev('TW.game.hint()'); c1 = A.ev('__game.S().time')
    t.ok(h1['id'] == 'T1' and abs(h1['t'] - h0['t']) < 0.1 and h1['fails'] == h0['fails'] == 1 and abs(c1 - c0) < 0.1,
         'restart of the same part: the stage ladder (t, fails) and the chapter clock carry over', {'before': h0, 'after': h1, 'clock': [c0, c1]})
    chT_to_part1(A); h2 = A.ev('TW.game.hint()')
    t.ok(A.ev('__game.S().partIndex') == 1 and h2['id'] == 'M1' and h2['t'] < 1.5 and h2['fails'] == 0, 'a new part starts with a fresh ladder', h2)
    ctx.close()
    # online: the guest follows the host (ladder stage chT T1)
    ctx, A, B, code = pair(br, base, DESK, '&debug=1', errs)
    A.ev("TW.game.setDifficulty('normal')"); B.ev("TW.game.setDifficulty('normal')")
    A.ev("TW.game.startOnline('chT',{difficulty:'easy'})")
    B.waitfn("__game.S().netMode==='online'&&__game.CHAP().id==='chT'")
    sb = B.st(); st = A.ev("__sent.find(m=>m.t==='start')")
    t.ok(st and st.get('difficulty') == 'easy' and sb['diff'] == 'easy' and B.ev('TW.game.progress().difficulty') == 'normal',
         "host chose easy in the room: {t:'start', difficulty:'easy'}; guest session easy, guest's saved preference untouched", {'start': st, 'guest': sb['diff']})
    g2 = B.until_level(2, 3000)
    t.ok(g2 and 29.9 <= g2 <= 30.1, f"guest's own hint ladder uses the host's easy: ② at {g2} s", g2)
    A.ev("TW.game.setDifficulty('normal')")
    ok = B.waitfn("__game.S().difficulty==='normal'", 3000)
    dmsg = A.ev("__sent.filter(m=>m.t==='diff').map(m=>m.d)")
    t.ok(ok and dmsg == ['normal'], "host switches to normal mid-game -> {t:'diff'} -> guest session normal", {'diff msgs': dmsg})
    g3 = B.until_level(3, 7000)      # ③ comes at 120 s on normal (it would be 75 s on easy)
    t.ok(g3 and 119.9 <= g3 <= 120.1, f"after the host's switch the guest's running ladder uses normal: ③ at {g3} s (not 75)", g3)
    B.ev("TW.game.setDifficulty('easy')"); B.step(2); A.pg.wait_for_timeout(400)
    t.ok(B.ev('__game.S().difficulty') == 'normal' and A.ev('__game.S().difficulty') == 'normal' and B.ev("__sent.filter(m=>m.t==='diff').length") == 0,
         "the guest's own setDifficulty mid-game changes neither session and sends nothing (only its saved preference)",
         {'guest session': B.ev('__game.S().difficulty'), 'guest pref': B.ev('TW.game.progress().difficulty')})
    t.ok(not errs, 'no console/page errors', errs or None)
    ALL_ERRS.extend(errs); ctx.close()

# ================================================================ 4 reconnect
CUT = "TW.net.off('message',__game.onNet)"       # incoming messages lost (a real channel drop loses both ways)
UNCUT = "TW.net.on('message',__game.onNet)"
SPLIT_NOW = r"""([pid,code])=>{const d=__game.S().pzData[pid];const ks=[...document.querySelectorAll('#twpz .twpzb-key')];
  for(const p of d.need){const k=ks.find(e=>+e.dataset.s===code[p]);if(!k)return 'nokey';k.click();}
  document.querySelector('#twpz .twpzb-go').click();return{on:__game.S().obj[pid].on,connected:TW.net.connected};}"""
SYMS_NOW = r"""(seq)=>{for(const s of seq){const k=document.querySelector('#twpz .twpz-key[data-sym="'+s+'"]');if(!k)return 'nokey';k.click();}
  document.querySelector('#twpz .twpz-btn--go').click();return{on:__game.S().obj.PZ1.on,connected:TW.net.connected};}"""

def t_reconnect(t, br, base):
    errs = []
    ctx, A, B, code = pair(br, base, MOBILE, '', errs)
    A.ev("TW.game.startOnline('ch2')"); B.waitfn("__game.S().netMode==='online'&&__game.CH().id==='ch2'")
    # (1) the guest's overlay is open through the whole reconnect, then she solves
    A.tele(0, 1463); B.tele(1, 1494); A.step(15); B.step(15); A.pg.wait_for_timeout(300)
    A.action(); seq = A.carved(); A.close_overlay()
    B.action(); zb = B.pz(); B.clear()
    B.ev('TW.net._drop()')
    sy = B.waitfn("__ev.some(e=>e[0]==='sync')", 9000)
    still = B.pz()
    r = B.ev(SYMS_NOW, seq)
    g1 = A.waitfn('__game.S().obj.G1.on', 4000)
    t.ok(zb and zb['id'] == 'PZ1' and sy and still and still['id'] == 'PZ1' and r['on'] and g1,
         "reconnect during a puzzle: B's PZ1 overlay stays usable through drop -> syncReq -> sync; B solves -> G1 opens on A",
         {'overlay before': zb, 'after sync': still, 'solve': r, 'A G1': g1})
    # (2) the host solves while the guest is cut off -> the guest gets its gate from the sync
    A.tele(0, 2873); B.tele(1, 2874); A.step(15); B.step(15); A.pg.wait_for_timeout(300)
    A.action(); B.action(); dA = A.ev('__game.S().pzData.PZ3A'); dB = B.ev('__game.S().pzData.PZ3B')
    B.ev(CUT); B.clear()
    ra = A.ev(SPLIT_NOW, ['PZ3A', dB['code']]); A.pg.wait_for_timeout(400)
    lost = not B.ev('__game.S().obj.G3B.on')
    B.ev(UNCUT); B.ev('TW.net._drop()')
    sy = B.waitfn("__ev.some(e=>e[0]==='sync')", 9000); B.step(2)
    t.ok(ra['on'] and lost and sy and B.ev('__game.S().obj.G3B.on'),
         "host solves PZ3A while B is cut off (trig lost) -> after B's reconnect the sync opens G3B on B", {'A solve': ra, 'lost on B': lost, 'sync': sy, 'B G3B': B.ev('__game.S().obj.G3B.on')})
    # (3) the guest solves while its own channel is down (TW.net.connected false)
    B.clear(); A.clear()
    B.ev('TW.net._drop()')
    rb = B.ev(SPLIT_NOW, ['PZ3B', dA['code']])
    sy = B.waitfn("__ev.some(e=>e[0]==='sync')", 9000)
    g3a = A.waitfn('__game.S().obj.G3A.on', 4000)
    B.step(250); B.action(); retry = B.pz()
    t.ok(rb['on'] and not rb['connected'] and sy and g3a,
         "guest solves PZ3B while its channel is reconnecting -> the brother's gate G3A must still open on A after the reconnect",
         {'B solve': rb, 'sync': sy, 'A G3A': A.ev('__game.S().obj.G3A.on'), 'A PZ3B': A.ev('__game.S().obj.PZ3B.on'),
          'B sent': B.ev("__sent.slice(-6).map(m=>m.t)"), 'B can retry': retry})
    shot(t, A, '04_reconnect_split_A'); shot(t, B, '04_reconnect_split_B')
    ctx.close()
    # (4) reconnect during a part fade: the host's {t:'ready'} is lost
    ctx, A, B, code = pair(br, base, MOBILE, '&debug=1', errs)
    A.ev("TW.game.startOnline('chT')"); B.waitfn("__game.S().netMode==='online'&&__game.CHAP().id==='chT'")
    B.tele(1, 194); B.action(); A.waitfn('__game.S().obj.GA.on', 3000)
    A.tele(0, 760); B.tele(1, 760); B.step(15); puppet_at(A, 1, 760); A.step(2)
    tr = B.waitfn("__game.S().mode==='trans'", 3000)
    B.ev(CUT); B.step(40)                                            # guest: fade done -> wait, its ready reaches the host
    A.waitfn('__game.NET.ready[1]===true', 4000); A.step(40)         # host plays part 1; its ready is lost on B
    A.pg.wait_for_timeout(300)
    before = {'A': A.st()['mode'], 'B': B.st()['mode'], 'B go': B.ev('__game.NET.go')}
    B.ev(UNCUT); B.clear(); B.ev('TW.net._drop()')
    sy = B.waitfn("__ev.some(e=>e[0]==='sync')", 9000)
    B.step(60); sb = B.st(); sa = A.st()
    t.ok(tr and sy and sa['mode'] == 'play' and sb['mode'] == 'play' and sb['part'] == 1 and not (sb['fade'] and sb['fade']['a'] >= 0.99),
         'reconnect during a part fade (host ready lost): after the sync the guest plays part 1 too (not stuck behind the faded screen)',
         {'before': before, 'sync': sy, 'A': [sa['mode'], sa['part']], 'B': [sb['mode'], sb['part'], sb['fade']], 'B go': B.ev('__game.NET.go'), 'B sync ev': B.events('sync')})
    shot(t, B, '04_reconnect_fade_B')
    t.ok(not errs, 'no console/page errors', errs or None)
    ALL_ERRS.extend(errs); ctx.close()

# ================================================================ 5 same-frame triggers
RIPPLES = r"""(()=>{const S=__game.S(),g=S.obj.GM,l=S.obj.LM;return{gate:S.ripples.filter(r=>r.big&&Math.abs(r.x-(g.x+7))<1&&Math.abs(r.y-110)<1).length,
  lever:S.ripples.filter(r=>!r.big&&r.c==='208,52,58'&&Math.abs(r.x-l.x)<1).length,LM:l.on,GM:g.on,p:+g.p.toFixed(2)}})()"""

def t_sameframe(t, br, base):
    errs = []
    ctx, A, B, code = pair(br, base, MOBILE, '&debug=1', errs)
    A.ev("TW.game.startOnline('chT',{part:1})"); B.waitfn("__game.S().netMode==='online'&&__game.S().partIndex===1")
    A.tele(0, 256); B.tele(1, 254); A.step(15); B.step(15); puppet_at(A, 1, 254); puppet_at(B, 0, 256); A.step(2); B.step(2)
    A.ev('__sent.length=0'); B.ev('__sent.length=0')
    A.ev('__hold()'); B.ev('__hold()')                                   # neither sees the other's trig before pressing
    A.ev('__game.latch.action=true;__game.update(1)'); B.ev('__game.latch.action=true;__game.update(1)')
    ra0, rb0 = A.ev(RIPPLES), B.ev(RIPPLES)
    A.pg.wait_for_timeout(400)
    fr0 = [A.ev('__game.NET.foreign|0'), B.ev('__game.NET.foreign|0'), A.ev('__game.S().netDup'), B.ev('__game.S().netDup')]
    na, nb = A.ev('__flush()'), B.ev('__flush()')
    fr1 = [A.ev('__game.NET.foreign|0'), B.ev('__game.NET.foreign|0'), A.ev('__game.S().netDup'), B.ev('__game.S().netDup')]
    A.step(3); B.step(3)
    ra1, rb1 = A.ev(RIPPLES), B.ev(RIPPLES)
    sa = A.ev("__sent.filter(m=>m.t==='trig').map(m=>m.id+(m.src?'*':''))"); sb = B.ev("__sent.filter(m=>m.t==='trig').map(m=>m.id+(m.src?'*':''))")
    t.ok(ra0['LM'] and ra0['GM'] and rb0['LM'] and rb0['GM'] and na >= 1 and nb >= 1, 'both pull LM in the same frame (memory part, each before seeing the other): lever + gate on, on both pages',
         {'A': ra0, 'B': rb0, 'held msgs': [na, nb]})
    t.ok(ra1['gate'] == ra0['gate'] == 1 and rb1['gate'] == rb0['gate'] == 1 and ra1['lever'] == 1 and rb1['lever'] == 1 and fr0 == fr1,
         "the partner's late trig reaches the engine (not dropped as foreign / duplicate) and is ignored: one gate ripple and one lever ripple per page",
         {'A': ra1, 'B': rb1, 'foreign/dup before': fr0, 'after': fr1})
    t.ok(sorted(sa) == ['GM', 'LM*'] and sorted(sb) == ['GM', 'LM*'], 'each page sent exactly one trig for the gate and one for the lever', {'A': sa, 'B': sb})
    A.step(90); B.step(90)
    t.ok(A.ev(RIPPLES)['p'] >= 1 and B.ev(RIPPLES)['p'] >= 1, 'the gate opens normally on both pages')
    # both at the exit in the same frame -> one transition
    A.clear(); B.clear(); A.ev('__sent.length=0')
    A.tele(0, 440); B.tele(1, 440); B.step(15); puppet_at(A, 1, 440)
    A.step(1); A.step(1)
    B.waitfn("__game.S().mode==='trans'", 3000); A.step(40); B.step(40)
    A.waitfn('__game.NET.ready[2]===true', 4000); A.step(1); B.waitfn('__game.NET.go===2', 4000); B.step(1)
    A.step(30); B.step(30)
    pm = A.ev("__sent.filter(m=>m.t==='part').map(m=>m.i)")
    t.ok(pm == [2] and [e[1]['index'] for e in A.events('part')] == [2] and [e[1]['index'] for e in B.events('part')] == [2] and B.ev("__sent.filter(m=>m.t==='part').length") == 0,
         "both stand in the exit: the host sends one {t:'part', i:2}; one 'part' event per page; the guest never decides an exit",
         {'host part msgs': pm, 'A part ev': A.events('part'), 'B part ev': B.events('part')})
    pa, pb = A.ev('TW.game.progress()'), B.ev('TW.game.progress()')
    t.ok(pa['resume'] == {} and pb['resume'] == {} and pa.get('resumeOnline', {}).get('chT', {}).get('part') == 2 and pb.get('resumeOnline', {}).get('chT', {}).get('part') == 2
         and A.ev('TW.game.resumeTarget()') == {'id': 'ch1', 'part': 0},
         'online play writes only resumeOnline (part 2 on both pages); the solo «Үргэлжлүүлэх» target is untouched', {'A': {k: pa.get(k) for k in ('resume', 'resumeOnline')}, 'B': {k: pb.get(k) for k in ('resume', 'resumeOnline')}})
    ctx.close()
    # solo: ⇅ and press the lever the brother just pulled
    ctx = br.new_context(**MOBILE)
    S = open_page(ctx, base + '/index.html?debug=1', 'solo', errs)
    S.ev("TW.game.startChapter('chT',{part:1})"); S.tele(0, 256); S.tele(1, 254)
    S.action(); r0 = S.ev(RIPPLES)
    S.ev('__game.latch.switch=true;__game.update(1)'); S.ev('__game.S().chars[1].actCd=0'); S.action(); S.step(2); r1 = S.ev(RIPPLES)
    t.ok(r0['GM'] and r0['gate'] == 1 and r1['gate'] == 1 and r1['lever'] == 1 and S.ev('__game.S().active') == 1,
         'solo memory: brother pulls LM, ⇅, sister presses ◎ at the same lever -> no second trigger (a call instead)', {'after brother': r0, 'after sister': r1})
    t.ok(not errs, 'no console/page errors', errs or None)
    ALL_ERRS.extend(errs); ctx.close()

# ================================================================ 6 ch1 no-death pull-back
PULL_RUN = r"""([ci,maxWalk,dir])=>{const g=__game,S=g.S(),c=S.chars[ci],k=ci?'s':'b';
  const lvl0=TW.game.hint().level,f0=TW.game.hint().fails;
  if(dir>0)g.T.right=true;let i=0;for(;i<maxWalk&&!c.pull;i++){g.update(1);if(c.dying>0)break;}g.T.right=false;
  if(!c.pull)return{pulled:false,dying:c.dying>0,x:+c.x.toFixed(1)};
  const o={pulled:true,why:c.pull.why,frames:0,drawnAll:true,ringAll:true,deathParts:0,flash:0,dying:0,deaths:S.deaths};
  while(c.pull&&o.frames<400){g.update(1);g.render();const f=g.frame();o.frames++;
    if(f.chars.indexOf(k)<0)o.drawnAll=false;if(c.pull&&f.pull.indexOf(ci)<0)o.ringAll=false;
    o.deathParts=Math.max(o.deathParts,S.parts.filter(q=>q.c==='#0a0908'||q.c==='#eef0f3').length);
    o.flash=Math.max(o.flash,S.flash[0],S.flash[1]);o.dying=Math.max(o.dying,c.dying);}
  g.update(2);o.spawn=c.spawn;o.x=+c.x.toFixed(1);o.cp=c.cp;o.foot=+(c.y+c.h).toFixed(1);o.fails=[f0,TW.game.hint().fails];o.level=[lvl0,TW.game.hint().level];return o;}"""

def t_nodeath(t, br, base):
    errs = []
    ctx = br.new_context(**MOBILE)
    A = open_page(ctx, base + '/index.html', 'ch1', errs)
    A.pg.tap('.twui-title [data-act=solo]')                              # real tap: audio unlocked by a user gesture
    t.ok(A.ev('__game.CH().id') == 'ch1' and A.ev('__game.S().noDeath'), 'ch1 starts from «Ганцаараа тоглох» with noDeath:true')
    A.ev('__game.latch.jump=true;__game.update(30)')
    audio = 'jump' in A.ev('__sfx')
    if not audio: t.note('AudioContext not running in this browser: the "no death sound" check below is vacuous')
    A.clear(); A.ev('__sfx.length=0')
    # brother: rock at 380 (jump), then the gap 560-610 without jumping -> fall
    A.walk(0, 540, [380])
    r1 = A.ev(PULL_RUN, [0, 400, 1])
    # brother: cross the gap, drown in the river 800-960
    A.walk(0, 780, [380, 560]); r2 = A.ev(PULL_RUN, [0, 600, 1])
    # sister: stone at 382, then her gap 560-610
    A.ev('__game.latch.switch=true;__game.update(1)'); A.walk(1, 540, [380]); r3 = A.ev(PULL_RUN, [1, 400, 1])
    ev = A.events(); pulls = [e[1] for e in ev if e[0] == 'pull']; deaths = [e for e in ev if e[0] == 'death']; s = A.st()
    for name, r, who, cp in (('brother fall', r1, 0, 100), ('brother drowning', r2, 0, 620), ('sister fall', r3, 1, 100)):
        t.ok(r['pulled'] and r['drawnAll'] and r['ringAll'] and r['deathParts'] == 0 and r['flash'] == 0 and r['dying'] == 0 and r['spawn'] == 0,
             f'{name}: pull-back, every frame draws the character + ring, no dissolve particles / death flash / fade-in', r)
        t.ok(r['pulled'] and r['frames'] <= 180 and abs(r['x'] - cp) < 0.5 and abs(r['foot'] - G) < 0.5, f'{name}: back on checkpoint {cp} within 3 s ({r.get("frames")} frames)', r)
    t.ok(r1['fails'] == [0, 1] and r2['fails'] == [1, 2] and r3['fails'][1] == 3,
         'each pull-back counts as a fail for the stage ladder (legacy ch1: its 5 s / 12 s timers reach ② / ③ anyway)', {'fall': r1.get('fails'), 'water': r2.get('fails'), 'sister': r3.get('fails'), 'levels': [r1.get('level'), r2.get('level')]})
    t.ok(not deaths and s['deaths'] == 0 and s['pulls'] == 3 and [(p['who'], p['why']) for p in pulls] == [(0, 'fall'), (0, 'water'), (1, 'fall')],
         "no 'death' event, deaths 0, pulls 3 ('pull' events who/why)", {'pulls': pulls, 'deaths': deaths, 'st': s})
    t.ok('death' not in A.ev('__sfx'), 'no death sound during any pull-back' + ('' if audio else ' (audio off: vacuous)'), A.ev('__sfx'))
    shot(t, A, '06_ch1_sister_pull')
    # fail-driven: on a ladder stage (chT_a T1, noDeath part) 2 pull-backs lift ① -> ② long before its 60 s timer
    A.ev("TW.game.setDifficulty('normal');TW.game.startChapter('chT')")
    q = []
    for _ in range(2):
        r = A.ev(PULL_RUN, [0, 600, 1]); q.append([r.get('pulled'), r.get('why'), r.get('fails'), r.get('level')])
    h = A.ev('TW.game.hint()')
    t.ok(all(x[0] for x in q) and h['id'] == 'T1' and h['fails'] == 2 and h['level'] == 2 and h['t'] < 20 and A.ev('__game.S().deaths') == 0,
         'chT_a (noDeath, ladder stage): 2 pull-backs -> ② at once (fail-driven, t < 20 s), still 0 deaths', {'pulls': q, 'hint': h})
    # noDeath chapters hide the «… удаа үхсэн» part (chapter list here; the end screen is checked in run_all test 2)
    A.ev("localStorage.setItem('tw.progress',JSON.stringify({v:2,unlocked:['ch1','ch2'],best:{ch1:{time:100,deaths:3,pulls:3},ch2:{time:200,deaths:2}},resume:{},difficulty:'normal'}))")
    reload(A); A.pg.tap('.twui-title [data-act=chapters]'); A.pg.wait_for_timeout(200)
    cards = A.ev("(()=>{const o={};for(const id of ['ch1','ch2']){const b=document.querySelector('.twui-chapters [data-act=play][data-id='+id+']');o[id]=b?(b.closest('.twui-chap')||b).innerText.replace(/\\s+/g,' '):null;}return o;})()")
    nd = A.ev("TW.game.chapters().filter(c=>c.id==='ch1'||c.id==='ch2').map(c=>[c.id,c.noDeath])")
    t.ok(cards['ch1'] and 'үхсэн' not in cards['ch1'] and 'Шилдэг' in cards['ch1'] and cards['ch2'] and 'үхсэн' in cards['ch2'] and nd == [['ch1', True], ['ch2', False]],
         'chapter list: the noDeath ch1 card shows «Шилдэг» without a death count; ch2 still shows it', {'cards': cards, 'noDeath': nd})
    t.ok(not errs, 'no console/page errors', errs or None)
    ALL_ERRS.extend(errs); ctx.close()

# ================================================================ 7 memory part on two phones
INVIEW = r"""(()=>{const S=__game.S(),p=__game.panel(0),cam=S.cams[0],out={};for(const c of S.chars){const a=(c.x-cam)*p.scale,b=(c.x+c.w-cam)*p.scale;out[c.i?'s':'b']=[Math.round(a),Math.round(b)];}
  out.vw=innerWidth;out.c0=S.cams[0];out.c1=S.cams[1];out.inside=Object.values(out).slice(0,2).every(v=>v[0]>=0&&v[1]<=innerWidth);return out;})()"""

def t_memory(t, br, base):
    errs = []
    ctx, A, B, code = pair(br, base, MOBILE, '&debug=1', errs)
    A.ev("TW.debug.toggle(false)"); B.ev("TW.debug.toggle(false)")
    A.ev("TW.game.startOnline('chT',{part:1})"); B.waitfn("__game.S().netMode==='online'&&__game.S().partIndex===1")
    A.step(15); B.step(15); puppet_at(A, 1, 130); puppet_at(B, 0, 80); A.step(30); B.step(30)
    fa, fb, va, vb = A.frame(), B.frame(), A.ev(INVIEW), B.ev(INVIEW)
    sw = [P.ev(x, "getComputedStyle(document.getElementById('bSwitch')).display") for x in (A, B)]
    t.ok(fa['view'] == 0 and fb['view'] == 0 and set(fa['chars']) == set(fb['chars']) == {'b', 's'} and fa['hud'] == 0 and fb['hud'] == 1,
         'both phones: world 0, both characters drawn (partner = net puppet), HUD = own character', {'A': fa, 'B': fb})
    t.ok(va['inside'] and vb['inside'] and va['c0'] == va['c1'] and vb['c0'] == vb['c1'], 'both characters inside each phone\'s camera; one shared camera per phone', {'A': va, 'B': vb})
    t.ok(sw == ['none', 'none'], 'online: ⇅ hidden on both phones', sw)
    shot(t, A, '07_memory_phoneA'); shot(t, B, '07_memory_phoneB')
    # the sister walks right; both phones keep framing both
    B.ev("(()=>{const g=__game;g.T.right=true;g.update(60);g.T.right=false;g.update(15);})()"); A.pg.wait_for_timeout(300); A.step(30)
    va, vb = A.ev(INVIEW), B.ev(INVIEW)
    t.ok(va['inside'] and vb['inside'], 'after the sister walks ~1 s both phones still frame both characters', {'A': va, 'B': vb})
    ctx.close()
    # solo: the real ⇅ button switches control only; the camera stays shared and does not jump
    ctx = br.new_context(**MOBILE)
    S = open_page(ctx, base + '/index.html?debug=1', 'solo-mem', errs); S.ev("TW.debug.toggle(false)")
    S.ev("TW.game.startChapter('chT',{part:1})"); S.step(30)
    c0 = S.ev('[__game.S().cams[0],__game.S().cams[1]]'); S.pg.tap('#bSwitch'); S.step(1)
    c1 = S.ev('[__game.S().cams[0],__game.S().cams[1]]'); f1 = S.frame()
    t.ok(S.ev('__game.S().active') == 1 and f1['view'] == 0 and f1['hud'] == 1 and set(f1['chars']) == {'b', 's'} and c1[0] == c1[1] and abs(c1[0] - c0[0]) < 0.5,
         'solo ⇅ (real button): control -> sister, view stays world 0, both drawn, the shared camera does not move', {'cams': [c0, c1], 'frame': f1})
    trace = S.ev("(()=>{const g=__game,S=g.S(),out=[];g.T.right=true;for(let i=0;i<150;i++){g.update(1);out.push([+S.cams[0].toFixed(2),+S.cams[1].toFixed(2)]);}g.T.right=false;return out;})()")
    same = all(a == b for a, b in trace); jumps = max(abs(trace[i][0] - trace[i - 1][0]) for i in range(1, len(trace)))
    t.ok(same and jumps < 4, f'walking the sister 2.5 s: cams[0] == cams[1] every frame, no camera jump (max {jumps:.2f} u/frame)', trace[::30])
    S.pg.tap('#bSwitch'); S.step(1)
    trace2 = S.ev("(()=>{const g=__game,S=g.S(),out=[];for(let i=0;i<60;i++){g.update(1);out.push(+S.cams[0].toFixed(2));}return out;})()")
    j2 = max(abs(trace2[i] - trace2[i - 1]) for i in range(1, len(trace2)))
    t.ok(S.ev('__game.S().active') == 0 and j2 < 4 and S.frame()['view'] == 0, f'⇅ back to the brother: camera eases (max {j2:.2f} u/frame), still world 0', trace2[::15])
    t.ok(not errs, 'no console/page errors', errs or None)
    ALL_ERRS.extend(errs); ctx.close()

# ================================================================ 8 debug overlay
def t_debug(t, br, base):
    errs = []
    ctx = br.new_context(**DESK)
    A = open_page(ctx, base + '/index.html', 'dbg', errs)
    A.ev("__game.start('ch1')"); A.step(3); A.ev('__txt.length=0'); f = A.frame()
    t.ok(A.ev('TW.debug.on') is False and not f['debug'] and A.ev('__txt.length') == 0, 'default: debug off, no panel, no canvas text')
    t.ok(A.ev("!document.querySelector('.twui-chapters [data-id=chT]')") and A.ev("TW.game.chapters().every(c=>c.id!=='chT')"), 'default: chT not offered anywhere')
    A.pg.keyboard.press('F3'); f = A.frame(); n = A.ev('__txt.length')
    t.ok(A.ev('TW.debug.on') and f['debug'] and n >= 6 and A.events('debug')[-1][1] == {'on': True}, 'F3 -> panel on (drawn as canvas text), debug event', {'texts': n})
    A.ev('TW.game.pause(true)'); A.pg.keyboard.press('F3'); off_paused = A.ev('TW.debug.on'); A.pg.keyboard.press('F3'); on_paused = A.ev('TW.debug.on'); A.ev('TW.game.pause(false)')
    A.ev('__game.S().active=1')
    A.ev("TW.game.startChapter('ch2')"); A.ev('__game.S().active=1'); A.tele(1, 1494); A.action()
    A.pg.keyboard.press('F3'); in_pz = A.ev('TW.debug.on'); pz_open = A.ev('!!__game.S().pz'); A.close_overlay()
    t.ok(off_paused is False and on_paused is True and in_pz is False and pz_open, 'F3 works while paused and while a puzzle overlay is open (overlay stays open)',
         {'paused off/on': [off_paused, on_paused], 'in puzzle': in_pz, 'overlay open': pz_open})
    reload(A)
    t.ok(A.ev('TW.debug.on') is False, 'not persisted: off again after a reload without ?debug=1')
    for q in ('?debug=0', '?debug=10', '?xdebug=1', '?debug=true'):
        A.pg.goto(base + '/index.html' + q); A.pg.wait_for_function('window.__game && TW.ui')
        t.ok(A.ev('TW.debug.on') is False, f'{q}: debug stays off')
    A.pg.goto(base + '/index.html?net=local&debug=1'); A.pg.wait_for_function('window.__game && TW.ui'); A.ev(HOOK); A.ev('__game.pause(true)')
    A.pg.click('.twui-title [data-act=chapters]')
    listed = A.ev("!!document.querySelector('.twui-chapters [data-id=chT]')")
    A.ev("TW.game.startChapter('chT')"); f = A.frame(); info = A.ev('TW.debug.lines(__game.debugInfo())')
    t.ok(A.ev('TW.debug.on') and f['debug'] and listed and info[0].startswith('ch chT'), '?debug=1 (with other params): panel on from the start, chT listed in the chapter list', {'listed': listed, 'lines': info[:2]})
    shot(t, A, '08_debug_panel')
    t.ok(not errs, 'no console/page errors', errs or None)
    ALL_ERRS.extend(errs); ctx.close()

# ================================================================ 9 wordless
def t_wordless(t, br, base):
    errs = []
    ctx = br.new_context(**MOBILE)
    A = open_page(ctx, base + '/index.html', 'words', errs)
    seen, states = {}, {}
    def txt(label):
        A.ev('__txt.length=0'); A.ev('__game.render()'); seen[label] = A.ev('__txt.slice(0,5)')
        states[label] = A.ev("(()=>{const S=__game.S(),v=__game.frame().view;return{m:S.mode+(S.memory?'+memory':'')+(S.paused?'+paused':''),view:v,active:S.active,ok:v===(S.memory?0:S.active)};})()")
    A.pg.tap('.twui-title [data-act=chapters]'); A.pg.tap('.twui-chapters [data-act=play][data-id=ch2]'); A.step(5)
    txt('ch2 brother'); A.ev('__game.S().active=1'); txt('ch2 sister')
    A.ev('__game.S().active=0'); A.tele(0, 1463); txt('clue CL1 + device in view')
    A.tele(0, 2455); txt('dark cave'); A.ev('__game.S().active=1'); A.tele(1, 2544); txt('ghost map')
    A.tele(1, 1950); txt('shadow wolf (sister view)')
    A.ev("__game.start('ch1')"); A.ev('__game.S().active=0'); A.step(121 * FPS); txt('ch1 hint ③ ring + ⇅ pulse (level ' + str(A.ev('TW.game.hint().level')) + ')')
    A.ev('TW.game.pause(true)'); txt('paused'); A.ev('TW.game.pause(false)')
    A.ev("TW.game.startChapter('chT')"); A.ev('__game.S().active=1'); A.tele(1, 194); A.action(); A.step(5); A.tele(0, 760); A.tele(1, 760); A.step(10)
    txt('part fade (trans)'); A.step(40); txt('memory part'); A.step(40)
    A.ev("TW.game.startChapter('chT',{part:2})"); A.tele(1, 194); A.ev('__game.S().active=1'); A.action(); A.step(100); A.tele(0, 634); A.tele(1, 634); A.step(120)
    txt('ending (meet)')
    bad = {k: v for k, v in seen.items() if v}
    want = {'part fade (trans)': 'trans', 'memory part': 'play+memory', 'ending (meet)': 'ending', 'paused': 'play+paused', 'ghost map': 'play'}
    t.ok(all(states[k]['m'] == v for k, v in want.items()) and states['ghost map']['view'] == 1,
         'the sampled states really are fade / memory / ending / paused / sister view', {k: states[k] for k in want})
    t.ok(all(v['ok'] for v in states.values()), 'solo view follows the active character in every state (memory part: always world 0)', states)
    t.ok(not bad, f'no canvas text in {len(seen)} play states (both worlds, puzzles in view, dark + ghost map, ③ + ⇅, pause, fade, memory, ending)', bad or list(seen))
    A.ev("TW.debug.toggle(true)"); A.ev('__txt.length=0;__game.render()'); dbg = A.ev('__txt.length'); A.ev("TW.debug.toggle(false)")
    t.ok(dbg > 0, 'sanity: the canvas text hook does see text (debug panel on)', dbg)
    # puzzle overlays through the real engine, including fail / success states
    A.ev("TW.game.startChapter('ch2')"); A.step(3)
    seenpz = {}
    def look(label):
        seenpz[label] = A.ev(VIS_TEXT, '#twpz')
    def open_at(ci, x):
        A.ev(f'__game.S().active={ci}'); A.tele(ci, x); A.action()
    open_at(0, 1463); look('symbols clue'); A.close_overlay()
    open_at(1, 1494); look('symbols solve'); seq = A.data('PZ1')['seq']
    A.symbols(reversed(seq)); A.go(); look('symbols fail message'); A.pg.wait_for_timeout(700)
    A.step(200); A.action(); A.symbols(seq); A.go(); look('symbols success message'); A.pg.wait_for_timeout(900)
    open_at(1, 2294); look('maze clue'); A.close_overlay()
    open_at(0, 2294); look('maze solve'); A.doors('PZ2', wrong=True); look('maze summary'); A.go(); look('maze fail message'); A.pg.wait_for_timeout(700)
    open_at(0, 2873); look('split solve (brother)'); A.close_overlay()
    open_at(1, 2874); look('split solve (sister)'); A.close_overlay()
    open_at(0, 3783); look('drum clue'); A.close_overlay()
    open_at(1, 3783); look('drum solve'); A.close_overlay()
    badpz = {k: v for k, v in seenpz.items() if v}
    t.ok(not badpz and len(seenpz) == 12, f'no visible letters in {len(seenpz)} ch2 overlay states (clue / solve / fail / success)', badpz or list(seenpz))
    shot(t, A, '09_wordless_overlay')
    # other DOM text visible during play (outside menus and #twpz)
    A.ev("TW.game.startChapter('ch1')"); A.pg.wait_for_timeout(900); card = A.ev(DOM_TEXT, MENUS)
    A.pg.wait_for_timeout(3000); later = A.ev(DOM_TEXT, MENUS)
    t.ok(later == [], 'after the chapter card has faded (3 s) no other DOM text is visible during play', later)
    t.ok(card and all('twui-card' in c for c in card), 'detector sanity: the chapter card text IS seen at 0.9 s (and nothing else)', card)
    t.note('INFO (open question in docs/ui-notes.md, not counted as a bug): for ~2.6 s after a start the chapter card shows text over play: ' + short(card))
    t.ok(not errs, 'no console/page errors', errs or None)
    ALL_ERRS.extend(errs); ctx.close()

# ================================================================ 10 resize / rotate
LAYOUT = r"""(()=>{const cv=document.getElementById('cv'),p=__game.panel(0),S=__game.S(),c=S.chars[S.active],cam=S.cams[__game.frame().view];
  const r=e=>{const b=document.getElementById(e).getBoundingClientRect();return[Math.round(b.left),Math.round(b.top),Math.round(b.right),Math.round(b.bottom)];};
  const ctl=getComputedStyle(document.getElementById('controls')).display!=='none';
  const btns=['pad','bJump','bAction'].concat(getComputedStyle(document.getElementById('bSwitch')).display!=='none'?['bSwitch']:[]).map(r);
  const dpr=Math.min(devicePixelRatio||1,2);
  return{w:innerWidth,h:innerHeight,cv:[cv.width,cv.height],want:[Math.round(innerWidth*dpr),Math.round(innerHeight*dpr)],scale:+p.scale.toFixed(3),
    wantScale:+Math.min(innerHeight/200,innerWidth/440).toFixed(3),charX:Math.round((c.x-cam)*p.scale),ctl,
    btnsInside:btns.every(b=>b[0]>=0&&b[1]>=0&&b[2]<=innerWidth&&b[3]<=innerHeight),rotate:__qaVis('.twui-rotate'),paused:S.paused,mode:S.mode};})()"""
WALKS = "(()=>{const g=__game,c=g.S().chars[g.S().active],x0=c.x;g.T.right=true;g.update(30);g.T.right=false;g.update(10);return +(c.x-x0).toFixed(1);})()"
FIT = r"""(()=>{const f=document.querySelector('#twpz .f'),b=document.querySelector('#twpz .b'),r=f.getBoundingClientRect();
  return{open:document.getElementById('twpz').classList.contains('open'),inside:r.left>=0&&r.top>=0&&r.right<=innerWidth+0.5&&r.bottom<=innerHeight+0.5,
    noScroll:b.scrollHeight<=b.clientHeight+1&&b.scrollWidth<=b.clientWidth+1,rect:[Math.round(r.width),Math.round(r.height)]};})()"""

def t_resize(t, br, base):
    errs = []
    ctx = br.new_context(**MOBILE)
    A = open_page(ctx, base + '/index.html', 'resize', errs)
    A.ev("window.__qaVis=sel=>{const e=document.querySelector(sel);return !!e&&e.getClientRects().length>0&&getComputedStyle(e).visibility!=='hidden';}")
    A.pg.tap('.twui-title [data-act=chapters]'); A.pg.tap('.twui-chapters [data-act=play][data-id=ch2]'); A.step(5)
    out = {}
    for label, (w, h) in (('844x390', (844, 390)), ('1280x720', (1280, 720))):
        A.pg.set_viewport_size({'width': w, 'height': h}); A.pg.wait_for_timeout(300)
        L = A.ev(LAYOUT); f = A.frame(); d = A.ev(WALKS); out[label] = L
        t.ok(L['cv'] == L['want'] and L['scale'] == L['wantScale'] and L['btnsInside'] and 0 <= L['charX'] <= w and f['hud'] is not None and d > 20 and not L['rotate'],
             f'{label}: canvas {L["cv"]} = viewport × dpr, scale {L["scale"]}, controls inside, character on screen, HUD drawn, walking works ({d} u)', L)
    shot(t, A, '10_resize_1280')
    # portrait with a puzzle overlay open
    A.ev('__game.S().active=1'); A.tele(1, 1494); A.action(); fit_big = A.ev(FIT)
    A.pg.set_viewport_size({'width': 390, 'height': 844}); A.pg.wait_for_timeout(400)
    L = A.ev(LAYOUT)
    top = A.ev("(()=>{const e=document.elementFromPoint(innerWidth/2,innerHeight/2);return e&&e.closest('.twui-rotate')?'rotate':(e&&e.closest('#twpz')?'twpz':(e&&e.tagName))})()")
    t.ok(L['rotate'] and L['paused'] and top == 'rotate' and not A.ev('!!__game.S().pz'),
         'portrait: rotate overlay on top, game paused, the open puzzle overlay closed (pause closes it)', {'layout': L, 'top': top})
    shot(t, A, '10_resize_portrait')
    A.pg.set_viewport_size({'width': 844, 'height': 390}); A.pg.wait_for_timeout(400)
    L = A.ev(LAYOUT); d = A.ev(WALKS); f = A.frame()
    t.ok(not L['rotate'] and not L['paused'] and L['cv'] == L['want'] and L['scale'] == L['wantScale'] and L['btnsInside'] and d > 20 and f['hud'] is not None,
         'back to 844x390: overlay gone, resumed, canvas + scale + controls right, walking works', {'layout': L, 'walk': d})
    A.step(200); A.tele(1, 1494); A.action(); fit_small = A.ev(FIT)
    t.ok(fit_big['open'] and fit_big['inside'] and fit_big['noScroll'] and fit_small['open'] and fit_small['inside'] and fit_small['noScroll'],
         'puzzle overlay fits without scrolling at 1280x720 and again at 844x390 after the round trip', {'1280': fit_big, '844': fit_small})
    A.close_overlay()
    t.ok(not errs, 'no console/page errors (solo)', errs or None)
    ctx.close()
    # online: one phone rotates -> both pause; back -> both resume
    ctx, Ah, Bg, code = pair(br, base, MOBILE, '', errs)
    for x in (Ah, Bg):
        x.ev("window.__qaVis=sel=>{const e=document.querySelector(sel);return !!e&&e.getClientRects().length>0&&getComputedStyle(e).visibility!=='hidden';}")
    Ah.ev("TW.game.startOnline('ch2')"); Bg.waitfn("__game.S().netMode==='online'")
    Bg.pg.set_viewport_size({'width': 390, 'height': 844}); Bg.pg.wait_for_timeout(400)
    pa = Ah.waitfn('__game.S().paused', 3000)
    t.ok(Bg.ev("__qaVis('.twui-rotate')") and Bg.ev('__game.S().paused') and pa, "online: the guest's phone turns portrait -> rotate overlay + pause on both phones",
         {'B rotate': Bg.ev("__qaVis('.twui-rotate')"), 'A paused': pa})
    Bg.pg.set_viewport_size({'width': 844, 'height': 390}); Bg.pg.wait_for_timeout(400)
    ra = Ah.waitfn('!__game.S().paused', 3000)
    t.ok(ra and not Bg.ev('__game.S().paused') and not Bg.ev("__qaVis('.twui-rotate')") and not Ah.ev("__qaVis('.twui-pause')"),
         "back to landscape -> both phones resume (no pause menu left on the host)", {'A paused': Ah.ev('__game.S().paused'), 'A pause menu': Ah.ev("__qaVis('.twui-pause')")})
    t.ok(not errs, 'no console/page errors (online)', errs or None)
    ALL_ERRS.extend(errs); ctx.close()

# ================================================================ 11 console errors
def t_console(t, br, base):
    t.ok(not ALL_ERRS, f'zero console errors / page errors over every page of this suite ({len(ALL_ERRS)})', ALL_ERRS or None)

TESTS = [(1, 'Resume after reload: same part, same seed', t_resume),
         (2, 'Progress v1 -> v2 without loss', t_migrate),
         (3, 'Difficulty: hint timings, mid-stage switch, online guest follows the host', t_difficulty),
         (4, 'Reconnect during a puzzle and during a part fade', t_reconnect),
         (5, 'Same-frame triggers never double-trigger', t_sameframe),
         (6, 'ch1 no-death pull-back: fail for hints, never a dissolve', t_nodeath),
         (7, 'Memory part on two phones + solo ⇅ shared camera', t_memory),
         (8, 'Debug overlay (?debug=1 / F3)', t_debug),
         (9, 'Wordless: canvas + puzzle overlays during play', t_wordless),
         (10, 'Resize 844x390 -> 1280x720 -> portrait -> back', t_resize),
         (11, 'No console errors anywhere (this suite)', t_console)]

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
                t.secs = round(time.time() - t0, 1)
                print(f'--- {num}: {t.status} ({t.secs}s)', flush=True); done.append(t)
            br.close()
    finally:
        srv.terminate()
        try: srv.wait(5)
        except Exception: srv.kill()
    print('\n================ SUMMARY')
    for t in done:
        nf = sum(1 for c in t.checks if not c['ok'])
        print(f'{t.num}. {t.status:4} {t.name}  ({len(t.checks)-nf}/{len(t.checks)} checks{", error" if t.error else ""})')
    if not only:
        with open(os.path.join(HERE, 'phase1_results.json'), 'w', encoding='utf-8') as f:
            json.dump([{'num': t.num, 'name': t.name, 'status': t.status, 'secs': t.secs, 'error': t.error, 'checks': t.checks, 'notes': t.notes} for t in done],
                      f, ensure_ascii=False, indent=1)
    sys.exit(0 if all(t.status == 'PASS' for t in done) else 1)

if __name__ == '__main__':
    main()
