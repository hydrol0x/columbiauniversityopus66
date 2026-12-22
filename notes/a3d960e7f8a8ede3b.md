# TABLES agent a3d960e7f8a8ede3b, paused 22 Dec 2026 about 20:20 UTC (began 19:24, two hours allowed)
Work tree: /home/user/columbiauniversityopus66/.claude/worktrees/agent-a3d960e7f8a8ede3b (its branch; never pushed, origin/main not merged in yet)

## Last commit that can be merged as it stands
cb11d92. Built without errors and looked at in seven film crops (n1_*.jpg). NOT done on it: walk test, flicker test, merge with main. Known faults in it: places still those of the old code in most areas (1-4 m off, a few too many), one table too many in front of tour:648.
The commit after it ("PAUSED") only moves tables in src/area_tables.cpp (Pupin plaza, planks there, one at 20.6,150.1); never built.

## Done
- tools/blender/tables.py -> assets/models/tb_strap3, tb_strap3b, tb_cafe, tb_chair, tb_plank, tb_pbench .mdl (names in street_index.txt). Run: blender -b --python tools/blender/tables.py -- assets/models [names] (no previews, they are slow).
- src/area_tables.cpp places every outdoor table (put, picnic, cafe helpers; seats of tb_strap3 at yaw+0/120/240; tb_chair front is -Y; planks long axis is Y, so deg 90 = along X). Marker ex[3]=1 on IRON and WOOD vertices -> block in shaders/gbuffer.frag (dust, scuffs, dirt at the feet, silver wood).
- Old models and places taken out of area_chapelcourt_grounds, area_southeast, area_southwest, area_uppercampus, area_revson, b_furnald, b_lerner, b_pulitzer.
- Sizes, film against old: strap table top dia .914, h .775, THREE seats at 120 deg, h .432, r .592-1.012, 13 straps 38x6, six tubes dia 60 (old: dia 1.07-1.22, four seats, thin tubes). Planks 1.80x.80x.745, bench 1.80x.415x.445. Cafe top .914, h .745. Armchair h .87, w .56, seat .43.

## Half done: places read from the film but NOT yet in the source (x, y; good to about .5-1 m; tour of 27 Dec 2021 wins)
- Engineering walk: keep (35.25,184.1) (35.72,175.8); ADD (35.5,180.2) [tour 636], (32.3,171.0) [648]. Three along the planter wall at x 40.5, y 130.2 / 134.2 / 139.1 [708]. DROP (35.4,177.6) (32.4,180.0) (47.1,134.2) (47.1,129.35) (38.3,134.6) (38.6,131.6) (33.4,145.6). Keep (30.6,147.6) [576].
- Walk x 54, y 77-95: summer film only (kid 1212-1228); in December planters stand there, so none.
- North of Avery: (60.6,64.9) (68,64.8) [748, 744]; third about (77.5,64) [804] or (74,59) [826], unsure. South of Schermerhorn: (60.4,71.9) and about (69,71.3) [748, 826]. East end: about (108.5,72) (121.5,73) (117.5,66.5) (105.5,65.8) [792, 798, 808]. DROP (62.2,64.6) (75.4,56.0).
- Upper court of the chapel, four: (90.6,35.6) (90.2,43.8) (82.3,36.3) (81.8,44.3) [842-848]; DROP the six old ones. By the Fayerweather skylight (98.9,43.3) [832], not (99,46.6).
- Kent terrace: north side (69.2,-61.7) (63.0,-61.6) (56.6,-61.7); south side (58.8,-69.9) (69.5,-70.1) (74.6,-69.6); east (103.2,-62.8) (108.6,-62.9) (103.4,-70.2) [1200-1240, kid 2080-2092]. Replaces the twelve old ones.
- Revson planks: tour 1008 shows two sets joined end to end, front edge y about -43.5, x 122.8 to 126.1; then front edges at y about -39.2, -33.9, -26.3, middle x 123.5-124; one set about y -23 [976]; one at (121.8,-60.5) [1000]. North rail: (133.4,-17.7) and about (129,-16) [984]; DROP (136.4,-15.4). South rail: about five sets, long side along Y [1176, 1184, 1024], to be computed.
- Revson cafe: MISSING one by the yucca bed, tour 1072 at U 2390 V 1428, chairs at its left and right. Tour 1080 near table: three chairs. Strap tables: tour 1104 two (U 1690 V 1895, U 2745 V 1605), 1136 two (U 2820 V 1555, U 1930 V 1430), 1088 two (U 685 V 1392, U 1745 V 1378), 1096 one, 1146 one.
- Not looked at yet with tmark: International Affairs terrace, southeast quad (1376-1536), Lerner (1800-1840), Pulitzer (1880-1904), Furnald (1912-1936, feb21 1632-1680, kid 2690-2720).

## Next steps in order
1. Finish the Revson picks, type all places above into src/area_tables.cpp, check the areas not looked at yet.
2. cmake -S . -B build, then $SLOT ninja -C build; $SLOT bash $S/tables/before.sh n2 ; compare with n1_ and bf_.
3. Looks: tour:600 shows too much speckle on the top when it reflects the bright window (dust and roughness noise too strong), film tops are glossier and darker; planks too white and striped in tour:1008, film greyer and browner; cafe tables and chairs of 1080 1-2 m too near the camera.
4. Still in place: "cafetable" in src/props.cpp:48 and three in tools/campus_layout.py:477-478 (89,164) (91,168) (95,162), then $SLOT python3 tools/cook_world.py $S/raw assets/world; cafe_set in tools/blender/street_furniture.py; indoor tables b_mudd workshop, b_lerner:176, b_avery:138. Remove the dead "if 0 else" bits in tables.py.
5. Flicker test (two frames a pixel apart), walk test ($SLOT ./build/morningside --walk tests/walks.txt), merge origin/main into the branch, rebuild.
6. $S/tables/final_*.jpg as film | before (bf_*) | after, then the report.

## Tools in $S/tables (run there)
z.py OUT q@U,V[,w] ... native cut-outs with a pixel scale; tmark.py OUT q ... film with our tables drawn on it (tmark.py list = numbers); pick.py "q U V width" place of a round table top (by ground and by width; beyond 15 m trust the width; the printed z of the first is the top, not the ground); ew.py "q U1 V1 U2 V2 L [dir]" edge of known length and direction; tb.py crossing of bearings; before.sh PREFIX [names] the fixed crops (through $SLOT, 95 s for seven).
Pitfalls: camera height and pitch of some solved frames are off (520, 708, 798, 844): there only the width is usable. No solved camera at tour 592, 606, 612, 1048, 1144, 1220, 1536. A script named mk.py clashes with another module. POSES must point to poses_mine.json (not committed).
