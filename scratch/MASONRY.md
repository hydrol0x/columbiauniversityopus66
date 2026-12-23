# Masonry relief: walls are built, not wallpapered (22 Dec, 19:45 UTC)
The owner, looking at the porch of St Paul's Chapel (tour 900): "i think part of the reason is the masonry throughout our whole project is relatively simplified, for example you can see on that brick wall that it isnt fully flat."
Right: the film shows a pilaster edge standing 5 to 10 cm forward of the panel beside it, bands of upright and of slanting bricks, a flat arch of splayed bricks over the window, a window set a full 30 cm deep in the wall, a stone sill with a shoulder. Ours is one flat sheet with a brick picture on it. The same is true of most of our walls.
Look at $S/edge/a.jpg (film | ours) before you start.

## What to model, as geometry, wherever the film shows it
1. PLANES: pilaster strips, corner piers, recessed panels, slightly advancing centre and end bays, battered plinths, set-backs, buttress weatherings. Typical steps are 4 to 15 cm: measure with film.py flat / size, tri.py, lidar.
2. OPENINGS: the true depth of the reveal (brick halls 20 to 35 cm, stone 30 to 60), the reveal in brick or stone as it is, stop chamfers, splayed sills with a drip and lugs, stone or brick lintels, keystones that stand forward.
3. BRICKWORK PATTERNS: soldier courses, rowlock sills, header bands, slanting and herringbone bands, diaper of dark headers, dog-tooth, corbel tables, projecting string courses, flat (jack) arches with every brick splayed to the centre, round and segmental relieving arches in 2 to 4 rings of headers, brick quoins (blocks of 5 or 6 courses standing 2 to 4 cm forward), gauged brick round oval windows.
4. STONEWORK: channelled and V-jointed rustication with bevelled edges and real joints, quoins, alternate long and short window blocks, string courses, water tables, cornices with their true mouldings (cyma, cavetto, fillet, ovolo, dentil), panels with sunk mouldings, balustrades; rock-faced blocks with drafted margins; ashlar with its real course heights.
5. JOINT LOGIC: courses run through and turn the corner; a brick band's joints meet the arch; mortar of the right width and colour; bricks at corners show header/stretcher alternately; no cut pattern at an edge. The course phase and height are vertex data (see BRIEF.md, tag() in src/b_dodge.cpp).
6. IRREGULARITY, small: single stones 1 to 3 mm proud, patches of newer brick, wall lamps, conduits, vents, downpipes, signs, cameras where the film shows them.
Edges get their 9 mm rounding from the renderer (coming with main's next merge): do not bevel yourself below 1.5 cm.

## The shared kit: src/masonry.h
Written by the helper called "Masonry kit and the 1896 halls". Its branch is named in $S/masonry/BRANCH once the first version can be used (ask for nothing, just look there; before that do your survey, measuring and list). Merge that branch into yours (`git merge --no-edit $(cat $S/masonry/BRANCH)`, all work trees share one repository) and merge again when $S/masonry/NEWS.md says there is something new. Need something the kit lacks? Build it in your own file first; offer it by a line in $S/masonry/WISHES.md. Never edit the kit yourself.
The kit has to stay cheap: far walls keep the texture (levels of detail or plain planes above the third storey where nobody can tell), a whole hall below about 250,000 triangles, no T-junction cracks, no two surfaces in one plane.

## Who does which walls
A building helper who is at work on a building does its masonry too: St Paul's and Buell; Low; Butler; Dodge and Kent; Pupin and CEPSR; Avery, Fayerweather, Schermerhorn; Pulitzer and Furnald; Teachers College; Law, SIPA, East Campus; apartment fronts. The new masonry helpers take the rest. The brick, pale-stone and granite TEXTURE helpers keep to the material itself.
