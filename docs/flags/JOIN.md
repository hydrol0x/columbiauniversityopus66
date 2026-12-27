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

- By day shop rooms are nearly black behind the glass. That is meant: in photographs of two shops the room has 5 to 7 % of the light of the wall beside it (P1.md, row 30). Goods are hard to see so; rooms and blinds are the next step after the landing.
- East Campus: a round dark patch on the stairs under the hood (131), not from the baked light.
- McGiffert Hall keeps P2's portal, after a photograph.
- The buttress in the doorway on 122nd Street was mended twice; main's stands.
- The brick of the walk by the Law School ("deckbrick" in `src/world.cpp`) is orange red on purpose, after photographs of 2022.
- Pupin's screens (`pu_screen6`): move one side by 5 mm.
- The tree pits that move with the trees need floors and paving made again.
