# Northwest Corner Building, "NoCo" (BIN 1084477) - src/b_noco.cpp
Rafael Moneo with Moneo Brock Studio and Davis Brody Bond Aedas, 2010; lamps Fisher Marantz Stone; 14 storeys, steel truss over the gymnasium. [D] documented, [E] engine code, [G] guess. URLs from search results, not opened.

## 0. What plans and photographs settle [P], and what is built (src/in_noco.cpp)
Looked at: ArchDaily 581067 and 107017 (plans of levels 100, 200, 400, 500, 600, 700, four sections, Michael Moran's pictures 24, 27, 29, 36 and the two views of the library and of hall 501 without people), Bwog 2017 (IMG_0553, 0558, 0561). The scale bar printed on the plans is a fifth too long against the survey; laid over the box of src/b_noco.cpp (corners -117.9 / 199.5, 9.33 px a metre on pictures 2000 px wide) they fit to a hand's breadth.
- Floors from the sections, between the surveyed 36.25 and 47.05: CAFE 39.9 (not 41.7), ceiling 47.3; lecture hall from 50.35 at its foot to 53.75 at its upper doors; library 47.05 on BOTH sides (not 44.25: the glass on Broadway runs on below the floor), its ceiling 52.9; upper library 53.75 with a mezzanine about 56.45 on the campus side.
- Street front: the cafe is a box of glass that hovers over the pavement with a white band at 39.3 to 39.9; the doors stand back under it at y 195. src/b_noco.cpp had glass down to the pavement and one flight of 66 steps; corrected.
- Street hall: marble stair rising north from (-104.7, 187.9) into the middle of the cafe. Escalators rise south from (-102..-100, 196) to the campus lobby at y 181, in a trough of marble, before a wall of the same marble in small slabs laid like bricks, no two veins alike. Pale green and grey marble with long slanting streaks. Rails of dark perforated sheet between flat posts.
- Cafe: counter of marble along the west wall, 15 white tables at the glass and 9 along the stair, white chairs of branching ribs, under the ceiling slim white sticks thrown together like twigs.
- Lobby: glass towards the library, frosted up to the head of a door; stair in two flights (y 165 to 173) to level 500, walkway over the escalators, stair at the north end to the lobby of 501.
- Library: floor of oak strips; ceiling of brown-red slats in fields pushed on from row to row with strips of light and sheets of polished metal among them; all furniture between fences of upright slats 1.3 m high: two blocks of 2 x 4 booths at the Broadway glass, long double desks with computers, a rounded counter; office behind glass at the north end under a white wall; opening in the south wall to the stair, on whose middle floor one looks down into the library through glass.
- Upper library: tables with ends of slats under round lamps in shades, steel braces, slanting blades before the glass; stacks under the mezzanine, ceiling there of boards.
- Hall 501: 165 seats of bent wood, red seats, black shells; walls of narrow boards that fold into white planes beside the screen; ceiling with slots.
- Guessed [G]: colours of the chairs beyond those on the pictures, posters and menus, the room behind the office glass, lobby of level 600, how the stair at its north end lies exactly. Not built: laboratories, offices, bridges.

## 1. Extents, floors, doors
- Walls x -117.9..-98.0, y 139.6..199.5; campus-level glazing x -98.2, y 146.85..192.3 [E].

| level | floor z | use |
|---|---|---|
| 1 street | 36.25 [E] | lobby at the corner of 120th Street, stair and escalators; also game entrance to Levien [D] |
| 2 cafe | about 41.7 [I: half of 36.25..47.05; Joe is "on the second floor"] | the 60 x 60 ft public room |
| library lower floor (Broadway side) | 44.25 [E] | booths, group work |
| 4 campus | 47.05 [E] | lobby to the plaza, library main floor |
| library mezzanine | 50.35 [E] | stacks, quiet seats, toilets |
| 5 | 53.7 [E, storey of the open truss, ceiling 59.0] | lecture hall 501, room 502 |
| 6 | 59.3 [E] | classroom 602 (32) and laboratories above, not mapped |
- Doors: 120th Street (north wall y 199.5, z 36.28): revolving door at x -103.6, double leaf x -107.2..-105.3, single x -102.1..-101.0. Campus side (x -98.2, z 47.05): revolving doors at y 161.75, 166.2, 170.5; single leaves y 163.4, 168.9; double leaf y 174.85..177.0. Granite wall door y 143.35..145.35 (service) [E].

## 2. Rooms, most characteristic first
### A. Street lobby, marble stair and cafe (BUILD FIRST)
- Sources: "up an elegant staircase made from huge slabs of pale green marble. The next level is a large open space, walled on three sides with glass and floored with more marble" = the cafe [D bwog December 2010]. "about 60 by 60 feet", walls of Portuguese marble "of an extraordinarily vivid grain", "a light fixture that doubles as a dynamic overhead sculpture"; some wall panels repeat the slanting lines of the facade [D Bernstein / Architect]. "a cantilevered glass piano nobile, holding the cafe, juts out over the entrance (also glass)" [D Places]. "marble-clad uptown oasis" [D Joe review]. Cafe 1,400 sq ft in an earlier text.
- Box: x -117.4..-98.4, y 180.9..199.06 = 19 x 18.2 m, the 60 x 60 ft exactly [I]. Lower hall z 36.25..41.4, cafe floor z 41.7, ceiling z 47.0.
- NOW WRONG IN THE ENGINE: the glimpse there runs ONE flight of 66 steps and two escalators straight from z 36.25 to 47.05 without a cafe level, and puts the cafe on the mezzanine z 50.35 above the campus lobby. The sources say street -> stair/escalator -> CAFE -> escalator -> campus level with library and lecture hall. Break stair and escalators at z 41.7: first run rising east along y 192.9..194.7, x -117.2..-108.5; second run from the cafe up to z 47.05 along the south side y 186.4..192.3 [E escalators there at x -105.9 and -104.2, rising north to south] .
- Look: pale green marble with strong white and dark veins on floor, treads and south/east walls, big slabs, glass on the west and north sides (and part of the east), white steel braces of the truss in front, ceiling white with round lamps now [E] : replace by the sculptural lamp when the photograph is in.
- Cafe furniture [G until photographs]: Joe Coffee counter in marble or wood along the inner (south) wall, about 6 m, espresso machine, pastry case; 14 to 18 small square tables in pale wood with light chairs, a bench along the glass towards Broadway.
### B. Science & Engineering Library (BUILD SECOND)
- "completely free of columns", in the space between the roof of the gymnasium and the mass above; glass on the east and west; wood-slat ceiling that echoes the facade; stacks on the mezzanine, the stress on places to sit and work; blonde wood, "almost Scandinavian"; wooden carrels [D Architect, Places, CUFO]. Blues and greens with industrial touches, booths, tables with outlets, individual desks with flat screens, rooms with several big monitors, shades down on Broadway in the afternoon; three levels, about 75 / 90 / 70 seats counted, 345 by the website [D bwog 2017, wikicu].
- Box: campus side x -106.4..-98.2, y 146.95..159.5, z 47.05..52.7; Broadway side x -117.35..-107.0, y 147.4..178.8, floor z 44.25, ceiling z 52.85; mezzanine z 50.35 along the inner side; one room in truth, about 19 x 32..38 m [E boxes].
- Ceiling: pine-coloured slats .09 wide every .34 with rows of light strips 1.25..1.4 long between them [E]. Floor grey (carpet or stone). Pale green end wall. Tables 3.0 x 1.2 beech, black/grey chairs, 6 along Broadway already in the engine; booths with high backs on the lower floor, 8 to 10 [G].
- Entry from the campus lobby at its south end, y 159.5, with gates and a desk.
### C. Campus-level lobby
- Box x -106.4..-98.2, y 159.6..189.4, z 47.05..52.95: revolving doors, "marble-tiled lobby and staircase" [D CUFO caption], round ceiling lamps, benches of light wood, lifts, stair up to level 5 [E stair x -105.4..-102.6, y 166.2..172.2 to z 50.35]. The engine's timber wall lit from above is seen in the film; keep it, make the stair and its wall marble.
### D. Lecture hall 501 (fifth floor)
- 164 fixed seats with tablets, wood-lined, wooden seats, "lovely, warm", folded angles "reminiscent of Marcel Breuer's Begrisch Hall, though much cozier" [D registrar, CUFO, Places]. Box [G]: x -117.3..-106.5 by y 147..166 (or across the whole width y 147..160), floor z 53.7 falling or rising by 1.8, ceiling to z 59.0. The hall seen through the open truss x -106.4..-98.4, y 146.9..173.1 is its foyer / lounge with white chairs [E + Places].

## 3. Ways in
120th Street doors -> marble stair or escalators -> cafe (z 41.7) -> escalators -> campus lobby (z 47.05) <- three revolving doors from the plaza; library south of the lobby; stair and lifts to 5 for the lecture hall. Street level also leads to Levien Gymnasium.

## 4. Reference photographs
1. https://www.archdaily.com/581067/northwest-corner-building-moneo-brock-studio - about 27 pictures by Michael Moran, plans and sections (e.g. .../549a4b9fe58ece50c80001c6-floor-plan); (c), reference only. BEST, fetch first (images on images.adsttc.com).
2. https://www.archdaily.com/107017/columbia-university-northwest-corner-building-rafael-moneo-davis-brody-bond-aedas-and-moneo-brock-studio - second set, lobby, library, lecture hall; (c).
3. https://www.architectmagazine.com/design/buildings/northwest-corner-building_o/ and /project-gallery/northwest-corner-building/ ; (c).
4. https://placesjournal.org/article/lunch-with-the-critics-northwest-corner-building/ - marble hall, cafe, auditorium; (c).
5. https://cufo.columbia.edu/MoneosDesign , https://designconstruct.cufo.columbia.edu/content/northwest-corner-building , https://cufo.columbia.edu/NorthwestCornerBuilding - captions: campus lobby with revolving doors, marble lobby and stair, carrels, wood-panelled lecture hall; (c) Columbia.
6. https://bwog.com/2010/12/enter-the-void-inside-the-northwest-corner-building-accompanied-by-prezbo/ - stair, cafe level, library before opening; https://bwog.com/2011/02/noco-in-pictures/ ; https://bwog.com/2011/02/libraryhop-noco-science-engineering-library/ ; https://bwog.com/2017/02/library-review-science-and-engineering-library/ ; (c).
7. https://registrar.columbia.edu/content/northwest-corner-classroom-information-and-photos - 501, 502, 602; https://cuit.columbia.edu/501-northwest-corner-building ; (c).
8. https://joecoffeecompany.com/pages/columbia-northwest-corner-building - the cafe; (c).
9. https://davisbrodybond.com/columbia-university-northwest-corner-building , https://world-architects.com/pt/projects/view/columbia-university-northwest-corner , https://www.archiweb.cz/en/b/nove-laboratore-kolumbijske-univerzity , https://www.metalocus.es/en/news/columbia-university-northwest-corner-building , https://www.e-architect.com/new-york/north-west-corner-columbia ; (c).
10. https://library.columbia.edu/libraries/science-engineering.html , https://blogs.library.columbia.edu/spotlights/2011/01/18/new-science-engineering-library-opens/ ; (c). https://www.columbiaspectator.com/2011/01/18/science-and-engineering-library-open-business/ ; (c).
11. https://commons.wikimedia.org/wiki/Category:Northwest_Corner_Building_(Columbia_University) - two files, both OUTSIDE: ..._(6435263981).jpg CC BY-SA 2.0, ..._(48170361591).jpg CC BY 2.0. No free interior found.

## 5. Trust
Documented: order street-cafe-campus level, 60 x 60 ft, Portuguese / pale green marble, wood-slat ceiling, no columns, 126 ft span, 164 seats in 501, seat numbers. From the engine (film through the glass): all boxes, levels 36.25, 44.25, 47.05, 50.35, 53.7. Inferred: cafe z 41.7. Guessed: cafe furniture, lecture hall outline.
