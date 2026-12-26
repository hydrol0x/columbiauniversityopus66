# A player's own head from one photograph: the parts and what they hand to each other

Goal, in the owner's words: "it needs to look almost 1:1 to the uploaded picture/person". Measured: who sees one character and six photographs names the right one in at least 95 of 100 cases close by and 80 at 5 m, over all skins and all hair; who sees photograph and character side by side says "the same person" for nine of ten.

Two pieces of work at the same time, on branches of their own from `claude/own-heads`:

- **page** (`claude/own-heads-page`): photograph -> head, in the browser, on the player's own device: `web/ownhead/*`, the door (`web/avatar.js`, `menu.js`, `portrait.js`), server (`server/src/check.js`: new format).
- **engine** (`claude/own-heads-engine`): head -> picture on the campus, natively, in the browser, on Windows: `src/ownhead.*`, `ownhair.*`, `ownskin.*`, `shaders/face.*`, `skinlight.glsl`, `ownscatter.frag`; and the head maths as one C++ file without GL (`src/headmath.*`) that the engine and a small wasm for the page both contain.

## The file: "HEAD", version 2

Little endian. `"HEAD"`, u8 2, u8 body, u16 number of parts, then for each part: 4 letters, u32 offset (from the start of the file), u32 length; then the parts. Unknown parts are skipped, missing ones have a usual value. An old `"FACE" 1` goes on working beside it. At most 400 KB in all; the server takes 512. `src/headmath.cpp` reads it, `tools/person/own/headfile.py` writes and reads it as well: where this text leaves something open, those two count.

*Packed*: a zlib stream (`CompressionStream('deflate')`). *Planes*: numbers of several bytes lie with all their first bytes first, then all second ones, and so on, for x, then y, then z. *Differences*: each number less the one of the corner before (the first less 0), wrapping round. *Corners*: the 10,679 of the finest range, in the order of side A's `face.bin`. Places are those of `face.bin`: the walker's body, metres, x ahead, y to its own left, z up. Pictures are JPEG, square, sides a power of two (one decoder gives the same everywhere); row 0 is v = 0.

| Part | What | Bytes |
|---|---|---|
| `MOVE` | how far each corner lies from the mean head | packed; i16 x 3 in steps of .05 mm (at most 4000), differences, planes |
| `TONE` | colours and the pivots of the eyes | u8 x 15 sRGB: skin (its middle, as arms and neck take it), hair, brow, iris at the rim, iris round the pupil; u8 0; f32 x 6: middle of the own left eyeball (y > 0), of the right one, metres. Without it: usual tones, pivots moved with the eyeballs |
| `COLR` | colour of the skin without light, in side A's picture places | JPEG, 1024 (512 to 2048) |
| `FOLD` | red and green: slope across and along, 128 flat; blue: gloss against the pores' own, 128 as they are | JPEG, 512 |
| `THIN` | how much light goes through the skin (255 as thin as it is, 0 none) | JPEG, grey, 256; optional |
| `OPEN` | how open to the sky each corner is, how thick the flesh is there (of 25 mm) | packed; u8 differences to the mean head's (wrapping), all of the first, then all of the second; optional |
| `LIDS` | what this head's shapes need beside those of the mean head | packed; u8 how many; each: u8 number of the shape (as in `face.bin`: 0 eyeBlinkLeft, 1 eyeBlinkRight, 2, 3 mouthSmile, 4 jawOpen), u8 step in .01 mm, u16 n, n x u16 corner, n x i8 x 3 way, **added** to the mean head's shape. The two blinks are first multiplied by how wide this head's eyes stand open against the mean head's (`Head::lid`) |
| `HAIR`, `BEAR`, `GLAS` | free corners, see below | |
| `KIND` | for the choices by hand at the door and for far away | u8 which of the body's two ready heads of hair is nearest, u8 form (0 none or shaved, 1 short, 2 medium, 3 long, 4 round curls, 5 tied, 6 headscarf, 7 turban, 8 cap), u8 beard (0 none, 1 stubble, 2 short, 3 full), u8 glasses; more may follow |

**Free corners** (`HAIR`, `BEAR`, `GLAS`): 32 bytes, then the packed corners, the picture's colour (JPEG, up to 1024), its coverage (JPEG, grey, any size up to 1024).

| Offset | |
|---|---|
| 0 | u8 1; u8 flags: 1 cloth instead of hair (headscarf, turban, cap), 2 nothing of the body's cap or hood goes over it, 4 it does not swing; u8 kind (0); u8 how much the frame is metal |
| 4 | u8 x 3 sRGB: colour of the frame; u8 density of the lenses (0 clear), u8 x 3 sRGB their colour; u8 0 |
| 12 | u32 length of the corners unpacked, u32 packed, u32 of the colour, u32 of the coverage, u32 0 |

Unpacked: u32 x 6: corners and indexes of the near range, the middle one, the far one (at most 22,000, 2,000 and 500 triangles, 65,535 corners a range; glasses 1,500, 200, 40). Then for each range: place i16 x 3 in steps of .05 mm from (0, 0, 1.6), differences, planes; slope i8 x 2 octahedral (all x, all y); the way the strand runs, the same; place in the picture u16 x 2 of 65,535 (u: differences, planes, then v); u16 corner of the finest range it grows from or lies on, differences, planes; u8 what it is (0 a shell, 1 a card of strands, 2 solid: the frame, 3 a lens); u8 how open to the sky (255 free: deep under other hair it is small, this makes the depth of the hair); then the indexes, u16, differences, planes.

The colour of the hair's picture is the colour the hair is to have in even light, not the colour of a single fibre. A slope points away from the head, also on cards. What hangs below the jaw is moved by neck and chest and kept out of the clothes by the engine: the file gives the hair as it would hang without clothes.

For the page: `tools/person/own/headmath.sh` builds `src/headmath.cpp` into a small wasm for its worker.

Who changes this page says so to the other through the lead.
