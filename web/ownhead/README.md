# Players' own heads in the page

- `headmath.wasm`, `headmath_wasm.js`: `src/headmath.cpp` of the engine, built by `tools/person/own/headmath.sh`; `headmath.js` calls it, `../headworker.js` does so in a worker, `../headcook.js` is the page's side of that worker (`cooker()`, `parseCooked()`) and the engine's (`headCook(Module)`).
- `look.js`: the renderer of the door; how to use it stands at its head. `look_shaders.js` and `look_tables.js` are made by `tools/person/own/look.py` out of `shaders/` and `assets/person`: run it again after changes to `face.*`, `strand.*`, `skinlight.glsl`, `ownscatter.frag`, `door*`, `camera.glsl`, `frame.glsl`.
- Beside them at run time: `face.bin`, `skin_n.jpg`, `fine_0eye_n.jpg`, `fine_1hair_n.jpg` of side A's `assets/person/face` (not kept here). `tools/web_build.sh` puts them into the site, the pores at half their size, and says so where they are missing; then `makeLook()` fails and `portrait.js` draws as before.
- `web/test/look.mjs` draws files of heads on bodies and writes pictures.
