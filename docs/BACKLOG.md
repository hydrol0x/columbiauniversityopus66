# What is still open

Gone through on 31 December 2026: every line was held against the source and the commits. A line is **done** only when a commit proves it; what could not be proven stays open, even if it may be right by now. So the first step for any line is a picture of the place as it is today.

**How to take a line:** write `IN PROGRESS: name, date, branch` behind it and push that alone to `main`; what is marked is not touched by anybody else. When it is on `main`, move it to the table at the end with date and commit. Whoever stops without finishing takes the mark away. The full rules stand at the top of [PACKAGES.md](PACKAGES.md), finds of the realism pass in [REALISM.md](REALISM.md), the places flagged on walks in [FLAGS.md](FLAGS.md).

**Letters:** T in work on 31 December, Y waits for a yes, W seen on every walk, S seen at a second look or in one season, C only from close by or in a place where few go, A from the air, E engine and speed. "(no. 7)" is the number of the line in older lists. "sept", "tour", "kid", "feb21", "oct23", "drone" and a number are films and their second; a photograph with a date of 2025 or 2026 counts before any film ("sept" is from 2024 or before). Places are x, y or x, y, z in metres. People, tents, scaffolding, sheds, barriers and cones in films are not modelled.

## T. In work on 31 December 2026

State at 22:15 UTC. `help/controls`, `help/nightwin`, `help/subway`, `help/webjoin` and help/batch are joined in `help/join`. A branch named here is not on `main` yet, and "written" does not mean looked at. "In help/batch" means joined for the next landing, compiled, and to be looked at in the joint round of pictures.

- **T1** Passers-by make no sound. Written: their steps by the ground under them, a murmur of groups down to an arm's length, a laugh, the wheels of the nearest suitcase (`d420a433d` on `help/sound`). To be listened to by a person.
- **T2** Sidewalks off the campus too even; cellar plates and covers blank, tree pits a black hole. Written: flag by flag with cracks, patches, stains, tread plate, roots and litter in the pits (`01753772e`, `7e52b86f8`, `c03df1cfd`, in help/batch). Not looked at yet.
- **T3** Shoes sink some 14 cm into the treads of stairs. Written: `8e46ad30c` on `help/people`, which stands on `help/webjoin`.
- **T4** People stiff from near. Written: soles that stay where they stand, weight from leg to leg, pairs that make room and fall out of step, a hand that closes round the strap, headphones on the ears (`ad5849138` on `help/people`; before it `70000f356`, `7e6606eff`, `bd54513ab`, `3b891dc93`). What is left stands in W5.
- **T5** Menu: no choice of quality, single keys that change the world without a word, gamepad half finished. Written with a test of its own: `7d9457520`, `97c3a11dc` on `help/controls`.
- **T6** Shop windows by day grey and empty. Banks, hairdressers and nail bars are furnished (`621bd4cda` on `help/nightwin`). Left: goods in even rows without print.
- **T7** Rain at night: white mirror streaks metres long on the sidewalk by the pharmacy on Amsterdam Avenue. Written: lamps break into torn pieces on rough paving (`0fdf1b683` on `help/wet`). Left: a straight line of tone across Low's steps, not named by that commit.
- **T8** Snow: bare ovals under benches and tables, no white on sills, cornices and fire escapes (written, `0fdf1b683`), a dark band 3.4 to 4.2 m before the camera (written, `bfc13d5ee`: what lies in its plane hides nothing of its sky), both on `help/wet`. More about snow: S20.
- **T9** Rock in both parks like cut slabs, straight foot at the path, waterfall in white strips; holes and loose plates (S25). `help/parks`, nothing committed yet.
- **T10** Hedges and bushes of the Broadway median nearly black in full sun. Written: `c03df1cfd` in help/batch. View `-132 -150 1.66 220 2 60`.
- **T11** Side-street houses: tips of railings that hover (written, `c03df1cfd`), all blinds alike (slats and curtains among them now, `01753772e`), both in help/batch. A fire escape through the canopy at 3165 Broadway was looked for over the whole map and not found (`90db190a0`). Left: rails that end in the air on slopes, brackets before windows at 2861 Broadway.
- **T12** Underpass of Amsterdam Avenue: pillars too bright between the stored places of the sun (18 October 14:30: traced .008, ours .107; [WALK.md](flags/WALK.md)). Written: the patches of sun are worked out for the moment (`0c476a6f4` on `help/yards`, `src/underpass.cpp`), error on the west pillars less than half. Open for other places with narrow gaps.
- **T13** College Walk and the plazas: fine white dashes on the brick near (4, -90) and pavers of the upper plaza that read as planks, both written (`2198bf866` on `help/plaza`). Left: dark blotches with a sharp edge near (141.4, -46.1), (141.4, -44.7) and (137.5, -46), mint-green creeper.
- **T14** Distance and roofs plain. Written on `help/distance`: cornices, parapets, fire escapes and party walls of the far city (`96ae3df72`), landings, straps, doors and outlets on the roofs of Butler and Uris (`4ccbc20c9`). Left: the far side of the river.
- **T15** Barnard's old quadrangle (x -211 to -176, y -75 to -40), a bare sheet until now. Written: walks, steps, beds, lawn, trees and the cloister before Brooks after lidar and aerial picture (`213918d66` on `help/yards`, `src/area_oldquad.cpp`). Guesses until there is a photograph: front of the cloister, the tub in the middle, kinds of plants, benches, rails, drains. The yard behind Schermerhorn and Fairchild (80, 118), often named with it, was built on 26 December (`4d585204f`).
- **T16** Getting on the train at 116th Street, turnstiles that turn, cards in the cars: `1e3918cfa`, `01a6d661c` on `help/subway`, its test passes. Left after it: the station on the map.
- **T17** Vans and trucks: seven shapes, lamps, sheets, fleet colours (`09e1abe3c`, `3882a6454`, `777e24494`, in help/batch). A row for pictures is in `help/join` once more (`73d7280f9`, only with `VANSHOW` set) and has to go out before landing.
- **T18** The browser version on one line with `main`: `help/webjoin` (its `docs/WEBJOIN.md`), with it whole far crowns, players' own heads, people through doors and at tables. The headset (PC): branch `claude/vr`.

## Y. Waits for a yes, because it changes a look that is known

Each stands behind a switch that is off, or in a branch of its own.

- **Y1** Lit windows after dark as rooms with warm and uneven light instead of flat cold oblongs: switch `nightrooms`, `99f33d658` on `help/nightwin`. Seen in every night view.
- **Y2** Glow of the city on the night sky, and the red and orange of a clear sunset instead of a pale grey violet: switch `evening`, `05652647e` on `help/sky` and `help/nightwin`.
- **Y3** Clouds with form under a grey sky as in oct23 1488, instead of an even grey: `NEUTRAL=1`, on `main` since 30 December (`044e40f69`).
- **Y4** Shade under a clear winter sky that is not nearly black: switch `openshade`, same commit as Y2.
- **Y5** Car paint less matt and cloudy beside sharply mirroring glass: three variants in `3636997fc`. The shapes of the cars are settled.
- **Y6** Rooms of shops a stop lighter by day: switch `shopday`, `621bd4cda` on `help/nightwin`.
- **Y7** The grey afternoon of the start has its lamps lit; without them the light on Broadway would cost about 1 ms less and the picture would change a little.
- **Y8** Teeth at the edge of the shade on cars: the wide shade of the rooms used outdoors cures them for .6 to .8 ms at 3840 x 2160 (branch `car-light`, `48e9bc674`, local; `sunShadow` returns `sunSoft` always, least width `mix(c == 0 ? 1.7 : .9, 1.9,`). To be measured on a Mac first.
- **Y9** Tones of paving and steps are about half of what brick and granite have in life (Low Plaza's brick .078 .030 .026, granite steps .17 .11 .08), so the ground throws back too little light. First compare sun and shade on one material in films of a clear day; the paving of 2026 (`f0e5e272d`) came after these numbers.

## N. Left over from the night before the launch (1 January 2027)

Free to take. Coordinates in the metres of the world.

| | What | Where |
|---|---|---|
| N1 | ~~Philosophy: the elevator stands behind a pilaster and the skirting crosses its door~~ Done 2 January: it stands free between two pilasters, `proudLift` comes before the skirting (Kent too); signs whose letters ended where their middle should be put right in six houses | inside, (107.6, -44.6) |
| N2 | Uris library: the ceiling is darker than in the photographs | inside |
| N3 | Avery and Mathematics: rooms not looked at from close by | inside |
| N4 | Hamilton's hall: still brighter than meant, and not seen through the open door | inside |
| N5 | Posters changed in the source ("Fall", "7:30 pm") show with the next bake of Lerner, Lewisohn, Broadway Residence and Dodge's gymnasium | inside |
| N6 | The elm with striped bark and a seam | (47.2, -19) |
| N7 | Three Way Piece: its surface is too even | on the Law School terrace |
| N8 | Carman's brown brick is darker than in the films | Carman Hall |
| N9 | ~~Dividers that end open~~ Looked at close by on 2 January: both flush strips run up to the corner of the pylon's base, as does the fence's kerb; nothing to do | (-118.6, -113) and (-118.6, -96.9) |
| N10 | Pictures of 20 to 29 ms now and then while one walks or jumps, 27 ms when the season changes; cause not proved | campus |
| N11 | Revson Plaza, the bridge, East Campus and Wien from the ground: no pictures this night | around (150, -25) |
| N12 | "Thin high clouds" draws thick white banks | sky, preset of the menu |
| N13 | Snow: the edges of the kerbs stay dark (part of S20) | College Walk, from (-60, -104.7) looking east |
| N14 | Three street lamps still stand in tree pits, no free place near | (-144.6, -634.1), (-326.1, -437.7), (-342.9, -126.9); list: [flags/LAMPS.md](flags/LAMPS.md) |
| N15 | Three parking posts stand close together on the median | 113th Street |
| N16 | 15 lamp entries of `assets/world/moves.txt` no longer match, for the lamps have moved; they were small pushes | `assets/world/moves.txt` |
| N17 | Not looked at this night: 115th and 119th Street, Barnard's west side, both parks | |
| N18 | Tote bag on a broad figure: its straps sink into the shirt and two tips stick out (`person ... summer6:322`, `face walker:322`) | `personTote` |
| N19 | ~~Round glasses: the temples stand off the ears~~ Done 2 January: `earSit()` finds the ears of each head, the arms go over them and down behind (`src/ownhair.h`); the small picture in `web/portrait.js` still has the old arms | people |
| N20 | Milstein, foot of the east front: two slits through which the sky shows, 0.3 x 1.3 m at (-199.4, 60.6, 39.2) and 0.6 x 0.8 m at (-200.4, 52.4, 38.6), below the floor. Cameras: `-198.30 53.38 1.66 99 -27 60`, `-197.67 52.77 1.66 -173 -56 60` (1 January). Looked at in pictures on 2 January from both places: a closed bed of chips with bushes on it, no slit to be seen; only `--holes` finds them. Not urgent: find out first what the test leaves out there. | barnard |

## W. Seen on every walk

- **W1** Heights round Low Library: steps and plaza 0.15 to 0.46 m too high (no. 51). Table below; needs a new cook and a new bake.
- **W2** Leaves and beds whitish for two pictures after one steps out of a house (found on 31 December): plants that are uncovered anew have no past yet. `shaders/taa.frag` and what `spoil()` throws away; compare `8c685fa3f`.
- **W3** Thin things dissolve and shimmer: bare twigs become dots, wires, chains and far railings crawl while one walks (no. 42). `shaders/taa.frag`, `shaders/skytree.frag`. The haze of bare crowns (`95d1e533f`) has cured part of it. To be judged in moving pictures only.
- **W4** Pulitzer's oak doors on the south side: the winter film shows them dark brown, greyed and worn at the panels, but no picture of ours in their present tint (27 December) lies beside it. To settle it: ours at the film's camera (tour 1906, grey sky), and a daylight photograph from the plaza with a door and the stone beside it. Kent's crest was measured and changed on 31 December (`e99df9a74`), not looked at yet. Buell's brick was measured too (more orange than ours), but the change (`cae933857`) was taken back until a pair of pictures has been looked at; the pair to look at is 17 November 2026, 12:07, from (-5, -208.5) looking north.
- **W5** People from near, left after `help/webjoin`: a gap at the hip when legs are crossed, puffy shoulders; shirt or skin through the cloth at the armpit and beside the lapel, a jagged notch of the lapel, a small black corner behind bare shoulders, collars that stand off; hoods as a round roll, weak folds at the elbow; too many people for the budget on plaza and steps, feet at the sundial 4 cm deep; hair on the crown sandy in low sun, very dark eyes nearly black at 4 m, orange dots of light in the shade of the neck, a checkerboard at hems and fingers, a hem's shade on bare legs in steps; twists lighter in the sun than close by, an eye that shows through its shut lid on one head, heads never looked at under caps; whether small earbuds are worn was not found in the source (headphones are).
- **W6** The pears before Earl Hall on 11 April: no fault of the tint, which is pure white already. Seen from the middle walk the row is right (mean .41 .40 .36 of the sunlit limestone; photograph .42 .41 .30); drawn in from nearer (20 degrees of view) the same trees stand at half (.28 .24 .20, brightest flowers .72 against 1.14), the lower crowns worst. So it lies in the shade inside the crown of the finer version. To settle it: both views from one build, after `40def460b` which made these trees lower. `src/trees.cpp`, `src/seasons.cpp`.
- **W7** Lawns in the spring sun: changed on 31 December (`youngSun`, `FRESH` in `shaders/lawn.glsl`; `TRYDEFS=OLDLAWN` brings the old state back), measured in a drawing of the lawn alone, **not looked at in the world yet**: 11 April 2026, 11:48, south of Earl Hall looking north-west, and 16 April, 13:07, north of it looking south. With the sun behind the eye the lawn is 2.7 times as bright as before, against it as before. Measured beside the brick walk in the same sun (green, linear) photographs have .75 with the sun behind and about .5 to .6 against it, ours had .3 and .57. That ours stood at 1.0 of the limestone against the light and the photograph at .52 is not the lawn's doing: that wall lies in the shade, and the sunlit walk beside it is as much too bright against it (1.7 times the wall, photograph about 1.1). What is left there belongs to the light in the shade or to the exposure. Found on the way: on the day of the walk (27 December, clock not free) single blades get a share of the sun above 1.5, which `light.frag` takes for a leaf of a crown. Right within a fifth: 17 November in the sun (.39 against .46), 23 November under a grey sky (.10 against .11). Unclear: 9 November under broken clouds (.24 against .48), one photograph whose sun is not known. Not measured again: film 1088, 1434, 1448, 1540 (REALISM 1). Trodden corners, short cuts and hedges with worn gaps on campus are missing (no. 23, 24, 63). In the second half of April a pale grey veil lay over lawns near flowering trees: every blade 3 m away and farther took the colour of the fallen petals (since `cd89d3002`). Now one in 25 does (`LAWN_PETALS`, `TRYDEFS=OLDPETALS`), measured in the same drawing, not looked at in the world yet. A second grey veil lies towards the sun from some 3 m on, wherever no petals fall (20 April, 10:00, lawns west of Low): there the blades carry the slope of the ground and mirrored the sun like one sheet. `youngSun` takes most of it away, `sheet()` in `shaders/light.frag` the rest (`TRYDEFS=OLDGLEAM`; 25 March to 9 June only, hedges and ivy that lie level included). In the world the gleam was several times as strong as in the drawing; why is not known, so look at it there first.
- **W8** Shop windows and signs: goods in even rows, projecting signs a white line when seen edge-on, brass posts of canopies that hover (P6 numbers 15, 48, 75, 95). `src/shops.cpp`.
- **W9** Pavements where the corners of the survey meet: no dropped kerbs at 119th and 120th Street and Morningside Drive, driveways do not lower the kerb, pits not cut into the grid, slabs that change tone in the middle at 113th Street and Amsterdam Avenue; pavements at (149, 190), (149, 308), (149, 345), (275, 222), grid at (82, 466) and (-61, 464) that does not follow the bend.
- **W10** Paving of the side streets: spikes of 3 to 6 m in the pink surface beside Manhattan School of Music, (-158, 416) and (-158, 431); joints that stop in the middle of a slab, views 111N08g, 111N09a, 111N09g, 112N06a ([P6.md](flags/P6.md)). Both probably went with `9acf2f845`, `cdddb4dca` or T2; nobody has looked.
- **W11** Light spots under trees: round and soft, larger under tall trees, moving in the wind (no. 12; film 390, 430, 1340). Not proven to be there.

## S. Seen at a second look, or in one season

- **S1** A long hard curved edge in the reflection on the floor of Lerner's lobby (31 December). `shaders/inside.frag`, `shaders/mirror.frag`.
- **S2** Lerner from outside: mirror of the trees and of Furnald, ramps and people behind, slightly uneven panes (no. 18; film 176). Glass and ramps are built (`e64c91bee`, `580cbd01e`); the whole was not compared since. The planter before it stands without its small tree (REALISM 6; film 188).
- **S3** Pupin's porch: milky glass with streaks where the film is dark and clear (kid 956). Its rooms and sides are right since `485217b37` and `6248d1996`; the glass was not compared again.
- **S4** Three orange cones by the wall at tour 648, one at (-158.7, -93.7), and the post on a cone at (-96.2, -143.7): `cl_cone` in `src/area_clutter.cpp` lines 206 and 574. None are wanted.
- **S5** Furnald: black crowned wall lanterns at both sides of each arch and the name in bronze on the wall (kid 2672, feb21 1772); damp stains fainter than in life; glazing of the arched windows patchy.
- **S6** Hamilton: cartouche beside the portico smaller and plainer than in life, windows pale where the film has clear green glass (feb21 1334). Portico, seal and dormers are done.
- **S7** Colours: Pulitzer's west gate amber where the film is black (feb21 1656); herringbone before Pulitzer and Furnald more purple than orange red (feb21 1632); Computer Science at sept 1614 with pale blinds; deck wall of International Affairs lighter and redder than sept 914; Schapiro more beige than kid 910; Philosophy Hall and the cathedral's stone too light; a white roof edge at 122nd Street; the corner of the hospital by (148, -352); terrace door and stone of Uris at dusk; plinth of Alma Mater a little pale; pillars of the arcade at tour 556 with clouds that have straight edges.
- **S8** Kent's ramp wall: speckled where the film has broad brown clouds and veins (kid 1794).
- **S9** Brick with dark damp joints in shade and beside beds, tracks of carts, roots that lift it round trees (no. 1, 53). Dust in the joints and the hollows are done.
- **S10** College Walk's long steps: cloudy grey and white veining, darker where people sit, moss in cracks (no. 8). The tone is right since `21d8687cd`.
- **S11** Amsterdam Avenue: the double line more orange than ours (no. 46), its asphalt a third lighter from the air than in the film.
- **S12** Revson Plaza and International Affairs: leaves of the long bed smaller than in life and too dark in sun (sept 744, 764); trees in the court of Wien Hall too yellow and thin (sept 904 to 920); roses by Casa Italiana twice too large (sept 994); shrubs on the steps of International Affairs should hang over the wall (874, 882); its steps lack the long cracked joints along the treads (882); white salt blotches like spots of paint (tour 1196); white spark on the edge of the planter; Three Way Piece without its scored surface (sept 796).
- **S13** Mulch and planting near Low: tufts of green between the leaves (tour 304), a holly from the ground where a ball stands on a stem (tour 214), rings of mulch too wide (tour 420); red leaves in winter on the tree before Pulitzer (feb21 1632); conifers of the Law plaza far too large (kid 1918); the shrub near (-60, 130) with large flat yellow leaves in winter; the bed between Butler and John Jay like dry leaves (REALISM 12). For all: look first, the planting was made anew on 29 to 31 December.
- **S14** Plants still missing by kind: maples of two or three thin stems before Lewisohn (no. 48; film 1564), purple smoke tree and ivy in the steel tubs along Kent and Philosophy (no. 50; film 700).
- **S15** Bicycles lean on the posts beside the bed north of Uris in films, ours stand empty; a round table among the benches by Low's east lawn (drone2 390); a holly, hedge and trees at the foot of Low's north wall (kid 1278).
- **S16** Pale brick reads as plaster from across the street (`M_BRICK_PALE`, blended half way to its mean in `shaders/gbuffer.frag`), and shows equal bright crumbs near the eye (P6 number 93). Repairs in brick: patches of newer brick or of black resin off Revson's bridge as well (no. 3; film 950, 1010). On the bridge they are there (`resin()` in `shaders/paving.glsl`). Whether Van Amringe Quadrangle has its running bond (no. 9) was not checked.
- **S17** Butler: green cast of the north wall in the shade only halved, damp stains at its foot weak (0.2, -206); terrace slabs of mixed length with a faint polish (no. 10; film 250). Quieter slabs since `9c482c144`.
- **S18** St Paul's porch: thin joints between drums, tooling on the shafts, cracks and veins in the marble floor.
- **S19** Mudd: its terrace door and lobby by day are right since `481c2e139`; small dark chips on the wall beside its street door are fewer since `58fe5b7c9`. Look once, then strike.
- **S20** Snow, small: dark dashes at the joints of granite slabs; one white rounded tile per stone on the coping by the Law School's lawn (128, -60, 50.05, looking 8, 14); a ragged dark strip along the kerbs of raised lawns near (6, -100); torn sheets off a hedge at (25, -30); the plaza fully white while the great steps are bare; pavements of 112th to 114th Street bare while the next are white (P6 number 78).
- **S21** Night: the light of street lamps ends in a straight line on high walls (P6 number 76); a lit doorway at Butler's east door at dusk (tour 1594 to 1682); round spots of light on the paving above the street lamps of 118th Street.
- **S22** Cars: teeth on the sill where the sun only grazes it, hard patches of light from 38 m on, a faint weave on bonnets far off, spikes in the mirror of a white SUV's rear arch by the underpass, the block-shaped edge of the band of sun on the road. The same few models and greys come again and again.
- **S23** Brooks and Reid, Barnard: second moulding of the stone base and the porch with quoins at x -185 are missing; the street windows were not measured. Do not take heights from tour 16 and 18 (half a metre too high there).
- **S25** Holes and loose plates: `-467.39 -455.89 1.66 57 -48 60`; `-324.66 -122.72 1.66 37 -14 60`; `336.80 418.50 1.66 -86 -56 60`; plates at (-371.5, -111), (-121, 707), (-121, 722); a sliver at (-332.5, -280.2) (31 December); a pale line in the court on Claremont Avenue (31 December). `help/parks` has the first six. Small ones of 1 January (`--holes quick`, each seen from two places): `320.26 -139.14 1.66 88 -69 60`, `309.83 145.83 1.66 -65 -43 60`, `-147.77 392.60 1.66 0 -9 60`, `-468.65 -452.90 1.66 80 -5 60`, `318.23 62.85 1.66 122 -35 60`.
- **S26** Cathedral close and round it, 110th to 116th Street: what is left of the 22 finds of [P4.md](flags/P4.md) that failed before two judges on 26 December. The large faults named here until now (stone of the Town Building and of Diocesan House, glass wall of the transept, hump in the plaza, kerb and hydrant in the drive, ground through the retaining wall) were mended on 26 and 27 December. Changed on 31 December (`help/cathedral`), seen in a plain renderer only, not yet by the engine or by judges: both drives where they meet the avenue, walk beside the northern one, plaza of the fountain, railing on the avenue, garden of the tower on 110th Street (P4-17, 33, 55, 59, 60), tree pits (16), covers under posts (54). Left: small even blocks of the retaining walls in yellow and grey without depth in their joints (P4-01, 02, 09) and the pale slabs in the hospital's wall on 114th Street (63), both `shaders/cathedral.glsl`; schist that reads as cut slabs (01, 02, 23, 31), to be looked at again since the rock on Morningside Drive was built anew on 27 December; blurred ground under the leaves of the banks (02, 23, 24); lawns like a carpet with ruled edges (09, 10, 58); torn reflection in the great window of the transept (08); light bake (27, 18); smeared panels and flat awnings of the white building with shops (41); a downpipe behind the windows of the grey house on 111th Street (48); a crate through the red awning at 116th Street (20); lettering at 112th Street (21: said to be mended, look once). The railing on Amsterdam Avenue stands on the line of the orthophotos since the same day (x 146.5; it was 150.7), with two ways in to the fountain and a bed between them; in that bed the orthophotos show a pale square of two metres near (149, -511), not built because nothing says what it is. The garden between the northern drive and the steps of the cathedral was paving and is a bed now.
- **S27** Large jagged plates with bark on them hang before the camera at 112N02a (-83, -423.4, looking 12 degrees). P6 number 94.
- **S28** Hashed ends of West 120th Street: hatching pokes through its border at (158, 221) and (212, 220), zebra over hatching at (280, 219); bicycle marks at 118th Street run into the crossing.
- **S29** Steam from street covers on cold mornings; aeroplanes with thin trails (no. 16, 17). Not begun. Aeroplanes are heard already.
- **S34** Ivy far too dark, nearly black, on a grey day: single tufts on the grass of Morningside Park (`parks2_ivy overcast 449.5 -218.6 1.5 -90 -45 60`), the tubs by Lerner and in the chapel court (`pl_flag67 overcast 5.077 155.257 48.771 1655.757 -32.841 31.253`). In that second view the pale paving beside it also burns out to plain white.
- **S35** No shade where a trunk meets the lawn in the parks, so it looks set down on the grass: `parks2_rim overcast 394.6 -436.3 1.66 60 -35 60`.
- **S32** Subway: false stripes on the mesh of the tall turnstile at the left, from (-134.35, -71.9, 38.35).
- **S33** Walk along the northern drive of the cathedral close, one step down of 46 cm from (144, -482.6), heading 356: probably a false alarm (1 January, from the data, not walked). The walk starts in the pit of the pin oak at (143.26, -482.45), so very likely on its guard, and the ground itself is smooth all the way to (200.8, -486.6). Left: a slit of 0.5 by 0.1 m at (-136.7, 392.6), seen from `-149.15 392.20 1.66 2 -8 60`.
- **S30** Life: people on lawns, with books and laptops outdoors (no. 36; steps and benches are done); voices of hawk and gulls, a hawk that sits or eats, barking, dogs that meet, more breeds, a dog run (no. 37); small service carts in the passage under Fairchild.
- **S31** Miller Theatre: lettering of the sign thinner and brighter, a run of rust above the arch. Fairchild: groups of three to eight tiles a shade darker or lighter. Milbank and Diana: see A3.
- **S36** Spots of sun high on the walls of rooms with coffered ceilings (seen 1 January 2027 in Avery's entrance hall at 12:15, above the door and beside it). In the sun's shadow map ceilings are lifted by .25 to .60 m (`uLift` in `shaders/inside.vert`), because the storey above has windows and no floor. Only faces that look down are lifted; the upright sides of the coffers stay, and between ribs and panels a slit as high as the coffer is deep stays open. Found by following the sun back from the spot, not by trying. Proposed: lift upright faces too where a corner lies between .25 m below and .1 m above the top of the room (`uLid`); that also closes the gap above the walls. Look afterwards in the whole world, also at rooms whose windows reach up to the ceiling: their heads must not open. Houses whose rooms have such ceilings: Avery (entrance hall, library), Butler, Philosophy, Pulitzer (entrance hall, World Room), Havemeyer, Low (vestibule, corner halls). Which of these rooms lie below a storey with windows was not gone through house by house; only Avery's entrance hall was seen.

## C. From close by, or where few go

- **C1** A black smudge on the pale strip at the foot of the stone blocks at (-17.8, 145.9, 47.79), seen without sun in every season; a new sky map gives the same mark. Next: write out what its rays hit. Blotches on the strip round the reading room of Uris and a smudge in the mulch by Pupin's door were named with it and never struck. A soft black patch on the lowest tread of the stair east of Uris (REALISM 3) is of the same kind: baked light.
- **C2** The bounce light was baked with the summer's umbrellas and tables standing: winter ground beside them a little dark. Goes away with the next bake (`season` in `src/bake.cpp`).
- **C3** Paving, single places: (58.3, -8.7) a notch of 13 cm; (70.3, 15.2) no film shows it; (-40.3, 123.9) and (53.4, -260.9) not looked at; five slabs of dividers in the plane of their bed (`src/area_edging.cpp`); a brick border along Broadway's kerb that ends at y -86.7 without a reason; the path to Earl Hall (-56.4, -43.2) changes its width (sept 1698); the path at Philosophy poured grey, pebbly in feb21 1132; the kerb at the Amsterdam slope (116.6, -9 to 14) 1.2 m inside the fence (tour 960); College Walk's flush stone a brick's length further back than the lawns' kerbs (`HEX_S` in `tools/campus_layout.py`); Dodge's terrace a patchwork (-55 to -51, -62 to -88), a tent covers it in films; the Amsterdam gate's concrete ends in a straight line; a blurred seam where two herringbones meet beside the open wall end by Lerner; sixteen ends that no film shows (`python3 tools/ends_check.py --list`), seven slab faults (`python3 tools/paving.py assets/world`).
- **C4** Foot of the ramp by Journalism (-46, -121): ramp and brick lie at one height and flicker. The ground of zone `south` reaches under the stones (`src/area_southwest.cpp`). A notched edge of the pavement at Journalism's corner (-119, -121) was levelled on 31 December (`ff0ae5978`); a ledge of 10 cm behind the fence at Hamilton (117.9, -210) is left.
- **C5** Stone: landing of Lerner's door (-55.3, -196.5), two tops at one height; gaps in the coping of the curved wall east of the chapel and a stub through its end pier (112.8, 2.4); kerb steps at (74.9, -9.7) and (-45.3, -174); a moulding without a direction at (-62.9, -253.8, 86.2); hair cracks at (73.4, -186.9) and (73.4, -144.5); thin slits in the copings of sitting walls; opened joints in copings (no. 61); a sliver of daylight at Fairchild's soffit and a light across its joint.
- **C6** Marble Goetze bench: gap under the end, crude scroll. Curved bench north of Uris made of a few straight pieces, a crease in the handrail there, a pale disc at the foot of the lamp. An iron hoop fence that stands in the walk; the notice on the glass of the Northwest Corner Building as a grey board; parking meters without seam and lock behind; the booth on East Campus' plaza with a top like raw plywood. Rolling Bench at Grant's Tomb: trees grow through it at eight places, e.g. (-347.8, 469.7), (-392.3, 441.5).
- **C7** Things that stand in others (`--clips OUT.txt`, 239 left of 916 on 27 December): bins at (43.3, 36.5) and (43.3, 35.0) with an edge on the kerb, 61 tables indoors that reach over an edge, 23 bins in back yards, three back courts with holes in the ground, benches of Morningside Park set twice. The same for joints: `--closed FILE` listed 2340 open bodies and 1130 joints, not sorted.
- **C8** Rock by the cathedral: scraps of rock and leaves at the foot of the retaining wall (351, -477 and -487); a hollow wedge behind the low wall (360, -479, `closeRocks` in `src/b_parkway110.cpp`); shreds of the old maker at x 366 to 370, y -532 to -512; edges rounder than schist from half a metre; the brick path that ends in a leaf bed (320, -474).
- **C9** Small distortions (no. 52 to 65), left over: traffic lights out of plumb, putty of uneven width, gutters that sag, lids ajar, banners with a curled corner, dips where water stands.
- **C10** Backs of the houses west of Claremont Avenue from the closed court (-295, -10): the moulding of the front runs across the rear windows, a black strip at the corner (no. 66, `crown()` in `src/area_blocks.cpp`).
- **C11** Union Seminary: the walled terraces at (-204, 254) and (-181, 254) are bare sheets (`src/b_union.cpp`, `court`).
- **C12** Grant's Tomb: a hairline slit at (-372, 471), 2 m up; the broad west flight is read off the survey alone, a photograph from (-405, 405) would settle it.
- **C13** Barnard's forecourt: sign (-172.7, 4.5), lamp (-173.8, 6.4), two blue bins (-178, 10.4), manhole lids.
- **C14** Contact shadows of grass, chairs and railings (no. 40); saw-tooth shade under sills (P6 number 92); teeth in the shade of umbrellas in low sun; a leaf above a walker that bites a piece out of the walker's shadow; a pale gap in the head's shadow on the lowest tier.
- **C15** The elm north of Lewisohn's door: a mossy root and a ring of bare earth (no. 49; film 1548). Its shape is there (`leE` in `src/tree_shapes.h`).
- **C16** Not looked at closely since they were listed: underside of the deck over Amsterdam Avenue, 118th Street below it, the lane by Casa Italiana, night, rain and snow on campus as a round of its own. To settle with photographs of 2025 or 2026: drums at the wall of East Campus near (230, 5), the bench by the round stair on Ancel Plaza, benches beside Pulitzer Hall, a kerb or pedestal at sept 1724, the low house of the close (about 293, -478), the colour of Wien's two low tile roofs, planters by Avery's north-west corner (kid 1240), the bed west of Low's stairs (x -26) with a pale kerb of .28 m.
- **C17** Street doors of which a leaf is missing, so that it does not turn (the cut of 31 December and the one before it agree): Carman Hall (-54.5, -250.2), the plan has one leaf, the front has no door of its own there (`src/b_lerner.cpp`), so nothing is cut out (how it looks when one walks in was not seen); north door of Dodge at (-91.4, -71.5) and the Dodge Fitness Center's (-51.1, 119.5), one leaf of two: the other is not found because the front is made with it standing open (`sideDoors()` in `src/area_dodgenorth.cpp`; `src/area_dodgegym.cpp`). Next: a picture of each with both leaves used.

## A. From the air

- **A1** The white tower near 125th Street (`src/b_tower125.cpp`) far too bright under a grey sky (drone2 262).
- **A2** Uris's low roofs with growth spread too evenly (drone2 304, 324), pale scaly flecks on the black front roof (`shaders/deckroof.glsl`, look there first), the attic's north side not looked at.
- **A3** Milbank's ducts not true in their run (greenhouse done in `3f6cbe983`, not looked at); Altschul's bands without the darker weather marks (drone2 262); Diana's front more orange than in December.
- **A4** Pupin's plaza bluish and dark where drone1 178 is brownish; a patch of soot on the roof of its porch (drone1 186); windows of Uris's tower with too much contrast, houses mirrored in its panes like cut paper; lower blue band of Computer Science too rich; Low's inscription too easy to read from afar; Buell's gable vents without green copper cheeks; St. John's and Riverside's walls blotchy; John Jay with fewer pale blinds than the film.

## E. Engine and speed

Numbers for an RTX 4000 at 2560 x 1600, see "Speed test" in [TECHNICAL.md](TECHNICAL.md).

- **E1** The surface shader is the largest item of every frame (3 to 4 ms of 11 to 13) and has no single heavy part. Left to look at: fetches along slanting ground (16 times) and small triangles.
- **E2** `light.frag`: `rounded()` .3 to .4 ms, `contact()` .3, `giNear()` .3, `sunNear()` .2.
- **E3** On a Mac not measured: `EARLY=0 ./build/morningside --bench`, the kept world at the start, Y8.
- **E4** Reflections of moving things in puddles and glass outdoors (no. 41). Indoors people stand in the mirrored panes since 29 December (`d25e5901c`).
- **E5** The eye that adapts from deep shade to sun a little slower, without pumping (no. 15). At doors it is done (`e9fbc9ba0`, `c61f4ac5a`); outdoors not looked at.
- **E6** Sun glare and small ghosts of the lens as a choice in the menu (no. 14). Not begun; the brighter, softer look of a phone's film is in the menu.
- **E7** 350 ends of mouldings with other triangles between their corners, 270 rays that meet the ground from behind (`--stone FILE`), nothing visible at the four looked at.

## Heights round Low Library (W1)

2017 lidar, all last returns, x -12 to 12, good to 3 cm. The foot is right, each flight rises too much, and the faults add up. A change moves Low's base, parapets, ramps and the plaza's furniture. The numbers stand in `tools/campus_layout.py` (`Z_PLAZA` and its neighbours) and are unchanged on 31 December.

| place | lidar | ours | too high |
|---|---|---|---|
| College Walk at the foot of the long steps (y -90) | 41.73 | 41.74 | 0.01 |
| plaza at the head of the long steps (y -85) | 42.99 | 43.15 | 0.16 |
| plaza at the foot of Low's stair (y -62) | 43.35 | 43.50 | 0.15 |
| landing half way (y -56) | 44.79 | 45.09 | 0.30 |
| terrace before the portico (y -47) | 46.20 | 46.52 | 0.32 |
| floor of the portico (y -31) | 49.89 | 50.35 | 0.46 |

Rise of the flights, lidar / ours: long steps 1.27 / 1.41 m, lower flight 1.43 / 1.59, upper flight 1.38 / 1.43, portico 3.65 / 3.83. Treads 0.14 m in the three lower ones (9, 10 and 10 steps), 0.15 m before the portico (24 steps; ours has 26). The ground round Low, ours above the lidar: west (x -44 to -36, y -60 to 50) 0.24 to 0.35 m, east (x 36 to 50) 0.21 to 0.36, north (y 36 to 48) 0.10 to 0.33, south (y -82 to -62) 0.13 to 0.29. From x -46 westward it is right within 0.05, so the walk there climbs 0.25 m in 4 m that is level in life.

## Settled: not to be done again

- Stripes of the mower: no film shows any ([TREES.md](TREES.md)).
- hole1 (118.88, -83.55) is none: the bridge stands a metre from the Law School's wall and one sees the sky between.
- Dark openings in the copper of John Jay, Hartley, Wallach and Pulitzer are real (drone1 142, 150). Green lamp posts by Fayerweather (96.5, 48.1) and (96.5, 52.6) are real. The round things in the chapel's apse are dishes of stone.
- Butler's east door: the black ramp of winter 2021 is not built, the autumn film shows the steps free. The jet of water before Computer Science is a broken sprinkler.
- Butler's terrace wall is darker than in films because the telephone lifted the shade; our light there equals the traced one.
- Shaded brick has the red of the films within 1 per cent; pale stone is about 5 per cent too yellow, too little to touch every wall for.
- The wall at (75, -141.5) and the terrace wall before Butler: the same, no fault of the light.
- Drawing the depth of all of the still world beforehand (`EARLY=2`) is slower. Sines and cosines saved by turning one vector gave nothing.
- Things that carry `bounce(...)` near a lit room glowed because the same mark means a lit set behind glass; undersides are excepted since `718b6f8b6`.
- Other raised lawns whose kerb is lower than the turf: `"bed":true` in features.json, and the place in `RAISED` in `tools/paving_plan.py`, or the next laying takes the word out again. A new join of kerbs on Riverside Drive needs one line in `src/area_kerbjoins.cpp`.
- Trials of shaders: the line `shaders DIR` of a film reloads only those of panes and mirrors; for the others set `SHADERS=DIR` from the start.

## Done

By date, with the commit that proves it. Details stand in the commits; before 31 December 2026 this page told them at length.

| What (no. in older lists) | Date | Commit |
|---|---|---|
| Bench boards out of line (57) | 25 Dec | `4d40f7cb1` |
| Kerbs stone by stone (55); wedge of kerb by Broadway | 25, 28 Dec | `96dc10e5e` and later in `src/kerbstones.cpp` |
| Posts, bins, chairs, crooked shades (56, 59, 65) | 25 Dec | `9163b7851`; slats and curtains `01753772e` |
| Stone strips, inlaid stone, brass and glass lights, signs, book return, perforated rail, marks on Amsterdam Avenue (5, 6, 7, 29, 31, 33) | 24 Dec | `370ab1754` (r4-signs), `9aa331c5b` |
| Three kinds of campus lamp (32, 47) | 22 to 24 Dec | `2beda3f4f`, `32fa16201` (r4-lights) |
| Beds month by month, green umbrellas (21, 27); borders below Low Plaza plant by plant | 24, 30 Dec | `5ab9eef10`, `424e685d3` |
| Hedges with needles, closed ends, one outline at every distance (23); tubs (26) | 24, 29 Dec | `52aeb87c1`, `159f5fdd4`, `ec8e8df4b` |
| Dodge's north front and its lit rooms (20, 30) | 24, 25 Dec | `14dafefa3`, `9adbb47ff` |
| Tables by International Affairs (28) | 25 Dec | `06405d807` (revson-sipa) |
| Squirrels, bees, single leaves, hawk, gulls, dogs (35, 37 in part) | 24 Dec | `1354fcdb5`, `4324180d3`, `45dcfeb64` |
| Fallen leaves are curled sheets (25) | 25 Dec | `3b2902ad8` |
| Settled slabs (52), panes out of plane (60), brick that waves (61), slates and copper sheets (62), ruts (64), dents (58), all in the light and not in the mesh | 25 Dec | `34e825992`, `afca4e633`, `4727f93cd`, `cdb60b629`, `f29b95b3b`, `627bed0bd` |
| Raised sashes in the old halls (60) | 25 Dec | `a68be84f6` |
| Low's steps start on the brick, Alma Mater's block level, head of the lawn steps, dome's conductor | 25 Dec | `99b8d0fd0`, `8a1fccb3f` |
| Computer Center's door, passage and lamp | 25 Dec | `49658b3fe` |
| Ramp to the plaza north of Uris | 25 Dec | `8a0fb64a8`, `e1ee39ecf` |
| Pavement of Riverside Drive y 640 to 700, tree pits by International House | 26 Dec | `cdddb4dca` |
| Sheet of snow before International House, torn line across the cathedral's drive | 26 Dec | `f0c53c922` |
| Lights and edges of the first six sweeps beside the films (Low's steps, St Paul's porch, Revson's kerbs, Hamilton, Pulitzer's doors in oak, Butler's wall, north courts) | 27 Dec | `8a44d2dcf`, `92b3dc9f9`, `fd41f10ab`, `32b204dde`, `7ea8eed1e` |
| Garden at the round north end of Uris Hall | 27 Dec | `c4494416a` |
| Rock bank above Morningside Drive as one closed sheet | 27 Dec | `7580dabd7`, `85707b943` |
| Kerbs of Riverside Drive at eight corners; Grant's Tomb's west flight | 27 Dec | `de7db4635`, `f7d7eeaa7` |
| Campus roofs from above; copper without lone dark sheets, Buell's slates grey | 27, 28 Dec | `2a380fe12`, `2e0452489` |
| Vehicles across a kerb moved to the roadway | 27 Dec | `d6210510c` |
| Paving meets at the same height at every gate | 27, 31 Dec | `tools/level_joins.py`, `ff0ae5978` |
| Clothes of the crowd; ages; player's jeans; knees and shins; sleeveless shirts; no two friends alike | 27 to 29 Dec | `0e49b7690`, `273705782`, `3f4bf4023`, `ce8761323`, `ac027eb00`, `b286b6bbc` |
| Umbrellas higher, friends apart under them | 28 Dec | `6e62ee4f8`, `a1508f35f` |
| Low from the north | 28 Dec | `1ba3090fd` |
| Barnard's forecourt; brick of the chapel, Avery and Fayerweather; Butler's book returns | 28 Dec | `9c482c144`, `bae9f660b` |
| Fayerweather's south door; two pots before Computer Science | 28 Dec | `828f36bdc`, `e393c8ccc` |
| East Campus in pale grey brick | 28 Dec | `cba1b9435` |
| Holes from the search: Morningside Park, yard at (-220, 310), 13 seen by people, a second list | 27, 28 Dec | `0ff763f0c`, `bf02d840b`, `459ebdf76`, `f5361ec65` |
| Light over a roof no longer reaches the ceiling under it (green band in the underpass) | 28 Dec | `727914cfc` |
| Glow under Fairchild's lobby, and its cause | 27, 28 Dec | `763a50bc2`, `718b6f8b6` |
| Bare crowns have an outline | 29 Dec | `95d1e533f` |
| Light through leaves (11) | 29 Dec | `e30d8061c`, `30b90ae28` |
| Every tree its own date in autumn (22) | 29 to 31 Dec | `3f754e565`, `72a483064`, `cd89d3002` |
| Joints half full of dust, one tone to a path (1 in part) | 28, 29 Dec | `a059e371a`, `53b3b8c17` |
| Hexagons neutral grey (43), lower steps of Low Plaza grey (44), sundial, tiles of Fairchild | 29 Dec | `038b3e04a`, `21d8687cd`, `e6f08e20b`, `9066e24ff` |
| Flags hang, flap with the wind (34) | 29 Dec | `71be2fac7` |
| Mudd's lobby no longer white by day | 29 Dec | `481c2e139` |
| 114th Street gate by John Jay | 29 Dec | `e64c91bee` |
| Lawns with a grain at every distance (24 in part), half the brown in December | 29, 30 Dec | `30ea76b53`, `a21f85996` |
| Dark under cars without a grid of dots | 30 Dec | `0f654623e` |
| Pavers of Revson Plaza (4), Casa Italiana's roof | 30 Dec | `39e27b257` |
| Brick of fourteen halls, pale grey kerbs on College Walk | 30 Dec | `8947f87a5` |
| Shadows of people far off | 30 Dec | `15fc84fb9` |
| Glare round bright things a good third of what it was | 30 Dec | `cf74e16e8` |
| Black doors at night show their halls | 30 Dec | `4ccfd1f13` |
| Rooms to walk into: 52 houses, with the chapel, Low, Butler, Lerner, Hamilton (38, 39) | 25 to 31 Dec | `474f24a1d`, `1f009b464`, `9380f9cfe`; [INTERIORS.md](INTERIORS.md) |
| Built world kept on disk | 25 Dec | `src/kept.h` |
| Hollows in brick (2, 53), worn treads (54), lawn edges that wander (63 in part) | 31 Dec | `423534c95`, in help/batch |
| `NEARONLY` with `--shots` no longer crashes in `InsideArt::begin` | 31 Dec | `94b8565dc`, in help/batch |
