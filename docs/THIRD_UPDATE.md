# The third update: what is joined, and how

**It stands on a new world and can only go out with one or after it. Changed on 28 December, 21:40 UTC: the world of 118047543 (page f78e43755) does not go online; the one of `claude/interact-1-next` takes its place.** Branch `claude/third`; no block changes here. Gains marked "maker" are measured by the part's own session and not again here.

| Part | Commit | Gain or cost | Clash and how it was solved | Not checked | Could go alone |
|---|---|---|---|---|---|
| Windows draws each triangle once; fewer drawings near by | 7831a8b85 | Windows: whole picture 20 to 39 % fewer triangles, 5 to 13 % fewer drawings (software browser, Standard). All: near still world 5 to 26 % fewer drawings at Standard, 23 to 38 % on telephones. Page thread not worse, no more than that is known | none | Microsoft's compiler; time on any real card; up to 10 far pixels a picture differ at High (accepted) | yes, engine and shaders |
| Clouds that grow and dissolve in the shared day | 5d69ebe65 | Look. Clear, fair and overcast the same to the pixel while the clock stands (maker). Time not known here | none | Microsoft's compiler, time | yes, engine and shaders |
| Passers-by | 97cc8d486 | Ways .70 to .30 ms, all of the timetable .80 to .45 ms in 999 of 1000 pictures, natively (maker; an earlier version of this was in the base already) | The base had earlier versions of the first four commits. `src/people.h`, `src/people_clock.cpp`, `web/test/folk.mjs`: the part's; `web/menu.js`, `web/net.js`: the base's. `gEach` and `tick` stood there twice | in the browser | yes, engine |
| Who listens looks at who speaks, lips, brows, ways of standing and sitting, footsteps | 16ecb86e6, b101896e4, d31482744, 410e128af | Look and sound. Time not known here | `src/person.h`, `src/person.cpp`, `shaders/person.frag`: both sides kept. The voice session has looked the join over | in the browser together | only with the base: sitting needs its chairs |
| Lawns, evergreens | aa50a4924, docs/trees/third_update.patch | Look: red to green on the eastern South Lawn .76 to 1.02-1.04, film 1.00 to 1.07 (maker) | `shaders/lawn.glsl`: the patch's own; the base's was older | in the browser | yes, shaders |
| Weather chosen by hand is there as a whole | 98335e066 | Mends a fault | none | choosing Clear in the middle of a change | yes, engine |
| Side A's clothes and hands (47f3daaab); who sits at a table; a guard for lists of pictures | 42c7b76e2, 12e2b8440, 1fa856260 | Look | joined by the voice session: three lines met in the four files, both sides kept | in the browser, by day and night, somebody sitting 2 m away | no: goes with the voice line |
| Logged-out walkers reach their stops in time; necklines at Standard | claude/interact-1 6349b0b89 | Mends two faults. Pages with and without it show logged-out characters at different places: everybody has to get it at once | none | in the browser | with the page for all |
| The grid behind walkers; tests on a real OpenGL | d377a1009, 4dcc1f651, 0e09c03e8, fc1c9786c | No grid behind who walks past; edges of standing people move 1.3 % more (maker) | none; Microsoft's compiler and leaves before the sky are through (maker) | in the browser together | yes, engine and shaders |
| **For the next number:** pace | 89dc234fe, 5016fa0f8, c3c1f3a9d, 4ee6128cf | came after the contents were fixed (28 December, 19:27 UTC) | | | |
| **For the next number:** pads and laptops on tables | c182ffa56 | the same | | | |
| **For the next number:** check v 3, first corner; light on Windows; loading's engine half; pools | waiting | | | | |

"Could go alone" is judged from the files each part changes, not tried.

## Found

- `ONLINETEST=1` failed at "never too fast", 98.8 m/s: a logged-out walker shifted 4.9 m before setting off. It came with the base, not with a part; mended in ecb308747 (`src/stroll.cpp`: a way too long for its time).
- The kept answers to what houses hide (6bd5844ef) were in for an hour and are taken back: no gain in a browser, says their maker.

## The last merge (28 December, 23:25 UTC)

In this order: `claude/interact-1-next` c0a6898bb (the new world, heads b7526e2f0, puddles, the backpack 7724f7e71, the door 1d5b3534c as one merge); light on Windows d6bcec9a3 as one merge; pools 66aa856d5; tables c182ffa56, without its line on `d.bagDown`; hands 20052730a and 1ab673ccc; grain sheets never on all helpers 26df3fdd7. To take one of the two merges out again: `git revert -m 1`.

- Grain sheets from the first moment and pictures unpacked ahead: c8b9b5630 (loading session, `web/loader.js` alone, joined with the heads' files in parts, without the six helpers 708ef02d5). By its maker, new world, Standard, 50 Mbit, the same logic: first visit 26.1 s, second 17.6, against 70.6 and 25.7.
- Last pass: GL at two places, a player indoors by day in Lerner (light on people, checked by its maker in Butler only), draws at three tiers and `--multi`, two visitors with a photo, ui, seated, late; rain beginning in the browser by day and by night; the light's 45 views to the byte and Microsoft's compiler once more (both the light's session).

## After the last merge

- 2a4555255 (loading, 21e99b086): messages get their turn between two long pictures. ui 474/0, loader 32/0, line 14/0, short 52/0.
- 0739820ee (loading, 6a43425f9): the door; `src/main.cpp` one place, `web/loader.js`, `web/index.html`. loader 32/0, line 14/0, short 52/0; not yet built.
- Blocks: the world cooked with this engine and with c0a6898bb: 13965 of 13971 files the same; tiers 0, 1 and 2 all the same. So this page goes over the blocks of c0a6898bb, as one set from one cook.
- Microsoft's compiler on aa2527e5d (the light's session): Standard 109 programs, none refused, 365 s (ed2abea95: 410); High 109, none, 601 s (626).
- Rain beginning by day in the browser: good, no GL error.
- **Found:** from the gate one looks through Butler until the pieces of its front have come: from the first picture to the 50th or so (`docs/img/butler_front_series.jpg`, a picture every 7 or so). With the loading session.

## Clashes with `claude/interact-1-next` (tried by the light's session at 034e6f758)

- `src/interact.cpp`: Peer has both; `bagBeside` of theirs; `dress` with this branch's `sits`, and without the line on `d.bagDown` (see above).
- `src/main.cpp`: `setMoment` theirs plus `m.run = -1`.
- `src/person.cpp`: their two new loops stay, this branch's `beside(s)` stays.
- `docs/ONLINE.md`: this branch's.
- With light on Windows: `shaders/car.glsl`, main(), after `if (poly && !old)`: the light's line (`float eg = L[2], below = L[3] ...`), and in the line after it their `step(0., above)` for k == 8.
- With light on Windows: `src/inside.cpp`, `depths()`: their `first()` and `const int how = first();`, `if (!how || r.idPass) return;`, then the light's `const bool one = r.madeYet(bare(r, 0)), two = r.madeYet(bare(r, 1)); if (!one || !two) return;`, then theirs up to `auto& p = bare(r, 0);`, then the light's `glUseProgram(p.id);`. `bare()` itself without `glUseProgram`.
