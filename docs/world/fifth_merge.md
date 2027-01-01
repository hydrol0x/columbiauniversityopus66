# The fifth update: main into the stem

Tried on 29 December, 17:00 UTC, with `git merge-tree`: `claude/voice` bde81672c and `main` f7844495e (which holds `claude/next3`), common base 756c5ec5d of 28 December. Nothing is merged yet; this says what will come.

- The stem has 1262 commits since then, `main` 356. 85 files changed on both sides: 56 join by themselves, **29 do not, with 63 places in their text**.
- Many of the 63 are the same thing twice: `next3` took over commits of the stem one by one, and the stem went on since. There the stem's text stays and what is `main`'s own goes in.
- To count it again: `git merge-tree --write-tree --name-only origin/claude/voice origin/main`.

## Order

One person at one tree, in one sitting; the others answer questions and look at pictures. Two at it at once would only make a second merge. Before it begins: the fourth is out, and nobody pushes to the stem until the merge has passed its tests.

| Step | Files | What to do | Who knows it |
|---|---|---|---|
| 1. Made, not merged | `assets/world/nav.bin`, `docs/img/faces/pairs.jpg`, `docs/img/faces/passing.png` | `nav.bin`: take either one, make it anew with `--nav` at the very end. Pictures: the stem's | passers-by |
| 2. Texts | `docs/INTERIORS.md`, `docs/TECHNICAL.md`, `docs/TREES.md` | both, one after the other | - |
| 3. The same on both sides | `shaders/person.vert`, `src/person.cpp`, `src/face.cpp`, `src/switches.h`, `src/wardrobe.cpp`, `src/gesture.h`, `src/gesture.cpp` | the stem's. Only the test with `ALL` in `gesture.cpp` is `main`'s own | passers-by |
| 4. Light in rooms | `shaders/gi.glsl`, `shaders/lum.frag`, `shaders/light.frag`, `shaders/person.frag` | the stem's `giFetch` with `leaf`, called once (Microsoft's compiler). From `main`: `glows()` with its three numbers, light on metal rails, `uP.z` in the station, the normal of thin cloth (`kind > 9`) | day-cycle; side A owns the files |
| 5. Ground and leaves | `shaders/gbuffer.vert`, `shaders/gbuffer.frag`, `shaders/paving.glsl` | see "By hand" | trees, streets; side A owns the files |
| 6. Twigs behind a veil | `src/lists.cpp`, `src/render.cpp` | `main`'s `twigPass` round the stem's lists | streets |
| 7. The station | `shaders/inside.frag`, `src/inside.cpp`, `src/inside_pack.cpp`, `src/sound_world.cpp`, `src/main.cpp`, `src/people.cpp` | see "By hand" | interiors, passers-by |
| 8. The world's file | `src/cook.cpp` | see "By hand" | cook |

After steps 3, 5 and 8 it should build again; the shader check runs after 4 and after 7.

## By hand

1. **Undersides of buildings** (`gbuffer.vert`, two places). The stem: `underside(aE)`, which knows Fairchild's mark and CEPSR's. `main`: `abs(aE.w - .25) > .01`, Fairchild's only. The stem's; side A has said yes to it.
2. **Rooms that come while one stands in them** (`inside.cpp`, `laid` against `stood`). `main` has a249bf7ef: all kept sun maps are thrown away, at .5 m. The stem took that out and has 4d47ac84b in its place: `KEPT, came ? 3 : 0`, at 2 m, with the picture before it forgotten. **The stem's alone; with both the same is done twice, once the dear way.**
3. **Paving** (`paving.glsl`). Both have rewritten the same lines: the stem lays bricks with one call for all kinds (`set`, for Microsoft's compiler), `main` turns, pushes and closes old bricks (`gOld`). `main`'s push goes before the stem's single call and its turn after it. Look at College Walk, Revson Plaza and old brick by Low.
4. **Lawn** (`gbuffer.frag`, first place). Tufts on both sides, `main`'s newer with other numbers (.09 against .056): `main`'s. Its late September by kinds goes behind the stem's elm.
5. **Rooms' files** (`inside_pack.cpp`). The stem reads a room in pieces; `main` adds `moves`, by name, to what belongs to a train. It has to be set in the stem's new way of reading, or the trains stand still.
6. **What moves in rooms** (`inside.cpp`, drawing). The stem moves books and chairs with `s.moved`, `main` trains with `t.moves`. Both, the train after the chair; and the stem's `least` must not leave out a train far off.
7. **Everybody in one list** (`main.cpp`, four places; `people.cpp`). The stem has 126 bodies for players, seated people and passers-by; `main` adds the station's passengers and its scenes (tour groups, friends). Order: players, seated, scenes, station, passers-by. Whoever comes last is left out where it is full, and that must not be a player.
8. **Two clocks** (`main.cpp`). `main` calls `train::sync(campusClock())`; the stem has a clock of its own that goes with `campusPace()`. The trains must follow the stem's, or a train could stand somewhere else for every visitor.
9. **The world's file** (`cook.cpp`). The stem writes version 11, `main` 8. After the merge 12, for `bedsoil` and the station; the page then takes no older blocks, so world and page go online together.
10. **Doors** (`doors.txt`). `main` reads it before the first picture, the stem after the last step of loading. The stem's.

## What git does not say

These join without a word, and may still be wrong: `shaders/taa.frag`, `shaders/inside.vert`, `src/inside.h`, `src/render.h`, `src/people.h`, `src/world.cpp`, `src/gate.cpp`, `src/holes.cpp`, `src/b_lerner.cpp`. Read each once against both sides.

`light.frag` uses all 16 textures; `main`'s veil brings `veil.frag` and `veilup.frag`. Count them with `tools/check_webgl.js` before anything else is looked at.

## Tests, in this order

1. Shader check, Microsoft's compiler at Standard and High, native build, browser build.
2. `GESTURETEST`, `USETEST`, `ONLINETEST`, `--walk doorway`, `--walk rooms`, `--walk tests/walks.txt`, `--scenes-test`, `--insideshade all`.
3. `--nav`, then the walks once more; then the cook, both tiers, with nothing beside it.
4. In the browser: `ui`, `spy` (a leap with every draw checked), `two`, `way_in` at four houses, `grow`, `wait`.
5. The station in the browser: it has never been in a page of the stem.
6. The first picture's size against the fourth's 42 to 49 MB: Hamilton, Pulitzer, Philosophy and Journalism bring most of 21 new models.

## Not known yet

- What the veil and the station cost in the browser, in Low and in Standard.
- The branches that wait for the fifth (trees, interiors, own heads, passers-by with doors) are not in this count. They come after the merge, one at a time.
- `main` goes on: side A has announced a landing for today, with `person.vert`, `gbuffer.vert`, `gbuffer.frag` and `weather.glsl`. Count again on the day.
