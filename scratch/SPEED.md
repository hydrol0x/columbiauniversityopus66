# Brief: speed on an Apple M5, with the picture unchanged

The owner, in their own words: "is this optimized to run on m5 cpu/gpu and if not can you launch an agent to do that, currently i only get ~14fps on my mac on this. i do not want any sacrifices in visual fidelity or quality, this is purely hillclimbing highest performance while still achieving photorealistic result we have".
Read BRIEF.md first (set-up, queue, commits, house rules). S = the scratchpad.

## The hard rule
Same picture. Before any change, render 14 reference views (campus, plaza, College Walk under trees, lawns close up, Butler, streets, a drone view; overcast, golden, summer, dusk) at 1920x1080 with a fixed number of frames. After each change render them again: the mean difference must stay below about 0.3 of 255 and no visible difference in a flicker comparison at 2x zoom; keep the table. A change that trades quality (lower resolution, shorter distances, fewer samples, coarser models that can be seen) is not taken. If you find such a trade that is very tempting, write it down for the report as an offer, switched off.

## What we know
- C++17, OpenGL 4.1 core on the desktop (Apple's OpenGL runs on top of Metal, is deprecated and gets no tuning), WebGL2 in the browser. No Mac is within reach: neither build nor run there, and do not start any paid or hosted Mac. Everything must therefore be safe by construction on Apple's GL 4.1: no extension beyond 4.1 core, GLSL 410, at most 16 texture units in a stage.
- src/render.cpp (all passes), src/main.cpp (loop), shaders/gbuffer.frag (large branching material shader with parallax occlusion), shaders/light.frag (16 texture units), shadows (4 cascades), gtao, near bounce, ssr, taa, bloom, tone.
- Typical view: about 0.75 M static + 1.45 M instanced triangles, 240 draws, 1.3 M instances, 1650 lamps. On a Retina display glfwGetFramebufferSize returns twice the window size in each direction, so a 1600x900 window shades 5.8 million pixels: measure at 3200x1800 as well as 1920x1080.
- Apple GPUs are tile based: thick G-buffers, blending and reading targets back between passes cost memory bandwidth; discard and depth written in the shader switch off their hidden-surface removal; many tiny triangles are expensive because each is binned; clearing and invalidating targets matters (glInvalidateFramebuffer is not in 4.1, glClear is).

## Order of work
1. FIRST, within half an hour, hand over a measuring mode the owner can run once and paste back: `./build/morningside --bench` opens the window as usual, visits about 8 fixed places (60 to 120 frames each, no vsync), and prints and writes `bench.txt`: chip and driver string, window and framebuffer size, render scale, for each place the frame time (median, 95 %), CPU time for culling/streaming/submitting, and GPU time per pass through GL_TIME_ELAPSED queries (4.1 has them; read them some frames later, never stall), triangles and draws per pass; plus a second round at half the pixels, which tells pixel cost from vertex cost, and one round each with single passes left out. Short enough for a chat message (under 60 lines). Commit that alone and tell main at once with SendMessage: it gets pushed immediately. Say in the README how to run it.
2. Profile on the rented GPU with the same mode; also count the fragments shaded per pixel (overdraw), triangles per pass and texture reads per material. Rank by likely cost on an Apple GPU, not on the rented card.
3. Then improve, best yield first. Candidates to weigh by measurement, not a list to tick off: finer culling of static chunks and instances per shadow cascade; caching the far cascades and redrawing them only when sun or camera cell changes; occlusion culling for buildings and for what stands behind them (there is an Occluder class already); front-to-back order; a depth-only first pass for alpha-tested leaves with an equal test after it, or splitting opaque from discard shaders so that opaque surfaces keep hidden-surface removal; splitting the big material shader into variants by material class (ids are known per chunk) instead of one shader with all branches; early outs in parallax by distance and angle where the result is identical; packing vertices smaller; meshes reordered for the vertex cache; levels of detail that switch below one pixel of error; half-float targets where they are too wide; fewer state changes and uploads per frame (instance buffers that did not change), CPU work spread over parallelFor; frame pacing; load time. Fixed work per frame that a still camera does not need.
4. Metal: find out honestly what a native version would mean (metal-cpp or a thin backend behind src/gl.h; shaders by hand or through SPIRV-Cross), what it would gain by the evidence in published sources, and how it could be verified without a Mac. Write one page in docs/METAL.md. Do not start the port: it cannot be tested here.
5. The browser version profits from the same work: keep it compiling (S/edge/es.sh).

Another helper is reworking sky, sun and bounce light in the same files at the same time (SKYTIME.md): commit small, merge main every hour, tell main about each finished step so it can be merged early. Avoid reformatting lines you do not change.

## Report
Table per place and pass, before and after, at 1920x1080 and 3200x1800; the picture differences; what is left and what you expect from it on the M5; offers that would cost quality, listed apart. docs/SPEED.md keeps the same for later.

## Processor, loading, memory, triangles (helper aff9728854aa70a9b, 23 Dec 06:50)
All steps: pictures equal to the last bit against the state before them.
| step | before | after | where measured |
|---|---|---|---|
| memory kept, --shots | 4136 MB | 880 to 1440 MB | in main (563374a) |
| peak at the start, --shots | 4262 MB | 2163 MB | 563374a, then "models and corners go up first" |
| peak, window 1600x900 | 6009 MB | 2655 MB (3241 just before the last step) | same |
| gap search | 11.7 GB | 6.7 GB | in main (b2ef7ca) |
| materials and shaders, second start | 61 to 68 s | 1 to 2 s | old rented machine; does nothing on macOS, which offers no program formats |
| choosing what to draw, mean of 12 places | 7.2 ms | 4.9 ms | new rented machine under load 15 to 26, smallest of 3 runs |
| graphics time, mean of 12 places | 13.7 ms | 9.4 ms (shadow maps 5.3 -> 1.4) | same; one place without sun got slower: College Walk 9.8 -> 10.6 |

Tried and NOT taken: coarser versions of the static geometry by projected error (.2 pixel; tag spcpu-lod). When they are true enough not to be seen (weathering, joints, numbers of stones kept) they save only 10 to 13 % of the
static triangles, about 5 % of a view, and wedges still showed on one roof house from the air. The instanced models have no single heavy item left either: the largest is 1.6 % of all triangles drawn.
