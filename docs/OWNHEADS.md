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
| `COLR` | colour of the skin without light, 1024 x 1024 in side A's picture places, JPEG or WebP |
| `FOLD` | folds, marks and gloss, 512 x 512 |
| `HAIR` | free corners: a shell and cards, in three ranges (near at most 22,000 triangles, middle 2,000, far 500), each corner with place, slope, place in its picture and the skull corner it hangs on; its own picture with colour and coverage; flags: kind, cloth instead of hair (headscarf, turban, cap) |
| `BEAR` | beard and moustache that stand off the skin, built like `HAIR` |
| `GLAS` | the frame of glasses: free corners, colour, metal or not, lenses |
| `KIND` | for the choices by hand at the door and for far away: nearest ready hair, build, height, clothes |

Who changes this page says so to the other through the lead.
