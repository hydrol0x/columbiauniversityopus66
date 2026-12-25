# Engineering Terrace (no BIN of its own; built by src/b_compsci.cpp) - interior map
Voorhees, Walker, Smith & Haines 1966; 1210 Amsterdam Ave; 4 storeys (B, 1, 2, 3); 164,206 sq ft [D]. Joined to Mudd on every floor, to Schermerhorn on 3 and B [D].
[D] documented, [C] from the engine, [E] estimated, [G] guess.

## 1. Floors
Body under terrace and Computer Science: x 77.5..117.9, y 134.9..173.4 [C]; outer brick wall to the yard on the south, y 146.35, with windows 2.6 wide at x 79.9, 83.9, 87.9, 91.9, 95.9 [C].
| floor | z | |
|---|---|---|
| 3 | 42.4 [E, windows 43.40..45.25 C] | corridor to Schermerhorn |
| 2 | 38.72 [C, door at the yard steps] | Makerspace 254, classrooms 252, 253 |
| 1 | 35.0 [E, windows 36.90..38.20 C] | |
| B | ~31.4 | tunnels, plant: not mapped |
Clear height 2.9-3.1 [E].
"A series of long paths awash with white cinderblock walls and a lack of windows" [D, Bwog].

## 2. Public rooms
### A. Columbia Makerspace, 254 (rebuilt 2019) - the one to build
- 3,000 sq ft (280 m2) [D]. Box: x 78.0..98.0, y 146.9..160.9, z 38.72..41.9 (20 x 14 = 280 m2) [G place; next to the only windows of floor 2: sill 39.75, head 41.6].
- [D] "Open work space with wooden lab tables and multi-color stools"; woodshop, machine shop, 3D printers.
- Layout [G]: middle: 8 butcher-block tables 1.8 x .9 x .95 with 6 stools each (red, orange, yellow, green, blue); west: rack of 12 desktop 3D printers with filament spools on pegs; north: glazed partitions to woodshop (band saw, table saw, dust duct) and machine shop (2 mills, lathe); east: laser cutters with exhaust, sewing and electronics benches; pegboard tool walls; exposed ceiling sprayed white or black with ducts, cord reels and linear LED lamps; polished sealed concrete floor; coloured supergraphic MAKERSPACE sign.
### B. Classroom 252 (computer room): 22 seats, fixed tables with computers, movable chairs, projector [D]. 9 x 7 m [E], x 99..108, y 158..165 [G].
### C. Classroom 253: 28 movable tablet chairs, chalkboard [D]. 8 x 7 m, next to 252 [G].
### D. Corridors: 2.4 wide, 2.7 high; white painted block, grey vinyl tile, pipes overhead on trays, coloured door frames, one long run E-W at y about 166..168.4 from Mudd to the lift, and a branch south to Schermerhorn on floor 3 [E].
### E. The court on top (z 46.25) and the terrace walks belong to compsci.md.

## 2a. What the plan and photographs settled, and what stands in src/in_engterrace.cpp
[P] = photograph, [L] = the building's plan of the 200 level, April 1969, shown in Bwog's tour of 2026; neither is kept in the repository.
- [L] Classrooms 251, 252, 253 lie side by side along the yard, with its windows; corridor 42 runs east to west behind them, a second one north to south to Mudd; 254 is the room in the south arm, 259 (Stanley Thompson laboratory) east of it. General ceiling height 12 ft 1 in. This replaces the guesses in section 2: the Makerspace is **not** at x 78..98, but in the south arm.
- **Makerspace 254**: x 98.75..117, y 135.25..154.55 (about the documented 3,000 sq ft with its shops). Tables of wood and stools in many colours are documented; shops behind glass, machines, printers and the lettering are inferred. The door to the yard (98.4, 145.5) is its own.
- **Corridor 42** [P]: white painted block, cream tiles, black foot, one line of lamps, a map of the floor on the wall (ours is drawn anew). Its west end stops at a shut door on the way to Mudd.
- **252** (22 computers) and **253** (28 tablet chairs, blackboard): counts documented, the rest inferred.
- Not built: 251, floors B, 1 and 3, the passage to Schermerhorn.
- Second look, 25 December 2026: brighter ceilings, nothing else changed.
- Third look the same day: table tops of glued strips, yellow lines round the machines; what lies on the benches is invented.

## 3. Ways in
- From Mudd floors 1-3 along the corridor [D]; from the yard: steps to the door at (98.4, 145.5), 38.72 [C]; Schermerhorn floor 3 [D].

## 4. Photographs to fetch
- https://designconstruct.cufo.columbia.edu/content/columbia-makerspace-engineering-terrace-200-level - THE picture (tables, stools). (c).
- https://www.engineering.columbia.edu/about/news/newly-expanded-makerspace-empowers-innovators-across-university , https://engineering.columbia.edu/news/makerspace-expansion - opening, people at work. (c).
- https://www.make.columbia.edu/ - plan, machines, rooms. (c).
- https://magazine.engineering.columbia.edu/fall2014/room-innovation - the first makerspace. (c).
- https://registrar.columbia.edu/content/engineering-terrace-classroom-information-and-photos - 252, 253. (c). https://columbia.edu/acis/classrooms/252e.html , /253e.html , https://cuit.columbia.edu/253-engineering-terrace
- https://operations.cufo.columbia.edu/content/engineering-terrace ; https://www.wikicu.com/Engineering_Terrace ; https://bwog.com/2025/09/schermerhorns-mysteries-resolved/ - corridors. (c).

## 5. Certainty
Documented: year, floors, joints, room numbers and seats, makerspace area and furniture. From the engine: walls, windows, yard door. Guessed: all room positions.
