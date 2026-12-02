# Phase 1 — independent code review

Reviewer: independent senior reviewer, not an author of the code. Date: 2026-12-01.
Scope: `diff -ru` of the released clone (`/home/claude/alive-my-sister`, HEAD) against the working copy, checked against `docs/design/phase1-brief.md` and the Phase 1 sections of `docs/ARCHITECTURE-v2.md` and `docs/ui-notes.md`. Code snapshot: `js/game.js` 21:11 and `js/ui.js` 21:29, unchanged during the review. (`tests/engine/test_engine.py` and `tests/qa/run_all.py` were edited by someone else while I worked.)

## Verdict: **request changes**

The solo foundation is solid: parts, fades, save/migration, difficulty, the hint ladder, no-death pull-back, the wordless HUD and overlays, and the debug panel. ch1 and ch2 still play end to end. The UI stream's work is careful about accessibility and reduced motion. Both suites pass: `tests/engine/test_engine.py` (8/8 groups, 119 checks) and `tests/qa/run_all.py` (7/7).

The **online flow added in Phase 1 has two hard locks that cannot be recovered without a page reload**, and the **rejoin sync can softlock the game**, including a real softlock in ch2. The current tests only cover the cases where no message is lost or reordered and the partner never changes, so they do not see any of this. Fix the 2 blockers and the major issue before release. The minor issues can follow.

All findings marked **[repro]** were reproduced with Playwright against `?net=local` on two or three pages (scripts in `/tmp/review/t*.py`, outside the repo; worth porting into `tests/engine/`). Every other finding was checked by reading the code. Anything I could not back up was dropped.

---

## Blockers

### B1. Dedupe "retires" an `ep` for the page's whole lifetime → a partner you played with earlier is silently ignored **[repro]**
`js/game.js:327` (`NET.in`, `NET.retired`), `js/game.js:332-337` (`netDup`), `js/game.js:349` (the dedupe runs before the `start`/`sync` handling).

- **Scenario A (normal use):** the guest page G plays with host H1, then with host H2 (H1's `ep` is retired), then again with H1 without H1 reloading. Every stamped message from H1 is dropped, including `{t:'start'}`. G stays on «Найз чинь бүлгээ сонгож байна…» forever. The same happens on the host side: all of the returning guest's events are dropped (`ready`, `trig`, `held`, `death`, `fail`, `pause`, `restart`, `syncReq`), while its `st` still moves the puppet, so it looks connected. `NET.in` and `NET.retired` are never reset (not on create/join, `leaveOnline`, `start` or `sync`). Repro output: round 1 started, round 2 started, round 3 `guest started: false, netDup: 1`.
- **Scenario B (hostile or stray message):** a single message with an unknown `ep` permanently retires the real partner. Anyone on the channel `two-worlds:<4 letters>` can send one: net.js accepts unknown senders on purpose (`js/net.js:124-126`) and the publishable key is public. Repro: after one forged `{ep:'forged'}` message, a real host `trig` for `GA` was dropped.
- **Fix:** scope dedupe state to a room and a sender. Clear `NET.in` and `NET.retired` when a room is created or joined (`status: connected` with detail `host`/`guest`) and in `leaveOnline`. Key the dedupe by the net.js sender id (`env.f`; pass it to the `message` handler) together with `ep`. Retire an `ep` only when the *same sender id* shows up with a new `ep` (a reload) or when net.js reports a different peer. Treat `start` and `sync` from the current peer as a reset of the inbound counters. Add a test: H1 → H2 → H1 without reloads.

### B2. A guest in `wait` can never leave it, not even after a successful sync → black (or white) screen forever **[repro ×2]**
`js/game.js:567-572` (`updateWait`: the guest only waits for `NET.go`, with no timeout and no resend), `js/game.js:376-383` (`onPartMsg` accepts any `part` without checking which chapter run it belongs to), `js/game.js:398-420` (`applySync`, same-part path: merges objects, sends `ready`, but never calls `partBegin()`; `m.mode` is sent at `:390` and never read), `js/game.js:330` (`netSend` silently drops while the channel reconnects).

- **Scenario A (network blip during a transition):** the guest receives `{t:'part'}`, fades and sits in `wait`. Its channel then blips, so the host's `{t:'ready'}` is lost. The host also times out after 5 s exactly when the guest is unreachable, and its `ready` is lost the same way. When the guest reconnects it sends `syncReq` and the host answers with `sync` (mode `play`). The guest takes the `same` path (`fresh:false`) and **stays in `wait` at fade 1.0**. Repro: 10 s after the sync, host `play`, guest `wait`, fade 1. The UI's `onSync` even hides «Найз чинь гарлаа», so the player is left with a blank screen.
- **Scenario B (race):** the host's `{t:'part', i:1}` crosses the guest's `{t:'restart', i:0}` in flight (the guest pressed «Хэсгийг дахин эхлэх» just as the host reached the exit). The host restarts part 0. The guest restarts part 0, then applies the late `part` and enters `wait` for part 1, which the host will never start. From then on each side drops the other's `st` because the part indices differ. Repro: 20 s later, host part 0 `play`, guest part 1 `wait`, `NET.go = -1`.
- **Related:** `sendSync` returns false in `ending`/`done` (`:389`), so a guest that missed `{t:'exit'}` keeps playing while the host shows the end screen. It recovers only when the host starts another chapter.
- **Fix (do all of these):**
  1. While in `wait`, the guest resends `{t:'ready', i}` about once a second.
  2. The host answers *any* `ready` for the part it is playing (or waiting in) with its own `ready`. This is idempotent.
  3. After about 6 s in `wait`, the guest sends `syncReq`.
  4. In `applySync`, when `m.mode==='play'` and the guest is in `wait` for `m.i`, call `partBegin()`. When `m.mode==='wait'`, a `fresh` guest should also wait instead of starting at once (today it starts playing a round trip early).
  5. Stamp `part`/`ready`/`restart` with a chapter-run counter (incremented on every `startChapterInternal`) and drop `part` messages from an older run.
  6. In `ending`/`done`, answer `syncReq` with `{t:'exit'}`.
  7. Add tests that drop the host's `ready` and cross `part` with `restart`.

## Major

### M1. Rejoin sync goes one way and is incomplete → softlocks, including ch2 «Харанхуй агуй» **[repro ×2]**
`js/game.js:310-317` (`triggerTargets` sends `trig` only for targets in the *other* world; `netObj` records only the source), `js/game.js:385-397` (`sendSync` sends only what the host has recorded; crates are excluded at `:391`), `js/game.js:409-413` (merge: the host's world wins and can turn the guest's copy back off), `js/game.js:330` (`netSend` drops events while reconnecting, even though net.js would queue them: `js/net.js:135-148` accepts sends while `reconnecting` and flushes them in order).

- **Scenario A:** the sister (guest) pulls lever `LA` during her own reconnect window. The `trig GA` never leaves the page (netSend sees `connected === false`), but `NET.seq` still advances, so the host cannot notice the gap. After the reconnect, `sync` restores `GA = off` and the guest's own copy of `GA` is reverted too. `LA` stays on and cannot be pulled again (`doAction` requires `!l.on`). The host's gate never opens. Repro: host `{LA:false, GA:false}`, guest `{LA:true, GA:false}`, and re-pulling does nothing. The same happens for anything the host misses during *its own* blip, because there is no host-side `syncReq`.
- **Scenario B (ch2, no blip needed):** the host plays the sister, the guest plays the brother. The brother solves `PZ2` (world 0), which opens `G2` (also world 0, a same-world target, so no `trig` is sent). The host records only `PZ2`. The brother's page reloads and rejoins. The fresh sync restores `PZ2 = on` and `G2 = off`. The puzzle cannot be reopened (`!o.on` check) and the gate is shut, so **ch2 cannot be finished**. Repro: `rejoined brother objs {PZ2:true, G2:false}`, `can re-open PZ2? false`.
- **Fix:**
  1. `netSend` should hand events to `TW.net.send` whenever the client is in a room (`TW.net.code`), not only when `connected`. net.js already queues up to 1000 messages and keeps their order.
  2. Record every object change on both sides: send `trig` (with `src`) for same-world targets too, or send a list of own-world objects that are on with each `st` keyframe or on request.
  3. After `applySync`, the guest replies with its own authoritative state, e.g. `{t:'state', objs:[own-world objects that are on]}`, and re-sends `trig` for other-world targets of its levers and puzzles that are on. The host merges, never turning anything off. The host should also be able to send `syncReq` after its own reconnect.
  4. Include crates when the guest is role 0 (see m5).

## Minor

### m1. Part restart and resume corrupt «Шилдэг» times and death counts **[repro]**
`js/game.js:1352` (every `startChapterInternal` carries `time:0, deaths:0`), `js/game.js:1406-1408` (`restart()` = restart the current part through `startChapterInternal`), `js/game.js:595` (best = `S.time`). Resuming at the last part (or restarting it) and finishing records only that part's time as the chapter best. Repro: chT resumed at part 2, then `best.chT = {time:1, deaths:0}`. The end screen shows the partial time too. This does not matter for today's one-part chapters, but it will in Phase 2 with 11 parts.
**Fix:** on restart, keep `time`/`deaths`/`pulls` from the current session (pass the carry into `startChapterInternal`). Store the elapsed time in `resume`. Record `best` only for runs that started at part 0 (or mark resumed runs and skip them).

### m2. Online play and replays overwrite the solo «Үргэлжлүүлэх» target
`js/game.js:531-535` (`partBegin` → `saveResume` in every mode), `js/game.js:1332` (`resumeTarget` = newest entry). A part played online, even as the guest, becomes the solo player's continue point, possibly a chapter or part they never reached alone. Replaying a finished chapter from the list and quitting also takes over the main button until that chapter is finished again. This may be intended, but the brief does not say so. **Fix (if not intended):** save `resume` only in solo, or store online resume points under a separate key.

### m3. Legacy hints in ch1/ch2 now appear 10× later (product decision to confirm)
`js/game.js:1273` (⇅ pulse from ladder level ②), `js/game.js:489-493` with the ③ timers. The brief maps `stages[].hint` to level ③. Since ch1 and ch2 have no `soft`/`cue` data, levels ①② draw nothing. The **first visible help moves from 5 s (⇅) and 12 s (ring) to 60 s and 120 s** (30/75 s on easy). In ch1, the solo tutorial, the early ⇅ pulse was the main hint to switch worlds. Also, at level ② the ⇅ pulse points at the world of the ③ target, so for a `talk` stage it sends the player away from the teller's ② cue, and a player already in the doer's world at level ② sees nothing. **Fix:** confirm with the owner. Options: give ch1/ch2 `cue` = the old target at level ②, or keep the legacy 12 s ring for chapters without ladder data. Make the ⇅ pulse point at the world of the highest *visible* hint.

### m4. Hint ladder progress is thrown away when the stage index goes back, and on part restart
`js/game.js:470-480`. `setStage` builds a new ladder (t = 0, fails = 0) every time `computeStage()` changes, in either direction. Position-, crate- or plate-based `done` conditions can go back. Example: ch1 stage 1 `S.obj.C1.x>=1470`: if the brother pushes the crate back left, he loses the stage-2 ladder. Restarting a part, the clearest "I'm stuck" signal, also resets the ladder to ①. **Fix:** keep ladder state per stage index (`S.hints[idx]`, carried across a restart of the same part), and never reset a ladder that already exists.

### m5. Sync leaves out crates
`js/game.js:391` (`o.type!=='crate'`). When the host plays the sister and the brother (guest, the crate owner) rejoins fresh, all crates go back to `home` and the brother's `st` then pushes those positions to the host. Crate progress is lost (e.g. ch1 `C1` under the ledge). **Fix:** send `[id, x, y]` for crates in `sync` and apply them when the guest is role 0.

### m6. Network input is not validated (malicious or stray peer)
`js/game.js:359-360` (`S.obj[m.id]` for `trig`/`held`), `js/game.js:409` (`S.obj[a[0]]` in `sync`), `js/game.js:399,404` and `startOnlineGuest` (`TW.chapters[m.ch]`). With an id of `'__proto__'`, `S.obj['__proto__']` is `Object.prototype`, so `o.on = true` pollutes **every object** in the page. **[repro]:** `({}).on === true`, `({}).held === true` after one `sync`. The same trick on `m.ch` starts a "chapter" made from `Object.prototype`. The `trig`/`held` and `start` paths existed before Phase 1; `sync` widens them. No network data reaches `innerHTML` (checked: puzzle data is generated locally, and presence `ch`/`diff` are validated in ui.js), so there is no XSS. **Fix:** look ids up with `Object.prototype.hasOwnProperty.call(S.obj, id)` (or make `S.obj` with `Object.create(null)`), check `ch` the same way, and drop messages whose sender is not the current peer (see B1).

### m7. Online cannot resume at a part; a host reload ends the room
`ui.js` «Эхлэх» → `startOnline(id, {difficulty})` always starts part 0. Only a *guest* rejoin is supported, because a reloaded host has lost its room. With 11-part chapters (Phase 2), any online session that is interrupted restarts the chapter from the beginning. **Fix (Phase 2 decision):** let the host start at its resume part (pass `part` to `startOnline`), and/or let the guest take over the room when the host disappears.

## Nits

1. **Talk stages in memory parts:** teller and doer are matched against a *world* (`js/hints.js:43-50`). In a memory part everything is world 0, so a `talk` stage with teller 1 never shows ①②, and one with doer 1 never shows ③. Match against the role or controlled character there, or reject `talk` in memory parts.
2. **save.js prefers stale storage over memory** after a failed write (`js/save.js:44-49`): when `getItem` works but `setItem` throws (quota), `load()` returns the old stored value and ignores `mem`. Keep a "last write failed" flag and return `mem` in that case.
3. **Per-frame allocations:** `drawHud` builds a radial gradient every frame for the brother (`js/game.js:1235`); `render` creates 4 arrays (`:1268`) plus `[1,2]` (`:1167`). These are small, and the measured `update+render` cost is no worse than the released build (≈0.2–0.4 ms vs 0.3–0.6 ms, headless ch1), but caching them is cheap. `loadPart` calls `layout()` (`:528`), which reallocates the canvas on every part load and restart. Call `updateCams` only.
4. **The guest flashes the pause menu after every sync while the host was paused:** the sync carries `paused:true` (the host UI paused for «Найз чинь гарлаа»), and the host's `pause:false` follows right after, so focus jumps. Either have the host UI unpause before `sendSync`, or leave the pause state out of `sync` when the host UI is about to resume.
5. **ui.js `doJoin` runs after a sync already started the game:** net.js replays early messages inside `enter()`, before `join()` resolves. `.then` then sets `L.at='lobby'` and calls `setView('room')` while the state is `playing` (`js/ui.js:410-417`). This is harmless today because nothing re-publishes `L.at`, but guard it with `if(state==='playing') return;`.
6. **ch1 end screen** says «0 удаа үхсэн» in a no-death chapter (`js/ui.js:1027`). `chapterEnd` carries `pulls`, but the UI does not use it. Hide the death count when the chapter has `noDeath`.
7. **ch2 stage comments** are numbered wrongly after a stage was removed (`js/levels/ch2.js:73-91`: 0, 1, 3, 4, 5, 6, 7, 7, 9, 10).
8. **`TW.emit('fail')` from level code** is forwarded to the partner (`js/game.js:1464`). Stage functions run on both phones, so a fail emitted from shared level logic counts twice. Document "emit only on the phone that owns the event", or stop forwarding level fails.
9. `setDifficulty()` in the middle of a part changes hint timers at once but `TW.D` level values only at the next part or restart. Document this.
10. `window.__game` exposes `onNet`/`NET` in production, and `index.html` ships the `chT` fixture. Both are fine for a prototype; put them behind `?debug=1` before a store build.

---

## Checked and found OK
- **Sequence wrap:** `seq` is a JS number (exact to 2^53), so it does not wrap in practice. **Reload:** a reloaded page gets a fresh `ep` and empty inbound state, and the guest-reload path restores part, objects, checkpoint, clock and pause (existing test 4b).
- **Duplicates within one peer:** dropped (`seq ≤ last`). `trig`/`held` are idempotent anyway. `st` has no stamp and is idempotent. I found no way for a duplicate from the *same* sender to get through.
- **Order:** net.js keeps sends in FIFO order (only `st` is coalesced), and the `early` buffer replays in order. The `IN_PART` filter only drops events that cross a fade, which is harmless.
- **Timers and listeners:** puzzle `setTimeout`s are guarded with `S.pz===z`, Session timers are cleaned up on close, and every new listener (`fail`, net `status`, F3, MutationObserver) is registered once. Hint timers are stepped by frame, not wall clock. Puzzles are closed on part change, restart and pull-back.
- **Solo freeze while a puzzle is open:** the same as the released build (`update` skips play, ladder and clock).
- **No-death:** the pull-back takes 1.85 s (≤3 s), fires no `death` event, sound or dissolve, counts as a fail, closes the puller's own puzzle, excludes the puller from plates and exits, and lands on the last checkpoint. ch1 has no enemies, so respawning enemies on landing does not matter there.
- **Save:** v1 → v2 migration keeps `unlocked`, `best` and unknown fields, and writes once. Corrupt JSON and private mode fall back to memory. The released engine can still read a v2 save (it only needs `unlocked` and `best`).
- **Hint ladder:** the teller/doer rules match the brief for normal two-world parts. Fails are counted once per phone (`engine:true` stops echo loops).
- **ch1/ch2 compatibility:** the loader handles both data formats, legacy seeds are unchanged (`seedFor` keeps the chapter seed for the implicit part), the exit radius and host-only exit are the same as before, and the QA playthroughs (solo ch1, solo ch2, online ch2) pass.
- **Accessibility and security in the UI stream:** icon-only buttons carry Mongolian `aria-label`s, status text sits in `role=status` live regions, `#twpz` keeps its dialog name, and `prefers-reduced-motion` also restores the stroke-drawn icons. `innerHTML` only receives author-written SVG.

## Note on test artifacts
Running `tests/qa/run_all.py` (required by the brief's Definition of Done) rewrote `tests/qa/results.json` and `tests/qa/shots/*.png`. I made no other changes to the working copy apart from this file.
