# The landing `claude/next3`: what is joined, and how

## In five lines

1. **What one gains:** people in the station and in houses have the light of their room instead of glowing white; doors open on a clear way (Carman's was shut by a pane); lawns with a grain and trees with the right months; windows that go out room by room at night; bicycles and scooters along the kerbs.
2. **What it costs in time:** nothing that could be measured at five places (Standard, software renderer, -10 % to +2 %, scatter larger than that). *Milliseconds on a real card are not known.*
3. **What it costs in size:** no new models or pictures, 0 MB; .2 MB of program text.
4. **Tested on 6769cd160, with `main` 6dfb29f50 in it:** all walks, 95 doors, the shadows of all houses, scenes; platforms, holes and pictures beside `main` just before the last merge.
5. **Not tested:** a real graphics card, a Windows PC, a Mac, the browser; High by eye.

## The parts

Base: `main` 3501df3a1 (ba6bad119 and the letterbox), 29 December; `main` c1805d31a was merged on top without a clash (side A's `features.json`, this branch's `nav.bin`), then 6dfb29f50 (one line of `shaders/light.frag` changed on both sides, joined word by word; Pulitzer's one share of sun .71 to .72, for its wall is lighter now). Nothing of the web page, of voice or of the heads from photographs is in it.

| Part | Commit | Clash and how it was solved | Side A's yes |
|---|---|---|---|
| Street furniture: bicycles, scooters, docks, hoops, barriers, bins at an arm's length | d901bae5f (merge) | none | 29 Dec 03:14 (hoops); 01:53: looks at the rest when it is in a landing |
| Trees: lawns with a grain (the second noise at High only), evergreens in grey light, bark, colours of September and December, Avery's court, the red maple warm brown | b07821030 (merge) | none | 05:06, 07:19 |
| Lit rooms after dark, rooms seen by day, in and out of houses as one place | 03b64f038 (merge) | none | 28 Dec 21:47, 29 Dec 04:24 |
| People are lit by the room they are in | the revert of 3d1e49adb (= 49c3a3b13), fbd546fcd, da9d8f97e, b881bdfe9 | `src/inside.cpp`, `begin()`: the lit rooms fade the light of a room in (`roomLight`), the fix lets who stands inside have it already: both kept, the fix also applies while it fades in | 01:26, 05:06, 07:19 |
| Dark hair of the old heads in the sun | 7b8aa7ee9 | none | 03:14, 04:16 |
| Faces in the shade count in the exposure, outdoors; in rooms not | claude/day-cycle 97c3b2825 to 197978c91, as one commit | word by word, one place by hand (`pass` in lists of pictures) | 04:21 |
| No standing water on the pink granite | ee5afeadd | none; the pools themselves were on `main` | 04:16 |
| The sun's maps around the eye are drawn anew when rooms come | a249bf7ef | none | 07:47 |
| Gestures: thumb, shrug, cheer, bow, closed fist | `src/gesture.*` of f54e6749c, whole | the newest file needs the players' tables and cups, which `main` does not have; everything `main` had is in this one | 06:32 |
| Doors of the lobbies: boards beside an open door, sheets cut at the leaf or at the joint of two leaves, lit sets in their box, steps that do not swing, a leaf that keeps only what is a door's, the wall behind a door's glass gone | four things of 92da15943, then what stands by itself of b021ab556 | the pass that asks what sees the open air is not on `main` and stays out | 07:47 for the four, 13:12 for b021ab556 |
| The station and the crowd as one | `docs/people/station_main.patch` of 7d893296e | `src/main.cpp`: the scenes had come in between: both kept | 04:24, 05:06 |
| The walkers' map | made anew with `--nav` | | |

## What changes for whoever looks

| What | Where to look | Picture |
|---|---|---|
| Bicycles, scooters, docks and hoops stand along the kerbs | Broadway, Amsterdam Avenue, 116th Street | `docs/flags/join/street_things3.jpg` |
| Lawns have a grain, evergreens stand in grey light, crowns turn later (still green on 15 October), September and December have their own colours, Avery's court | the lawns, Low Plaza, Avery | `docs/img/next3/pairs4.jpg`, `pairs5.jpg` |
| In houses one can walk into, windows are lit room by room after dark and go out through the night and in the recess; by day the rooms behind their panes are darker. A quiet change: most houses keep their windows as they were | Butler's ground floor late in the recess, Hamilton, Kent | `pairs5.jpg`, `docs/img/threshold/lit_rooms.jpg` |
| People indoors have the light of their room; on `main` they glow white. The clearest change of all | the 116th Street station, Butler's lobby, Butler 209 | `pairs1.jpg`, `pairs5.jpg` |
| Faces against the light are somewhat lighter: within some 4 m, looking at the camera; .37 of a stop at 1.6 m, .1 at 3 m on Low Plaza at noon, more in the shade before a sunlit wall. A face in the sun: no change | anybody outdoors with the sun behind | `pairs5.jpg`, last; `docs/img/faces/pairs.jpg` |
| Doors open on a clear way: no board, no pane, no mirror of the lawn left in the opening | Hartley, Wallach, Avery, Milbank, Law School, Carman (shut by a pane on `main`), the glass fronts of the Northwest Corner Building and Lerner (the same as on `main`) | `pairs2.jpg`, `pairs3.jpg`, `pairs5.jpg` |
| No puddles on the pink granite, dark hair of the old heads is not grey in the sun, gestures with hands that close | the plaza after rain; groups talking | |
| People wait, sit and walk in the station as part of the one crowd | 116th Street station | `pairs5.jpg` |

## What was tested

On 6769cd160, but for the rows that say otherwise.

| Test | Result |
|---|---|
| Builds; `compile_shaders.py`, `check_shaders.py`, `check_mac.sh` | clean |
| `--scenes-test`, all walks (596 lines ok) | pass |
| `--platform-test` | pass, on 4a6fddf24 |
| `--walk doors` | 95 doors, 0 bad; with every leaf turned the same, *before `main` c1805d31a came in* |
| `--insideshade all` | one number in one plan, .71 to .72 (Pulitzer), taken in |
| `--holes quick` | 3 to the sky, 28 under ground: the same as `main`, on 4a6fddf24 |
| 66 outer doors by eye | clean (looked at on the lobbies' own branch) |
| Sashes at Fayerweather, ceiling of Fairchild's passage before Mudd | whole, the same as `main`, on 4a6fddf24 |
| Bare knees in the sun, 16 July and 25 September, 12:30, from 1.5 m | no red rim; before and after nearly the same (`docs/img/next3/knees.jpg`, left before, right after) |
| Microsoft's shader compiler, all native programs | Standard 95 and High 95, none refused, none not drawable: 4a6fddf24 in full, then `light.frag` of 6769cd160. Times only from before `main` came in: 450 s against 440, 681 s against 678 on `main` (scatter) |

## What it costs

Standard, 640 by 360, a software renderer; the whole programs by turns (`main`, this, this, `main`), each place twice in every turn. Time of a picture, middle of the four. **The same place differs by up to 60 % between turns on this machine, so nothing under some 10 % can be told; the triangles are exact.**

| Place | Time, whole program | Time, only the shaders changed | Draws, `main` and this | Triangles |
|---|---|---|---|---|
| Broadway, cloud | -10 % | 0 % | 895, 891 | +.2 % |
| College Walk, December noon | -6 % | 0 % | 1601, 1602 | +.5 % |
| Butler's lobby | +2 % | +2 % | 413, 414 | -.1 % |
| Low Plaza, December noon | -6 % | 0 % | 1191, 1186 | -10 % |
| South Lawn, July | -9 % | -3 % | 863, 864 | +.6 % |

Read it as: **not dearer anywhere, as far as this machine can tell.** The minus signs are not a promise. High, night and a view full of bicycles were not timed.

## What is not tested

- **No real graphics card, no Windows PC, no Mac.** All pictures and times come from a software renderer; Microsoft's compiler ran on its own, without a card behind it.
- The browser: programs that only the web page asks for were not compiled, no page was made.
- High was not looked at by eye, only compiled.
- The bicycles were seen in their own sheet, not in pictures of this branch.
- Seen and left: at Carman a strip of brick some 10 cm high shows over the open leaf. A white pattern in the hair of one head of the crowd against the sun is on `main` too.
