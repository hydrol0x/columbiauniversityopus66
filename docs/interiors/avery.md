# Avery Hall and Avery Library (BIN 1084460) - src/b_avery.cpp
McKim, Mead & White (William Kendall), 1911-12. Tags: [D] documented in a source, [E] read from the engine code (survey, film), [G] guess.
[P] seen on a photograph or on the library's own plan. Section 0 is what holds; where a later section says otherwise it was written before anything had been looked at.

## 0. Looked at, and built (src/in_avery.cpp)
Looked at: the library's plans of its levels 300, 200 and 100 (pdf), the reading room in bwog 2017 (Avery-Interior.jpg) and 2021 (avery-library.jpeg), pictures of wikicu and Flickr.
- Two halls, south and north of a core with entrance, stair and lifts [P plan]. In each a nave between rows of square piers (x 60.56 and 67.55, 12.09 and 16.63 m from the middle), carved heads under a deep beam [P].
- Balconies in all four corners, in plan an E along the outer walls, rails of iron with crossed bars; to each a steep stair in the end wall [P].
- Walls cream above dark oak; carpet blue-grey, not burgundy [P 2021]; coffers white with small ornament [P]. Low cases across the nave, long tables with cone-shaped reading lamps, hanging lamps like candle rings on long stems [P].
- Entrance hall, stair up to 400 and down to 200 and 100: place from the plan [P], faces guessed [G].
- Wood Auditorium: 250 seats rising, no windows [D]; NO photograph was found: walls, ceiling and colours are guesses [G].
- Not built: level 200 beyond the landing, Ware Lounge, Brownie's Cafe. Paintings on the walls are own neutral canvases, no portrait is copied.
- **Second look, 27 December 2026 (the lift of the house)** at the same three photographs of the reading room (bwog 2017 and 2021, WikiCU), the camera of the one of 2021 worked out: `v1_across` of `tests/inside_avery_photos.txt` stands where it stood (within 15 of 750 pixels).
  - One ring lamp to each half, **on the axis of the middle window** (14.38 m from the door's axis), not two; a third in the middle of the house. Two dozen small bulbs on a ring of dark wood, a pointed bowl of milk glass in it, three chains.
  - By day the lamps give next to nothing: piers and tables are dark against the windows. `lampsByDay` .42.
  - Low cases of three shelves, 1.17 m high, with a panelled end; books of every height in muted bindings, some leaning, call numbers white at the foot. Chairs: captain's chairs with a bent rail and turned spindles. Wood nearer walnut than oak. Carpet blue violet, nearly black. Grilles high beside the windows.
  - In the middle a temple of white plaster under a glass hood.
  - Seen and not built: Brownie's Cafe (bwog 2017, Brownies_02: round white piers, brick-red tiles under gloss, white pin-up walls with spots, folding chairs, a stair at the end).
  - Still guessed: entrance hall, winding stair, Wood Auditorium.
  - **Still not like life after round 5** (blind reader, 5.5 to 6 of 10): light too even away from the sun, table tops too clean and of one tone, paper pure white, carpet without wear, ornament of coffers and capitals too shallow, everything tidy. Entrance hall, stair and Wood Auditorium were baked anew and not lifted.
- Not reachable from here: magazine.columbia.edu, www.arch.columbia.edu, mcid.mcah.columbia.edu, blogs.library.columbia.edu, columbiaspectator.com.

## 1. Extents, floors, doors
- Inner box: x 55.96..72.14, y 18.16..62.44 (outer x 55.5..72.6, y 17.7..62.9), middle line y 40.3, middle of the nave x 64.05 [E].
- Library names its floors 100 / 200 / 300 (300 = campus level, two floors below ground); school floors 400, 500, 600 [D: library maps].

| level | use | floor z | height |
|---|---|---|---|
| 100 | lecture halls 113 (Wood), 114, room 115, Brownie's Cafe, lower stacks | about 37.6 [G] | about 4.2 [G] |
| 200 | library underground: service desk 221, graduate reading room 222 (SW corner), Classics 234 | about 42.0 [G] | about 3.6 [G] |
| 300 | entrance (landing z 46.97), main reading room (floor z 47.30) | [E] | 5.85 to ceiling z 53.15 [E] |
| 400 | offices, classroom 412 (north window) | about 53.9 [G from windows] | about 4.6 |
| 500 | studios, 505 (east window) | about 59.6 [G] | about 3.3 |
| 600 | studios, 600 Ware Lounge (east windows) | about 63.1 [G] | about 3.6, under the roof |
- The 1977 underground extension (Alexander Kouzmanoff, begun autumn 1974) [D] lies under the court between Avery, Fayerweather and Schermerhorn: x 72.6..100.4, y 20..64 is the brick court, its raised middle (z 46.85) is the roof [E]. (A Spectator article credits I. M. Pei; the library's own history says Kouzmanoff: use Kouzmanoff.)
- Doors: WEST main door x 55.5, y 40.3, z 46.97, two bronze-framed glazed leaves (y 39.44..41.16), 5 granite steps down to z 46.28; engine already has a vestibule box x 55.92..58.80, y 39.0..41.6, ceiling z 50.55 with a second pair of doors. EAST court doors x 72.6 at y 35.83 and y 44.77 (white leaves, on z 46.50). Middle arch of the east side has the glazed light well of the extension: x 72.6..76.6, y 37.65..42.95 [E].

## 2. Rooms, most characteristic first
### A. Main reading room, level 300 (BUILD FIRST)
- Box: x 55.96..72.14, y 18.16..62.44, z 47.30..53.15, the whole floor, cut in the middle by the entrance and the stair/lift core. The library map places entrance and ID check in the middle and labels the four quarters SE, SW, NW, NE, each with a BALCONY (balcony 1 SE, 2 SW, 3 NW, 4 NE), and lifts, toilets and a re-shelving area [D]. So: a north hall y 46.7..62.4 and a south hall y 18.2..33.9, joined past the core (split positions [G]; the engine at present runs one nave through).
- Section [E, seen through the glass; south half guessed]: nave 6.1 wide (x 61.0..67.1), aisles about 5.0 either side; square piers .54 on the lines x 61.0 and 67.1 at y = 40.3 +-2.24, 7.15, 12.1, 16.6; beams underside z 52.35. Nave ceiling: coffers 4 across, 1.5 x 1.58 m, .16 deep.
- "tall ceiling with small patterns" [D bwog 2017]; "arched windows and doorways, high white ceilings and long-stemmed hanging lamps" [D Columbia Magazine, autumn 2025]; wikipedia-type guides say "cathedral ceiling" (loose wording). So plaster WHITE/cream, small rosette ornament in the coffers, not orange: the tone now in the code (240,186,138) is the lamp light of a dusk film frame.
- Walls: "nursery-school-yellow walls and burgundy wall-to-wall carpeting" [D bwog 2011]; floor in the code is wood brown: use dark burgundy carpet, check on the photographs. Dark oak below z 50.35: book cases and wall panels.
- Alcoves: oak book cases about 2.6 long, .56 thick, 3.05 high stand out from the walls between the windows on the pier lines, books both sides [E]; balcony over them in each corner quarter with an iron or bronze rail and a small stair [D that balconies exist; form G]: gallery floor about z 50.3, clear 2.6 above.
- Windows: round-arched, half width 1.095, sill z 47.50, springing z 51.60, pale green-grey steel frames; west side bays at y offsets +-9.80, 14.38, 18.87, east side also 0, +-4.47; one big arch in each end wall [E].
- Lamps: 5 pendants on the nave line at y 22.7, 31.4, 40.3, 49.2, 57.9, long bronze stems, ring .5 radius and bowl of white glass, bowl at z 50.75 [E]. Bronze two-legged reading lamps with long flat shades on the tables [E].
- Furniture: "large communal tables", "four-seaters near the windows", "big comfortable chairs", wheeled office chairs in recent years [D bwog 2017, SIPA blog, bwog 2025]. In the code 9 tables 3.5 x 1.1 m across the nave, 4.47 m apart; 6 chairs each = 54 seats, plus 4-seat tables 1.5 x .9 in the window alcoves [G counts].
- Art: walls "lined with paintings of former Columbia presidents and thinkers" [D bwog 2017]: gilt frames about 1.0 x 1.3 above the wood panels, 8 to 10 [G]. Show cases on the main floor for exhibitions [D magazine 2025].
- Unmistakable: white coffered nave with the row of long-stemmed bronze lamps, dark oak alcoves and balconies, yellow walls, arches full of daylight on both sides.
### B. Entrance hall and stair, level 300
- Vestibule as above, then a hall about 6 x 5 m, x 58.8..65, y 37.8..42.8, z 46.97..53 [G]; stair and two lifts east of it, x 65..72.1, y 37.9..42.7 [G; the engine shows pale lit walls behind the two east doors]. Library door right and left with an ID desk. Pale plaster, stone floor, bracket lamps [E]. School exhibitions hang in halls, stairwells and corridors [D GSAPP]. The stair just outside the library's entrance goes down to Brownie's [D wikicu]; "a markedly less artistic staircase leading into the bowels of the building", with a skylight near the stairs on the lower level [D bwog].
### C. Wood Auditorium, 113 Avery, level 100
- About 250 seats, stadium seating, no windows, no pin-up walls, blackboard, projector [D GSAPP rooms]. Reached by lift through Fayerweather or by Avery's stair [D]. Box [G]: x 77..98, y 22..38, floor falling from z 39.4 to z 37.6, ceiling z 41.8; about 13 rows of 18 to 20. Finishes: from the photographs / GSAPP lecture videos on YouTube.
- 114 Avery beside it: stadium seating about 90; 115: flat classroom 40 to 50, three large pin-up walls [D].
### D. Brownie's Cafe, level 100
- Basement of Avery with a second way in from Fayerweather's basement, cash only, "cafeteria style seating" [D wikicu, SIPA blog]. Box [G]: x 88..100, y 40..52, z 37.6..40.6. Counter with glass cases, about 15 square tables.
### E. Library level 200 (underground)
- Service desk 221, Graduate Reading Room 222 in the SW corner, Classics reading room 234, compact stacks, carrels "just under three feet wide, two deep, each with a light", a small display ("museum") on the lower level [D]. Daylight only from the glazed well at x 72.6..76.6. Box [G]: x 56..99, y 20..62, z 42.0..45.2. Low priority.
### F. Ware Lounge, 600 Avery
- For about 60, flexible seats, east windows, three large pin-up walls, two projectors [D]. Box [G]: x 64.5..72.1, y 31..49, z 63.1..66.6, white walls. Low priority.

## 3. Ways in
West portico door -> vestibule -> hall -> reading room (both sides) or stair/lifts up to 400-600 and down to 200/100. Court doors (72.6, 35.8) and (72.6, 44.8) -> stair hall.

## 4. Reference photographs
1. https://commons.wikimedia.org/wiki/Category:Avery_Architectural_and_Fine_Arts_Library - category; go through all files.
2. https://commons.wikimedia.org/wiki/File:Avery_Architectural_and_Fine_Arts_Library_(52009652019).jpg - 4921 x 2768, from Flickr (photo id 52009652019); address built from the title in the category; content not confirmed (may be the outside); licence on the page.
3. https://commons.wikimedia.org/wiki/File:Colleges_and_Universities_-_Columbia_University_-_Lecture_rooms,_Avery_Hall_-_NARA_-_26425592.jpg - 8074 x 5409, INTERIOR, lecture rooms in Avery Hall about 1917-18; National Archives, public domain. BEST historic interior.
4. https://magazine.columbia.edu/article/avery-library-frances-halsband - 2025, exhibition on the main floor: arches, ceiling, hanging lamps; (c) Columbia, reference only.
5. https://library.columbia.edu/libraries/avery.html and https://library.columbia.edu/libraries/avery/about.html - header pictures of the reading room; (c) Columbia.
6. https://bwog.com/2017/02/library-review-avery-library/ - main room, portraits, ceiling; (c) bwog.
7. https://bwog.com/2012/02/chair-review-avery-library/ - the chairs close up; (c) bwog.
8. https://www.sipa.columbia.edu/admissions-blog/avery-library-everything-a-study-space-should-be - student pictures, tables by the windows, cafe; (c).
9. Plans: https://library.columbia.edu/content/dam/libraryweb/locations/avery/floorplans/300%20Level%20Map-2023.pdf , https://library.columbia.edu/content/dam/libraryweb/floorplans/avery_300level.pdf , .../avery_100level.pdf , https://library.columbia.edu/content/dam/libraryweb/locations/avery/Access%20services/200%20Level%20Map.pdf - TRUE PLANS: fetch first, they fix the core, balconies and desks.
10. https://www.arch.columbia.edu/room-reservations and https://www.arch.columbia.edu/admissions/virtual-visit - rooms 113, 114, 115, 600; (c) GSAPP.
11. https://storymaps.arcgis.com/stories/6696d954460d444395739b5ff3e8f91a - history of the library with old pictures.
12. https://mcid.mcah.columbia.edu/work/w0000571 - university-wide record, some interiors, VR panoramas 2425_bca_vr_002..005 (campus); (c) MCAH.
13. Archive print "Avery Hall, Interior, undated", Historical Photograph Collection (finding aid https://findingaids.library.columbia.edu/pdf/cul-4080179.pdf) - not online as far as found.
14. Old-lamp and ceiling detail: https://culturenow.org/site/columbia-university-avery-architectural-and-fine-arts-library .

## 5. Sources and trust
Library maps and history, GSAPP room table, Columbia Magazine 2025, bwog 2011/2012/2017/2022/2025, wikicu (Avery Hall, Brownie's Cafe). Documented: architects, dates, level names, balconies, capacities 250/90/40-50/60, colours (yellow, burgundy, white). From the engine: all sizes of the reading room. Guessed: stair core, everything below ground, z of 400-600.
