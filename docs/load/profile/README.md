# Which function takes the page's time?

Compile the engine with names: in tools/web_build.sh give the last link of build-web/engine.js `--profiling-funcs` (do not commit it), and bundle.

- At rest, 15 s after everything is there, 20 s long: `PROF=20 NODE_PATH=... node docs/load/profile/quiet.mjs OUT SITE PORT TIER 200 1`; it prints the number of pictures. Two of them against each other, ms a picture, function by function: `python3 docs/load/profile/quiet.py NEW/prof.json OLD/prof.json PICTURES_NEW PICTURES_OLD`
- The longest single calls after the door: `PROF=40 node docs/load/profile/lumps.mjs OUT SITE PORT TIER 50 1`, then `python3 docs/load/profile/lumps.py OUT/prof.json`

Drawing calls do nothing in both; for a loader without files in parts (before 28 December) take `, cut` and `, part` out of the line with `add([path`.
