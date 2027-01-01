# Large packages that are free to take

Gone through on 31 December 2026 against the source and the commits. Small things stand in [BACKLOG.md](BACKLOG.md); its letters (W1, S26 and so on) are used here.

How this list works, for people and for their agents:

1. `git pull` first, and read this list again before starting anything.
2. **Before the first change, mark it as in progress.** Write `IN PROGRESS: name, date, branch` under "Taken by", for example `IN PROGRESS: Sam, 25 Dec, skyline`, then commit and push that line alone to main at once. An agent writes the name of the side it works for. If the push is refused, somebody was quicker: pull and look again.
3. What is marked as in progress is not touched by anybody else. One name to a package, and only the files of that package; if others are needed, say so in the line.
4. Larger work: bring the date up to date once a day and add in a few words how far it is. A mark whose date is more than three days old may be taken over, after asking the one who set it.
5. When it is on main and checked, move it to "Done" with the date and the commit. What is left over goes in as a new line.
6. Whoever stops without finishing takes the mark away again and writes where the unfinished work lies (branch or commit).
7. New things are added at the end of the table. Small ones stand in BACKLOG.md and are marked, crossed off and handed back in the same way.

The unfinished edits of 25 December (skyline, parks, signs, clutter, night, Dodge) that this page used to name are in the history of `main` by now; there is nothing to fetch.

## In work on 31 December

State at 22:15 UTC. One branch each, all of side A, for the next landing. Files named here are taken until it is through.

| Package | Branch | Files | State |
|---|---|---|---|
| Sound of people (T1) | `help/sound` | `src/sound_*`, `src/scenes.cpp`, `src/online.*` | written |
| Menu, keys, gamepad, four levels of quality (T5) | `help/controls` | `src/panel.*`, `src/pad.*`, `src/keymap.*`, `src/grade.*`, `src/main.cpp`, `README.md` | written, tested |
| People: feet on stairs, posture (T3, T4) | `help/people` | `src/people*`, `src/treads.*` | written |
| Lit windows, banks and salons (T6, Y1, Y6) | `help/nightwin` | `shaders/facade.glsl`, `shaders/rooms.glsl`, `src/shops.cpp` | written; the windows wait for a yes |
| Glow of the city, sunset, open shade (Y2, Y4) | `help/sky` | `src/daylight.cpp` | written; waits for a yes |
| Sidewalks, tree pits, median, side streets (T2, T10, T11) | in help/batch | `shaders/marks.glsl`, `src/area_pits.cpp`, `src/area_plates.cpp`, `src/area_broadway.cpp` | written, not looked at |
| Paving of College Walk and Revson Plaza (T13) | `help/plaza` | `shaders/plaza.glsl`, `shaders/gbuffer.frag` | written in part |
| Rain at night, bugs of the snow (T7, T8) | `help/wet` | `shaders/soak.frag`, `shaders/gtao.frag` | written |
| Underpass, yards (T12, T15) | `help/yards` | `src/underpass.cpp`, `src/bounce.cpp`, `src/area_oldquad.cpp` | written |
| Rock of the parks, holes (T9, S25) | `help/parks` | `src/area_morningside*.cpp`, `src/area_riverside*.cpp`, `shaders/schist.glsl` | begun |
| Distance and roofs (T14) | `help/distance` | `src/skyline.cpp`, `shaders/skyline.frag`, `src/campus.cpp` | written |
| The ride at 116th Street (T16) | `help/subway` | `src/in_subway.cpp`, `src/train*`, `src/ride.*` | written, tested |
| Browser and computer on one line (T18) | `help/webjoin`, `help/join` | `web/`, `server/`, engine | joined, tests under way |
| Walking the campus in a headset (PC VR over OpenXR, Windows) | `claude/vr` | `src/vr.*`, `src/pad.cpp`, `src/winport.h`, `dist/windows`, `docs/VR.md` | written; owed: the walk with a real headset, speed, memory of a 4 GB card. `main` has none of it |

## Free, by what one sees most

Hours are for one helper, estimated.

| Package | What is missing | Files | Hours | Taken by |
|---|---|---|---|---|
| Thin things that shimmer | twigs, wires, chains and far rails crawl while one walks (W3); whitish leaves after stepping outside (W2). Needs moving pictures | `shaders/taa.frag`, `shaders/skytree.frag` | 4 to 6, uncertain | |
| People from near | what stands in W5: hands, hips, collars, armpits, hoods, hair in low sun, caps. After `help/webjoin` | `src/person.cpp`, `src/gesture.cpp`, `src/wardrobe.cpp`, `src/face.cpp`, `tools/person` | 6 to 10 | |
| Heights round Low Library | steps and plaza 0.15 to 0.46 m too high (W1); needs a new cook and new light | `tools/campus_layout.py`, `src/b_low*.cpp`, terrain | 8 to 12 | |
| Amsterdam Avenue and Morningside Drive, 110th to 116th Street | 22 finds that failed two judges ([P4.md](flags/P4.md), S26) | `src/b_cathedral.cpp`, `src/b_close_houses.cpp`, `src/b_stlukes*.cpp`, `src/b_parkway110.cpp`, `src/area_amsterdam.cpp` | 8 to 10 | |
| Shop signs and shop fronts | goods in even rows, projecting signs, canopies (W8); after `help/nightwin` | `src/shops.cpp`, `src/area_shopprint.cpp`, `src/area_cloth.cpp` | 5 to 6 | |
| Pavements where plans meet | dropped kerbs, driveways, slabs that change tone (W9, W10, S28) | `tools/paving.py`, `src/kerbstones.cpp`, `src/area_markings.cpp` | 5 to 6 | |
| Colours of single buildings against photographs | S7: Philosophy, cathedral, Schapiro, Pulitzer's gate, roof edge at 122nd Street, hospital; and Pulitzer's doors (W4) | the `src/b_*.cpp` or `src/area_*.cpp` of the building, never the shared shaders | 3 to 4 | |
| Trees and plants, what is left | S12 to S14, W6, W7; see "Trees and plants" below | `src/trees.cpp`, `src/flora*.cpp`, `src/b_planting.cpp`, `src/seasons.cpp`, `tools/cook_shrub*.py` | 5 to 6 | |
| Realism pass: find what gives it away | on campus: night, rain, snow; every other part of the map by day and night; see below. Several can do this at once, each in a part named in the line | `docs/REALISM.md`, pictures in `docs/realism/` | 3 for each part | |
| Glitches: find and mend | no end to it; see below. The same rule | the file in which the fault arises | open | |
| Things on the pavement | coffee carts and fruit stands still toy-like; news boxes, bags, bicycles and scooters were rebuilt (`f5db57d99`, `d901bae5f`), food trucks too (`5d0a1ea4e`) | `src/area_clutter.cpp` | 3 to 4 | |
| Lerner from outside | glass front as a mirror of trees and Furnald, uneven panes (S2) | `src/b_lerner*.cpp`, `src/lerner_*.inl` | 2 to 3 | |
| Birds and squirrels, more lifelike | plumage, fur, movement; see below | `src/bird*`, `src/squirrels.cpp`, `src/soar.cpp`, `shaders/bird.*`, `shaders/soar.*`, `tools/birds` | 6 to 8 | |
| Interactivity, what is left | see below | `src/interact.*`, `src/things.*`, the file that builds the thing | by the thing | |
| Flat and oversimplified things | yards, roofs and side streets are free; College Walk, Broadway and Amsterdam Avenue are done; see below | the file in which the thing is built | open | |

## Done

| Package | Date | Commit, and what is left |
|---|---|---|
| Insides of buildings: 52 houses | 25 to 31 Dec | `9380f9cfe` and before; [INTERIORS.md](INTERIORS.md), [GIVEAWAYS_INDOORS.md](GIVEAWAYS_INDOORS.md); S1 |
| Trees and plants, first to third round | 27 to 31 Dec | `7b5feadaa`, `427fdf234`, `40def460b`; [TREES.md](TREES.md) |
| Uris; Dodge's north front | 24, 25 Dec | `e37863251`, `14dafefa3` |
| Law School bridge and International Affairs | 25, 30 Dec | `06405d807`, `39e27b257`; S12, C16 |
| Realism pass, campus by day | 25 Dec | `d5f668bd4`; four of 13 open finds left ([REALISM.md](REALISM.md)) |
| Air conditioners | 25 Dec | `d625bc054`; left: covers and foam in winter, a cable, damp spots in summer, ducts beside roof machines |
| Flyers and notices; accessibility door buttons | 25 Dec | `208a83c2d`; left: no plastic sleeves or light through paper; print on the plate at Hamilton's north door is a guess |
| Places flagged on walks (142 and 19) and the streets round the campus | 26, 27 Dec | [FLAGS.md](FLAGS.md); left: P4, above |
| Night on campus: colours, halls behind doors, shades | 30, 31 Dec | `4ccfd1f13`, `2b3738da2`, `e1cbffb57` |
| Vans and trucks: shapes and paint | 31 Dec | `09e1abe3c`, `3882a6454`, `777e24494`, in help/batch |
| New heads and clothes of the crowd | 27 to 29 Dec | `0e49b7690`, `273705782` |
| The big holes in the world | 27, 28 Dec | `0ff763f0c`, `459ebdf76`; left: S25 |

## More about some of them

**Trees and plants**

- Leaves close by: shape by species, thickness, curl, veins, holes and spots, light shining through from behind (done on 29 December, `e30d8061c`), a waxy sheen; no flat cards seen edge on, no leaves that repeat in the same turn.
- Crowns: light and dark clumps, gaps in which one sees sky and branches, an outline that is broken up, each tree of a species different. Compare at 3, 15 and 60 m.
- Seasons: every tree its own date in autumn (done), thin first leaves and blossom in April, buds and twigs in winter, fallen leaves below their own tree (done).
- Beds, hedges and tubs: BACKLOG S13 and S14; needles of the yews close by, worn gaps, leaves and earth below the shrubs.
- Wind: trunk, limb, twig and leaf each at their own pace; still air is almost still.
- The frame may not become slower: `--bench` before and after. College Walk was planted anew after today's state on 29 and 30 December.

**Birds and squirrels**

- Birds close by (1 to 3 m): feathers with layers and edges, folded wings that lie on the body, legs and feet with scales, an eye with a highlight, bill of horn; the shine on the neck of pigeons and starlings that changes with the view.
- Movement: short, sudden turns of the head, the pigeon's nod, hopping against walking, weight on landing, preening, puddles; wings that bend and fan in flight, not two stiff plates.
- Squirrels: fur with length and a pale edge against the light, the tail as a cloud of hair that follows the body in waves, haste and freezing by turns, digging, sitting up to eat.
- Numbers: the sky was too full of birds. Do not raise how many there are, above all not in the air.
- Compare with films and photographs of the same species in the same position. Do not copy pictures into the assets. 

**Glitches**

- Where to look: `./build/morningside --holes` (gaps), `--zfight` (surfaces that flicker), `--walk` and `--robot CSV` (places to get stuck), `--floors`, then on foot: every path once by day, at dusk, at night, in rain and in snow, and once from the air.
- What to look for: see-through or missing faces, things that float or sink, stretched or mirrored textures, seams between two kinds of paving, trees off the centre of their pit, light coming through walls, shadows that jump, things that pop up, sound that does not fit the ground.
- Mend it where it arises, not by covering it up, and look for the same fault elsewhere before moving on.
- Each fault gets a line in BACKLOG.md with the place (x, y), what was wrong and what mended it; moved to its table of done things when mended. Faults that belong to files in work (table above) are written down, not mended.

**Realism pass**

- The question at every place: what tells me that this is not a photograph? Strange, blurred, stretched or repeating textures; bad or too simple modelling; parts that float, do not touch or run into each other; edges too sharp, surfaces too clean, too flat or too much alike; wrong size; wrong colour or shine; light and shade that do not fit; things too regular or too evenly spread; stiff movement; anything that just looks unnatural.
- The whole map, not only the campus: campus paths and courts, every building from all sides (foot, middle, roof), Broadway, Amsterdam Avenue, Morningside Drive, Riverside Drive, 110th to 125th Street, both parks. Each place from 1 to 2 m, from about 10 m and from far off; by sun, under a grey sky, at dusk, at night and in rain; at least one look in each season.
- `./build/morningside --shots LIST DIR` takes pictures from a list of places (a line: name, light, x y z, yaw, pitch, field of view), so that the round can be made in one go and made again later. Compare with photographs of the same place where there are any, and look twice: first at the whole, then at the parts.
- Each find is one line in `docs/REALISM.md`: number, place (x, y, z, yaw, pitch), light, what is wrong, what it should look like (with a link to the source if there is one), how much it gives the picture away (3 at once, 2 at a second look, 1 only close by), the file it probably comes from, and a small picture (JPEG, at most 1280 wide, under 200 KB; no photographs by others in the repository).
- The same fault in many places is one line with all its places: one cause, one mending. Look first whether BACKLOG.md has it already.
- Put the worst first. What is large enough becomes a package of its own in the table above, the rest is taken from the list like the lines in BACKLOG.md and struck through when mended. People and cars are being made anew: for them only write down what is not named above.
- After a round of mending take the same pictures again and strike through what is gone.

**Interactivity**

- The list of what one could touch or use, by how often one passes it, is `docs/INTERACT.md` on the branch `claude/interact`; it is not on `main`.
- DONE, all by 27 December: seats, steps, hands, a high five, doors and their buttons (`9caf5e328`, `src/interact.*`); the wheel on `Q` (`src/ring.*`) with drone, skateboard, pogo stick, pressure washer, sled, snowballs and chalk (`src/drone.*`, `src/board.*`, `src/pogo.*`, `src/washer.*`, `src/sled.cpp`, `src/snowball.cpp`, `src/chalk.cpp`); the map on `M` (`src/mapview.*`); endless stacks behind Butler (`src/stacks.inl`).
- Voice by nearness, online: written on the web line, comes with `help/webjoin`.
- **The subway station** at 116th Street. DONE, 28 December: platforms, mezzanine, five stairs, trains that come and go; see INTERIORS.md. Since 29 December with people who come, wait, board and get out (`src/platform.*`). Since 31 December one can get on the train, and the turnstiles turn (`src/ride.*`). Left: the station on the map.
- Left: how things in hand are seen by others online (`out.h`: drone, skateboard, pogo stick, sled; other players on the map); a place where each thing lies; sleds at Low's steps and in the parks, two people on one; drawings in chalk that are passed on, can be reported and hidden.
- Not begun: water fountains, vending machines and coffee carts, bins that take what one holds, a leaf, ball or book to pick up, crossing buttons and emergency telephones (a click and a light, no more), hire bicycles to ride, bells, feeding squirrels and pigeons, chess, an umbrella in the rain, a hand in the fountain, a telephone to take pictures with.
- One key for all of them (`E`, X on the pad) and one short line that says what it would do; both can be switched off. New keys go through `src/keymap.cpp` once `help/controls` is on `main`, and into the help and README.md.
- True to life before clever: weight, delay, a hand that reaches for the thing in the view from outside, sounds that fit the material, no glowing outlines, no floating signs. Nothing that looks like a game's points, tasks or rewards.
- Playing together: what one person opens or carries the others must see. Keep the state of each thing small (its number and its state).
- New things that move are not part of the still world: they must follow `src/kept.h`, throw a shadow, stand in the way or let one pass (`src/blockers.cpp`), and cost nothing while nobody is near.
- Each one comes with a small test: a line in the `--walk` script or a picture list that shows it before, during and after.

### Flat and oversimplified things
- Look for: one even colour over a large face; a texture that repeats or is only noise; plates and boxes without edges, joints, fixings or thickness; doors, frames and grilles drawn on instead of built; glass without a frame, seal or a room behind it; plain grey floors with a stepped edge in yards (Barnard, the south field halls, seen from above at (-200, -34), (-60, -258), (84, 88)).
- For each: a photograph or a film picture of the real thing first, then size from it, then shape before texture, then wear. A picture before and after in the commit's text or in the chat, not in the repository when it shows a photograph.
- Order: what one sees from the usual walks first (College Walk, Low Plaza, Broadway, Amsterdam Avenue), yards and roofs last.

## Before pushing to main

`python3 tools/check_shaders.py`, `python3 tools/compile_shaders.py`, `tools/check_mac.sh` (clang on Linux; finds what only a Mac refuses to compile), a build, `./build/morningside --walk tests/walks.txt`, `./build/morningside --holes quick`, and pictures before and after of the same view. New code that builds something at the start follows `src/kept.h`; `python3 tools/check_kept.py` and `./build/morningside --keep-check` test it. Files in `assets/light` are baked: only one person at a time should change them. Who lands when stands in [COORDINATION.md](COORDINATION.md).
