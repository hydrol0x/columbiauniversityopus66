# Paving planner: design
Why: outlines are polygons drawn by hand and cut by each other; borders trace every edge of them, so each jog, slant and sliver becomes a wrong corner. Single mends will never end. Proof: flag 5 (-87,-14.5): brick edge at y -15.33 west of x -87.5 and at -15.10 east of it, a granite band squeezed between.
Truth there: sept:1538-1544: the granite kerb runs dead straight across the mouth of the side walk, one width, flush there and raised beside the lawn; the side walk's bricks stop against it; brick meets concrete on one straight line square to the walk.

## Order of work: lines first, surfaces second
1. LINES. Take all outline edges longer than ~.5 m of paving, kerbs, bands, beds, steps, walls. Group by direction (campus grid, walk axes; tolerance ~1.5 deg) and by offset. Edges of one group nearer than ~.35 m and with overlapping or adjoining extent become ONE line. Weighted by length; walls, steps and measured things do not move, the rest moves to them. Arcs stay arcs (fitted centre and radius, no chains of short edges).
2. NODES. Every corner is computed anew as the meeting of two lines/arcs. No free vertices. Jogs under ~.35 m vanish by this. A real jog must be stated in a small list with its source.
3. CELLS. One arrangement of all lines: every square centimetre belongs to exactly one cell, neighbours share the same edge exactly. No overlaps, no gaps. Each cell gets its material from today's layout by majority. Cells under ~.15 m wide or .05 m2 go to the neighbour with the longest common edge.
4. RANK when two things claim a place: wall/step > raised kerb > granite band > concrete > brick > soil/lawn. Kerbs and bands are strokes along a line with ONE width from end to end; they run through at junctions, the lower rank stops against them.
5. BORDERS belong to walks, not to outlines. For every walk: has it a border, how many courses, on which sides, does it return round the end? Take it from the films; where nothing is seen: all round, also against concrete and along a band that crosses (seen: sept 1540, 108, feb21 1276, kid 2408). Seen exception, one place only: the north mouth of the walk at x -86.5 (y -15.6) has a single course along the stone (sept 1540); the narrow walk at its other end has the whole border (sept 1582). Constant width. Square corners butt: the course at the end runs through, the side course stops against it; a mitre only on rounds and oblique corners.
6. BRICKS. Between two ends the number of bricks is whole: the joint stretches by a few per cent, never a sliver at an end; field bond lies along the walk's axis, its middle on the axis. Dividers and drains cut the border only as whole bricks.
7. CHECK by program over the whole campus, every rule above as a count that must be 0 or be named in the list with its reason: short jogs, slants off a group, slivers, overlaps, gaps, borders that turn without a corner, bands that change width, cut bricks under a third.

## Proof wanted
Plans from above of the whole campus before/after, the 24 worst junctions (all of flags group A among them) as aerial | before | after, then pictures from the game for 8 of them. Heights (z functions), collision, collisions with steps and the baked light must stay valid: say what must be baked anew.

## Assumed, not measured (change them as soon as a film or photograph shows the place)
- The way west of the stair between Hamilton and Journalism (x 76.3 to 78, y -149.6 to -145.6): bricks run on into it without a band across, as the twin of the eastern one (feb21 1312).
- East of that stair (x 94 to 104.5, y -146 to -144.5): no band either, so that the bricks run on out of the eastern way. No film shows the ground there.
- Lewisohn's court, the drain near (-89.7, -39.2): its north side mirrors the south side, which sept 1576 shows.
- The areaway between Havemeyer's north wing and the ramp to Dodge (x -54.8 to -53.5): the footing of the wing below z 41.5 and the sides of the pit before the gate, plain concrete. The films show only its upper edge.
- The southern walk of College Walk: strips every 6 m between x -42.3 and -18.1 mirror those of the eastern half (tour 1304, 1306); the double border at the western crossing (x -49 to -42.3) mirrors that at the eastern one. West of x -49 and east of 47.4 the walk has the border along the kerb, but no strips: no film shows the ground there.
- Every place in tools/paving_kept.json with the words "not checked" stands as it was drawn by hand; nobody has compared it with a film.

LATER, after the campus: city pavements (three notes).
- Morningside Drive, Amsterdam south of 116th (docs/flags/p4_views.txt on origin/claude/streets-p4): joints jump from slab to slab, tones like a chessboard, corner kerbs like a wedge.
- Film oct23 640, 2290: stretches of 10 to 30 flags poured at one time have one tone and joints that run through; beside them, with a straight cut, an older tan stretch. So: lay stretches (house front by house front, or the strip at the kerb for itself), one number for age and mix each, one joint grid through strip and field.
- Broadway: the pink strip along the houses misses the joints of the grey field by 10 to 20 cm and stops in the middle of a slab; no kerb ramps with studs south of 114th (docs/flags/P1.md, p1_views.txt on origin/claude/streets-p1).
- Riverside Drive (found by side B; views de+092_a, de+107_b, de+002_g in docs/flags/ on origin/claude/streets-p2): the strip at the houses and the pavement lie up to 20 cm apart in height; the step shows as a dark brown wedge under the fences. So strip and field take their height from one surface, and a step that is meant gets a stone. At 119th Street pale splinters stick out of the kerb (de+137_g).

## Laying everything again: one command
`bash tools/lay_walks.sh` runs, in this order, `tools/paving_plan.py --write` (campus), `tools/city_walks.py --write` (ramps at the crossings; only where `ramps.bin` is missing, that is after ground.bin was cooked anew), `tools/paving.py` (slabs and flags) and `tools/slab_check.cpp` (joints as the shader draws them). About five minutes, no graphics. On unchanged input `paving.bin` comes out the same byte for byte; `ground.bin` is cut into other triangles.

Tree pits are not part of it. `src/props.cpp` sets each pit when the game loads, on flags that are already laid, so no step here reads them and no list of them is kept: when pits move, nothing has to be laid again. (For the same reason the grid does not take its cuts from the pits yet; whoever adds that must take the places from the program, not from a copy.)

When claude/trees (d48735c88, pits keep 1.5 m from stoops, walls and fences) is merged: it changes the same place in `src/props.cpp` as the rule that no pit lies on the ramp of a crossing (`kerbRamps()`). Keep both, and let the ramp rule run AFTER theirs, or a pit that they push along the kerb can end on a ramp. "tree pits: N trees moved off the ramps of crossings, M still there" in the log must say 0 still there.

## Left over
- Mouths of the park walks on 123rd Street (82, 470) and (-61, 468): the walks have their own grid, turned against that of the pavement, and the two meet at a joint but at odd angles. The walks would have to be laid anew from the pavement's grid.
- Driveways do not drop the kerb. No film within 60 m shows a studded plate; plates follow the standard of the city, not a picture.
