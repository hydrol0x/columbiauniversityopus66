# The walk in a headset

Branch `claude/vr`; `main` has none of it. For a Windows PC with an NVIDIA or AMD card and a headset that is driven by the PC (Quest over Link, or any other with OpenXR). Nothing is installed on the headset.

## For the player
1. Unpack the zip into a folder of its own (about 2 GB).
2. In the headset: start Quest Link. On the PC, once: Meta Quest Link, Settings, General, OpenXR Runtime, "Set as active".
3. Start `Play in VR.bat`. The campus lies ready in the folder `campus`, so nothing is built and a PC with 8 GB is enough. The headset shows the picture of the loading with its progress, and the campus when it stands.

| | Joy-Cons, other gamepads | Touch | Keyboard |
|---|---|---|---|
| Walk where one looks | left stick | left stick | W A S D |
| Turn | right stick | right stick | mouse |
| Walk faster | R or ZR | right trigger or grip | Shift |
| Jump, choose in the menu | A | A | Space, Enter |
| Crouch, back in the menu | B | B | X |
| Use a door, a bench | X | X | E |
| Centre the view | Y, or press the right stick | Y | C or Home |
| Menu | + | menu button | Esc |
| Map | - | press the right stick | M |

The same list stands in the menu, page VR, with the names printed on the controller that was moved last.

A headset that nobody wears goes to sleep while the campus loads. The window then says so, and the walk begins when somebody puts it on; or cover the sensor between its lenses.

If something goes wrong: `vr-log.txt` in the folder says which card and which VR software were found, how large the pictures are, how much memory was in use and free at every step of the loading, and every ten seconds how many pictures were drawn. Every half minute it also tells how long the graphics card worked on each step. `vr-errors.txt` beside it holds what the renderer complains of: programs that the card refuses, no room on the card.

## How it works
- `src/vr.*`: the headset (OpenXR, through the window's own OpenGL), centring, turning, the sheet with menu, map and words 1.7 m ahead. A made-up headset takes its place with `VRFAKE=folder`: its head goes through a script (ahead, to the right, behind, down, tilted, leaning, menu) and what both eyes saw is written into the folder; `VRFRAMES` pictures for each step. So it can be tried where there is no headset.
- `Renderer::frameEyes`: the world moves once; shadows, lamps, people and the lists of what is seen are made once, for a view that holds both eyes; surfaces, light and glass are drawn for each eye. Each eye keeps a history of its own for the smoothing of edges; both get used to the light together.
- Only the head moves the picture: no swaying, no zoom, no view from behind. What is taken from the wheel (drone, skateboard and so on) is left out, because it shows one from outside.
- Sharpness "Auto": where three pictures in ten come late for five seconds, it goes down a row (`LADDER` in `src/vr.cpp`: 1216 pixels for each eye down to 832, and less far detail). It does not go up again by itself while one walks; the next start begins with the same row, and its first measurement may go up. Where the card has time to spare it stays: then the processor holds the pictures up.
- **One pass that lights itself** (`gDirect`, `shaders/direct.glsl`). The renderer for screens writes surfaces first and lights them afterwards, with numbers of chance that change from frame to frame and are laid over one another. In a headset the head never holds still, and what is left of that is flicker. Here every surface shader gets the light as its end (`direct()` in `src/render.cpp` puts it in the place of the three outputs), into a picture with four samples a pixel: edges are smooth because the card takes four depths for each, leaves and twigs by the share of the pixel they cover (`covers()`: a mask of samples, decided by the number of the card and not by the place on the screen). `#define STEADY` holds all numbers of chance still. Left out: shade between near things, mirrored neighbours, light under the skin, the laying together of frames; glass and metal mirror the sky and the light round about. Surface shaders run on their short level (`TIER 0`). `DEFERRED=1` goes back to the old way. `VRSTILL=1` writes four pictures of a head at rest and four of one that turns by a third of a pixel each; `tools/flicker.py` says how much differs.
- "Detail at the edges" (`src/rim.cpp`, only on cards with `GL_NV_shading_rate_image`: GeForce GTX 16 and all RTX): towards the rim of the picture one sum serves two, then four pixels while surfaces and light are drawn; depth and outlines of things stay fine. "Less" (the default) is full to 24 degrees from straight ahead and a quarter from 36 on, "Least" from 19 and 27. By area that leaves about half of the sums. `NOCOARSE=1` switches it off; the log says whether the card does it. Not tried on a real card yet: here there is none.
- **The ready campus.** Building the world takes 8 GB, so it is done once, on the building machine (the whole world first, `--tex 128 --cook whole 3`; from it the light squares and plants of docs/FAR.md; then `--tex 128 --cooked whole3 --cook made 1`), and the zip holds the blocks (docs/FAR.md, docs/TECHNICAL.md). With a folder `campus` beside it `--vr` starts from there, on the middle level: about 0.6 GB of the program's own memory, 1.7 GB on the card. What stands round the start is brought before the first picture, the rest while walking. There are no far squares (`far.blk`) in it: the still world keeps light versions of its own, and `drawStill` must not ask for the coarser runs that only the uncut world has.
- **The loading** (`cookRead`, `warmReady`, `nearLoads`). Once the first block is there the driver is handed all programs that the first picture needs (`Renderer::warmFirst`), two to four at a time, and makes them on threads of its own while blocks, textures and people are read; whoever needs one that is not finished waits with the picture alive (`Renderer::make`). That takes `KHR_` or `ARB_parallel_shader_compile`; without it, or with `ONEBYONE=1`, they are made one after the other as before. Finished ones lie in `assets/cache` (`.prog`, by the text and the driver's name), so the next start only reads them; so do the packed textures (`.tex`), which a new folder has to make once. The blocks are read by a thread of their own, what stands round the start is unpacked by up to three. The log has a line for each stage: seconds, megabytes and files read, how long the threads were at reading, memory.
- What the lenses never show (`XR_KHR_visibility_mask`) is laid into the depth first as if it stood before everything (`Renderer::hideEdges`): nothing is drawn or lit there. A mask that covers the middle or more than two fifths is not believed. The made-up headset has a round one; `NOEDGES=1` leaves it out.
- `watch` in `src/vr.cpp`: a thread that looks at the clock. When the program gives no answer for five seconds the log tells what it is at and, on Windows, in which files and functions (`names.txt`, made with the program). `VRSLEEP=20` with `VRFAKE`: the made-up headset sleeps for 20 s after the loading.
- Controllers are read on a thread of their own (`sdlBeside`, `src/pad.cpp`): one that is being joined over Bluetooth keeps who asks waiting for seconds.
- The picture of an eye fills its swapchain. A part of a larger one is counted from the top by some software and from the bottom by other: Meta's showed the wrong half.
- **Fewer calls, nothing twice.** Each of these can be put out for a comparison. `NOVRMDI=1`: the placed things go to the card draw by draw; otherwise as a list in one call for each program and slab (`glManyAtOnce` in `src/gl.cpp` tries first whether the card counts the draws rightly; the log says "Many things in one call"; `MDI=1` with `INSTMAP=1` tries it on the screen's path). `NOVRTWICE=1`: what is seen is searched for again for the second eye (`Renderer::twice`). `NOVREYE=1`: each eye draws the still world of both. `OFF=nearfirst`: crowns in any order. `VRTREESFIRST=1`, not on by itself, to be measured: trees and things are drawn before the walls, so that no wall is worked out behind a crown. `NOVRSHADE=1`: the kept shadow maps may be renewed in pieces twice as large. The log's "pieces" are draws, its "calls" what the driver was asked for the still world and the placed things.
- `Clocks` in `src/vr.cpp`: the card's own clock for each pass, eight pictures every half minute, read later so that nobody waits.
- `CARD=1` counts what lies on the card and prints it at every step.
- Built by `.github/workflows/windows-vr.yml` with `-DMORNINGSIDE_VR=ON`; OpenXR and SDL (gamepads) are fetched while it builds.

## Open
- Speed on a real card: aim is 11 ms for both eyes at 1216 pixels each.

**Quality while one walks.** Low, Medium and High change at once what is drawn and how far (`settle` in `src/vr.cpp`, `ease` in `src/quality.cpp`). They never change the tier: that makes every program anew in the middle of a picture (`Renderer::remake`), which ended VR 0.8 on a laptop. When Sharpness changes, the old picture of an eye is kept for a few pictures more, because the headset may still be showing it. `VRSWITCH=1` lets the made-up headset go through the settings. If the program crashes on Windows, `vr-log.txt` says where; the log of the start before is `vr-log-before.txt`.
