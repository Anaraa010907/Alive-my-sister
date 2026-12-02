# Хоёр ертөнц — v2 contracts: landscape, one world per screen, online, puzzles

Read docs/ARCHITECTURE.md first; everything there still holds unless changed here.

## What changed (product decision by the owner)
1. **Always landscape.** Phones in portrait get a rotate overlay and the game pauses.
2. **Each screen shows only ONE world.** No split screen, no partner echo, no partner markers. The brother's player sees only the living world; the sister's player only the world of the dead. What is on the other screen is secret — players must **talk** (phone call / Discord in v1, no in-game voice yet) to coordinate.
3. **Two modes.**
   - `solo` — one device: the engine simulates both worlds; the screen shows only the active character's world; ⇅ switches the whole view to the other world.
   - `online` — two devices: each device is one role (0 = brother, 1 = sister) and shows only its world.
4. **Puzzle mini-games.** Some tasks are passed by solving a small asymmetric puzzle: one player has the device (solver), the other player has the clue in their world. Wrong answer = loud noise that wakes enemies.

## Online authority & messages (engine implements; net.js only transports)
Each client is authoritative for **its own world**: its character, every object whose `world` equals its role, and the enemies in its world. Crates (world 0) are owned by the brother's client; the sister's client only mirrors their x,y for the shadow.
Messages (plain JSON objects, `TW.net.send(msg)`):
- `{t:'start', chapter, seed}` host → guest: both start the chapter with the same seed.
- `{t:'st', x, y, vx, face, onGround, dying, crates:[[id,x,y,respawn]]}` own character state, ~5 Hz (saves Supabase quota; the receiver interpolates).
- `{t:'trig', id}` an object in my world (lever, solved puzzle) turned on target `id` in the other world.
- `{t:'held', id, v}` a plate in my world is held/released for target `id` in the other world.
- `{t:'call', x, y}` I called ◎ → receiver adds an echo noise (r 260) and a faint ripple at x.
- `{t:'death', who}` for stats. `{t:'exit'}` host saw both characters at the exit → both play the ending.
- `{t:'restart'}`, `{t:'pause', v}`, `{t:'menu'}`.

## TW.net contract — `js/net.js` + `js/config.js` (Network engineer)
```js
TW.config = { supabaseUrl: '...', supabaseKey: 'sb_publishable_...' };   // js/config.js
TW.net = {
  available(),          // true if a transport can be used
  async create(),       // → room code (4 letters, no I/O/0/1 lookalikes); caller is host
  async join(code),     // resolves when joined; rejects Error('full'|'notfound'|'offline')
  leave(),
  send(msg),            // to the other player only (not echoed back)
  on(event, fn), off(event, fn), // 'message' (msg), 'peer' ({present, info}), 'status' ({state:'idle'|'connecting'|'connected'|'error', detail})
  setInfo(obj),         // my presence payload, e.g. {role:0, ready:true}
  peer(),               // other player's presence info or null
  code, isHost, connected
};
```
Transports: **Supabase Realtime** broadcast + presence on channel `two-worlds:<CODE>` (supabase-js v2 UMD from cdn.jsdelivr.net, exact pinned version; `broadcast: { self: false }`), and **BroadcastChannel** when the page URL has `?net=local` (two tabs on one computer — for testing). Max 2 players (presence count). Peer leave detected via presence. No database tables, no edge functions.

## Engine API additions (lead implements in game.js)
`game.startSolo(id)` (= old startChapter), `game.startOnline(id)` (host only; sends start), `game.mode()` → 'solo'|'online', `game.role()` → 0|1|null, `game.leaveOnline()`.
Events: `onlineStart {chapter, role}`, `peer {present}`, plus the old ones.

## Lobby & screens — UI/UX designer (`js/ui.js`, `css/ui.css`)
Title: **Ганцаараа тоглох** (solo, as before) / **Онлайн тоглох** / **Бүлгүүд**.
Online flow: Өрөө үүсгэх → big code + «Найздаа энэ кодыг хэл» + waiting state; Өрөөнд орох → 4-letter input. Both pick a role: **Ах** (амьд ертөнц) / **Дүү** (үхэгсдийн ертөнц); the two must differ (host wins a conflict). Host picks the chapter and presses Эхлэх (enabled only when the partner is present and roles differ) → `game.startOnline(id)`; guest sees «Найз чинь бүлгээ сонгож байна…». Partner leaves mid-game → overlay «Найз чинь гарлаа» (Хүлээх / Цэс). Show a one-line tip in the lobby: «Тоглохдоо утсаар эсвэл Discord-оор ярилцаарай — бие биеийнхээ ертөнцийг харахгүй.»
Rotate overlay: touch device in portrait → «Утсаа хэвтээ эргүүлнэ үү» + simple phone-rotate drawing; pauses the game; disappears in landscape. Start buttons try `document.documentElement.requestFullscreen()` then `screen.orientation.lock('landscape')` inside the click handler, ignoring failures.

## Puzzle contract — `js/puzzles.js`, `css/puzzles.css` (Puzzle & mini-game designer)
Chapter data objects:
```js
{ id:'PZ1', type:'puzzle', world:0, x:1500, kind:'drum', target:'G2', params:{} } // device; ◎ near it opens the solve overlay
{ id:'CL1', type:'clue',   world:1, x:1520, puzzle:'PZ1' }                         // clue in the OTHER world; ◎ near it opens the clue view
```
Module registers `TW.puzzles[kind]`:
```js
TW.puzzles.drum = {
  title: 'Хэнгэрэг',
  gen(rand, params) { return data; },          // deterministic: use only rand() (seeded, same on both devices)
  drawDevice(ctx, o, t, P, solved) {},          // in-world device standing on ground G=190 at o.x (20–40 tall), lit hint when solved
  drawClue(ctx, c, data, t, P) {},              // in-world clue marker at c.x (stone, carving, sky sign) — readable silhouette, details come in the overlay
  showClue(el, data, api) {},                   // fill el with a read-only clue view; api.close()
  solve(el, data, api) {}                       // fill el with the interactive solver; api.success() | api.fail(); api.close()
};
```
The engine owns the overlay frame (`#twpz` with title bar + close ✕), freezes that player's character while it is open, seeds `rand` from (session seed + puzzle id), and: on success sets the puzzle `on` and triggers its targets (locally or via net); on fail emits a loud noise in the solver's world (r 320, src 'fail', wakes enemies), plays 'fail', closes the overlay; retry allowed after 3 s. `ctx` and `P` are as in the art contract. `el` is an empty div sized to the overlay body (landscape phone ≈ 780×300 usable).
Kinds: `symbols` (тамга — press 4 of 9 carved symbols in the order shown on the clue stone), `drum` (бөөгийн хэнгэрэг — clue drum flashes a long/short rhythm of 5–6 beats; solver taps it back), `stars` (одны зураг — clue shows a constellation in the other world's sky; solver connects 4–5 stars on a 4×3 grid), `shagai` (шагай — clue shows 4 ankle bones as морь/тэмээ/хонь/ямаа; solver flips 4 bones to match), `riddle` (Keep-Talking style: solver sees 3 coloured stones and a number dial; clue is a short rules table that turns the colours into the number).
Rules: solver alone can't brute-force it (≤ 1 in 50 to guess); clue alone is useless without the device; big touch targets (≥ 44 px), fits 844×390 without scrolling, Mongolian text, the game's look (black, Georgia titles, warm off-white, red #d0343a / blue #7fa7e6), no emoji. Each module must also work in solo mode (the player walks to the clue, reads it, switches back and solves).

## Operation: Tango-style tasks (owner's direction: "one sees it and tells, the other does it")
The core loop of every chapter is **asymmetric information**: one player sees something only on their screen and describes it; the other acts. Besides the puzzle overlays above, the engine supports two level-level tools (lead implements):
- **Dark zones** — `worlds[w].dark: [{x0, x1}]`. Inside, that world's screen is pitch black except a small circle around its own character (the player can't see pits, blocks or enemies). The **other** world draws a glowing "ghost map" of that region (ground edges, gaps, blocks of world w, plus the partner's position as a small light) so the other player can guide: «зогс… одоо үсэр… баруун тийш 3 алхам».
- **Hidden threats** — enemy def flag `seenBy: 'other'`: the enemy lives and kills in its own world but is drawn **only in the other world** (as a shadow). E.g. an invisible shadow-wolf hunting the brother that only the sister can see and warn about. (Engine streams its position online.)
Puzzle kinds added for this style: `split` (each player has half of a code and a lock — info must flow both ways: both a puzzle and a clue in each world, see Puzzle contract) and `maze` (solver stands before branching cave doors and must choose a sequence of 4 doors; the other world shows the map from above).

## Level design rules (v2)
- Only one world visible per screen → design for conversation: patrol timings, positions, clue contents must be described aloud.
- Online: both act at the same time. Solo: whenever a switch is expected, the idle character must be safe.
- Each chapter from ch2 on: at least 2 puzzles, clue always in the other world, placed so that the clue reader is safe while reading/describing.

## Phase 1 — engine foundation (engine stream, 2026-12-01)
Brief: `docs/design/phase1-brief.md`. Target data: `docs/design/ch1/sections.md` §6. Tests: `python3 tests/engine/test_engine.py`.

**New modules** (loaded before the levels; `game.js` still runs without them — legacy chapters only, no hint ladder):
| File | Global | Role |
|---|---|---|
| `js/parts.js` | `TW.parts`, `TW.D`, `TW.partsys` | part registry `TW.parts[id]`; `TW.D(easy, normal)` marker resolved at part load; `partsys.list(chap)` (`[null]` = legacy), `get(id)` (missing id → flat placeholder + warning), `resolve(v, diff)`, `seedFor(chSeed, partId)`, `hash` |
| `js/save.js` | `TW.save` | progress v2 under the old key `tw.progress`; `load()` migrates v1 in place (unknown fields kept), `save(p)`, `migrate(raw)`, works without storage |
| `js/hints.js` | `TW.hints` | pure hint-ladder functions: `init(stage, i)`, `step(H, dt, diff)`, `fail(H, diff)`, `visible(H, level, world)`, `pos(field, S)`, `timers(diff)` |
| `js/debug.js` | `TW.debug` | `?debug=1` or F3: canvas panel (chapter/part, stage + hint level/timers, positions + checkpoint index, fps, net mode/role/seed, difficulty). `on`, `toggle()`, `draw()`, `lines()` |
| `js/levels/test/chT.js` | — | hidden fixture `chT` (`hidden:true`, listed only with `?debug=1`): `chT_a` (two worlds, noDeath, talk stage) → `chT_m` (memory) → `chT_c` (deaths allowed, meet exit) |

Tuning lives in one object `TW.CFG` (top of `game.js`): fade 0.6 s, exit radius 45, interact cooldown 0.3 s, pull-back {hold 0.35, dur 1.5, lift 46, ring 20}, net {st 0.2 s, readyTimeout 5 s, readyResend 1 s, syncAfter 6 s, seqJump 2000}, hint {t2 [30,60], t3 [75,120], f2 2, f3 4, legacy {swap 5, ring 12}}.

**Parts.** `CHAP` = chapter, `CH` = current part's level (part merged with chapter `id/num/title/endText`, so `CH.id` is still the chapter id; `CH.partId`, `CH.partIndex`). Exit of a non-last part → `S.mode 'trans'` (fade out 0.6 s, white `244,242,238` into a memory part, else black) → part loaded → fade in 0.6 s. Last part → the old ending. `resume` saved and `TW.on('part')` fired whenever a part becomes playable. Part seed = `chSeed ^ hash(partId)`; a legacy chapter keeps the chapter seed. Restart = current part, keeping the chapter clock, counters and that part's hint ladders; restart from the end screen replays from part 0 with a fresh clock. Modes: `title | play | trans | wait | ending | done`.
Loader accepts both formats: numbers / `{x,y,w,h}` and §6 `[x,h]`, `ground:[x0,x1,h]` (h in physics; drawn as a plain silhouette until Phase 2), blocks `{x,w,top,th}`, `deathY`, lever `h`, `swap:false` (hides ⇅), `noDeath`, `memory`, `exit:{kind,x,r}` (`walk`: cx ≥ x−r; others: on ground within r, default 45; the ovoo is drawn only for legacy / `meet` / `pass` exits). Unknown fields (`env`, `camY`, `vista`, …) are kept for Phase 2.

**Memory parts** (`memory:true`): both characters live in world 0 (`worldOf(c)`), one shared camera framing both, view always world 0, HUD icon = controlled character; solo ⇅ switches control only; online both phones draw both (partner = puppet), world-0 levers/plates/targets are mirrored with `trig`/`held`.

**No-death** (`noDeath:true` on a part, else the chapter; set on ch1): death → `pullBack` (partner's ring red/blue, arc back to the last checkpoint `[x,h]`, 1.85 s, no dissolve / death sound), `S.pulls++`, `TW.on('pull', {who, why})`, counted as a fail. Real deaths unchanged elsewhere.

**Hint ladder** (one per stage index, `S.hints[i]`, current `S.hint`; a stage that comes back keeps its ladder; a restart of the same part carries them, a new part starts fresh): ① `stage.soft` always · ② `stage.cue` after t2 s / 2 fails · ③ ring `stage.ring` or legacy `stage.hint` after t3 s / 4 fails. `talk:true, teller, doer`: ①② only in the teller's world, ③ only in the doer's (in a memory part teller / doer = the controlled character). Targets: `{world, x, y|h, show, r}` or `{world, obj}` or a function of S. Fails = deaths, pull-backs, puzzle fails, `TW.emit('fail', {why})` from level code, and the partner's fails online. Placeholder glow for ①②; art can take over with `TW.envArt.hintCue(ctx, target, level, t, PAL)`. Solo ⇅ pulse from level ② towards the world of the highest visible hint. **Legacy stages** (only `stage.hint`, no `soft`/`cue`/`ring` — ch1/ch2) keep the old early help: ⇅ after 5 s, ring after 12 s, any difficulty. `TW.on('hint', {chapter, part, stage, id, level})`. Level code must `TW.emit('fail')` only on the phone that owns the event (it is forwarded to the partner). `setDifficulty()` mid-part changes hint timers at once; `TW.D` level values apply from the next part / restart.

**Difficulty** `'easy'|'normal'`: saved in progress; session value `S.difficulty`, `S.easy`, `S.D(e,n)`; level data `TW.D(e,n)`. Online: host's value travels in `start` (and `{t:'diff'}` if changed mid-game); the guest's saved preference is not changed.

**Wordless HUD**: world labels replaced by drawn icons (brother: brown cap + warm dot; sister: red ribbon); desktop «⇅ Q» → drawn arrows; puzzle header has no visible text — `#twpz` gets `aria-label`, `data-kind`, `data-mode` (`clue|solve`), `data-split` (`1|0`) for the UI stream's icons; `.ti`/`.su` carry `aria-label`s.

**Net messages (new / changed)** — every message except `st` is stamped `{seq, ep, pi, run}` (per-page counter, per-page id, sender's part index, chapter run). net.js passes the sender's presence id as the 2nd argument of `message` handlers. Receivers: accept only the current partner's id (`TW.net.peer().id`); dedupe per sender id (`seq ≤ last` dropped, a jump > `seqJump` ignored without moving the counter, a new `ep` starts a fresh counter, so nothing can mute the partner for good); the dedupe state is cleared whenever a room is created / joined / left; in-part events (`st, trig, held, call, death, fail, exit, state`) from another part and part-flow messages (`part, ready, exit`) of another run are dropped. Network ids are looked up as own properties only (`S.obj` has a null prototype; chapters / parts checked with `hasOwnProperty`). Events sent while net.js reconnects are queued (in order) instead of dropped. Interact cooldown 0.3 s (cleared when an overlay closes).
- `{t:'start', chapter, seed, part, difficulty}` host → guest.
- `{t:'st', pi, x, y, vx, face, onGround, dying, cpi, pull?, crates?, sh?}`.
- `{t:'trig', id, src?}` — every target of a lever / puzzle is sent: other-world targets trigger, same-world ones (`src:1`) and the source itself are records for sync / memory parts.
- `{t:'death', who, pull?}`, `{t:'fail', why}` (hint ladders stay in step).
- `{t:'part', i, seed}` host decides the exit → both fade; `{t:'ready', i}` guest when loaded and **every 1 s while waiting**; host when the guest is ready or after 5 s (= start signal), and as an answer to any guest `ready` for the part it plays. A guest still waiting after 6 s sends `syncReq`.
- `{t:'sync', ch, i, seed, pseed, difficulty, role, mode, paused, objs:[[id,on,p,held]], crates:[[id,x,y]], pz:[ids], cp:[[x,h,i],[x,h,i]], time, deaths, pulls, fails, whole}` host → guest when the partner re-appears (presence back or a new client id), on `{t:'syncReq'}` (guest after its own reconnect / after 6 s in `wait`) and after the host's own reconnect. Merge rule (both directions): levers / puzzles / gates / bridges only ever turn on (OR, `p` = max); plate `held` comes from the plate owner's phone; crates from the crate owner (role 0) — a fresh role-0 guest takes the synced positions; afterwards every lever / puzzle that is on gets its targets on. A guest in the same part merges (and leaves `wait` if the host plays that part); otherwise it starts the chapter at that part (in `wait` when the host waits) and restores objects, crates, checkpoint, clock, pause. `TW.on('sync', {sent:true})` fires on the host *before* the state is taken, so the host UI can resume first (no pause flash). In `ending` / `done` the host answers with `{t:'exit'}`. Not sent while the host's UI says `at:'lobby'`; during a fade it is sent once the next part is loaded.
- `{t:'state', objs:[[id,on,p,held]], tg:[ids]}` guest → host in reply to every sync: its own world's objects and the other-world targets of its levers / puzzles that are on; the host merges (never turns off).
- `{t:'restart', i}` restarts part i: the sender bumps `run`; a receiver restarts only for a newer run (a crossing `part` of the old run is then dropped; simultaneous restarts pick the same run and cancel out). `{t:'diff', d}`.

**API (`TW.game`)** — additions to the old ones:
`startChapter(id, {mode, role, seed, part, difficulty})` (`mode:'online'` = `startOnline`), `startSolo(id, opts)`, `startOnline(id, {part, difficulty})`, `progress()` → `{v:2, unlocked, best:{id:{time,deaths,pulls}}, resume:{id:{part, partId, t, seed, time, deaths, pulls, whole}}, resumeOnline:{…}, difficulty}`. **Resume rule:** `resume` (the solo «Үргэлжлүүлэх» target) is written only by solo play, `resumeOnline` only by online play (unused until online resume exists). A solo start at the saved part reuses its chapter seed (puzzle answers / clues stay the same) and, past part 0, continues its clock; «Шилдэг» is recorded only for whole runs (started at part 0, `whole`). `resumeTarget()` → 1) newest solo resume of an unfinished chapter, 2) first unlocked chapter without a best at part 0, 3) newest solo resume of a finished (replayed) chapter, 4) `null` (follows `partId` if parts were reordered; hidden chapters only with `?debug=1`); `setDifficulty(d)`, `difficulty()` (session value while playing, else saved), `chapters()` (+ `parts`, `resumePart` (null = none), `hidden`, `noDeath`), `current()` (+ `part`, `partId`, `parts`, `memory`), `hint()`.
Events: `part {chapter, index, id, memory}`, `progress (v2 object)` after every save, `difficulty (d)`, `hint`, `pull`, `fail {why, engine?}`, `sync {sent:true, chapter, part}` (host) / `{sent:false, chapter, part, fresh}` (guest), `chapterStart` (+ `part`, `parts`, `difficulty`), `onlineStart` (+ `part`, `difficulty`, `sync` when started by a sync), `chapterEnd` (+ `pulls`, `whole`, `noDeath` — the end screen should omit the deaths line when `noDeath`), `debug {on}`.
Test hooks: `__game.CHAP()`, `__game.frame()` (last render: view, hud, chars, ring, cue, pull, fade, swapHint, debug), `__game.onNet`, `__game.NET`, `__game.CFG`, `__game.debugInfo()`.

**Known limits (deferred to a later phase, review m7 / nits):**
- Online cannot resume at a saved part yet: the lobby's «Эхлэх» always starts part 0 (`startOnline(id, {part})` exists; the host's `resumeOnline` entry is kept for it).
- A host reload ends the room (net.js has no host migration); only a guest rejoin is supported.
- No authentication on the channel: a client that copies the partner's presence id and `ep` can still inject events (the per-sender dedupe only guarantees it cannot mute the partner permanently).
- `window.__game` exposes test hooks (`onNet`, `NET`) and `index.html` ships the hidden `chT` fixture; put both behind `?debug=1` before a store build.

