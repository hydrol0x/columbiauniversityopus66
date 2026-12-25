# What gives away that it is not a photograph

One line for each find: number, place (x, y, z, yaw, pitch as in `--shots`; z below 10 is metres above the ground), light, what is wrong, what it should look like, how much it gives the picture away (3 at once, 2 at a second look, 1 only close by), the file it probably comes from. The same fault in many places is one line. Worst first in each part. Struck through: mended, with the date. "Film 900" is the second in the walk of early autumn ("sept"), "tour" and "kid" are the older films; the rules stand in [PACKAGES.md](PACKAGES.md), "Realism pass". In place of a small picture the line gives the view, so that anybody can take it again; every field of view is 61.3 for the views of the film and 58 otherwise. `overcast` is the grey light, `at:0925-1509:clear` the sun of the film.

## The campus between Broadway and Amsterdam Avenue, 114th to 120th Street (25 December 2026)

Compared with the film of early autumn from about 40 of its places and looked over from about 60 more at eye level, grey sky and sunny afternoon. Not looked at: night, rain, snow, the roofs, and the campus from the air.

### Mended
1. ~~(-11.9, -49.4, 47.87, -109.7, -2.7) and the whole of Low's great steps, `at:0925-1509:clear`: every tread a parquet of small light and dark tiles. Film 1740, 1766, 616: long slabs of one tone, dark behind the nosing, pale at the foot of the riser; a coarser, darker slab at the head. 3. `shaders/stone.glsl` (`stepStone`), `src/stonework.cpp`~~ 25 Dec
2. ~~(121.3, -14.6, 49.68, 170.8, -3), `at:0925-1456:clear`: the landing at the end of the bridge by Philosophy Hall a white plane without a joint. Film 1016: dark blue-grey concrete in slabs, paler kerbs under the railings. 3. `src/area_revson.cpp`~~ 25 Dec
3. ~~(-61.9, -190.5, 41.65, -62.9, 2.8), `at:0925-1443:clear`: Lerner's stone wall too blue, its base and paving without the reddish granite tone and the open joints. Film 200. 3. `src/lerner_east.inl`, `src/lerner_west.inl`~~ 25 Dec
4. ~~(-76.3, -142, 42.1, 176.1, -4.9), `at:0925-1442:clear`: Pulitzer's steps a plain folded sheet; the same at Kent, at Furnald and at Dodge's north front. Film 126: worn blocks with rounded noses, joints, every block a little different. 3. `src/masonry.h` (`stepRow`) and the four buildings~~ 25 Dec
5. ~~(-88, -66.5, 1.66, -100, -4) and (-87.1, -60.7, 47.52, -108.2, 4), `at:0925-1507:clear`: behind Dodge's open door flat ochre planes and black boxes. Film 1628: dark wood, shelves, a counter, warm light. 2. `src/area_dodgenorth.cpp`; the linings of all rooms seen through glass got grain, panels and joints in `shaders/palestone.glsl` (`indoors`)~~ 25 Dec; the walls behind the revolving door are still bare
6. ~~The same place: the rusticated piers of Dodge's front clean and yellow-brown. Film 1628: grey-olive. 2. `src/b_dodge.cpp`~~ 25 Dec; the sooty edges of single blocks are still missing
7. ~~(39.3, 36.5, 47.7, 20.1, -2.1), `at:0925-1459:clear`: the arches of Avery's ground floor one even cream. Film 1174: greyer. 2. `src/b_avery.cpp`~~ 25 Dec
8. ~~(38.6, -47.7, 47.66, -19.3, -3.7), `at:0925-1450:clear`: foot of the flagpole clean, with black bars for joints. Film 652: grey washes, and a thin run of verdigris down from the bronze. 2. `src/area_lowplaza.cpp`~~ 25 Dec
9. ~~(35.7, -206.8, 42.26, -7.6, -2.9), `at:0925-1444:clear`: the handrails of the ramp at Butler nearly white. Film 280, 294: dark brown-grey steel. 2. `src/b_butler_terrace.cpp`~~ 25 Dec
10. ~~(-83.1, 66.1, 47.83, 101.3, 4.1), `at:0925-1502:clear`: the steps of Havemeyer's porch yellow and laid in small tiles, the band before them brown. Film 1364: tan blocks two metres long, a bleached band. 2. `src/b_havemeyer.cpp`, `src/area_edging.cpp`~~ 25 Dec
11. ~~(77.4, -182.1, 40.88, 84.6, -3.4), `at:0925-1446:clear`: the brick walk beside the Van Amringe court tan. Film 382: rose. 2. `shaders/paving.glsl` (`wornField`)~~ 25 Dec
12. ~~(-0.4, -120.8, 43.62, -154.3, 0.6), `at:0925-1440:clear`: the slabs at the head of College Walk's long steps too white, in two rows of small pieces. Film 50. 2. `assets/world/features.json`~~ 25 Dec
13. ~~(48, 135, 1.66, 90, 0), (44, 118, 1.66, 60, -20) and wherever `box_planter` stands: planters are plain black boxes. Tour 704, 730: flat steel uprights before a dark liner, bent outwards under a flat rim, on stub feet. 2. `src/area_chapelcourt_grounds.cpp`~~ 25 Dec
14. ~~(48, 90, 1.66, 120, 5), `overcast`: the open stair east of Uris yellow, its lowest step hanging over a black gap. Tour 724, 730: grey-tan concrete, the lowest steps solid on the paving. 2. `src/area_uppercampus.cpp`~~ 25 Dec
15. ~~(-56, 10.8, 47.69, -91.8, -1.5), `at:0925-1504:clear` and all stone benches in the sun: pure white. Film 1492: 247, 237, 236 in the sun, a little pink. 2. `src/area_benches.cpp`~~ 25 Dec
16. ~~(-83.1, 66.1, 47.83, 101.3, 4.1) and (-72, 71, 1.66, 60, 10): Havemeyer's walls pale red with thin joints and single dark bricks like polka dots; its stone too yellow. Film 1364: dark crimson bricks, most of the short ones purple to black, broad pale mortar. 3. `shaders/gbuffer.frag` (Havemeyer's bond), `src/b_havemeyer.cpp`~~ 25 Dec
17. ~~(-63.7, 15, 47.5, -7.7, -2.5), `at:0925-1504:clear`, and all bark beds of the campus: grey-white chips like gravel. Film 1484: red-brown, 216, 172, 138 in the sun. 2. `src/world.cpp`~~ 25 Dec
18. ~~(-84.9, 35.9, 46.94, 165.4, 0), `at:0925-1503:clear`: the porch of Mathematics olive yellow with white balusters, and washed gravel under the bins. Film 1434: cream stone, balusters as grey as the rest, plain grey slabs. 2. `src/b_mathematics.cpp`, `src/hall1896.h`, `src/world.cpp`~~ 25 Dec
19. ~~(73, -63.8, 47.64, -9.9, -4.5) and wherever `trash_campus` stands: bins matt, with brown threads of rust. Film 688, 1448: a smooth black coat that shows the sky on the slats. 2. `src/area_clutter.cpp`~~ 25 Dec
20. ~~(-61.9, -190.5, 41.65, -62.9, 2.8), `at:0925-1443:clear`: the black box beside Lerner's doors a plain chest with brown streaks, the slabs before the doors one even pale tone. Film 200: a sheet-steel case on legs with a slot and a grille, a hose to a tap in a niche of the wall, salt on the slabs. 2. `src/b_lerner.cpp`, `src/lerner_east.inl`~~ 25 Dec; the slabs are still smoother than in the film
21. ~~(-84.9, 35.9, 46.94, 165.4, 0), sun: the cornice and balcony of the porch of Mathematics clean. Film 1434 to 1442: top and caps nearly black, runs down the posts. 2. `src/hall1896.h` (`porchDoric`)~~ 25 Dec
22. ~~(-76.3, -142, 42.1, 176.1, -4.9), sun: the granite cheeks beside Pulitzer's steps one even tone; the ends of the blocks finely striped where the grain was drawn out. Film 126. 2. `src/b_pulitzer.cpp`, `shaders/stone.glsl`~~ 25 Dec
23. ~~(-87, -60.7, 47.52, -108.2, 4), `at:0925-1507:clear`: the columns before Dodge pinkish brown. Film 1628: pale grey. 2. `src/b_dodge.cpp`~~ 25 Dec

### Open
1. (57.7, -1, 47.62, 156.1, 1), `at:0925-1458:clear`: the lawn darker than in film 1088 (the brighter parts read 150, 170, 85 there and 112, 129, 59 here); so at 382 and 1448, while at 1434 and 1540 ours is the lighter one. In grey light the lawns show a strong cloud pattern of light and dark green (98, -52, 1.66, 200, -10). 2. `shaders/gbuffer.frag` (lawn), one place for the whole map, so to be tried on many views
2. ~~(-48, -150, 1.66, 300, 0), `overcast`; (-69.8, 14.8, 47.21, -6.5, -2.2) and (-81.8, -14.7, 47.14, 174.7, -4.3), sun of the film: where hedges and ground cover meet a kerb the edge is a row of small teeth. Film 1478, 1484, 1540: a dense dark foot, single shoots over the stone. 2. `src/area_hedges.cpp`, `src/cover.cpp`~~ 25 Dec: the foot steps back, shoots hang over the kerb
3. (48, 90, 1.66, 120, 5), `overcast`: a soft black patch on the lowest tread of the stair east of Uris. It is in the baked light (the stair stands on ground that was baked dark), no material reaches it. 2. needs a new bake
4. (80, 118, 1.66, 0, 0), `overcast`, the yard behind Schermerhorn and Fairchild, seen over the parapet: a large blotched floor without drains, kerbs or wear, two rows of plain blocked windows, soft black corners. No photograph of it at hand. 2. `src/area_apsecourt.cpp`, `src/b_fairchild.cpp`
5. (-4, -50.1, 47.97, -53.6, -1.6), sun: the base of Alma Mater has other mouldings than in film 1758. 2. `src/b_low*.cpp`; belongs to BACKLOG no. 51 (heights round Low)
6. (-73.1, -191.1, 41.36, -7.5, -10), sun: the planter before Lerner stands without its small tree. Film 188. 2. `src/area_southwest.cpp`
7. ~~(-88, -66.5, 1.66, -100, -4): behind Dodge's revolving door a bare grey wall and two outlines; people, chairs and lamps in film 1628. 2. `src/area_dodgenorth.cpp`~~ 25 Dec
8. ~~(73, -63.8, 47.64, -9.9, -4.5), sun: hatches in the brick are plain grey plates. Film 688: some are gratings, some have a raised pattern and a frame. 1. `src/area_plates.cpp`~~ 25 Dec: perforated steel covers in a brick border by Kent, placed from the film (`src/area_lowgrounds.cpp`)
9. ~~(49.1, -140.6, 42.04, 171.1, -3.5), sun: the brass handrails are one flat mustard. Film 458: bright on top where hands go, brown below. 1. `shaders/metal.glsl`~~ 25 Dec
10. (25, -104, 1.66, 60, 0), `overcast`: posts and chains round the lawns of College Walk are flat black without an edge of light. Film 560: a thin sheen along the posts. 1. `shaders/metal.glsl`
11. (30, 60, 1.66, 200, 0), sun: the pale terrace beside Low's north side is one sheet of concrete, its joints hardly to be seen. 1. `src/area_uppercampus.cpp`
12. (64, -205, 1.66, 230, 0), `overcast`: the bed between Butler and John Jay is grey-brown like dry leaves in winter; the plants there stay green. 1. `src/cover.cpp`
13. Shaded brick and stone under a clear sky turn a little purple, above all the walks (61.1, -225.6, 40.94, -3.3, -4.3), sun; film 330 stays red-brown. 1. to be measured on many views before anything is changed

### Looked at and found right, or not to be reached
- (84, 92): "courtyard with black ground and burnt walls" lies inside the shell of Schermerhorn Hall; nobody can stand there or see it.
- (-60, -258): areaway between Butler, Lerner and Carman, with the ground cut off in steps. Not to be reached on foot from the campus; from 114th Street a car and the wall hide it.
- (44, -260): close to the plain flank of the wall at 114th Street; plain in reality too as far as the films show, it only looks empty from half a metre away.
- (95, -62, 1.66, 90, 0): the "tan slab" is the top of a gate pier 40 cm from the eye.
- Low Plaza's panels, the walk by Earl Hall and the court of John Jay: within the spread of the films (560, 330, 1540).
- (141, -46): dark blotches on the brick, east of Amsterdam Avenue: already in BACKLOG ("general paving pass"); in one view of 25 December (137.5, -46, 1.66, 0, -20, sun) only shadows of leaves were to be seen.
