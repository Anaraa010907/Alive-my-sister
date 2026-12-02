#!/usr/bin/env python3
"""Phase 1 UI stream tests (docs/design/phase1-brief.md → "UI stream scope").

Run:  python3 tests/ui/test_phase1.py
Starts its own static server on a free port, drives /usr/bin/google-chrome with Playwright,
phone landscape 844x390 (touch, dpr 2) unless stated. Screenshots -> tests/ui/phase1/.

 A  «Ганцаараа тоглох» resumes TW.game.resumeTarget() at part level (mocked Phase 1 API): caption + segment bar,
    startChapter(id, {mode:'solo', part, difficulty}), opening film only for ch1 part 0, chapter list = part 0,
    part progress on the cards, part in the pause kick.
 B  Difficulty toggle Хөнгөн / Энгийн: title (touch, keyboard), persistence over a reload with whatever engine is
    loaded (UI fallback key before the engine API lands, tw.progress after), setDifficulty() when the API exists,
    pre-engine value handed over once.
 C  Online lobby (two tabs, ?net=local): host chooses, the guest sees the host's choice, setDifficulty before startOnline.
 D  Wordless puzzle overlays in the real index.html #twpz: every kind x mode has no visible letters, icon-only
    controls carry Mongolian aria-labels, the dialog is labelled by the engine's Mongolian title/subtitle, the header
    shows the kind glyph + role pictogram, status messages = icon + screen-reader text; plus one real engine flow.
The mock wraps TW.game the moment game.js assigns it (before TW.ui.init), so it also exercises the boot path.
"""
import json, os, socket, subprocess, sys, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(HERE, 'phase1')
CHROME = '/usr/bin/google-chrome'
MOBILE = dict(viewport={'width': 844, 'height': 390}, has_touch=True, is_mobile=True, device_scale_factor=2)
fails, errors = [], []


def check(cond, msg, info=None):
    print(('  ok   ' if cond else '  FAIL ') + msg + ('' if info is None or cond else '  -> ' + json.dumps(info, ensure_ascii=False, default=str)[:400]), flush=True)
    if not cond:
        fails.append(msg)
    return cond


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def watch(pg, tag):
    def on_console(m):
        if m.type != 'error':
            return
        url = (m.location or {}).get('url', '') if hasattr(m, 'location') else ''
        if 'favicon' in url or 'intro.mp4' in url:
            return
        errors.append(f'{tag}: {m.text}')
    pg.on('console', on_console)
    pg.on('pageerror', lambda e: errors.append(f'{tag} pageerror: {e}'))


def shot(pg, name):
    os.makedirs(OUT, exist_ok=True)
    try:
        pg.evaluate('window.__game && __game.render()')
    except Exception:
        pass
    pg.screenshot(path=os.path.join(OUT, name + '.png'))


# Wrap TW.game as soon as game.js assigns it (TW.ui.init runs right after) and add the Phase 1 API from a config.
MOCK = r"""
(cfg) => {
  window.__calls = [];
  window.__mockCfg = cfg;
  let tw;
  Object.defineProperty(window, 'TW', { configurable: true, get(){ return tw; }, set(v){
    tw = v; let g = null;
    Object.defineProperty(v, 'game', { configurable: true, get(){ return g; }, set(x){ g = x; if (x && window.__mockCfg) apply(x); } });
  }});
  function apply(g){
    const C = window.__mockCfg; let diff = C.diff || 'normal';
    const oc = g.chapters.bind(g);
    g.chapters = () => oc().map(c => Object.assign({}, c, { parts: (C.parts || {})[c.id] || 1, resumePart: (C.resume || {})[c.id] || 0 }));
    g.progress = () => ({ v: 2, unlocked: ['ch1', 'ch2'], best: C.best || {}, resume: Object.fromEntries(Object.entries(C.resume || {}).map(([k, v]) => [k, { part: v }])), difficulty: diff });
    g.resumeTarget = () => C.target || null;
    g.difficulty = () => diff;
    g.setDifficulty = d => { window.__calls.push(['setDifficulty', d]); diff = d; tw.emit('difficulty', d); };
    const os = g.startChapter; g.startChapter = function(id, o){ window.__calls.push(['startChapter', id, o || null]); return os.apply(this, arguments); };
    const oo = g.startOnline; g.startOnline = function(id){ window.__calls.push(['startOnline', id]); return oo.apply(this, arguments); };
  }
}
"""

VIS_TEXT = r"""
(sel) => {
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
    if (!t || !/[A-Za-zА-Яа-яЁёӨөҮү]/.test(t)) continue;       // digits and signs (=, ≥, →, ✕) are allowed
    if (!hiddenEl(n.parentElement)) out.push(t);
  }
  return out;
}"""

A11Y = r"""
() => {
  const r = document.getElementById('twpz'), out = { unnamed: [], small: [] };
  const ids = (r.getAttribute('aria-labelledby') || '').split(/\s+/).filter(Boolean);
  const nm = e => e ? (e.getAttribute('aria-label') || e.textContent || '') : '';
  out.name = ids.length ? ids.map(i => nm(document.getElementById(i))).join(' / ') : (r.getAttribute('aria-label') || '');
  out.both = ids.length > 0 && !!r.getAttribute('aria-label');      // a duplicate name source
  const cyr = /[А-Яа-яЁёӨөҮү]/;
  r.querySelectorAll('.b button').forEach(b => {
    if (b.closest('[hidden]') || !b.getClientRects().length) return;
    const lab = b.getAttribute('aria-label') || '', txt = b.textContent.trim();
    if (!cyr.test(lab) && !(txt && !/[A-Za-z]/.test(txt))) out.unnamed.push(b.className + ' «' + txt + '»');
    const q = b.getBoundingClientRect();
    if (!b.disabled && (q.width < 44 - .5 || q.height < 44 - .5)) out.small.push(b.className + ' ' + Math.round(q.width) + 'x' + Math.round(q.height));
  });
  out.imgs = [...r.querySelectorAll('.b [role=img]')].filter(e => !cyr.test(e.getAttribute('aria-label') || '')).length;
  out.kind = r.dataset.pzKind; out.role = r.dataset.pzRole;
  out.hico = r.querySelectorAll('.twpz-hico .twpz-ico').length;
  out.hicoKind = !!r.querySelector('.twpz-hico .twpz-hico-kind svg');
  out.roleIcons = [...r.querySelectorAll('.twpz-hico-role .twpz-ico')].map(s => s.getAttribute('class').replace(/.*twpz-ico--/, ''));
  return out;
}"""

# Open a puzzle in the real #twpz the way game.js openPuzzle() does: title/subtitle text, body, then 'open'.
OPEN_PZ = r"""
([kind, mode, side, legacy]) => {
  const root = document.getElementById('twpz'), K = TW.puzzles[kind], body = root.querySelector('.b');
  if (window.__pzStop) { try { window.__pzStop(); } catch (_) {} window.__pzStop = null; }
  root.classList.remove('open');
  const title = K.title || 'Оньсого', sub = mode === 'clue' ? 'Найздаа хэлж өг' : (kind === 'split' ? 'Тэмдгээ найздаа хэлээд, түүнийхийг оруул' : 'Найзаасаа асууж шийд');
  const ti = root.querySelector('.ti'), su = root.querySelector('.su');
  if (legacy) {                       // v2 engine: visible text in .ti/.su, no data attributes
    ti.textContent = title; su.textContent = sub; ti.removeAttribute('aria-label'); su.removeAttribute('aria-label');
    root.removeAttribute('aria-label'); delete root.dataset.kind; delete root.dataset.mode; delete root.dataset.split;
  } else {                            // Phase 1 engine (game.js openPuzzle)
    ti.textContent = ''; su.textContent = ''; ti.setAttribute('aria-label', title); su.setAttribute('aria-label', sub);
    root.setAttribute('aria-label', title + ' — ' + sub);
    root.dataset.kind = kind; root.dataset.mode = mode; root.dataset.split = kind === 'split' ? '1' : '0';
  }
  body.innerHTML = '';
  let a = 7; const rand = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const data = K.gen(rand, { side, pair: 'p' });
  window.__pzCalls = { success: 0, fail: 0 };
  const api = { success(){ __pzCalls.success++; }, fail(){ __pzCalls.fail++; }, close(){} };
  const r = mode === 'clue' ? K.showClue(body, data, api) : K.solve(body, data, api);
  window.__pzStop = typeof r === 'function' ? r : null;
  root.classList.add('open');
  return data;
}"""


def new_page(ctx, url, tag, mock=None):
    pg = ctx.new_page(); watch(pg, tag)
    if mock is not None:
        pg.add_init_script(script='(' + MOCK + ')(' + json.dumps(mock) + ')')
    pg.goto(url)
    pg.wait_for_function('window.__game && window.TW && TW.ui && document.querySelector(".twui-title")')
    pg.evaluate('__game.pause(true)')                 # keep the sim still; UI calls still go through
    return pg


def calls(pg):
    return pg.evaluate('window.__calls || []')


# ---------------------------------------------------------------- A: resume at part level
def test_resume(br, base):
    print('[A] resume target (mocked Phase 1 API)')
    ctx = br.new_context(**MOBILE)
    cfg = {'target': {'id': 'ch1', 'part': 3}, 'parts': {'ch1': 11, 'ch2': 7}, 'resume': {'ch1': 3, 'ch2': 5}, 'diff': 'easy'}
    pg = new_page(ctx, base + '/index.html', 'resume', cfg)
    cap = pg.evaluate("document.getElementById('twui-cont').textContent")
    bar = pg.evaluate("[...document.querySelectorAll('.twui-pbar--title i')].map(i=>i.className||'-')")
    check('4/11' in cap and 'Үргэлжлүүлнэ' in cap, 'title caption names the resume point (part 4/11) + screen-reader text', cap)
    check(len(bar) == 11 and bar[:3] == ['is-done'] * 3 and bar[3] == 'is-cur', 'title segment bar: 11 parts, 3 done, the 4th current', bar)
    labels = pg.evaluate("[...document.querySelectorAll('.twui-title .twui-trow button')].filter(b=>b.getClientRects().length).map(b=>b.textContent.trim())")
    check(labels == ['Ганцаараа тоглох', 'Онлайн тоглох', 'Бүлгүүд', 'Эхлэлийн бичлэг'], 'title buttons unchanged (QA test 1 contract)', labels)
    shot(pg, 'p1-title-resume')
    # chapter list: part progress, starts at part 0
    pg.tap('.twui-title [data-act=chapters]'); pg.wait_for_timeout(150)
    card = pg.evaluate("""(()=>{const b=document.querySelector('.twui-chap[data-id=ch1]');return{meta:b.querySelector('.twui-chap-meta').textContent,
        segs:b.querySelectorAll('.twui-pbar i').length,label:b.getAttribute('aria-label'),next:b.classList.contains('is-next')}})()""")
    check(card['meta'] == 'Хэсэг 4/11' and card['segs'] == 11 and 'Эхнээс нь' in card['label'] and card['next'], 'chapter card shows «Хэсэг 4/11» + bar; aria says it starts from the beginning', card)
    shot(pg, 'p2-chapters-progress')
    pg.tap('.twui-chapters [data-act=play][data-id=ch1]'); pg.wait_for_timeout(200)
    c = [x for x in calls(pg) if x[0] == 'startChapter']
    check(c and c[-1][1] == 'ch1' and c[-1][2] == {'mode': 'solo', 'part': 0, 'difficulty': 'easy'}, 'list start = startChapter("ch1", {mode:solo, part:0, difficulty})', c)
    check(not pg.evaluate('TW.intro.active'), 'no opening film when starting from the list')
    # pause kick shows the part (from TW.on('part'))
    # the Phase 1 engine reports the part through current(); the 'part' event is the fallback
    pg.evaluate("TW.emit('part',{chapter:'ch1',index:1,id:'ch1_s1',memory:false})")
    pg.evaluate("(()=>{const oc=TW.game.current;TW.game.current=()=>{const c=oc();return c?Object.assign({},c,{part:1,parts:11}):c;};})()")
    pg.evaluate("__game.pause(false)"); pg.wait_for_timeout(50)
    pg.tap('.twui-pausebtn'); pg.wait_for_timeout(150)
    kick = pg.evaluate("document.querySelector('.twui-pause .twui-kick').textContent")
    check('хэсэг 2/11' in kick, 'pause kick shows the current part', kick)
    shot(pg, 'p3-pause-part')
    pg.close()

    # solo button resumes part 3: no film even on a fresh profile
    pg = new_page(ctx, base + '/index.html', 'resume2', cfg)
    pg.evaluate("localStorage.removeItem('tw.introSeen')")
    pg.tap('.twui-title [data-act=solo]'); pg.wait_for_timeout(250)
    c = [x for x in calls(pg) if x[0] == 'startChapter']
    check(c and c[-1][1:] == ['ch1', {'mode': 'solo', 'part': 3, 'difficulty': 'easy'}], '«Ганцаараа тоглох» = startChapter("ch1", {part:3}) from resumeTarget()', c)
    check(not pg.evaluate('TW.intro.active'), 'resuming at part 3 skips the opening film (fresh profile)')
    pg.close()

    # resume target ch1 part 0 on a fresh profile: the film first, then part 0
    cfg0 = dict(cfg, target={'id': 'ch1', 'part': 0}, resume={})
    pg = new_page(ctx, base + '/index.html', 'resume3', cfg0)
    pg.evaluate("localStorage.removeItem('tw.introSeen')")
    pg.tap('.twui-title [data-act=solo]'); pg.wait_for_timeout(250)
    film = pg.evaluate('TW.intro.active')
    pg.evaluate('TW.intro.skip()'); pg.wait_for_timeout(150)
    c = [x for x in calls(pg) if x[0] == 'startChapter']
    check(film and c and c[-1][1:] == ['ch1', {'mode': 'solo', 'part': 0, 'difficulty': 'easy'}], 'ch1 part 0, film not seen: film plays, then startChapter(ch1, part 0)', {'film': film, 'calls': c})
    pg.close()

    # resumeTarget() = another chapter mid-way, null -> v2 rule
    cfg2 = dict(cfg, target={'id': 'ch2', 'part': 5})
    pg = new_page(ctx, base + '/index.html', 'resume4', cfg2)
    pg.tap('.twui-title [data-act=solo]'); pg.wait_for_timeout(200)
    c = [x for x in calls(pg) if x[0] == 'startChapter']
    check(c and c[-1][1:] == ['ch2', {'mode': 'solo', 'part': 5, 'difficulty': 'easy'}], 'resumeTarget {ch2, part 5} -> startChapter(ch2, part 5)', c)
    pg.close()
    cfg3 = dict(cfg, target=None, resume={})
    pg = new_page(ctx, base + '/index.html', 'resume5', cfg3)
    cap = pg.evaluate("document.getElementById('twui-cont').textContent")
    pg.evaluate("localStorage.setItem('tw.introSeen','1')")
    pg.tap('.twui-title [data-act=solo]'); pg.wait_for_timeout(200)
    c = [x for x in calls(pg) if x[0] == 'startChapter']
    check(c and c[-1][2]['part'] == 0 and '/' not in cap and pg.evaluate("document.querySelector('.twui-pbar--title').hidden"), 'resumeTarget() null -> v2 continue rule at part 0, no bar', {'cap': cap, 'calls': c})
    pg.close()
    ctx.close()

    # whatever engine is loaded (no mock): «Ганцаараа тоглох» starts a chapter
    ctx = br.new_context(**MOBILE)
    pg = new_page(ctx, base + '/index.html', 'engine')
    native = pg.evaluate("typeof TW.game.resumeTarget === 'function'")
    print('    engine has resumeTarget():', native)
    pg.evaluate("localStorage.setItem('tw.introSeen','1')")
    pg.tap('.twui-title [data-act=solo]'); pg.wait_for_timeout(250)
    st = pg.evaluate("({mode:__game.S().mode, cur:TW.game.current()})")
    check(st['mode'] == 'play' and st['cur'] and st['cur']['id'], 'the loaded engine starts a chapter from «Ганцаараа тоглох»', st)
    ctx.close()
    if not native:
        print('    (engine without the Phase 1 API: real resume test skipped)')
        return
    # REAL engine, hidden 3-part fixture chT (?debug=1): resume part 2 of 3 from the title, list = part 0
    ctx = br.new_context(**MOBILE)
    pg = new_page(ctx, base + '/index.html?debug=1', 'chT')
    pg.evaluate("""(()=>{const p=TW.game.progress();p.resume=p.resume||{};p.resume.chT={part:1,partId:'chT_m',t:Date.now()};
        localStorage.setItem('tw.progress',JSON.stringify(p));localStorage.setItem('tw.introSeen','1');})()""")
    pg.reload(); pg.wait_for_function('window.TW && TW.ui && document.querySelector(".twui-title")'); pg.evaluate('__game.pause(true)')
    cap = pg.evaluate("document.getElementById('twui-cont').textContent")
    segs = pg.evaluate("[...document.querySelectorAll('.twui-pbar--title i')].map(i=>i.className||'-')")
    check('2/3' in cap and segs == ['is-done', 'is-cur', '-'], 'real engine: title caption + bar show chT part 2/3', {'cap': cap, 'segs': segs})
    shot(pg, 'p0-real-chT-resume')
    pg.tap('.twui-title [data-act=solo]'); pg.wait_for_timeout(300)
    st = pg.evaluate("({cur:TW.game.current(), mode:__game.S().mode})")
    check(st['cur'] and st['cur']['id'] == 'chT' and st['cur'].get('part') == 1, 'real engine: «Ганцаараа тоглох» resumes chT at part index 1', st)
    pg.evaluate('__game.pause(false)'); pg.tap('.twui-pausebtn'); pg.wait_for_timeout(150)
    kick = pg.evaluate("document.querySelector('.twui-pause .twui-kick').textContent")
    check('хэсэг 2/3' in kick, 'real engine: pause kick «хэсэг 2/3»', kick)
    pg.tap('.twui-pause [data-act=chapters]'); pg.wait_for_timeout(150)
    meta = pg.evaluate("(document.querySelector('.twui-chap[data-id=chT] .twui-chap-meta')||{}).textContent")
    check(meta == 'Хэсэг 2/3', 'real engine: chT card shows «Хэсэг 2/3»', meta)
    pg.tap('.twui-chapters [data-act=play][data-id=chT]'); pg.wait_for_timeout(300)
    st = pg.evaluate("TW.game.current()")
    check(st and st['id'] == 'chT' and st.get('part') == 0, 'real engine: starting chT from the list starts part 0', st)
    ctx.close()


# ---------------------------------------------------------------- B: difficulty toggle
def diff_state(pg, sel):
    return pg.evaluate("s=>[...document.querySelectorAll(s+' .twui-diff-b')].map(b=>[b.dataset.diff,b.getAttribute('aria-pressed')])", sel)


def test_difficulty(br, base):
    print('[B] difficulty toggle')
    ctx = br.new_context(**MOBILE)
    pg = new_page(ctx, base + '/index.html', 'diff')
    native = pg.evaluate("typeof TW.game.setDifficulty === 'function'")
    st = diff_state(pg, '.twui-title')
    check(st == [['easy', 'false'], ['normal', 'true']], 'title toggle: Хөнгөн / Энгийн, Энгийн pressed by default', st)
    g = pg.evaluate("""(()=>{const g=document.querySelector('.twui-diff--title');const r=g.getBoundingClientRect();
      const bs=[...g.querySelectorAll('button')].map(b=>{const q=b.getBoundingClientRect();return[Math.round(q.width),Math.round(q.height)]});
      return{role:g.getAttribute('role'),label:g.getAttribute('aria-label'),r:[r.left,r.top,r.right,r.bottom],bs,vw:innerWidth,vh:innerHeight}})()""")
    check(g['role'] == 'group' and g['label'] == 'Хүндрэл' and all(w >= 44 and h >= 44 for w, h in g['bs']), 'toggle: role=group «Хүндрэл», both targets >= 44px', g)
    check(g['r'][0] >= 0 and g['r'][3] <= g['vh'] and g['r'][2] < g['vw'] / 2, 'toggle sits in the bottom-left corner, on screen', g['r'])
    over = pg.evaluate("""(()=>{const a=document.querySelector('.twui-diff--title').getBoundingClientRect();
      return [...document.querySelectorAll('.twui-title .twui-inner *')].filter(e=>e.children.length===0&&e.getClientRects().length).some(e=>{const b=e.getBoundingClientRect();
      return b.left<a.right&&b.right>a.left&&b.top<a.bottom&&b.bottom>a.top;});})()""")
    check(not over, 'toggle overlaps nothing on the title at 844x390')
    pg.tap('.twui-diff--title [data-diff=easy]'); pg.wait_for_timeout(80)
    check(diff_state(pg, '.twui-title') == [['easy', 'true'], ['normal', 'false']], 'tap Хөнгөн -> pressed')
    stored = pg.evaluate("({ui:localStorage.getItem('tw.ui.difficulty'),prog:JSON.parse(localStorage.getItem('tw.progress')||'null')})")
    if native:
        check(stored['prog'] and stored['prog'].get('difficulty') == 'easy', 'engine API present: saved in tw.progress', stored)
    else:
        check(stored['ui'] == 'easy', 'no engine API yet: kept locally (tw.ui.difficulty)', stored)
    shot(pg, 'p4-title-easy')
    pg.reload(); pg.wait_for_function('window.TW && TW.ui && document.querySelector(".twui-title")')
    check(diff_state(pg, '.twui-title') == [['easy', 'true'], ['normal', 'false']], 'Хөнгөн survives a reload')
    # keyboard: arrows reach the toggle, Enter presses it
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(50)
    seq = []
    for _ in range(8):
        a = pg.evaluate("(document.activeElement&&document.activeElement.dataset.diff)||(document.activeElement&&document.activeElement.textContent.trim())")
        seq.append(a)
        if a == 'normal':
            break
        pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(30)
    pg.wait_for_timeout(450)
    pg.keyboard.press('Enter'); pg.wait_for_timeout(80)
    check(seq[-1] == 'normal' and diff_state(pg, '.twui-title') == [['easy', 'false'], ['normal', 'true']], 'keyboard: arrows reach Энгийн, Enter presses it', seq)
    ring = pg.evaluate("getComputedStyle(document.activeElement.querySelector('.twui-diff-t')).outlineStyle")
    check(ring != 'none', 'focused toggle shows a focus ring', ring)
    shot(pg, 'p5-title-keyboard-focus')
    ctx.close()

    # with the Phase 1 API: setDifficulty() is called, difficulty() is shown, an early UI value is handed over once
    ctx = br.new_context(**MOBILE)
    pre = ctx.new_page()
    pre.goto(base + '/index.html'); pre.evaluate("localStorage.setItem('tw.ui.difficulty','easy')"); pre.close()
    pg = new_page(ctx, base + '/index.html', 'diff-api', {'diff': 'normal', 'parts': {}, 'resume': {}})
    c = calls(pg)
    check(['setDifficulty', 'easy'] in c and pg.evaluate("localStorage.getItem('tw.ui.difficulty')") is None, 'pre-engine choice handed to setDifficulty() once, UI key removed', c)
    check(diff_state(pg, '.twui-title')[0] == ['easy', 'true'], 'toggle shows the engine difficulty()')
    pg.tap('.twui-diff--title [data-diff=normal]'); pg.wait_for_timeout(60)
    check(calls(pg)[-1] == ['setDifficulty', 'normal'] and diff_state(pg, '.twui-title')[1] == ['normal', 'true'], 'tap Энгийн -> setDifficulty("normal")', calls(pg))
    pg.evaluate("TW.game.setDifficulty('easy')"); pg.wait_for_timeout(50)
    check(diff_state(pg, '.twui-title')[0] == ['easy', 'true'], "TW.on('difficulty') re-renders the toggle")
    ctx.close()


# ---------------------------------------------------------------- C: online lobby
def test_lobby(br, base):
    print('[C] online lobby difficulty (two tabs, ?net=local)')
    ctx = br.new_context(**MOBILE)
    url = base + '/index.html?net=local'
    pa = new_page(ctx, url, 'host', {'diff': 'normal', 'parts': {}, 'resume': {}})
    pb = new_page(ctx, url, 'guest')
    pa.tap('.twui-title [data-act=online]'); pa.tap('.twui-lobby [data-act=create]')
    pa.wait_for_function("/^[A-Z]{4}$/.test((document.querySelector('.twui-bigcode')||{}).textContent||'')", timeout=8000)
    code = pa.evaluate("document.querySelector('.twui-bigcode').textContent.trim()")
    pb.tap('.twui-title [data-act=online]'); pb.tap('.twui-lobby [data-act=joinView]')
    pb.fill('#twui-code', code.lower()); pb.tap('.twui-lobby [data-act=join]')
    pb.wait_for_function("document.querySelector('.twui-lobby').getAttribute('data-view')==='room' && TW.net.connected", timeout=8000)
    pa.wait_for_function("TW.net.peer()!=null", timeout=6000)
    pa.tap('.twui-role--0'); pb.tap('.twui-role--1'); pa.tap('.twui-lobby [data-act=pickCh][data-id=ch2]')
    vis = pa.evaluate("!!document.querySelector('.twui-diff--room').getClientRects().length")
    gv = pb.evaluate("document.querySelector('.twui-hostblock').hidden && !document.querySelector('.twui-diff--room').getClientRects().length")
    check(vis and gv, 'host sees the room toggle; the guest has no toggle')
    pa.tap('.twui-diff--room [data-diff=easy]')
    try:
        pb.wait_for_function("document.querySelector('.twui-guest-diff').dataset.diff==='easy'", timeout=4000); seen = True
    except Exception:
        seen = False
    gtxt = pb.evaluate("document.querySelector('.twui-guest-diff').textContent")
    check(seen and gtxt == 'Хүндрэл: Хөнгөн', 'host taps Хөнгөн -> guest sees «Хүндрэл: Хөнгөн»', gtxt)
    fit = pa.evaluate("(()=>{const o=document.querySelector('.twui-lobby');return{sh:o.scrollHeight,ch:o.clientHeight}})()")
    check(fit['sh'] <= fit['ch'] + 1, 'host room still fits 844x390 without scrolling', fit)
    small = pa.evaluate("[...document.querySelectorAll('.twui-lobby button')].filter(b=>b.getClientRects().length).map(b=>b.getBoundingClientRect()).filter(r=>r.height<44-.5).length")
    check(small == 0, 'every lobby button >= 44px tall')
    shot(pa, 'p6-room-host-easy'); shot(pb, 'p7-room-guest-sees-easy')
    pa.wait_for_function("!document.querySelector('.twui-lobby [data-act=ostart]').disabled", timeout=6000)
    pa.tap('.twui-lobby [data-act=ostart]'); pa.wait_for_timeout(300)
    c = [x for x in calls(pa) if x[0] in ('setDifficulty', 'startOnline')]
    i_set = max([i for i, x in enumerate(c) if x == ['setDifficulty', 'easy']], default=-1)
    i_go = max([i for i, x in enumerate(c) if x[0] == 'startOnline'], default=-1)
    check(i_set >= 0 and i_go > i_set, 'host Эхлэх: setDifficulty("easy") before startOnline (engine sends it in the start message)', c)
    try:
        pb.wait_for_function("__game.S().netMode==='online'", timeout=5000); started = True
    except Exception:
        started = False
    check(started, 'guest starts the online game')
    # REJOIN: the guest's tab closes, the host sees «Найз чинь гарлаа»; a new guest page joins the same room ->
    # the engine syncs and BOTH continue in the game (the host is not sent to the room)
    if not pa.evaluate("typeof TW.game.resumeTarget === 'function'"):
        print('    (engine without sync: rejoin test skipped)'); ctx.close(); return
    pa.evaluate('__game.pause(false)'); pb.evaluate('__game.pause(false)')
    pb.close()
    try:
        pa.wait_for_function("!!document.querySelector('.twui-peerleft') && document.querySelector('.twui-peerleft').getClientRects().length>0", timeout=10000); left = True
    except Exception:
        left = False
    check(left and pa.evaluate('TW.game.isPaused()'), 'guest tab closed -> host shows «Найз чинь гарлаа», paused')
    pa.evaluate("window.__syncs=[];TW.on('sync',d=>__syncs.push(d))")
    pc = new_page(ctx, url, 'guest2')
    pc.evaluate("window.__syncs=[];TW.on('sync',d=>__syncs.push(d))")
    pc.tap('.twui-title [data-act=online]'); pc.tap('.twui-lobby [data-act=joinView]')
    pc.fill('#twui-code', code.lower()); pc.tap('.twui-lobby [data-act=join]')
    try:
        pc.wait_for_function("__game.S().netMode==='online' && !document.querySelector('.twui-lobby').getClientRects().length", timeout=10000); back = True
    except Exception:
        back = False
    pa.wait_for_timeout(500)
    ha = pa.evaluate("({syncs:__syncs, pl:document.querySelector('.twui-peerleft').getClientRects().length>0, lobby:document.querySelector('.twui-lobby').getClientRects().length>0, paused:TW.game.isPaused(), pausebtn:document.querySelector('.twui-pausebtn').getClientRects().length>0, mode:__game.S().mode})")
    gc = pc.evaluate("({syncs:__syncs, paused:TW.game.isPaused(), role:__game.S().role, ch:__game.CH().id})")
    check(back and gc['ch'] == 'ch2' and gc['role'] == 1 and any(x.get('sent') is False for x in gc['syncs']), 'rejoined guest continues ch2 as Дүү through the sync', gc)
    check(any(x.get('sent') for x in ha['syncs']) and not ha['pl'] and not ha['lobby'] and not ha['paused'] and ha['pausebtn'],
          'host: sync sent -> «Найз чинь гарлаа» closes, game resumes (not the room)', ha)
    try:
        pc.wait_for_function('!TW.game.isPaused() && !document.querySelector(".twui-pause").getClientRects().length', timeout=3000); gp = True
    except Exception:
        gp = False
    check(gp, 'rejoined guest ends up playing (not paused, no pause menu)')
    shot(pa, 'p11-rejoin-host-playing'); shot(pc, 'p12-rejoin-guest-playing')
    ctx.close()


# ---------------------------------------------------------------- D: wordless overlays
KINDS = [('symbols', 'clue', 0), ('symbols', 'solve', 0), ('drum', 'clue', 0), ('drum', 'solve', 0),
         ('stars', 'clue', 0), ('stars', 'solve', 0), ('maze', 'clue', 0), ('maze', 'solve', 0),
         ('shagai', 'clue', 0), ('shagai', 'solve', 0), ('riddle', 'clue', 0), ('riddle', 'solve', 0),
         ('split', 'clue', 0), ('split', 'solve', 0), ('split', 'solve', 1)]
ROLE = {'clue': ('tell', ['see', 'arrow', 'speak']), 'solve': ('do', ['hear', 'arrow', 'tap'])}


def test_overlays(br, base):
    print('[D] wordless puzzle overlays in index.html #twpz')
    ctx = br.new_context(**MOBILE)
    pg = new_page(ctx, base + '/index.html', 'overlays')
    # overlays only open while playing: start ch2 (the UI swallows Enter/arrows while a menu is open)
    pg.tap('.twui-title [data-act=chapters]'); pg.tap('.twui-chapters [data-act=play][data-id=ch2]'); pg.wait_for_timeout(200)
    pg.evaluate('__game.pause(true)')
    for kind, mode, side in KINDS:
        pg.evaluate(OPEN_PZ, [kind, mode, side]); pg.wait_for_timeout(120)
        tag = f'{kind}/{mode}' + (f'/side{side}' if kind == 'split' else '')
        txt = pg.evaluate(VIS_TEXT, '#twpz')
        a = pg.evaluate(A11Y)
        role, icons = ('both', ['see', 'arrow', 'speak', 'hear', 'arrow', 'tap']) if (kind == 'split' and mode == 'solve') else ROLE[mode]
        ok = check(not txt, f'{tag}: no visible letters in the overlay', txt)
        check(' — ' in a['name'] and len(a['name']) > 8 and not a['both'], f'{tag}: dialog named once, by the engine aria-label «title — subtitle»', a['name'])
        check(a['kind'] == kind and a['role'] == role and a['hicoKind'] and a['roleIcons'] == icons, f'{tag}: header = kind glyph + role pictogram ({role})', a)
        check(not a['unnamed'] and a['imgs'] == 0, f'{tag}: icon controls and pictograms carry Mongolian aria-labels', a)
        if mode == 'solve':
            check(not a['small'], f'{tag}: enabled buttons >= 44px', a['small'])
        if kind in ('symbols', 'riddle', 'split', 'maze') or not ok:
            shot(pg, f'p8-pz-{kind}-{mode}' + (f'-side{side}' if kind == 'split' else ''))
    # an engine without the Phase 1 header (visible .ti/.su, no data-*): the UI hides the text and names the dialog by it
    pg.evaluate(OPEN_PZ, ['drum', 'clue', 0, True]); pg.wait_for_timeout(120)
    a = pg.evaluate(A11Y); txt = pg.evaluate(VIS_TEXT, '#twpz')
    check(not txt and a['name'] == 'Бөөгийн хэнгэрэг / Найздаа хэлж өг' and a['kind'] == 'drum' and a['role'] == 'tell',
          'legacy engine header: text hidden, aria-labelledby .ti/.su, icons from the body classes', {'a': a, 'txt': txt})
    # status line: a wrong confirm shows the noise icon, its meaning only as screen-reader text
    d = pg.evaluate(OPEN_PZ, ['symbols', 'solve', 0])
    seq = list(d['seq']); seq[0], seq[1] = seq[1], seq[0]
    for s in seq:
        pg.tap(f'#twpz .twpz-key[data-sym="{s}"]')
    pg.tap('#twpz .twpz-btn--go'); pg.wait_for_timeout(150)
    m = pg.evaluate("""(()=>{const m=document.querySelector('#twpz .twpz-msg');return{role:m.getAttribute('role'),live:m.getAttribute('aria-live'),
        icon:!!m.querySelector('.twpz-msg-i .twpz-ico--noise'),sr:m.querySelector('.twpz-sr').textContent,calls:__pzCalls}})()""")
    check(m['role'] == 'status' and m['live'] == 'polite' and m['icon'] and 'Буруу' in m['sr'] and m['calls']['fail'] == 1,
          'wrong answer: noise icon + live «Буруу…» text for screen readers', m)
    check(not pg.evaluate(VIS_TEXT, '#twpz'), 'fail state: still no visible letters')
    shot(pg, 'p9-pz-symbols-fail')
    pg.evaluate('window.__pzStop && __pzStop(); document.getElementById("twpz").classList.remove("open")')
    # keyboard in an overlay still works (digits + Enter)
    d = pg.evaluate(OPEN_PZ, ['maze', 'solve', 0])
    for f in d['forks']:
        pg.keyboard.press(str(f['doors'].index(f['map'][f['ok']]) + 1)); pg.wait_for_timeout(300)
    pg.keyboard.press('Enter'); pg.wait_for_timeout(100)
    check(pg.evaluate('__pzCalls.success') == 1, 'maze overlay: keyboard 1/2/3 + Enter solves')
    pg.evaluate('window.__pzStop && __pzStop(); document.getElementById("twpz").classList.remove("open")')
    ctx.close()

    # one real engine flow: ch2, the sister at PZ1 presses ◎ -> the engine's own openPuzzle
    ctx = br.new_context(**MOBILE)
    pg = new_page(ctx, base + '/index.html', 'engine-pz')
    pg.tap('.twui-title [data-act=chapters]'); pg.tap('.twui-chapters [data-act=play][data-id=ch2]'); pg.wait_for_timeout(200)
    pg.evaluate('__game.pause(true)')
    pg.evaluate("""()=>{const S=__game.S();S.active=1;const c=S.chars[1];c.x=1494-c.w/2;c.y=TW.G-c.h;c.onGround=true;c.vx=0;__game.update(2);__game.latch.action=true;__game.update(1);}""")
    pg.wait_for_timeout(250)
    a = pg.evaluate(A11Y); txt = pg.evaluate(VIS_TEXT, '#twpz')
    opened = pg.evaluate("document.getElementById('twpz').classList.contains('open')")
    check(opened and a['kind'] == 'symbols' and a['role'] == 'do' and not txt and a['roleIcons'] == ['hear', 'arrow', 'tap'],
          'engine openPuzzle (ch2 PZ1): wordless header + body', {'a': a, 'txt': txt})
    check(' — ' in a['name'] and not a['both'], 'engine openPuzzle: one accessible name (the engine aria-label)', a['name'])
    shot(pg, 'p10-engine-pz1')
    ctx.close()


def main():
    port = free_port()
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1'], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f'http://127.0.0.1:{port}'
    try:
        for _ in range(50):
            try:
                socket.create_connection(('127.0.0.1', port), timeout=0.2).close(); break
            except OSError:
                time.sleep(0.1)
        with sync_playwright() as p:
            br = p.chromium.launch(executable_path=CHROME, args=['--autoplay-policy=no-user-gesture-required'])
            for fn in (test_resume, test_difficulty, test_lobby, test_overlays):
                try:
                    fn(br, base)
                except Exception as e:
                    import traceback; traceback.print_exc()
                    check(False, f'{fn.__name__} crashed: {e}')
            br.close()
    finally:
        srv.terminate()
    check(not errors, 'no console errors / page errors', errors[:6])
    print('\n' + ('ALL OK' if not fails else f'{len(fails)} FAILED'))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
