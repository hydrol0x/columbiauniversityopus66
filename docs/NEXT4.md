# The landing `claude/next4`: what is joined, and how

## In five lines

1. **What one gains:** College Walk as it is today, with its cherries (pink in April, green in October), cones, hedges and lights; rooms whose windows mirror them at night, signs one can read, better wood and brick, Butler's painting; people who use the benches, read their telephones and make room; a camera behind the walker that goes calmly through doors; columns one cannot walk through; cars with bodies on Macs (that cure is on `main` already).
2. **What it costs in time:** nothing that could be measured at five places (Standard, software renderer: -7 % to -18 %, scatter up to 50 %). The mirrored windows by themselves 1 to 7 % while such a window fills the view. *Milliseconds on a real card are not known.*
3. **What it costs in size:** 8.8 MB more on disk (655.3 to 664.1), nearly all of it rooms baked anew and the pages of print.
4. **Tested on the last state, with `main` 7d97fc376 in it:** all walks, 95 doors, scenes, crowd, shadows of all houses, shaders, 22 pictures; costs, platforms, holes, doors with every leaf turned and 19 pairs beside `main` on the state before the last merge or two.
5. **Not tested:** a real graphics card, a Windows PC, a Mac, the browser; High by eye. **One new test fails in 2 of 237 ways** (below).

**For the owner to say:** the cherries of College Walk. `WALKCHERRIES=0` brings the lindens back.

## The parts

Base: `main` 3de4363e2 (`claude/next3` landed), 29 December. The web page, voice, the walkers' timetable and heads from photographs are not in it.

| Part | Commit | Clash and how it was solved | Side A's yes |
|---|---|---|---|
| Trees: July by Hamilton Lawn and on the lawns, old elms, dull leaves of dogwoods, lindens and elms, hollies, evergreens in shade, hedges that keep their outline; **College Walk of today with its cherries** (`WALKCHERRIES=0` brings the lindens back) | 21f525688 (merge) | none | 29 Dec 07:53, 08:52, 09:01, 11:47, 14:49; hedges' ends and October: the lead, 23:30; the owner's word on the cherries is still to come |
| Dark doors and rooms seen by day, Butler 301's lamps, Teachers College's stone; wood, parquet, brick and marble in rooms; East Campus' gates of glass | 425f21564, de6cd851f (merges) | two houses had been baked on both sides: baked anew here | 10:16, 13:48 |
| Rooms: windows that mirror the room by night, contact under things, used corridors, Butler's painting, signs one can read, all houses baked anew, bars no longer twice | 002c26740 (merge) | `gbuffer.vert`, `inside.frag`, `light.frag`, `render.cpp` word by word; in `inside.cpp` the passage about doors, the open air and fronts as `claude/voice` has it | 28 Dec 20:32 (panes, wet ground), 13:12 |
| Undersides of buildings stay when rooms come | 619b699ed | `gbuffer.vert`, two conditions, by hand | 14:49 |
| No skin through far shirts | 994eefd79 | none | told by the lead |
| The camera behind the walker: not into shops, calmly through doors, stops before windows and columns, who is too near fades | 9e24a51be, 9cc056109, e34a86a05, 4ef46db5f | tests of the page left out; a cooked world has version 9 on `main` | 22:40 |
| Columns, gate piers and lamps are solid, for the walker and the crowd | 1c7923a07, 9c6aa8330, f6f0a1406 | `main`'s crowd bars its map itself: one line in `people.cpp`; the walkers' map is `main`'s | 22:40 |
| Passers-by, what stands alone on `main` | `main_fifth.patch` of 674a337b2, `main_fifth_2.patch` of 316f29fdd | none | 09:45 (theirs were the wishes) |
| `main` itself | up to 7d97fc376 | shares of the sun at Mathematics, Dodge's gym, the chapel and Philosophy: worked out anew; `gbuffer.vert`: side A's mark 254 and the undersides both stand; `cover.frag`: one line changed on both sides, joined word by word | |

**Left out:** the streets' three savings (b234caa80, 6660ef175, ad9c7ee55), which stand on the page's way of asking what can be seen; people at tables, on two steps and coming out of doors, which stand on the timetable. **Too late for this one:** 99dec4ad0 (fainter runs on dirty windows), the rooms' glass.

Pictures, `main` left, this right: [College Walk](img/next4/walk.jpg), [rooms and Teachers College](img/next4/rooms.jpg); without a pair: [people](img/next4/people.jpg), [April, October and the hedges](img/next4/trees.jpg).

## What was tested

On the last state (e5c8b99ca) unless a row says otherwise.

| Test | Result |
|---|---|
| Builds; shaders, Mac check; walks (596); 95 doors; `--scenes-test` | pass |
| `--insideshade all` | shares of some houses changed on the way, each with a cause, taken in; now none |
| `--crowd` | five runs: 774 to 781 seats (548 on `main` 3de4363e2), 5 to 95 of some 140 000 looks inside something solid, nobody nearer to the walking player than 1.35 m. It hangs on who happens to meet: see below |
| **Side A's first point:** the guides' stops beside the lamps that became solid | `--scenes-test` cannot tell, it reads the map without them; so `--crowd` now runs the same check on the map as the crowd has it: all seven parties ok |
| **Side A's second point:** Earl's porch with a body of .30 m | from the street through the middle bay and the door into the hall; both side bays up to the wall |
| Pupin's porch at 18:30 from 9 and 5 m | no strips (ac197ea96) |
| `--platform-test`, `--holes quick`, doors with every leaf turned | pass; holes the same as `main` (ac197ea96) |
| `--walk doorway` (new, the camera behind the walker) | **2 of 237 ways bad**, both at Avery: pushing against the shut leaf, then E. Before the last merges |
| Microsoft's shader compiler | 100 programs at Standard and 100 at High: none refused, none not drawable; 510 and 741 s; those shared with `main` 166 against 165 s and 243 against 225 (scatter). Made on ac197ea96 in full, the 36 that changed again on ad4f8645c. Not made: `carglass.frag`; the pavers' two lines that came with `main` 7d97fc376 |
| Two kinds of texture on one unit, at High | none left in what was drawn; one doubtful reading (`uPic` in rooms) is being looked at again |

## What it costs

On 25a33ba43. Standard, 640 by 360, a software renderer; the whole programs by turns (`main`, this, this, `main`), each place twice in every turn. Time of a picture, middle of the four. **The same place differs by up to 50 % between turns, so the minus signs are no promise; draws and triangles are exact.**

| Place | Time | Draws, `main` and this | Triangles |
|---|---|---|---|
| Broadway, cloud | -9 % | 886, 870 | -.4 % |
| College Walk, December noon | -18 % | 1526, 1495 | -12.5 % |
| Butler's lobby | -9 % | 415, 414 | -.1 % |
| Low Plaza, December noon | -7 % | 1186, 1173 | +1.7 % |
| South Lawn, July | -12 % | 864, 867 | +1.6 % |

The mirrored windows by themselves (21:30, 1280 by 720): 1 to 2 % here at Lerner and in Butler 301, 4.5 to 7.4 % at Lerner by their own session; on College Walk not one draw or triangle. Side A's limit was 1.5 ms: **not proven, for want of a card.** High and a street full of people were not timed.

## Known and left

- **The crowd is not proof against bad luck.** With other maps of ways, a little different, somebody stood inside something at Low's steps for minutes (18.86, -50.24; 3 runs of 12), or came as near as .58 m to the walking player (4 of 12). With `main`'s own map, which is in this landing, five runs of five stayed clear of both. The cause is not found; it is with the passers-by session.
- A black field in Low's flat roof, seen from the air, is on `main` too and is the campus's own.
- At Carman a strip of brick shows over the open leaf.
