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
| Pace; form 3 of the device test | 00d160eed (small 3, live since 02:02 on 29 December) | Steps between the pictures on quick screens | none | see below | it is live |
| Pads and laptops on tables; pools; light on Windows; grain sheets | c182ffa56, 66aa856d5, d6bcec9a3, 26df3fdd7 | came with the last merge | see "The last merge" | see below | see there |
| **For the next number:** first corner; the chairs of Butler and Kent; people lit by their room | | | | | |

"Could go alone" is judged from the files each part changes, not tried.

## Found

- `ONLINETEST=1` failed at "never too fast", 98.8 m/s: a logged-out walker shifted 4.9 m before setting off. It came with the base, not with a part; mended in ecb308747 (`src/stroll.cpp`: a way too long for its time).
- The kept answers to what houses hide (6bd5844ef) were in for an hour and are taken back: no gain in a browser, says their maker.

## The last merge (28 December, 23:25 UTC)

In this order: `claude/interact-1-next` c0a6898bb (the new world, heads b7526e2f0, puddles, the backpack 7724f7e71, the door 1d5b3534c as one merge); light on Windows d6bcec9a3 as one merge; pools 66aa856d5; tables c182ffa56, without its line on `d.bagDown`; hands 20052730a and 1ab673ccc; grain sheets never on all helpers 26df3fdd7. To take one of the two merges out again: `git revert -m 1`.

- Grain sheets from the first moment and pictures unpacked ahead: c8b9b5630 (loading session, `web/loader.js` alone, joined with the heads' files in parts, without the six helpers 708ef02d5). By its maker, new world, Standard, 50 Mbit, the same logic: first visit 26.1 s, second 17.6, against 70.6 and 25.7.
- Last pass: GL at two places, a player indoors by day in Lerner (light on people, checked by its maker in Butler only), draws at three tiers and `--multi`, two visitors with a photo, ui, seated, late; rain beginning in the browser by day and by night; the light's 45 views to the byte and Microsoft's compiler once more (both the light's session).

## After the last merge (29 December)

| Commit | What | Why |
|---|---|---|
| 2a4555255 | Messages get their turn between two long pictures (loading, 21e99b086) | one visitor in three was unseen for minutes on a slow card |
| 0739820ee | The door asks for its own pieces first (loading, 6a43425f9) | a first visit took 54 s where live takes 31 |
| 61275a30b | The day is set before the first pieces are asked for (cccfe98f8) | the door waited in December for the leaves of summer. Clash in one line of `src/main.cpp`, both kept |
| b33ba503c | Each block remembers by itself where its big map stopped (`src/cook.*`) | found by the pool walk: the maps of rain and ground went on in each other's picture when it was wet on entering |
| 5d53344a0 | At the door everything is there that shows from it, on all sides (loading, 0d4af8f17) | one looked through Butler for the first 50 pictures (`docs/img/butler_front_series.jpg`) |
| 71088de0a | **Out again:** people lit by the room they are in (49c3a3b13) | men stood too dark in Butler's lobby; for the fourth |
| 95ca9c01f, 00d160eed, a4b053db5 | Small 3, which is live, and a merge that records it, with this branch's own `main.cpp`, `render.h`, `loader.js` | else the third would have taken it away again |
| 3733f831e | No new program in every picture | `clear()` in `src/inside.cpp` made one each time a house's rooms were shown and never gave it back. It came from this session's own room commit cc5894412 |

**The third update is 3733f831e.** It goes over the blocks of c0a6898bb, as one set from one cook: tiers 0, 1 and 2 cooked here are the same to the byte (13965 of 13971 files; the others are four notes on the cook, one point of `thing_v408.blk` in tier 3, and `seen.blk`, which was not made here), with the lists of the first picture from `docs/world/gate_034e6f758`.

## What was tested, and on which commit

Everything in a browser without a graphics card unless it says otherwise.

| Test | Commit | Result |
|---|---|---|
| ONLINETEST, USETEST, GESTURETEST (native) | a4b053db5 | pass |
| --holdtest (native) | 3733f831e | pass |
| `ui.mjs`, `check.mjs`, `loader.mjs`, `line.mjs`, `short.mjs` | web/ of 3733f831e | 474, 71, 32, 14, 52 good, 0 bad |
| `two.mjs`, a photo, tiers 1 and 1; `--doors` | a4b053db5 | 18 and 6 good, 0 bad |
| Server | a4b053db5 | 120 of 120 on a quiet machine; the first of `abuse.test.mjs` fails beside other work, it waits by the clock |
| `grow.mjs`, new | 3733f831e | nothing left over; on a4b053db5 one program a picture |
| `wet.mjs`, new: evening, noon, slow line | 61f1b7678 | good; on 2a4555255 `rainmap.blk is damaged` |
| Butler's front from the first picture | 61f1b7678 | whole from the first look on |
| `late.mjs` | 2a4555255 | good |
| Rain beginning, by day and at night | 2a4555255 | good, no GL error |
| Microsoft's compiler (the light's session) | aa2527e5d | Standard 109 programs, none refused, 365 s (ed2abea95: 410); High 109, none, 601 s (626) |
| 45 views with and without light on Windows (the light's session) | aa2527e5d | the same to the byte |
| The page's own work a picture, against live (the coordinating session) | a4b053db5 | College Walk 17.4 ms (live 18.7), Low Plaza walking 13.6 (15.1), standing 13.0 (15.0) |
| GL errors, and the pictures looked at: College Walk, Broadway, Revson, Avery | 3733f831e | Standard by day and at night, telephone tier by day: 0 at all four. High: College Walk alone, by day and at night: 0 |
| South Lawn at noon, 27 December and July | 3733f831e | 0 errors, brown and green |
| South Lawn, 27 December, broken clouds, overcast, after rain, by hand | 3733f831e | not green: red to green 1.12, 1.02, 1.09 |
| "Clear" by hand and back, twelve times | 3733f831e | right each time, but at one hour of one night: the clock stood still in this walk |
| `draws.mjs`: is every drawing taken? | 3733f831e | Standard, Standard `--multi`, High, telephone: all, at five places |
| `seated.mjs`: the bench on College Walk, a table in Butler 209, by day and at night | 3733f831e | good; by day in the room much brighter than chair and table, as on live |
| Lerner by day, hall and lobby | 3733f831e | no GL error, lit like the room |
| The shared pool at 19:30 on Low Plaza | 71088de0a | one of two views, no error; the second was broken off for want of memory |

## Not tested

A real graphics card; a real Windows PC; a Mac; Safari; a telephone or tablet in the hand. Pictures a second on any of them. High at Broadway, Revson and Avery (`draws.mjs` was there, the look was not). "Clear" chosen in the middle of a change of weather or by day. People indoors other than in Butler 209 and Lerner. Whole pictures a second against live: the page's own work alone was compared. The new blocks of 9c7decdac (the floors behind the doors of the Law School, Uris, Earl Hall and others): the coordinating session makes the short round with this engine on them.

## Known, and left for the fourth

- In Butler and Kent three in four of the chairs with things before them seat one wrongly, on the back or the table top; E gets one up again. Live has the same rule for walls.
- The letters are made a second time when they are first drawn: 1.9 s, once, soon after entering (the light's session, on the Direct3D path).
- People in rooms by day are lit as on the live page: brighter than their chairs (`docs/img/people_lit_butler209.jpg`: on the left with the commit that was taken out, 49c3a3b13, on the right without; other clothes, the same place and hour).
- One fingertip through the trousers of body 5, hands in pockets.
- A white rim round branches for about a second when the sky changes quickly.

## Clashes with `claude/interact-1-next` (tried by the light's session at 034e6f758)

- `src/interact.cpp`: Peer has both; `bagBeside` of theirs; `dress` with this branch's `sits`, and without the line on `d.bagDown` (see above).
- `src/main.cpp`: `setMoment` theirs plus `m.run = -1`.
- `src/person.cpp`: their two new loops stay, this branch's `beside(s)` stays.
- `docs/ONLINE.md`: this branch's.
- With light on Windows: `shaders/car.glsl`, main(), after `if (poly && !old)`: the light's line (`float eg = L[2], below = L[3] ...`), and in the line after it their `step(0., above)` for k == 8.
- With light on Windows: `src/inside.cpp`, `depths()`: their `first()` and `const int how = first();`, `if (!how || r.idPass) return;`, then the light's `const bool one = r.madeYet(bare(r, 0)), two = r.madeYet(bare(r, 1)); if (!one || !two) return;`, then theirs up to `auto& p = bare(r, 0);`, then the light's `glUseProgram(p.id);`. `bare()` itself without `glUseProgram`.
