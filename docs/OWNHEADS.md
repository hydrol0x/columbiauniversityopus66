# A player's own head from one photograph: the parts and what they hand to each other

Goal, in the owner's words: "it needs to look almost 1:1 to the uploaded picture/person". Measured: who sees one character and six photographs names the right one in at least 95 of 100 cases close by and 80 at 5 m, over all skins and all hair; who sees photograph and character side by side says "the same person" for nine of ten.

Two pieces of work at the same time, on branches of their own from `claude/own-heads`:

- **page** (`claude/own-heads-page`): photograph -> head, in the browser, on the player's own device: `web/ownhead/*`, the door (`web/avatar.js`, `menu.js`, `portrait.js`), server (`server/src/check.js`: new format).
- **engine** (`claude/own-heads-engine`): head -> picture on the campus, natively, in the browser, on Windows, see the end of this page: `src/ownhead.*`, `headhair.*`, `ownskin.*`, `shaders/face.*`, `skinlight.glsl`, `ownscatter.frag`; and the head maths as one C++ file without GL (`src/headmath.*`) that the engine and a small wasm for the page both contain.

## The file: "HEAD", version 2

**Proof that both halves read the same**: `tests/ownhead/say.sh` lets the page's reader (`web/ownhead/test/say.mjs`) and the engine's (`HEADTEST=1 build/morningside FILE`, `src/headsay.cpp`) print one table of `tests/ownhead/sample.head` and `strands.head`, heads of numbers and nobody's; the two texts have to be equal. `web/ownhead/test/file.mjs` does the same with numbers thrown by dice and with `headfile.py`. Whoever changes this section changes `file.js`, `headmath.cpp` and `headfile.py` in one commit and makes `sample.head` anew (`node web/ownhead/test/sample.mjs tests/ownhead/sample.head assets/ownhead/shared/face.bin`).

**The mean head is part of the format**: `assets/ownhead/shared/face.bin`, our own copy, never replaced.

**Switched off** by `HEADS` in `web/config.js` (`tools/publish.sh --no-heads`; on one's own computer `?heads=0`): the door makes a face the older way, and who has a whole head already is shown by their look.

Little endian. `"HEAD"`, u8 2, u8 body, u16 number of parts, then for each part: 4 letters, u32 offset (from the start of the file), u32 length; then the parts. Unknown parts are skipped, missing ones have a usual value. An old `"FACE" 1` goes on working beside it. At most 400 KB in all; the server takes 512. `src/headmath.cpp` reads it, `tools/person/own/headfile.py` writes and reads it as well: where this text leaves something open, those two count.

*Packed*: a zlib stream (`CompressionStream('deflate')`). *Planes*: numbers of several bytes lie with all their first bytes first, then all second ones, and so on, for x, then y, then z. *Differences*: each number less the one of the corner before (the first less 0), wrapping round. *Corners*: the 10,679 of the finest range, in the order of side A's `face.bin`. Places are those of `face.bin`: the walker's body, metres, x ahead, y to its own left, z up. Pictures are JPEG, square, sides a power of two (one decoder gives the same everywhere); row 0 is v = 0.

| Part | What | Bytes |
|---|---|---|
| `MOVE` | how far each corner lies from the mean head | packed; i16 x 3 in steps of .05 mm (at most 1600), differences, planes |
| `TONE` | colours and the pivots of the eyes | 44 bytes: u8 x 18 sRGB: skin in the middle of the face, hair, brows, iris at its rim, iris round the pupil, skin for neck, arms and hands; u16 0; f32 x 6: middle of the own left eyeball (y > 0), of the right one, metres |
| `COLR` | colour of the skin without light, in side A's picture places | JPEG, 1024 (512 to 2048) |
| `FOLD` | red and green: slope across and along, 128 flat; blue: gloss against the pores' own, 128 as they are | JPEG, 512 |
| `THIN` | how much light goes through the skin (255 as thin as it is, 0 none) | JPEG, grey, 256; optional |
| `OPEN` | how open to the sky each corner is, how thick the flesh is there (of 25 mm) | packed; u8 differences to the mean head's (wrapping), all of the first, then all of the second; optional |
| `LIDS` | what this head's shapes need beside those of the mean head | packed; u8 how many; each: u8 number of the shape (as in `face.bin`: 0 eyeBlinkLeft, 1 eyeBlinkRight, 2, 3 mouthSmile, 4 jawOpen), u8 step in .01 mm, u16 n, n x u16 corner, n x i8 x 3 way, **added** to the mean head's shape. The two blinks are first multiplied by how wide this head's eyes stand open against the mean head's (`Head::lid`) |
| `HAIR`, `BEAR`, `GLAS` | free corners, see below | |
| `KIND` | for the choices by hand at the door and for far away | 8 bytes: u8 1; u8 nearest ready hair (0 to 63, the list HAIR in src/ownhair.h, 0 to 15 today; 255 none); u8 build (0 to 7, as `body`); u8 beard (0 none, 1 stubble, 2 moustache, 3 short, 4 full); u8 height x 100; u8 width x 100; u8 form of the hair (0 none or shaved, 1 short, 2 medium, 3 long, 4 round curls, 5 tied, 6 headscarf, 7 turban, 8 cap); u8 glasses 0 or 1 |

**Free corners** (`HAIR`, `BEAR`, `GLAS`): 32 bytes, then the packed corners, the picture's colour (JPEG, up to 1024), its coverage (JPEG, grey, any size up to 1024).

| Offset | |
|---|---|
| 0 | u8 1; u8 flags: 1 cloth instead of hair (headscarf, turban, cap), 2 nothing of the body's cap or hood goes over it, 4 it does not swing; u8 kind (0); u8 how much the frame is metal |
| 4 | u8 x 3 sRGB: colour of the frame; u8 density of the lenses (0 clear), u8 x 3 sRGB their colour; u8 0 |
| 12 | u32 length of the corners unpacked, u32 packed, u32 of the colour, u32 of the coverage, u32 0 |

Unpacked: u32 x 6: corners and indexes of the near range, the middle one, the far one (at most 22,000, 2,000 and 500 triangles, 65,535 corners a range; glasses 1,500, 200, 40). Then for each range: place i16 x 3 in steps of .05 mm from (0, 0, 1.6), differences, planes; slope i8 x 2 octahedral (all x, all y); the way the strand runs, the same; place in the picture u16 x 2 of 65,535 (u: differences, planes, then v); u16 corner of the finest range it grows from or lies on, differences, planes; u8 what it is (0 a shell, 1 a card of strands, 2 solid: the frame, 3 a lens); u8 how open to the sky (255 free: deep under other hair it is small, this makes the depth of the hair); tint u8 x 3, all red, all green, all blue, each as the difference to the corner before: a factor on the picture's colour in linear light, 128 = 1 (each lock gets the colour the photograph has at its place; glasses: 128); then the indexes, u16, differences, planes.

**Strands** (`HAIR`, `BEAR` when it is hair; form 2 in the first byte): the same 32 bytes (metal, frame, lens and both lengths of pictures 0), then packed guide strands and no picture. The engine dresses them (`src/headgrow.cpp`) with one drawn sheet of strands, so that all three ranges come from the same guides. Unpacked: u16 how many guides (at most 4,000), u16 how many points in all (at most 40,000); then for every guide, one kind of number after the other: u8 type, u8 points (2 to 64, root to tip), u8 width of the lock (.2 mm), u8 how far it bends (.1 mm), u8 how long a bend is (.5 mm); then for all points x, y, z (i16, steps of .05 mm from (0, 0, 1.6), each as the difference to the point before, the first of a guide to the first of the guide before; all low bytes, then all high ones), then red, green, blue (u8 sRGB, differences in the same way): the colour the hair is to have in even light.

| Type | | Dressed near by as |
|---|---|---|
| 0 | a lock of straight or waved hair | several cards that keep together |
| 1 | a corkscrew | ribbons wound round the guide |
| 2 | a tuft of tight coils | two crossed cards of coils and, where the bend is not 0, a small coil |
| 3, 4 | a loc, a braid | a round body with its own twist |
| 5 | fine short hairs: hairline, nape | one narrow card, near by only |
| 6 | hairs of a beard | narrow cards |

Form 1 (free corners) remains for headscarves, turbans, caps and glasses.

**Limits**, for the server too: at most 16 parts, none empty, no gaps (parts begin at a multiple of 4, up to 3 bytes of 0 before them) and no overlap, 512 KB in all, the numbers of corners and triangles above, pictures at most 1024 on a side (`COLR` 2048). Unknown parts are dropped, not refused.

The colour of the hair's picture, times the tint, is the colour the hair is to have in even light, not the colour of a single fibre. A slope points away from the head, also on cards. What hangs below the jaw is moved by neck and chest and kept out of the clothes by the engine: the file gives the hair as it would hang without clothes.

For the page: `tools/person/own/headmath.sh` builds `src/headmath.cpp` into a small wasm for its worker.

### The light head

What is seen of somebody from some six metres on, in at most 50 KB (twelve test heads: 35 to 48, 42 on the average) instead of some 280. The door makes it on the player's own device out of the finished file (`hm.lite(file)` in `web/ownhead/headmath.js`, `src/headlite.cpp`; 25 to 80 ms native, 55 to 190 in a browser). It is a `HEAD` 2 like any other, without a range for near by (`Head::near` is never asked for: `Place::light` in `src/ownhead.cpp`):

| Part | What | Bytes |
|---|---|---|
| `MOV1` | in the place of `MOVE`: how far the corners of the middle range lie from the mean head; the others go with the three nearest of their kind | packed; i16 x 3 in steps of .15 mm (at most 534), folded (2v, or -2v - 1 below nought), differences, planes |
| `HAIR`, `BEAR` | u8 3 in front: not the locks but the very corners that the whole head's middle and far range have, dressed | places in millimetres, slopes and strands in 31 x 31 steps, colours 5 bits, openness 4: `hairs()` |
| `LEAN` | slope and way of the strand of those corners of the two farther ranges for which what the triangles of the known corners give is wrong by some eight degrees or more (on the brow ridge up to 65) | packed; 10 bytes each, planes: u16 corner, counted from the first of the middle range, u32 slope, u32 way, as in `Skin` |
| `HUNG` | the shade that long hair throws on neck and jaw, which is reckoned from the locks: `curtain()` | packed; u8 x 576: 24 rows of a centimetre from 1.40 m up, of 24 places round the neck |
| `COLR` | 256 wide | JPEG |
| `TONE`, `KIND`, `GLAS` | as in the whole head; glasses and cloth without their near range | |

**When which** (`src/ownonline.cpp`): the page hands over either file with `_on_head(id, file, length)`; the light one first. Twice a second it asks `_heads_near()`, i32: how many, then the numbers of the players shown by a light copy who are nearer than 6 m, the nearest first, at most one more than are drawn from the whole file at once (1, 3, 4 by tier). For those it fetches the whole file and hands it over the same way. The engine keeps the light copy beside it, goes on showing what stands until the finest range is worked out, and beyond 9 m gives the whole file back by itself. A light copy that it has already is passed over; another one is another head. The player's own head is always the whole file. Who has only a whole file is shown as before.

Shown in pairs to somebody who did not know which is which (28 December, eight heads, overcast, 900 lines): at 6 and at 10 m nothing was found in any of sixteen pairs, 7 guesses of 16 were right; at 3.4 m the face is the same, lids and all, but the hair tells (7 of 8): there the whole file has to be in. Against the whole head from six metres on: skin .3 to .6 mm off on the average, the same number of corners of hair, the same shade (at most 2 of 255 off, on one head three corners more).

## The engine's half: from the file to the picture

| File | What it does |
|---|---|
| `src/headmath.*` | reads the file, works out corners and slopes, closes the lids round the ball, makes the pictures ready (BC3, or plain where a card has no BC). No GL. In the engine on a thread, in a browser in the page's worker (`web/headworker.js`, `web/headcook.js`), at the door the same (`web/ownhead/headmath.*`, built by `tools/person/own/headmath.sh`) |
| `src/ownhead.*` | the 40 places: what each holds on the card, what comes and goes, small life in the face (blinks, gaze, mouth), hair that swings, the draws. Lists of `--shots`: `own FILE [hair:BODY,WHICH] [look:LEFT,UP] [eyeBlinkLeft=1 ...]` after a `person` line |
| `src/ownwear.*` | hair comes to lie on the clothes that are worn, and is drawn in under a cap |
| `src/headgrow.cpp` | hair and beards out of guide strands: the drawn sheet, locks, corkscrews, coils, ropes, single hairs, the dark body inside thick hair; near by at most 60,000 corners a head on strong cards, 32,000 on others, 105,000 in the portrait at the door, and under them a soft ground of short strands in the hair's own colour, so that no scalp shines through, 2,200 and 500 triangles farther off. There each lock stands for a whole group of guides that run beside each other, as wide as the group is at every place: the outline stays that of the near range and no scalp is bare. What `ownfar.vert` reads of a head holds 580 triangles, beard and glasses with it: more is cut off |
| `src/headhair.*` | the bodies' ready hair laid over another skull, where a test asks for it |
| `src/ownonline.cpp` | which player has which place; `on_head(id, bytes, n)` and `head_cooked(place, bytes, n)` for the page |
| `src/ownskin.cpp`, `shaders/skinlight.glsl`, `ownscatter.frag`, `ownsoft.frag` | light on and under the skin, on eyes and strands within 6.5 m, in the box round the faces only; strands that cover a pixel in part |
| `shaders/face.*` | side A's, unchanged: skin, eyes, lashes, teeth up to 8 m |
| `shaders/strand.*`, `ownlens.frag` | hair, beard, scarf, frame; the lenses |
| `shaders/ownfar.*` | all heads from 8 to 32 m in two draws |

**Distances** (times the zoom; of hair without it): to 4 m the finest range of skin and, for heads whose large pictures are there, of hair, which from 3.6 m on goes over into the middle one, both drawn, each on its share of the pixels (on the weakest cards from 2.3 to 2.7 m), to 4.2 m the large pictures (at most five heads at once have both), to 8 m the middle range and pictures of 256, to 32 m the coarsest with 128, beyond that the body's ready head and hair in this person's tones. What is large is fetched at 4.2 m and given back at 6.

**No `HAIR` in the file**: `form` 0 puts nothing on; any other form puts the ready hair of `KIND` (the list `HAIR` in `src/ownhair.h`; 255: the first) on this head, near by too, in the colour of hair of `TONE`. A headscarf, turban or cap (6 to 8) without `HAIR` stays off. **The body byte** only says whose neck the head was made for: it is set on all eight bodies.

**COLR and TONE are colours as on a screen**, not of a surface: a photograph has been through a camera's curve. `cook()` turns skin (COLR, the first and the last colour of TONE) back once through the curve of the campus (`turnedBack()` in `src/headmath.cpp`, numbers from `tools/person/own/curve.py`; run it again when `film()` or `lensOf()` change), so face, neck, ears, arms and hands are shown as in the photograph. Hair, brows and irises are still sent through as they are.

**Light**: heads of their own and their arms are lifted by `own::lift()`: 1.25 under a covered sky, 1 in the sun; there `own::sunlit()` takes most of what the curve gave dark skin off again. In `face.frag` the engine puts this factor and the sharper lookup (`LODB`) into the text while it makes the program (`Renderer::make`); side A's file stays as it is.

**Strands** (`src/headgrow.cpp`, `what` 1 and 4 in `strand.*`): the guides of the file are dressed for each range from the same strands: near by many locks and single hairs, farther off fewer and broader ones, darker by what no longer lies behind them. The colours along the guides are those of a photograph and go through `turnedBack()` like the skin's. Long waves bend at the same height lock by lock, short hairs of a beard stand one by one, and a beard goes with the head all the way down while long hair goes with the clothes (`src/ownwear.cpp`).

**What hair is worth so far** (26 December; the same 16 made-up people, covered sky, three viewers a round who were not told what changed, marks of 10): hair 4.2, 4.2, 4.4, 4.5, 4.7; like the photograph 5.0, 5.1, 5.1, 5.2, 5.5; "the same person" 26, 29, 24, 26, 27 of 48. Beside the cards it took the place of, blind: chosen 45 times of 48, about 6.1 against 3.4 (third round). The goal of 7 is not reached. Named most: the hairline looks cut out, locs and twists lie too close, hair is matt from the side and behind, short beards are blotched, long ends split at the shoulder. Tried once and good, but not judged: sun from the front and behind, winter clothes, 6 to 20 m.

**Eyes**: `eye()` in `shaders/face.frag` is side A's and one for both sides, with the part of `light.frag` that belongs to it repeated in `shaders/skinlight.glsl` (there the sky in the eye counts .55, or brown irises turn milky). `underLids()` in `src/headmath.cpp` writes how near the edge of the upper lid lies to each corner of the ball. `src/owneyes.h` holds the one line that is still ours: nostrils are dark inside.

**Hair and clothes** (`src/ownwear.cpp`): what lies inside the cloth goes ahead, behind or up onto the shoulder, moves with the clothes from there on, and is not drawn where it would be torn between two ways; behind a hood or a stiff winter collar it goes into it.

**Life**: blinks every 2 to 6 s, gaze and mouth come from the clock and the place (`smallLife` in `src/ownhead.cpp`), on screen only: lists of `--shots` stand still unless they ask.

**Width**: a head keeps its own measures on a wide or narrow body (`Renderer::sendPeople`); its place goes with the body.

**Arms and hands** take the tone of the face: `PersonDraw::skin` = wanted tone / tone of the arms in the body's picture (linear light): `own::arms()`, table in `src/ownhead.cpp`. The tone is the last of TONE: the maker measures it from the finished skin picture on cheeks and brow (`bodyTone` in `tools/ownhead/src/api.cpp`). In `person.frag` such arms (`vT.w` below 0) get none of the blood and colour that is added to the bodies' own skin, and in the sun, place by place, the factors of the face (`own::limbsLit`). The door has the same (`doorbody.frag`, `LIGHTER` in `look.js`).

**Marks in the third target** (`o2.b`): 102.25 a strand near by whose way stands in the roughness (.36 + .32 x angle / 180 degrees, about the slope, from the axis that `strand.frag` builds), 102.375 the same where it covers the pixel in part; for `light.frag` both are 102, hair.

This page is changed on `claude/own-heads-engine` alone; wishes go through the lead.

**What the engine makes of the skin** (`cook()` in `src/headmath.cpp`, the same at the door), in this order: places in the large that are bluer or greener than the person's skin mostly is are drawn towards it (`uncast`: the sky of the photograph; lips and flushes stay); variation from pore to pore is added where the picture has less than measured faces have, at four sizes from .4 to 4 mm, and a little to the gloss (`enliven`; heads near by only); the picture is turned back through the camera's curve (`turnBack`: in the large, field by field, with the skin's own drawing laid over it as strong as the photograph has it), light skin with the hue that it would have in a little shade, so that it does not bleach; then all of it is evened by the tone of the skin (`evened`), otherwise at the door than on the campus, whose camera lightens by itself what is dark in the large: there the very dark get .70 and a little warmth. Where skin faces the full sun `face.frag` multiplies it by a second factor for each channel (`inSun`, `uSunlit`). So a maker writes plain colours of the skin and adds no grain. Checked with cards: one bald head in greys of .04 to .60 and skins of known value, at 1.1 m, cheeks against the file: under cloud .9 to 1.1, in the sun 1.0 to 1.3 with the brightest channel at 226; with the sun behind .2 to .3, which is the light of the scene.
