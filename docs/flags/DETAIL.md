# Small things in the streets, from an arm's length

Asked for by side A's person on 28 December 2026: "go round and look for smaller objects that need more realism". Every kind once from about 1.5 m under a grey sky, marked by a neutral viewer (a fresh agent that knew neither the code nor anybody's opinion; no photograph beside it, for want of free ones). Mean of three marks from 1 (toy) to 10 (photograph): shape, material, print.

| Mark | Thing | What gives it away |
|---|---|---|
| 2.0 | drain at the kerb | flat black stripes, no pit |
| 2.5 | electric bicycles with hand covers (`ebike`) | covers like faceted lumps, saddle a wedge |
| 2.5 | standpipe (`cl_riser`) | smooth pink tube, its flange cut by the hatch |
| 2.5 | plain drum (`bw_drum`) | clean cylinder with ribs |
| 2.7 | fire connection (`cl_siamese`) | no wall plate, no lettering |
| 3.0 | manhole lid | the grain of the asphalt shows in the iron |
| 3.0 | pay station (`muni_meter`) | blank screen, keys and slots |
| 3.0 | bicycle dock (`cl_dock`) | plain box with a label of dashes |
| 3.0 | cup (`cl_cup`) | glowing white |
| 3.0 | floodlight in the beds (`tree_spot`) | ribbed plug, no lens |
| 3.5 | black planter (`bin_square`) | closed lid with twigs through it |
| 3.7 | door bells (`p6_bells`) | blank white strips |
| 4.0 | newspaper box, letter box, wire basket, rubbish bags, wheeled bins, door bells (`p1_bells`), chain bollard | |
| 4.3 to 4.7 | emergency phone, bicycle hoop, delivery bicycle, steel barrier, foot of the lamp post, campus bin | |
| 5.0 to 5.5 | cone, bicycle post, bus stop, perforated bin, ivy tub, bollard, tree guard | |
| 6.0 to 6.7 | street name, hydrant, wooden bench, shrub in a tub, foot of the signal, campus basket, chairs, chain post, signs on a pole | |
| 7.0 and more | parking signs, cafe tables, stone bench, round tables with seats | |

Not seen well enough to be marked: cameras, speed signs.

## Done

- **Newspaper boxes** (`src/area_newsboxes.cpp`): three makes instead of one. By the gate stand two, as side A's film of winter has them: a tall yellow one with a sloping hood, a lower one of grey plastic with a red to magenta front. What cannot be read from 15 m is a guess.
- **Print on things that lean** (`src/print.cpp`): letter boxes, meters and paper boxes lean by up to 1.4 degrees, their print stood upright and slid off by up to 2.5 cm. It leans with them now. On the pay stations the label with the rates and the words at the slots had stood inside the steel and were not to be seen at all. Pictures, before left and after right: [paper_boxes.jpg](join/paper_boxes.jpg).
- **Drain and manhole lids** (`shaders/marks.glsl`): iron of their own instead of a pattern on the asphalt; one looks past the bars into the shaft; rust, a gap round the lid, two holes to lift it. No lettering yet.
- **Fire connections and standpipes** (`src/area_firepipes.cpp`): castings with wall plate, swivel rings, caps on chains, flange, nuts and wheel. Red plates say STANDPIPE, the others AUTO SPKR. Each is set on the face of its wall; six that hung in the air or stood inside a wall are gone. Details are a guess.
- **Letter box, street poles, bus poles, map stands, air units on roofs** (`src/area_streetsigns.cpp`): the shade baked into these models left 8 per cent of the light on their open outside; they stood nearly black. Stickers of the letter box lie on its door now.

Pictures, before left and after right: [street_iron.jpg](join/street_iron.jpg).
- **Delivery bicycles** (`delivery()` in `src/bikes.cpp`): three makes instead of one: black bag, orange bag, crate. Battery, motor in the hub, disc brakes, padded covers for the hands, bag with zip and straps, chain in its sleeve about the seat post. Nobody's name on them.
- **Motor scooters** (`scooter()`, same file): were faceted boxes, 112 of them; now lofted covers with seams, cast wheels, silencer, spring, mirrors, number plate; with a case or a rail, in six colours.
- **Hire docks** (`cl_dock` in `src/area_clutter.cpp`): door at the back, pad with slot, button and lamps on the cap, a label with a bicycle and an arrow, dirt from the ground up. The wheels of the hired bicycles came out through the back of the posts; they stand 5.5 cm further out now.
- **Pay station** (`payFront()` in `src/area_streetsigns.cpp`): screen with words, 36 keys, coins, cards, receipt.
- **Plain drum, cup, floodlight in the beds** (`src/area_kerbkit.cpp`): dents and a bag over the rim; lid and sleeve, and no longer glowing; fins, hood, yoke and cable.
- **Tap for a hose** (`src/area_firepipes.cpp`): comes out of the wall through a plate and stands on the face of its wall; those with no wall behind them are left out.
- **Black planter by Furnald and Lerner** (`bin_square`, now in `src/area_kerbkit.cpp`): was closed with a lid and the twigs came through it. Slats on a frame with feet, open, earth with leaves on it.
- **Rubbish bags, wheeled bins, what lies in the wire basket, door bells** (same file): film with creases, neck and knot; pressed panels, hinges, wheels; cups, paper, a bottle in a clear bag; numbers of flats on the strips of the bells.
- **Bicycle hoops** (`bike_rack`): bent tube with flanges, bolts and chipped paint. They stood across the kerb, one foot in the roadway; they stand along it now, 62 cm behind it (`src/props.cpp`; this is the usual way in the city as far as we know, no source at hand). Six bicycles that ran into bins or boxes are taken out.
- **Steel barriers, chain posts, foot of the lamp posts** (`src/area_kerbkit.cpp`): bent feet, hooks and rust; cap, eyes and mortar; door with its seam, bolts, dirt. Pictures: [street_things3.jpg](join/street_things3.jpg).

That these things have these parts is common knowledge; their arrangement, wording and wear are a guess, for want of free photographs. Pictures, before left and after right: [street_things.jpg](join/street_things.jpg), [street_things2.jpg](join/street_things2.jpg) (its last pair: the scooter with 46,000 triangles and with 22,000).

Triangles from close by, in the middle distance and far off:

| Thing | near | middle | far |
|---|---|---|---|
| `bk_ebike` | 20912 | 6590 | 1328 |
| `bk_share` | 14950 | 4778 | 1210 |
| `bk_ebike_c` | 15756 | 5790 | 998 |
| `bk_scooter` | 21704 | 10522 | 1660 |
| `bk_scooter_b` | 20746 | 10286 | 1512 |
| `bw_drum` | 18376 | 2396 | 396 |
| `cl_cup` | 2612 | 360 | 0 |
| `tree_spot` | 4612 | 1416 | 580 |
| `cl_toter` | 14500 | 2102 | 448 |
| `cl_bag0` | 8608 | 1040 | 192 |
| `cl_bag1` | 8608 | 1040 | 192 |
| `cl_bag2` | 8608 | 1040 | 192 |
| `bin_square` | 5530 | 674 | 196 |
| `p6_bells0` | 376 | 42 | 20 |
| `p6_bells1` | 2600 | 256 | 20 |
| `bike_rack` | 9080 | 648 | 160 |
| `cl_barrier` | 9724 | 1488 | 202 |
| `chain_bollard` | 7528 | 504 | 96 |
