# Phase 1 brief — engine foundation (no art needed)

Internal brief. Code and code comments in English; anything the player sees follows the wordless rule below. Read `docs/design/ch1/sections.md` §3, «Нийтлэг дүрэм» (§4 intro) and §6 for the target data formats; Phase 1 builds the foundation for them, not the chapter content.

## User decisions that apply now
- Chapter 1 has **no deaths**: falling, drowning, the avalanche → the sister's red ring pulls the brother back (≤3 s, no dissolve, no death sound). Deaths start in chapter 2.
- **Wordless while playing**: no text on screen during play. The world labels «АХ - АМЬД ЕРТӨНЦ» / «ДҮҮ - ҮХЭГСДИЙН ЕРТӨНЦ» become small icons; puzzle overlay labels become icons (keep `aria-label`s in Mongolian). Text stays only in menus (title, lobby, pause, chapter list, end screen).
- Difficulty: **Хөнгөн / Энгийн** (`'easy' | 'normal'`, default `'normal'`).
- Шулам moves to chapter 3 (the lead removes it from `js/levels/ch2.js`; keep `enemies.js` code).
- Controls and new verbs are Phase 2; do not change controls now.

## Work split (parallel; do not edit the other stream's files)
- **Engine stream** owns `js/game.js`, `js/net.js`, new `js/parts.js` / `js/save.js` / `js/hints.js` (or similar), new test-fixture levels under `js/levels/test/`, and the `<script>` tags in `index.html`.
- **UI stream** owns `js/ui.js`, `css/*.css`, `js/puzzles.js` + `js/puzzles-b.js` label markup only, and the `<style>` block in `index.html`. It talks to the engine only through the API below.
- **Lead** edits `js/levels/ch2.js` and docs.

## API contract (engine provides, UI uses)
```js
TW.game.startChapter(id, {mode, role, seed, part, difficulty})   // part: index to resume (optional)
TW.game.progress()        // → {v:2, unlocked:[], best:{}, resume:{ch1:{part:3, partId:'ch1_m2'}}, difficulty:'normal'}
TW.game.resumeTarget()    // → {id:'ch1', part:3} | null   (what «Үргэлжлүүлэх» should start)
TW.game.setDifficulty(d)  // 'easy'|'normal'; saved in progress; online: host's value is sent in the start message
TW.game.difficulty()
TW.game.chapters()        // existing; add parts:n and resumePart per chapter
TW.on('part', {chapter, index, id, memory})   // fired when a part starts
TW.on('progress', progress)                    // fired after every save
TW.on('difficulty', d)
```
Old progress (`{unlocked, best}` in `tw.progress`) must migrate to v2 without losing anything.

## Engine stream scope
1. **Parts.** `TW.parts` registry. A chapter may list `parts:[ids]`; a legacy chapter (current ch1/ch2 format) is one implicit part. Exit of a part → 0.6 s fade (white into a memory part, black otherwise) → next part → 0.6 s fade in. Last part → existing chapter end. Save `resume` at every part start.
2. **Memory parts** (`memory:true`): both characters in world 0, one shared camera framing both, ⇅ hidden unless solo (solo ⇅ switches which character you control, camera stays shared). Online: both phones render both characters in world 0 (the partner is the network puppet).
3. **Online part flow.** Host decides exits: `{t:'part', i, seed}`; both send `{t:'ready', i}`; host starts when both are ready (5 s timeout). Part seed = chapter seed ^ hash(partId).
4. **Reconnect.** When the peer rejoins the same room, host sends `{t:'sync', …}` (part index, seed, difficulty, object states, puzzle states, checkpoint per world); the guest restores and continues. No double triggers: trigger events carry `{id, seq}`; receivers ignore seq ≤ last seen; local interact has a short cooldown.
5. **Hint ladder.** Per stage: ① environment cue always; ② after 60 s or 2 fails (easy 30 s); ③ hint ring after 120 s or 4 fails (easy 75 s). `talk:true` stages show ①② only to the teller's world and ③ only to the doer's. Fails = deaths/pull-backs, puzzle fails, `TW.emit('fail', …)`. Existing `stages[].hint` keeps working as level ③.
6. **Difficulty plumbing** into the state and level data (a helper like `D(easy, normal)`).
7. **No-death mode.** Part/chapter flag `noDeath:true`: replace death with the red-ring pull-back respawn at the last checkpoint (≤3 s), counted as a fail for hints. Put `noDeath:true` on the current ch1 now.
8. **Wordless HUD** in the canvas: replace the two world-label texts with small drawn icons (brother: brown cap + warm dot; sister: red ribbon).
9. **Debug overlay**: `?debug=1` or F3 toggles a small canvas panel: chapter/part id, stage id, hint level + timers, positions, checkpoint index, fps, net mode/role/seed, difficulty. Off by default.
10. **Test fixture**: hidden chapter `chT` (only listed with `?debug=1`) with 3 tiny parts (normal → memory → normal) to exercise loader, fades, save/resume, online part flow.

## UI stream scope
1. «Үргэлжлүүлэх»: «Ганцаараа тоглох» resumes `resumeTarget()` (part-level); the chapter list shows part progress; starting a chapter from the list starts at part 0. The opening-film rule stays (first solo start of ch1 part 0 only).
2. Difficulty selector: a small Хөнгөн / Энгийн toggle on the title screen (or a settings sheet) and in the online lobby (host chooses; the guest sees the host's choice). Calls `setDifficulty`.
3. Wordless overlays: every in-play text in the puzzle overlays (`js/puzzles.js`, `js/puzzles-b.js`, `#twpz` header «title / subtitle», buttons like «Чи хийнэ», «Батлах», «Дахин үзүүлэх») becomes an icon or a drawn symbol, with Mongolian `aria-label`s. The pause menu and other menus keep text.
4. Keep everything usable on a 844×390 phone in landscape and with keyboard/gamepad focus as today.

## Definition of done (both streams)
- All existing suites pass: `python3 tests/qa/run_all.py` plus the other `tests/*` runners (update assertions only where the change is intended, e.g. world labels → icons).
- New automated tests for every new system (QA stream will add more afterwards).
- No console errors; 60 fps budget kept.
- Short notes appended to `docs/ARCHITECTURE-v2.md` (engine) or `docs/ui-notes.md` (UI).
