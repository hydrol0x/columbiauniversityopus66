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
