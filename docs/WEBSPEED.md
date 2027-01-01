# The web version: where the time goes, and what was done about it

31 December 2026, branch `help/webfast`. **Nothing of this is online.** There was no graphics card, no freshly cooked world and no linked web engine at hand, so no whole start was timed again. Each saving says how it was found:

- *measured*: this part alone, timed here (in node or in Chromium, four busy cores, no graphics card)
- *docs*: timed earlier over the whole start (`docs/START_STAGES.md`, `docs/DOOR_HANDOVER.md`), with the processor drawing
- *reckoned*: bytes divided by the line, or parts added up. Not timed

## From the click to the first picture (Standard)

| | first visit | the form took 45 s (10 Mbit: 130 s) | second visit |
|---|---|---|---|
| 50 Mbit | 27.7 s | 1.5 s | 17.4 s, .8 s after the form |
| 10 Mbit | 75.6 s (after 45 s at the form) | 4.1 s | |

Docs; other runs at 0 s at the form: 107 s at 10 Mbit, 22.6 s at 50 Mbit. Real machines: Mac M5, Firefox, Standard 13.4 s for 157 MB; the same Mac, Chrome, High 36 s. **There is no number from a Windows laptop or a telephone.**

In order: page and scripts, list of the world, engine and helpers' module, then some 120 to 145 MB for the first picture, and beside that the programs of the card (asked for first, made beside the page) and the unpacking. Up to 50 Mbit the line sets the pace nearly to the end; then come about 1.4 s of engine, 1.29 s of them in one step, "Opening the gate". On a quick line or a second visit unpacking and that step count most.

What comes before the first picture, MB: squares far away 27, packs 20.5, pictures 22, people 13.9, light 12.8, ground 11.3, maps 5.4, the rest under 4 each.

## The biggest items

| | item | what it costs | saving | how known | state |
|---|---|---|---|---|---|
| 1 | Things that nobody sees from the gate were waited for | 147 files, 11.5 MB | 9 s at 10 Mbit, about 1 s at 50 Mbit | docs, on an older world | done; **needs a count of the next world**, see below |
| 2 | The light was unpacked in the page's own thread | about .7 s of the 1.29 s step | some .7 s on a machine like this, less on a quick one; the page does not stand still meanwhile | parts measured, sum reckoned | done, needs a new bundle |
| 3 | The light in fewer bytes | 2.4 MB | 2 s at 10 Mbit, .4 s at 50 | bytes measured, time reckoned | done, needs a new bundle |
| 4 | The list of the world was asked for only once the scripts ran | a pause at the very beginning | .9 to 1.6 s here at 80 ms to the server; most of that is this machine's slow WebGL, so less on a real card | measured, mock world | done |
| 5 | Pressing pictures for the card | a layer of 1024: DXT 57 ms, 79 with gloss; telephones (ETC2) 116 with heights, 254 with gloss | about half: DXT 24 and 40 ms, ETC2 42 and 57 (the old ones beside them 50, 89, 129, 134: this machine is busy), the same bytes | measured in node; seconds of a start not | done, needs a new engine and module |
| 6 | Only three helpers, however many cores | unpacking on quick lines and second visits | up to two fifths of that part from 10 cores on | reckoned | done |
| 7 | GTX 1050/1650, small Quadros, RX 560, Radeon Pro 4xx/5xx began at High | 2.5 GB of a card with two to four | no fewer seconds: a start that fits | reckoned | done; the trial still lifts a quick card |
| 8 | The finest bodies of people lie in `people.blk` | 7.5 MB before the door | 6 s at 10 Mbit | reckoned | open: cook and engine must split the file |
| 9 | The engine is compiled from bytes, not from the stream | 10 to 50 ms for another module of 2.5 MB, first or fifth visit | little | measured, but not with our engine | left alone |
| 10 | The engine is packed with deflate, not brotli | some tenths of a MB | under half a second at 10 Mbit | guessed | open |

Already right and left alone: programs are made in parallel and asked for first; all scripts of the page are named at its head (two were missing, mended); nothing is drawn in a hidden tab; what comes later is unpacked by helpers and handed in small steps. Telephones keep three helpers and Light.

Not looked at: stalls over 50 ms while walking. That needs a linked engine and a real card (`web/test/steady.mjs`, `worst.mjs`).

## Marks for what nobody sees (item 1)

`tools/web_bundle.py` reads `assets/world/unseen0.txt`, `unseen1.txt`, `unseen2.txt`: name, content, pixels. There is none yet, and then the door waits for everything as before. Every cook numbers its packs anew, so a mark counts only for a file with exactly the content that was counted. To make one after a cook:

1. `git apply docs/world/first_picture_count.patch`, build, count as `docs/world/first_picture.md` says, take the patch back out.
2. `python3 tools/door_marks.py --table COUNT.csv build-web/cooked1 > assets/world/unseen1.txt`
3. Bundle again; it prints how many files and MB stand behind the door. Look at the first picture by day, at night and in May: the shadows and mirror images of unseen houses are not in the count.

## Going live (the owner decides)

1. New engine and module (`tools/web_build.sh`), new bundle (`tools/web_bundle.py`), with a count if item 1 is wanted.
2. `web/test/`: `light.mjs`, `press.mjs`, `loader.mjs`, `layers.mjs` against the version before, `first.mjs`, and a look at the pictures.
3. Measure the start again with `web/test/first.mjs` at 10 and 50 Mbit, and `?check=1` on a Windows laptop with a small card.
4. `tools/publish.py`; the big files first, then the page (`docs/HOSTING.md`).

Items 4, 6 and 7 are only the page and need no new world.
