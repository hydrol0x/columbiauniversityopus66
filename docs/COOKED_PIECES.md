# How the cooked world is cut, so that a small change stays small

Whoever comes back to the page fetches only what has changed: every file carries a sum of its content in its name (tools/web_bundle.py), and the browser keeps what it has. That helps only if a moved tree leaves the bytes of everything else alone. This page says what that asks of the cook (src/cook.cpp), and how to try it.

## Rules

1. **Nothing goes by "how many came before".** Where a pack, a square's stretch, a part of the ground or a long row ends is told by the thing itself: by a sum of its name or of its content (`ends1`, `Ark::row` with `stretch`, `cuts()` in tools/web_bundle.py). One thing more changes the piece in which it lies, and none after it.
2. **Nothing goes by the order of building.** Corners are joined by their exact places, sorted; triangles begin at the corner with the smallest number; equal things in a sort need a rule that decides between them. A hash table is never walked to write something down.
3. **What is strewn draws its numbers from its place** (`rngAt()` in src/core.h), never from one stream for the whole ground: leaves, twigs, crumbs, papers along the kerbs. With one stream a tree at one end of the campus moves every leaf behind it.
4. **Memory that is written down is clean.** Gaps in structures are emptied (`clean()` in src/cook.h), members have a first value.
5. **Pieces are neither large nor many.** Large files are cut into about 700 KB before they are packed: a bench more in a piece of 3 MB makes 3 MB new.
6. **The same kind of program everywhere.** Compiler, processor and mathematics decide the last digit of a number, and with it the names of thousands of files. `cmake -DARCH=morningside-1` builds the program for cooking: the flags of the world of 28 December 2026 written out (CMakeLists.txt; it wants a processor with AVX-512), so that what did not change keeps its bytes wherever it is cooked. Without it (`native`, as every world up to that one) only the same kind of processor gives the same bytes. Each tier says in `made.txt`, and `world.json` under `made`, with what it was cooked. Seen on 28 December: the flags that `native` had chosen on one Intel server (2.30 GHz, rocketlake to gcc 13.3) written out in place of `native` give the same bytes on another (2.10 GHz, sapphirerapids), for `world.blk` and `walk.blk` of the first cook. `gcc -march=native -E -v - < /dev/null` names them. `--far` draws pictures to judge by, so the graphics driver counts there, too; and the packed files need the same zlib, Pillow and libwebp, and zopfli on both sides or on none.

## What the first picture waits for

`Renderer::gateLists` goes through the year in steps of 14 days, at noon and in the evening, from the view of somebody who has just come in, and writes down which pieces the engine waits for, and which versions of which things (`gate.txt`, `gate.txt.things`). The second list, kept as `assets/world/gate0.txt` to `gate2.txt`, tells the cook what to lay into packs of its own. When it is out of date nothing is wrong, the first picture only waits for a little more than it needs; tools/web_build.sh says so.

## Trying it

`NUDGE=tree:0,-140,1.5`, `NUDGE=lamp:30,-140`, `NUDGE=bench:-20,-150,.1` or `NUDGE=front:-62.2,-20,52,0` before `--cook DIR 3` makes a world with one small change. `python3 tools/cook_diff.py OLD NEW` says block by block what is new. `COPIESTO=FILE` writes down all copies of things, `python3 tools/copies_diff.py A B` says which of them moved, and how far from the change: when that is farther than a crown is wide, something goes by a common stream or by an order.

## What it came to (28 December, world of 118047543)

MB that somebody fetches anew who was here before, squares and packs of the whole neighbourhood included, far squares not:

| change | Standard before | Standard | High before | High | telephones before | telephones |
|---|---|---|---|---|---|---|
| the same world cooked twice | 34 | 0 (4,432 files, byte for byte, far squares included) | | | | |
| one tree 1.5 m aside | 253 | 42 | 291 | 48 | 194 | 39 |
| one lamp more | 106 | 6 | | 7 | | 6 |
| one stone on a house front | 131 | 3.5 | | 3.5 | | 3.2 |

Empty fields were not measured. The lamp and the front are without the squirrels' trees (1 to 11 MB more in that trial), whose cause was mended afterwards. A chair in a room changes that house's own pack, before as after.

MB before one enters, the pieces of the first picture on the date that needs most included, the light of the hour not: telephones about 109, now 60; Standard about 142, now 92; High about 152, now 99. The old numbers are put together from measured blocks.

The names and sizes of all its files: `docs/world/blocks_118047543.txt`. A cook takes 25 minutes here when a fifth of the far squares change (`build-web/farkeep` keeps the others), the lists of the first picture 20 more, packing 3.
