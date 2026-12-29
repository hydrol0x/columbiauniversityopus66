# Riverside Church: nave, chancel, narthex (BIN 1081792, neighbour of the campus)
Allen & Collens with Henry C. Pelton, 1926-30, opened 5 October 1930. Outside: src/b_riverside.cpp, b_riverside_low.cpp, riverside.h.
Legend: [D] documented (source in part 5; read as search-result text, the pages themselves could not be opened). [C] taken from the outside model in /home/user/wt/inside/src (film, lidar, survey). [E] estimated from [C] and [D]. [G] guess, to be checked against the photographs. Boxes are clear inside faces, metres, engine axes (+x to Amsterdam Avenue, +y uptown, z NAVD88).

## 0. As built (src/in_riverside.cpp)
[P] seen in photographs: 36 pictures from Wikimedia Commons (2013, 2014, others) and two by Gottscho-Schleisner (Library of Congress, 1939).
- NAVE [P]: five bays; clustered piers with leaf capitals, two orders of pointed arches on wide open aisles (2.1 m clear beside the piers); four arches to a bay in the triforium (three colonnettes); a band of pierced quatrefoils; clerestory of two lights under a wheel with twelve rings, set shallow in the wall; pointed vault with diagonal and cross ribs, no ridge ribs, grey tile, browner over the chancel. Eight iron wheels with 14 globes below and candles above, hung on long rods before the piers, not between them. Small lanterns in the aisles. Benches with red cushions along the aisle walls.
- SOUTH END [P]: three pointed arches carry the upper gallery; the lower gallery with a front of dark oak hangs in them, under it three pointed doorways; over the upper gallery a vault of its own, lower than the nave's, a wall with niches and the gilded figure, four small wheels.
- CHANCEL [P]: an apse of seven sides under eight ribs; arcade, pairs of small arches, quatrefoils, five tall windows of two lights (the outermost sides blind); behind the arcade three windows in the middle and red-brown open woodwork before the organ in the four others; screen of canopies in ranks; table of yellow marble with a gold cross, pulpit on the left under a hanging spire of dark wood, eagle on the right, rails with quatrefoils under ivy and flowers.
- Ours, not copied: all glass (patterns in shaders/inside.frag; the aisles have scenes one over another in borders, white and ruby figures on cobalt [G]; by night the lamps of the church show leads and dull colours), statues (models of the outside), the figure, pulpit reliefs.
- [G] narthex (3 x 2 bays, two columns; no picture shows it whole), dimensions of the galleries, what stands on the upper one, the maze as broken rings, 35 rows of pews.
- Not built: Christ Chapel (photographs exist: Commons "2013 Interior ... (6)" to "(9)"), cloister passage. The galleries cannot be reached.

## 0b. Second look, 27 December 2026 (holds where a line above says otherwise)
Eighteen photographs of the inside on Wikimedia Commons, mostly of 2013 and 2014 [P], beside our picture from the same place; looked at, not copied. Five rounds.
- **Light** [P]: by day the nave is cool and dim, the chancel warm and bright from hidden lamps, the vault nearly black. So: paler blue-grey stone in the nave, dark tiles in the vaults, lanterns that give little light, floods in the chancel. Trial pictures of that round were half a stop darker than the branch; now `k.plan.key` does it.
- **Glass** [P]: deep cobalt and ruby in apse and aisles, paler and whiter in the clerestory. The panes let very little through and are drawn brighter (F_STAINED 20 to 22).
- **Chancel** [P]: a screen of open carving in ranks of gables before all seven arches, with small figures; a tall gold cross with flared arms and a ring; a large bouquet on the table of yellow marble; ivy on the rail.
- **South end** [P]: the gilded figure is larger than we had it and has its own lamp; the lower gallery lies in the dark.
- Floor: grey slabs with joints, not polished.

### What is still not like life (three blind readers; the last one gave 3.3 to the old state and 4.8 to the new)
- Carving: screen, statues, capitals and flowers are simple models beside the real, crusted stone.
- The figures in the glass cannot be made out; from near it is a mosaic of colours with a violet haze.
- The chancel is lit too evenly and too yellow; the real one has hard light from one side with deep shade.
- The south end is much too bright by day; the photograph is black but for the figure and the lamps under the gallery.
- Lamps glare more than the real ones; arches a little too narrow, the triforium too low.
- With the house drawn alone (`--inside`) a low sun shines through seams of the vault; on the whole campus it does not.

## 1. Levels
- Nave, narthex and portal floor 40.80 [C, PF]. Chapel door sill 40.45, link doors 40.30 [C]. Cloister garden 36.70, so the cloister passage from Claremont Avenue lies about 4.5 m below the nave [C/E].
- Chancel raised "slightly" [D]: 41.40, four steps of .15 [E].
- Triforium floor about 51.4 (outside arcade 51.4-54.2) [C/E]. Vault crown 30.5 m over the floor (100 ft [D]) = 71.3; the roof of the model is dark box to 70.8, eaves 71.9, ridge 84.5 [C]: fits.
- src/b_riverside.cpp line 180 fills the church with M_DARK boxes (x AX-12..AX+12, y 314..357, z 34..70.8; tower 22 m square to z 80; chancel AX+-6.5, y 356..362): they have to go when the room is built. Axis AX = -293.7, middle of the tower y = 304.85.

## 2. Rooms
### A. Nave (build this first; the greatest room of the whole neighbourhood)
- Box: x -307.0..-280.4 (26.6 wide between the aisle walls), y 313.0..356.3 (43.3 long), z 40.80..71.3. Church's own sheet: main area 142 x 87 ft = 43.3 x 26.5 m [D]; nave and chancel together 215 ft (65.5 m) long, 89 ft (27.1 m) wide, 100 ft high [D]; 60 ft (18.3 m) between the clerestory walls, which overhang the aisles [D]. So inner wall faces at x -302.85 and -284.55 [E], aisles about 4.1 m wide and low [E].
- Five bays along the aisles [D], pitch 7.60, bay middles y 320.1, 327.7, 335.3, 342.9, 350.5; piers at y 316.3 + 7.6 k [C].
- One bay, from below: a pointed arch on engaged columns that opens into the low aisle, aisle window (pointed, 2.5 m of glass, z 43.3..50.1) in the outer wall; triforium gallery with three colonettes to a bay [D] (z 51.4..54.5); clerestory of two lancets under one rose in each bay, the pattern of Chartres [D] (lancets z 57.2..63.0 at +-1.24 from the bay middle, rose centred z 65.95, radius 2.05 [C]). Clerestory glass stands far behind the inner wall face, deep splayed embrasures [E].
- Vault: quadripartite, ribs of stone, webs of Guastavino acoustic tile (Akoustolith), mostly grey; over the chancel and the northernmost bays yellowed by a sealant brushed on in 1953 for the organ [D]. This change of colour is unmistakable: show it.
- Walls, piers, ribs: Indiana limestone, smooth ashlar, warm light grey [D]. Floor: marble [D], pattern not known; large pale grey slabs with darker border in the aisles [G].
- Lamps: eight iron lanterns hanging from the transverse ribs to below the level of the triforium [D]: two on each of the four ribs, x -299.3 and -288.1, y 323.9, 331.5, 339.1, 346.7, underside z about 50.5, each about 2.4 m tall, .9 m wide [E]. Warm light, plus hidden floods from the triforium [G].
- Seats: 38 rows of oak pews with Gothic ends [D], two blocks with a middle aisle [G], rows .92 m apart, y 316.5..351.5; each block 7.4 m long, aisle 2.4 m [E]. 1,400 seats on the floor, 350 on each of the two galleries [D] (other sources 2,100-2,500 in all [D]).
- South end: two seating galleries, one over the other, overhang the southern part of the nave [D] and run back into the tower (y 298.5..316 [E], fronts at z about 47.5 and 55 [G]). Above them on the south wall Jacob Epstein's Christ in Majesty (gilded plaster, about 5 m high [G]) before six niches in two tiers with stone figures of ministers; below them the horizontal brass pipes of the Trompeta Majestatis stand out of the wall [D].
- Glass: clerestory close copies of windows of Chartres (deep blue and red) [D], more than 138 scenes; aisle windows by Reynolds, Francis & Rohnstock, Boston [D], silvery white, blue, ruby [G].
### B. Chancel
- Box: x -301.3..-286.1 (15.2, 50 ft [D]), y 356.3..363.0 (6.7, 22 ft [D]) and an apse of seven sides behind it to y 365 [C, roof ring]; z 41.40..71.
- Limestone rail between nave and chancel with twenty quatrefoil medallions of the works of the church [D], open in the middle.
- Pulpit at the west end of the rail (x about -300.5, y 355.5): three carved limestone blocks, ten Old Testament prophets round it, tall wooden canopy [D].
- Floor: labyrinth in three marbles, after the maze of Chartres, in the middle [D]: diameter about 5 m [G].
- Choir stalls of carved oak on both sides (x -300.8..-298.3 and -289.1..-286.6 [E]) [D]; organ console among them [G]; organ pipes behind the stone screens at the sides [G].
- Communion table in the middle before the chancel screen: ornate stone screen in seven fields, seven phases of Christ's ministry, Christ in the middle of each; among the figures Michelangelo, Bach, Lincoln, Florence Nightingale, Booker T. Washington [D]. Field 1.9 m wide, screen z 41.4..50.5 [E].
- Over it five tall apse windows z 57.0..69.35, 2.8 m wide [C], blue, "the most lustrous of the church" [D]; ambulatory windows z 42.9..50.4 behind the screen [C].
### C. Narthex
- Box: x -305.0..-282.5, y 296.5..312.0, z 40.80..48.5 [E]. Inside the foot of the tower, directly south of the nave [D]. Four bays of low vaults in Guastavino tile on simple limestone columns [D] (2 x 2 [G]). Limestone walls, stone floor, four windows of Flemish glass of about 1520-25 with the life of Christ over the stair at the far end [D]. Lift doors to the tower [D]. Dim, warm.
### D. Christ Chapel
- South of the narthex [D]. Box x -304.5..-284.0, y 278.5..290.5, z 40.45..49.0 [G]. 130 seats [D]. Romanesque, after an eleventh-century church at Carcassonne [D] (St. Nazaire, from memory): barrel vault in Guastavino tile [D] on round piers, narrow aisles, small round-headed windows, carved stone reredos behind the altar [D, photographs of 1931].
### E. Cloister passage and lower entrance lobby
- Box x -272.0..-252.0, y 294.0..299.4, z 36.0..42.3 [E]; five or six bays of ribbed vault, bays 3.36 m [C]; pointed openings with tracery to the garden on the south. It leads to a lobby (x -279..-272, y 292..300) with stair and lift up to the narthex [E].

## 3. Ways in
- West Portal, Riverside Drive: two doors at (-306.4, 303.4) and (-306.4, 306.3), floor 40.80, steps down to the pavement at x -312, 38.4+ [C] -> narthex -> three doors north into the nave (x -293.7, y 312.5) [E].
- Chapel door on the Drive (-309.2, 292.5), sill 40.45 [C].
- Claremont Avenue: porch of the cloister about (-249.4, 297.0), doors.txt "-249.3 296.8" and "-251.9 294.0" [C].

## 4. Photographs to fetch
- https://commons.wikimedia.org/wiki/Category:Interior_of_Riverside_Church : about a dozen files "Riverside Church, New York City (2014) - 05.JPG" ... "- 16.JPG", "Riverside Clerestory.jpg" (one bay of clerestory). Commons licences (check each).
- https://commons.wikimedia.org/wiki/File:Interior_of_Riverside_Church_01.JPG (3648 x 2736) and File:Interior_of_Riverside_Church_05.JPG, Ad Meskens, CC BY-SA 3.0: interior.
- https://commons.wikimedia.org/wiki/File:Riverside_Church,_New_York_City_(2014)_-_02.JPG and - 14.JPG.
- "2013 Interior of Riverside Church New York (8).jpg", in https://commons.wikimedia.org/wiki/Category:Pipe_organs_in_New_York_City : organ.
- https://www.loc.gov/item/2018736273/ "Riverside Church, Claremont Ave. Interior from balcony I" and https://loc.gov/item/gsc1994014050/PP "... II", Gottscho-Schleisner, client Rambusch, 1939 (one record says 1947). Whole nave with lamps. The collection is normally "no known restrictions" (check the record). BEST TWO for proportions.
- Samuel H. Gottscho, January-February 1931, Museum of the City of New York (rights with the museum, reference only): https://collections.mcny.org/asset-management/2F3XC5U5IWD8 (from right side aisle to chancel), .../2F3XC5U5IV0W (general to chancel from left), https://collections.mcny.org/Collection/Riverside%20Church.%20From%20chancel%20to%20rear.-2F3XC5U5NHI4.html (chancel to the south galleries), .../2F3XC5U5IP71 (windows from the triforium), .../2F3XC5U52PD1 (chapel entrance). Same series, titles seen but not matched to numbers (pulpit, pulpit and hood, chapel to organ, chapel to chancel, general chapel to reredos, lower entrance lobby, cloister): 2F3XC5U5ISJX, 2F3XC5U5IEYU, 2F3XC5U5I6C7, 2F3XC5U5UTLI, 2F3XC5U5UHJ4, 2F3XC5U520GW, 2F3XC5U5I24K, 2F3XC5U5UZA9, 2F3XC5U5UDI8, 2F3XC5U5UUQQ, 2F3XC5U5NCD7, 2F3XC5U5II55, 2F3XC5U5IJSX, 2F3XC5U5UXD2, 2F3XC5U5NGQI.
- https://s-media.nyc.gov/agencies/lpc/lp/2037.pdf designation report with photographs (city document).
- https://www.6sqft.com/go-behind-the-scenes-at-morningside-heights-riverside-church-and-its-400-foot-tall-bell-tower/ nave, chancel, labyrinth, narthex in colour (copyright).
- https://corpusvitrearum.us/tag/riverside-church/ narthex windows.

## 5. Sources and trust
Wikipedia "Riverside Church" (dimensions, bays, triforium, lanterns, tiles, pews, rail, pulpit, narthex, galleries, Epstein); church's space sheet https://www.trcnyc.org/wp-content/uploads/2018/09/TRC-Space-Information-Updated.pdf (142 x 87 ft, chancel 50 x 22 ft, 1,400 + 2 x 350, chapel 130); https://sourcebooks.web.fordham.edu/medny/retarides.asp (215/100/89 ft); LPC LP-2037; Untapped Cities (narthex glass). Documented: all [D]. Estimated: levels of galleries, lantern places, aisle width, pew blocks. Guess: floor pattern, narthex and chapel boxes. Two sources differ on the model of the nave (Albi: Wikipedia; Chartres: the church).

## Joined state, 27 December 2026
Baked on the joined kit and meter (2f422b14). `k.plan.key` -.5 stops, `k.lampsByDay` 10. Sheet: docs/img/rooms/riverside_final.jpg, before on the left, plain `overcast` light, nothing in it that is not on the branch. One blind reader for all seven houses together, old against new in mixed order (one or two views a house): old 4.5, 5, new 6, 5.5; over all 13 views 4.2 and 5.7, the new one ahead in each. The aim of 7 is not reached.
Tune lamps by a real day (`at:1222-1200:overcast` in the list), not only by plain `overcast`: there lampsByDay is not applied and the lamps are some twelve times stronger beside the daylight.
