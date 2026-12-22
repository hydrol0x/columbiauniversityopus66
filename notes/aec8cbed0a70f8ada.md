# PAUSED: Computer Science building (BIN 1084475) and Engineering Terrace, agent aec8cbed0a70f8ada, 22 Dec about 20:25 UTC
Work tree /home/user/columbiauniversityopus66/.claude/worktrees/agent-aec8cbed0a70f8ada, branch worktree-agent-aec8cbed0a70f8ada.
**Last commit good to merge as it stands: none of mine.** The branch is origin/main 1814cd0 + the masonry kit 36feafe + an empty marker commit. No source file changed by me.

## Done and checked
- Survey of the avenue front from oct23:1070 (camera refitted to lidar anchors, error about 2 px except one edge point) and lidar. Numbers below.
- The merged tree builds (64/64). Walk test NOT run. faults.md NOT written. Renders with the merged build not looked at yet.
## Half done
- "Before" pictures before_1070/1068/1152.jpg in $S/compsci: the job was stopped, so THEY MAY BE STALE. The ones of 20:16 to 20:18 have a blank grey right half on 1070 (old binary, new shaders). Take them again before changing the model.
- Note to the Mudd helper left in $S/mudd4k/NOTE_from_compsci.md (I take the avenue side of podium(); they keep 120th Street, pavilion, muddGround). No answer seen. Their tree at 20:15 was agent-ab7e04f6c18c6f8d2 (judged from its changes to workshop()), it had not touched podium().

## Next steps in order
1. Before pictures: `$S/compsci/r.sh OUT VIEW U V W H` (film | ours, retries): oct23:1070 2080 1300 500 500; oct23:1068 3140 1420 450 450; tour:1152 2260 1310 260 260.
2. Write $S/compsci/faults.md (40 to 100 lines: view+pixel, size, class), from the differences below.
3. Create src/b_compsci.cpp (#include "campus.h", "masonry.h"; end `static Own reg({1084475}, build);`), re-run cmake. Take compsci() and 1084475 out of src/b_mudd.cpp, also the last two blocks of podium() (avenue wall and pink parapet with rail, y 173 to 199). Copy the helpers needed (Wall, Room, roofAt, parapetAt, block, bar, roomSeed, anySeed): they live in b_mudd.cpp's anonymous namespace. Own window prototypes under own names. The CEPSR helper (agent-a2c805cd46950d94d) also edits the header comment, sashes() and the Own line there: small merge conflict to expect.
4. Avenue front first, then podium face, then court, terrace, roof. Compare from 8 views or more, walk test (`$SLOT ./build/morningside --walk tests/walks.txt`), small commits, final_*.jpg (film | before | after), report through SubagentHandback.

## Measurements (m; +X avenue, +Y uptown, Z NAVD88)
Front plane x 117.93, seven bays, period 6.0, centres y 135 141 147 153 159 165 171 (symmetric about 153). Both films agree.
- Each bay: two lights 1.25 wide, centres bay +-1.1, grey projecting fin between (about .95 apparent), grey sloping sill and apron below (about .45 high). Piers between bays about 2.35 wide with a fine vertical groove in the middle.
- Row B: sill 47.2, head 49.05. Row A: sill 50.87, head 52.7. Sills slope from the front edge (47.0 / 50.70) to a depth of about .45. Storey 3.66.
- Attic slot, shallow and grey, about .8 wide, z 53.2 to 54.2, over the centre of the five middle bays only.
- Parapet: 54.82 for y 138 to 168.2; 53.82 for y 135 to 138 and 168.2 to 171.1; end blocks 50.83 for y 132.9 to 135 and 171.1 to 173.3. Bay 171 is cut by the step: both lights in row B, only the south one in row A. Cap x about 117.05 to 117.95, inner face about 117.4, roof 53.5.
- Ledge: top 46.2, x to 118.35, y 132.9 to 173.3, pale face about .4 high, thin dark line above, deep shadow below.
- Ribbon C under it: sill 43.54 (slopes to 43.3 at x 117.98), head about 45.6, pale fins every 2.0 (about .75 pale, 1.2 dark, dark red-brown between), 3 per bay.
- Band D: recess with a solid back plane at x 117.55, seen by lidar from z 38.84 to 40.49 (true head higher, about 41), full length. Louvres are a guess.
- Wall between C and D x about 117.85; below D x 117.9 at z 37.3 to 39; foot at x about 117.75 (lidar echoes at the wall foot), so the base sits about .16 back. Not a loggia (scan angles checked).
- Street level is hidden by trees: pale beige wall at y 156 to 165, white horizontal stripes at y 150.4, z 36.5 to 37.3 (perhaps the loading dock's garage door; WikiCU names one on the avenue). Sidewalk z: 35.94 at y 133, 35.13 at 151, 33.91 at 169, 32.29 at 199.
Mudd podium's avenue face, plane x 118.6, y 173.3 to 199.1, dark mauve-brown granite: top 47.15 to 47.3, shadow line 46.3; recessed darker strip to y about 175; dark red panel y 175.5 to 180.8, z 44.0 to 45.3; slit y 184.0 to 185.5, z 43.7 to 45.4; tall dark bay y 188.8 to 194.2, z from 42 or lower up to 45.3; two dark street doors y 187.5 to 189.2 and 194.3 to 196, sidewalk up to z about 35.0.
Colours in the film: front pale warm grey (about 210,205,200), greyer than Teachers College's trim; windows about 100 grey.
Court, terrace, roof: no film shows them, only the aerial $S/compsci/air.jpg (20 px/m, x 60 to 135, y 120 to 205) and lidar. Roof gravel x 105.5 to 116.8; double parapet line x 104.3/105.5, y 150 to 171; units at (109,151.3) and (109.5,145.3), vent (109.5,164.3); court x 82 to 98.7, y 156.5 to 172.5, concave south edge; umbrellas there are temporary.

## Cameras (x y z yaw pitch fov roll), also in $S/compsci/cams.json
oct23:1070 143.27 -16.84 50.13 100.03 3.40 36.07 -1.30 (refitted, use this) | oct23:1068 144.23 -17.92 49.40 117.13 6.40 34.5 -0.93 (not refitted) | tour:1152 148.8 -20.5 50 110 6.6 55.5 -0.4 (about 3 m off along the wall).
## Tools in $S/compsci: fx.py (film.py with my cameras), rect.py (wall plane from the film), ip.py VIEW X u v .. (pixel to wall point), solve.py, cal2.py (refit), r.sh. pts.npy = lidar x y z return class-like scan angle intensity; made from the Mudd points mudd/p.npy, may be cleared.
## Pitfalls
- v.project gives film pixels only after F.film(...) has loaded a frame. Never refit with free position: it runs away (do not use cal.py).
- The view is at 8 degrees to the wall: .1 m of depth moves things .7 m along y, and a reveal deeper than .18 shows only its north jamb. The film shows those dark, so give the windows dark metal-lined jambs, not stone ones.
- Schermerhorn Extension is under tarpaulin in Oct 2023 and hides y below 151; tour:1152 (dusk) shows all bays.
- The rented machine sometimes answers "JSONDecodeError"/HTTP 500: try again.
## Faults outside my area, for the report
Whittier Hall at 120th and Amsterdam is a plain brick block in ours; film: slate roof, dormers, chimneys, pale stone upper storeys, quoins (oct23:1068 to 1070, tour:1152). Schermerhorn Extension's window strips have bright white panels where the film has pale spandrels (tour:1152). Modern lamp arm in our oct23:1070, black bishop's-crook lamp in the film.
