# The streets, joined

All street areas in one: group H 5a8893fc, P1 942297b2, P2 bd7a4612, P3 757cb65a, P4 ee196366, P5 df2013d3, P6 3cfb926c, on main with its night, rain and snow and the foot of Low's steps (12f108c9). Lists of the finds: [H](H.md), [P1](P1.md), [P2](P2.md), [P3](P3.md), [P4](P4.md), [P5](P5.md), [P6](P6.md). Pictures of main and the joined state side by side: `join/day.jpg`, `join/night_rain_snow.jpg`, `join/high.jpg`.

## Cost against main (b34cb4a3 on both sides), 130 views, 1280 x 720

12 campus views together: triangles -21.5 %, draws -15.3 %. 118 street views: -16.1 %, -8.1 %. "Draws" are those of placed things, as the program prints them. The campus, the twelve heaviest streets, and the one view that uses up the limit for draws (+10 %):

| View | Triangles, main | joined | | Draws, main | joined | |
|---|---|---|---|---|---|---|
| T12_aerial | 14.70 M | 11.02 M | -25.0 % | 1618 | 1555 | -3.9 % |
| T04_college_walk_dusk | 9.32 M | 7.92 M | -15.0 % | 1031 | 848 | -17.7 % |
| T08_broadway_gate | 5.61 M | 3.96 M | -29.4 % | 953 | 817 | -14.3 % |
| T07_revson_plaza | 5.19 M | 2.46 M | -52.6 % | 859 | 447 | -48.0 % |
| T09_broadway | 5.10 M | 3.74 M | -26.7 % | 678 | 643 | -5.2 % |
| T01_low_plaza | 4.93 M | 3.90 M | -20.8 % | 559 | 493 | -11.8 % |
| T02_alma_mater | 4.52 M | 4.09 M | -9.4 % | 482 | 471 | -2.3 % |
| T11_grants_tomb | 4.39 M | 4.15 M | -5.6 % | 382 | 385 | +0.8 % |
| T03_south_lawn_butler | 3.58 M | 2.69 M | -24.9 % | 467 | 360 | -22.9 % |
| T06_st_pauls | 3.51 M | 2.65 M | -24.5 % | 603 | 352 | -41.6 % |
| T05_avery | 2.94 M | 3.00 M | +1.9 % | 339 | 348 | +2.7 % |
| T10_barnard | 2.55 M | 2.51 M | -1.5 % | 298 | 281 | -5.7 % |
| p4_19 | 7.62 M | 3.67 M | -51.9 % | 850 | 539 | -36.6 % |
| p4_31 | 6.65 M | 2.81 M | -57.8 % | 503 | 340 | -32.4 % |
| p526 | 6.57 M | 4.17 M | -36.5 % | 781 | 641 | -17.9 % |
| p4_47 | 6.04 M | 3.68 M | -39.0 % | 669 | 566 | -15.4 % |
| p534 | 5.97 M | 2.99 M | -50.0 % | 877 | 493 | -43.8 % |
| p515 | 5.97 M | 4.06 M | -31.9 % | 939 | 779 | -17.0 % |
| p4_14 | 5.83 M | 4.33 M | -25.7 % | 735 | 665 | -9.5 % |
| p4_20 | 5.47 M | 4.04 M | -26.3 % | 706 | 674 | -4.5 % |
| p4_23 | 5.37 M | 4.66 M | -13.2 % | 550 | 587 | +6.7 % |
| p4_53 | 5.06 M | 3.16 M | -37.6 % | 781 | 565 | -27.7 % |
| p4_02 | 4.93 M | 4.70 M | -4.6 % | 507 | 529 | +4.3 % |
| p4_22 | 4.68 M | 4.38 M | -6.4 % | 560 | 599 | +7.0 % |
| p512 | 3.69 M | 2.95 M | -19.9 % | 480 | 528 | +10.0 % |

| | main | joined |
|---|---|---|
| World built at a first start | 41 s | 42 s |
| Sent to the card at a first start | 37 s | 56 s |
| The same from the second start on (kept) | 6 s | 8 s |
| Kept world on disk | 1,047 MB | 1,178 MB |
| Most memory of the program, 130 views | 10.0 GB | 10.6 GB |
| Models and still world on the card, worked out from their counts | about 2.8 GB | about 3.5 GB |

Times on four cores with a card imitated in software; they say how the two compare, no more. Of the 0.7 GB on the card about 0.16 are the plainer versions for the distance (`OFF=farworld` leaves them out); the rest are the new models and houses. Frame times on a real card have not been measured.

## Checks, on the state that lands

- `check_shaders`, `compile_shaders`, `check_mac.sh`, `check_kept` and a full build from nothing pass; `--walk` passes.
- `--holes quick`: 21 to the sky (main 31 on the morning of 26 December).
- `--zfight-quick`: 617 flickering pixels in a million, main 615. The worst place in both is Pupin's screens at (-52.15, 179.03), whose two sides lie in one plane.
- `--shimmer` on seven walks along Broadway, Amsterdam Avenue, Low Plaza and past East Campus: .03 to .19 levels of 255; with hiding and the plainer versions for the distance switched off the same to .001.
- Hiding (occlude.cpp) on and off: 130 views, 20 from roofs and windows (four of them blocked by a wall), 166 places where people walk. Two faults found and mended: the portico in the cathedral's close, the sky under the jutting tower of the Milstein Center.
- The 373 views of all areas' lists, looked at in sheets on the final state: nothing lost. That finds what is missing or broken, not small faults.
- `--clips`: 320 things stand in something (main 379), counted before the last merges; among them wall lamps that do so on purpose and benches of one row that touch.
- Light baked anew before main's night, rain and snow came in: the black clouds on the hospital are gone.

## Open

- By day shop rooms are nearly black behind the glass. That is meant: in photographs of two shops the room has 5 to 7 % of the light of the wall beside it (P1.md, row 30). Beside a burning lamp a little more is seen since the change at the end of this page.
- McGiffert Hall keeps P2's portal, after a photograph.
- The buttress in the doorway on 122nd Street was mended twice; main's stands.
- The brick of the walk by the Law School ("deckbrick" in `src/world.cpp`) is orange red on purpose, after photographs of 2022.
- Pupin's screens (`pu_screen6`): move one side by 5 mm.
- The tree pits that move with the trees need floors and paving made again.

## After the landing: blinds, rooms and shops by day

Before and after by day, in sun, at dusk and at night in rain: [join/blinds.jpg](join/blinds.jpg).

| Cause | Change | Held against |
|---|---|---|
| The white blinds of the apartment houses are cloth models hung **before** their panes (`bk_shade`, `src/area_blocks.cpp`), so they took the whole daylight: 1.5 to 1.8 times the limestone beside them | what the glass takes from the light on its way in and out is taken in `drawnShade` (`shaders/facade.glsl`); the blinds that the glass shader draws itself come down too, in flats only, and by day a lamp behind them hardly shows | film feb21 at 1294 s, found by side A: one blind in the shade at .52 to .63 of its wall, cooler than the stone. Aim .7 on the average (one constant, `CLOTH`), about one household in eleven freshly white near 1 |
| The cloth was one even area | slow waves across, darker under the head of the window, a bar in the hem | a guess, no photograph |
| Lamps in flats dyed whole rooms orange at noon | by day the lamp loses .45 of its colour | a guess |
| In shops by day the walls right beside a burning lamp were as dark as the rest | up to 2.2 times as light where the lamp's own pool lies. Behind the panes of a cafe, mirror picture included, the middle tone stays at .27 of the wall, the mean goes from .29 to .31 | a guess; the level of the rooms themselves is that of P1.md, row 30 |

Measured under an overcast sky on 111th and 113th Street: white cloth 1.7 before, .67 to .73 now; slatted blinds 1.66 and .84. One kind of blind was salmon coloured; it is a greyish tan now. The campus windows keep their blinds: they were held against films. At night the cloth models are darker too, because the light of the street lamps goes through the same glass.

Cost for browsers on Windows (`tools/d3d/run.sh` of `claude/interiors`, the longest program): fastest of four runs each, 85.9 s before and 86.2 s after; the compiled text grows by .17 %. Single runs of one and the same text took between 86 and 191 s on this machine, so only the fastest of several say anything. That script stops with "free(): invalid pointer" where `TMPDIR` is set; start it with `env -i PATH=... HOME=...`.

Green glass: a merge of 24 December had left two statements of `facade.glsl` behind a `//`, so the tint of the Schapiro Center (coat 13) and of East Campus (coat 20) did nothing. Both work again, with side A's word (their film, tour 526 to 534): [join/green_glass.jpg](join/green_glass.jpg). After dark the tint is the square root of the day's: daylight goes in and out through the pane, the light of a lamp only out (a sum; no picture at night to compare with).

## The second landing, on top of side A's of 27 December

Main merged with side A's `assets/light/open.pak`. 130 views along the streets and on campus looked at: whole, the new paving meets the streets. One thing of ours no longer fitted and is gone: the filled joint on Morningside Drive before East Campus, which had covered the end of the old paving. `--walk` passes; `--holes quick` 27 to the sky; `--clips` 375, line for line the list of `main`; `--zfight-quick` 617 in a million; `--shimmer` on Amsterdam Avenue .046 and by East Campus .122 levels, as before; shaders and `check_mac` pass.

Again on top of the trees, side A's second landing and the rooms (27 December, noon): `--walk` passes, `--holes quick` 24 to the sky and `--zfight-quick` 676 in a million, both the numbers of `main`; shaders and `check_mac` pass. 13 views beside a plain `main`: they differ in blinds, green glass, the light beside the lamps of a cafe and the joint, Low Plaza not at all.

Flat roofs of the houses from the air ([join/flat_roofs.jpg](join/flat_roofs.jpg)): `flatRoof()` took the number of a roof from its blended colour, whose last digit trembles over wide faces, so line by line another pattern was drawn and the roofs were streaks. The colour is rounded to whole steps first (found by side A, as in their `deckRoof()`). The number of each roof changed with it, so patches and seams lie elsewhere than before. No other shader takes a number from a blended colour.

## Holes that people could see (28 December)

The 13 places of [HOLES.md](../HOLES.md), each from the same spot before and after: [join/holes_mended.jpg](join/holes_mended.jpg). `--holes` at full density: 74 to the sky before (`main` 5b0eeb5de), 59 after, open area .726 to .309 sr; none of the 13 is left. `--walk` passes whole.

| | Cause | Mend |
|---|---|---|
| 1 | Barnard's terrace stopped a metre and a half before the hall, and its last two metres dipped | it goes on to the wall, whose stone foot ends at just that height (`northGaps`) |
| 2 | the porch of East Campus had no east end: one looked into the empty tower | a wall from the glass to the pier (`b_eastcampus.cpp`; a guess, no picture of it) |
| 3, 9 | no ground between two houses on 113th Street and behind the cheek of Low's steps | laid (`northGaps`) |
| 4 | a plate of `floors.txt` lay level in a slope | left out, a piece in the slope of its neighbours in its place |
| 5 | the pavement ended short of the gravel by the tracks' wall | it goes on to it, with an edge |
| 6, 11 | the end of a bed and of a raised pavement had no face | faces of granite |
| 7 | the slit between Hewitt and the terrace wall | closed on `main` already |
| 8 | a wall of East Campus hung a hand over the pavement | goes down into it |
| 10 | no earth between the park steps and their wall | laid |
| 12, 13 | the sheets behind the foot of the wall at 108th Street did not meet | they lap (`area_patches.cpp`) |

Two more, left of the list ([join/holes_mended2.jpg](join/holes_mended2.jpg), before on the left):

| | Cause | Mend |
|---|---|---|
| (149.0, 24 to 47) | the pavers of the plaza by the Law School began a third of a metre behind the coping: a slit along the whole railing | a margin of the coping's concrete, a hand lower (`b_sipa.cpp`; a guess) |
| (171.1, -416.9) | the plates of `floors.txt` left out the corner by the lowest steps before the cathedral | laid (`area_northgaps.cpp`) |

## The second list (28 December, afternoon)

The four places a to d that the telephones' session had left as doubtful, and what else `--holes` still names after its new version (`ef3112feb`, taken over here). Before on the left: [join/holes_mended3.jpg](join/holes_mended3.jpg).

| | Cause | Mend |
|---|---|---|
| a, 149 -13 | the ground's own skirt under the lower terrace beside Casa Italiana was a triangle | a wall of the concrete round it (`area_revsoncourt.cpp`; a guess) |
| b, -208 150 | the planter before Milbank's court had no west end | closed in the same stone (`area_northgaps.cpp`) |
| c, 469 79 | the survey's upper yard runs under the whole block and hung in the court at eye height; the floor below left out strips along the walls | sheet and stray plates taken out, floor laid from wall to wall (`area_northgaps.cpp`) |
| 465 -64 | the same sheet over the light well further south | the same |
| d, -62 397 and -50.2 412.3 | the rooms of the seminary cover the porch of 563 West 122nd Street and the court beside it: what is outdoors there went away as soon as the rooms were ready | from the pavement mended by `28e7c44b3` of `claude/interiors` (tried together); one step into the porch one still stands in the auditorium: `in_jts.cpp`, passed on. Here: sides and ceiling for the lobby (a guess), floor for the court |
| 27 156, -84 -61, 360 -477 | slits of a few centimetres at steps and a tree pit | closed (`area_northgaps.cpp`) |
