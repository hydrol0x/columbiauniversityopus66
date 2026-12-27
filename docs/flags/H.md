# Group H: what is really there, what is wrong in ours, what is done

Views: [h_views.txt](h_views.txt). Photographs were looked at and measured, none is in this repository. "Guess" marks what no source shows.

| No. | What it is | State, last blind viewer (each view beside the photographs: passes, nearly, fails) |
|---|---|---|
| 91 | The Grove, the waste and recycling yard behind Schermerhorn, not a light well | built; flagged view and night pass, three views nearly |
| 93 | blind arch at the north end of Avery Hall | built; one view passes, the flagged one nearly |
| 120, 123 | Law School: entrance, statue, whole front | built; 120 and evening pass, 123 and two more nearly |
| 124 | the lane and the two stepped islands beside Casa Italiana | built; flagged view passes, rain and night nearly |
| 138, 139 | underpass of Amsterdam Avenue | built; 138 passes, 139 and three more nearly |

Before and after: [h/](h/), one sheet for each place.

The last viewer gave 9 views of 21 a pass, 12 a nearly, none a fail. Mended after that and not shown to a fresh viewer again: the statue, the earth in the lane's beds, the patched brick at the driveway, curtains and door frames of the Law School, foot storey of the Extension, brick ring and tablet of the arch, tone of the red wall at night, light on the soffit. **Not reached:**

- Statue: changed after the last viewer (masses moved after black outlines of four photographs, difference 7.6 to 4.7 % from the front and 8.7 to 6.6 % in the one that was kept out of the fitting; bronze, since then grey-black to purple-brown with a little verdigris). Outline, wings and legs read from 53 and 70 m; the grip of the fist at the jaw is still weak and the open mouth is a dark slot.
- Glass of the tower is bluer and more of a checker than the grey-green of the photographs, lit windows at night are blank white (shared glass shader).
- Underpass: in full sun the red wall behind the piers stays dark from the street corner (lamps are off by day and exposure follows the street); soft glow on the soffit near the lamps where the photograph shows thin streaks; in grazing winter sun soft shadows leave a fine pattern on the beams that needs some 48 frames to settle.
- Yard: some bays of Fairchild low, mesh of the fences too open.

## 91: the yard between Schermerhorn, its Extension and Fairchild

Sources: Bwog, May 2026 (the whole yard from Mudd Hall; camera solved on 11 points, 1 to 2.5 pixels), Bwog, September 2025 (ramp along the Extension), wikicu "The grove" (February 2012, the wall below our parapet). All rights reserved or unclear: look only.

- Real: one worn sheet of asphalt at about 37.5 with two strips of concrete; long dark green containers, open tubs, bags, cardboard, a small truck, yellow stops. The round room is brick only above a band of buff stone with a fat roll (47.7 to 46.0); below it long flat blocks of grey-brown stone on a granite foot, with one row of tall barred double windows. The Extension stands on the same stone over a smooth granite storey; along it steps and a sloping walk between black chain-link fences. Under our parapet a wall of buff glazed brick with a row of plain windows and a driveway into the dark. Fairchild's red tiles run down to the asphalt; the low wing is red brick over buff brick.
- Built: all of it (`src/area_grove.cpp`, the yard sides of `src/b_schermerhorn.cpp`, `src/b_fairchild.cpp`, `src/b_compsci.cpp`). A block of concrete with a brick top, which stood before Fairchild and is in no photograph, is gone; nobody could reach its top.
- Guess: Fairchild's south side (the same tiles), the driveway beyond its mouth, heights and steps of the sunken strip, two lamps, depth of the recess under the low wing, place of the wire store, all loose things.

## 93: blind arch, north end of Avery Hall

Sources: Flickr 2749939014 (August 2008, all rights reserved): the arches at the south end, the same design. No still of the north end was found; that its stones are darker comes from the film named in `src/b_avery.cpp`.

- Real: all brick, no niche and no statue. In the crown a round pale stone .70 m across with a raised rim and a carved relief, bricks round it like rays; a tablet of 1.34 x .46 m in a raised frame, no lettering to be read; rows of bricks set back; an outer ring with a toothed edge of brick ends.
- Built at both ends (`src/b_avery.cpp`).
- Guess: the subject of the relief (a worn head in profile; no photograph shows it), the bookcases behind the windows.

## 120 and 123: Jerome Greene Hall

Sources: Flickr 35969197650 (April 2017, square on, the measure of most sizes), 4325775973, 9164234424 (dusk), 6348099906, 8170741083, 42196636270, 42197446490, 44005844761 and others, all rights reserved; Commons "Columbia Law School - Bellerophon Taming Pegasus (48170441377)" and "(48170357816)", CC BY 2.0, June 2019. Cameras solved on the fins.

- The tower, its soffit, the canopy and the statue stood 42 cm too low over the plaza: the feet of the fins hang 2.8 m over the lip of the ivy trough (2.45 in ours). The trough itself, 1.8 m over the paving, and the floor behind the doors are right and stay. The survey's roof deck (75.12) allows it.
- Fins with a joint at the head and at the sill of every window, feet cut level. Glass that holds the sky; slatted blinds behind the lowest windows, sashes that stand open, offices lit by runs at night.
- Canopy: edge .46 m high in the middle and .76 at the corners in one even curve, coarse and dark with chalk below the joints; two joints lengthwise, one across; lamps in quincunx 2.67 m apart; behind a joint the soffit runs on, flush, under the tower with five lamps more.
- Column upright (it leaned by 2.2 m), 1.05 m wide tapering to .79; the stair a free slab with seven risers that starts 1.7 m further west, a deep landing before the doors; three rails.
- Shaft 1.34 to 1.53 m, plate an oval of 2.85 x 1.95 m, box ties at three heights.
- Behind the panes beside the doors stands a hall with its own light (`src/area_lawhall.cpp`): board wall under the library's name, ochre wall, round pillar, lamp on a console, bare wall with the white rail of a stair. Places along the front after the photographs of 2017 and 2013. Guess: how deep things stand, the floor, the console, the library's shelves further north.
- Statue: modelled anew, see `tools/blender/b_statues.py`; compared with four photographs. Guess: the whole back, where the patches of the patina lie. Mane tips and the eastern thigh are 10 to 20 cm out.
- Side door: dark green-grey panes and an off-white wall (2017, 2019) instead of yellow.
- Open: the reading gallery to the north is seen from its side only.

## 124: the lane beside Casa Italiana

No photograph of the lane was found (Flickr, Commons, wikicu, the media centre of the art history department). Its plan and levels rest on the films named in `src/area_revsoncourt.cpp` and stay. Mended is how it is worked: blocks with eased edges, a tone from the bleached nosing to the grime at the foot of the next riser, runs, joints where a mason puts them; the poured walls with clouds, runs and splashes. Casa Italiana's own wall belongs to P5 (told: brick too pink, joints too blue).

## 138 and 139: Amsterdam Avenue below Revson Plaza

Sources: Commons "Columbia Law School ... (48170357816)", June 2019, CC BY 2.0 (camera solved, 10 px); Commons, 2014; Flickr 17424181131, 8544657256, 8170741083, 9164230471; the building photographs of 1963 on wikicu. The deck was built in 1963 and 1964.

- Real: the east side is an OPEN row of battered concrete piers, about 1.0 m across the avenue and .35 m along it, under a beam 1 m deep with trapezoid brackets at both ends; behind it the pavement and a back wall, red-orange from the second bay on, with a strip of dark glass above. Amber globes, one in each bay on the beam, two on the back wall, one on the end pier. A flat, even, dark soffit with quiet warm discs. Edge panels that lean outwards, tan, streaked with rust, coping of the same colour; the edge ends 1.5 m past the pier in a slanting cut.
- Ours: a closed wall by the kerb, square posts with a painted base, a blotched soffit into which the lamps burn white circles, pale upright panels, lamps that throw the shadow of the first pier on the walls in daylight.
- Built: piers up to the soffit with brackets before their heads, beams set back, even cast stone; a red wall in the light of its own globes, by day too (the lamps of the campus are off then, so the light is in the paint); dark glass with some dull yellow panes; an even soffit; the bank walls to the west without stains that stop at joints.
- Guess: walls and coping of the bank west of the avenue, the block that ends the wall by the west stair, the post at the south end of the back wall, which panes are lit.
- West side: no photograph later than 1963, which shows piers of the same kind with the same bracket. Places and thickness stay as measured in the film of October 2023; taper and bracket after 1963.

## Numbers

Before is 321ca668; after is this branch with main of 26 December, 10:21 UTC, merged in, so a part of the difference is theirs. 1280 x 720.

| View | Triangles before | after | Draws before | after |
|---|---|---|---|---|
| f138 (the heaviest) | 5.93 M | 6.12 M | 779 | 786 |
| h138b | 5.42 M | 5.70 M | 705 | 718 |
| f120 | 2.29 M | 2.39 M | 414 | 425 |
| f124 | 2.35 M | 2.41 M | 279 | 277 |
| f091 | .28 M | .41 M | 90 | 132 |

Models 1802 to 1809 MB, still world 10.46 to 10.70 M triangles. A frame of f138, drawn by the processor: .90 s before and after.

Holes in these places: 5 to the sky before, 3 after. Things that stand in each other: as before, but for three nested tubs in the yard. Walk test and shader check pass on the last state; holes and clips were counted two small rounds before it (colours, loose cardboard). Flicker of near faces (`--zfight-quick` over 25 views of these places): 145 pixels of a million before, 196 after, nearly all in the view of the yard from Mudd Hall, scattered over loose things. The full `--zfight` needs more than 15 GB and was stopped by the machine, for the old version too.

## Last round, after 7618c3b8

The sheets show the state of 7618c3b8. Three fresh viewers then looked at the statue, the brick strip and the lane. What they weighed heaviest is mended: the statue was too green; pipes and duct at the driveway ended in mid-air; the lane's beds were a smooth green sheet over flat black earth. The beds now have modelled ivy leaves over uneven brown earth (guess: how much of the bed the ivy covers). The nested tubs in the yard stand apart. Seen in pictures by the agent and the walk test passes; no fresh viewer, and no count of holes, clips or flicker, after this round. Left: statue surface too smooth, its head and wings simple; stone of the lane looks dry in rain.

## New bake

The baked light in the repository is older than these changes. It is out of date in the underpass (its east side is open now), in the yard behind Schermerhorn (new ground, walls, a block gone), and under and round the canopy and the statue of the Law School (42 cm higher).

## For the rooms

- Law School, plaza storey: from y -73.10 to -43.42 the panes of the west front are clear now (`World::gl`), with a lit set behind them (`ex[2]` 0, x 162.85 to 170.6), which is left out while the true rooms are shown. Windows there may have a `glass` of .80 or more. The panes stop a walker; the doors stand where they stood.

- Law School, plaza doors: place, clear opening, sill and hinges unchanged. The glass over them is now .34 m higher (soffit 53.22 instead of 52.88), so a ceiling at 52.60 behind it can be seen from outside; the leaves show one pane without a middle rail.
