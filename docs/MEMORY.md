# Main memory at the start

What the native program needs while it builds its world, what was done about it on 31 December 2026, and what is left.
Print it with `PASSTIME=1` (one line after each step: now, and the most so far). `NOSTOW=1` turns the packing described here off, for comparing.

## Measured

Campus without the city (`--city 0 --tex 512`), software card, MB now (most so far). The first two rows come from two runs one after the other, before and after; the rest from an earlier pair whose "after" did not yet have the last changes to the lists of the walls.

| Step | Before | After |
|---|---|---|
| World built, doors opened | 5025 (6380) | 3077 (4801) |
| Walls for walking | 6241 (7149) | 3714 (5167) |
| Models sent | 5344 (8289) | 4747 (6393) |
| World sent | 6204 (8894) | 5747 (8187) |
| Ready | 6121 (8894) | 5661 (8187) |

So before anything goes to the card: 40 per cent less at rest, 28 per cent less at the peak. The aim of 40 per cent is **not** reached at the peak.
Building took 110.6 s before and 112.3 s after in the one pair, 83.1 and 78.3 s in the other, on a machine that others used too: a quicker start is **not** shown.
The whole city was measured with the first two rounds only: 6730 (7842) before, 5777 (6839) after the walls for walking. Both runs were ended for lack of memory while sending to the card.

## Is it the same picture?

**Not proved yet.** Alike before and after: triangles for walking (20,432,768), seats (778), places for birds, falling leaves, plants for bees; 400,000 rays against packed and plain walls; every packed plant after unpacking.
Different in the one pair of runs that reached this step: squirrels, 46 trees of 36 kinds before and 44 of 34 after. The cause is not known.
The pictures of ten places exist only for "before"; the run for "after" was ended for lack of memory.

On a computer with a graphics card, what is sent to the card leaves main memory. In a container with the software card (llvmpipe) it stays in it: everything after "walls for walking" is therefore larger here than for a player, and the numbers above it are the ones that count. On a Mac both are one memory.

## Where it goes

Whole city, before, from a record of every allocation (sizes as asked for; 1 MB = 2^20 bytes).

| Item | MB | When | What can be done |
|---|---|---|---|
| Trees and plants, three levels each, plain | 1750 | from planting until the card has them | **Done**: packed to the last bit (`src/stow.cpp`), 776 MB; opened one at a time by whoever looks at them |
| Still world: corners and indices | 750 used, 1160 reserved | until sent to the card | Stays: nearly every step reads it. Same corners twice are only 2.7 per cent, not worth a step |
| Walls for walking (23.4 million triangles, 10.9 million boxes) | 1290 | for good, when somebody walks | **Done**: corners once per block of 16384 triangles (`Bvh::slim`), 748 MB, every ray answers as before. The edges have to be rounded before they are used (`slimTri`), and both ways go through one piece of code: under `-ffast-math` two copies of the same code round differently |
| Making those walls: boxes, order, lists | 2000 more | for some seconds | **Done in part**: each list goes as soon as it is used |
| Which faces touch each other (`settleTies`) | 1200 | near the end of building | **Done**: a quarter of the squares at a time |
| Edges of the ground (`buildBorders`) | 760 | for some seconds, at the highest moment | **Done**: trees and plants lie packed meanwhile; the step does not look at them |
| What stands round the 52 houses with interiors | some hundred | while the doors are opened | **Done**: in two halves. Eight houses at a time cost 9 s more at every start and was taken back |
| Freed memory that the C library keeps | 300, up to 1200 with packing | after each large step | **Done**: `giveBack()` after packing, building and walls; on a Mac by `malloc_zone_pressure_relief` (compiles, not tried) |
| Interiors | 350 | for good | Open: only the rooms near the walker |
| Loaded models | 260 | until sent | Open: read one after another while sending |
| Coarse far world: lists of what is sent already | some hundred | while sending | **Done**: gone before the coarse one is made |

## Should the program start from a cooked campus?

`--cook DIR TIER` writes the finished world, `--cooked` starts from it. Main memory would then be about 0.6 to 0.7 GB (measured with the VR program, which starts so), because nothing is built.
Recommendation: **not by default yet**. Keep building (or the kept world of the last start), and start cooked by itself only where a folder `campus` lies beside the program. Reasons:

- Somebody has to cook first, and cooking needs the full memory of a build. It helps a computer with 8 GB only if the cooked folder comes with the program (about 2 GB).
- Tiers 0 to 2 would look different: places and colours are rounded (half a pixel at most), and what is far is loaded as one comes near. Tier 3 is the world as it is, but has no loading by distance, so the card needs as much as now.
- Missing for tier 3: squares and distances for loading (the tables end at tier 2), and walls for walking beyond 230 m from the walker.
- The switches for comparing (`slim`, `order`) do not work on a cooked world.

## From the built world to the first picture

Campus without the city, software card (all of it in main memory there; on a PC with a card only what is marked with * stays in main memory, on a Mac all of it counts).

| What comes on top | MB | Idea |
|---|---|---|
| Models: corners and indices on the card | 2035 | The largest single item. Models that stand nowhere near need only their coarse levels: load the finest level by distance, as the cooked world does |
| Textures | 880 at `--tex 512`, 1960 at 1024 | Choose 512 by itself where memory is short; it is seen, so it has to be said |
| Still world: corners, indices, corner numbers | 900 | |
| Indices sorted by class of material, coarse copies | 270 and 130 | 16-bit numbers inside a piece would halve them |
| * Lists of the still world and the card's copy side by side while it is sent | 1100, for a moment | **In the program; not compared with and without yet.** In a world cut to 150 m round Low the peak (7.4 GB) is now reached while building, not while sending (4.3 GB once it is with the card): slices of 8 MB, each given back at once (`stillAway`, `src/gl.cpp`); freed pieces of the models handed back after every fourth group. `NOSLICES=1` turns both off |
| Grass, edges, ground cover | 990 | |
| From "ready" to the first picture | 2500 | Not taken apart yet: shadow maps, picture buffers and compiled programs of the software card. Look here first in a container; it says little about a real card |

## What is left

- The highest moment is now the making of the walls for walking. Building them for squares of the city one after another would take another gigabyte off it, but changes the order of the boxes, so sameness has to be shown by rays and not by checksums.
- The kept world (`src/kept.cpp`) holds the trees packed too, so its file is smaller and is read without unpacking.
- In a container, files in `/dev/shm` count in the same limit as the program. A run that dies there with exit 137 did not necessarily use too much itself.
