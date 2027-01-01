# One line for the computer and the browser: `main` and `claude/voice` joined

31 December 2026. Base: `main` 1dfe1c5f8 and `claude/voice` 5b84309c7 (which holds `claude/next2` up to 578e3c044 and the half joined fifth update). Joined as one merge, not in parts: only 26 files clashed, and web, engine and page hang on each other by the same functions.

## What `main` lacked

Counted as files that differ between `main` and the joined tree: 738, some 67,600 lines more. The lists of what can be seen (`assets/world/gate*.txt`) are 7,500 of them.

| Theme | Where | Files | Clashed with `main` |
|---|---|---|---|
| The page: door, menu, map, chat, telephones, maker of heads, its tests | `web/` | 144 | no |
| The server of players: names, chat, voices, heads, things in hand | `server/` | 27 | no |
| Voice by nearness, lips to a voice | `web/voice*.js`, `src/headsay.cpp`, `src/sound_*` | 5 | no |
| Own heads from a photograph: engine, page, laboratory | `src/head*`, `src/own*`, `src/photo.cpp`, `src/face.cpp`, `shaders/own*`, `door*`, `strand*`, `skinlight.glsl`, `tools/ownhead`, `tools/person`, `assets/ownhead` | about 170 | `person.cpp`: arms under such a head |
| People: timetable, through doors, seated, at tables, things in hands, gestures | `src/people*`, `timetable`, `sit*`, `stand`, `desk`, `hold`, `gesture`, `interact`, `life` | 25 | no |
| Loading: cooked world, near pieces first, far squares, tight packing, seen from where | `src/cook.cpp`, `nearby`, `distant`, `sight`, `tight`, `press*`, `third_party/brotli`, `tools/web_*` | 40 | no |
| Light and sky: living sky, sun maps by parts, programs for each hour, `ONCE` for Microsoft's compiler | `light.frag`, `clouds.frag`, `daylight`, `sunmaps`, `render`, `lists` | 20 | `render.*`, `daylight.cpp`, `gbuffer.*`, `inside.frag`, `plaza.glsl` |
| Trees: whole crowns far off (73 of 120 kinds had only their western half), own light for leaves | `src/canopy.cpp`, `src/trees.cpp`, `leaflight.glsl` | 6 | `trees.cpp`, `b_planting.cpp` |
| Rooms: lamps for readers, chairs that are drawn out, doors tried without a window | `src/inside.cpp`, `inside_check.h` | 5 | `inside.cpp`, 4 packs and plans |
| Vectors by number, `v[c]` (the cure for the camera in the walker's head in the browser), one flag for the compiler | `src/core.h` and 20 places, `CMakeLists.txt` | 22 | `shut.cpp`, `CMakeLists.txt` |

What `main` had and the web line lacked (216 commits, 317 files): the campus after photographs of 2026, all rooms with food, plants, desks and new light, Low Plaza's new floor, the Law School's front, College Walk in winter, lawns by season, shade under cars, shadows of people far off.

## How the clashes were solved

| File | Solved |
|---|---|
| `assets/inside/*` | all 52 packs and all plans are `main`'s |
| `src/in_law.cpp` | `main`'s, so that it fits its pack. The web line had .85 in place of .82 and .72 for the panes to the plaza ("on trial" there, never baked) |
| `shaders/plaza.glsl` | the web line's form (one place that lays a brick), with `main`'s measures of the floor of 2026 |
| `shaders/inside.frag` | both: `eaten()`, plants, screens of `main`; `readAt()` and `ONCE` of the web line |
| `shaders/gbuffer.frag`, `gbuffer.vert`, `lawn.glsl` | `main`'s; the web line had older states of the same |
| `src/soles.*` | `main`'s shadows of far people beside the web line's `load()`, which asks for the programs before the door; the shadow uses the matrix of the layer that is being drawn |
| `src/person.cpp` | the web line's: arms without a face of their own carry a minus sign, `person.frag` reads it. `main`'s cure for white palms is contained in it |
| `src/inside.cpp` | `main`'s way of waiting for programs (`may`, `knows`), the web line's moved chairs |
| `src/render.*`, `main.cpp`, `daylight.cpp`, `lists.cpp`, `trees.cpp` | word by word, both. Three statements that both sides had brought in stood there twice; one was taken out each time |
| `src/shut.cpp`, `src/b_planting.cpp` | `main`'s; the same thing on both sides, newer here |
| `CMakeLists.txt` | the web line's (`-DARCH=morningside-1` for cooking); `native` as before without it |

On top of the merge:

- from `claude/next2`: cooked worlds are version 13 (fbe4b4b26), and `tools/cook/world.sh` with its page `docs/world/HANDOVER.md`
- `help/webfast`: a quicker start of the page, eleven commits (docs/WEBSPEED.md)
- `help/memory`: walls, trees and plants lie packed while the world is made; with it came tonight's repairs in the rooms, whose packs in `assets/inside` are not here yet. A cook packs nothing, as it reads the plain meshes
- mended here: `cooked.h` was only included on Linux, so that neither the browser's engine nor a Mac could be built; two missing headers and one name in `face.cpp` for older clangs; the shade under a car waits where cars are made last; `web/test/ui.mjs` says when `web/bodies` is missing (that alone were its four failures on a fresh checkout)

## Not joined

Everything of `claude/interiors`, `claude/trees` and `claude/next4` is in. These hold work that is in neither line and was left where it is, because its own session calls it unfinished or on trial:

| Branch | What | Its state |
|---|---|---|
| `claude/own-heads-page` 5fa3913a7 (with `own-heads` 7071a62ce) | next version of heads from photographs: skin, waves, hats | released up to 654575808, not yet tried in this join |
| `claude/streets-p4` 29115a40b | docks on 116th Street, tree pits, gratings, food trucks | not checked |
| `claude/threshold` 30199f463 | Law's and Fairchild's rooms through their windows by day | on trial, needs a bake |
| `claude/fast-load` f0f233de4 | what nobody sees from the gate comes after the first picture | not merged as a branch; `help/webfast` took its content over (611f54937, 4c7e86040) |
| `claude/passers-by` 0170b9dc3 | feet on the treads of stairs, the station's crowd without shadows in the street | finished by its own account, small |
| `claude/day-cycle` ac60abe44, `claude/fast-light` bd88d89c1 | dark faces at noon; do both engines reckon alike | cause not found; half done |

## Tested

| What | Result |
|---|---|
| Syntax of all 504 files, Mac check of the 94 changed ones, `check_shaders.py`, `compile_shaders.py` | nothing to say |
| Native build, whole | builds and links |
| Browser: all 221 files, engine, `press.wasm`, maker of heads | compile and link, with emscripten 3.1.6 and a few stand-ins for what it does not know; `tools/web_build.sh` asks for 3.1.60 |
| `press.wasm` against the slow way, light of the campus through the helper, cards, preload | the same bytes; all good |
| All 104 programs of an outdoor view as WebGL2 in Chromium (`check_webgl.js`), before `help/memory` | none refused |
| Page with the stand-in for the engine: `check`, `again`, `short`, `line`, `loader` | good |
| `ui` | not once to its end without a fault: last whole run 124 good, 1 bad (a wait of 60 s at 640 x 400), others broke off for want of memory. To be run again on a calm machine |
| Full world built, walking map made anew, `--scenes-test`, before `help/memory` | good |

**Not tested:** the walks (`tests/walks.txt`; the run was killed for want of memory before the first was judged), `--platform-test`, whether the cook still works, the page with the real engine, a real graphics card, Windows, Mac, telephones; the server's tests (they want packages that are not installed here).

## The network, read through (31 December, not attacked)

- **The native program has no network.** `src/online.cpp`, `out.cpp` and `ownonline.cpp` are only fed by the page; there is no socket and no address in it. A server that is away changes nothing there.
- **The page without the server:** every call has a time limit and ends in "The server cannot be reached", and one walks alone; the line is tried again after 0.7 to 30 seconds, not by everybody at once.
- **What comes in is measured before it is used:** places (`moved` in `web/net.js`, `Others::move`), hands and seats (`use::heard`), things (`out::heard`), sound (`readVoice`, the same file at both ends), faces (`decodeFace`), heads (`headmath.cpp`, and before them the server, which writes each file anew). No gap found in the reading.
- **Voice** is off until somebody turns it on. As it begins, sound goes out only while V or the button is held; losing the window lets go of the key. Two other ways are meant so: "leave my microphone open", which one has to choose, and on touch screens a short tap that stays on until the next. The sign says "Microphone open" for exactly as long.

## Before it goes online

1. Cook: a build with `-DARCH=morningside-1`, then `tools/cook/world.sh`, twice; 15 GB of memory. The blocks of the fifth (578e3c044) are refused, their version is older.
2. `assets/world/seen.blk` is the web line's and does not know what changed on `main` since: `AGAIN=2 ... --see` over the new world first (docs/TECHNICAL.md), or things may be missing in the picture. The lists `gate0.txt` to `gate2.txt` come out of the first cook.
3. Bundle, page, and the tests in `web/test` that want the real page: `draws`, `made`, `first`, `jump`, `rooms`, `layers`, `two`.
4. The owner's word. Server first, then the page.
