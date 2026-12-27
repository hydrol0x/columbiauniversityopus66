# Schapiro Center for Engineering and Physical Science Research, CEPSR (BIN 1084476) - interior map
Hellmuth, Obata & Kassabaum 1992; 530 W 120th St; 219,993 sq ft [D].
[D] documented, [C] from src/b_cepsr.cpp, [E] estimated, [G] guess.

## 1. Floors
Main block outer faces x -19.68..20.38, y 160.51..194.65; wings x -27.0..-19.7 and 20.4..27.4, y 164.62..190.53 [C].
| floor | z | |
|---|---|---|
| 1 | 35.6 [C] | 120th Street door behind iron gates, lift up to 4 [D] |
| 2 / 3 | ~39.3 / ~43.0 [E] | |
| 4 (campus level) | 47.29 [C] | lobby, main corridor, Davis Auditorium 412, classrooms 414-416 [D] |
| 5 | none found; floor 4 is 6.7 high to the next slab | |
| 6, 7, 8, 9, 10 | 54.0, 58.65, 63.29, 67.94, 72.58 [C storey 4.6465; 9 = bridges D] | labs, offices; interschool lab 750 |
Clear height of the campus level 4.7 (lobby ceiling 52.0 [C]).

## 2. Public rooms
### A. Davis Auditorium (412) - build first
- 183 fixed seats + 5 wheelchair places; occupancy 200 (the page itself doubts 200/188) [D]. Lectern, projector, screen, microphones, lighting panel, lockable doors [D]. Own lobby, the only place where food is allowed [D].
- Box [G; east of the main corridor because 415 is known to lie on its left/west side]: x 4.2..19.7, y 173.0..189.6 (15.5 x 16.6). Doors at the rear, south end, z 47.29; floor rakes down to 45.9 at the front, north end; ceiling 51.8, dropping in 3 white reflector planes to 50.4 [G].
- 9 curved rows: 19, 19, 20, 20, 21, 21, 21, 21, 21 = 183 [G rows, D sum], pitch .95, seats .56, two aisles 1.2; stage 9 x 3 m, .30 high, maple floor.
- Finish 1992 [G]: side walls in panels of light cherry/maple and grey fabric in steps, upholstered blue or burgundy tip-up seats, charcoal carpet; projection screen 6 x 3.4 in the middle, whiteboards beside it; downlights and wall sconces, 3000 K; control booth window over the rear doors.
### B. Lobby (campus level)
- Box [C, shallow version exists]: x -6.05..6.75, y 164.87..172.3, z 47.29..52.0. Vestibule of steel and glass under a white fascia, x -2.14..2.84, y 163.5..164.8; floor grey stone/terrazzo, stone-coloured walls in courses like the facade, dark wood security desk at x -3.25..-1.05, y 169.9..170.6; two square pillars at x -1.85 and 2.55, y 168.3; eight small round ceiling lamps [C].
- East bay behind the shop window: Davis lobby, x 6.8..19.3, y 164.9..172.6 [G], glazing to the plaza x 6.35..15.7, z 48.07..51.07 [C]; a few round high tables, benches, poster stands.
### C. Main corridor, south door to north terrace door
- x -1.9..2.6, y 172.3..190.3, z 47.29..50.5 [E; "the main corridor" D]; lifts and stair on its west side about y 176..184 [G]. Floor like the lobby, walls painted, poster boards of the research groups. North vestibule: mirror image of the south one at y 190.4..191.7, doors on the terrace over 120th Street [C].
### D. Classroom 415 ("on the left of the main corridor" [D])
- x -18.9..-6.3, y 164.9..173.0 [E], shop window to the plaza with green-white shades mostly down [C]. About 60 movable tablet chairs, whiteboards [G]. 414/416: conference rooms.
### E. 120th Street hall (locked outside gate hours)
- x -3.65..4.35, y 185..193.8, z 35.6..41.5; four glazed bays in bronze frames [C]; lift to the left of the door [D]; stone stair [G].
### F. Skybridges on floor 9 [D]
- West to Pupin 11: x -35.02..-25.55; east to Mudd 10: x 26.40..37.05; both y 186.9..189.6, z 67.94..72.02; glass, white steel tubes, pale blue shades, dark carpet; exist with interior [C]. The most fun way through the three buildings.

## 2a. What stands in src/in_cepsr.cpp, and on what it rests
No photograph of the inside could be opened. The lobby's stone, desk, pillars and lamps are those the shell took from films; the seats, the lobby of its own and the booth of Davis Auditorium are written facts; the rest is inferred.
- **Lobby, Davis lobby, main corridor**: levels and glass after the shell; the vestibules on both sides are walked through, from the plaza to the terrace over 120th Street.
- **Davis Auditorium**: 183 fixed seats in nine curved rows (18 in front, 21 at the back), floor from 47.29 down to 45.90, stage 46.20. Shape, cherry and cloth on the walls, white reflectors: inferred.
- **One stair** from the hall on 120th Street (35.6) to floor 9 (67.94), dog-leg, west of the corridor. Its place is a guess; it opens on 1, 4 and 9, the other doors stay shut.
- **Floor 9 and the bridges** to Pupin and Mudd: glass, tubes and pale blue panels after the shell. The doors at both far ends stay shut: the packs of two buildings are not joined.
- Not built: classrooms 414 to 418, floors 2, 3, 6 to 8, 10.
- Second look, 25 December 2026: light in Davis Auditorium and its lobby nearly white instead of orange; numbers of the rooms and sheets from meetings in the corridor of floor 9 are invented.
- Third look the same day: seats and a banner in the main lobby and a banner in the auditorium's lobby are invented.

## 3. Ways in
- Plaza: doors at (.35, 163.6) between single doors at x -1.2 and 1.9, sill 47.29 (paving 47.25) [C].
- Terrace north: mirror, (.35, 191.6), 47.29 [C]. 120th Street: pair at (-.65/1.35, 193.85), 35.7 [C]. doors.txt: -0.2 194.9.

## 4. Photographs to fetch
- https://www.engineering.columbia.edu/davis-auditorium , https://www.engineering.columbia.edu/info-staff/facilities-space-planning/room-reservation/davis-auditorium - room pictures and facts. (c) Columbia.
- https://www.apam.columbia.edu/files/seas/content/apam_image/davis_auditorium_cepsr-2.pdf - map/directions.
- https://eventmanagement.columbia.edu/node/198 ("More Great Spaces") - picture, 100-196 guests. (c).
- https://cgt.columbia.edu/locations/davis-auditorium-schapiro-center
- https://www.engineering.columbia.edu/cepsr-416 - conference room. (c).
- http://labrosa.ee.columbia.edu/directions.html - way from 120th Street, pictures. (c).
- http://www.bionet.ee.columbia.edu/workshops/bcmc/2020/directions , https://www.ee.columbia.edu/contact
- https://mcid.mcah.columbia.edu/node/229390 - slides of the building, 1992. (c), partly restricted.
- https://operations.cufo.columbia.edu/content/schapiro-cepsr - building record. https://wikicu.com/CEPSR
- For the hall itself look for videos/photographs of events: "Davis Auditorium" + Columbia Engineering lectures (Flickr/YouTube of SEAS): none with a free licence found.

## 5. Certainty
Documented: architect, area, floor 4 = campus, 412 and its seats, own lobby, 415 on the west side, lift from 120th Street, bridges. From the engine: every outer dimension, lobby, bridges. Guessed: the auditorium's side, rake, rows and all its finishes; whether a floor 5 exists.
