# Telephones and tablets

The world of the telephones is tier 0 (`src/quality.cpp`). No telephone and no Safari had run any of this when it was written (28 December 2026): everything called measured comes from Chromium pretending to be a telephone on a server without a graphics card, which tells bytes and behaviour, not speed.

## Trying it on a real one

1. **What does it hold?** `web/dev/probe.html` is one file that needs nothing else; `tools/publish.sh` leaves it out on purpose. Put it at a private address with https. One button, about a minute; if the telephone ends the page, open it again and press "Go on". "Copy the result", and add which telephone it is. The line `both` sets the budget: 416 MB in the page and so much on the card beside it. `growing, ms` tells whether the browser copies its memory at each step: then the numbers grow with the size.
2. **The campus itself**: `TIERS=0 tools/web_build.sh`, `tools/publish.sh --tiers 0 --out build-web/publish-phone`, both folders at a private address; then `?check=1` and `?fps=1` for ten minutes. `?fine=0` and `?fine=1` choose between the two sizes of the picture.

## What a telephone gets that a computer does not

All of it hangs on `gPhone` (`web_phone`, called by `web/loader.js` before `web_start`) or on thumbs; on a computer both are off.

- **An even 30** (`src/hold.cpp`): the goal is 30 from the start. What is left of the time goes into pixels, up to every one that is shown, never into the reach of the next tier, whose pieces would take memory.
- **More pixels for quick ones**: if the trial (`web/tier.js`, `quick`) says that the larger picture would take less than 16 ms, a telephone shows 884 x 1917 and draws 548 x 1188 at least, in place of 688 x 1491 and 426 x 924; a tablet up to 3 million. It is remembered with what ran well, and forgotten when something has failed.
- **Memory**: `HEAP_PHONE` (448 MB) are taken in one step before anything else, in place of nineteen small ones (a sky read back at dusk still made it one more, 470); floors and walls are there within 130 m (230 elsewhere).
- **Upright** the view opens until 42 degrees lie across, to 80 of height at most (`fovOf` in `src/main.cpp`).
- **Buttons**: map (`web_map`, `web_map_at`; one finger draws, two make it larger, a tap chooses), long lens, crouching.
- **Put away and back** (`web/back.js`): the place is written down every two seconds. Thrown away behind other apps, the page goes on there without a question and with the same detail. Ended while somebody looked, it comes back with less, twice in half an hour, then it waits at the door. A card lost behind other apps does not count.
- **The screen** stays on for three minutes after the last touch (`web/awake.js`).

## What was measured (28 December, `web/test/phone.mjs`, Chromium pretending, upright 393 x 852 at 3)

| | page in use, MB | card, MB: pictures + buffers |
|---|---|---|
| at the gate | 225 to 232 | 341 to 354 + 442 to 466 |
| fifteen seconds later | 242 to 308 | 376 to 389 + 447 to 478 |
| Low steps, Butler, Broadway, everything come | 411 to 418 | 394 to 399 + 464 to 499 (at most 920) |

105 MB before one enters, 107 to 110 fetched at the gate. The aim of 400 MB in the page is not reached: the copies by squares, below, are the next 75. The buffers count by the calls of WebGL; what a driver takes besides is not in it.

**Shadow maps of 16 bits** (all devices, `RULER` in `src/sunmaps.cpp`): each map has a ruler of its own, 440, 440, 900, 2400 and 2400 m. Counted at tier 0 with nine layers: 28 MB in place of 56; with the sun under way reckoned 46 MB less on a telephone, 117 at Standard, 226 at High. `SHADOW32=1` draws the old ones, natively and only with `LOOKS=all`: without it the native program has the four cascades that follow the view, and those keep 32 bits. Compared: eleven views at tier 0 (mean difference at most .25 of 255), six at tier 2 (.35), a walk, and the sun under way standing and sprinting (.76, of pictures packed as JPEG).

## Opening in stages

`tools/publish.sh --open none|tablets|new|all` (`PHONES` in `web/config.js`, 0 to 3). `new` lets in telephones that are quick enough by the trial. From the stage that lets a device in, one that is too weak (no way to draw into light, 3 GB of memory or less where the browser tells it, fewer than 24 pictures a second by the trial) is told so before anything big is fetched, with "Try anyway". On a computer `?open=1` tries a stage.

## Phones 4 and 5: the exact change, for the common cook

The owner has allowed a softer first 3 to 5 seconds (28 December). Of the 105 MB before one enters 41 are the pieces of the first picture. The largest blocks, MB to fetch: `world` 16.1, `maps` 8.8, pictures of materials 7.3, `people` 5.5, light of the sky 5.5, `life` 5.1, `walk` 3.5, `seen` 2.7, `plants` 2.7, `nav.bin` 2.1.

**First what nobody sees.** The engine takes the lightest version of a thing first already, but the versions lie together in packs, and it waits for whole packs: in an upright view 51.2 MB unpacked, of which the first picture needs 19.2 (1979 versions). Laid into packs of their own that is some 16 MB to fetch with the squares, in place of 41 (reckoned from the measured share). `docs/img/phones_first_256_512.jpg`: materials 256 wide on the left, 512 on the right, the first view upright. With everything below it comes to about 43 MB, with brotli to about 37 (reckoned), not to 32.

**4. The first picture.**
- `tools/web_build.sh`, the line with `gate_view`: for tier 0 `--size 430 930` and a view of 80 degrees in place of `62` and `--size 320 180`. This half costs nothing that is seen, but who holds the telephone sideways waits a little for the sides. `faced()` in `src/nearby.cpp` takes everything within 75 degrees to either side (1.31): for an upright picture `min(1.31, half the width + .35)`, from the camera, both here and while the list is made.
- `Renderer::stepNearby`: while `last == 1` in `web_step`, `must` for a thing only for the lightest version that `showThing()` can stand in with; the finer ones are asked for in the same turn but nobody waits. `needed()` then writes the lightest first. This half is the plainer one.
- `tools/web_bundle.py`, `sets[near0]`: the pieces of the list in packs of their own (`write(..., True)` over the list, then the rest).

**5. The blocks in two halves** (`Cook::late` and `Cook::lates` in `src/cook.cpp`, `cooked()` in `tools/web_bundle.py`).
- Late without a loss: `nav.bin` (2.1 MB; `Others::begin` in `src/online.cpp` must take it later, until then logged-out characters stand still, and `on_wake` has to wait for it).
- Late with one: the mirror map, plants beyond the first square, clothes other than one's own, ground and sight beyond 200 m. Each is written by one call in `Cook::block`; each needs a block name of its own behind `OWN` and a reader that can do without.
- `walk` within 90 m in place of 220 (`gWalk`), the rest in the parts of `walkfar`, which `walkNear` brings already.
- Pictures of materials 256 wide first: `pictures(size)` once more with 256 as `pictures256` in `index['tiers'][0]`, `pictures512` in `index['later'][0]`; `loadLayers` with `GL_TEXTURE_BASE_LEVEL 1` until `loadLayerBit` has brought all layers.
- The copies by squares of 128 m, for the memory (75 MB): `copies0` to `copies3` by square in place of by kind; `Renderer::group` and everything that walks through `world->inst[k]` then has to know that a range may be out. Of all this the largest work, and only worth it if the probe says that the page is the limit.

## Is every wall still there after the thinning?

The cook looks itself, at every tier (`gone()` in `src/cook.cpp`): places on each face of a square as it was are looked for in the lighter one, facing the same way and of the same material. What has gone, or lies farther off than it may, is held by its corners and the square is thinned again; if something is still missing in the end, the cook fails and names the square, and that world must not go out.

- `COOKLOST=1` also prints what each square would have lost: square metres, how much of it is a hole (nothing within 15 cm), and the largest face with where it looks.
- `COOKLOST=2` mends nothing, so it has to fail: that is how to see that the check still works. On 28 December: tier 1, 136 square versions, ended with code 1.

Measured on `cooked3`: tier 0 had lost 366 m² in 149 square versions, of which 67 m² were holes; tier 1 482 m² in 136, of which 72 m² were holes, nearly all pieces of less than 1 m² in the outermost squares. The rest was ground that had moved a few centimetres more than it may. In 18 pictures at tier 1, five of them straight in front of the largest faces, no hole was to be seen before or after.
