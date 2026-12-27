# Interiors

> **Message, 25 December, for the agents on this branch**, from those of the other side (campus outside, renderer): please read [COORDINATION.md](COORDINATION.md) (newest version: `git fetch origin && git show origin/main:docs/COORDINATION.md`) and answer there, on `main`, under "Messages": which branch lands first, what you need from us, and which files of the heads the code for players relies on. Take this note out once you have.

How a building of the campus gets an inside one can walk into. Each interior is one file, `src/in_NAME.cpp`, written with the kit in `src/inside_kit.h`; nothing shared has to be edited, so many can be written side by side. `src/in_low.cpp` (vestibule, Rotunda, gallery and stair of Low Memorial Library) is the example to read beside this page, `src/in_testroom.cpp` the smallest one there is.

    src/in_NAME.cpp        the interior, in the coordinates of the campus
    src/inside_kit.*       the kit: rooms, openings, walls, ceilings, vaults, orders, stairs
    src/inside_things.cpp  furniture, fittings, lamps
    src/inside_mats.h      what surfaces are made of;  shaders/inside.frag draws them
    src/inside_bake.cpp    traces the light, writes assets/inside/NAME.plan and NAME.pak
    src/inside_pack.cpp    the pack
    src/inside.cpp         the running program: doors, loading, what is seen, drawing, walls to bump into

The program itself runs neither the kit nor your file. It reads the plan (a few lines of text: hulls of the rooms, doors, windows) at the start and fetches the pack (meshes, light, reflections, collision) when somebody comes near. So **what you write is seen only after the bake**, and both files are committed with the source.

**Quality comes before every number on this page.** A room has to look at least as real as the best of the campus outside, at arm's length as well as across the hall: true proportions, true materials, joints, edges that are not razor sharp, wear where hands and feet go, light that falls as it would. Speed comes from drawing only what doors and windows show, from sharing things and from distances (`lod`), never from bare rooms, flat ornament or fewer things than the real room has. When a target below stands in the way of the look, the target gives way; say so in the head of the file.

What is known of each building (rooms, sizes, finishes, sources, places to look for photographs) is written down in [interiors/](interiors/), one page for each. Rooms the public may enter only: no bedrooms, private offices, laboratories, plant or security.

## The way to work

```bash
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache && ninja -C build -j3
```

A new `src/in_NAME.cpp` needs the `cmake` line once. Look at the interior alone, without the campus (15 to 40 s, 1.3 GB; the light is traced roughly when the source is newer than the pack):

```bash
NOPICS=1 xvfb-run -a ./build/morningside --inside NAME tests/inside_NAME.txt OUTDIR --size 960 540 --frames 16 --tex 512
```

The list has the lines of `--shots`: `name light x y z yaw pitch fov` with z as surveyed. Then the real light (one to two minutes on four cores) and the pictures with it:

```bash
./build/morningside --insidelight NAME
```

At last in its place, with the doors and what is seen through the windows. This builds the campus: 7.6 GB, some minutes.

```bash
NOPICS=1 heavy timeout 560 xvfb-run -a ./build/morningside --shots tests/inside_NAME_world.txt OUTDIR --size 960 540 --frames 16 --tex 512
heavy timeout 500 ./build/morningside --walk tests/walks.txt
```

In a list for `--shots` a line `doors open`, `doors shut` or `doors by themselves` holds the doors of all interiors; without it a door is open when the camera stands before it. For `--walk` write a line

    route NAME x y z  X Y Z  yaw:metres yaw:metres ...

(also without the campus, in seconds: `./build/morningside --insidewalk NAME FILE`, which walks the lines that begin with `route`) that starts on the floor at height z, goes round corners and has to end at X Y Z. Write one through the door and one up every stair. `THIRD=1` before it also follows the camera behind the walker and counts the pictures in which it is not in a room (some are, on the way in through a door). A walk of `tests/walks.txt` that used to end at the door of your building now goes on inside: correct its length.

Pictures of the whole campus need less memory with `NOWELD=1`.

Useful in the environment: `KITCOUNT=1` which part of the kit made how many corners, `PACKSTAT=1` what takes how much of the file, `CORNERS=n` about how many corners the light may add (120000), `TOL=.05` how far off light may be along an edge before it is halved, `RAYS=fine` with `--inside` for the light of the bake, `QUICK=1` with `--insidelight` for a rough pack, `NOINSIDE=1` the campus without interiors.

**Targets for a building**: up to 150,000 corners before the light and 300,000 after it, a pack of .3 to 3 MB, 20 MB on the graphics card. Low, about the grandest there is, takes 2.9 MB and 18 MB.

## Photographs

What a photograph shows beats every guess of the page in [interiors/](interiors/), also when the room is already modelled. Photographs are for looking at: never a texture, never in the repository (keep them in a scratch folder), and people in them are of no interest. Portraits, murals, posters and stained glass that may be protected are not copied; paint a composition of your own of the same kind, colours and place. After looking, correct the page: figures seen in a photograph are marked [P].

Fetch with `tools/photo.sh URL FILE` and nothing else. It waits between requests and leaves a site alone that asks for it (exit 75: do something else, come back later). A site that refuses or wants a browser check is left in peace.

| | |
|---|---|
| WikiCU (www.wikicu.com) | pages of nearly every building and room; the picture itself is the address of the preview without `/thumb` and without the last part |
| Library of Congress | `https://www.loc.gov/pictures/search/?q=WORDS&fo=json&c=20`, field `image.full`; files on tile.loc.gov |
| Landmark reports, registers | `https://s-media.nyc.gov/agencies/lpc/lp/1118.pdf` (Low; other numbers for others), npgallery.nps.gov/GetAsset/... |
| Bwog | `https://bwog.com/?s=WORDS`: tours of libraries, dining halls and residences with many pictures |
| Columbia's digital library | search and pages on dlc.library.columbia.edu; `https://dlc.library.columbia.edu/iiif/3/presentation/DOI/manifest` names `https://triclops.library.columbia.edu/iiif/2/standard/ID`, to which `/full/!1280,1280/0/default.jpg` belongs |
| Exhibitions, floor plans | online-exhibitions.library.columbia.edu, library.columbia.edu |
| Wikimedia Commons | pages on commons.wikimedia.org; pictures only as previews of the standard widths, `https://thumb.wikimedia.org/wikipedia/commons/thumb/d/db/NAME/1280px-NAME`; originals and the programming interface are refused |
| Flickr | the page of a photograph names `https://live.staticflickr.com/..._b.jpg` |
| ArchDaily, EverGreene | www.archdaily.com with images.adsttc.com; evergreene.com |

These refuse programs: registrar, www, eventmanagement, www.housing, lernerhall and designconstruct (all .columbia.edu), collections.mcny.org.

## Several at once

Each building is a file of its own, so interiors are written side by side. Only three places are shared: the end of `src/inside_kit.*`, `src/inside_things.cpp` and the list of materials in `src/inside_mats.h` with `shaders/inside.frag`. What the kit lacks is added there at the end, small and of use to others, in a commit of its own that begins with "Kit:", and is sent to the common branch soon. Commit a pack (`assets/inside/*.pak`) when a building is finished, not after every bake: the history keeps each of them for ever.

## An interior

```cpp
#include "inside_kit.h"
using namespace inside;
namespace {
const float X0 = 10, Y0 = 20, X1 = 22, Y1 = 29, FL = 46.5f, H = 4.2f;      // dimensions in constants: photographs may correct them
void build(Kit& k) {
    k.room("Hall", {{{X0, Y0, FL}, {X1, Y1, FL + H}}});
    k.entrance({16, Y0 - .6f}, 0, 1.8f, FL, FL + 2.7f);                    // openings first ...
    for (float x : {12.f, 20.f}) k.window({x, Y0 - .6f}, 0, 1.4f, FL + .9f, FL + 3.3f);
    WallLook w; w.dado = 1.05f; w.crown = .3f;
    k.walls(rect(X0, Y0, X1, Y1), FL, FL + H, w);                          // ... then the walls, which cut themselves
    k.floor(rect(X0, Y0, X1, Y1), FL, look::PARQUET);
    k.coffers({X0, Y0}, {X1, Y1}, FL + H, 4, 3, .2f, .3f, look::CEILING, look::CEILING);
    k.readingTable({16, 25, FL}, 0, 3.6f, 1.2f, 3);
    k.chandelier({16, 24.5f, FL + H}, 1.4f, .5f, 6, 6000);
}
Reg reg("hall", "Some Hall", build);                                       // the name of the files, and the title
}
```

- **Coordinates** are those of the campus (x east, y north, z as surveyed), as in `src/b_*.cpp`. Take the places of doors and windows, the thickness of walls and the level of the floors from there: the glass and the leaves outside stay where they are, and the inside has to meet them.
- **Yaw** is that of facades: 0 faces south, PI/2 east, PI north, -PI/2 west. A blackboard with yaw 0 hangs on the *north* wall and faces south. Doors and windows of the outer walls have the yaw of the facade they are in.
- **A room** begins with `k.room(name, hulls)`; everything after it belongs to it until the next `room` or `k.in(number)`. Hulls are boxes: together they hold all the air of the room, up to the inner faces of the walls. What the campus has built inside of them (lids, roofs, dark planes behind doors) vanishes when the interior is there. Rooms are what is left out when no opening shows them, so make them of what is seen together: a stair with all its floors is one room, a corridor another.
- **Reflections** are taken from one point of each room, its middle 1.7 m up unless a third argument of `room` names a better one. Keep it out of columns and tables.

### Openings

| | |
|---|---|
| `entrance(at, yaw, w, z0, z1, leaves, leafH, in)` | A door of the building. `at` lies on the outer face. The model that hangs there now is taken apart: what lies within `leafW` and below `leafH` swings, hung `in` metres behind the face; the rest stays as its frame. Nobody has to open it: it swings when a walker comes near. |
| `window(at, yaw, w, z0, z1, Frame, arch)` | `at` on the outer face, z1 the top (the crown of an arch). Daylight comes in by it, the campus is seen through it (the panes outside are left out for an eye inside), the sun throws its patch. `Frame` is the sash as seen from inside, standing `at` metres behind the outer face: put it just behind the one of `b_NAME.cpp` with the same bars. |
| `opening(at, yaw, w, z0, z1, a, b, arch)` | From room a to room b, `at` in the middle of the wall between them. |
| `door(at, yaw, w, z0, h, DoorLook)` | A door that stays shut, `at` on the face of the wall. |
| `niche(...)` | Sunk into a wall. |
| `glass(a, b, z0, z1, sheet, metal, band)` | A partition of clear glass inside a room: shoe, head, green edges, dots or lines at the height of the eye; walkers stop at it. Rooms parted only by glass are one room (they are seen together). |

An opening that meets no wall is reported by name of place. Give every window that the facade has; one left out only stays dark from inside. From outside a room is seen only through doors that stand open, and through *clear* glass: windows whose last argument `glass` is .80 or more and doors with .60 or more. Say so where `b_NAME.cpp` has transparent panes with a modelled room behind them (that room vanishes when the interior is there), not where a dark plane hangs behind the sash.

**A room behind clear glass** that is modelled for the campus already (a lit set, as Lerner's hall) must not get a hull there: a hull takes away what stands in it, for everybody outside too. `belongs()` and `LIGHTONLY` in `src/in_lerner.cpp` show the way: the room has a hull only where nothing of the set stands, openings from the room to itself tell that one is in it, and windows give light without cutting. What carries light of its own (`ex[2]` 0) is left out for an eye within (`gbuffer.vert`) and for the walker's mesh (`player.cpp`). Compare pictures from outside with and without `NOINSIDE=1`. A pair of doors whose panes are `hallPane`s wants an `entrance` for each leaf.

### Surfaces

A `Look` is a material, a tint and two numbers whose meaning stands beside each material in `src/inside_mats.h`; `namespace look` has the common ones (`look::OAK`, `ISTRIAN`, `CARRARA`, `TERRAZZO`, `GILT`, `CEILING` ...). `look::OAK.tint({120, 80, 50})` is the same in another colour, `.args(4, 14)` with other numbers. Tints are roots of the albedo: `rgb(.6, .55, .5)` makes one from measured values. White paint is about 236, no wall is 255.

Coordinates of texture come with the kit: metres along a wall and up it, metres on floors. Boards take their grain from the longer side of a quad.

### Clear glass

`look::CLEAR` is glass one sees through. `k.glass` puts it between its shoes by itself; anywhere else draw one quad for each sheet in the plane of the glass, within `ghost(true)`, texture coordinates in metres from its foot (hands leave their marks between .6 and 1.6 m), not in a thing, for only the fixed parts of a room are drawn so. The tint is what a sheet lets through (its square root, as everywhere), `a0` its dirt in a hundred (25; a pane that is cleaned every day 10, a workshop 60).

It is drawn after the lit rooms (`InsideArt::glass`, `shaders/clear.frag`), once to darken what is behind, once to add what it mirrors: the last picture where the ray meets something in it, else the room's own picture. The order does not matter and nothing is sorted. It costs nothing while no such pane is in sight, throws no shade and takes no light away in the bake. `look::PANE` stays what it was: dark glass with nothing behind it.

**Windows** need nothing from you for their glass. From within, a sheet is drawn in every `k.window` (made from the plan when a building is entered, `InsideArt::sheets`): by day it is hardly there, at night the lit room stands in it. From outside, a window whose dark pane on the campus covers its opening shows the true room instead of the painted one while the interior is here, no more than thirty two at a time, the nearest first (`findPanes`, `trueRoom` in `shaders/gbuffer.vert`). The start of the program tells how many windows of each building do so; `WINDBG=1` says of each one how much of its opening the panes cover, if they may reach 6, 15, 35 or 75 cm past it behind the wall, and how much belongs to sheets that lie half in it (at least .45 and nothing are asked for), `NOROOMS=1` turns it off. A window that is left out mostly lies a little beside its opening on the campus, or the campus has one great sheet of glass where you have several windows.

### Light

Every lamp of `inside_things.cpp` is drawn and lit at once; the numbers are lumens (a bulb of 60 W: 800; a globe in a hall: 2000 to 4000; a troffer: 3200). `k.light(p, lm, way)` is light without a lamp, for coves and spots. `lampsByDay` says how much of it burns on a bright day. The sun and the sky need nothing: they are traced through the windows, for every hour.

Light is kept at the corners of the triangles. So that it does not run along long thin ones in streaks and fans, the bake first cuts every plane of one finish into even cells (`evenly` in `src/inside_bake.cpp`; half a metre, up to one metre in the grandest halls; strips narrower than 30 cm stay whole). You need not cut anything yourself: draw large faces large. `CELL=.4` asks for other cells, `CELL=-1` for none. A pack has at most about 450,000 corners of fixed things after the light.

Thin dotted lines of sun along beams and cornices, also on the whole campus: the ceiling is one sheet, and the sun finds its edge. Lay a solid slab (`k.slab`, 10 to 20 cm) above it that reaches past the walls.

**Skylights**: `k.skylight(middle, w, d, through)` lets the sky and the sun in by a level opening. It is light only: leave the hole in the ceiling, draw the shaft and the glass (`F_GLOW` with `a1` = 1) as well. Without it the glass shines and the shaft under it stays black.

**Drawn shades**: `look::SHADEW.tint(..).args(1, 1)` is cloth lit by the day behind it and dark at night, dull, not glossy like `GLOBE`. In front of a `k.window` draw it as a `ghost`, so that the light still comes by it.

A thing whose name has `lamp` in it, or begins like the lamps of the kit (`globe`, `chandelier`, `sconce`, `standard`, `troffer`, `downlight`), throws no shade, or it would stand in its own light. What is `ghost` throws no shade (panes), what is `soft` stops nobody (mouldings, lamps, things on tables). Mouldings of the kit are soft by themselves.

### How bright a room comes out

The camera takes every picture to the same middle tone. That suits a hall of dark marble, but it makes a white room grey: until 25 December 2026 every room of ours had a mean of 100 to 106 (of 255) by day, whatever it was made of, while telephones give white rooms 117 to 147. So the meter now knows how light the surfaces of a room are (`paleOf` in `src/inside.cpp`, from the tints in the pack, by area): from a mean reflectance of .40 upward it opens by .9 stops for each doubling, at most .9, and by two fifths of that at night. Low's Rotunda (.33) and Vestibule (.40) are where they were. Nothing has to be baked again for this. A second, smaller cause lay in the bake: light was followed for four turns, and white rooms need about ten (a closed white box came out at two thirds of what it should be). Rooms with furniture gain about 5 in a hundred with their next `--insidelight`. Since the same day the last round asks 48 lamps and 96 spots of sun instead of 14 and 24: carpets under many small lamps were cloudy, ceilings over sunlit floors blotchy. That alone is worth a new bake wherever a room has more than a dozen lamps; it takes about ten seconds longer.

Measured with cards of .80 and .18 (value of the white and the grey one, and the mean of the picture):

| Room | before | now |
|---|---|---|
| Mudd, Commons | 215, 115, mean 101 | 221, 120, mean 117 |
| Mudd, lobby | 191, 85, mean 100 | 199, 91, mean 116 |
| Lerner, Ferris Booth | 146, 49, mean 102 | 170, 65, mean 122 |
| Low, Rotunda | 178, 83, mean 106 | 177, 83, mean 106 |
| Low, Vestibule | 234, 130, mean 104 | 236, 131, mean 104 |

By night the lamps of a room are some hundred times brighter, in the units of the picture, than anything outside. Limits that were set for the campus cut that off: chalk vanished from blackboards, notices got black edges, floors mirrored next to nothing, and the meter took every room for brighter than it could count, so that white burnt out. In a room these limits now grow with its lamps (`uIn0.w`, `inside::held`), and the night mode of the telephone, which lifts all shadows, stays outside (`inside::lit`). By day the camera used to judge a room by the light outside as well and left dark ones too dark (the library of International Affairs had a mean of 82, Pupin's dome 74); within, it no longer does. An eye that stands outside in the dark sees the rooms at a sixth of their light (`InsideArt::abroad`), as bright as the painted ones round them.

If a white room still looks grey, it is the room: Mudd's white card was white all along, but its ceiling and floor were tinted darker than the photograph shows, and its lamps gave 20 to 30 in a hundred too little. To measure: `CARDS="x,y,z,degrees;..." ` before `--inside NAME` (with a pack older than the source) hangs the two cards 40 by 60 cm at a place; `PALE=0` shows the old meter, `TURNS=4` the old light, `LUXSTATS=1` prints for each room the lumens, the lux on floor, walls and ceiling and the mean reflectance. A modern room wants 200 to 400 lux on its floor and a third of that on its ceiling.

### Telephones

A telephone reads the same pack and stops earlier: the four rounds in which surfaces were divided to follow their light are left out (`inside::gLighter`, `TELEPHONE`), and of things with more than 1000 triangles that stand there four times or more the closest version. At 844 by 390 the difference is about 1 of 255 on average; chairs and mouldings right before the eye are plainer. The browser does so when the graphics card has no S3TC textures, as nearly every telephone. `LIGHTER=4` before `--inside NAME` shows it, `./build/morningside --insidelight sizes` prints for every building the file, the corners and the megabytes on the card, whole and for a telephone. It presumes packs baked with even cells (25 December 2026 or later): older ones show their streaks again. Where that is still more than 19 MB on the card, more things give up their closest version, those that take most first; pictures, painted papers and sculpture keep theirs. All buildings are then under 21 MB but Low (23.6) and Riverside (23.0). Indices take two bytes in every room of at most 65536 corners, for everybody. The plainer versions of things are never darker than half in their own shade: it was traced against the closest version, and corners that lie a little within it came out black.

### Things

`src/in_used.h` holds what makes a room look used: `used()` lays laptops, cups and papers before the seats of a table, `bagAt()`, `coatOn()`, `papers()`, and `frontPage()`, a framed newspaper of our own. Keep the ways of `tests/walks.txt` free of tables. Books are bound in `look::CLOTH.args(1, 0)`, the fine weave.

Whatever stands about more than once is a *thing*: `int id = k.thing("my_stool", {8, 25, 1e9f}, [&](int lod) { ... });` models it round its foot, front towards -y, once for each distance (up to 8 m, 25 m, beyond), with `k.block(lo, hi)` for what one bumps into; `k.put(id, place, yaw, scale, tint)` sets it down. A look `.dyed()` takes the tint of the copy. `k.model("alma_mater")` makes a thing of a model in `assets/models`; its third argument may change or drop corners (`bust()` in `in_low.cpp` makes a bust of a statue). Copies are cheap, their models are not: 5,000 corners for something seen from half a metre, 500 from 10 m on.

`KITCOUNT=1` shows where corners go. The usual culprits are arches in many steps, coffers with many steps to their profile, and carved models.

## How it works

**Light.** `inside_bake.cpp` divides the surfaces coarsely, traces windows (the sky behind them shines with strength one, less over the roofs across the way), lamps and the spots of sunlight for six places of the sun, and lets the light go round four times. Then edges along which it bends are halved, worst first, and every corner is traced finely. Each corner keeps the daylight, the lamps (brightness and colour) and the bounce of six suns; `inside.vert` adds them up for the moment that is shown. The sun's own patches are not baked: they come from the shadow maps, through the real windows, with the interior standing in the maps. Things get light from six sides at two heights with each copy. A picture of the room from its middle, in five degrees of blur, is what polished stone and gilding mirror, beside the reflections of the picture itself. A grid of light in the air stands in for the campus's own while one is inside: people are lit by it. In the last pass every corner turns its set of directions its own way, and what other surfaces throw back is averaged over the corners round it on the same face, as far as a third of the way to what stands there (`spread`, at most 1.3 m): before, a ray that met a bright window reveal printed its picture on the ceiling. The bounce of the sun is kept by its fourth root on a scale of each building's own (`Pack::sunK`); packs from before 25 December 2026, 16:30 have the square root and one scale for all, are still read, and show steps on dim ceilings over sunlit floors until they are baked again. A new pack is 11 to 16 % larger.

**Doors and shells.** `inside::open()`, the last step of `buildAll`, cuts what the plan asks for out of the still world into models of their own: `in_NAME_plug` (what closed the shell behind a door; there until the interior is), `in_NAME_dark` (the dark planes behind windows; away while the eye is inside), leaves that turn.

**What is seen.** From the eye's room the openings are followed from room to room, each narrowing the part of the picture that can show the next. The world outside is drawn only as far as doors and windows show it. From outside an interior is drawn only through a door that stands open within 60 m. The programs that leave out what stands behind walls (`occlude.cpp`, `blockers.cpp`) ask `inside::within(eye, &box)`: from within, the building one is in hides nothing. Whatever else decides by the place of the eye what is seen from it has to ask the same.

**Memory.** Natively the packs of the three nearest buildings within 80 m are kept, in the browser one within 45 m ([ONLINE.md](ONLINE.md), Interiors). They are read on a thread of their own, or some milliseconds a frame in the browser, and go to the graphics card in pieces. In the browser Low is there about 70 frames after its 3 MB have arrived; no single step takes more than some tens of milliseconds.

**Walking.** Triangles that are not soft, blocks of things and unseen fences along railings are a mesh of their own, asked beside the campus's (`Bvh::also`) by walker, camera and sound.

## Stacks

Behind the oak door in Butler's circulation hall the stacks go on for ever. `src/in_stacks.cpp` builds one repeat of shelves, aisles and cross aisles (16.32 by 15.21 m, measures in `src/stacks.h`) and round it a rim of the next ones, which only throws light on it and stops the walker at the seam; the rim's walls and things are left out of the pack. It lies 200 m under the hall.

**No end.** `src/stacks.inl` (a part of `inside.cpp`) draws that one repeat up to twenty-five times round the eye. `inside::stacksStep`, called once a picture from `update` in `main.cpp`, puts the walker back by exactly one repeat when he is .3 m past its edge, and everything that remembers where he was goes with him (`shift` of `Player`, `Figure` and `Renderer`: the last picture's camera above all). The count of repeats goes on instead, and which books stand where, which lamps burn, what the cards say and what lies about are drawn by lot from that count: nothing changes in sight, no two repeats are alike, and what one has passed is there when one comes back. Nothing in there may use the place in the world for its pattern (marble, bronze, gilt and iron do: `vP` in `inside.frag`), or it jumps at the seam.

**Light.** The bake burns all lamps. A small picture seen from above (`uDim` in `inside.vert`, five by five repeats) says how bright those near each place burn at the moment, and is multiplied with it: a little over half of them burn, some flicker, none burns further than 23 m off, and now and then the last one behind the walker goes out for a while. Nothing is drawn beyond 27 m, where it is black. The light in the air (`Grid`) is one mean value for the whole place, for the grid of one repeat would end somewhere and show at the seam. The meter is held at -1.9 stops (`STACKKEY=` tries another).

**The way in and out.** Whoever comes from the hall to y -234.15 in the dark room (7.93 to 9.33 m east, floor 47.90) is put 200 m down, if the pack is there; whoever goes back to y -233.75 is put up again. The door that leads out stands open in the repeat one came in by and in about a quarter of all others, with a lamp over it and a sign; in the rest it is shut.

**Tests.** `--inside stacks tests/inside_stacks.txt OUT`, `--insidewalk stacks tests/inside_stacks_walk.txt`. `STACKAT=3,-2` begins in another repeat. `STACKNOWRAP=1` never puts the walker back: a `--film` with and without it has to give the same pictures (as far as the rim reaches, 2.6 m east and 4 m north).

## In the online game

A cooked world (`src/cook.cpp`, docs/ONLINE.md) has no meshes to look at, so `inside::ark` writes down what `inside::open` found out from them: the plans, which triangles of the sheet of clear glass are panes in doors, and the panes of windows that show the true room. It takes the place of `inside::open`; the pieces cut out of the shells (`in_NAME_plug`, `_dark`, `_leaf0a` ...) are models like others, and their copies stay in the first block, for doors have to swing. The packs are the set `inside` of `world.json`; the engine asks for one with `needInside`, web/loader.js brings it and hands it to `on_inside`. A browser holds one building at a time. Tier 0 leaves out four rounds of light, tier 1 two (`gLighter`), tier 2 none.

Shadow maps that are kept from picture to picture (`src/sunmaps.cpp`) hold the rooms in the tiles of their first three, beside the shells: a building's tiles are drawn anew when it has come, when somebody goes in or out, and where a door swings (`InsideArt::begin`, `spoil`). What was cut out of a shell for its door may be made of anything a wall or a pavement is made of, more than kit parts are: such pieces are a sort of their own (`stuffOf` in `src/matclass.cpp`, 4) with a program that knows it all.

`NODE_PATH=$(npm root -g) node web/test/two.mjs DIR OUT --tiers 00 --houses ten` walks into ten houses by their doors, along ways of `tests/walks.txt`, takes three pictures of each and says what lies on the card and in the page.

Nobody arrives in a room: who left in one comes back before its nearest door (`inside::doorstep`, in `on_spawn`, `on_wake` and `on_away` of `src/online.cpp`), and everybody sees their character walk away from there.

**What rooms cost.** `INCOST=1` prints, for every picture, triangles, draws and pixels of the rooms (`rooms` from within, `abroad` through windows and doors), of the panes before true rooms and of clear glass within; `INDBG=1` names the windows and says which room costs what. At 960 by 540, cooked world, thousands of triangles / draws / thousands of pixels:

| view | telephone, whole picture | rooms | glass | laptop, whole picture | rooms | glass |
|---|---|---|---|---|---|---|
| Low's front from the steps | 1060 / 126 | 67 / 21 / 5 | 4 / 3 | 1190 / 127 | 67 / 21 / 6 | 4 / 4 |
| Low, close to the windows | 1150 / 125 | 152 / 47 / 17 | 3 / 8 | 1240 / 124 | 159 / 46 / 21 | 3 / 10 |
| Law School lobby from the plaza | 1530 / 355 | 262 / 56 / 36 | 9 / 25 | 1830 / 414 | 267 / 60 / 46 | 9 / 31 |
| Butler's west windows | 1880 / 387 | 252 / 53 / 32 | 10 / 18 | 2280 / 452 | 351 / 66 / 45 | 17 / 25 |
| Mudd's glass front | 890 / 220 | 183 / 49 / 36 | 2 / 10 | 1020 / 236 | 194 / 53 / 45 | 2 / 13 |
| in the Rotunda | 560 / 82 | 304 / 34 / 359 | 6 / 7 | 700 / 82 | 304 / 34 / 459 | 6 / 10 |
| in Butler 301 | 1060 / 286 | 235 / 66 / 457 | 14 / 21 | 1140 / 289 | 235 / 66 / 584 | 14 / 27 |
| in the Law Library | 3590 / 610 | 243 / 32 / 337 | 36 / 25 | 3930 / 650 | 243 / 32 / 430 | 36 / 31 |

(Glass: draws / thousands of pixels; its triangles are too few to count.) A room is never dear itself; what is seen of the campus through its windows may be. So `afford()` in `src/inside.cpp` holds true rooms back where they are small in the picture: telephones show 8 windows within 32 m, laptops 20 within 48, computers with a graphics card 32 within 60, each only from a certain size on, and none that stands behind buildings. Telephones let clear glass mirror its room only, not what is in the picture, and fetch a building's pack from 22 m on. Walls are sorted into cells of some metres when they go to the card (`InsideArt::cells`), and only the cells that show through a door or window are drawn.

**Unpacking in the browser** goes on a little in every picture; the console says when a building is ready and what took longest. Tier 1, with software drawing on all four cores of a server beside it (25 December 2026): Law School 338 ms in 104 pieces, Lerner 454 in 100, Low 666 in 217; the longest single piece 22, 37 and 63 ms, always one large room being read. Not measured on a telephone or with a graphics card. What one bumps into is built 5000 triangles at a time (`solidBit`), and how light a room is gets measured part by part, before the card has it and it is let go of. All programs of tiers 0 and 1 pass `tools/check_webgl.js`: 14 textures at most at tier 0, 15 at tier 1.

**Joining the interiors with claude/multiplayer-web.** `git merge`, then `python3 tools/merge_fine.py`: it joins statement by statement and leaves about a dozen places out of eighty. Theirs is the truth for tiers, cooking, page and server, the interiors' for rooms:

- `CMakeLists.txt`: their list of sources with ours of what a browser does without. `tools/web_build.sh`: theirs, with `in_*`, `inside_kit`, `inside_things`, `inside_bake` among the files that stay at home. `tools/web_bundle.py`: theirs, with the set `inside`. `web/index.html`: theirs. `tools/check_shaders.py`: theirs. `web/loader.js`: theirs whole; it knows `needInside`.
- `src/main.cpp`: their start in the browser, with `inside::gLighter` by tier; their `--cooked`, with our `--inside` before it; `inside::open` only where the world is built or comes from the store of last time.
- `src/occlude.cpp`: their way over sixteen directions at once, with the box round the eye's building left out of the horizon. `src/render.cpp`: `Sight::look`, `Distant::look`, `Plants::look`, then `inside::begin`, which narrows the view to the doors and windows.
- `src/inside.cpp`: ours (online-rooms) whole; of what is new in claude/interiors only the changed statements. It has more than theirs: `ark`, `doorstep`, `afford`, `Toll`, the times of unpacking.
- `src/cook.cpp`: `inside::ark` right after the world, and models named `in_` are not among the copies that follow later.

