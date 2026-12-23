# PAUSED: Pulitzer Hall (BIN 1082164) with the Jefferson pedestal, Furnald Hall (BIN 1082163) with the glass link
Agent aa5636a3fb3c10fcb, work tree /home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb, branch worktree-agent-aa5636a3fb3c10fcb. Paused 22 Dec about 20:20 UTC. No background jobs of mine are running.

## Last commit good to merge as it stands
7db058a (68a823d on top is an empty marker). Its base is origin/main 68ea096.
- Checked: builds, and renders at 4K without trouble in 6 tour views (1886 1916 1934 1940 1954 1956; the last one was rendered but I did not look at it).
- NOT checked: walk test never run; origin/main of after 68ea096 never merged or tried; the program's output was not searched for shader errors after the last build; no check from the air.
- Known ugly thing in it: Furnald's drawn blinds are much too bright (see below). If Furnald must look right at once, merge 1a7eade (Pulitzer only) instead.

## Done and compared with the film
Pulitzer (1a7eade): ground storey stone by stone (V joints, narrow and wide courses), doors, gate, lanterns (off), hood and cartouche, posters, inscriptions, tables and planters, Jefferson pedestal. New src/ashlar.h; coats 18 and 19 in shaders/facade.glsl; letters txt_pz_*, txt_ps_*.
Furnald (7db058a): own double-hung sashes fu_w0..4 (5 blind states), FURNALD tablet, frieze lozenges and frames, attic lozenges and ovals, leaded lobby windows, dark door, wall lamps, downpipe removed, middle of the porch .10 m forward (PB 6.62, PO .10), dark glass link with banner, crimson brick BRF{210,168,194}; letters txt_fu_tablet, txt_fu_stabile.

## Half done: Furnald, seen in the f1 pictures, biggest first
1. Blinds too bright (1916: ours 213,221,229, film 105,136,167). In glaze() lower Tint 216,228,232 to roughly 130,150,160; ground floor (z < 42.5) darker still, greenish grey, states 0, 1, 1, 2 instead of all drawn.
2. Limestone: film paler and warmer than ours by eye; linear ratio film/ours 1.0-1.5 r, 1.2-1.8 b in 1934 and 1954 (bluish evening), but .6-.8 in one 1916 sample. grime() and weather() darken the walls; STN is already near 255. Test with less soot on the wings before touching the tint.
3. Tablet: pediment and side scrolls are concave outlines given to b.poly, brick seems to show under the pediment: build them as strips from base to top. Scroll should drop steeply from the upper volute, run flat, end in the lower volute. Letters larger (cap .235 to about .30) and paler; roundels radius about .15.
4. Lobby windows: ours peach and lavender; film blue-grey with amber only in places; chains of hexagons finer (cell .11, T .24); frames FRP less pink (about 190,190,186).
5. Lamps: film a black upright can (r .085, h .24) under a thin arm, strong yellow pool close below; ours pale and wide.
6. Link: glass a little too dark (try coat 18 for 17), banner lines and letters too bright.
7. Dark upright line at the break at c+PB in 1940: unexplained, perhaps the stale bake; look with NOBAKE=1.
8. Floodlights: dark lens on the north one, greenish light on the south one. Bottles on the sill of the lit yellow window. NE end of the big cornice sticks out too far over the link (1916).
9. Rails: only their colour was changed (RG); there is now a separate railings helper, also ones for benches and tables. Leave those models alone.

## Next steps in order
1. Furnald list above, render the 6 views, commit.
2. Pulitzer upper storeys: dark louvres in the west arch of the portico, wave-scroll string (z 54.6-55), paired windows with voussoirs, thin white sashes on floors 3 and 4 (SASH is dark now), arch frames (leaf rope, egg-and-dart, coffers), great arch glass with coats 18/19 and green blinds, belt, attic piers, light soffit panels, green cheneau, moss on the ledge at the west end; north torus (half round .35, butt joints 2.2 m), NE corner tone.
3. $S/MASONRY.md: true planes, reveals, splayed arches. Kit src/masonry.h: `git merge --no-edit $(cat $S/masonry/BRANCH)`, notes in $S/masonry/NEWS.md. Not merged, not used yet.
4. Merge origin/main (NEWS.md item 12: on a conflict at "char ids[" run `python3 $S/ids.py` before git add), look for "error" in the program output.
5. Roofs from drone1, drone2; Broadway side from kid, oct23.
6. At least 8 views, walk test `$S/slot ./build/morningside --walk tests/walks.txt`, tick $S/pulitzer4k/faults.md (P1-48, J1-5, F1-22, none ticked yet), pictures $S/pulitzer4k/final_*.jpg (film | v0 | after), report as in FILM4K.md.

## Tools, cameras, files
- Each shell: `cd <work tree>; S=/tmp/claude-0/s/948675706019/scratchpad; . $S/env.sh; export POSES=$PWD/poses_mine.json` (copy: $S/paused/aa5636a3fb3c10fcb.poses_mine.json; git ignores it).
- Build: `timeout 550 $S/slot ninja -C build`. Letters: `ONLY=txt_a timeout 200 blender -b --python tools/blender/letters.py -- assets/models`.
- Render and crop: `A=("1954 1900 900 2600 1600" ...); V=$(python3 $S/pz4k_tools/go.py = "${A[@]}"); timeout 580 $S/slot python3 $S/pz4k_tools/rend.py $S/pz4k_r/TAG $V; python3 $S/pz4k_tools/go.py TAG "${A[@]}"` gives film and ours in $S/pulitzer4k/TAG/SEC.jpg.
- Colours: `python3 $S/pz4k_tools/samp.py $S/pz4k_r/TAG tour:SEC U,V,W,H ...`.
- "Before" pictures: $S/pz4k_r/v0/tour_SEC.jpg. KEEP v0, the final pictures need it. v1-v5 can go. Latest: $S/pz4k_r/f1.
- Edits so far: $S/pulitzer4k/edit1..8.py, all applied, do not run again; Furnald before edit 8: $S/pulitzer4k/b_furnald.before8.cpp.
- Views. Pulitzer south 1880 1898 1902 1906 1922 1924 1930, north 36-42 76 78, Broadway 4-8. Furnald 1886 1908 1916 1920 1934 1940 1954 1956.

## Pitfalls
- Poses of 1886 and 76 do not fit well; tour 4 is too rough to prove Pulitzer's west plane (ours x -117.73, older note -118.38: unproven).
- Judge colours with the bake, shapes with NOBAKE=1. Late tour frames are bluish: compare relative tones.
- Instance tint works only where vertex ex[1] = 255. M_SIGN and M_PAINT: use seen(). text3d tint has no effect unless ex[1] is set (done for txt_fu_tablet).
- 20:14 UTC the graphics machine's disk was full (HTTP 500, "No space left on device"); it worked again a few minutes later.

## Outside my area, for the final report
Jefferson bronze too black, its bronze plinth pyramidal (film straight, rounded grooves); hedges too bright; brick paving too coarse and contrasty; ramp and step granite with too large black specks; building behind the link beige brick (film: cream with black windows); COVID sign by the link differs; flagpole in 1880 too white, about .2 m off; tour 38 and 76 tree branches too low, lamp in front of the wall; bikes and yellow sign by Furnald differ.
