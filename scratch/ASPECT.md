# Brief for one ASPECT of the whole place (read BRIEF.md first for set-up, queue, commits and house rules; this file wins where they differ)

The owner asked for helpers that each improve a single aspect everywhere, instead of a single building. You own the aspect named in your prompt, over all of campus and the streets around it. Others own other aspects and textures at the same time, so touch only what belongs to yours.

S=/tmp/claude-0/s/948675706019/scratchpad

## Way of working
1. SURVEY without rendering (rendering is the scarce thing; a turn in the queue can take 20 to 30 minutes). Look at the film: `$S/T0.jpg T1.jpg T2.jpg` (every 16 s), `$S/all/f_%04d.jpg` (every 2 s, second S = file S/2+1), and film|ours pairs in `$S/full/sheet0..11.jpg` and `$S/full/SSSS.png` (made before the latest merges). Photographs: `$S/refs/*`, `$S/loc/img` with captions in `$S/loc/list.txt`. List every place where your aspect shows, and rank the faults by how much picture they spoil: big and often seen first.
2. MEASURE sizes: `$S/tri.py` (triangulate from two solved frames, drop a pixel on a level), `tools/video_match.py size`, things of known size in photographs. Solved cameras: `$S/poses_pool.json` (290 frames). Lidar ground: `$S/furnald/gnd.npy`.
3. BUILD models in Blender scripts or C++ and look at them alone first: a Blender preview of a model needs little time and no turn of the engine. Batch your engine renders: many views in one `--shots` list, with a copy of your own binary, instead of one picture at a time.
4. COMPARE at the same 6 to 10 seconds of film all the way through; `python3 tools/video_match.py rank OUTDIR SEC ...` before and after. Seconds after 1000 are now lit by a timed blue-hour light automatically.
5. Commit after each improvement; merge origin/main about once an hour (it moves quickly; after a merge re-run `cmake -S . -B build`; when assets/world/* conflicts take either side and cook again).

Prefer a new file of your own (`src/area_<aspect>.cpp`, `tools/blender/<aspect>.py`) to edits spread over others' files; where you must edit a building's file, keep the edit small and local. Repeated things are instanced prototypes with levels of detail. No people. No tents, canopies, scaffolding (owner's wish). CC0 sources only; never copy pixels of film or photographs into assets.

## Report (short)
Branch and last commit; faults found, fixed and left (with place and second); measured sizes against ours; `$S/<aspect>/final_*.jpg` as film | before | after; anything outside your aspect worth fixing. About two hours; stop when what is left is small.
