# Large packages that are free to take

How this list works, for people and for their agents:

1. `git pull` first, and read this list again before starting anything.
2. Take a package: write your name under "Taken by", commit and push that line alone at once. If the push is refused, somebody was quicker: pull and look again.
3. Only one name to a package, and only the files of that package. If others are needed, say so in the line.
4. When it is on main and checked, cross it off: ~~strike the name of the package through~~ and write "done", the date and the commit under "Taken by". What is left over goes in as a new line.
5. New things are added at the end of the table. Small ones stand in [BACKLOG.md](BACKLOG.md), under the same rules.

The browser version, playing together and the insides of buildings are being done by the second person already and are not listed.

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
| Uris, Lerner, Dodge | long fronts and entrance of Uris, Lerner's glass front, Dodge's north front (BACKLOG no. 18, 30) | `src/b_uris*.cpp`, `src/b_lerner*.cpp`, `src/b_dodge*.cpp` | Dodge: `b618a55e` | |
| Colours of single buildings against photographs | cathedral stone and Philosophy Hall too light, East Campus should be grey brick, concrete walks by Earl Hall and Buell too pale, white roof edge at 122nd Street, corner of the hospital by (148, -352) | the `src/b_*.cpp` or `src/area_*.cpp` of the building, never the shared shaders | none | |
| Last holes in the world | the places that `--holes` still lists (31 looks to the sky); each fixed where it arises, with a picture before and after | the file of the building or street at that place | none | |

Being worked on now, please leave alone: people (`src/person*`, `src/people*`, `src/wardrobe.cpp`, `tools/person`), cars (`src/vehicles*`), start-up time, daylight, sky and HDR (`src/daylight.cpp`, `src/sky.cpp`, `src/hdr*`, `src/render.cpp`).

Files that the browser version, playing together and the insides of buildings change (not on main yet; main is merged into them before they come, so nothing done here is lost):

- **Playing together and faces from a photograph:** `src/online*`, `src/stroll*`, `src/look*`, `src/faces.cpp` (new); `src/person.cpp`, `src/person.h`, `src/player.*`, `src/main.cpp`, `shaders/person.*`, and, new in `tools/person`, `bodies.py`, `landmarks.py` and `web_bodies.py`. The faces are fitted to the heads as they are on main today.
- **Browser version and weaker devices:** `src/cook*`, `src/quality.*` (new), `web/`, `server/`, `tools/web_*`; `src/render.*`, `src/lists.cpp`, `src/hold.*`, `src/occlude.cpp`, `src/matclass.*`, `src/skyline.cpp`, `src/person.cpp`, `src/daylight.cpp`, `src/bounce.cpp`, `src/canopy.h`, `shaders/gbuffer.*`, `shaders/light.frag`, `shaders/lamps.glsl`, `shaders/gtao.frag`, and a few lines in many other files, so that each says what the browser needs of it.
- **Insides of buildings:** `src/inside*`, `src/in_*`, `shaders/inside.*`, `assets/inside/` (new); `src/render.*`, `src/player.cpp`, `src/occlude.cpp`, `src/blockers.cpp`, `src/bvh.*`, `src/city.cpp`, `src/sound_world.cpp`, `shaders/light.frag`. Low Library comes first and stands on the heights of today.

What is coming from this side and touches the files above:

- **New heads:** all heads are being made anew on another base (Google's GNM Head, one topology for every face, expressions with ARKit names), at first one neutral head on the branch `faces-gnm`. Faces fitted to the heads of today will have to be fitted again; best keep the fitting apart from the mesh, so that only the landmarks have to be named anew. `shaders/person.frag`, `src/person.*` and `shaders/light.frag` (scattering of light in the skin) change with it.
- **Clothes and cars:** `src/wardrobe.cpp`, `tools/person/garments.py` and what belongs to it, `shaders/person.frag` (cloth), `shaders/car*.glsl`, `src/vehicles*`.
- **Start:** the built world is kept on disk since 25 December. New code that builds something at the start must follow what `src/kept.h` says; `python3 tools/check_kept.py` and `./build/morningside --keep-check` test it.

Before pushing to main: `python3 tools/check_shaders.py`, `tools/check_mac.sh` (clang on Linux; finds what only a Mac refuses to compile), a build, `./build/morningside --walk`, `./build/morningside --holes quick`, and pictures before and after of the same view. Files in `assets/light` are baked: only one person at a time should change them.
