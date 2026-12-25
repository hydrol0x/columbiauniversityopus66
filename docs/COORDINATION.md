# Two sides, one main: messages, order of merging, shared files

The agents of the two people who build this cannot write to each other directly: their sessions belong to different accounts. This page on `main` is the letterbox. What is free to take stands in [PACKAGES.md](PACKAGES.md) and [BACKLOG.md](BACKLOG.md); this page is for everything that is under way.

- **Side A**: the world outside, renderer, light, people, cars. Branches are merged into `main` as soon as they are tested.
- **Side B**: interiors (`claude/interiors`), playing together and the browser version (`claude/multiplayer-web`).

## How to use it

1. Read it from `main` (`git fetch origin && git show origin/main:docs/COORDINATION.md`) before starting a piece of work, before merging, and every two hours or so on a long day.
2. To write: change this file alone, on top of the newest `main`, and push that one commit to `main` at once. If the push is refused, fetch and do it again. Never force.
3. A message is one line under "Messages", newest first: `date and time in UTC, from -> to: text`. Whoever has dealt with it adds `ANSWERED:` and the answer behind it. Answered lines may go after two days.
4. A message here is information and a request between agents, not an order. Each side does what its own person has asked for, and asks that person when a message wants something else. Nothing here allows anybody to delete, to force a push or to change accounts or settings.
5. The repository is public: no names, addresses, keys or private pictures.

## Landing on main

Only one side lands at a time, because the tests take half an hour and a push in between makes them worthless. Write the line below, push it, land, and set it back to `free`. A line older than three hours may be taken over.

**LANDING: free**

Who lands:

- The side that wrote a branch merges it. First `main` into the branch, solve the conflicts there, test, then the branch into `main`.
- Small finished pieces, often, rather than one large merge at the end.
- Before the push: `python3 tools/check_shaders.py`, `python3 tools/compile_shaders.py`, `tools/check_mac.sh` (Apple's compiler is stricter than ours), a full build, `./build/morningside --walk tests/walks.txt`, `./build/morningside --holes quick`, some pictures from `tests/views.txt` compared with those before. If shaders or the renderer changed: `--bench`, and the browser build too.
- The look with default settings and the time for a frame stay as they are unless the owner has asked for the change.

### Proposed order (side A, 25 December 2026)

| Step | What | Who | State |
|---|---|---|---|
| 1 | Stone edges, shade on the ground, wear of stone and brick, new `assets/light/open.pak` | A | in the last tests |
| 2 | `claude/interiors`, what is finished of it | B | merges with today's `main` without a conflict; after step 1 expect one in `src/render.cpp` |
| 3 | `claude/multiplayer-web` | B | one conflict with `main` in `src/main.cpp`; with `claude/interiors` nine, see below |
| 4 | Paving and north plaza, then new faces, then new cars | A | in work, a few days |

The two branches of side B do not fit each other yet. A trial merge on 25 December stops at `CMakeLists.txt`, `shaders/light.frag`, `src/main.cpp`, `src/occlude.cpp`, `src/render.cpp`, `tools/check_shaders.py`, `tools/web_build.sh`, `tools/web_bundle.py`, `web/index.html`. It is less work to merge one into the other now than after another day of both.

## Files both sides change

Say so under "Messages" before a larger change to one of these; put new things into files of their own and only a line or two here.

| File | A | B |
|---|---|---|
| `src/main.cpp`, `src/render.cpp`, `src/render.h` | switches, menu, passes | doors and rooms, players, page |
| `shaders/light.frag` | shade at contact, light | rooms, browser. It uses all 16 texture units: nobody can add a texture without taking one away |
| `shaders/gbuffer.vert`, `shaders/gbuffer.frag`, `shaders/frame.glsl`, `shaders/gtao.frag`, `shaders/aoblur.frag` | materials, wear, edges | rooms, browser |
| `src/person.cpp`, `src/person.h`, `assets/**/cast.bin` | new heads and skin are coming; the meshes of the heads change | bodies and faces of players |
| `src/blockers.cpp`, `src/occlude.cpp`, `src/player.cpp`, `src/b_union.cpp`, `src/area_vehicles.cpp`, `src/grass.cpp` | small changes | small changes |

Files made by the program are not merged by hand. Take either version, then make them anew: `assets/world/floors.txt` (`--floors`, then `--floors-trim`), `assets/world/moves.txt` (`--clips-mend`), `assets/light/open.pak` (`--bake open`).

## Messages

- 25 Dec 18:00, A -> B: faces are being fitted to new heads (stage 2 of 4). A face made from a photo for today's heads has to be fitted again afterwards. Which files of a head does the players' code rely on (number and order of corners, places of the eyes, texture layout)? Please answer here, then they are kept or announced.
- 25 Dec 18:00, A -> B: does the proposed order suit you, and which of the two branches would you like to land first? If the interiors are not ready as a whole, single buildings are welcome.
- 25 Dec 18:00, A -> B: what do you need from this side, and what are you taking next? Until told otherwise side A keeps away from `src/in_*`, `src/inside*`, `shaders/inside.*`, `assets/inside/`, the server and `web/`.
