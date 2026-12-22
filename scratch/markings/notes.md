# Road markings: inventory and plan (work paused 22 Dec, about 20:15 UTC; nothing of it is in the program yet)
Metres, local frame. Source: AER = aerial of 2025 (all positions, about 0.15 m), FILM = tour of Dec 2021 laid flat (style, widths). At Amsterdam and 116th both agree.

## Files here
- cross.json / fit.txt: about 200 zebra crossings fitted to the aerial. axis (EW: bars side by side along x), m = middle, band lo..hi along the traffic, pitch, phase of the bars (bar centre at m + d*(ph + k*pitch)), strength. Below 0.06, or pitch over 1.1: do not trust (unmarked crossing or trees). Band limits are the half-strength points, a few 0.1 m too wide.
- rect.py: film frames laid flat on the street. `$S/slot python3 $S/markings/rect.py OUT.jpg x0 y0 x1 y1 ppm [-sep] [-noocc] VIEW...`; `rect.py multi OUT.jpg HEIGHT "x0 y0 x1 y1 ppm VIEW" ...`. Tour frames after about 2180 s and some at 2256, 2264 were missing on the rented machine. Drone frames 1:58-66 and 2:78-86 carry titles.
- peaks.py ns|ew: position of lines from brightness. strips.py: gridded aerial strips. Pictures: a1, r1 (Amsterdam/116), b116, b118 (Broadway), c1, c2, c3 (wear close up), g1 (symbols, drain), amA, amB (Amsterdam), bwN, bwS, cl, mo (Broadway, Claremont, Morningside Drive), ewW, ewE, ewE2, ewF (side streets).

## Faults of ours, biggest first (view tour:1042, b1042.jpg: film left, ours right)
1. Zebras: bars 0.55-0.6 wide at pitch 1.1-1.2; true 0.31 at 0.83-0.91 (Broadway bars 0.33-0.36). No edge lines; Amsterdam/116 has 0.30 m lines along both ends, mostly worn to a pale smear.
2. South of 116th: hatched yellow median missing (ours has one double yellow). 3. Bike lane on the west dashed on one side; true: solid both sides, through the junction too. 4. Guide marks through the junction missing. 5. Bike symbol wrong shape. 6. Stop bar broken into pieces; true 0.6 m wide, whole. 7. Paint all equally clean. 8. Advertising panel in the roadway south of the crossing, near pixel 1680 1320 of tour:1042: NOT traced to its source, not moved.

## Sizes (FILM)
Bars 0.31 (12 in), pitch 0.84 at Amsterdam/116, 0.89-0.91 elsewhere. Stop bar 0.6. Lane lines 0.10-0.11; bike lane 0.11 outer, 0.17 inner. Double yellow 0.10 each, 0.3 between middles. Broadway dashes 2.9 every 9.5, short solid run at each end.
Guide marks at Amsterdam/116: dashes 0.8-0.9 long, 0.18 wide at x 137.9 and 139.4; double chevrons at x 138.6 every 3.2 m (y -98.5, -102, -105, -108, -111), arms 0.6, stroke 0.11, two apexes 0.62 apart, 1.0 wide.
Bike symbol: two upright ellipses side by side 0.32 x 0.75 (stroke 0.075), frame and rider ahead of them, a dot for the head; 0.85 x 1.85 in all.
Left-turn arrow: shaft 0.32, 0.9 straight, bend, head 2.0 across, 1.75 wide. ONLY: block 2.2 x 2.4.
Wear: per bar, by where the wheels run: at Broadway/116 bars at x -132.7 almost gone, -131 to -134.5 flaked in blobs of 5-15 cm with sharp edges, those by the kerb freshly repainted. Bars differ in tone (warm / blue white) and end by +-5 cm.
Manholes at Amsterdam/116 (r about 0.35-0.45): (137.7,-99.2) with a pale ring, (142.6,-98.5), (142.7,-104.2), (140.4,-108.8), (146.2,-109), (137.4,-104.5). Drain grate 0.55 x 0.62, two rows of slots, against the kerb at (-125.9,-89.4).

## Amsterdam Avenue (AER)
Reference line = inner line of the west bike lane: xin = 128.12 + 0.00242*y (holds from y -390 to 550). Offsets from it: -1.5 outer bike line; +3.33 west yellow / turn-lane line; +6.4 east yellow / northbound turn-lane line; +9.75 (to +10.05 south of 116th) northbound bike line; +11.2 its outer line (only beside turn pockets).
Pattern: before each junction a turn pocket (solid line, ONLY + arrow, twice or three times), the departing half a yellow hatched median, tapering diagonally. Bike lane two solid lines beside the pocket, one dashed line with bike + chevrons beyond the junction.
Hatched medians between +3.33 and +6.4: y -121 to about -146 (taper), 111-128, 150-171, 316-341, 371-531 (471-531 full width, a bar every 5 m). Long diagonal of the double yellow: y 95-115, 250-268, 410-430.
Stop bars, southbound (x xin..+6.3): -418, -338, -258, -179, -86.7, 73.3, 152, 234, 315, 394, 475. Northbound: -442, -364, -284, -203, -121.7, 48, 126, 196, 288, 362.5, 447.
ONLY / arrows southbound (x about 132.5): -78/-82, -156/-160, -171/-175, -234/-239, -250/-255, -314/-318, -330/-335, 93/89, 80/76, 253/248, 242/238, 408-400. Northbound: -371, -387 with arrow -383, 188/192, 179, 269/274, 279/283, 346, 357, 438/442, 430.
110th to 111th: two southbound turn lanes (x 126.6 right arrow, 129.7 left arrow), ONLY at -533.5, -549, -564.5, arrows 4 m on, bikes at -528, -543, -559, stop bars -572 and -573.5; northbound stop bar -522.

## Broadway (AER)
tools/broadway.py has crossings, stop bars and lanes 113th to 122nd right; bars there should be 0.33-0.36. Missing: a yellow edge line beside the median on both sides (FILM b116, x about -137.3). South of it, crossings -606.5..-600, -584.6..-578.8, -519..-514.4, -504.6..-500, -439..-434.4, -425..-420.4, -359.6..-355, -345..-340.4; stop bars southbound -575.5, -496.5, -417, -337, northbound -522.5, -363.

## Side streets (AER)
One-way streets 111th to 115th, 118th, 121st: two rows of parked cars, no lane line seen, one stop bar about 1.5 m before the crossing.
110th: double yellow -592.3, white lines -587.6 and -589 (bike), -595.6 and -597.1; between Broadway and Amsterdam hatched yellow -594..-591.4 from x -65 to 65; east of Amsterdam hatched -594.9..-593.4 from x 148 to 225.
116th west: hatched yellow median -106..-102.5, x -299..-255 and -228..-195; white hatched corners by Claremont (x -258..-250 south side, -226..-220 north side) and by Broadway (x -172..-166, north side); parking line -99.4. 116th east: parking line -101.2, double yellow -105.3.
119th west: lines 139.6 and 143.2. 120th west: double yellow 215, dashes 218.2, turn and through arrows x -196, -183, -170 (y 210-213). 120th Broadway to Amsterdam: angled parking on the north side (y 218.5-225) with white hatched zones x -120..-110, -47..-31, -10..0, 26..43, 104..117; double yellow 213.9, line 210.2; crossing at x 1..5. 120th east: hatched zones x 148-155, 203-219, 268-275; double yellow 211.9, line 208.2.
122nd: double yellow 380.5, parking lines 384.4 and 377. 122nd by Morningside Drive: speed hump word near (235,377).
Claremont: double yellow x -237; humps with white triangles at y -8/-12, 155-160, 72/75; words before the stop bars (-82, 126, 361: STOP); stop bars -86.5, 129, 154, 197, 233.5, 365, 396.
Morningside Drive: double yellow x 295.2 (y -183..200, bending east south of -198), stop bars 72, 129, 153, 199.
NOT YET MEASURED: Riverside Drive lanes, Broadway lines south of 113th, bus-stop markings, feb21 and kid films (114th Street close up, Riverside), oct23 (no cameras).

## Plan for the program
- New src/area_markings.cpp holding tables of the above; at load it moves the old groups "paint", "crosswalk", "median" back into "road" (minus 4 mm), drops avenueMarkings() in area_revson.cpp, and clips each marking against the road's triangles so that it lies exactly in their plane. Vehicles read W->ground["paint"] to keep off crossings: keep bars and stop bars there, but do not draw that group in world.cpp.
- In gbuffer.vert pull M_ROADPAINT towards the camera along the line of sight (0.0002 + 0.000002*distance): same pixel, no flicker, no gap.
- In gbuffer.frag shade paint as asphalt first, then lay paint over it by a coverage worked out from the distance to the edge (uv in metres, half width and wear in vE), filtered by pixel size so that far dashes fade instead of flickering. The older wear() of the surfaces branch scatters random covers: drop those where real ones are placed.
- Symbols: union of strokes made offline, with a ring of points either side of the edge carrying the distance to it.
