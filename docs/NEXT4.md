# The landing `claude/next4`: what is joined, and how

**A draft: parts may still come, the last round of tests and the costs are not done.** Base: `main` 3de4363e2 (`claude/next3` landed), 29 December. The web page, voice, the walkers' timetable and heads from photographs are not in it.

| Part | Commit | Clash and how it was solved | Side A's yes |
|---|---|---|---|
| Trees: July by Hamilton Lawn and on the lawns, old elms, dull leaves of dogwoods, lindens and elms, hollies, evergreens in shade, hedges that keep their outline; **College Walk of today with its cherries** (`WALKCHERRIES=0` brings the lindens back) | 48b6f957c (merge) | none | 29 Dec 07:53, 08:52, 09:01, 11:47, 14:49; the owner's word on the cherries is still to come |
| Dark doors and rooms seen by day, Butler 301's lamps, Teachers College's stone; wood, parquet, brick and marble in rooms; East Campus' gates of glass | 425f21564, de6cd851f (merges) | two houses had been baked on both sides: baked anew here | 10:16, 13:48 |
| Rooms: windows that mirror the room by night, contact under things, used corridors, Butler's painting, signs one can read, all houses baked anew, bars no longer twice | 002c26740 (merge) | `gbuffer.vert`, `inside.frag`, `light.frag`, `render.cpp` word by word; in `inside.cpp` the passage about doors, the open air and fronts as `claude/voice` has it | 28 Dec 20:32 (panes, wet ground), 13:12 |
| Undersides of buildings stay when rooms come | 619b699ed | `gbuffer.vert`, two conditions, by hand | 14:49 |
| No skin through far shirts | 994eefd79 | none | told by the lead |
| The camera behind the walker: not into shops, calmly through doors, stops before windows and columns, who is too near fades | 9e24a51be, 9cc056109, e34a86a05, 4ef46db5f | tests of the page left out; a cooked world has version 9 on `main` | 14:49 for the columns; the rest not asked |
| Columns, gate piers and lamps are solid, for the walker and the crowd | 1c7923a07, 9c6aa8330, f6f0a1406 | `main`'s crowd bars its map itself: one line in `people.cpp` | not asked |
| Passers-by, what stands alone on `main` | `main_fifth.patch` of 674a337b2 | none | 09:45 (theirs were the wishes) |
| `main` itself | up to d613dfb7d | the clash of Mathematics' shares of the sun: worked out anew | |

**Left out:** the streets' three savings (b234caa80, 6660ef175, ad9c7ee55), which stand on the page's way of asking what can be seen; people at tables, on two steps and coming out of doors, which stand on the timetable.

Pictures, `main` left, this right: [College Walk](img/next4/walk.jpg), [rooms and Teachers College](img/next4/rooms.jpg); without a pair: [people](img/next4/people.jpg).

## Tested so far

| Test | Result |
|---|---|
| Walks (596), 95 doors, scenes, platforms, shaders, Mac check | pass |
| `--insideshade all` | shares of six houses changed, all with a cause, taken in |
| `--crowd` | 774 seats (548 before), .46 ms a step, nobody nearer to the player than 1.16 m |
| `--walk doorway` (new) | **2 of 237 ways bad**, both at Avery, pushing against the shut leaf before E |
| Mirrored panes, by turns, software renderer | 1 to 2 % at Lerner and Butler 301 (their own session: 4.5 to 7.4 %); on College Walk no draw and no triangle more. **Milliseconds on a card: not known** |

## Known and left

- A black field in Low's flat roof, seen from the air, is on `main` too and is the campus's own.
- At Carman a strip of brick shows over the open leaf.
