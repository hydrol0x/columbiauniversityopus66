# Rooms: the ten things that most make one say "this is a game"

Walked on 28 December 2026 at eye height (1.66 m), native, Standard (tier 1), 13:00 and 18:30 under broken clouds: Butler (lobby, stairs, corridors, 209, 301, stacks), Low, Lerner, Hamilton, John Jay, the chapel. 60 places twice, about every 6 m, and six views of the stacks
(`tests/inside_stacks.txt`, night). Views: `views_day.txt`, `views_evening.txt` (`--tier 1 --shots LIST DIR --size 960 600`). Judged by me and, without knowing my opinion, by a second pair of eyes that saw every picture at full size. Nothing here is mended yet. Picture: `ten.jpg`, same numbers.
Costs are sizes of work (small: one place in the code; middle: several places and pictures to compare; large: two sessions or a new part), not time per frame, unless it says so. Baking a house again takes 1 to 4 minutes, by house. "Rooms" is `src/in_*.cpp`, `src/inside*`, `shaders/inside.frag`; "renderer" is shared or side A's.

| | What | Where it is worst | Whose | Cost |
|---|---|---|---|---|
| 1 | **Reflections in large glass tear in the evening** into grains, brush strokes and fog. A photograph shows a second, faint, sharp picture of the lit room. | le02e to le10e, bu17e, jj03e | renderer (`ssr.frag`); a way round it lies in the rooms: glass takes the baked surroundings of its room where the screen knows nothing | middle; must be judged in motion |
| 2 | **Lamp light lies in angular patches** on ceilings, soot-like smudges on walls over shelves and in corners. True light falls off evenly round each lamp. | bu13 to bu16 (ceiling of 209), bu07, bu08, lo08, ha04 | rooms (baker: points of light too far apart on large ceilings, too few rays) | middle, and one bake of the houses concerned; packs may grow a little |
| 3 | **Nobody is there.** Laptops, coats and cups at 13:00, and not one person in the dining hall, Lerner's ramps or the reading rooms. | jj03, jj04, le02 to le11, bu13 to bu17 | people (passers-by) with places to sit and stand from the rooms | large; costs time per frame, so only a few near ones on telephones |
| 4 | **In the evening everything is one orange**: stone, plaster and floor the same honey, brown wood red. A camera turns its white towards the lamps. | bu01e to bu12e, lo01e, ch01e to ch06e, jj01e | camera (`post.frag`, white balance in `render.cpp`), by the lamps of the room one is in | small; changes the look of every room by night, so side A's word and pictures first |
| 5 | **Things do not touch the floor**: no tight dark line under feet, bins, bags and benches, no soft shadow beside them. | le11, le12, ha03 (bin), ha06, jj04 (bag), lo06 | rooms: a dark foot under each thing, laid down with the baked light | middle; hardly any time per frame |
| 6 | **A woven pattern in the sheen of floors**: rubber and polished stone look like cloth. | le01 to le11, lo06, lo07, bu14 (table tops) | renderer (`ssr.frag`, how its rays are strewn and gathered), same place as 1 | with 1 |
| 7 | **The next room and the window are flat white by day**, with a glow round them, while the globes in one's own room look switched off. Some of it is true of cameras, not a whole dining hall. | bu03, bu06, bu09, bu12, jj01, jj02, lo03 | rooms and camera: daylight in rooms with large windows is some two stops too strong against their neighbours | middle, much trying, one bake |
| 8 | **Long bare walls without a trace of use**: no switches, sockets, room numbers, vents, scuffs at bag height, worn edges. | bu10 to bu12, ha03, ha08, jj05, jj07, le01 | rooms (Kit: one call that furnishes a corridor by rules, wear in `inside.frag`) | large by number of houses, each small |
| 9 | **Perfect rows and one and the same poster.** Hundreds of chairs at the same angle; the green landscape hangs on every board. | lo04 to lo07, ch01, ch02, ha07; bu09, ha03, ha05, le08 | rooms (small turns and gaps by chance, more sheets) | small |
| 10 | **Things too plain or patterns too bold**: white boxes for screens on the circulation desk, wall lights as white boards, coloured blocks in the vending machines, chalk veins in black marble, a brass lift door like a cloud, coarse grain on doors. | bu07, jj06, jj01, bu02, bu05, ha03, lo08 | rooms | middle, many small things |

## Plain faults, all in the rooms, each small

- a. Two floors in one place, so that stripes flicker: the landing before Butler's painting (bu02, bu04), the landing behind the columns in Low (lo02).
- b. Cracks of light along the slopes of the ceiling in Hamilton 702 (ha07).
- c. A chequered gap where the underside of Hamilton's west stair meets the wall (ha04).
- d. A black stub floats under each hand rail of Butler's stair (bu05).
- e. A vein of the marble runs on across the painted wall of John Jay's stair (jj07).
- f. "Arthur W. Diamond Law Library" is half lost against the glass (la01).
- g. A saw-toothed edge on the white reveal between circulation hall and reading room (bu06).

## What holds

The reading room 301 by day and by night, the stacks, the Rotunda by day, the chapel's brick and lamps, Lerner's view out to the brick front opposite.

## Where I would begin

The plain faults, then 2, 5 and 9: all in the rooms, no other session needed, and one bake serves all. 1 and 6 are one piece of work in the renderer and give the most by night. 4 is cheap but touches the look and wants a decision.

## Mended on 28 December, evening (`docs/img/rooms/faults_before_after.jpg`)

- **a, b, c, d** gone: landings, 702 (slivers of the roof in the corners, no cracks), the stair between two walls, rails that bend back to the wall.
- **e**: the line is a hairline in the plaster, left as it is. **f, g** are open: the text of that sign was not found in the sources of the rooms, the saw-toothed edge did not show from near by.
- **5**: a dark line under every foot and a faint shade under chairs (`InsideArt::spots`, `shaders/spot.*`), found from the shape of each thing when its house loads; no pack is larger for it. `NOSPOTS=1` without. When a chair is drawn out (`claude/interact-1`), its spots have to go with it.
- **2**: broad ceilings and walls have a budget of corners of their own, shared by area and ranked by what is bright: before, niches behind books took nearly all. Packs 154.3 to 159.1 MB as they lie here.
- **9**: four kinds of posters, chairs in Low set out less exactly. **10**, a part: screens on the circulation desk.

## 4, the orange evening: a pair, and a photograph that speaks against it

`docs/img/rooms/evening_white_pair.jpg`: left as now, right with the eye half used to the lamps (`HALFWHITE=.5`; off unless it is set). It goes by the colour of the light that falls on the things of the room and by the share of the lamps in it, so rooms without windows change by day too. Out of doors nothing changes: Butler from the lawn at 18:30 is the same to the pixel.
Red over blue, Butler's lobby: photograph (Commons, "Butler Library Lobby.jpg", looked at only) stone 9.9, plaster 2.8 to 6.5, vault 3.0. Ours as now: stone 3.7, plaster 1.9, vault 3.7. With the eye half used: 2.6, 1.4, 2.9. **That camera saw far more orange than we show.** It is one photograph with one setting of its white; but it says that the list called something a fault that a camera does as well. Butler's stone has been made browner again after it.

## 1, torn glass: the cause

In Lerner it is not `ssr.frag` but the rooms' own `shaders/clear.frag`: a ray that passes far behind a bar counts as a hit, and where the screen knows nothing the pane falls back on a picture of the room of 64 by 64, so that sharp and blurred lie side by side with a torn border. Testing the hit more strictly only moved the tears (tried, taken back).

### The remedy: the windows mirror the room by night (`InsideArt::reflect`, `shaders/pane.frag`, `shaders/roompane.glsl`)

The room is drawn once more, mirrored in the plane in which most glass is seen, at half the size, plainly: colour and baked light, no grain, small things left out except lamps. Panes in that plane take their picture from it, those of the rooms (`clear.frag`) and those of the one sheet of all glass (`glass.frag`: Butler 301). Others search as before. Pair: `docs/img/rooms/panes_pair.jpg`.

- On at the middle and the best quality, in the evening (sun below 2 degrees), within a house. `PANES=0` turns it off, `PANES=1` turns it on. By day and out of doors the picture is the same to the pixel.
- Only that part of the picture is drawn where the panes stand, and only the rooms that the mirror sees: Butler 209 fell from 440 000 to 69 000 triangles without a point changed.
- Memory: 12 bytes for each point of the half picture: 6 MB at 1920 by 1080, 25 MB at 3840 by 2160. Nothing to download, no new bake.
- Time, drawn by the processor (there is no card here), 1280 by 720, median of nine readings of eight pictures each, what the pass costs as a share of the whole picture, Standard: Lerner 7.4, 4.5 and 4.6 per cent, Butler 209 1.8, Butler 301 3.1 and 3.7, John Jay 4.8.
- In a browser (Chromium, middle quality, Butler 301): no error of WebGL.
- People: the four nearest whose image falls on a pane, who stand in the room on this side of the glass, oneself first, also when one sees through one's own eyes (`InsideArt::mirrored`, `shaders/person_pane.frag`; `PANEFOLK=0` without). They are the slim shapes that throw the shadows, in their own colours. Heads of their own have a plain hairline there. The player alone costs .2 per cent of a picture. Six cost 1.3 per cent in Butler 209, where the sills are above their heads, and 1.4 in Lerner; so it is four, and only where a pane is: with six people in the room .8 and 1.0 per cent on Standard, .6 and .7 on High (evening, 1280 by 720, median of eight to eleven readings of eight pictures, on the processor). Pair: `docs/img/rooms/panes_people.jpg`. What somebody holds or rides is not in the mirror.
- Still to be seen: lamps are a little soft; one plane at a time, the change from one to the next is sudden.

## The woven sheen of floors: applied on 29 December, after a yes from both sides

Cause: every point of a glossy floor asks for one ray only, at half size, in a regular order of the noise; blown up, that order is a weave. `light.frag` already puts the finds of nine neighbours together, but only on wet ground. The patch lets surfaces in rooms do the same. Pair: `docs/img/rooms/sheen_pair.jpg`. Low Plaza in the wet, four views: the same to the pixel. Cost: up to nine more readings of two pictures for each glossy point in a room.

## Pink smears and blue blotches on the wet plaza: applied on 29 December, after a look at a new pool (1 -81.5, 19:30 on 20 October)

Cause: not `ssr.frag` (without it they stay) but `light.frag`: wet ground mirrors the sky as if it were nearly smooth. Its roughness would spread the sky over many degrees, yet it reads the sky picture only one to two degrees wide, so one pink cloud or one gap of blue stands on the bricks as a blotch. Metal has had the wide reading for the same reason. The patch gives it to wet rough ground; puddles stay sharp: seen with the pools of `claude/day-cycle` (66aa856d5). Pair: `docs/img/rooms/wet_sky_pair.jpg` (20 October, 18:15, noon and 19:30, from -6 -78). No cost.

## 8, bare walls of corridors: `Kit::lived()` (`src/in_lived.cpp`)

One call after a house is built. It finds where the wall is free (bare plaster, paint or block beside a floor one can stand on, clear of all that hangs or stands there) and hangs by rules: switches beside doors, fire alarms with their horns some 19 m apart, extinguishers with a sign some 21 m apart, thermostats, sockets, notices with tape at their corners, now and then tape alone, scuffs at the height of bags and trolleys. The list of houses and rooms stands at its head. The same house comes out the same every time. `NOLIVED=1` before a bake leaves it out. Pictures: `docs/img/rooms/corridors.jpg`. Scuffs are little shapes, not paint in `inside.frag`, and end at 11 m.
Seventeen houses baked anew. Butler's corridors are stone and stay bare. Also mended: a notice board in Milbank hung across the frame of a door.

## Sun under the ceiling of Butler 209 (mended on 29 December, `docs/img/rooms/sun_209_pair.jpg`)

In October at 13:00 bright arches lay on the mouldings of the north wall. The storey above has windows, but no floor, and the ceiling of the room is a thin sheet: what hangs just under it lay within the tolerance of the shadow map. In the maps a ceiling now lies .25 m higher (.45 and .60 m in the coarser ones; `uLid`, `uLift` in `inside.vert`). Left over: single specks at the far end, some 27 m off, gone from near by. The lift ends 3 cm under the floor of a true room above (`above()` in `inside.cpp`): lifted further the library's ceiling in the Northwest Corner Building stood through the floor of the hall over it and took a strip of evening sun from it. Looked at with a low sun, 20 December 8:45 and 15:30, with and without the lift, 30 views in Uris, Lerner, the Northwest Corner and Diana: no sun comes in over the heads of windows.

A second and larger cause, in the browser and in the window (`docs/img/rooms/sun_leap_pair.jpg`, picture 4 after a leap, before and after): whoever leapt into a house stood in it before its rooms had come. The kept shadow maps had been drawn without them, and were drawn again a few tiles at a time: until then the sun fell through floor and ceiling, for about 40 pictures natively and for minutes in a slow browser. This was so in every house one can leap into. Now, if the eye is inside a house when its rooms come, its tiles are drawn in that same picture (`Renderer::spoil`, last argument). Who comes on foot sees no change. Looked at: Butler 209, John Jay and Kent at 9:00, 13:00 and 16:00 on 16 October and 20 December, with the cascades; the same with the kept maps, but for Kent in December; the three rooms once in the browser (16 October, 13:00). In Kent at 9:00 in October a narrow band of sun lies on the long table: by its direction it comes through the glass in the east wall.

## Walk through the corridors of 17 houses (29 December)

Both ends of each corridor at eye height, 56 views of houses drawn alone, and 16 of them once more in the whole campus on 16 October at 13:00. Bright stripes along floors and walls belong to a house drawn alone (`--inside`): its shell is not there, and the sun falls between the rooms. In the campus there are none. Left over: single specks of sun on the edge of a door frame in Dodge's west corridor; they were there before and come from the thin wall behind.

## Sun under the ceiling of Butler 209 (mended on 29 December, `docs/img/rooms/sun_209_pair.jpg`)

In October at 13:00 bright arches lay on the mouldings of the north wall. The storey above has windows, but no floor, and the ceiling of the room is a thin sheet: what hangs just under it lay within the tolerance of the shadow map. In the maps a ceiling now lies .25 m higher (.45 and .60 m in the coarser ones; `uLid`, `uLift` in `inside.vert`). Left over: single specks at the far end, some 27 m off, gone from near by. The lift ends 3 cm under the floor of a true room above (`above()` in `inside.cpp`): lifted further the library's ceiling in the Northwest Corner Building stood through the floor of the hall over it and took a strip of evening sun from it. Looked at with a low sun, 20 December 8:45 and 15:30, with and without the lift, 30 views in Uris, Lerner, the Northwest Corner and Diana: no sun comes in over the heads of windows.

A second and larger cause, in the browser and in the window (`docs/img/rooms/sun_leap_pair.jpg`, picture 4 after a leap, before and after): whoever leapt into a house stood in it before its rooms had come. The kept shadow maps had been drawn without them, and were drawn again a few tiles at a time: until then the sun fell through floor and ceiling, for about 40 pictures natively and for minutes in a slow browser. This was so in every house one can leap into. Now, if the eye is inside a house when its rooms come, the first three maps are drawn anew in that same picture (one line in `inside.cpp` where `stood` is kept; found on `claude/day-cycle` at the same time, whose form of it this is). Who comes on foot sees no change. Looked at: Butler 209, John Jay and Kent at 9:00, 13:00 and 16:00 on 16 October and 20 December, with the cascades; the same with the kept maps, but for Kent in December; the three rooms once in the browser (16 October, 13:00). In Kent at 9:00 in October a narrow band of sun lies on the long table: by its direction it comes through the glass in the east wall.

## Walk through the corridors of 17 houses (29 December)

Both ends of each corridor at eye height, 56 views of houses drawn alone, and 16 of them once more in the whole campus on 16 October at 13:00. Bright stripes along floors and walls belong to a house drawn alone (`--inside`): its shell is not there, and the sun falls between the rooms. In the campus there are none. Single specks of sun on door frames and skirtings in Dodge's two corridors came through the thin south wall from the empty shell behind it; a dark slab stands behind that wall now, out of sight (looked at on 16 October at 13:00).

## Kent Hall's doors, seen from inside (29 December, `docs/img/rooms/kent_doors_pair.jpg`)

- The papers on the glass were flat patches with pale steps on them from behind, and at times also from outside. Their backs now stand a hair behind the fronts everywhere, paler, with the print shining through line by line, no words (`src/flyers.cpp`; for all single sheets on doors).
- Before the east door stood a dark wall in place of the campus: the strip under the portico counted as solid house, and its dark core (`src/cores.cpp`) was drawn behind the door. Cores now keep three metres away from the doors and windows of every house one can walk into.
- The lamps painted behind the panes for those outside (`glint`, `src/b_kent.cpp`) belong to the lit set now and are gone from within.

The patch in `patches/` (who sits behind the eye stays in the mirrored pane) costs, John Jay at 19:00, 1280 by 720, on the processor, by turns: Standard 1.2 per cent with four people more, High 3.3 per cent with eleven more; the panes themselves are about half of that. Behind leaded glass it is hardly seen.

## Bars of windows that showed twice from inside (29 December, `docs/img/rooms/bars_pair.jpg`: Casa Italiana, Faculty House, Barnard Hall, before | after)

The campus's own sash is always seen from within, for its windows are only opened (`FrameData::win`, `trueRoom()`) for an eye outside; the room's sash stood behind it. `--insideshade` now also counts how much of each window is covered by bars of the campus's model in metal or wood, from 15 cm before to 34 cm behind the plane, and writes the windows over 4 per cent into the plan (`bars 3 5 7`, numbers of the gates). When such a room goes to the card the bars of its own sash are left out (`leaveBars()`, `src/inside_pack.cpp`); its outermost frame stays, it covers the joint with the shell. The packs are unchanged. It needs `trueRoom()` as on `main` since 29 December, which keeps those outer bars for an eye outside; the line is the same here. To be run again when the windows of a house have changed (`BARS=1` tells each window).

Still twice from inside, because the outer bars are of plain paint and `trueRoom()` takes those away for an eye outside: Earl Hall (17 windows), Fayerweather (6), Law School (5), Union Seminary (23), Casa, Dodge gym, the Jewish Seminary and Pupin (1 each).

## Signs, notices and all that is written indoors (29 December, `docs/interiors/signs.jpg`, before | after)

Looked at from 50 cm and from 2 m. Worst first: boards with nine sheets in rows, pixel headings and grey dots for print; EXIT wider than its box and pink; posters with blocks in place of letters; blocks on the backs of books; bars on the menus of Ferris Booth Commons and stripes on the screen in John Jay; room numbers as bare letters on the wall; extinguishers without a label; chalk in a printed face; office notices framed as pictures.

- **One new picture for all print**, `assets/type/pages.png` (2048 x 2048, .81 MB, drawn by `tools/cook_pages.py`; two inks, paper and colour come from the shader; 512 at Low): fifteen notices, a measured drawing of a garden gate of our own, columns of prose with names for books and shelf marks under it, eight figures, eight labels. All of it our own and plain: no names of people, no marks, nothing that claims to come from the university. `sheet()` and `backs()` in `inside.frag`.
- **Kit**: `noticeBoard` (sheets of four sizes, askew, curled, pinned or stapled, none twice on a board, frame of oak or metal), `hang` (one such sheet, also with tape), `very` (a chosen part of a page), `number` (plate with rim, screws, raised number and dots for the fingertip), `stud` (heads of screws and pins), `exitSign`, `extinguisher`, `lift` with its load plate. `sheet()` up to 30 cm is taped and a little askew, from 40 cm on it is a framed print. `in_modern.h`: poster with a drawing that fits its words, stickers, labels on alarms, bins and push plates. `in_used.h`: `sheetPoster` with text and figures one can read, `chalk`.
- Two flat things less than a millimetre apart flicker once packed: a pack holds places to about a fifth of a millimetre. Everything laid on paper stands a millimetre off.
- Low cannot read small print close by (512); headings stay readable.
- Not done: names on doors where our plans have no number, the food in the trays, `Hartley`'s small cards.
- Cost (measured again, see below), with the glass that came after it: Hamilton some 40 cm before an extinguisher about +3.5 % of a frame, Butler 209 nothing to be seen, Uris before the drinks machines about +6 %, nearly all of it their glass. Whole frames scatter by 5 to 10 % between runs. Download: packs +1.6 MB over all 51 houses, the picture .81 MB. Not yet seen in a browser.
- A fresh pair of eyes, shown eleven pairs unmarked and in mixed order, took the new one in all eleven; what it still found (the same four figures everywhere, cut labels, numbers too high on their plates) was mended after that. The houses named in `docs/GIVEAWAYS_INDOORS.md` were done after it and have had no second look.

## Glass and mirrors (29 December, `docs/interiors/glass.jpg`, before | after)

- **Things may carry clear glass** (`InsideArt::small`, `inside.cpp`; `ONLYCLEAR` in `inside.vert` and `clear.frag`): goblets and bar bottles in Faculty House, jars and cases in Havemeyer, bottles and pane of the drinks machines, tumblers in Ferris Booth. Use `look::CLEAR` in a `thing`; its triangles are put last in the pack and drawn in the pass for clear glass, both walls (on Low the near one). They keep no sun away, throw no shade and do not count for a thing's own shade: powders in jars and the backs of cases were black for that reason. Corners of a large plain face that all lie in nooks make the whole face black: divide it.
- Inner doors to rooms that are not there have obscured glass (`PANE`, a0 1). Dark flat panes read the room's picture through a cubic curve: windows in them were flames.
- Outer bars: white copies (`ck::white`) count now: Fayerweather 11 of 11, Earl 17 of 17, Union 58 of 133. None: Broadway Residence, the Jewish Seminary (Riverside's leaded glass is meant so).
- Beyond 4.5 m (at a drinks machine 2 m) one wall of a glass stands for both on Standard, on Low everywhere; High keeps both. What saved most was not that, but a short shader for things and ONE blending for colourless glass (mirror and dimming at once; colour is a pass of its own).
- Cost on the processor, against the version before the glass, four runs by turns: Havemeyer's corridor beside five cases about 1 % of a frame, Uris before two drinks machines that fill the picture about 5 % (accepted), Faculty House's ballroom under 1 %.
- The six pairs once more, unmarked, with baked light on both sides: the new one in all six (one of them, Fayerweather's inner door, only by a little).
- A fresh pair of eyes, twelve pairs unmarked (these six, and six of the signs that had had no second look): the new one in eleven. Its reason for the twelfth, Mathematics 312, was patches of light round the blackboard. They are NOT new: see the next point. Still named: the bar's mirror shows a smear, bottles are all of one shape with blank labels, outlines of glass are too even.
- **Correction.** `--inside` takes the light of a pack only if the pack is NEWER than `src/in_NAME.cpp`; otherwise it traces a rough one in some seconds, without a word but "light from its pack" missing. `git archive` and a fresh clone give all files one date, so every "before" picture and every "before" time of this day was made with rough light and fewer triangles (Butler 8457 instead of 13212). Costs named earlier (Butler +1.3 %, Hamilton +1.8 %, Uris +.6 %; glass 7 %) are void; those above, `signs.jpg` and `glass.jpg` were made again with the baked light on both sides. The two unmarked comparisons were made with the wrong light on the old side; what decided them (letters, glass) is the same in the new pictures, but they were not repeated. Before comparing: `touch assets/inside/*` in both trees.

## Mirrors, bottles, laid tables, carpets, tiles, lamps (30 December, `docs/interiors/mirror.jpg`, before | after)

- **`Kit::mirror(p, yaw, w, h)`**: a true mirror. A clear pane with a0 250: nothing comes through, nine tenths come back. `InsideArt::reflect()` draws the room once more behind its plane, by day too, at full size, with the glass that stands before it; one plane at a time, mirrors before windows. In the bar of Faculty House, Dodge's fitness ring, Buell's chimneypiece. On Low they show the room's own picture as before.
- **`used_in::bottle(k, 0..11)`** (`in_used.h`): twelve shapes with what is in them, their corks and caps, and a label each: names of kinds, no makers. The sheets of print (`tools/cook_pages.py`) have a fifth row for it, 2048 x 2560; four sheets of that row are free.
- Laid tables: fork, knife, a napkin folded in three. What is clear and stands on a thing marks its foot there (`feetOf`).
- Carpets (`rug()`): our own drawing after Persian ones, knot by knot from near by. Tiles (`relief()`): pressed edges, sunken joints, uneven glaze.
- Shades of lamps are brightest where the lamp hangs behind them (`shades()`; packs must be made anew).
- **On Standard** a mirror's picture has half the size, shows its own room alone (an opening to another room is filled with the room's soft picture), draws front faces only, and is left out while the mirror takes less than a fiftieth of the picture. On High it is drawn at full size with what lies behind the openings. On Low there is none.
- Cost on Standard, on the processor: before the bar 3.4 % of a picture (its 130 bottles most of it), where the mirror of the fitness ring fills a quarter of the picture about 5 %. On High that second place costs 20 %. Not measured on a graphics card. `PANES=0` turns all such pictures off.
- **Browser, walked on 30 December** (Chromium, software card, 640 x 400): Havemeyer's cases, the ballroom and the bar of Faculty House. Found and mended: the printed sheets were asked for once, before they had come, and stayed blank; the programs of mirrors, small glass and depth were asked for only when needed; and all programs of the rooms were drawn with for the first time in one picture (8.6 s there). Now each picture takes on one of them (`may()` in `inside.cpp`).
- Turnstiles of East Campus: a cabinet with round ends, a reader under a ring of light, wings of clear glass. A long foot with round ends casts its shade round them too (`feetOf`).
- Dotted lines of sun along dados (Faculty House, Hamilton, Buell, Fayerweather) show only with `--inside`, which leaves the outer walls away; looked for in all four on the whole campus on 30 December: none.

## Stars and wedges of light on walls (29 December)

Round blackboards, notice boards, pictures and doors lay stars and wedges that nothing cast, in every house. The baker halves the edges of a wall where its light changes. Where fine cells met coarse ones, a coarse triangle was halved again and again along one side, all pieces kept its far corner, and light blended along that fan drew a star. Now whoever is divided is divided along its longest side too, and so are its neighbours until all agree (`refine()`, `inside_bake.cpp`), so cells grow by and by; and nothing is spent on what is covered closely on all sides (the wall behind a board), where half the cells lay. All 52 packs were baked anew: 165.6 -> 172.4 MB (+4 %). `DUMPBOX` prints how a wall is divided. Left over: soft patches on broad ceilings between lamps (Faculty House).
