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

**The hour and the weather outside** (since 27 December 2026). A meter that brings every picture to the same middle tone gave noon, storm and night the same room. Now it leaves a part (`InsideArt::level`, `raise`): the light in the air of a room, read from its grid (`airOf`), is set against what the same room has on a clear December noon, and half of the difference stays, at most .9 stops, but hardly anything where its own lamps burn: a lit reading room looks bright by night too, and the hour is told by its colour, the dark panes and the corners. Clouds take off about .3 by day, heavy rain as much again; of dark and light corners a quarter stays (`uHalf` in `shaders/camera.glsl`). A room takes the colour and strength of the sky on the side to which its windows look (`sideOf`), snow outside lights its ceiling (`uUp`), lightning comes in by the windows. Butler 301 alone, without the campus, mean of the picture: December noon 100, grey 93, storm 78, late sun 73, dusk 64, night 70. `HALF=0` shows the old one, `METERDBG=1` the numbers. A house that is darker in life than this makes it gets a number of its own, in stops: `k.plan.key = -.7f`.

If a white room still looks grey, it is the room: Mudd's white card was white all along, but its ceiling and floor were tinted darker than the photograph shows, and its lamps gave 20 to 30 in a hundred too little. To measure: `CARDS="x,y,z,degrees;..." ` before `--inside NAME` (with a pack older than the source) hangs the two cards 40 by 60 cm at a place; `PALE=0` shows the old meter, `TURNS=4` the old light, `LUXSTATS=1` prints for each room the lumens, the lux on floor, walls and ceiling and the mean reflectance. A modern room wants 200 to 400 lux on its floor and a third of that on its ceiling.

### Telephones

A telephone reads the same pack and stops earlier: the four rounds in which surfaces were divided to follow their light are left out (`inside::gLighter`, `TELEPHONE`), and of things with more than 1000 triangles that stand there four times or more the closest version. At 844 by 390 the difference is about 1 of 255 on average; chairs and mouldings right before the eye are plainer. The browser does so when the graphics card has no S3TC textures, as nearly every telephone. `LIGHTER=4` before `--inside NAME` shows it, `./build/morningside --insidelight sizes` prints for every building the file, the corners and the megabytes on the card, whole and for a telephone. It presumes packs baked with even cells (25 December 2026 or later): older ones show their streaks again. Where that is still more than 19 MB on the card, more things give up their closest version, those that take most first; pictures, painted papers and sculpture keep theirs. All buildings are then under 21 MB but Low (23.6) and Riverside (23.0). Indices take two bytes in every room of at most 65536 corners, for everybody. The plainer versions of things are never darker than half in their own shade: it was traced against the closest version, and corners that lie a little within it came out black.

### How a house is lifted

Written after some eleven rounds with Room 301 of Butler, 27 December 2026. The new kit alone changes an old room only a little: Low, Lerner, the chapel, Hamilton and Avery, baked anew without a change to their own files, came out calmer in their stone, cleaner behind their cases and rounder at their edges, no more. What made 301 another room was looking at photographs and modelling what they show.

**Order of work**

1. *Photographs first.* One along the axis by day, one by night, some from a chair's distance. Take the newest where they differ. Crop them large: most of what was wrong in 301 (straight rows of black squares, pierced splats, grey table tops, windows between the cases) was wrong because nobody had looked closely.
2. *The same camera.* Find eye, direction and lens until the horizon and one far and one near thing lie where the photograph has them; about 53 degrees upright is a telephone held level. Put both pictures into one, side by side, and write down every difference before mending any.
3. *Mend by size in the picture*: light and tones, then what fills the foreground, then patterns, then small things. Lamps that burn out spoil every picture, so they come first.
4. *Bake properly for every judgement.* The quick light of `--inside` with a newer source shows clouds and fans that are not there after `--insidelight NAME`. Six to ten views in one run cost little more than one.
5. *Look from a chair as well as from the door*, and once in its place on the campus (`--shots`): what stands behind the windows changes a room more than anything in it.
6. *A blind reader at the end*: somebody who has not worked on it gets the photographs and pairs of old and new without being told which is which, their order mixed from pair to pair, and says what still gives it away.

**What costs what.** 301 near by went from 394 to 589 thousand triangles at its fullest place, its pack from 3.93 to about 4.2 MB. Finest versions of chairs reach 5.5 m, not 7: with thirty in sight that decides. A face of the room (`litTop` in `in_butler.cpp`) takes light corner by corner, a thing only from six sides; so tops of tables under lamps are worth being faces.

**Traps**

- A plain face behind a raised rim or grooves comes out black, for the shade of a thing is asked at its corners only: lay corners across it, or model rim and field as one skin.
- Two faces less than a millimetre apart flicker or hide one another; corners of a large room lie on a grid of about .9 mm.
- A thing is made once under its name: put every measure that changes its shape into the name, or the second size gets the first one's model (the frames of the portraits).
- Things set on a table: check from above that they lie on it. Those of 301 hung before its edge for days.
- Some parts of the kit (`letters`, `dentilRow`, `sheet`) set `k.frame` back to the origin. What is drawn after them without a new `frame` lies at the middle of the campus, and the floor of the room runs in stripes: the bake now says "lies far outside".
- Repeats in the wood (large figure) betray panels; `args(gloss, 2)`.
- Changes to `shaders/inside.frag` reach every house at once. Draw Lerner (floors below the box of the room) and the chapel (terrazzo) after each: the first scuffs covered whole walls there, the first polish made the floor a mirror.
- `ASTRAY=1` for walls of one room that stand in another, before searching for smudges elsewhere.

### What is near and what is worn

Since 27 December 2026 the kit does by itself what used to make rooms look like models; Room 301 of Butler (`src/in_butler.cpp`) is the room to compare others with.

- **Edges.** `k.slab` breaks its edges by up to 3.5 mm (`k.ease`: another measure, 0 sharp). The strip shares the corners of the faces beside it: no corners more, 44 triangles instead of 12, and only in the closest version of a thing and in what is fixed. Faces left out by `skip` keep their edges sharp, so pieces that go on into one another must say so, or a fine groove shows where they meet. `SHARP=1` turns it off.
- **Panels** (`panelled`, `sunk`, doors) have a small moulding round the field. Lay them in front of the board behind by at least their depth, or the board shows instead of the field.
- **Grain.** `k.sweep` and `k.moulding` run the grain along the piece; `k.board` is a face with mitred ends. `look::OAK.args(gloss, 2)` is quiet, straight-grained oak for panels and furniture; 0 has the large figure.
- **Wear** is drawn by `shaders/inside.frag` without data: what turns round a few millimetres is an edge and is rubbed; wood, paint and plaster are scuffed up to about 20 cm over the floor of the room; dust lies on level faces over 1.5 m. Plaster has patches painted over later, and with `args(rough, age)` stains and mended cracks.
- **Ceilings cast in relief**: patterns 12 to 15 of `F_ORNAMENT` (leaves in two colours or one, egg and dart, small blocks), colours 5 and 6; with colours 7 the patterns 1 to 7 are cast as well, a key for instance. They are heights (`high()` in `inside.frag`), lit from the middle of the room and shading themselves; a new pattern of this kind is one more case there. It needs no triangles, no bytes and no bake.
- **Lamps** should be as bright as one sees them, not as they are: a bulb `GLOBE.args(30, 0)`, a disc in a ceiling 20, a cloth shade 1 outside and 3 inside, with a tint for each corner so that it is brightest at the height of its bulb (`parchment` in `in_butler.cpp`). What lights the room is `k.light`.

- **Shade where things stand.** A thing gets its light by six sides, so nothing it stands on knows of it. `shaders/gtao.frag` therefore takes more light away in rooms where something stands within some 30 cm (`NEARBY`; little hollows such as mouldings are left alone). It costs no bytes and works for every room without a bake.
- **Tops and floors under lamps.** A table top that is part of a thing cannot show the pool of its lamp. Lay the top as a face of the room, divided every 6 cm or so (`litTop` in `in_butler.cpp`); the same for the floor round a desk, every 20 cm, with a hole for it in the large floor. Such a net must differ from its neighbour in finish or tint by a hair, or the bake joins the two and divides them again coarsely. A lamp with a shade is three lights: a strong cone down, a weak one up, a little to all sides. This cost 301 some 0.23 MB.
- **Large pieces built in.** `k.build(id, p, yaw)` instead of `k.put(id, p, yaw)` makes a thing part of the room: its light is traced corner by corner, so a lamp lights the shelf below it and a table has a dark side. One bumps into it as before. Every copy costs all its corners, there is no coarser version from afar and it takes no colour of its own: for desks, carrels, counters, not for chairs. In 301 the 16 carrels are built in: a reader found them nearer to life so, but liked the plain long tables better as things, for built in they lost the dark line round the top and the shade under it (narrow reveals are too fine for light traced at corners). Compare before you keep it. Woods tuned for the duller light of things come out too pale: darken them.
- **Finishes added**: `F_STONE` with a1 200 to 255 is old limestone indoors with clouds of soot, stones (a1 - 200) x 10 cm long: `look::LIMESTONE.args(58, 212)` has courses of 58 cm and stones of 1.2 m. `F_LINO` with a1 = 2 is a table top rubbed smooth.

**Books one by one.** `k.shelves(...)` is `k.bookcase(...)` with real books up to 11 m, then the painted row; `k.bookRow(kind, w, high)` is one shelf of them for cases of your own. Shelves whose widths round down to the same 4 cm share their books. In Butler this took 0.8 MB (some 2,000 shelves in the house). `k.oldPortrait(w, h, which, whole)` paints a dark old portrait of nobody: 1 a bust, 1.7 down to the knees. Both come from Avery and Low.

**A dark table top** was a small thing standing on its exact middle: the light of a top is taken there. Since 27 December 2026 the bake looks for a free place on the top; packs baked before keep the fault until their next `--insidelight`.

**Lamps of glass and carpets.** Round lamp glass (`F_GLOW`, and `F_SHADE` with a0 of 4 and more) with a radius of more than some 3 cm is held below the point where the picture burns to a white disc and falls off to its rim; bare bulbs, tubes and flat panels stay as they are, and what lights the room is `k.light` as before. Carpets have a pile that leans, seams every 3.66 m (tiles: a quarter turn) and paler places where many walk. Both are in `inside.frag` and need no bake.

**The sun behind the neighbours.** The light of a house is traced without the campus round it, so the sun's bounce came into halls whose fronts stand in shade (Schapiro Center at two in the afternoon in December: from the plaza its ceiling was white). `./build/morningside --insideshade all` (or a name; a minute, 8 GB) sends rays from every window through the whole campus towards the six places of the sun, and writes for each room which share of its sun arrives (lines `sun` in the plans). Rooms without windows take that of their neighbours; trees do not count. Run it again when houses, porches or windows have changed; `--insidelight` keeps the lines while the number of rooms stays. `NOSUNSHADE=1` shows the light without it. Pairs: `docs/img/rooms/sunshade.jpg`.

**Waxed floors and dust.** The mirror in the picture is sharp under a roughness of .08 and spread over it (`ssr.frag`): a finish whose roughness wavers across that value tears lamps into white blots. Keep it on one side. Dust lies only on plaster, paint, iron and wood of low gloss (a0 under 66), at no height on floors. Drawn alone (`--inside`) a room has no building round it: sun may shine in along coffers and pilasters; on the campus it does not.

**Lamps in floors and varnish.** The room's own picture is too coarse for lamps, and single rays that meet one are sparks. So `InsideArt::gleam` (`shaders/gleam.frag`, only at the full setting: .65 ms at 2560 x 1600 on an RTX 4000 Ada) reckons them: when a house loads, everything of `GLOW` and `SHADE` within some .7 m becomes one ball (`glowOf`, no new bake needed), and of the room's balls the 32 that matter most are mirrored in every surface with a roughness of about .08 to .45, spread by it and drawn out towards the eye. What stands between is looked for in the picture for the strongest one only. Flat lamps that look down show nothing to the ceiling. Rays that meet a lamp are passed over at every setting (`inside::calm`): they left warm blots on the floor of Room 301. `GLEAM=0` leaves the reckoned lamps out, `GLEAM=-1` also brings those rays back, `INDBG=1` lists the balls. Clear glass does not have it: tried, and tubes came out as clouds, since a ball is too rough a shape for something that mirrors sharply.

**Helping lamps under wide ceilings.** A lamp hidden to light a ceiling makes a round pool that ends about four times as far out as it hangs below: at 1 m the ceiling is brown between the pools, at 2.2 m, and with fewer lamps towards the middle, it is even. `lampsByDay` lowers what lamps give by day without touching the night.

**Mirror of a room.** Reflections are looked up in the box of the hull that holds the mirror point. Where the hull is only a strip of the room, as in Lerner's glass hall, floors show a hard straight edge: name the true box with `k.mirrorIn(lo, hi)` after `k.room`, lo.z on the floor one walks on (scuffs and dust are measured from it; in a house of several levels the topmost, or upper ramps come out brown with dust). It needs a bake.

**Dark clouds on lower walls** had two causes, both mended in the bake, so a house loses them with its next `--insidelight`: a wall that goes on behind panels or cases has corners there which no light reaches, and they drew fins up over the ledge; and walls of one room that stand in another take its light away, though nobody sees them there. The bake leaves such faces out and names them; `ASTRAY=1 ./build/morningside --insidelight NAME` only lists them. Where the hulls of two rooms overlap it cannot know which is right: `PROBE="x,y,z,nx,ny,nz"` before `--insidelight` tells what a place on a wall sees, of which room, and how many lamps.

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

## The threshold: in and out as one place

A house is a part of the campus, and nothing in the picture may tell where its sill is. What used to jump there, and what does it now (`src/inside.cpp`):

- **The leaf.** From outside, at a walk, it gives about 1.65 m before one is there (at 1.4 m/s) and is out of the way by then (`arrives`); from within as well. It used to follow the walker's chest at .54 m: a shut door filled the picture, then the room was there.
- **Which way it opens:** outwards (`Gate::swing` below 0, 88 degrees), as doors by which people leave have to in New York: from outside one pulls, and it starts early; from within one pushes. Inwards, as their carved or iron leaves suggest, not proven by a photograph: St Paul's Chapel, Riverside Church, Union, Casa Italiana (95 in their plans; a new bake writes the default, so say it after `k.entrance`: `k.inwards()`). Inwards because something of the campus stands right before them: Computer Science (149, not the lower door), Engineering Terrace, Faculty House, Schapiro Hall. Less far, for the same reason (`k.swings`): CEPSR's lower doors 58, Law School's front doors 62, Hamilton 82. The line `doorroom` in a list of `--film` finds such places. The angle and the sign stand in the plan; ask `turnOf`, never `door[]` alone.
- **The glass of the leaves** is clear as soon as the house is here (`leafPanes`, `leafAt`): dark panes are models of their own (`in_NAME_pane0a`), put away while the true hall is seen through them, and the clear ones turn with the leaf. Doors whose plan says less than .20 for `glass` stay dark. So are the panes over and beside such leaves (`Plan::light`): they kept a painted hall with another lamp until one stood under them.
- **The camera** (`roomShare`, `raise`). `lit()` and `key()` go from the street's to the room's by seconds, about 1.5 into light and 3 into dark, and follow how much of what one looks at is room, from some 4 m before the door to 4 m behind it. An eye gets used to a hall 2.2 m before it stands in it, if it looks into it through an opening (`ahead`). Which lights and shadows a picture is made with (`deep`) changes .9 m behind the sill on the way in, and only at the sill on the way out: at .9 m it was seen on the open leaves and the papers on them. The room's own grid of light stays until .9 m before the sill as well (`roomLight`, `begin`): faded out from 2.9 m on, it left the inside of the chapel's door black just when it filled the picture.
- **Out of a door at night** (`own`, `mine`, `quick`, `half`). How dim a lamplit room is taken to be belongs to the room and goes with it: left on the campus it made the first second outside nearly black. The eye is up to twice as quick once the room is out of the picture.
- **A shut dark door by night** (`leafShare`, `raise`). The chapel's leaves filled the picture and the camera opened by a stop before they did, so the nave stood white in the gap. While an opaque leaf covers more than a tenth to under half of the picture the camera almost holds still, and is quicker once room is seen.
- **The camera** (`roomShare`, `raise`). `lit()` and `key()` go from the street's to the room's by seconds, about 1.5 into light and 3 into dark, and follow how much of what one looks at is room, from some 4 m before the door to 4 m behind it. An eye gets used to a hall 2.2 m before it stands in it, if it looks into it through an opening (`ahead`). Which lights and shadows a picture is made with (`deep`) changes .9 m behind the sill on the way in, and only at the sill on the way out: at .9 m it was seen on the open leaves and the papers on them. The room's own grid of light stays until .9 m before the sill as well (`roomLight`, `begin`): faded out from 2.9 m on, it left the inside of the chapel's door black just when it filled the picture.
- **Out of a door at night** (`own`, `mine`, `quick`, `half`). How dim a lamplit room is taken to be belongs to the room and goes with it: left on the campus it made the first second outside nearly black. The eye is up to 2.6 times as quick, by the share of room that is in the picture at the moment (it waited for a mean of .6 s, and the first two seconds outside were black): a second after the darkest picture Kent is at 44 of 46 instead of 37. Do not make it quicker: at 4 times a blind eye took Kent's door for a switch; at 2.6 it liked it better than before at Kent (65 %) and at Lerner (70 %). [Before and after](img/threshold/dark_doors.jpg).
- **A shut dark door by night** (`leafShare`, `raise`). The chapel's leaves filled the picture and the camera opened by a stop before they did, so the nave stood white in the gap. While an opaque leaf covers more than a tenth to under half of the picture the camera almost holds still, and is quicker once room is seen.
- **Out of a dark door by day** (`leafShare`, `raise`). The same the other way round: the camera opened up for the chapel's dark leaves, and the sunny campus stood white in the gap for a second. It now almost holds still while a leaf covers the picture and is up to 5 times as quick once the campus is seen (2.6 gave 94 where 85 stands now, three pictures after the gap; a blind look saw no difference). The gap itself stays white.
- **Rooms seen from outside by day** (`abroad`) show two fifths of their light, for in the film the panes are nearly black beside a sunlit or grey wall. The rule goes with the height of the sun (none of it from sunset on) and fades between 7 and 2 m before an outer door of the house, so that the hall one walks into is as it was. Glass beside its wall, overcast at 12:30: Barnard's arches .200 -> .093, Lerner's doors .133 -> .062, Butler's lounge .076 -> .055; Low's front .119 -> .116. Six doors, overcast at 12:30, panes by wall from 6 m: Lerner .66, Kent .59, Butler .21, Avery .20, Low .11, and Mudd .83 (1.13 from the terrace, 2.06 without the rule): white walls right behind the door, which lies in the shade of Fairchild. Mudd alone therefore shows .15 of its light instead of .40 (.57 from 6 m, .59 from the terrace); on the last metres it comes back as elsewhere, and the walk through its south door is the same to a tenth of a per cent. Butler's tall panes have a switch of their own in `facade.glsl` and stay at .059 (film .09); painted rooms are as before. [Before and after](img/threshold/rooms_by_day.jpg). Walks in by day measure the same as without it, and a blind look saw no difference.
- **Lit rooms after dark** (`src/burning.inl`). Which rooms of a house one can walk into burn is decided once, for the painted room behind a pane and for the true one alike, so nothing goes on or off as one comes closer. Halls, stairs and rooms with an outer door burn all night. Of the others in term every second one from dusk until about 22:00, then one in three; from 14 December one in three from dusk on; in the winter recess (23 December to 18 January) one in ten; none from about 1:00 to 6:00. Butler burns all night in term, in the recess until about 21:00 and then one in three (a guess: no source for its recess hours); Room 301 in the recess from eight in the morning until midnight: its great windows are painted by a rule of their own in `facade.glsl`, which is told by `SWITCH` being 2 (`inside::rests`). Diana, Milstein and the Law School keep the draw of all other buildings. In a room that does not burn the lamps are out; they come on as somebody walks into that house, not in its neighbours. By day the lamps of true rooms are on; each room takes its turn while the sun sinks from 4 degrees to the horizon. The panes are matched to the plans as they come (`markPanes`, 809 rooms; in a browser most copies come after the start), so no cook is needed. [Before and after](img/threshold/lit_rooms.jpg).
- **The campus seen from within** keeps its fine grid of light: the room's grid takes the place of the first, and the campus's own moves into that of the coarse one until the picture is done (`begin`, `end`).
- **Light through the door.** The day through the door's glass is in the bake. What the leaves keep out is added while they stand open (`doorDay`, `doorAt` in `shaders/inside.frag`); the sun comes in by the shadow maps. At night the hall's lamps light the step (`spill`, sent with the lamps of the cars); seen from within it is almost out, for the leaves have the light of the room already, and papers on them shone like lamps. It is a twentieth of what the size of the door would give (`spillK` .07): on the columns of Low and the chapel more of it was taken for the light of the campus, and everything behind them went black. `SPILLK`, `NOSPILL` in the environment try other values.
- **Sound** (`heard`, `src/sound_world.cpp`): the street goes and the room begins to answer over the first 3.5 m, or as the leaf shuts.
- **The pack** is asked for by where the walker will be in four seconds, besides where they are (`policy`, `SOON`).
- **The body of a leaf** (`src/leafbody.cpp`, called at the end of `inside::open()`): the doors of the fronts are boxes without backs and without ends where they meet, made to be seen shut from the street. Cut out and turned they were two skins with a gap between them, and strips of the case, sills and litter bins swung along. `leafCase` finds the leaf's own edges and gives back to the frame what lies past them; `closeLeaf` looks at the rest from straight before it in cells of 4 mm and adds what is missing of its back, its outer edges and the edges round its glass, in the material of the front beside it, then a bolt plate with a latch, or the hole for it on the other leaf. Nothing is to be done in a house's own file. Papers and grilles stay sheets. Whether all are closed: `LEAFDUMP=file` in the environment writes every leaf as it was cut out, and `tools/leaf_check.cpp` counts for each what one can look into, before and (`close`) after, and draws it (`pic=DIR`; what is seen from behind is red). A leaf with a stile missing altogether was cut wrongly: compare `lw` in its plan with the model. Two kinds stay as they were cut: the houses named in `asItWas()` (others work on their doors), and a leaf of which less than two fifths would be left (Fairchild's glass doors).
- **The glass of a leaf that has turned** (`InsideArt::windows`, `uLeaf` in `shaders/glass.frag`): every pixel of a pane begins its look into the mirrored campus at a spot of its own, up to half a metre aside, and the pictures that follow even it out. In a leaf that turns within its own porch half of those looks ended on the jamb, and it stood full of dots for as long as it moved. Such a leaf now looks one way everywhere.
- **Wet prints** (`tread`): after rain or on snow the first nine or ten steps inside leave marks that dry within two minutes.

**With E, seen from behind:** the walks of `tools/threshold.py` go through doors that open by themselves, with the eye in the head. What a player has is `use doors shut`, `third 1`, `walk` to 1.15 m before the leaf, `go .15 we`, `go 2.9 w` in a list of `--film`. `FILMDT=.1` in the environment takes a picture every tenth of a second instead of every thirtieth, for machines without a graphics card; `told.txt` says for each how many milliseconds the step and the picture took. Changes between two pictures are then about three times as large as in the tables below.

**The test:** `python3 tools/threshold.py walk DIR`, then `measure DIR`; `strip` and `film` make pictures of a walk, or of two beside each other. It walks at 1.4 m/s from 8 m before the door to 8 m behind it and back, 30 pictures a second. `--quick --size 320 180` where the processor draws. One start of the engine does all walks; it needs 9 GB.

What it measured on 27 December 2026, from 4 m before the door to 4 m behind it at 320 by 180, software drawing, before this work and with it. Of every two pictures that follow each other: how much the brightness of the whole picture changes at worst, and how much that of the things which stay in view (12 is the most it can say). The first cannot be small where a bright door leaves the picture or a dark leaf turns through it; the second is the eye's own doing.

| walk | whole picture, in | in view, in | whole picture, out | in view, out |
|---|---|---|---|---|
| Butler, sun | 19.5 -> 10.2 % | 12 -> 2 % | 19.5 -> 5.0 % | 2 -> 1 % |
| Low, sun | 17.4 -> 19.3 | 4 -> 3 | 7.0 -> 4.2 | 2 -> 1 |
| Lerner, sun | 42.5 -> 10.0 | 12 -> 1 | 5.4 -> 5.9 | 1 -> 1 |
| Butler, grey | 21.7 -> 10.1 | 12 -> 2 | 19.8 -> 5.6 | 2 -> 1 |
| Low, grey | 23.2 -> 11.0 | 12 -> 2 | 13.1 -> 7.8 | 1 -> 1 |
| Lerner, grey | 10.4 -> 11.8 | 11 -> 1 | 4.7 -> 7.5 | 1 -> 1 |
| Butler, night | 17.4 -> 22.3 | 12 -> 4 | 56.8 -> 23.2 | 3 -> 4 |
| Low, night | 96.5 -> 16.6 | 12 -> 3 | 23.5 -> 11.1 | 2 -> 8 |
| Lerner, night | 31.6 -> 12.5 | 9 -> 1 | 48.2 -> 40.6 | 10 -> 6 |
| the campus alone, sun / grey / night | 1.7 / 1.3 / 2.6 | 0 / 0 / 1 | | |

Four metres were not enough: in Butler the passage ends 4.2 m behind the door, and with the room the whole picture jumped by 47 % in one step. The camera now goes from room to room by seconds as well (`raise`). Walks of 8 m after that, sun and night: in view 5 % at most (Butler at night, on the way in), elsewhere 1 to 4. With the rules of light changing at the sill on the way out, walks of 5 m: by day 1 to 3 %; at night 1 to 5 on the way in, 4 on the ways out of Low and Lerner, 7 on that of Butler, 1.2 to 1.4 m before the sill, where both leaves turn in the light of the hall and grow lighter. What still changes the whole picture there are leaves that swing past the eye, looked at one by one.

The last build, walks of 5 m, Standard beside High (`--tier 1` and `2`; worst change between two pictures, what stays in view / the whole picture, in %):

| | Standard | High |
|---|---|---|
| Butler, sun, in | 2 / 8.2 | 2 / 9.0 |
| Butler, sun, out | 2 / 6.1 | 2 / 6.4 |
| Low, sun, in | 2 / 14.0 | 3 / 14.4 |
| Low, sun, out | 1 / 3.1 | 1 / 3.4 |
| Butler, night, in | 5 / 23.8 | 5 / 22.5 |
| Butler, night, out | 3 / 16.0 | 3 / 13.9 |
| Low, night, in | 2 / 18.5 | 2 / 18.1 |
| Low, night, out | 3 / 10.3 | 5 / 9.7 |

The build of 28 December, walks of 6 m at 480 by 270 with passers-by, four houses (what stays in view / the whole picture, worst step in %), and the marks of a blind look, before -> after, out of ten. The look was taken by a fresh helper (a program, not a person) that did not know which row of pictures was which; a difference of one mark means little.

| | in, % | in, marks | out, % | out, marks |
|---|---|---|---|---|
| Butler, sun | 2 / 10.3 | 3 -> 7 | 2 / 6.5 | 6 -> 7 |
| Low, sun | 4 / 26.4 | 3 -> 6 | 1 / 3.3 | 8 -> 7 |
| Lerner, sun | 1 / 9.5 | 3 -> 8 | 1 / 8.4 | 7 -> 7 |
| Chapel, sun | 3 / 12.7 | 6 -> 6 | 3 / 16.4 | 6 -> 5 |
| Butler, night | 3 / 13.8 | 2 -> 9 | 4 / 10.9 | 6 -> 6 |
| Low, night | 2 / 9.4 | 2 -> 8 | 1 / 6.1 | 5 -> 8 |
| Lerner, night | 1 / 8.8 | 2 -> 8 | 12 / 29.1 | 5 -> 5 |
| Chapel, night | 9 / 11.5 | 3 -> 6 | 7 / 56.3 | 7 -> 6 |

So the ways in are far better at three houses and at the chapel by night; the ways out are about as they were, but for Low at night. Lerner's walk goes 4.2 m deep, for a screen with notices stands 4.9 m behind its door. All four at night, before over after: `docs/img/threshold/four_houses_night.jpg`; the other pictures and the two films there are of Butler, Low and Lerner as they were on 27 December.

Tested on that build together with `main` of 28 December, 13:20 UTC: walks, 95 doors, flicker (560 of a million pixels), the Mac check, all programs in WebGL2 at Standard (79) and High (80). The walks at night were filmed again on it and give the same numbers; the walks by day and the marks are from the build of the same morning.

By day the aim of 2 to 3 % in what stays in view is met but for Low's way in (4); at night it is not everywhere (Butler's and Lerner's ways out, and the chapel both ways).

**Not proven:** the cost of a picture and its smoothness on a graphics card or in a real browser (the shaders do compile in Chromium's WebGL2, both tiers); how early a pack is there at a run (only calculated); sound by ear; lightning, wet prints and E at a door that opens outwards, none of them seen on the campus. **Still to be seen:** the first steps out at night are very dark (Lerner most of all, in the old version too); the panes over and beside Lerner's doors do not show the hall behind them; the gap of the chapel's doors is over-bright as they open at night, and it grows darker for some steps after; by day its first view out is glaring; Low's hall is very dark at first by day; speckle and dotted streaks at the edges of swinging leaves; ragged patches on Lerner's door posts; notices on Butler's doors are blank from behind.

## Stacks

Behind the oak door in Butler's circulation hall the stacks go on for ever. `src/in_stacks.cpp` builds one repeat of shelves, aisles and cross aisles (16.32 by 15.21 m, measures in `src/stacks.h`) and round it a rim of the next ones, which only throws light on it and stops the walker at the seam; the rim's walls and things are left out of the pack. It lies 200 m under the hall.

**No end.** `src/stacks.inl` (a part of `inside.cpp`) draws that one repeat up to twenty-five times round the eye. `inside::stacksStep`, called once a picture from `update` in `main.cpp`, puts the walker back by exactly one repeat when he is .3 m past its edge, and everything that remembers where he was goes with him (`shift` of `Player`, `Figure` and `Renderer`: the last picture's camera above all). The count of repeats goes on instead, and which books stand where, which lamps burn, what the cards say and what lies about are drawn by lot from that count: nothing changes in sight, no two repeats are alike, and what one has passed is there when one comes back. Nothing in there may use the place in the world for its pattern (marble, bronze, gilt and iron do: `vP` in `inside.frag`), or it jumps at the seam.

**Light.** The bake burns all lamps. A small picture seen from above (`uDim` in `inside.vert`, five by five repeats) says how bright those near each place burn at the moment, and is multiplied with it: a little over half of them burn, some flicker, none burns further than 23 m off, and now and then the last one behind the walker goes out for a while. Nothing is drawn beyond 27 m, where it is black. The light in the air (`Grid`) is one mean value for the whole place, for the grid of one repeat would end somewhere and show at the seam. The meter is held at -1.9 stops (`STACKKEY=` tries another).

**The way in and out.** The eastern of the two oak doors beside the desk (8.63 m east, 233.0 south, floor 47.90) opens with E. Behind it lies `Way to the stacks`, a room of Butler: a metre and a half of dark passage that ends in black. Who stands in it has the door fall shut behind him, and when it is shut he is put 200 m down, to the same place in the same passage, if the pack is there; with him the light goes up and the steel door at the far end swings open (`endlessWake`, 1.8 s). Somebody else can hold the oak door open for six seconds, no longer. Whoever goes back to y -234.2 is put up again and stands before the shut oak leaves. The steel door that leads out stands open in the repeat one came in by and in about a quarter of all others, with a lamp over it and a sign; in the rest it is shut. How light the dark passage is follows the oak door (`stackDark`).

**Doors between rooms.** `Kit::hinged(look)` right after `opening()` hangs two leaves in it, which are opened by hand like those to the street, swing to the side of its first room, hide the room behind them while they are shut (`flood`) and stop the walker (`barred`). They are things of the pack (`swing_..`), so they take the light of the room; the bake leaves them out, as if the door stood open.

**Tests.** `--inside stacks tests/inside_stacks.txt OUT`, `--insidewalk stacks tests/inside_stacks_walk.txt`. `STACKAT=3,-2` begins in another repeat. `STACKNOWRAP=1` never puts the walker back: a `--film` with and without it has to give the same pictures (as far as the rim reaches, 2.6 m east and 4 m north).

## The subway station

116th Street-Columbia University on the 1 (`src/in_subway.cpp`, 28 December 2026), under Broadway from 114th to 118th Street: two platforms with three tracks between them, a mezzanine with turnstiles that joins both pavements, four stairs from the street at 116th and a long way out at 115th. Shapes and measures after photographs, the landmarks report and the survey drawings; mosaics, frieze and advertisements are drawings of our own.

- **Gates.** The stairs and their walls belong to the street (`subwayHoles` in `src/world.cpp`, models from `tools/blender/street_nyc.py`); the room begins at the foot of each. Its gates have no leaves (kind `d`, leaves 0, glass .25): such an opening always counts as open, from however far one looks (`ajar`, `heard` in `src/inside.cpp`).
- **The shaft of a stair** gets a little light of the station (`STAIRLIGHT` in `shaders/gbuffer.frag`, only for copies placed with `ex[0]` 116), for the wide probes outdoors know nothing of a hole two metres broad.
- **The train** (`src/train.*`): ten cars a side, built with the room as things named `lampcar_...`; what is named so throws no baked shade, moves by the clock in `train::now`, and is left out while it is away. Every 105 seconds on each track: it brakes in, stands 17 seconds, opens its doors on the side of the platform and goes. Its inside shines by itself. `TRAINAT=seconds` starts the clock elsewhere (20: the uptown train stands with open doors), `NOTRAIN=1` leaves it out of the bake. Its sound keeps to it (`src/sound_world.cpp`).
- **The inside of a car** is `cabin()` in `src/train_inside.inl`: moulded benches over a heater grille, a sloped band of cards and lenses, the row of milky panels down the middle of the ceiling, eight poles (`train::pole`), bars bent up to the ceiling, end walls with their doors. What hangs in the frames is in `src/train_cards.inl`: thirteen cards set in type, things of their own (`lampcar_card0` to `12`), about a third of the sloped frames empty; `CARDSHEET=1` with `--insideplain` shows them side by side at y -181. An R62A has no straps. Its steel is `F_STEEL` with `a1` 215. The plastic before its tubes is `a1` 217 (the tubes and their ends show through). Who rides takes the light from the air over the tracks: `carAir` in `src/inside.cpp` puts the car's light there when the pack is read. A leaf of a door slides behind the lining, so nothing on it may stand further in than .070.
- **Getting on** (`src/ride.*`). `ride::step` runs once a frame before the walker moves. `ride::walls` lays what is solid at the platforms over the room (`Bvh::also`): the edge, with gaps where a standing train has open doors, and the car itself with seats and poles. It is not in the pack, for it moves. Whoever stands in a car is carried by its offset; before the tunnel ends the picture goes dark, and he waits in the car that comes next, which is the one on the other track (`BACK` in `src/ride.cpp`; on the same track it would be dark for more than a minute). E in the dark puts him on the platform. Doors that shut move whoever stands in them to the nearer side. The clock of the trains is only read, never changed.
- **The turnstiles turn**: their arms are twelve things `lampgate_0` to `_11`, a ten degrees' turn apart, all put at every turnstile; `train::moved` hides all but one. Which one follows from how far the walker in that lane has come (`train::turn`, `ride::passes`), for the player and for everybody else.
- **The steel of the train and the dirt** are in `shaders/train.glsl` (included by `inside.frag`). A car slides along one line, so what its brushed sides mirror of the platform is reckoned from the measures of the station (`seenFrom`; `seenAhead` for its ends) and stays right while it moves; the looks of the train carry finish `F_STEEL` with `a1` 201 to 205 and `F_GLOW` with `a1` 210 to 214 (215: see above). `grubby` stains everything that lies under Broadway: spills and chewing gum on the floor, runs of water, soot and rust on walls and girders, damp patches on the ceilings, dust of brakes between the rails. Litter is made of things (`litter()` in `src/in_subway.cpp`).
- **The meter on the platforms** takes nothing for darker than .08 (`train::below`, `lum.frag`; the platform itself reads about .2, and its lamps never change): otherwise the black tracks burnt the platform white. `TRAINHELD=1` stops the clock of the trains for pictures.
- **The people of the station** (`src/platform.*`, since 29 December 2026) are worked out anew for every picture from the clock of the trains and nothing else: who comes for a train, where they wait or sit, by which door they board, who gets out, who only rides through. Nothing is remembered from picture to picture but the pose, so the same second shows the same people everywhere; online that clock is the true time of the server (`train::sync`). Two lanes from the street to the platform never cross, everybody keeps to the right. How many there are follows `People::crowd`; the setting for people switches them off too. `--platform-test` goes through two rounds of the trains in three seconds and tells of anybody who leaps or walks through somebody else.
- **Steel in the upper hall** (`hallSteel`, `seenHall` in `shaders/train.glsl`): `F_STEEL` with `a1 = 210` mirrors a reckoned hall smeared across its grain, as the cars do with `carSteel`; without that a turnstile looked like grey plastic. `F_GLOW` with `a1 = 9` is a screen or signal lamp that lights nothing. Sheet metal with round corners: `Station::prism` in `src/in_subway.cpp`. **A passage without leaves** has a dark wall in its house's plug (`src/inside.cpp`), or one sees the sky through the ground until the pack is loaded.
- **Tests:** `--insidewalk subway tests/inside_subway_walk.txt` (ten ways, and `ride`, 276 trials: on and off the train at both platforms, standing in closing doors, walking against the edge), `tests/inside_subway.txt` (rooms), `tests/inside_subway_world.txt` (from the street), seven routes `subway_...` in `tests/walks.txt`.
- **`--insideplain NAME LIST DIR`** draws a room straight from its source, flat and in a second or two, without a bake or a graphics card: use it until the shapes are right, and only then bake.

## In the online game

A cooked world (`src/cook.cpp`, docs/ONLINE.md) has no meshes to look at, so `inside::ark` writes down what `inside::open` found out from them: the plans, which triangles of the sheet of clear glass are panes in doors, and the panes of windows that show the true room. It takes the place of `inside::open`; the pieces cut out of the shells (`in_NAME_plug`, `_dark`, `_leaf0a` ...) are models like others, and their copies stay in the first block, for doors have to swing. The packs are the set `inside` of `world.json`; the engine asks for one with `needInside`, web/loader.js brings it and hands it to `on_inside`. A browser holds one building at a time. Tier 0 leaves out four rounds of light, tier 1 two (`gLighter`), tier 2 none.

Shadow maps that are kept from picture to picture (`src/sunmaps.cpp`) hold the rooms in the tiles of their first three, beside the shells: a building's tiles are drawn anew when it has come, when somebody goes in or out, and where a door swings (`InsideArt::begin`, `spoil`). What was cut out of a shell for its door may be made of anything a wall or a pavement is made of, more than kit parts are: such pieces are a sort of their own (`stuffOf` in `src/matclass.cpp`, 4) with a program that knows it all.

`NODE_PATH=$(npm root -g) node web/test/two.mjs DIR OUT --tiers 00 --houses ten` walks into ten houses by their doors, along ways of `tests/walks.txt`, takes three pictures of each and says what lies on the card and in the page.

Nobody arrives in a room: who left in one comes back before its nearest door (`inside::doorstep`, in `on_spawn`, `on_wake` and `on_away` of `src/online.cpp`), and everybody sees their character walk away from there.

**What rooms cost.** `INCOST=1` prints, for every picture, triangles, draws and pixels of the rooms (`rooms` from within, `abroad` through windows and doors), of the panes before true rooms and of clear glass within; `INDBG=1` names the windows and says which room costs what. At 960 by 540, cooked world, thousands of triangles / draws / thousands of pixels:

**The depth first.** Surfaces of rooms are dear, and in a hall desks, shelves, books and walls stand behind each other: Room 301 reckoned 1.9 times as many pixels as one sees. So `InsideArt::depths` lays down the depth of the walls and of everything larger than .35 m before (`deep.frag`, empty), and the surfaces after it come to 1.05 times; the picture is the same to the bit (`ROOMZ=0` leaves it out, `ROOMZ=2` takes the small things too, which gains nothing). For the same reason `inside.frag` has no `discard`: clear glass is left out in `inside.vert`. Grain that distance has faded to nothing is not reckoned (`vn`, `if (f > 0.)`): keep to that in new finishes. Below the full setting the noise comes from a sheet, as for the campus (`NOISEMAP`).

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

