# Morningside: technical notes

How the engine and the world are built, tested and measured. How to download, build and walk: [README](../README.md).

A walkable recreation of Columbia University's Morningside Heights campus and the Manhattan blocks around it, running on a renderer and engine written from scratch in C++17.

Everything is placed from survey data: building shells and heights, street edges, trees, hydrants, bus stops and shop names come from public datasets. The campus buildings are then rebuilt in detail over those shells from photographs and a 2021 walking-tour video.

Work that is free to take, for people and their agents: [docs/PACKAGES.md](PACKAGES.md); smaller things: [docs/BACKLOG.md](BACKLOG.md).

## Build and run

You need CMake 3.16 or newer, a C++17 compiler and a GPU with OpenGL 4.1. GLFW is used if installed and downloaded otherwise.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j 8
```

```bash
./build/morningside
```

Keep the number behind `-j` (the number of cores is a good choice): without it `make` starts all 270 files at once, which takes about 40 GB of memory and makes the build many times slower. "100%" then only means that the last file has been started.

Add `--fullscreen` or `--size 2560 1440` as needed.

Up to about 1920 by 1200 every pixel is drawn. On larger pictures, such as a Retina display, about 2.7 million pixels are drawn in each frame, every time at slightly different places, and `shaders/taa.frag` puts the picture together at full size from the last frames. `--scale 1` draws every pixel, `--scale 0.6` fewer; + and - change it while walking, and the line at the top left (H) shows it.

### The start

The first start builds the world, compresses the textures and has the graphics driver make its programs, which takes from half a minute to two minutes; the window meanwhile shows a picture and says what is being done, and Esc closes it. What was built is then kept in `assets/cache` (or in the folder that `MORNINGSIDE_CACHE` names), next to the textures, in files `*.world` of about 1.2 GB together, which every later start reads in a few seconds. They go by a name made from the program, the path, size and dates of every file in `assets` and `shaders`, and every variable of the environment that the program knows, so after any change the world is built anew and the old files go. A file that is damaged or cut short is noticed and made anew. So there is never more than one kept world. Nothing is kept if less than 5 GB of the disk is free. The folder may be deleted at any time.

`--start-times` prints how long each step of the start took. Below that it lists every program of the graphics card that was made, with its time. After a change of the shaders these are the longest part of a start: the ones that the first picture needs are made on a second thread beside the building of the world, the others (one for each class of materials) while one already walks. `WARMERS=3` makes them on three threads at once; that has been tried on Linux only and is therefore not the rule. `NOLATER=1` makes all of them before the first picture. What placed things and the still world are made of stands in `src/kind_materials.inc`, so that their programs leave out the rest; a start says so if that list no longer holds. `--fresh`, or `KEEPWORLD=0` in the environment, builds the world without reading or writing these files. Only the window in which one walks reads and writes them; `--shots`, `--film`, `--walk`, `--listen` and `--bench` do so with `--kept` or `KEEPWORLD=1`. `src/kept.h` tells what new code has to observe, and `python3 tools/check_kept.py` (Linux) looks for variables that were forgotten. `--keep-check` starts the program once with a world built anew and once with the kept one, in a folder of its own, looks at the views of `tests/keepcheck.txt` and listens at the places of `tests/keepcheck_heard.txt`, and compares everything the world consists of, everything that goes to the graphics card, the pictures and the sound; it names the first list that differs and ends with 1 (2: it could not compare). Something new in the world that only some season, hour or weather shows needs a view there.

### Kinds of device
`src/quality.cpp` holds three tiers: 0 for telephones and weak laptops, 1 for ordinary computers and tablets, 2 for a strong graphics card (the only one natively, and the picture that all measurements and tests refer to). A tier sets how many pixels are drawn and shown, size and rate of the shadow maps, how far finer models, grass and ground cover reach, and which passes run; the shaders are compiled with `TIER` and leave out relief, cut corners and most looks into maps on the small ones. `morningside --tier 0` shows any of them on any computer, a line `tier 0` in a list of `--shots` switches between pictures, `--city -1` builds the ground without buildings for quick trials. In a browser `src/hold.cpp` holds 60 pictures a second by itself: first with fewer pixels, then with less detail, at last with an even 30. A device that has time to spare gets more than its tier: first the full pixels of the screen, then the reach of the next tier. `morningside --holdtest` tries it against made-up devices. `tools/check_shaders.py -v` counts for every program and tier what WebGL 2 promises to telephones (16 textures, 15 values handed from corners to pixels and so on) and fails when one asks for more.

### Browsers on Windows
Edge, Chrome and Firefox on Windows draw WebGL through ANGLE and Direct3D 11, and every program goes through Microsoft's compiler FXC. Its time grows much faster than the length of a program: on one core of our server the program that knew every material of the near still world took eleven minutes. ANGLE also has every program made for its first target only; if it then draws into three, it is made once more at that first picture, in the one thread that does all graphics of the browser, and Chromium ends that process when it stands still for too long (some 15 to 30 seconds, by version and processor). So where the name of the graphics card says Direct3D, or the browser runs on Windows and does not say what draws (`gCan.shares`), the still world is drawn by 18 programs and placed things by 8, each with its share of the materials (`src/matclass.cpp`, `src/shares.cpp`, `SHARE` in `gbuffer.frag`), clear glass by 5 (`PANES` in `glass.frag`), and what draws surfaces writes one target of four whole numbers, which `unpack.frag` lays out as the three pictures. The picture is the same but for the rounding of the third. `SHARES=1 ES=1` with `--cooked` draws it so natively. While somebody still stands at the door the programs go on being compiled (`web_ahead`).

The Chromium of the tests lacks some of what every browser with a real graphics card has: `KHR_parallel_shader_compile`, `EXT_disjoint_timer_query_webgl2`, `WEBGL_provoking_vertex`. Whatever the engine does with one of them no test sees unless it is pretended, as `web/test/live.mjs` does with the first.

`tools/d3d/run.sh` gives the programs to that very compiler, under Wine, and says what is refused, how long each takes and whether anything is made once more when it is first drawn with. It is worth a run after any larger change of the shaders. What FXC refuses is no error in the page: ANGLE calls the program linked, and nothing is drawn with it. One such trap: `sign()` gives a whole number there, so `vec3(-sign(x), 0, 0)` has to be written `vec3(-sign(x), 0., 0.)`. Inside loops with `break`, `texture()` looks into the finest level and `dFdx()` is 0: take gradients before the loop.

### Speed test

```bash
./build/morningside --bench
```

opens the window as usual, visits twelve places by itself for about three minutes, prints a table and writes it to `bench.txt`: frame time, CPU time, GPU time and triangles of every pass, the same with every pixel drawn (or, where that is the rule, with half of them), and the frame with single passes left out. Leave the window in front while it runs, plug a laptop in and switch its low power mode off; Esc stops early. The table is short enough to paste into a message. `--size` and `--scale` work here too.

```bash
EARLY=0 ./build/morningside --bench
```

runs the same without the step that draws the depth of nearby buildings first. That step pays on the graphics card it was measured on; on one that works in tiles, such as Apple's, compare both.

## Controls

| Key | Action |
| --- | --- |
| W A S D, mouse | Walk and look (click the window to capture the mouse) |
| Esc | Pause: menu with day and weather, graphics, sound, controls; Esc again goes back. What is changed there is kept for the next start |
| M | Day of the year, hour, weather and wind on a sheet beside the running picture; mouse or arrow keys |
| Shift | Jog (3 m/s; plain walking is 1.4 m/s, 1.7 after some seconds); press it twice and hold to sprint (5.8 m/s) |
| Left Alt | Stroll |
| Space | Jump; with W before an edge of up to 1.3 m, climb onto it, or over a fence or a wall of that height |
| E | Sit down on the bench or chair in front of you; again, or walk off, to get up (pad: X) |
| X, or hold left Ctrl | Crouch (Ctrl not in a browser, where Ctrl and W close the page) |
| Z | A gear faster, to cross the map: W jogs, Shift sprints, Shift twice does 12 m/s |
| C, mouse wheel | The wheel moves the camera from behind the shoulder nearer, through to the walker's eyes, and away again; C does the same in steps: far, near, first person. Who stands stays as they are while the camera goes round them |
| O | Clothes of the walker: by season, summer, autumn, winter |
| B, K | The walker's body on and off, their backpack on and off |
| Gamepad | Left stick walks, right stick looks, A jumps, B crouches, right trigger jogs, left stick pressed sprints, Y changes the camera |
| Tab (in the browser Y) | Jump between places: College Walk, Low steps, Alma Mater, Butler, the chapel, Broadway and so on |
| 1 to 6 | Overcast December, golden hour in November, clear midday in September, dusk with lamps lit, June afternoon, blue hour after the overcast |
| F, then E and Q | Fly, up and down |
| T | Put on or take off the winter covers: film and burlap round the hedges and shrubs (off at the start) |
| + and - | Render scale: how many of the pixels are drawn in each frame |
| [ and ], hold | Move the clock back and forward, about an hour a second; with Shift the date. A bar at the foot of the picture shows the hour, the sun's day and the place in the year |
| V | Next weather: clear, high veils, fair clouds, broken clouds, overcast, after rain, mist, fog, light rain, heavy rain, thunderstorm, light snow, heavy snow, sunshine on lying snow |
| N | Sound off and on |
| , and . | Exposure |
| J | HDR: highlights brighter than white, on Macs whose screen can show them ([docs/HDR.md](HDR.md)); off at the start. `--hdr-info` prints what the screen offers |
| R, H | Toggle screen-space reflections, toggle help |

## Sound

What is heard depends on place, hour, date and weather like what is seen (`src/sound_world.cpp`): the avenues, more or less behind buildings, the 1 train under Broadway and on its steel over 125th Street, sirens, aeroplanes, roof plant, fountains while they run, birds by season and hour from trees that stand there, cicadas and crickets in late summer, wind in leaves or bare twigs, rain, thunder after its lightning, the hour from Riverside Church, and the walker's own steps by the surface underfoot. Distance dulls, and the place answers: 28 rays against the collision mesh, all of them renewed four times a second, tell how far the walls are, how much sky is open and what soaks sound up, and from that come the first echoes, the length of the tail and its strength, so that a step sounds different on the lawn, between two halls and on a stair. The avenues are heard through the gaps: thirteen lines of sight to each street say how much of it is to be seen from here and where, the rest comes weak and dark over the roofs.
Rain is heard by what it falls on (stone, grass, awnings, passing umbrellas); when it stops the pipes run on for a few minutes and the trees drip for about one. Now and then a train passes under a grating of Broadway, a door falls shut, ropes knock against the flagpoles, coolers in the courts switch on and off in summer, and the chapel strikes the hour after Riverside Church. The page "Sound" of the pause menu has a slider each for everything, footsteps, birds and insects, city and weather.
The walker weighs what people weigh and wears sneakers: a step is one soft touch that runs into the roll of the sole, cooked for 18 grounds and for walking, running, stairs up and stairs down (`tools/cook_steps.py`; `SHOE=B` or `C` in front of `tools/cook_sound.py` gives a flat casual shoe or whole recorded steps, `tests/feel.txt` plays all grounds). Cars, buses and their doors are those one sees.
Levels are kept as decibels a meter would show. The mixer (`src/sound_mixer.cpp`) runs on the sound card's thread and takes about 1.5 % of one core; without a sound card the walk is silent, `--silent` leaves the sound out. Recordings are public domain (CC0), cut by `tools/cook_sound.py`; `assets/sound/SOURCES.md` names each. To check without a loudspeaker,

```bash
./build/morningside --listen tests/listen.txt walk.wav
```

writes a scripted walk to a file, and beside it a list of what was to be heard, when, how loud and where.

### How it walks

`src/player.cpp` moves the walker in steps of 1/120 s, whatever the frame rate, and shows the state between the last two. A person of 1.75 m: walking 1.4 m/s, slower uphill and on stairs, a jump of 0.45 m under 9.81 m/s2. The eye follows the mean height of the ground over a pace, so a flight of steps feels like a ramp, and on stairs a foot comes down on every tread. `--walk FILE` walks scripted ways, then tries paces, jumps, stairs, fences and frame rates on a floor of its own (`src/movetest.cpp`); `--robot CSV` looks for places one gets into and not out of; `--film SCRIPT DIR` takes a scripted walk frame by frame.

"Camera feel" in the menu (`src/camfeel.cpp`): Direct is the default, the picture goes with the mouse at once. Smooth lets it follow about a tenth of a second behind. Body camera is a small wide-angle camera worn on the body: it hangs back a few degrees, swings a little too far, leans into turns, and feels every heel. The walker always goes where the mouse points.

Zoom (hold G or the right mouse button, wheel for nearer or back) narrows the angle of view in `update()`; the levels of detail follow the angle, the mouse turns more slowly to match. Fine wear that a shader fades out by distance alone still fades as if one stood where one stands.

Flags (`src/flags.cpp`, key P) write `flags/flags-DATE-TIME.zip`, one for each run: a JPEG of each view without the letters over it, and `flags.txt`, which is a list for `--shots` with the notes as comments. `unzip` it and render the same views with `./build/morningside --shots flags.txt OUT`.

## Renderer

- Deferred physically based shading (GGX with energy-aware environment response) in linear light, with scanned albedo, normal, roughness and height maps.
- Displacement: each masonry and paving material has a height map that is ray-marched per pixel (parallax occlusion mapping) with self-shadowing and height-based occlusion. Mortar joints, paver gaps and bark have real parallax; silhouettes stay on the base mesh, except on tree trunks, where the near mesh carries the plates, burls, collars and roots itself.
- Lawns of single blades (`src/grass.cpp`, `shaders/grass.vert`): half-metre patches of up to 7,500 blades, each a bent strip built in the vertex shader. With distance fewer and wider blades are drawn, ranked so that none pops in or out, and beyond about 30 m the turf's surface alone goes on; `shaders/lawn.glsl` decides colour, straw and wear for both. The turf is lit as a layer of leaves: light falls off with depth between the blades, sunlit turf seen along the sun's rays is brighter than against them, blades lit from behind glow yellow-green, and clumps from the width of a hand upward differ in height, colour and straw as they do in the film. `GRASS=0` leaves the blades out, to compare the two.
- Sun shadows from four cascades with variable penumbra plus screen-space contact shadows; ground-truth ambient occlusion; screen-space reflections.
- The overcast sky of the walk (`src/sky.cpp`): a broken deck of stratocumulus fitted to the video and a thin veil, marched through procedural density offline into a 4096 x 1024 panorama.
- Rain, snow, fog and thunder (`src/fall.cpp` says what falls and how it changes, `src/falling.cpp` draws it; nothing of it runs in dry weather). A map of depth looking the way the rain falls (`shaders/rainmap.glsl`) keeps dry what lies under a roof. One pass between geometry and light (`shaders/soak.frag`) darkens what is porous, lays a film of water on what is level, fills the hollows, sets rings on the puddles, wets the foot of the walls and lays snow on what faces up. Deep snow on lawns and beds has a skin of its own with banks along the walks (`shaders/lying.vert`); walks and steps are shovelled bare once it has stopped, as in the film of February 2021. Drops, flakes and splashes are worked out from their number, without lists (`shaders/fall.vert`), and are lit by the sky and the lamps. Lamps have halos in fog and rain, and a thunderstorm has strokes that light the campus, never more than two flashes a second (Graphics, Lightning flashes, turns them off). Shot lists take `at:MMDD-HHMM:` with clear, veil, fair, broken, overcast, wet, mist, fog, rain, pour, storm, flurry, snow or white.
- Any day and hour (`src/moment.h`, `src/daylight.cpp`): the sun by the almanac, its light through a table of the air, and a sky drawn while the program runs (`shaders/air.frag`, `shaders/clouds.frag`): clear air with multiple scattering, high veils and two layers of cloud marched through noise. While the clock moves the panorama is drawn small every frame; once it stands, the full one is made in 128 tiles, four times over with different dither, eight tiles a frame (`Daylight::step`), in a picture that nobody sees; when it is whole it comes up over the small one within 24 frames, and then nothing more is drawn. The state of the sky is held from the first tile to the last, so tiles never show. With the hour that all share online (`slowly`) the old full sky stays until the next is whole, at two tiles a frame (four where it is 4096 wide), and what changes meanwhile waits; so the small steps of one to three minutes can stay as they are: each costs some 280 frames a 64th of the sky. The light (`Daylight::step`: sun, lamps, exposure, the sky's light, what walls throw back) waits for the new sky and then passes over together with it within about a second; before, it went ahead by one step in a single picture, by 4 of 255 levels when a step at dusk was long. Until 26 December one pixel in sixteen of the whole panorama was drawn in every frame, scattered; a card works in groups of neighbours and does nearly all of the work for that. `SKYTEST=1` with `--shots` measures it (panorama 2048 x 512, software drawing on four cores):

| after a change | pixels a frame | in all | noon, small clouds | overcast | largest change of the sky from one frame to the next, noon |
|---|---|---|---|---|---|
| before | 1 049 000 | 67.4 million | 20 s | 115 s | 11.5 % |
| now, hour chosen by hand | 66 000 | 4.5 million | 3.8 s | 19 s | |
| now, shared clock | 16 000 | 4.2 million | 4.9 s | 23 s | 0.46 % |

The finished panorama is the same to the last bit as one drawn at once. The second picture takes 8 MB on the card at 2048, 32 MB at 4096.

For stills, `--shots` takes `at:MMDD-HHMM:weather` where the name of a light stands, for example `at:0925-1856:veil` (weather: clear, veil, fair, broken, overcast, wet).
- Bounce light from two baked volumes of light probes, path-traced on the CPU by the same program (`--bake`). For the free clock it is baked in parts, 21 places of the sun, the sky and the lamps (`--bake basis`), and added up on the graphics card for the moment that is shown (`src/bounce.cpp`): sunlit brick reddens the shade beside it at any hour. Probes two metres apart would tell the wall behind a colonnade how light it is outside, so they are then corrected (`fitSky` and `fitBounce` in `src/bake.cpp`): the light is also traced at about a million spots on walls, ceilings, columns and ground, and the probes are changed until reading them gives each spot its due, no probe by much more or less than the ones beside it (else single ones go to nought and show as black diamonds on open walls). `NOFIT=1` leaves that out, to compare. `NOOPEN=1` leaves out the sky openness of the ground, needed again only when the ground changed.
- Brick paving laid brick by brick (`src/paving.cpp`, `shaders/paving.glsl`): the shader works out which brick of the bond a point belongs to and fetches it from a random brick of one scanned sheet, so herringbone, running bond and kerb courses share a texture and never repeat. A half-metre map holds the direction of each walk and its nearest edges.
- Windows: rooms behind the glass by interior mapping; what the panes mirror comes from a height and colour map of the whole site (`src/mirror.cpp`, `shaders/mirror.frag`), so a window shows the building and trees across the way, and the sky between them.
- Occlusion culling in software (`src/occlude.cpp`), levels of detail and instancing for everything that repeats.
- Temporal anti-aliasing, then a camera fitted to the film of the walk (below).

### The camera

`shaders/post.frag` turns light into the picture; its numbers live in `kPresets`, `struct Lens` and `glareWeights` in `src/render.cpp`. They come from `tools/light_fit.py`, which compares distributions of colour (by hour, distance and material) in about 90 frames of the film with the same views rendered.

| | overcast | evening | any other hour |
|---|---|---|---|
| exposure, stops | -.55 | -.68 | -.59 by day, -.81 with a low sun, -.45 at night |
| white balance R G B | .96 1 1.16 | .945 1 1.24 | takes out 100 % of the light's colour under a high sun, 27 % at 8 degrees |
| slope, half point | 1.02, 1.45 | 1.02, 1.45 | 1.23, 1.89 |
| saturation | .82 | .82 | 1.10 |
| colour taken back in the darks | 0 | 0 | half, none from 5 degrees below the horizon |
| shoulder | 3.5e-4 | 3.5e-4 | 0 |
| vignette | .45 | .45 | .15 |
| bright blues fade to white by | .35 | .35 | 0 |
| broad contrasts kept, bright and dark side | 1 | 1 | .77, .74 under a high sun, .80, .73 under a low one |
| things in the shade of a sunny day: stops darker, colour lost | 0 | 0 | .16, .56 |

- The last column is a second camera, a telephone of 2026, fitted to 16 dated photographs of the campus between July and November with one set of numbers. It evens out broad contrasts the way such a telephone does (`shaders/eye.frag`: a guided filter on the logarithm of the light, so that edges keep no halo), takes about a third of the sky's blue out of the shade and draws the clear sky deeper. Under a closed deck it gives way to the film's camera.
- The shade of a sunny day is held near the film of September (25 patches of shade in 12 views: 4 L* too light and brick twice as red before, 1 L* too dark and 1 a* too red after; sunlit ground and walls within 1 L*). The light itself was not the reason: on paving and walls it lies within about a fifth of traced paths. The camera opened the shade up. What counts as shade is measured by the light that comes from a thing itself against the sun's (`uShade` in `shaders/camera.glsl`), so it fades out by itself with the sun, behind clouds and in the evening. `SHADELOOK=lower,upper,stops,colour` tries other numbers, `SHADELOOK=0,0,0,0` switches it off.
- Curve per channel, in AgX's gamut: with y = (x / .18)^slope, the output is y (1 + shoulder y^3) / (y + half point). The film's curve is the same at every hour; it shows no sunshine.
- Exposure follows the logarithmic mean of the picture, weighted to the centre. Into brighter light it goes in about .45 s, into darker in .75 s, as in the film of September. The evening's white balance comes in over the first third of its way.
- Glare: 7 % of the light in a halo of 0.4 % of the picture's height, 1.6 % in one of 1.6 % and 0.3 % in one of 6 %. More of a wide halo looks like fog, because it lays the sky over everything.
- Haze is .00015 per metre in the overcast; the film asks for no more. Sharpening .04, grain .012.
- `LENS=slope,half,shoulder,saturation,vignette,sharpening,fade,bright,dark,darks` and `GLARE=a,b,c` in the environment try other numbers without a build.

### People

`src/person.*` draws the walker (and whoever else is put into `Renderer::people`): one skeleton of 44 bones, at most four a vertex, matrices of this frame and the last in one float texture, three meshes by distance, drawn into the G-buffer and into the three near shadow maps. Gaits from motion capture are blended by speed with their strides in step. Each shoe stays where it touches the ground until it lifts: legs are solved to the ground under them, on slopes and stairs too, and the hips give way. Bag and hair hang on springs. In first person one sees one's own body without the head, and its shadow with it.

The body is built by `tools/person`: `base.py` (mesh), `garments.py` (sews and drapes clothes), `tailor.py`, `shoe.py`, `extras.py`, `skin.py` (three ranges and pictures of each part), `motion.py` (clips) and `assemble.py` (writes `assets/person`). For a strip of pictures of a movement put a line `act name preset x y yaw keys from step pictures side distance height fov` into a list of `--shots`, e.g. `act walk overcast 0 -100 0 W@0-9 3 .0833 12 90 3.4 1 40`; it also prints how far the soles slid.

**Others on campus** (menu, Graphics, "People": off, few, as filmed; off at the start; read in beside the game when first switched on, which `tools/try_people.py OUTDIR` tries with real key presses; always off in `--walk` and `--bench` unless `--people` is given, and in `--shots` unless the list has a line `people few` or `people filmed`). `src/people.cpp` moves up to about 420 of them between doors, subway stairs, benches and the steps of Low, as many as the hour, the day of the week, the season and the weather bring out; how many are in a view was counted in the film of October 2023. Most of them keep within a hundred metres or so of whoever looks (`People::passes`), so that fewer are needed for the same view; nearly half go alone, the others in twos, threes and fours. They walk on a map of half-metre squares (`src/nav.cpp`, made again with `--nav assets/world/nav.bin` when the ground or anything standing on it changes), wait for the walk signal and for cars, and go round each other and the walker. `--crowd OUT.ppm` lets them walk four minutes and counts what goes wrong.

Seven invented bodies (`tools/person/cast.json`) come out of the same mesh as the walker, whose clothes `warp.py` moves onto them; `things.py` makes what they carry, push or pull (telephones, cups, umbrellas, bicycles, suitcases, towels), `more.py` skirts, shorts, tights, coat tails, sleeveless tops, tote bags and caps, `crowd_clips.py` how they sit, lie, wait and talk, `assemble_cast.py` puts it all into `assets/person/cast.bin`. Their shirts, sweatshirts, quilted jackets and trousers are cuts of their own, wider than those of the walker (`boxy`, `crew`, `down`, `wide`); `wear.py` paints several kinds of each (plain, printed, striped; hoodie, denim jacket, plaid, zip) for the same mesh, and `TopStyle` in `src/person.h` numbers them. `tools/person/make.sh WORK` makes these clothes again, from the sewing to the file. Who is who and what they wear on a day comes from `src/wardrobe.cpp`, with the shares of colours counted in the same film. In a list for `--shots`: `people few|filmed|off`, `person X Y YAW CLIP[+arm_phone|arm_cup|arm_umbrella|arm_bike|arm_case] PHASE autumn3` (the third of the cast; `autumn:17` is number 17 of the crowd as they dress in autumn), `cost all` (what the crowd of the last picture costs).

**Others over the internet** ([docs/ONLINE.md](ONLINE.md)) come through `src/online.cpp`: players, shown 0.12 to 0.35 s behind the server's clock so that their way between two messages is known, the nearest eight with the walker's own gait; those who have logged out, whose walks `src/stroll.cpp` works out from their number and the clock alone; name tags; and what the page wants of the walker. `ONLINETEST=1 ./build/morningside` checks without a window that every browser sees the same wanderers in the same places, that nobody jumps or runs, how far a player is shown from their true way on good and bad lines, and how the soles of all eight bodies, small and tall, stay on the ground. In a list for `--shots` (`tests/online.txt`) or a script for `--film`: `online act ID X Y YAW KEYS {look}` is somebody online who walks by a script, `online away ID X Y YAW SECONDS {look}` somebody who left so long ago, `online crowd N` many of these, `online own {look}` the walker.

**Players and their faces** ([docs/ONLINE.md](ONLINE.md)): `src/look.cpp` turns the JSON of a look into a `PersonDraw`. A face of one's own is a slot of `Renderer::setFace` (`src/faces.cpp`): a picture of 512 x 512 over a window of the head's picture, blended in by `person.frag` (brows and lashes are in it, and those of the body are not drawn), and a map of 48 x 48 displacements that `person.vert` adds to the head as it was modelled, with the turn of its normals; nobody pays for it until the first face arrives. In a list of `--shots`, `look {"body":1,...}` and `face FILE` dress the last person named. `smile .6` lets that person smile for the picture (only the map of displacements is used, the head keeps its own picture), `person X Y YAW wait+look-12 ...` turns the head.
Skin, eyes and light on people: `person.frag` adds blood under thin skin, keeps every skin within the hues that skin has and gives light skin back the colour that the camera's curve takes; `web/portrait.js` holds the same lines, so that a face looks alike on the page and on the campus. The eyes are painted by `tools/person/eyes.py` (white, iris, cornea, how far lids and brow let light in) and mirror a window of sky (`who == 6` in `light.frag`). `lum.frag` leaves people out when it measures the light, except a face that is more than a stop too bright or three stops too dark. Under the jaw the sky is hidden by a formula (`person.frag`, the same in `web/portrait.js`), because the openness in the mesh counts only what is near and the depth buffer sees a head from in front. `tools/person/even.py` takes the wandering between green and red out of the pictures of the heads, and `loadPeople()` moves the pictures of the eyes on their balls until everybody looks straight ahead (`GAZE`, the same in `tools/person/bodies.py`): order `even.py`, then `eyes.py`, then `web_bodies.py`. The portraits of the start page: `--shots tests/portraits.txt DIR --size 960 1200 --frames 36` and `tools/portraits.py DIR`, which puts the background out of focus. To try any of it, `--city -2` builds Low and its plaza alone in a few seconds and 1.5 GB, `-3` with a wall whose shade falls on them, `-4` with leaves on top of that wall; `reload` in a list of `--shots -` takes changed shaders.
The browser makes such a face from a photograph on the player's own device (`web/avatar.js`): MediaPipe finds 478 points, `web/faces.json` says where the same points lie on each of our heads (`tools/person/landmarks.py` drew the heads and let the same program look at them), the photograph is laid onto the head point by point. As little as possible is done to it: of the light three quarters of what follows the way the skin looks (nine harmonics) goes, of what is left between the two halves most, of the shine some; what is hidden is taken from the other half or from the body's own skin, which takes on the tone of the photograph where they meet. What the engine adds to every skin (red lips, blood in the cheeks) is taken out beforehand (`drawn`, `undrawn`: they follow `person.frag`). A skin of `skin` is seen in that colour by overcast light, measured in the engine, so the photograph's own colour is what is asked for; very bright pictures are held back, dim ones lifted a little by the white of the eyes. The shape: what lies between the two sets of points moves the head, then the page draws it, looks at it with the same finder and moves on what still lies apart, three times (`ROUNDS`). The lids are laid round the iris as in the picture and rest on the balls of the eyes; the hollow of the mouth is static, and no skin goes into it; whoever smiles has teeth drawn on the closed lips, the seam between them as the line of the bite. Hair (`hairOf`, `hairFor`): how far it reaches out beside the eyes, the mouth and below the chin, how high it stands, whether it hangs over the forehead and whether its strands all lie one way choose one of the fourteen kinds. Glasses are known by the line over the bridge of the nose, taken out of the picture, and the rims that lie best on what was there are put on (`specsOf`). `web/portrait.js` draws the player on the page from `web/bodies` (`tools/person/web_bodies.py`).
**Hair and glasses of players** (`src/ownhair.h`, included by `person.cpp`; `web/portrait.js` has the same): every head of hair goes on every head. All heads are one mesh moved into eight shapes, corners with the same place in the picture belong together, and a scale and a shift along each axis, found from the scalp, lay the hair of one on another. Nothing is doubled for it: whoever wears it has a second row of matrices in the texture of bones (`WIGS`, 64 of them), and the hair of the other body is drawn with that row; the glasses hang on the bone of an eye there, which no hair uses. Shorter and fringed kinds are cut out of the long ones when the engine starts. The pictures of the hair are from nearly black (curls) to nearly white (a tail): their brightness and colour are divided out (`hairTint`), so that `hairC` is what is seen.

### Birds and squirrels

Starling, house sparrow, rock pigeon (six kinds of plumage), American crow, cardinal, blue jay, mockingbird and common yellowthroat (menu, Graphics, "Birds and squirrels": on at the start; `NOBIRDS=1` in the environment leaves them out altogether). `src/birds.cpp` decides who is about: every square of 50 m has its own groups by what stands and lies there (lawn, paving, trees, shrubs, benches, bins), by season (yellowthroats from the end of April to October only), hour and weather. Where people sit, walk and eat (`HAUNTS`: College Walk, Low Plaza, the sundial, South Lawn, the tables) flocks of pigeons, sparrows and starlings belong to the place and come back to it after a fright; pigeons often wheel round over it before they land. They feed on the ground, walk or hop with their feet planted, perch on limbs, in shrubs and on the edges of roofs, walk away from somebody who comes near and fly when that does not help (pigeons step out of the way sideways, then one flutters a few metres on, and only a second fright lifts them all: they go up together, wheel and come down elsewhere; sparrows go up to tables and chairs for crumbs; the starlings of South Lawn walk over it as one flock); flights are curves that were tried against the walls first. `src/birdbody.cpp` poses and draws them: 23 joints, four meshes by distance, one draw a shape and distance. Neck of the pigeon, starling and crow change colour with the angle (`shaders/bird.frag`).

A red-tailed hawk circles over campus, the cathedral or one of the parks now and then on a dry day that is not too windy, and gulls fly over the Hudson all day (`src/soar.cpp`, `shaders/soar.vert`, `.frag`). They never come near, so they are light models whose corners carry the colours. Which ten minutes of the day the hawk comes, and where to, follows from the date alone; `birds list` prints them. `birds sky FORM x y height yaw bank beat` hangs one up to look at (0 hawk, 1 gull, 2 young gull, -1 takes them away; the list needs a `birds on` somewhere). The hawk's shadow slips over the ground when it falls near the viewer; gulls cast none.

Banners, umbrellas and awnings stir with the same wind (`src/area_cloth.cpp`, `stirred` in `gbuffer.vert`): each corner of the cloth is told how loose it is, nothing at rods, ribs and ropes, most between them. A cloth that shall move is a model of its own whose lettering is polygons, not print, and gets a line there.

Leaves come down one by one from September to the beginning of December (`src/aloft.cpp`, `shaders/aloft.vert`, `.frag`): as many as the calendar takes from the trees within 46 m from one day to the next, few in still air, many in gusts and in the morning. Each swings, tumbles or spirals in the wind of the weather, lands on what is there, looks like the litter it joins (`shaders/leafshape.glsl` is the outline of both) and may be picked up again by a gust. In lists of `--shots` they come with "birds on"; "birds leaves" hangs sixty of them in a ring round the eye; `NOLEAVES=1` leaves them out, `BIRDLIST=2` prints where they are.

Bees and butterflies are at the flower beds from May to September, between eight in the morning and six, when it is dry and not too windy (`Beds` in `src/aloft.cpp`): only on flowers that are open that day within 6.5 m of the eye, as many as the kinds of flower there are worth to them, at most seven and three. Bumblebee, honey bee and carpenter bee go from flower to flower; cabbage white, monarch (from July), tiger swallowtail (to September), red admiral and painted lady wander, settle and leave when somebody comes close. The wings are drawn by `tools/birds/wings.py`. The switch "Birds and squirrels" turns them off; the lines `birds insects` and `birds leaves` in a list of views put them round the eye to look at.

Eastern grey squirrels, two of the fifteen black (`src/squirrels.cpp`; same switch): each has a tree beside a lawn. They hop about on the grass, sit up with an acorn, stand up when somebody comes near, and at 4 m bound to the trunk, up it and round to the far side; later they come down again head first, with the hind feet turned back. They creep over the very triangles of bark that are drawn. Fewer are about at noon, in rain and in winter, none at night. In a list of pictures: `bird squirrel grey|black x y yaw stand|forage|sit|alert|cling|rest|go [t]`.

The bodies are made from numbers by `tools/birds` (`python3 tools/birds/cook.py cook`): `species.py` outlines and sizes, `plumage.py` which colour lies where, `paint.py` feather after feather, `build.py` meshes. In lists for `--shots` there are none, unless a line asks for them: `birds on`, `birds off`; `birds eye x y height` makes those round that place live on from picture to picture, `birds wait SECONDS`, `birds walker x y vx vy` (somebody walks there), `birds chase SPEED` (and goes after the pigeons), a `clip N` films them as they live on, `birds list`, `birds cost` (what animals, leaves and insects take of the graphics card, by a clock round their own passes, and of the processor a step); `bird KIND PLUMAGE x y yaw POSE[@height] [t]` puts a single one there, e.g. `bird pigeon blue 6 -92 0 walk .3`.

### Dogs
Those of the walking people who have a dog (`Folk::beside` 4, `src/people.cpp`: most of them in Riverside and Morningside Park, a few in the streets, fewer in rain and at night) lead a Labrador, a German shepherd, a small terrier or a mix of poodle and retriever; breed, coat, size, collar and lead follow from the person's number. They belong to the switch "People" (`NODOGS=1` in the environment leaves them out).

`src/dogs.cpp` is what they do: walk at the right hand, a little ahead or behind, turn aside to sniff every 25 to 60 seconds, while the owner waits (`Folk::rest`) or draws them on, trot after them, sit down when the owner stands, look at somebody who comes near. Feet are put on the ground and stay there until they are lifted: walking left hind, left fore, right hind, right fore, trotting in diagonal pairs; the stride follows from speed and height of the hip, so a terrier trots beside a person where a shepherd walks. The lead is as long as it is: it hangs in a bow, lies on the ground or is drawn tight.

`src/dogbody.cpp` bends the legs between hip, shoulder and foot and draws: 32 joints, four meshes by distance. The coat has no pictures. The skin is drawn 3 to 10 times over, each time a little further out along the hair, and only where a hair of a noise in space goes through (`shaders/dog.vert`, `.frag`); from 40 m on once. `tools/dogs` makes the bodies from numbers: `breeds.py` proportions, length of the hair and where the coat is light or dark, `shape.py` melts cones and ellipsoids into one skin, `cook.py` writes `assets/dogs/dogs.bin` (three minutes; needs Blender to thin the meshes), `see.py` shows them without the engine (`FUR=1`).

In lists for `--shots`: `dog BREED COAT x y yaw POSE [seconds]` puts one there, e.g. `dog labrador black 0 -110 0 walk .3`; breeds labrador, shepherd, terrier, doodle; poses walk, trot, stand, sit, sniff, nosing, with a + on a lead; it lives on through a `clip`. `dog off` takes them away; after `dog soon` those with an owner stop to sniff within seconds. `birds cost` counts them too. With `BIRDLIST=1` in the environment the dogs of a picture are listed.

## World

- `src/b_<name>.cpp`: one file per building (Low, Butler, St Paul's Chapel, Kent, Philosophy, Hamilton, Pupin, Barnard Hall and so on), each fitted to the walking-tour video, lidar and photographs. `src/campus.h` explains how a file takes over a building from the generic model.
- `src/in_<name>.cpp`: buildings one can enter, written with a kit of rooms, orders, furniture and lamps (`src/inside_kit.h`); their light is traced beforehand (`--insidelight NAME`) and lies with their meshes in `assets/inside`, which is read when one comes near. Doors open by themselves. [docs/INTERIORS.md](INTERIORS.md) tells how to write one.
- `src/area_*.cpp` and `tools/campus_layout.py`: the grounds, that is levels, paving, steps, lawns, walls, planting.
- `src/campus.cpp`: the campus buildings that have no file of their own yet.
- `src/street.cpp`: the neighbouring blocks with real openings, cornices and storefronts, Riverside Church, Grant's Tomb.
- `src/props.cpp`: lamps, benches, statues, gates, chains, street furniture, parked cars, roof plant.
- `src/aircon.cpp`, `shaders/aircon.glsl`: about 7,000 air conditioners. The other files only say in which window one hangs; here each finds that window, sits down between its jambs under a raised sash, and gets a make that fits, an age and its own dirt: five invented makes from 42 x 31 to 66 x 44 cm (the front of the large one measured from brick courses in the film of October 2023; the scoop with four vanes and the split case only seen there; the other sizes after the usual ones of the trade, all depths guessed), grilles of units in sleeves in the one house where the drone film shows them, split cases and roof machines. Fins, wires, expanded metal, slots, screws, rust and soot are worked out in the shader and turn into their mean tone once they are thinner than a pixel. `airMarks()` lays wash and rust on the wall below. `AIRCON=1` lists them all, `AIRCON=0` leaves the plain ones of before, to compare.
- `src/trees.cpp`: procedural trees by species with bare winter and leafed summer crowns.
- `tools/blender/`: scripts that model the sculpture, column capitals, lettering, street furniture and vehicles in Blender and export them to `assets/models`.

## In the browser

A browser does not build the world: that takes a minute and gigabytes. `./build/morningside --cook DIR 012` builds it once and writes down what is left when all is done (`src/cook.cpp`): meshes, copies, the maps the shaders read, what one bumps into, the ways of the cars. `DIR0` is for telephones, `DIR1` for ordinary computers, `DIR2` for strong ones. `./build/morningside --cooked DIR1` starts from it in a window, to see just what a browser would show; `DIR3`, tier 3, is the world as it is, and the other tiers can be cooked again from it without building anew (`--cooked DIR3 --cook DIR 012`).

What a tier leaves out nobody can see there: a surface, the edge of a colour or a picture on it may lie elsewhere by half a pixel of that tier, seen from the nearest place where one can stand, and something thin never loses its thickness. The numbers stand in `kLean`. The rest is spared by bringing things when they are wanted (`src/nearby.cpp`): what stands round the gate first, the rest while one is walking already, squares of 64 m and the finer versions of heavy things only when somebody gets near; for the meantime there is a light version, right to a pixel from there.

`tools/web_build.sh` compiles the engine (without anything that builds), cooks and packs everything into `build-web/site`: static files of at most 8 MB, named by their content, every path relative. `web/loader.js` brings them and starts the engine step by step; `docs/ONLINE.md` has the rest. `tools/publish.sh` divides that into the page and the big files, which go to two hosts (`docs/HOSTING.md`).

## Checks

```bash
./build/morningside --walk tests/walks.txt
```

walks scripted routes without a window and reports where each one ends.

```bash
./build/morningside --shots tests/views.txt out --size 1600 900 --frames 24
```

renders still views. A line `cost of cl_,news` in such a list draws the view before it with and without the models whose names begin so, and prints milliseconds, draws and triangles. The baked light is in `assets/light`; after changing buildings, `tools/rebake.sh` makes all of it anew and packs it (14 minutes on a shared machine with many cores). `tools/light_rank.py` compares the light in the shade with paths traced through the same world. `--bake all` recomputes the overcast sky as well, `--bake sky` only that (no world needed).

`src/robot.cpp` walks the place on its own and reports spots where a walker gets stuck or falls.

Tests of the built world, each prints a list or writes a file and ends: `--holes` (looks and steps into nothing), `--gaps` (makes `caps.txt`, the lids over them), `--lids-trim` and `--floors-trim` (take lids and floors away again where they lie over ground that is open to see; run the first after every `--gaps`), `--clips OUT.txt` (benches, bins, tables and tubs that stand in something, float or have sunk), `--clips-mend` (pushes them out by at most 1.25 m or takes them away and writes `assets/world/moves.txt`, which the start reads), `--zfight` (faces that lie in each other), `--walk LIST` (`body` or `sit` as the first line walks with the body or tries every bench).

### Comparing with the video

`tools/video_match.py` finds where a video frame was taken from by matching it with the engine's own render, then measures the difference:

- `solve` refines a guessed camera; `rank` scores frames by colour and structure and draws them side by side; `colour` compares each material's colour; `size` measures the height of an object in metres.

`tools/light_fit.py` does the same for the camera: `frames` renders the solved frames, `table` compares them with the film, `fit` finds the numbers.

They need the video's frames and `video_match.py` the EfficientLoFTR weights, neither of which is in this repository.

## Sources

- Building shells: NYC 3D Building Model and building footprints (NYC Open Data). Street trees: NYC Parks. Terrain: NYC lidar elevation.
- Streets, shops and street furniture: © OpenStreetMap contributors, ODbL.
- The city beyond (`src/skyline.cpp`, `tools/cook_skyline.py`, `tools/cook_skyland.py`): outlines, heights, water, parks and bridges from the Overture Maps Foundation (© OpenStreetMap contributors and others, ODbL), roofs and years from the NYC 3D Building Model and building footprints (NYC Open Data), street trees from NYC Parks, terrain tiles from USGS elevation data.
- Aerial used for layout only: New York State orthoimagery.
- Material scans: CC0 materials (MatSynth collection). `tools/cook_walls.py` cuts single bricks out of them and lays the wall materials; `tools/cook_bark.py` lays out ridged and shaggy bark, plate by plate, and writes its relief for the trunk meshes (`src/trunk.h`); `tools/cook_ground.py` does the same for paving, smooth and flaking bark, turf, ground cover, leaf litter and mulch, and `tools/cook_textures.py` makes the rest.
- The walker's body: base mesh, targets, skin weights, skin, eye, brow, lash and hair pictures from MakeHuman (makehumancommunity.org), released as CC0 by its makers; an invented face. Clothes, shoes, cap and backpack are made here: sewn and draped by Blender's cloth simulation and painted by `tools/person`.
- What finds a face and hair in a player's photograph: MediaPipe Tasks 1.5.0 with its face landmark and hair segmentation models (Google, Apache 2.0), fetched by `tools/fetch_vision.sh`, served by the site itself, its reports to its maker switched off; the triangles between its points from the canonical face model of the same project.
- The walker's gaits: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu; free for all uses, created with funding from NSF EIA-0196217), in the BVH conversion of Bruce Hahne, made to loop, cleaned and fitted by `tools/person/motion.py`.
- Birds: outlines and sizes were read off photographs (looked at only; nothing of them is in the assets) and off the figures in the Wikipedia articles of the eight species. Shapes and pictures are made by `tools/birds`. The squirrel likewise (`tools/birds/squirrel.py`): sizes and gait from the article "Eastern gray squirrel", outline read off a photograph that was only looked at.
- Dogs: own work (`tools/dogs`), no photographs. Heights and proportions after the breed standards, order of the feet after what is commonly known of the walk and trot of dogs, length of the stride after Alexander's rule for running animals.
- The bust of John Howard Van Amringe: modelled here (`tools/blender/b_amringe.py`) after our own film pictures, which were looked at only. The skull under it starts from the mean head of Google's GNM Head 4.0, Apache License 2.0 (`docs/licences/Apache-2.0.txt`), changed by hand; the original file is not part of this repository.
- Lettering: Cinzel and Oswald, SIL Open Font License (`tools/fonts`).
- Reference only, never copied into assets: the supplied walking-tour video, Library of Congress photographs, and Wikimedia Commons photographs.

The names and marks of Columbia University and of the businesses shown belong to their owners. This is an unofficial recreation.
