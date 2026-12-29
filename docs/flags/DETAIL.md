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
