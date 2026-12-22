# Riverside Park, W 108th to W 125th: what is really there

Coordinates: local frame (metres, +X grid east, +Y uptown, origin Low rotunda). Heights NAVD88.
Marks: [S] surveyed/open data, [L] lidar, [P] seen in a photo, [A] seen on the 0.5 ft aerial, [I] inferred.

Files
- assets/world/riverside.json, riverside_z.bin (cooked by tools/cook_riverside.py)
- photos/ + photos/photos.json (64), sheet_photos_1.jpg, sheet_photos_2.jpg
- check/*.jpg: the vectors drawn over the city orthophoto (grid every 10 m, 5 m on the two small ones)

## 0. Why the current park is wrong
tools/fetch_geodata.py asks the city for polygons with within_box(). That returns only polygons that lie
WHOLLY inside the box, so every long shape was dropped without an error. Absent from ground.bin (0 % cover):
- both Henry Hudson Parkway carriageways (14,208 + 14,088 m2) and the 125th St ramp (4,311 m2)
- Riverside Drive from y -700 to 214 (16.8k m2), its west branch y 214..700 (6.4k m2) and that branch's kerb walk (2.2k m2)
- the whole connected park path net, promenade included (22.4k m2), Cherry Walk (5.1k m2)
- the Grant's Tomb terrace (1.7k m2) and every planted island on the drive
Partly absent: Claremont paths (57 % present), east branch above y 640.
Use riverside.json "missing" + "paths" + "parkway", or change that query to intersects() and clip.
Do not do both, or surfaces will be doubled.

## 1. The section, in one line
Drive (28-37 m) -> hex promenade under elms -> parapet and 4-6 m retaining wall -> narrow asphalt upper path
-> steep wooded bank dropping 10-20 m -> level lower promenade at 11.5-12 m (roof of the rail tunnel)
-> second wall or bank down 5-6 m -> courts/skate park at 5-6 m -> parkway at 2-7 m -> Cherry Walk at 2.5 m
-> 5-7 m of tumbled stone -> river. Four terraces and two walls, not one slope.

## 2. Sections, west to east (x ranges; z in brackets) [S for x, L for z]
W 108 (y -690): stone -554..-548 | Cherry Walk -542..-539 (2.6) | southbound -537..-527 (2.4) | kerbed strip -524..-522 (3.9)
 | northbound -522..-512 (3.7) | path -500..-496 (4.7) | skate park -493..-462 (5) | wall | upper terrace -448..-423 (12.0), path -407
 | wooded bank | path -361..-358 (18.4) | wall 20 -> 27.9 at x -350 | hex promenade -338..-333 (28.0) | drive -320..-300 (28.5), planted island -311
W 110 (y -600): Cherry Walk -542..-539 (2.5) | SB -534..-524 (2.2) | NB -518..-510 (3.5) | path -502..-498 (5.2) | courts plaza -494..-462 (5.6)
 | wall 5.9 -> 12.0 at x -450 | twin walks -448..-442 and -436..-424 (12.0) with a grass strip and vent gratings between, benches in four rows
 | path -408..-405 (11.7) | bank | path -372..-368 (16.1) | wall 16.3 -> 28.0 at x -351 (the tallest) | hex -344..-340 (28.0) | lawn -340..-326 | drive -326..-306 (28.6)
W 112 (y -440): Cherry Walk -540..-534 | SB -528..-519 (2.3) | NB -514..-504 | paths -492..-487 (7), -470..-466 (8.2) | wall to 11.5 | path -461..-458
 | lawn | path -440..-436 (11.3) | bank | path -386..-383 (17.4) | wall to 27.4 | hex -364..-360 (27.5) | tot lot -358..-348 (28) | drive -346..-326 (28.3)
W 113 (y -350): Cherry Walk -538..-534 | SB -528..-518 | NB -512..-502 | bank 3.8 -> 11.5 | paths -468..-466, -452..-450 (11.5) | bank 12.7 -> 20
 | path -391..-388 (20) | wall to 27.5 | hex -373..-368 and -361..-354 (27.6) | drive -354..-334 (28-28.7)
W 115 (y -200): paths -472..-468, -448..-444 (11.5) | path -393..-391 (21.2) | wall 22 -> 25.4 | hex -377..-372 (25.5) | drive -358..-338 (26.0, the dip in the drive)
W 116 (y -100): stone -552..-545 | Cherry Walk -544..-540 (2.4) | SB -536..-526 | NB -522..-512 (3.8) | low coped wall x -496 | arcade walk -494..-491 (6.0)
 | ARCADE face x -488 (6.2 -> 11.4) | gravel terrace -488..-475 (11.5), y -140..-60 | path -475..-472 (11.6) with 5 m benches at y -64, -92, -113, -134
 | lawn | bank | paths -430..-424 (16.2), -386..-382 (23.5), -370..-366 (27.5) | hex -357..-352 (28.0), -344..-338 (28.5) | drive -338..-318 (28.8)
W 117 (y 20): path -474..-471 (12.1) | dirt trail -386 | path -374..-370 (26.3) | wall to 31.2 | hex -356..-350 (31.2) | lawn | drive -337..-317 (31.9)
W 119 (y 130): Cherry Walk -555..-552 (2.7) | SB -548..-538 | NB -529..-519 (4.4) | ramp -518..-510 (4.3) | path -452..-449 (12.5) | long stair
 | path -381..-378 (26.5) | wall to 34.1 | hex -355..-350 (34.2) | drive -336..-317 (34.8)
W 120-121 (y 250): NB -526..-515 (5.5) | ramp -510..-502 (8.6) | tennis courts -482..-442 (12.8) | wooded bank 13 -> 36 (no wall; the steepest bank)
 | path -368..-359 (36.5) | west walk -351..-346 | west branch -346..-334 (38) | large planted triangle
W 122 (y 400): NB (5.8) | ramp -498..-492 (14) | bank 15 -> 37, x -472..-422 | west walk -420..-414 (36.7) | west branch -414..-403
 | granite forecourt -403..-342 (36.7 -> 39.6) | lawn | east branch
W 123 (y 455): ramp -496..-490 (14.5) | lower walk -446..-443 (31.5) | shelter -440..-431 (floor 35.8) | west walk/branch -426..-410 (35.6) | tomb terrace -392..-345 (40.0)
W 124 (y 600): Cherry Walk -568..-563 (4.6) | SB -561..-549 (4.5) | NB -542..-532 (6.8) | OPEN RAIL CUT -524..-514 (5.9) | ramp -498..-491 (10.4)
 | bank to 33.8 | west branch -445..-426 (33.7) | Claremont knoll 38 with path -398..-390 | east branch (36.5)

## 3. Parts
Drive [S,A,P]. Asphalt, 20 m between kerbs, warm-grey and patched. South of 116th a 1.8 m planted island runs the length, broken at crossings.
 Kerbs are granite, worn. Each side of the island is about 9 m: dashed lane line, solid white line marking the parking lane, bar crosswalks [P]; hatched buffers are PAINT ("road", top "hatch"), with flexible posts on the west branch.
 There is NO kerbside pavement on the park side for most of y -480..200: kerb, then a 10-15 m grass strip with elms, then the promenade. Hex-paved
 aprons 5-6 m wide cross the strip at each street [S,P].
 East side, 108-111: a separate leaf-littered bank with trees and forsythia below the buildings' service road [P].
 West branch, 120th-125th: park walk 4-5 m wide, cracked asphalt/concrete, weeds at the kerb, vans and buses parked nose to tail [P].
Promenade [S,P]. Hex asphalt pavers, light grey with dark joints, 4-5 m wide, 2nd strip 3 m in front of the parapet.
 Benches: slatted, black cast legs with hoops, in runs along both edges [P,L]; low black two-rail fences (0.85 m) round the grass [P].
 Also on it: tot lots at 110th and 112th and a playground at 117th; the 112th one is behind black iron fence, green play equipment [P]; park map board and M5 stop at 119th [P].
Walls [L]. Main promenade wall 432 m, y -623..-193, median 5.3 m above the bank, parapet 0.96 m. North wall 316 m, y -88..222, x -362, median 3.6 m, parapet 0.91 m,
 ending in a round bastion at (-363, 218). Lower terrace wall 189 m, y -651..-462, x -450, 4.4 m. Overlook wall 84 m, 5.3 m at the arches.
 Tunnel/ramp wall 154 m, 6.6 m. Fabric: random ashlar grey-brown schist and granite, pale granite coping [P: HAER 24, 26; wall top in 2024 frames], about 0.3 m deep [I].
 Thickness 0.6 m is assumed [I].
Upper path [S,A]. 3-4 m asphalt at the foot of the wall, benches few. No ground photo found.
Wooded bank [S,L]. 30-45 % grade. London plane, pin oak, elm, honeylocust, sweetgum, plus a dense unlisted understorey. Ground is leaf litter, bare soil and ivy, NOT grass;
 grey schist shows in places. The rock polygons are steep lidar ground: candidates only [I].
Lower promenade [S,A,L]. On the tunnel roof, 11.5-12 m. Lawn panels with rectangular steel gratings about 4 x 5 m on low kerbs every 30-40 m, asphalt walks either side.
 HAER 21, taken at 101st St, shows the same design from the ground and is the best stand-in; no ground photo inside the area was found.
116th St overlook [P,L]. Five barred arches with pale voussoirs, blind blocks with small square grilles at both ends, crook-neck lanterns on the walk below, gravel terrace on top.
Courts [S,A]. 25 in the layer: ten tennis courts y 150..330 in blue-grey on green (check/119), basketball, handball and pickleball y -612..-470. Skate park y -700..-615: pale new concrete and one oval bowl.
Parkway [S,L,P]. Two carriageways of three lanes, 10 m each, NOT level with one another: the northbound side is 1-2.5 m higher, grassy bank between.
 Galvanised W-beam on block-out posts 1.9 m apart. Cobra-head poles about 10 m on concrete footings, every 29 m in the median south of y 60.
Railway [S,A]. Two tracks in an open cut north of the portal at about y 515, x -524..-514. Underground everywhere south of that.
Cherry Walk [S,P]. Asphalt 3.3 m, dark, cracked, with pale concrete slab bands, faint dashed centre line in places, a trodden dirt line on the river side.
 B-pole lanterns every 21 m on the PARKWAY side only [S for 34 of them]. Black pipe railing on the river side only north of y 462. Tan relief-cast wall north of about y 602.
Shore [S,L]. 5-7 m of quarried grey blocks 0.5-1.5 m, scrub in the joints, about 0 to 2 m. No beach, no smooth bank, no sea wall south of y 462.
123rd St shelter [P,S]. 21.5 x 8.5 m. Square corner piers, six fluted columns between on the street side, dark low hip roof with bracketed rafters, star-pierced balustrade.
 Granite stair of about 20 steps at the south end to the lower walk with its picket fence.
Grant's Tomb [S,A]. Granite terrace and forecourt; mall to the south with two bench rows and four planted strips; mosaic benches both sides; two flagpoles.
Amiable Child [S]. Granite urn in an iron fence at (-451.6, 585.9). Two boulders and a patched asphalt apron at the entrance [P].
Woman's Health memorial (-355, -85) [S]. Marble stele, curved bench and basin, 1910. Facing east is inferred.
Sakura Park and Riverside Church side: Sakura Park has a buttressed retaining wall on Claremont Ave (text source). Only what can be seen from the drive was checked (pano_d7188684_052, _036).
Butterfield statue [S: OSM]: (-256, 416) in Sakura Park, outside this layer (x > -300). Tilden (-312, -429) and Kossuth (-326, -367) stand on the east bank of the drive and are in it.
Lamps. Park type is the black cast-iron B-pole with a lantern at about 3.7 m [P for look, height I]. 39 mapped, 3 from a photo, 143 INFERRED by spacing.

## 4. Trees (2010)
1511 from the Parks forestry inventory, 499 crowns found in lidar on the banks where the inventory has none (species unknown, dbh guessed, +-3 m).
1435 are already in features.json (flag in the row). Counts of the inventory by zone, with median trunk diameter:
river 167 / 7 in (cherry 44, American elm 38); parkway bank 84 / 26 in (plane 34); lower level 216 / 24 in (plane 62, pin oak 28, sweetgum 21, hawthorn 20);
bank 368 / 24 in (plane 86, pin oak 39, honeylocust 30, elm 28); upper path 151 / 19 in (elm 34); promenade 279 / 18 in (American elm 111, plane 55); drive 250 / 11 in (elm 43, ginkgo 31).

## 5. Colours measured from the photos (sRGB medians, lit surface as photographed, so not albedo)
hex pavers, overcast 158 155 157 | drive asphalt, overcast 131 126 124 | west walk, overcast 144 142 144 | kerb 164 158 156
Cherry Walk asphalt 70-81 70 79 | concrete bands 179 172 179 (May) to 213 209 214 (March sun) | dirt line, March 198 187 181
grass: March 154 157 129, overcast early spring 86 90 56, May shade 67 86 46 | bare earth 104 90 83 | leaf litter 94 78 67 | rip-rap 140 141 133 | relief wall, wet 79 59 46

## 6. Heights: riverside_z.bin (2 m) against terrain.bin (4 m), terrain minus fine, metres
zone          mean   rms   worst
parkway       0.49   1.31  6.9
parkway bank  1.06   1.93  6.0
lower level   0.83   2.76  7.8
wooded bank   0.28   1.83  8.0
upper path   -0.40   1.07  4.2
promenade    -0.30   0.83  4.2
drive         0.20   1.05  4.4
The 4 m grid turns the walls into ramps. Even 2 m smears a wall over one cell: take wall faces from "walls" (top/bot per vertex) and cut the ground there.
Under the river the file is a made-up slope down to -6, not a survey.

## 7. Weak points
- No ground photos from inside the park between the promenade wall and the courts (y -600..350). Upper path, bank floor, lower promenade and tennis level rest on survey, lidar, aerial and HAER.
- Commons refused nearly every image (429), so Grant's Tomb, Sakura Park, the fountain and the Amiable Child have no close photo here.
- The HAER plates date from 2012, the drive and Cherry Walk photos from 2024. Cherry Walk closed for repair in autumn 2024, so its surface may be newer today.
- Inferred: 143 lamps, all fence lines except those marked osm or photo, guard-rail offsets, arch width, wall thickness, bench facing in the x -358 row, stair riser counts, rock polygons.
- Photo positions: GPS. The one frame solved against known geometry (pano_a727316e_096) sat 3-6 m from its fix. Headings +-5 deg, or +-10 where photos.json says so.
- Hosts refused by the network policy: elevation.its.ny.gov, elevation.nationalmap.gov, thumb.wikimedia.org, panoramax.mapcomplete.org, w.wiki, api.openverse.org. www.loc.gov answered 403 (bot check), so the plate pages in photos.json were not opened.
- Text facts (dates, names) come from Wikipedia and Commons pages.
- "missing" is worked out against the ground.bin present when the script ran. After ground.bin is rebuilt with the drive in it, rerunning the script will correctly give a shorter list.
