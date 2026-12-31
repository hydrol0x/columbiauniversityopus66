# Alfred Lerner Hall (BIN 1082166) - Bernard Tschumi with Gruzen Samton, 1996-99; glass and ramps Hugh Dutton with Arup
Marks: [D] documented, [C] engine (src/b_lerner.cpp, lerner_hall.inl, lerner_east.inl, lerner_west.inl), [E] estimate, [G] guess.
The glass hall is modelled already as a set seen from outside: ramps, stairs, landings, lamps, all at true size. It needs floors to walk on and the rooms behind.
Built: src/in_lerner.cpp with in_lerner_hall.inl and in_lerner_rooms.inl. Section 0 is what photographs settled [P]; where a guess below differs, section 0 holds.

## 0 Seen in photographs [P]
Looked at: Flickr 3164935574, 34067766043, 2250778801, 10578804165, 10578837916, 2133008896, 5383437978, 430103460, 2041903676, 3164114695, 2314427320, 8191250128 (hall); 3403123426, 2514559627, 4285185061 and WikiCU RooneArledgeAud.jpg (auditorium); bwog 2016/09 "cafe easts new hot younger brother" (Cafe 212), 2014/01 "ferris staircase" (Ferris Booth Commons), 2014/09 "effects of razor scootering" (floor of the ramps).
- Ramps and landings: black rubber with pale flecks, grooves across every 30 cm. The lowest ramp is broad and holds tables of the clubs; the ramps above stand back behind it, and in the space between them steel stairs climb from ramp to ramp with a landing half way: treads and landings of dark perforated steel with a bright nosing.
- Edge beams of smooth concrete with a kerb. Rails: posts of two flat bars, six rods, a round rail of stainless steel; on the upper ramps the posts lean in. Banners of student clubs hang on the beams, blue signs of the floors at the west end.
- Between lowest ramp and glass: a slot down to the lowest floor (pale wood), then the black walk along the glass, which falls to Broadway. The stair to the first glass deck stands in the slot and starts at the lobby.
- Decks at the glass: clouded pale glass with joints aslant, bright from below by day. Rods hang from the roof along their inner edge.
- Round columns in red-brown sleeves, stuck with notices. Back wall: letter boxes in a pale grid, over them panels of metal with pairs of round nozzles; on the lowest ramp tall glazing; at the top a wall of glass. White ceiling with square skylights.
- Seats of perforated steel on the landings, tables at the west end, walls there of pale plywood.
- Roone Arledge Auditorium: stage at one end behind pale drapes, black legs, grid ceiling in black with lamps in pairs, truss with spots. Left of the house (looking to the stage) a band of glass in steel frames through which the hall is seen, under it leaves of pale wood with doorways to the light wood floor outside, over it panels. Right: a wall of pale blocks with ROONE ARLEDGE AUDITORIUM in dark letters, over it, hung forward, large panels of orange wood; two stout white columns. Balcony opposite the stage with a pale sill. Floor of pale strips, loose black chairs.
- Cafe 212: dark ceiling with rows of light, a big blue screen by the way in, dark floor.
- Ferris Booth Commons: the drum of glass is open through both floors, with rails of steel rods round the opening and lamps on rods.
- Added 27 December 2026 (rounds 1 to 6): bwog 2026/10 "marry-me-ferris" (Ferris Booth Commons as it is now), 2014/09 "effects-of-razor-scootering" (rubber close by), Commons "2014 Columbia University Lerner Hall interior", Flickr 15734122487 and 15660785631 (night, steel lit violet).
- Ferris Booth, October 2026: fields of pale terrazzo full of dark chips between bands of grey planks, every second row set off by half; stout round columns in dark blue-grey gloss paint; rafts of pale metal panels with large round lamps over the tables at the glass, black ceiling with ducts beyond; chairs of oak with bent backs; a wall of pale blocks with a white band; black posts with belts at the way in. The wood walls and the pale floor we had were wrong.
- Rubber: nearly black, flecks of 3 to 8 mm in white and grey, polished: the glass front stands in it as a broad soft smear. Treads of the stairs black with a bright nosing, landings of perforated steel.
- Steel at the glass mid grey, not white. Beams of smooth concrete with fine joints of the forms and tie holes. Galleries fall nearly to black on a bright day: the glass gives the light, lamps only touch the ceilings.
- Auditorium: north wall over the glass band almost black, blocks of the south wall nearly square and of different tones, chairs black with a chrome sled frame and programmes on their seats.
- Names on banners: three that a photograph lets one read. All others are ours since 31 December: eighteen clubs as any campus has them, each with a word, a time and a small picture, in four layouts (`banner` in `src/in_lerner.cpp`); type and pictures bend with the cloth. The screen in the lobby carries words too. No name of anybody, no design copied.
- Lounge on the second floor: only described (navy couches, low round stools, study tables behind glass; renovation of 2018). Its colours, lamps and books, the lockers and doors of the west ends, Cafe 212 and the lobby but its doors are guesses.
Consequence for the place of the auditorium: the glass band looks into the ramps, so it is the north wall, and the stage is in the EAST (x -80.4..-72.4), the balcony in the west; long side east to west, x -108.4..-72.4, y -234..-208.9, floor 38.0. Its doors lead to the lowest floor.
Still guessed: heights inside the auditorium, everything about the lobby but its doors, furniture of lounge and cafe, upper floor and south half of the commons.

## 1 Floors: two blocks half a storey apart, joined by ramps
| | East block (campus) x -69.75..-54.42 | West block (Broadway) x -118.1..-99.3 |
|---|---|---|
| 1 | - | ~38.0 = floor of the glass hall and Broadway level [C] |
| 2 | 40.06..40.17, campus entrance [C] | 42.22 [C] |
| 3 | 43.95 [C] | 45.75 [C] |
| 4 | 47.62 [C] | 49.35 [C] |
| 5 | 51.20 [C] | ~53.0 [E] |
| 6+ | penthouse to 59.6 [C] | copper storey [C] |
The university's own names "2E, 2W, 3E, 3W, 4E, 4W, 5W" [D] match this half-storey rhythm. A lower level lies below 38 (bookstore, Wang Pavilion's address "B60") [D].
Front ramps (three, glass decks .06 slope climbing east): deck z = 42.16 + 3.69 k + .06 (x + 99.3), y -199.04..-196.94, x -99.3..-69.75. Rear ramps (four, climbing west): floor z = B + .92 + .061 (-97 - x), B = 41.17 44.32 47.55 50.8, y -208.7..-201.4, x -99.3..-71.6. Walk inside the glass z 38.35 (west) to 40.06 (east) [C].

## 2 Public rooms, most characteristic first
### A. The glass hall and ramps ("the hub")
- x -99.3..-69.75, y -208.7..-196.0, z 38.0..~55.5: 29.6 x 12.7 x 17.5 m [C]. Five storeys, open from fifth floor to first [D]. Glass wall 5,600 sq ft hung from the ramps, ramps hung from a roof truss and the leaning mast truss [D].
- Finishes as measured: pale wood floor at 38.0, dark polished walk along the glass, smooth concrete edge beams, beige soffits with large round lamps, yellow-ochre wall panels washed by tube lamps, silver steel, cable rails, round columns with brown sleeves, lit poster cases, long benches, teal steel stair at the east end, square skylights [C]. Glass deck planks translucent [C]. Student mailboxes (7,000 in the first years [D], perhaps fewer now) line the ramps' back wall in the older views [G where]: grey metal, on the 2nd-4th rear ramps.
### B. Campus lobby (2E)
- Behind the two pairs of glass doors at the corner: x -69.5..-56.8, y -208.5..-196.3, z 40.17..43.4 (12.7 x 12.2 x 3.2) [E]. Dark stone or terrazzo floor, concrete column, information and ticket desk [D that it is on 2E], ATMs [D], ramps and steel stair straight ahead to the west, cafe to the south. "Lerner Central" lounge spans 2E-2W [D], refurnished recently [D].
### C. Roone Arledge Auditorium (1st floor) with the Cinema as its balcony (2nd)
- 109 x 83 ft = 33.2 x 25.3 m [D]; 1,096 seats on the flat floor + ~400 raked above, 1,500 together [D]. It fits the core behind the ramps: between their back wall (y -208.7) and the south party wall (-241.8) lie 33.1 m [C]. Long side north-south therefore: x -97.3..-72.0, y -241.6..-208.9, floor 38.0, ceiling ~46.5 [E]. Balcony floor from 42.2, stepping up to ~45 [E].
- Sprung wood floor, no slope, loose stacking chairs; full stage with theatre light and sound, movable partition that closes the balcony into the Cinema [D]. Stage at the south end, balcony over the north end next to the ramps [G]. Stage ~14 x 8 x 1.1 m, black drapes [G]. Walls: panels, colours not described; assume maple-coloured perforated panels below, dark grey above, black exposed grid with trusses and catwalks [G].
- Cinema: 300 fixed seats today (367, 400 in older lists), stadium steps, screen 12 x 22 ft = 3.7 x 6.7 m, dim [D]. ~14 rows of 22, dark upholstery [E].
- Entrances: lobby and Broadway with box office [D].
### D. Ferris Booth Commons (3E and 4E)
- Two-storey dining room behind the glazed corner over the entrance: 3rd floor servery and tables, upper level on 4E joined by an open stair [D two storeys]. x -66.0..-56.85, y -209.3..-196.3 (loggia glass, column, drum) and on along the east front to y ~-236, z 43.95..47.2 and 47.62..50.7 [C glass, E extent]. Curtain wall with the view of South Lawn and Butler.
- Summer 2024: new flooring, fresh paint, white tables with light wood chairs, more single seats, middle wall removed, new hot station; "a lot lighter" [D]. ~45 tables, ~180 seats, counter at the windows [G].
### E. Cafe 212 and lounge (2E, ground floor to the campus)
- Along the east front, windows of clear glass: x -60.6..-54.7, y -236.0..-210, z 40.0..43.1 (5.9+ x 26 m) [C]. Work benches with sockets, cafe tables, flexible seats [D]; Cafe East shared the space from 2016 [D]. Wood fronts, ceiling line lamps [C seen through the glass].
### F. Main Lounge, "Piano Lounge" (2W)
- "Perhaps the coziest place in Lerner", Steinway grand piano that anyone may play [D]; furniture renewed recently [D]. By the ramps: x -110.0..-99.6, y -208.4..-197.2, z 42.22..45.2 [E]. Carpet, armchairs, sofas, low tables, warm lamps [G].
### G. Broadway Room (2W): 77 x 24 ft = 23.5 x 7.3 m [D]; along the Broadway windows: x -117.7..-110.4, y -233..-209.5, z 42.22..45.2 [E]. Meeting room, stacking chairs, vending at the back [D].
### H. Walter and Shirley Wang Pavilion (lower level, ex Party Space B60), June 2023, Jack L. Gordon Architects
- 4,932 sq ft with its foyer; room 41 x 76 ft = 12.5 x 23.2 m [D]. Stage 300 sq ft with permanent piano; ceiling of micro-perforated wood; wood panels opposite the stage, stage wall of acoustic wedges, perforated metal along the sides; 100 seated, 180-200 standing; upstairs lounge for 30 [D]. Place: below the west block, x -117..-104, y -236..-212, floor ~33.5 [G].
### I. University bookstore: from Broadway at 115th Street, mostly on the lower level [D]; show window y -218..-235 [C]. Shelves, clothing racks in Columbia blue, stairs down [G].
Also: Satow Room 29 x 49 ft (4th floor in the fact sheet, 5th in the wiki), Room 555 51 x 73 ft, black box theatre on the 5th floor, music practice rooms: meeting rooms, build last if at all. Offices left out.

## 3 Ways in
- Campus corner, the main one: north pairs centred x -58.4 and x -60.5 at y -196.1; east pairs at x ~-56.6, y -200.05 and -197.92; sill 40.17, leaves to 42.46 [C].
- Broadway: bookstore front x ~-116.4, y -204.75..-197.67, floor at pavement level [C]; steel door y -210.0..-208.3 [C]; recessed glass doors in the white wing, x ~-117, y -253.4..-249.5: possibly the auditorium's Broadway entrance with the box office [G].

## 4 Photographs to fetch
1. https://www.columbia.edu/cu/lernerhall/docs/History_and_Architecture/ - ramps, hall. (c) Columbia Archives.
2. https://www.tschumi.com/projects/13 and https://www.tschumi.com/publications/11 - architect's photographs and drawings (sections!). (c)
3. http://arkitekt-ur.blogspot.com/2013/12/columbia-universitys-lerner-hall-by.html - collection of interior views with Flickr credits (follow the names for CC files).
4. https://www.flickr.com/groups/2654692@N25/pool/ - group "Columbia University Lerner Hall". Licence per photograph.
5. https://commons.wikimedia.org/wiki/Category:Lerner_Hall_(Columbia_University) - 9 files, mostly outside; File:Alfred_Lerner_Hall-Columbia.jpg , File:Alfred_Lerner_Hall,_Columbia_University.jpg . CC per file.
6. https://arquitecturaviva.com/works/lerner-hall-en-el-campus-de-columbia-manhattan - hall, plans. (c)
7. https://www.college.columbia.edu/cct_archive/nov99/nov99_cover_lerner1.html , .../cct_archive/may01/may01_cover_lernerhall.html , .../cct_archive/jan02/jan02_cover_newbuildings.html - opening, ramps by Eileen Barroso. (c)
8. https://eventmanagement.columbia.edu/content/lerner-roone-arledge-auditorium , .../content/lerner-roone-arledge-cinema - rooms; tech spec PDF linked. (c)
9. https://www.columbia.edu/cu/lernerhall/venues/arledge_auditorium/index.html , https://nyc.spacefinder.org/spaces/3850 - older views, seating. (c)
10. https://eventmanagement.columbia.edu/sites/eventmanagement.columbia.edu/files/content/Venues/FactSheets/Alfred%20Lerner%20Hall%20Brochure.pdf - all rooms with sizes. (c)
11. https://lernerhall.columbia.edu/map - floor plans 1 to 8: fetch FIRST, they settle every box here. (c)
12. https://lernerhall.columbia.edu/content/main-lounge , .../content/212-cafe-and-lounge , .../content/broadway-room , .../lounges , .../floor-2w , .../floor-2e . (c)
13. https://dining.columbia.edu/content/ferris-booth-commons-gallery and https://dining.columbia.edu/news/ferris-booth-commons-gets-fresh-new-look . (c)
14. https://rgitect.com/cafe-212/ , https://blarch.com/projects/alfred-lerner-hall-cafe-212/ - cafe. (c)
15. https://jlgordon.com/portfolio-item/the-wang-pavilion/ , https://www.spklewis.com/portfolio/columbia-university-wang-pavilion/ , https://designconstruct.cufo.columbia.edu/content/wang-pavilion . (c)
16. https://www.campusreel.org/colleges/columbia-university-in-the-city-of-new-york/places/alfred-lerner-hall - student video. (c)
17. https://architecture-history.org/library/AJ/TSCHUMI%20AT%20LERNER%20HALL.pdf - Praxis article with drawings. (c)

## 5 Certainty
Documented: room sizes from the fact sheet, seats, screen, floors' names, 2023 and 2024 renovations. Measured: glass hall, ramps, levels, doors, windows. Estimated: boxes of the rooms, auditorium height. Guessed: stage end, wall colours, mailbox position, lounge layout, pavilion's place, box-office door.

## 6 Kept from the nine rounds of 27 December 2026
- Blind readers (new against old, mixed, marks out of 10 against the photographs): after round 3 4.7 to 5.5, after round 7 4.3 to 5.5 and after round 8 4.4 to 5.5; the new state better in 18, 19 and 19 of 19 views. Round 9 was not marked. The aim of 7 was not reached: best the auditorium and Ferris Booth (6 to 6.5), weakest night, landings, lounge and lobby (5).
- `hollow()` in in_lerner.cpp takes a wall away where a slab or boards stand before it: that was the cause of the dark fans in this house.
- The hall mirrors by a box of its own (`mirrorIn`), whose foot lies at the topmost floor: dust is drawn from 1.5 m over that foot and lay brown on every ramp before.
- `cutaway()` takes the brick of the west wing from the topmost landing for eyes within; a hull there left a hole for eyes outside.
- Judge the waxed floor with 28 pictures or more (`--frames 28`); with 12 its mirroring is grainy.
- Walk: the mark of `lerner_cafe` in tests/walks.txt now stands at y -218.2, where the way really ends; 13 of 13.
- Handed in after kit commit 2f422b14, with `k.plan.key = .35` (the new meter made the glass hall too dark in sun): 4.5 to 5.6 (another blind reader), better in 18 of 19, equal in one (the auditorium); best 6.5. Sheet: docs/img/rooms/lerner_final.jpg.
- Under ramps and landings: joints of the casting boards, the sprinkler pipe through the beams, wire tubes at the lamps [G: their places]; treads with a pale nosing and a dark groove. No ducts: the photographs show none. The pack has 450,415 corners, at the bound of about 450,000 (docs/INTERIORS.md): whoever adds something must take something away.
