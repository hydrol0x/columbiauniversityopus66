# Places flagged on walks, 25 and 26 December 2026

142 places, flagged in the running program (build 4534e6e1). Each has a view of the same name in [flags_25dec.txt](flags_25dec.txt):

```bash
./build/morningside --shots docs/flags_25dec.txt out --size 1280 720
```

**State on 31 December 2026: all 142 places of the first round and all 19 of the second are done and on `main`.** One of them, b19, was never pictured after its last mend. What is open below is group P, the streets round the campus. Places flagged later go straight into [BACKLOG.md](BACKLOG.md).

They are sorted by the fault behind them, so that a fault is mended at its cause and then looked for on the whole map. Rules for taking work are those of [PACKAGES.md](PACKAGES.md): mark a group or a single number before you begin, strike it when it is on main and looked at in a picture. Where no words were given, the description is what is seen there.

## Second round, 26 December 2026 (19 places)

Flagged in build 630e6a50. Views of the same name in [flags_26dec.txt](flags_26dec.txt). A and B are the two sides of [COORDINATION.md](COORDINATION.md). All done.

| View | What is wrong | Who | State |
|---|---|---|---|
| b01, b02 | foot of Low's steps: an open black strip with green blobs between the brick border and the lowest step | A, first | right on `main`; `tools/feet_check.py` looks along the foot of all flights |
| b03, b04 | lamps in the ground: one is a flat blue-grey disc, the other a proper lens (that one is right): all of them like the good one | A | right in the picture of 27 December |
| b05 | hedge cut off at 45 degrees at its corner, a triangle of lawn stays bare | B (hedges on `claude/trees`) | done, on `main` since 27 December (7b5feada) |
| b06 | kerb corner by the lawn: black slit in the kerb, crack running into the brick | A | right, 27 December |
| b07 | stone bench runs into the pier: two edges through each other, stub of moulding | A | right, 27 December |
| b08, b09 | hedge and its kerb end in the middle of the brick; strip of brick between kerb and hedge lies too low | A (kerb, ground), B (end of the hedge) | kerb, ground and end of the hedge right, 27 December |
| b10 | branches of a tree go into the wall of the building; a limb is cut off bluntly, a twig hangs free | B: test all trees against all walls | done, on `main` since 27 December (7b5feada) |
| b11 | court with benches and lamps: dividers, slabs and brick fields still laid out wrongly | A | right, 27 December: laid out by the paving planner after films |
| b12 | end of the lowest step in splinters, two pieces that do not belong together | A | right, 27 December |
| b13 | foot of the wall: moulding ends in the brick, slab course lies too low, edge of the brick open | A | right, 27 December |
| b14 | ground rises over the moulding and the granite edge; joints of the brick open to the left | A | right, 27 December |
| b15 | joints of the coping run diagonally and cross each other | A | right, 27 December |
| b16 | coping ends in a thin hanging flap; white line through the brick; foot of the lamp a flat white disc | A | right, 27 December |
| b17 | joints of copings are flat bands without depth or grain: all copings | A | right, 27 December; the faint diagonal was silt that stopped at a line |
| b18 | foot of the ramp: slabs of three tones over each other, corner sticks out | A | right, 27 December |
| b19 | tablet of Fairchild: pieces of stone through each other below it, wall seen through a gap | A | right but for a slit of 3.5 cm under the brick of the pier; closed in 8809dc235; never pictured since |

## A. Paving: broken borders, stubs, black bars, slabs and brick bonds that meet wrongly

**DONE on 26 December** (29 places)

| No. | What is wrong | State |
|---|---|---|
| 1 | black bar and brick stub in the field | mended on panes60, seen in a picture |
| 2 | border of the drain runs on as stubs across the field | right: the drain lies in the field without a border along its sides, one short course at its end; seen in a picture |
| 3 | curved kerb with smeared joints, brick corner below it broken | mended on panes60, seen in a picture |
| 5 | brick bonds and dividers do not meet at the crossing | right: borders close at the crossing; laid out by the paving generator (tools/paving_plan.py), seen in a picture |
| 12 | square of a second granite in the kerb, black line in the border | right: three whole courses along the kerb, seen in a picture |
| 21 | five kinds of paving run into each other, dark slab alone | right: each bond ends at a border; the dark slab course is real (seen in film), seen in a picture |
| 22 | bars and stubs beside the concrete slab | mended on panes60, seen in a picture |
| 25 | black bar into the kerb | mended on panes60, seen in a picture |
| 27 | brick strip ends at the wall, bond cut askew | right: slab bands with brick between them, seen in a picture |
| 31 | foot of the pier and kerb end cut into brick at random | mended on panes60, seen in a picture |
| 32 | double lines and black wedge along the kerb | mended on panes60, seen in a picture |
| 33 | kerb ends abruptly, brick corner broken | mended on panes60, seen in a picture |
| 42 | three concretes meet at odd angles | mended on panes60, seen in a picture |
| 43 | boards of two directions meet without a trimmer | mended on panes60, seen in a picture |
| 54 | thin strips and slabs before the glass front do not line up | mended on panes60, seen in a picture |
| 56 | square of another brick in the court | mended on panes60, seen in a picture |
| 59 | black strip lying on the slabs | mended on panes60, seen in a picture |
| 61 | lilac square on the concrete | mended on panes60, seen in a picture |
| 71 | lilac slab and red rectangle on the grey floor | mended on panes60, seen in a picture |
| 77 | pale rectangle in the brick | mended on panes60, seen in a picture |
| 79 | black corner in the brick, odd line round the slab | mended on panes60, seen in a picture |
| 80 | black and grey bars before the window | mended on panes60, seen in a picture |
| 95 | granite band ends in the brick | mended on panes60, seen in a picture |
| 96 | granite slab under the planter wall changes colour | mended on panes60, seen in a picture |
| 110 | grey bar, borders that cross each other | right: square corners that butt, seen in a picture |
| 111 | small patch of brick in the pebble concrete | mended on panes60, seen in a picture |
| 114 | purple slabs against pebble concrete, stepped edge | right: one concrete, corner of the lawn round, seen in a picture |
| 115 | same, stepped edge along the hedge | mended on panes60, seen in a picture |
| 134 | boards and brick meet without an edge | mended on panes60, seen in a picture |

## B. Beds, mulch and lawn: ruler-straight or perfectly round edges, things growing through kerbs

**DONE on 25 and 26 December** (6 places)

| No. | What is wrong | State |
|---|---|---|
| 4 | angular ring of mulch cuts into the granite divider | mended on panes60, seen in a picture |
| 14 | mulch of the tree lies across kerb and brick | mended on panes60, seen in a picture |
| 18 | perfect rectangle of earth, lawn, mulch and hedge mixed at the corner | mended on panes60, seen in a picture |
| 20 | lawn edge with a sharp corner, kerb top smeared in rings | mended on panes60, seen in a picture |
| 26 | rectangle of earth with perfect corners | mended on panes60, seen in a picture |
| 68 | mulch rings are perfect circles | mended on panes60, seen in a picture |
## C. Stone and metal profiles that stop at corners, open ends, gaps one can see through, things that overlap

**DONE on 27 December** (34 places)

| No. | What is wrong | State |
|---|---|---|
| 6 | plinth moulding: hard bands of shade, floats over the lawn | mended on panes60, seen in a picture |
| 7 | plinth course ends in the air at the corner of Lewisohn | mended on panes60, seen in a picture |
| 8 | dark gaps along the wall beside the stairs | mended on panes60, seen in a picture |
| 9 | slabs and earth poke through beside the wall of the stairs | mended on panes60, seen in a picture |
| 10 | side of the porch is a hollow box | mended on panes60, seen in a picture |
| 11 | wall joint runs askew above the granite blocks | mended on panes60, seen in a picture |
| 13 | daylight through the joints of the wall | mended on panes60, seen in a picture |
| 15 | moulding stops before the corner, thin sheet hangs there | mended on panes60, seen in a picture |
| 16 | short lines on the wall that belong to nothing | mended on panes60, seen in a picture |
| 24 | cellar grille stands in the brick | mended on panes60, seen in a picture |
| 28 | plinth and garden wall meet without an end | mended on panes60, seen in a picture |
| 46 | two fence surfaces fight, wide white stripes | mended on panes60, seen in a picture |
| 50 | gap in the beam, louvres do not reach it | mended on panes60, seen in a picture |
| 51 | beam rests on the air conditioner, open end above the window | mended on panes60, seen in a picture |
| 53 | stairs beside the Northwest Corner Building: loose treads, no soffits | mended on panes60, seen in a picture |
| 57 | joints of the coping run askew | mended on panes60, seen in a picture |
| 58 | groove with rough filling, wall over the two doors | mended on panes60, seen in a picture |
| 60 | narrow shaft between planter and stairs, white steps | mended on panes60, seen in a picture |
| 62 | granite block in front of the curved bench, open crack | mended on panes60, seen in a picture |
| 64 | coping runs through the louvre | mended on panes60, seen in a picture |
| 86 | strut and stairs do not meet | mended on panes60, seen in a picture |
| 87 | wall ends without a return | mended on panes60, seen in a picture |
| 102 | balustrade and slabs beside the chapel overlap | mended on panes60, seen in a picture |
| 103 | lowest chapel steps are open sheets | mended on panes60, seen in a picture |
| 104 | brick floor stands up as a wall beside the chapel | mended on panes60, seen in a picture |
| 106 | plinth of the chapel hangs over the granite block | mended on panes60, seen in a picture |
| 112 | ramp kerb and slab do not meet | mended on panes60, seen in a picture |
| 116 | granite kerb runs into the steps | mended on panes60, seen in a picture |
| 117 | terrace of Philosophy Hall and Low: foot of the ramp | mended on panes60, seen in a picture |
| 128 | fins and hedge trough: open ends | mended on panes60, seen in a picture |
| 129 | white sliver at the round tower | right, 27 December |
| 130 | same place from below | right, 27 December |
| 133 | dark beam end sticks out of the wall | mended on panes60, seen in a picture |
| 142 | coping jumps sideways, dark hole below, bars on the brick | mended on panes60, seen in a picture |

## D. Entrances, doors, grilles, small fittings and signs that are too simple

**DONE on 26 December** (33 places)

| No. | What is wrong | State |
|---|---|---|
| 23 | post with the push plate is a plain box | mended on panes60, seen in a picture |
| 29 | porch steps are plain blocks | mended on panes60, seen in a picture |
| 30 | doors with a stone frame that is only a box | mended on panes60, seen in a picture |
| 34 | portal of Havemeyer: flat mouldings, plain ceiling | mended on panes60, seen in a picture |
| 36 | blue sign with white lines | mended on panes60, seen in a picture |
| 37 | louvre of the wall: flat grey, no wear | mended on panes60, seen in a picture |
| 40 | little court: plain boards, white floor | mended on panes60, seen in a picture (the walls are painted white in life, kid:824) |
| 41 | blank grey rectangles on the wall | mended on panes60, seen in a picture |
| 45 | little house on the deck: door, switch box and shape too simple | mended on panes60, seen in a picture |
| 47 | concrete house behind the fence: a box | mended on panes60, seen in a picture |
| 48 | grey double door | mended on panes60, seen in a picture |
| 49 | paper with grey lines, glass edge | mended on panes60, seen in a picture |
| 52 | air conditioners from below | mended on panes60, seen in a picture |
| 55 | entrance of Pupin: plain frame, clean glass | mended on panes60, seen in a picture |
| 63 | brick house with vents, yellow board | mended on panes60, seen in a picture |
| 65 | glass porch of Uris | mended on panes60, seen in a picture |
| 66 | card reader | mended on panes60, seen in a picture |
| 73 | entrance of Mudd, posters | mended on panes60, seen in a picture |
| 74 | sliding doors of Mudd | mended on panes60, seen in a picture |
| 75 | lights and ceiling under the canopy of Mudd | mended on panes60, seen in a picture |
| 81 | corner of the canopy | mended on panes60, seen in a picture |
| 82 | plain grey wall | mended on panes60, seen in a picture |
| 83 | notice with grey lines, bare wall | mended on panes60, seen in a picture |
| 84 | signs and room behind the glass door | mended on panes60, seen in a picture |
| 85 | lamp or camera over the door | mended on panes60, seen in a picture |
| 89 | glass door in the passage | mended on panes60, seen in a picture |
| 90 | grille in the passage | mended on panes60, seen in a picture |
| 99 | door | mended on panes60, seen in a picture |
| 100 | chapel side door | mended on panes60, seen in a picture |
| 101 | black rectangle in the chapel plinth | mended on panes60, seen in a picture |
| 105 | chapel cellar door | mended on panes60, seen in a picture |
| 108 | poster with a red triangle | mended on panes60, seen in a picture |
| 135 | entrance of Greene Hall, hose connection | mended on panes60, seen in a picture |

## E. Pale concrete, stone and steps that look white or ice blue

**DONE on 27 December** (6 places)

| No. | What is wrong | State |
|---|---|---|
| 38 | floor before the gym ice blue, wall white | mended on panes60, seen in a picture |
| 39 | stairs of the gym: grey sheet at the wall, tones | mended on panes60, seen in a picture |
| 125 | benches pure white, too simple | mended on panes60, seen in a picture |
| 126 | steps of International Affairs white, ramp thin | mended on panes60, seen in a picture |
| 131 | white steps, plain walls of East Campus | right, 27 December |
| 132 | white steps and benches at the terrace, bar in the floor | right, 27 December |
## F. Things that stand wrong: lamps, bins, tables, benches

**DONE on 26 December** (16 places)

| No. | What is wrong | State |
|---|---|---|
| 19 | lamp post stands half on the kerb, no base or joint | mended on panes60, seen in a picture |
| 69 | table and seats stand in the wall, bench placed wrongly | mended on panes60, seen in a picture |
| 70 | lamp post floats beside its pier | mended on panes60, seen in a picture |
| 72 | emblem in the floor flat and coarse | mended on panes60, seen in a picture |
| 78 | bin stands alone in the walk | mended on panes60, seen in a picture |
| 88 | dark door off centre in its bay: check | mended on panes60, seen in a picture |
| 92 | consoles below the sills coarse | mended on panes60, seen in a picture |
| 97 | green bin: plain, tag floats | mended on panes60, seen in a picture |
| 98 | row of bins plain | mended on panes60, seen in a picture |
| 107 | lamp stands before the tree in the middle of the walk | mended on panes60, seen in a picture (the lamp stands before the tree in life too: tour:880) |
| 109 | ramp to the chapel | mended on panes60, seen in a picture |
| 118 | railing of the steps to the bridge | mended on panes60, seen in a picture |
| 119 | paper bags on the bin | mended on panes60, seen in a picture |
| 122 | granite bench plain | mended on panes60, seen in a picture |
| 127 | tables of the terrace: boards nearly white | mended on panes60, seen in a picture |
| 136 | hire bicycles | mended on panes60, seen in a picture |
## G. Plants

**DONE on 27 December** (4 places)

| No. | What is wrong | State |
|---|---|---|
| 35 | tub and clipped ball: coarse leaves | done by side B, on `main` since 27 December (7b5feada) |
| 44 | shrub with leaves in all colours, flat | mended on panes60, seen in a picture |
| 67 | planter with yellow paper leaves, coarse grille | right, 27 December |
| 121 | ground cover lime green | done by side B, on `main` since 27 December (7b5feada) |

## H. Buildings and areas that need more shape

**DONE on 27 December** (7 places), notes and sources in [H.md](flags/H.md)

| No. | What is wrong | State |
|---|---|---|
| 91 | light well: find out what is really there | right, 27 December: yard with cars, rubbish and rough stone walls |
| 93 | blind arch: niche, plaque | right, 27 December |
| 120 | Law School: canopy, statue, front | right, 27 December |
| 123 | Law School: front | right, 27 December |
| 124 | terraces beside Greene Hall | right, 27 December |
| 138 | underpass of Amsterdam Avenue: walls, columns | right, 27 December |
| 139 | same: ceiling, lamps | right, 27 December |

## O. Single faults

**DONE on 26 December** (7 places)

| No. | What is wrong | State |
|---|---|---|
| 17 | cellar windows on the south side of Mathematics Hall half in the lawn | mended on panes60, seen in a picture |
| 76 | the noughts and ones are blue in reality | mended on panes60, seen in a picture |
| 94 | a wall is missing between Avery and Fayerweather | mended on panes60, seen in a picture |
| 113 | path beside the steps leads to nothing (paving helper) | right: the kerb is whole and the lawn ends at it, seen in a picture |
| 137 | crossing at 116th Street: square left out of the yellow paint round the manhole (the paint itself is there in life) | mended on panes60, seen in a picture |
| 140 | roof of the chapel far too green | mended on panes60, seen in a picture |
| 141 | tiles of the chapel roof break up at the drum | mended on panes60, seen in a picture |

## P. The same faults in the streets round the campus

All six areas were walked, mended and joined on 26 December (view by view, two judges for P4); all branches are on `main`. The first walk was on campus only, and what was flagged there comes from habits of the program and of the models, so the same faults stood in the streets round it. What is left stands in the last column; to take it, mark the line of BACKLOG.md that it names.

| Area | Bounds | Files, mostly | State on 31 December |
|---|---|---|---|
| P1 Broadway | both sides, 110th to 125th Street, without Barnard Hall, Milbank, Milstein | `src/b_*.cpp` of the fronts, `src/facade.cpp`, `src/shops.cpp`, `src/area_clutter.cpp` | done, `942297b28` ([P1.md](flags/P1.md)); nine mends never pictured; posts and signs of `src/shops.cpp`: BACKLOG W8 |
| P2 Claremont Avenue and Riverside Drive | 116th to 125th Street, with Riverside Church, Interchurch Center, Grant's Tomb, Manhattan School of Music | `src/b_*.cpp`, `src/area_riverside.cpp` | done, `bd7a4612e` ([P2.md](flags/P2.md)); small things (weight 2) at most places |
| P3 Teachers College, Jewish and Union Theological Seminaries | 120th to 123rd Street, outsides and courts | `src/b_teachers*.cpp`, `src/b_jts.cpp`, `src/b_union.cpp` | done, `757cb65a9` ([P3.md](flags/P3.md)); most seen by the one who built it only; bare terraces of the Seminary: BACKLOG C11 |
| P4 Amsterdam Avenue and Morningside Drive, south | 110th to 116th Street, with the cathedral, its close and St. Luke's | `src/b_cathedral.cpp`, `src/b_close_houses.cpp`, `src/b_stlukes*.cpp`, `src/area_amsterdam.cpp` | on `main`, `cfea615c3`; **open**: two judges pass 27 of 63 finds, 14 have one of two, 22 fail ([P4.md](flags/P4.md)); BACKLOG S26 |
| P5 East of Amsterdam Avenue, 116th to 122nd Street | Law School, International Affairs, East Campus, Greene, Wien, Casa Italiana: with group H and what is left of the flags there (119, 122, 125 to 137) | `src/b_law.cpp`, `src/b_sipa.cpp`, `src/b_eastcampus.cpp`, `src/area_revson*.cpp` | done, `3dd92c78e` ([P5.md](flags/P5.md)); what lies in shared parts stands there under "Left to others"; BACKLOG S12, S28 |
| P6 South of the campus | 110th to 114th Street, Broadway to Amsterdam Avenue: houses, fraternities, areaways | `src/area_blocks.cpp`, `src/facade.cpp`, `src/area_clutter.cpp` | done, `d33223ad6` ([P6.md](flags/P6.md)); left: numbers 15, 47, 48, 63, 64, 69, 75 to 78, 92 to 95; BACKLOG W8, W10, S16, S20, S21, S27, C14 |

The six faults, each with places on campus where it can be seen before and after:

1. **Doors that are a dark plate** (99, 100, 105, 88): a leaf needs frame, panels, hinges, lock, handle, sill, glass with a rebate. Kits: `src/metaldoor.h`, and for wood the leaves in `src/b_stpauls.cpp`.
2. **Fittings and signs that are a plain box** (37, 41, 64, 82, 83, 85, 108): louvres, card readers, lamps, cameras, notices with grey bars for text. Kits: `src/wallfit.h`, `src/signkit.h`, `src/lettering.h`, `src/flyers.cpp`.
3. **Profiles that stop in the air** (86, 87, 101, 103, 106): plinths, copings, kerbs and rails without a return, steps that are open sheets, two copings one inside the other, gaps with sky behind.
4. **Paving and borders that do not meet** (5, 110, 111, 115): stubs, steps in an edge, small foreign patches. On the pavements by hand for now; our new paving generator covers the campus first.
5. **Pale things without tone** (40, 125, 126, 131, 132): concrete, stone, steps and white paint that come out as flat white under cloud. Darken the tint after a photograph, add soiling; never the shared shaders.
6. **Things that stand wrong** (19, 70, 97, 107): half on a kerb, in a wall, off their base, parts that hover. `--clips OUT.txt` finds many of them.

How to look: walk the area with the flag key (P) or make a round of views at eye height every 15 m, compare with photographs of the place, write each find as a line with its view, mend by cause, take the picture again. A place counts as done only when somebody has looked at the new picture at full size.
