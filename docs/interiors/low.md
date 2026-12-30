# Low Memorial Library (BIN 1084472) - interior
Engine axes: +x along 116th St toward Amsterdam, +y uptown, z up, metres. Building box x -29.8..29.9, y -30.8..30.1, z 46.5..87.7. McKim, Mead & White 1895-97. Interior landmark LP-1118 (1981: vestibule, reading room, encircling hallways, upper gallery level).
Marks: [D] documented by a source, [M] measured in the engine model (src/b_low.cpp), [E] estimated here, [G] guess to be checked on a photo.

## 0. What photographs and the plan settled [P] (built so in src/in_low.cpp; where the pages below say otherwise, this holds)
Seen: the report LP-1118 with its plan and three photographs (s-media.nyc.gov), Commons (MMDA 2019, "Visitor center" 2018 which really shows the Rotunda, "Low Library2" of about 1905, "Trustees room MG 0908", "Uniwersytet Columbia"), Flickr 15767699098, 15953150661, 3242827097, 25935639298, 30290155116, WikiCU.
- Level: **four steps up from the vestibule (50.35) to walk AND Rotunda (50.97)**, none down. Octagon 21.3 m across, long sides 16.7, short 3.3; opening between the piers 13.5; column axes at +-1.45 and +-4.35, 11.87 from the middle.
- Columns of the Rotunda: polished granite, **near black with a breath of green, a pale vein here and there**, black bases, capitals of dark gilt bronze with a gilded neck. The pair to the vestibule: Connemara, olive and brown in swirling beds. Shafts in drums.
- Entablature: plain architrave, frieze of sunk panels with a **laurel wreath over every column**, dentils. Parapet of **posts over the columns and panels of St Andrew's crosses**. Statues stand on the posts of the north side.
- Piers: grey limestone in courses, corner strips; an impost with dentils at the springing, in its frieze **small gilt letters**: PHILOSOPHY (north-east), LAW (north-west), MEDICINE, THEOLOGY; a square bronze grille half way up; bronze tablets of the BENEFACTORS OF THE UNIVERSITY.
- Arches: plain band, **two rows of fifteen coffers with roses**, archivolt of several fasciae with radial joints. Pendentives: greenish ground, three panels in mouldings, a **disc of old gold in a round frame**. Dome dark blue to black, a light in its crown. Lunettes: four stout mullions, crosses with bosses.
- Between columns today: curtains of gold cloth, oak screens (backs of the old cases) with iron gates, a platform on the north side, stacking chairs. Floor dark, polished, plain.
- Vestibule: limestone pilasters with gilt capitals, walls **ochre with olive panels in egg mouldings and a key band**, nine coffers of old cream, a six-sided lantern of gilt bronze, globes on iron posts on marble blocks, doors marked TRUSTEES (right) and to the visitors' room (left) up side steps, balcony over the entrance. Athena: three crests, griffins, snakes on the aegis, on a tapering fluted square pedestal inside a bronze wreath; the signs are **figures** in bronze on eight marble panels.
- Oval halls behind the piers with four standing lamps each, each with a double stair that runs out to the window in the cut corner. Two storeys of 34 risers reach the gallery at 61.80.
- Trustees' Room: north wall curved, stone chimney-piece across the north-east corner, oak panels in tiers, white ceiling of octagons and rounds, brass chandelier in two tiers with shades, table round an open middle, chairs of light blue leather.
- **Second look, 27 December 2026 (the lift of the house).** The cameras of five photographs were worked out from known points (columns, discs, posts, names), so ours can stand in the same places: `tests/inside_low_photos.txt`. Heights and widths of the model agree with them to about half a metre.
  - **The dome is near black, and that is right.** Four photographs by four people, by day, some with white windows and some with dark ones (Commons "Visitor center" 2018, MMDA 2019, "Low Memorial Library Dome", Flickr 30290155116), all show it at 5 to 15 in a hundred of the stone's brightness: green blue where the ring's light reaches it, sooty brown black towards the crown, painted in broad strokes with rubbed places. "Sky blue" is said in texts only. What was wrong was not its darkness but that it was one flat tone. In its crown a white ring of 1.3 m radius round a brass tray with a cluster of warm bulbs.
  - Stone: warm grey, blocks nearly alike, soot in clouds inside the blocks, black over the grilles and in all hollows of mouldings; joints of the great arches wide and black.
  - Coffers: dark, almost as wide as their pitch, small round roses. Pendentives: grey olive ground, panels of worn pink buff; discs of old gold, but the one over MEDICINE (south-west) is **dark red**, its panel too.
  - Capitals: dark bronze, hardly gilt. Curtains: pale gold cloth in broad uneven pleats; on the north side drawn apart in the middle bay and the two outer ones, behind them it is dark, one lantern in each gap.
  - Platform with a **low panelled wall of mahogany** round it, open in the middle with steps, a Persian rug, a lectern on the west (Bwog, December 2026). Chairs: rounded backs of gold beige, a slot to lift them by, in a gilt frame. Lit show cases stand in the outer bays of the east side.
  - Vestibule: panels of dark olive on brown ochre, ceiling brown with old water stains, a mat at the door, an easel, the bust marked in Greek capitals. The signs are partly under mats today (Columbia Magazine).
  - Trustees' Room: dark red brown mahogany, very quiet in its grain; wide fluted pilasters; grilles high in the curved wall; the box of a projection screen before the chimney-piece; ceiling of octagons nearly touching, rounds with leaves between.
- **Still not like life after round 12** (three readers who judged blind, old against new against the photograph; the last gave 6 to 7 of 10 in the Rotunda, 7 in two of four views, 4.5 to 5 in the vestibule and the Trustees' Room, 3 for the bust alone): Athena's face, breast and proportions; the green columns (pattern, and one straight white streak of light on each); light too even, too little deep shade; stones of the piers cloudy rather than veined; wood of the Trustees' Room too pale and dull, its chairs without creases and sheen, its ceiling too bare, its chimney-piece without true carving.
- **Rounds 13 and 14** gave Athena a face after the photographs, a broader cuirass and the vestibule less light: a blind reader gave the vestibule 5.5 (before the lift 4.5) and the bust 3.5 (2.5). Still wrong in the bust: too wide, aegis too smooth, black lines in the creases.
Still guessed: floor of the walk after the words of the report only, size and colours of its panels, the third-floor hall, who is on the portraits (ours are nobody).

## 1. Plan and levels
Greek cross, central octagonal hall, octagonal ambulatory round it, four corner staircases, four projecting arms [D: LPC, NPS].
Outside wall line [M]: arms half width 16.75, south wall at y -29.45 (portico back wall y -27.5), north wall 29.55; east/west wings to x +-29.35 with half width 16.75; re-entrant corners cut at 45 deg between (16.75,21.05) and (21.05,16.75) on every side. Take .75-.8 m wall thickness [E].
| level | z floor | windows outside [M] | use |
|---|---|---|---|
| basement ("1st floor", 100s) | 46.95 | barred, 47.9-49.5 | offices, not mapped |
| MAIN ("2nd floor", 200s) | vestibule 50.35 [M]; hall and rotunda +4 marble steps = 50.97 [D steps, E height] | 51.5-55.2 | vestibule, ambulatory, Rotunda, Trustees Room (212), Visitors Center (213), Faculty Room |
| mezzanine offices ("3rd", 300s) | ~56.8 [E] | 57.7-60.4 | offices, not mapped |
| gallery ("4th", 400s) | ~61.6 [E: top of the inner entablature] | 63.4-65.6 | open balconies round the Rotunda |
| octagon | springing 67.95, crown 74.5 [M] | four lunettes radius 6.52 | light for the dome |
| dome | inner crown ~83.1 (105.5 ft over the hall floor [D]); outer cap to 87.64 [M] | none | |

## 2. Rooms (most characteristic first)
### 2.1 THE ROTUNDA (former main reading room) - build first
- Box: x -11.3..11.0, y -11.2..11.1, z 50.97..83.1. Centre (-.15, 0). **Octagon 73 ft = 22.25 m across, dome ~105.5 ft = 32.2 m** [D: LPC, NPS]; the events office lists it 72 x 69 ft [D]. Long sides face the four compass directions, short sides (the piers) stand at 45 deg.
- Four massive **limestone corner piers** carry pendentives; between them on each long side a **screen of 4 columns, 16 in all** [D]. Opening between piers ~13 m [E: equals the lunettes, dia 13.04 M]. Column axes suggested at -4.7, -1.6, 1.6, 4.7 along each side, on the line |x| or |y| = 11.6 [E].
- Columns: polished **dark green Vermont granite** shafts (LPC: rotunda columns granite; popular sources say Connemara marble, which LPC gives only to the two vestibule columns), **gilt-bronze Ionic capitals** [D], total height 29 ft = 8.84 m [D, one source], lower diameter ~1.05 m [E]. White/cream bases.
- Over them a full limestone entablature (z ~59.8..61.6 [E]) and **four stone galleries/balconies**; gallery fronts carry **classical wreaths and a decorative cross-bar (lattice) railing** [D], bronze-green or gilt [G]. Two levels of **oak book shelving still stand** in the galleries [D].
- Inscriptions on the entablatures of the four corner piers: **LAW, PHILOSOPHY, THEOLOGY, MEDICINE** [D].
- **Four statues on the NORTH side** above the colonnade, left to right **Euripides, Demosthenes, Sophocles, Augustus Caesar**, Istrian marble, over life size; the pedestals of the other three sides are empty [D: HMDB, CCT].
- Above: four big barrel vaults (radius ~6.5, from the lunettes at |x|,|y| 17.25 inward to ~11) over **semicircular clerestory windows with lattice of St Andrew's crosses** (match low lunette lattice of the outside) [D+M]. Pendentives, moulded ring at z ~75.6, then a smooth **sky-blue plaster dome** 70 ft = 21.3 m wide, rise ~7.5 [D width, colour; E ring/rise]. No coffers. White's note asked for eagles, stars and rays in the dome [D, probably unrealised].
- "Residue of a Pompeian colour scheme", later **multicoloured stencil patterns with gilt restored on two floors** [D: NPS] - put a red/ochre/green/gold stencil frieze on the gallery back walls [G for the pattern].
- Floor: marble; pattern not found in any text. [G] pale field, dark border, circle in the middle - TAKE FROM PHOTO.
- Today: ceremonial hall, usually empty or set with rows/round tables and a low stage. Build empty with a lectern and stage on the north side and ~60 chairs in rows as an option. 400 seats theatre style, 360 banquet [D].
- 1897-1934 state (if ever wanted): concentric **circular tiered desks with bronze lamps**, 152 seats [G on number], a reference desk ringed by four columns that carried a tall iron clock; a white wooden **"moon" ball 7 ft across hung under the dome**, taken down about 1965 [D].
- Light: daylight from the lunettes; up-lights on the entablature, warm [G]. Unmistakable: green columns with gold capitals, cream stone, blue dome, the four marble men.
### 2.2 VESTIBULE / entrance hall - build first
- Box: x -4.7..4.4, y -26.7..-17.4, z 50.35..~60.5 (two storeys: its columns are "two-story") [E size from the 3x3 coffers; D the rest].
- **Floor: marble in an octagonal pattern of red, rust, beige and gray panels; twelve bronze zodiac signs in low relief (G. W. Maynard, 1897) on eight marble panels** [D].
  - As built: the twelve signs are our own drawings in low relief (tools/cook_figures.cpp, assets/pictures/low.pic, one picture with its height in the alpha, no triangles), not Maynard's; worn bright where they stand out, brown in the hollows.
- Centre: **white marble bust of Pallas Athena** (after the Minerve du Collier in the Louvre), helmeted, on a tall pedestal (~1.4 m [G]); a **bronze lantern hangs from the central coffer exactly above it** [D].
- Walls: plaster panels bordered in acanthus, painted **green and gold, with a band of Greek fret** [D]. Ceiling: **nine square caissons** with foliate ornament, divided by laurel boughs with corner medallions [D].
- Corners: **wrought-iron lamp posts with glass globes** [D]. Entrance: bronze-and-glass double doors, **bronze busts of Zeus and Apollo either side** [D].
- North side: **four Istrian marble steps** up to the hall, screened by **two two-storey columns of green Connemara marble** [D]. East and west: marble stairs/doors to the corner rooms; busts of presidents Grayson Kirk and N. M. Butler flank the staircases [D].
### 2.3 AMBULATORY (four long + four short passages round the Rotunda)
- Long passages: between the column screens and the outer corridor wall: south y -16.7..-12.2, north 12.2..16.7, east x 12.0..16.6, west -16.9..-12.3, each ~14 m long, z 50.97..~59.5 [E]. Short diagonal passages behind the piers join them.
- **Identical marble floors; bronze low relief of the University seal set at the centre of the south passage just inside the entrance** [D]. South passage: ceiling of **five coffers, a bronze lamp from the outermost coffer at each end**; the other three passages **three bronze lanterns each** [D]. Wall panels and grilles; **central double wooden (oak) doors flanked by pilasters, three to a side** [D; one summary calls them Doric].
- Furniture: benches, busts, a few oak tables with history boards [G].
### 2.4 TRUSTEES ROOM (212) - first door on the right of the main entrance
- 28 x 31 ft = 8.5 x 9.4 m [D]; the bay it stands in is 10.5 wide, so ~1 m is wall, cupboards or chimney breast on the inner side [E]. Bay box: x 5.4..15.9, y -26.7..-18.2, z 50.97..~56.0 [E; the windows fix it: three on the porch at x 6.21, 9.24, 12.26 and one in the east wall at y -25.3, M].
- **Wood panelling floor to ceiling, ceiling of engraved panels and rosettes** [D]. Ornate stone **fireplace in the north-east with the cornerstone of King's College (1756) set in it and an iron crown at the top** [D]. Fixed boardroom table with **20 chairs, 13 more along the walls**, one chandelier, two portraits [D]. Dark oak, red or blue carpet [G].
### 2.5 VISITORS CENTER (213, once the President's Room) - first door on the left
- Mirror of 2.4: x -16.2..-5.7, y -26.7..-18.2. Panelled office room with fireplace [G], information desk, display cases with Columbia history [D: "bits of Columbia history displayed around the room"]. Good modern photo exists (Commons, 2018).
### 2.6 FACULTY ROOM (north arm, once the Law Library)
- 61 x 34 ft = 18.6 x 10.4 m [D; another page's 109 x 83 ft cannot fit]. Box: x -9.6..9.0, y 18.4..28.8, z 50.97..~60.6 (two storeys, "dramatic high ceiling") [D words, E height]. Fits the five middle bays of the north front exactly: windows at x -7.63, -3.90, -.19, 3.53, 7.25: slits .60 wide z 51.6-55.05, above them 1.5 wide z 57.7-60.3 [M]. Door from the middle of the north passage.
- Display cases of ceramics and sculpture from China, Korea and Japan; meeting/reception room, 200 theatre [D].
### 2.7 Corner staircases
- Behind the piers in the cut corners, windows at (+-18.9, +-18.9) [M]; box ~5 x 6 m each [E]. Marble treads, iron or bronze balustrade [G]. South-east/south-west ones serve visitors to the galleries. Burden Room (21 x 27 ft, board table with 11 chairs + 28, marble fireplace full of Devonian coral [D]) is somewhere on this floor: place unknown, leave out.

## 3. Way in
Main door: centre (-.15, -27.28), sill 50.37, opening 2.86 wide to z 56.88 [M]; doors.txt has -1.1 -30.8. From the plaza by the steps and the portico (floor 50.35). Straight on through vestibule, 4 steps up, across the south passage, between the columns into the Rotunda.
Basement doors (staff, step-free): north (-.49, 29.85) z 46.95; cut corners NE, NW, SE at 45 deg, z 46.93 [M].
To open the door in code: a dark board stands at y -26.95 behind it (M_DARK quad, x +-1.6, z 50.35-56.9, "portico" part of b_low.cpp) and the porch box ends at y -27.1.

## 4. Photographs to fetch
- https://commons.wikimedia.org/wiki/Category:Low_Memorial_Library_interior - 12 interior files (open first; Commons licences)
- https://commons.wikimedia.org/wiki/File:Low_Library_(Visitor_center),_Columbia_University.jpg - Visitors Center inside, 2018, Bitterteayen, own work (CC)
- https://collections.mcny.org/Collection/Rotunda-in-the-Reading-Room-of-Low-Memorial-Library,-Columbia-University.-2F3XC5U3XXAA.html - rotunda as reading room, Museum of the City of New York (rights at MCNY)
- https://projects.mcah.columbia.edu/ha/html/19c_ny_low.htm - 360 deg panoramas inside Low, Media Center for Art History (c) Columbia
- https://mcid.mcah.columbia.edu/media-record/1617_ha2012_lowlibrary_vr_002 and https://mcid.mcah.columbia.edu/node/178858 , /node/223564 - rotunda and dome, 2012 (c) Columbia
- https://ancmodlibraries.omeka.net/collections/show/8 ; items/show/83, /87, /91 - rotunda, columns, capitals, hallways, M. W. Handis (all rights reserved: look only)
- https://news.columbia.edu/news/six-secrets-low-library - Athena, fireplace fossils, columns; https://news.columbia.edu/content/moon-glow-library - the moon ball
- https://blogs.library.columbia.edu/rbml/2020/04/27/low-library-dome/ - dome section and photos; .../2020/04/13/trustees-room/ - Trustees Room, 1897 and now; .../2020/05/18/offices-of-the-presidents/ - room 213; .../2020/05/26/low-library-furniture/ - the reading room desks and chairs; .../2020/04/20/low-and-gould-memorial-libraries/
- https://eventmanagement.columbia.edu/content/low-library-rotunda ; /low-library-faculty-room ; /low-library-trustees-room ; /low-library-burden-room - present state, colour
- http://s-media.nyc.gov/agencies/lpc/lp/1118.pdf - designation report with photographs and the best written description (READ IN FULL when the host is open)
- https://npgallery.nps.gov/NRHP/GetAsset/NHLS/87002599_text (text) and https://npgallery.nps.gov/AssetDetail/NRIS/87002599 (photos), public domain
- https://digitalcollections.nypl.org/items/c5e5c820-c617-012f-a187-58d385a7bc34 - "Interior of the Columbia University Library", A. T. Beals (PD, NYPL)
- https://www.flickr.com/photos/wallyg/1023775360 - Low, with rotunda text; https://www.hmdb.org/m.asp?m=98499 - the statues' marker
- https://www.superstructures.com/wp-content/uploads/2021/04/Low-Memorial-Library-Lucy-Moses-Nomination.pdf - south ambulatory and door restoration, photographs
- https://www.college.columbia.edu/cct/issue/springsummer-2022/article/happy-125th-birthday-low and .../winterspring-2023/article/four-great-thinkers-reside-low-library - statues close
LOC Detroit negatives of Low (2016803367, 2016804796, 2016809536, 2016811036, 2016803169) are outsides as far as the records tell.

## 5. Sources and doubts
LPC LP-1118 (vestibule, passages, columns, dome, 73 ft), NPS nomination (105.5 ft, pier inscriptions, stencils, floor naming: NPS "main floor" = Columbia 2nd floor), eventmanagement.columbia.edu (room sizes), Columbia blogs and news as linked, Wikipedia "Low Memorial Library", daytoninmanhattan.blogspot.com/2010/08 (29 ft columns).
Conflicts: granite or Connemara for the 16 columns (use green granite, near black-green with fine pale flecks); 73/75/85 ft across in old papers (short/long diameter); gallery and hall levels here are fitted between documented heights and the outer windows, not surveyed. Column positions, vestibule plan size, dome ring: estimates.

## Through the day

The Rotunda at eight moments, `docs/img/rooms/low_hours.jpg`: above with the meter that made every hour alike, below as it is: a storm is darker than a grey day, dusk is no longer a cellar, and no snow lies on the floor.
