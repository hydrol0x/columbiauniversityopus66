# Morningside

A walkable recreation of Columbia University's Morningside Heights campus and the Manhattan blocks around it, running on a renderer and engine written from scratch in C++17.

Everything is placed from survey data: building shells and heights, street edges, trees, hydrants, bus stops and shop names come from public datasets. The campus buildings are then rebuilt in detail over those shells from photographs and a 2021 walking-tour video.

## Build and run

You need CMake 3.16 or newer, a C++17 compiler and a GPU with OpenGL 4.1. GLFW is used if installed and downloaded otherwise.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j
```

```bash
./build/morningside
```

Add `--fullscreen`, `--size 2560 1440` or `--scale 0.7` (render scale, for slower GPUs) as needed. The first seconds are spent compressing textures.

## Controls

| Key | Action |
| --- | --- |
| W A S D, mouse | Walk and look (click the window to capture the mouse, Esc to release) |
| Shift, Space | Run, jump |
| Tab | Jump between places: College Walk, Low steps, Alma Mater, Butler, the chapel, Broadway and so on |
| 1 to 5 | Overcast December, winter afternoon, clear midday, dusk with lamps lit, June morning |
| F, then E and Q | Fly, up and down |
| + and - | Render scale |
| [ and ] | Exposure |
| R, H | Toggle screen-space reflections, toggle help |

## Renderer

- Deferred physically based shading (GGX with energy-aware environment response) in linear light, with scanned albedo, normal, roughness and height maps.
- Displacement: each masonry and paving material has a height map that is ray-marched per pixel (parallax occlusion mapping) with self-shadowing and height-based occlusion. Mortar joints, paver gaps and bark have real parallax; silhouettes stay on the base mesh.
- Lawns of single blades (`src/grass.cpp`, `shaders/grass.vert`): half-metre patches of up to 7,500 blades, each a bent strip built in the vertex shader. With distance fewer and wider blades are drawn, ranked so that none pops in or out, and beyond about 30 m the turf's surface alone goes on; `shaders/lawn.glsl` decides colour, straw and wear for both. `GRASS=0` leaves the blades out, to compare the two.
- Sun shadows from four cascades with variable penumbra plus screen-space contact shadows; ground-truth ambient occlusion; screen-space reflections.
- Sky from a multiple-scattering atmosphere with ray-marched clouds, computed offline per preset.
- Bounce light from two baked volumes of light probes, path-traced on the CPU by the same program (`--bake`).
- Interior mapping behind windows, temporal anti-aliasing, bloom, automatic exposure and an AgX tone curve.

## World

- `src/campus.cpp`: Low Library, Butler, St Paul's Chapel, Earl, Buell and the McKim, Mead & White halls, the dormitories, Lerner, Uris, Mudd, the Northwest Corner Building, Law, SIPA and the rest of the campus.
- `src/street.cpp`: the neighbouring blocks with real openings, cornices and storefronts, Riverside Church, Grant's Tomb.
- `src/props.cpp`: lamps, benches, statues, gates, chains, street furniture, parked cars, roof plant.
- `src/trees.cpp`: procedural trees by species with bare winter and leafed summer crowns.
- `tools/blender/`: scripts that model the sculpture, column capitals, lettering, street furniture and vehicles in Blender and export them to `assets/models`.

## Checks

```bash
./build/morningside --walk tests/walks.txt
```

walks scripted routes without a window and reports where each one ends.

```bash
./build/morningside --shots tests/views.txt out --size 1600 900 --frames 24
```

renders still views. `--bake all` recomputes the skies and light probes.

## Sources

- Building shells: NYC 3D Building Model and building footprints (NYC Open Data). Street trees: NYC Parks. Terrain: NYC lidar elevation.
- Streets, shops and street furniture: © OpenStreetMap contributors, ODbL.
- Aerial used for layout only: New York State orthoimagery.
- Material scans: CC0 materials (MatSynth collection). `tools/cook_walls.py` cuts single bricks out of them and lays the wall materials; `tools/cook_textures.py` makes the rest.
- Lettering: Cinzel and Oswald, SIL Open Font License (`tools/fonts`).
- Reference only, never copied into assets: the supplied walking-tour video, Library of Congress photographs, and Wikimedia Commons photographs.

The names and marks of Columbia University and of the businesses shown belong to their owners. This is an unofficial recreation.
