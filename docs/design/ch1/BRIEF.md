# Phase 0 brief — Chapter 1 «Хил» redesign (design only, no code)

Internal brief for the design agents. All design documents you write must be in **Mongolian** (plain, short sentences), with code identifiers, numbers and units in Latin/ASCII. The user reads them on a phone, so use short sections, tables and lists; no walls of text.

## 1. What the user decided (do not re-open these)

- Chapter 1 runs ≈40 minutes (25–35 was the floor; longer is fine if the extra time is good play).
- Solo mode stays: one player swaps characters with ⇅ (Q/Tab). Online: two phones, each sees only their own world, players talk by phone/Discord.
- The opening film (assets/intro.mp4, 62 s) stays as is. It shows: winter night in the ger, the white goat kid outside, the sister follows it into the storm, she calls her brother, he takes the call for the wind, morning: open door, tracks, one felt boot, the wooden horse, search with lanterns, the brother alone calls into the snow, an unseen link forms between the two worlds. Source frames: /home/claude/intro/src/03-*.png … 12-*.png (view them).
- New emotional beats are wanted on top of the film: happy memories of the siblings, and **the moment the screen splits in two** as a playable climax of the opening.
- Шулам (shulam monster) moves to chapter 3. Chapter 2 keeps wolf and raven. Chapter 1 has **no attacking enemy**: the wolf only appears as tracks, a far howl, eyes in a bush, a silhouette on a ridge.
- No words in the game until the very end of the whole game.
- New verbs: jump, crouch/lie down/crawl, sit, pick things up from the ground, hang from and swing on ropes, climb, use found items (small inventory).
- Changing environments: steppe, uphill climb, frozen river / water crossing, dark ravine, downhill sled run, mountain pass with the ovoo.
- Co-op AND solo play must stay interesting, never repeat, and get harder.
- The ending of the WHOLE game must be able to make players cry (film, the brother's thoughts, the sister's letter/drawing, last words…). Options go to the user to choose.
- Keep the player wanting to play until the end.

## 2. Proposed chapter 1 outline (from the plan the user accepted — refine, don't replace)

| # | Section | Minutes | New verb | New two-world rule | Who sees what | Type |
|---|---|---|---|---|---|---|
| 0 | Memory «Чаргаар гулгах» — one shared screen, ends with the split | 4 | sled, lift sister on shoulders, carry | one world, one screen | both see all | shared play |
| 1 | The steppe where the boot was found | 4 | call | her call reaches him as wind | she sees the right tracks | talk |
| 2 | Uphill | 5 | ledge grab, rope throw, crouch | his rope = light bridge for her; gusts visible to her 2 s early | she sees gusts | simultaneous + platform |
| 3 | Frozen river | 5 | throw stone, push ice floe, ride a floating log | his ice = her black flowing water | she sees cracks | talk + platform |
| 4 | Dark ravine | 5 | carry lantern, hang it on a hook | lantern = her safe circle; her echo lights his dark | each sees half | simultaneous |
| 5 | Downhill sled + avalanche | 4 | steer the sled | she sees obstacles early | she sees obstacles | speed, platform |
| 6 | Mechanics exam | 7 | hold a lever while hanging on a rope | combos of all rules | mixed | exam |
| 7 | Ovoo, wooden horse | 6 | assemble the horse, press together | horse becomes a light horse for her | she sees the order | talk + simultaneous |

Extra playable memories (≈1 min each, each teaches something used later): writing her name in the snow (pays off at the game's ending), carving and painting the wooden horse together, the night the goat kid was born (she ties the bell on it). Up to 5 secret memory fragments, each needs both players (one piece in each world), never block progress.

Brother verbs: jump, grab ledge + climb, crouch/crawl (low logs, resist wind), hang/swing/climb rope, pick up/carry/throw (stones, sticks), push/pull crates, sled.
Sister verbs: walk on thin ice, squeeze through small gaps, ring the goat's bell (reveals hidden paths), short float on wind, carry small glowing things.
Items (few, each used several ways): rope, lantern, sled, wooden horse pieces (3), the goat's bell (hers).

## 3. Existing game you must build on (read the files)

- docs/story.md — world rules, 5-chapter arc, endings A «Явуулах» / B «Барих». Keep the world rules; adapt the arc to the decisions above. Note: story.md says the living world gets colder each chapter (autumn → first snow → ice → storm). The new chapter 1 is in deep winter after the storm; resolve this explicitly.
- docs/ch2-design.md, docs/puzzles.md, docs/puzzles-b.md — how levels and puzzles are documented today.
- js/levels/ch1.js, js/levels/ch2.js — level data format (ground segments, blocks, zones grass/bones/water/ice/dark, objects lever/gate/drawbridge/ropebridge/plate/ghostbridge/crate/puzzle/clue, checkpoints per world, stages with done/hint).
- Existing mechanics to keep and reuse in ch1: lever, gate, drawbridge, rope bridge, pressure plate, ghost bridge, crate whose shadow is solid in the dead world, call/echo (◎ rings), noise, hiding in grass, ovoo meet ending.
- Puzzle overlays already built (seeded random per session, `TW.puzzles` contract in docs/ARCHITECTURE-v2.md): symbols, drum (rhythm), stars, maze, shagai, riddle, split. Reuse where they fit instead of inventing near-duplicates; never use fixed answers that a walkthrough could spoil.

## 4. Engine facts and limits (design within these)

- Side view. Logical units: view height ≈203 units on a 19.5:9 phone, view width 440 units, ground line G = 190. Both worlds share the same x axis (same place, two sides).
- Brother hitbox 14×30, speed 120 u/s, jump height ≈62 u. Sister 12×24, speed 118 u/s, jump height ≈61 u. Drawn heights: brother 42 u, sister 33 u. Crate 40×40.
- Slopes, rope swinging, ledge grab, carrying, sled, floating logs, inventory are NEW engine work (Phase 2). Describe them precisely (numbers) so engineers can build them; keep them simple and robust.
- Online: each phone is authoritative for its own world; state sync at 5 Hz plus instant trigger events. Voice latency between players is 0.2–0.5 s: **never require a voice-timed reaction**. Timing windows ≥1 s, or a shared pulse both players see (same beat in both worlds).
- Solo: the player swaps characters; anything needing two simultaneous actions needs a solo variant (e.g. a held lever waits 6 s after the swap).
- Difficulty: Хөнгөн / Энгийн only. Hints come as a ladder (environment first, then a soft highlight); the existing hint ring exists.
- Accessibility: colour is never the only cue (add shape and sound).
- Mobile controls today: pad (left/right), jump, action, ⇅. New verbs must map to few buttons (context-sensitive action, down for crouch, an item button).

## 5. Outputs (one Markdown file each, in docs/design/ch1/)

- story-bible.md — Story writer
- puzzles.md — Puzzle designer
- style-guide.md and asset-list.md — Art director
- sections.md — Level designer (after the three above)
- critic-review.md — Critic (last)

Each file starts with a 3–5 line summary for the user. Mark every open decision for the user as **«Шийдэх: …»** so the lead can collect them.
