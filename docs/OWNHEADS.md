# A player's own head from one photograph: the parts and what they hand to each other

Goal, in the owner's words: "it needs to look almost 1:1 to the uploaded picture/person". Measured: who sees one character and six photographs names the right one in at least 95 of 100 cases close by and 80 at 5 m, over all skins and all hair; who sees photograph and character side by side says "the same person" for nine of ten.

Two pieces of work at the same time, on branches of their own from `claude/own-heads`:

- **page** (`claude/own-heads-page`): photograph -> head, in the browser, on the player's own device: `web/ownhead/*`, the door (`web/avatar.js`, `menu.js`, `portrait.js`), server (`server/src/check.js`: new format).
- **engine** (`claude/own-heads-engine`): head -> picture on the campus, natively, in the browser, on Windows: `src/ownhead.*`, `ownhair.*`, `ownskin.*`, `shaders/face.*`, `skinlight.glsl`, `ownscatter.frag`; and the head maths as one C++ file without GL (`src/headmath.*`) that the engine and a small wasm for the page both contain.

## The file: "HEAD", version 2

Little endian. `"HEAD"`, u8 2, u8 body, u16 number of parts, then for each part: 4 letters, u32 offset, u32 length; then the parts. Unknown parts are skipped, missing ones have a usual value. An old `"FACE" 1` goes on working beside it. At most 400 KB in all; the server takes 512.

| Part | What |
|---|---|
| `MOVE` | how far each of the 10,679 corners of the finest range (order of side A's `face.bin`) lies from the mean head: i16 x 3 in steps of .05 mm, differences to the corner before, deflated |
| `LIDS` | what this head's closing lids and opening mouth need beside the mean head's shapes (i8, few corners) |
| `TONE` | skin, hair, brow, both irises: 5 x 3 u8 sRGB; middle of the skin as the arms and the neck take it; the two pivots of the eyes |
| `COLR` | colour of the skin without light, 1024 x 1024 in side A's picture places, JPEG |
| `FOLD` | folds, marks and gloss, 512 x 512 |
| `HAIR` | free corners: a shell and cards, in three ranges (near at most 22,000 triangles, middle 2,000, far 500), each corner with place, slope, place in its picture and the skull corner it hangs on; its own picture with colour and coverage; flags: kind, cloth instead of hair (headscarf, turban, cap) |
| `BEAR` | beard and moustache that stand off the skin, built like `HAIR` |
| `GLAS` | the frame of glasses: free corners, colour, metal or not, lenses |
| `KIND` | for the choices by hand at the door and for far away: nearest ready hair, build, height, clothes |

Who changes this page says so to the other through the lead.

## The parts to the byte

Everything little endian. Axes and measures are the engine's: metres, x ahead, y to the own left, z up, the place of the head in the body as in side A's `face.bin`. "Packed" means a zlib stream (RFC 1950: `DecompressionStream('deflate')` in a browser, `stbi_zlib_decode_malloc` or `uncompress` natively). All pictures are JPEG, because every browser can write that and the engine reads it already. The number of parts is at most 16, parts follow one another in the file without gaps and without overlap, none is empty. The server refuses parts that it does not know: it has to be brought up to date before a page that writes something new. `web/ownhead/file.js` reads and writes all of it, `web/ownhead/test/file.mjs` goes there and back.

**`MOVE`**, packed: 10,679 corners x 6 bytes in six planes: x low bytes, x high, y low, y high, z low, z high. Each number is the difference (modulo 65536) to that of the corner before, the first to 0. After adding up: i16 steps of .05 mm, to be added to the places of the first range of `face.bin`. Normals, tangents and the two coarser ranges are worked out from that by whoever draws.

**`LIDS`**, packed: u8 number of shapes (in the order of the names in `face.bin`), then for each: u16 n, then n x (u16 corner of the first range, i8 x, y, z in steps of .1 mm). To be added to that shape of the mean head at full weight. At most 16 shapes and 64 KB unpacked. Missing: nothing to add.

**`TONE`**, 44 bytes: 6 colours of 3 u8 sRGB: skin in the middle of the face, hair, brows, iris at its rim, iris round the pupil (the five of `look` in `face.bin`), skin for neck, arms and hands; u16 0; the pivots of the eyes, left then right, 6 f32.

**`COLR`**, JPEG 1024 x 1024 (512 is allowed): colour of the skin, sRGB, no light in it. **`FOLD`**, JPEG 512 x 512: the three channels of side A's `NAME_n.jpg` in the same order.

**`HAIR`, `BEAR`, `GLAS`** share one form:

| At | What |
|---|---|
| 0 | u8 1, u8 kind (hair: 0 straight, 1 wavy, 2 curly, 3 coils, 4 locs or braids; else 0), u8 flags (1 cloth instead of hair, 2 goes below the ears, 4 covers the ears, 8 metal frame, 16 has lenses), u8 0 |
| 4 | origin 3 x f32, step f32 (metres) |
| 20 | 4 x u8: colour of the lenses, sRGB, and how much light they take (255 all); 0 without lenses |
| 24 | three ranges, near to far: u32 corners, u32 triangles |
| 48 | u32 length of the packed corners, u32 length of the colour picture, u32 length of the coverage picture |
| 60 | the packed corners, then the two JPEGs: colour (sRGB, no light in it) and coverage (grey, 255 all there), of the same size, sides at most 1024 |

Packed corners, one range after the other: first the corners in 18 planes of n bytes, then the triangles in 6 planes of m bytes (corner a low, a high, b low, b high, c low, c high). Planes of a corner: x low, x high, y low, y high, z low, z high (i16, times step plus origin); slope in two i8 (octahedral, z the axis of the poles, 127 = 1); u low, u high, v low, v high (u16, 65535 = 1, v = 0 is the first row of the picture); skull corner low, high (of the first range of `face.bin`: the skin under the root, for who moves hair with the skin); tint r, g, b (u8, a factor on the colour of the picture in linear light, 128 = 1); piece (0 shell: seen from both sides, coverage as in the picture; 1 lock, a card; 2 solid: coverage does not count; 3 lens: colour and strength from the header). Each byte of a corner is the difference (modulo 256) to that of the corner two before it, low and high together as one u16; the first two to 0. Each corner of a triangle is the difference (modulo 65536) to the same corner of the triangle before. At most 65,535 corners and 22,000 triangles in the near range (`BEAR`: 5,000, `GLAS`: 6,000), 2,000 and 500 triangles in the others, and never more corners than three for each triangle; a range may be empty. Both pictures must be there, 8 x 8 is enough where only solid pieces are drawn; a grey picture may have one channel or three.

**`KIND`**, 8 bytes: u8 1, u8 nearest ready hair (255 none), u8 build (0 to 7, as `body`), u8 beard (0 none, 1 stubble, 2 moustache, 3 full), u8 height x 100, u8 width x 100, u16 0. Whoever reads it checks the ready hair against its own list (0 to 63).
