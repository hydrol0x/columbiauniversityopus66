# Large packages that are free to take

How this list works, for people and for their agents:

1. `git pull` first, and read this list again before starting anything.
2. **Before the first change, mark it as in progress.** Write `IN PROGRESS: name, date, branch` under "Taken by", for example `IN PROGRESS: Sam, 25 Dec, skyline`, then commit and push that line alone to main at once. An agent writes the name of the person it works for. If the push is refused, somebody was quicker: pull and look again.
3. What is marked as in progress is not touched by anybody else. One name to a package, and only the files of that package; if others are needed, say so in the line.
4. Larger work: bring the date up to date once a day and add in a few words how far it is. A mark whose date is more than three days old may be taken over, after asking the one who set it.
5. When it is on main and checked, cross it off: ~~strike the name of the package through~~ and replace the mark with `DONE`, the date and the commit. What is left over goes in as a new line.
6. Whoever stops without finishing takes the mark away again and writes where the unfinished work lies (branch or commit).
7. New things are added at the end of the table. Small ones stand in [BACKLOG.md](BACKLOG.md) and are marked, crossed off and handed back in the same way, behind the line.

The browser version and playing together are being done by the second person already and are not listed.

The unfinished work named below is on GitHub, inside the branch `claude/vigilant-cori-keo2c1`; it has not been tested or looked through. To start from it (here the skyline):

```bash
git fetch origin claude/vigilant-cori-keo2c1
```

```bash
git checkout -b skyline dfa45bc5
```

```bash
git merge origin/main
```

| Package | What is missing | Files | Unfinished work | Taken by |
|---|---|---|---|---|
| Skyline and blocks beyond the neighbourhood | distant blocks look plain, roofs, rear walls, the far side of the river | `src/skyline.cpp`, `src/city*`, `src/blocks_*.inl`, `shaders/skyline.frag`, `shaders/river.glsl` | `dfa45bc5` | |
| Riverside Park and Morningside Park | paths, walls and stairs, rock, planting by season, monuments | `src/area_riverside.cpp`, `src/area_morningside*.cpp`, `src/area_cherrywalk.cpp`, `shaders/schist.glsl` | `24deef24` | |
| Shop signs and shop fronts | real layout of the signs, awnings, print in the windows, lettering | `src/shops.cpp`, `src/area_shopprint.cpp`, `src/area_cloth.cpp` | `4611f560` | |
| Things on the pavement | bins, bags, news boxes, bicycles, food carts (still toy-like), scooters | `src/area_clutter.cpp`, `src/area_vendors.cpp` | `1e65c7f9` | |
| Night | white windows, light of shops and street lamps, wet streets | `shaders/lamps.glsl`, small parts of `shaders/light.frag` (say so first: others work there) | `b63c7a39` | |
| Heights round Low Library | steps and plaza 0.15 to 0.46 m too high, see [BACKLOG.md](BACKLOG.md) no. 51; needs the light baked anew | `src/b_low*.cpp`, terrain | none | |
| Lerner, Dodge | Lerner's glass front, Dodge's north front (BACKLOG no. 18, 30). ~~Uris~~: DONE, 25 Dec, `e3786325`; left over: the stone is too blue at dusk, joints a little strong under cloud, no door stands open | `src/b_uris*.cpp`, `src/b_lerner*.cpp`, `src/b_dodge*.cpp` | Dodge: `b618a55e` | |
| Colours of single buildings against photographs | the lilac cast of all pale stone is gone since `e3786325`; still open: cathedral stone and Philosophy Hall too light, East Campus should be grey brick, concrete walks by Earl Hall and Buell too pale, white roof edge at 122nd Street, corner of the hospital by (148, -352) | the `src/b_*.cpp` or `src/area_*.cpp` of the building, never the shared shaders | none | |
| Last holes in the world | the places that `--holes` still lists (31 looks to the sky); each fixed where it arises, with a picture before and after | the file of the building or street at that place | none | |
| Insides of buildings | rooms one can walk into, as true to the real ones as the outsides; see "Insides" below | `src/inside*`, `src/in_*`, `shaders/inside.*`, `assets/inside/` | on the second person's machine | second person (Low Library first) |
| Trees and plants, more lifelike | leaves still look a little stylised, above all close by and in the crowns; beds, hedges, tubs; see "Trees and plants" below | `src/trees.cpp`, `src/tree*`, `src/shrub*`, `src/area_beds.cpp`, `src/area_hedges.cpp`, `src/area_shrubs.cpp`, `src/flora_beds.cpp`, `src/season_beds.cpp`, `src/canopy.*`, `shaders/leaf*.glsl`, `tools/cook_*leaves.py`, `tools/cook_shrub*.py`, `tools/cook_twigs.py` | none | TAKEN: side B, 25 Dec, begins after the first online release, branch `claude/trees` |
| Birds and squirrels, more lifelike | plumage, fur, movement, behaviour; see "Birds and squirrels" below | `src/bird*`, `src/squirrels.cpp`, `src/soar.cpp`, `shaders/bird.*`, `shaders/soar.*`, `tools/birds` | none | |
| Glitches: find and mend | no end to it: walk about, look for what is broken, mend it; see "Glitches" below. Several can do this at once, each in a part of the map named in the line | the file in which the fault arises | none | |
| Realism pass: find what gives it away | walk the whole map and write down everything by which one sees that it is not a photograph; finding and listing, not mending; see "Realism pass" below. Several can do this at once, each in a part of the map named in the line | `docs/REALISM.md` (new), pictures in `docs/realism/` | none | campus between Broadway and Amsterdam, 114th to 120th Street: DONE by day, 25 Dec, branch `giveaways` (23 finds mended, 13 open in REALISM.md; night, rain, snow, roofs and views from the air not looked at); all other parts of the map are open and free |
| Law School bridge, SIPA and what lies round it | the owner finds many things there subtly wrong, the tables first of all; everything to be checked piece by piece against photographs of the real place; see "Law School bridge and SIPA" below | `src/area_revson*.cpp`, `src/area_tables.cpp` (the part for Revson Plaza), `src/b_law.cpp`, `src/b_sipa.cpp`, `src/b_wien*.cpp`, `src/b_casa.cpp`, `src/b_eastcampus.cpp` | none | DONE, 25 Dec (on main); left over: leaves of the long bed too small, trees in Wien court too yellow, the underside of the deck and 118th Street not looked at closely |
| Interactivity | decide which things on the map one can use and how, then build it; see "Interactivity" below. Sitting on benches is already being made and belongs to the other side | `src/interact*` (new), a few lines in `src/player.*`, `src/main.cpp`, `src/panel.cpp`, `src/sound_world.cpp`, and the file that builds the thing itself | none | LIST ONLY: side B, 26 Dec, `docs/INTERACT.md` on branch `claude/interact`; what is built and by whom is decided by both owners from the list |
| Air conditioners | window units, cases of split units and the machines on roofs made anew: shape, sheet metal, grilles, grime and the marks they leave on the wall; see "Air conditioners" below | `src/aircon.cpp` (new) for the models; today's are `ac_window` and `ac_unit_roof` (search for the names), `src/area_clutter.cpp` (split units), `src/area_dodgenorth.cpp` (`dg_ac`) | none | DONE, 25 Dec (on main); left over: covers and foam in winter, a cable, damp spots on pavements in summer, ducts and railings beside the roof machines |
| Flyers and notices | paper on doors, boards, poles and in windows made anew: sheets that curl, tape and staples, sharp print, wear and torn remains; see "Flyers and notices" below | `src/flyers.cpp` (new) for the sheets; today's are spread over the buildings (`notice`, `poster`, `leaflets` in `src/b_*.cpp`, `src/gate.cpp`, `src/borders.cpp`, `src/shops.cpp`), print through `shaders/print.*` | none | DONE, 25 Dec, `2f2525e8` on main; left over: no plastic sleeves, handwriting or light through the paper; the old plain labels stay on boxes and on thin poles; notices of shops, gates and the chapel are as before |
| Accessibility door buttons | the push plates that open a door, on walls, door frames and posts: right kind, height and place at every accessible entrance, brushed metal, symbol, wear; see "Accessibility door buttons" below | `src/pushplates.cpp` (new) for the models and their places; signs with the symbol are in `src/area_signs.cpp` (`access_*`) | none | DONE, 25 Dec, `2f2525e8` on main; left over: which side of the posts at Hamilton's west front and Pulitzer's west door carries the plate is a guess, so is the print on the steel plate at Hamilton's north door; the plate at the Schapiro Center was not found in a film; a press opens nothing yet (names and doors stand in `src/pushplates.h`) |
| Flat and oversimplified things | the owner's rule for the whole map: find textures that are too simple and things that are flat, unrealistic and without detail in their shape, and make them real; see "Flat and oversimplified things" below | the file in which the thing is built | porch of Hamilton Hall, ramp by Uris, cellar door by St Paul's done on 25 December | IN PROGRESS on this side, 25 December: doors, bust, tone of the pale stone, sweep along College Walk, Broadway and Amsterdam Avenue; netting, poster cases, revolving doors done; yards, roofs and the other streets are free |
| Places the owner flagged, and the same faults in the streets round the campus (group P of FLAGS.md, six areas: TAKEN by side B) | 142 places from one walk on 25 December, each with its exact view, sorted by the fault behind them; see [FLAGS.md](FLAGS.md). Group H: light well by Schermerhorn, Law School front, terraces by Greene Hall, underpass of Amsterdam Avenue; group G (except the leaf colours) goes with the trees and plants | the file in which the fault arises | none | groups A to D and O: IN PROGRESS: side A, 25 Dec; E and F follow on side A; H, G and P: IN PROGRESS: side B, 26 Dec, branches `claude/streets-h`, `claude/streets-p1` to `-p6`, `claude/trees` |

## More about some of them

**Insides**

- Order by what one would want to enter: Low Library (hall and rotunda), Butler (entrance, stairs, the big reading room), St. Paul's Chapel, Lerner (ramps), Uris and Avery, then lobbies of the halls on College Walk, shops on Broadway.
- Ground plans, heights and furniture after photographs and published plans, never guessed where a source can be found; write the sources into docs/TECHNICAL.md. No names or marks on things that do not have them in reality, no recognisable people.
- Light through the real windows at every hour, lamps in the evening; what one sees through the windows from outside should agree with the room.
- Stairs, doors and railings must pass `--walk`. A room one is not in or near may cost no time in a frame.

**Trees and plants**

- Leaves close by: shape by species, thickness, curl, veins, holes and spots, light shining through from behind (BACKLOG no. 11), a waxy sheen; no flat cards seen edge on, no leaves that repeat in the same turn.
- Crowns: light and dark clumps, gaps in which one sees sky and branches, an outline that is broken up, each tree of a species different. Compare at 3, 15 and 60 m.
- Seasons: every tree its own date in autumn (no. 22), thin first leaves and blossom in April, buds and twigs in winter, fallen leaves below their own tree (no. 25).
- Beds, hedges and tubs: BACKLOG no. 21, 23, 26, 48 and 50; needles of the yews close by, worn gaps, leaves and earth below the shrubs.
- Wind: trunk, limb, twig and leaf each at their own pace; still air is almost still.
- The frame may not become slower: `--bench` before and after. College Walk's trees keep their size and kind until the owner has decided about them.

**Birds and squirrels**

- Birds close by (1 to 3 m): feathers with layers and edges, folded wings that lie on the body, legs and feet with scales, an eye with a highlight, bill of horn; the shine on the neck of pigeons and starlings that changes with the view.
- Movement: short, sudden turns of the head, the pigeon's nod, hopping against walking, weight on landing, preening, puddles; wings that bend and fan in flight, not two stiff plates.
- Squirrels: fur with length and a pale edge against the light, the tail as a cloud of hair that follows the body in waves, haste and freezing by turns, digging, sitting up to eat.
- Numbers: the owner found the sky too full of birds. Do not raise how many there are, above all not in the air.
- Compare with films and photographs of the same species in the same position. Do not copy pictures into the assets. Calls are switched off until the owner has decided.

**Glitches**

- Where to look: `./build/morningside --holes` (gaps), `--zfight` (surfaces that flicker), `--walk` and `--robot CSV` (places to get stuck), `--floors`, then on foot: every path once by day, at dusk, at night, in rain and in snow, and once from the air.
- What to look for: see-through or missing faces, things that float or sink, stretched or mirrored textures, seams between two kinds of paving, trees off the centre of their pit, light coming through walls, shadows that jump, things that pop up, sound that does not fit the ground.
- Mend it where it arises, not by covering it up, and look for the same fault elsewhere before moving on.
- Each fault gets a line in BACKLOG.md with the place (x, y), what was wrong and what mended it; struck through when mended. Faults that belong to files in work (list below) are written down, not mended.

**Realism pass**

- The question at every place: what tells me that this is not a photograph? Strange, blurred, stretched or repeating textures; bad or too simple modelling; parts that float, do not touch or run into each other; edges too sharp, surfaces too clean, too flat or too much alike; wrong size; wrong colour or shine; light and shade that do not fit; things too regular or too evenly spread; stiff movement; anything that just looks unnatural.
- The whole map, not only the campus: campus paths and courts, every building from all sides (foot, middle, roof), Broadway, Amsterdam Avenue, Morningside Drive, Riverside Drive, 110th to 125th Street, both parks. Each place from 1 to 2 m, from about 10 m and from far off; by sun, under a grey sky, at dusk, at night and in rain; at least one look in each season.
- `./build/morningside --shots LIST DIR` takes pictures from a list of places (a line: name, light, x y z, yaw, pitch, field of view), so that the round can be made in one go and made again later. Compare with photographs of the same place where there are any, and look twice: first at the whole, then at the parts.
- Each find is one line in `docs/REALISM.md`: number, place (x, y, z, yaw, pitch), light, what is wrong, what it should look like (with a link to the source if there is one), how much it gives the picture away (3 at once, 2 at a second look, 1 only close by), the file it probably comes from, and a small picture (JPEG, at most 1280 wide, under 200 KB; no photographs by others in the repository).
- The same fault in many places is one line with all its places: one cause, one mending. Look first whether BACKLOG.md has it already.
- Put the worst first. What is large enough becomes a package of its own in the table above, the rest is taken from the list like the lines in BACKLOG.md and struck through when mended. People and cars are being made anew: for them only write down what is not named above.
- After a round of mending take the same pictures again and strike through what is gone.

**Law School bridge and SIPA**

- Where: Revson Plaza, the deck over Amsterdam Avenue between Philosophy Hall and the Law School (about x 108 to 210, y -80 to 0), the sunken court and the raised lawn before SIPA, the lane by Casa Italiana, the strip of setts towards Wien Hall, the foot of East Campus, and 118th Street below.
- Tables and seats first: kind, height, thickness of the boards, legs and frames, how benches are joined to them, colour and wear, how many stand where and how they are turned. Measure in photographs against something of known size (a door, a step, a person), and write the size and its source into the file.
- Then the rest in the same way: paving and its joints, railings and their posts, planters, beds and trees, walls and copings, lamps, bins, signs, the sculptures and their bases, doors and glass at the foot of the Law School, SIPA's columns, entrance and windows, the underside of the deck.
- The dates of the sources differ (films of 2021 to 2026, laser heights of 2017). Where they disagree the newest holds; tents, fences and building works are left out.
- For every correction a picture before and after from the same place, and a line in BACKLOG.md for what remains open.

**Interactivity**

- First the list, then the code. Go through the campus and the streets and write into `docs/INTERACT.md` what a person there would touch or use, with one line each: the thing, how many there are, what happens, what is seen and heard, how it ends, and how much work it is. Sort by how often one passes it and how much life it adds; build from the top.
- To start from (add, drop and reorder as you see fit): doors that open and swing shut again, the accessibility buttons that open them slowly and hold them, revolving doors, garden gates; water fountains; vending and coffee carts where one buys something and holds it; bins that take what one holds; picking up a leaf, a frisbee, a ball, a newspaper or a book and putting it down or throwing it; the crossing buttons and the emergency telephones (a click and a light, no more); bicycles and Citi Bikes to ride; the sundial, plaques and notice boards read close by; bells; feeding squirrels and pigeons, birds that fly up; chess and tables to sit at; umbrella up in the rain; kicking through fallen leaves; dipping a hand into the fountain; a wave or a word to somebody who then looks up; a telephone to take pictures with.
- A pressure washer (asked for by the owner). It stands somewhere likely, beside a service door or a hose tap; one takes the lance and washes stone, brick, paving, steps and glass. The stream cleans a stripe as wide as its fan, sharp at the edges, narrower and stronger close by; what comes off is the dirt, moss, silt, gum and rain streaks that the picture lays over the clean material (`shaders/grime.glsl` and the wear in `shaders/gbuffer.frag`), so the clean stone underneath is the real one and not a painted patch. Wet ground darkens round it, dirty water runs downhill and into the drains, mist hangs in the light and throws a small rainbow with the sun behind; hose and lance pull back a little, the motor hums and the tone of the jet changes with stone, metal and glass; leaves and gum fly off; people nearby step aside. What was washed stays clean (a small map of the washed spots per surface, kept in the settings folder, with a way to reset it), wet spots dry within minutes. Costs nothing while nobody has washed anything.
- Sitting on benches is being made already (key, look about, stand up). Use what it brings: one place that finds the nearest thing one can use, one key for all of them, one short line on the screen that says what the key would do. The key must also work on the pad (`src/pad.cpp`) and by touch, and be listed in the help and in README.md.
- True to life before clever: weight, delay, a hand that reaches for the thing in the view from outside, sounds that fit the material, no glowing outlines, no floating signs. The hint can be switched off in the settings. Nothing that looks like a game's points, tasks or rewards.
- Playing together: what one person opens or carries the others must see. Keep the state of each thing small (a number of the thing and of its state) and speak with whoever makes `src/online*` before fixing how it is stored.
- New things that move are not part of the still world: they must follow `src/kept.h`, throw a shadow, stand in the way or let one pass (`src/blockers.cpp`), and cost nothing while nobody is near.
- Each one comes with a small test: a line in the `--walk` script or a picture list that shows it before, during and after.

**Air conditioners**

- What there is in reality: window units of three or four makes and ages (small and large, white gone yellow, beige, grey), sticking out 20 to 40 cm and tipped slightly outwards, on brackets or a board, with the side panels that unfold like an accordion, foam or a sheet of plastic in the gap; sleeve units through the wall under a window with only a grille outside; cases of split units on brackets or roofs with their pipes in a white cover; on roofs the large machines on steel beams, with fans under a wire guard, ducts and railings.
- Shape close by: pressed louvres with depth, thin fins of aluminium behind the grille (some bent), seams of the sheet, screws, folded edges, the drain and its drip, cable and pipes. Few triangles far away: from the street most are small, and there are hundreds.
- Surface: painted steel with a slight orange peel, chalked and faded on top, rust from the edges, screws and the foot, soot in the louvres, dust on the fins, droppings on top, a few stickers without real marks. No two next to each other the same: age, tilt, colour and dirt from the place of the window.
- What they leave behind: streaks of rust and lime below them on brick and stone, a darker damp spot on the sill or the pavement in summer; in winter some wrapped in a cover or taken in.
- Where: compare the fronts on Broadway, Amsterdam Avenue and the side streets, John Jay and the other halls with photographs; how many windows have one and in which sash. No real marks or names of makers.

**Flyers and notices**

- Where paper hangs in reality: doors and their glass from inside and outside, notice boards in lobbies and on the paths, lamp posts and the poles of traffic lights, bus shelters, building hoardings, shop windows. Dense layers on boards, one or two on a door, hardly any on listed stone.
- The sheet: letter and tabloid size, thin, with real curl: corners that lift, a wave between two strips of tape, bubbles where rain got under it; light shines through a little; a shadow under the lifted edge. Tape (clear, blue, masking), staples, drawing pins, a plastic sleeve; tear-off strips at the foot with some missing.
- Print sharp enough to read at arm's length: invented events, rooms to let, tutoring, lost cats, office hours, notices such as "please use other door", in believable layouts and colours of paper. No real names, numbers, addresses, logos or people; no picture taken from a photograph.
- Wear: faded reds, yellowed edges, creases, runs of ink after rain, scribbles, torn remains with only corners and tape left, staples from years on wooden posts, marks of old glue on metal.
- One place in the code that hangs up a group of them, given a surface, how dense and how old, so that every door and board can use it; each sheet different, and the same after every start. They are part of the still world and must follow `src/kept.h`; far away they cost almost nothing.

**Accessibility door buttons**

- Kinds: the square or round plate of stainless steel (about 11 to 15 cm) with the wheelchair symbol engraved and filled in blue, often with "press to open"; the tall narrow plate; the plate on a post of its own beside a ramp; the older blue plastic one; the box of the opener over the door, with its arm; card readers next to them.
- Where: only at the entrances that have one in reality, each checked against photographs or films (campus maps of accessible entrances say which doors to look at). Middle of the plate about 86 to 122 cm above the ground, beside the leaf that opens, out of its swing, one outside and one inside if one can see in.
- Shape: a plate that stands 1 to 3 cm off its box, rounded edge, a gap all round, screws, the conduit where it runs on the wall; post with foot plate and bolts.
- Surface: brushed steel whose highlight runs along the brushing, fingerprints and worn middle, scratches, the blue chipped at the edges, dirt in the engraving, runs of water below it on stone. No marks of makers.
- To press one belongs to "Interactivity": give each a name and the number of its door, so that a press can open it.

### Flat and oversimplified things
- Look for: one even colour over a large face; a texture that repeats or is only noise; plates and boxes without edges, joints, fixings or thickness; doors, frames and grilles drawn on instead of built; glass without a frame, seal or a room behind it; plain grey floors with a stepped edge in yards (Barnard, the south field halls, seen from above at (-200, -34), (-60, -258), (84, 88)).
- For each: a photograph or a film picture of the real thing first, then size from it, then shape before texture, then wear. A picture before and after in the commit's text or in the chat, not in the repository when it shows a photograph.
- Order: what one sees from the usual walks first (College Walk, Low Plaza, Broadway, Amsterdam Avenue), yards and roofs last.

## Who is working on what

Being worked on now, please leave alone: people (`src/person*`, `src/people*`, `src/wardrobe.cpp`, `tools/person`), cars (`src/vehicles*`), start-up time, daylight, sky and HDR (`src/daylight.cpp`, `src/sky.cpp`, `src/hdr*`, `src/render.cpp`).

Files that the browser version, playing together and the insides of buildings change (not on main yet; main is merged into them before they come, so nothing done here is lost):

- **Playing together and faces from a photograph:** `src/online*`, `src/stroll*`, `src/look*`, `src/faces.cpp` (new); `src/person.cpp`, `src/person.h`, `src/player.*`, `src/main.cpp`, `shaders/person.*`, and, new in `tools/person`, `bodies.py`, `landmarks.py` and `web_bodies.py`. The faces are fitted to the heads as they are on main today.
- **Browser version and weaker devices:** `src/cook*`, `src/quality.*` (new), `web/`, `server/`, `tools/web_*`; `src/render.*`, `src/lists.cpp`, `src/hold.*`, `src/occlude.cpp`, `src/matclass.*`, `src/skyline.cpp`, `src/person.cpp`, `src/daylight.cpp`, `src/bounce.cpp`, `src/canopy.h`, `shaders/gbuffer.*`, `shaders/light.frag`, `shaders/lamps.glsl`, `shaders/gtao.frag`, and a few lines in many other files, so that each says what the browser needs of it.
- **Insides of buildings:** `src/inside*`, `src/in_*`, `shaders/inside.*`, `assets/inside/` (new); `src/render.*`, `src/player.cpp`, `src/occlude.cpp`, `src/blockers.cpp`, `src/bvh.*`, `src/city.cpp`, `src/sound_world.cpp`, `shaders/light.frag`. Low Library comes first and stands on the heights of today.

What is coming from this side and touches the files above:

- **New heads:** all heads are being made anew on another base (Google's GNM Head, one topology for every face, expressions with ARKit names), at first one neutral head on the branch `faces-gnm`. Faces fitted to the heads of today will have to be fitted again; best keep the fitting apart from the mesh, so that only the landmarks have to be named anew. `shaders/person.frag`, `src/person.*` and `shaders/light.frag` (scattering of light in the skin) change with it.
- **Clothes and cars:** new clothes are on main since 25 December, cars are still in work: `src/wardrobe.cpp`, `tools/person/garments.py` and what belongs to it, `shaders/person.frag` (cloth), `shaders/car*.glsl`, `src/vehicles*`.
- **Start:** the built world is kept on disk since 25 December. New code that builds something at the start must follow what `src/kept.h` says; `python3 tools/check_kept.py` and `./build/morningside --keep-check` test it.

Before pushing to main: `python3 tools/check_shaders.py`, `tools/check_mac.sh` (clang on Linux; finds what only a Mac refuses to compile), a build, `./build/morningside --walk`, `./build/morningside --holes quick`, and pictures before and after of the same view. Files in `assets/light` are baked: only one person at a time should change them.
