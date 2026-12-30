// The file of a player's own head ("HEAD" 2, docs/OWNHEADS.md) and everything that is worked out of it before the graphics card sees it. No GL and nothing of the engine in here: the page builds this file into a small wasm for its worker
// (tools/person/own/headmath.sh), so that the door and the campus show the same corners and the same pictures.
#pragma once
#include <cstddef>
#include <cstdint>
#include <vector>
namespace head {
struct V3 { float x = 0, y = 0, z = 0; };
struct MeanCorner { float p[3]; uint32_t n, t; uint16_t uv[2]; uint8_t b[4], w[4], x[4]; };      // as in side A's face.bin
struct Skin { float p[3]; uint32_t n, t; uint8_t x[4]; };      // what each head has for itself: place, slope and tangent (10 bits an axis), and x as in shaders/face.vert
// A corner of what stands free: hair, beard, scarf, cap, glasses. what: 0 shell, 1 card (its picture's coverage counts), 2 solid (frame of glasses, plain cloth), 3 a lens, 4 a single hair (made here, not in the file; deep: which side of it and how thick, 128 none; tint[3] 255: tint is the root of the colour itself). w: how much head, neck and chest move it; loose: how far it may swing
struct Free { float p[3]; uint32_t n, t /* the way the strand runs */; uint16_t uv[2]; uint8_t w[3], what, open, loose, deep, more; uint8_t tint[4]; /* a factor on the picture's colour in linear light, 128: 1 */ };
struct Reach { uint32_t base = 0, corners = 0, first = 0, count = 0, solid = 0, shapes = 0; std::vector<int16_t> shape; /* corners x 2 x 4 for each: way in steps of 2 micrometres, change of the slope */ };
struct Mean {      // side A's face.bin, unpacked: what all heads share
    std::vector<MeanCorner> v; std::vector<uint32_t> i; Reach r[3]; V3 pivot[2]; std::vector<uint32_t> whole /* corners in one place are one */, from[3] /* the corner of the finest range that each stands on */; uint32_t distinct = 0; std::vector<V3> n0, t0, c0; std::vector<std::vector<char>> name;
    bool read(const uint8_t* file, size_t n); int shape(const char* name) const;
};
struct Pic { int size = 0; std::vector<uint8_t> px; /* RGBA */ };
struct Grown { int type = 0 /* 0 a lock, 1 a corkscrew, 2 tight coils, 3 a loc, 4 a braid, 5 fine short hairs, 6 a beard's */; float wide = 0, amp = 0, wave = 0 /* metres: the lock, its bends and how long one is */; std::vector<V3> p, c /* root to tip: place, linear colour */; };      // a guide strand of the file: src/headgrow.cpp dresses it
struct Dressed { std::vector<Free> v, hv /* single hairs */; std::vector<uint32_t> i, hi, tie /* corner of v that each of hv goes with */; };
bool grownRead(const uint8_t* raw, size_t n, std::vector<Grown>& out); void dressHair(const std::vector<Grown>& g, bool beard, int range /* 0 near by to 2 far */, int most /* corners near by; farther off tenths of the triangles that a head may have */, V3 eyes, uint8_t flags, Dressed& o); const struct Pic& strandSheet();
struct FreePart { std::vector<Grown> locks; std::vector<Free> v[3]; std::vector<uint16_t> i[3]; uint8_t flags = 0, kind = 0; Pic pic; float tint[3] = {1, 1, 1}, metal = 0, lens[4] = {0, 0, 0, 0}; bool dressed = false /* hair of a light head: the two farther ranges out of guides, ready made */; bool on() const { return !v[0].empty() || !v[1].empty() || !locks.empty(); } bool sheet() const { return dressed || !locks.empty(); } };
enum { CLOTH = 1 /* a headscarf, turban or cap, not hair */, COVERS = 2 /* nothing of the ready hair or cap goes over it */, STIFF = 4 /* does not swing */ };
struct Head {      // a file, read
    int body = 0, ready = 255 /* the nearest ready hair, 0 to 63, 255: none is named */, form = 0, beard = 0, glasses = 0; float tall = 1, wide = 1; V3 pivot[2], tone[6] /* skin in the middle of the face, hair, brow, iris at its rim and round the pupil, skin of neck, arms and hands: linear light */; float lid[2] = {1, 1} /* how wide the eyes stand open against the mean head: for the shared shapes of the coarser range */;
    std::vector<V3> at; /* the corners of the finest range */ std::vector<uint8_t> open; /* two for each, or none */ std::vector<int16_t> own; /* the shapes of the finest range with this head's own lids */ bool light = false; /* the light copy: of the finest range only the corners of the middle one are known */ struct Lean { uint16_t k; uint32_t n, t; }; std::vector<Lean> lean; /* and slope and way of those corners of the two farther ranges, counted from the first of them, for which what is reckoned from the known ones is wrong */ std::vector<uint8_t> hung; /* of a light head: curtain() of the whole one */
    Pic colour, fold; FreePart hair, chin, glass;
};
enum Err { OK = 0, NOT_A_HEAD, CUT_SHORT, NO_CORNERS, NO_COLOUR, BAD_PICTURE, TOO_MUCH };
Err read(const Mean& m, const uint8_t* file, size_t n, Head& h, bool pictures = true);
V3 evenedOf(const Head& h, bool door = false); V3 limbTone(const Head& h);      // of arms and hands, as in the file, linear: measured on the cheeks and brow of its picture
std::vector<uint8_t> curtain(const Head& h);      // how much long hair hangs in front of neck and jaw: 24 rows from 1.40 m up, a centimetre each, of 24 places round the neck
void corners(const Mean& m, const Head& h, std::vector<Skin>& out);      // of all three ranges, on the walker's body, for whom the neck was made
// On another body: go: how far each of the 44 bones lies there from where the walker has it. base, n: which corners of the mean head these are
void stand(const Mean& m, const V3* go, uint32_t base, Skin* v, size_t n); void stand(const V3* go, Free* v, size_t n);
// Pictures for the card, finest first. BC3: 16 bytes for 4 x 4 points
std::vector<uint8_t> half(const std::vector<uint8_t>& px, int size, bool light /* sRGB: averaged as light */); void bc3(const uint8_t* rgba, int w, int h, uint8_t* out, bool fine);
V3 turnedBack(V3 c, bool door = false, float filed = 0 /* asFiled() of whose skin it is */); float asFiled(V3 skin); V3 evened(V3 skin, bool door = false); /* by what the whole of somebody's skin is multiplied after that, for the skin tone of the file. The campus: its camera sets itself by what it sees and lightens what is dark in the large (evenLo in render.cpp, lum.frag), and with the curve turned back as well the very dark stood at 1.5 to 1.9 of the file. The door has a camera that stands still */ V3 inSun(V3 t); /* by what a colour that turnedBack() has made is multiplied on places that face the full sun: those stand high on the curve of the open day, where it takes the colour out */ void turnBack(Pic& p, V3 by, bool door, float filed);      // a colour as it stands on a screen, in linear light, or a picture of such: what the surface must have for the campus to show it so (tools/person/own/curve.py). cook() does it with the skin
enum { PLAIN, BC3, BC1 /* without opacity: half as much */, ETC, ETC_RGB };
struct Levels { int size = 0; int bc = PLAIN; std::vector<std::vector<uint8_t>> l; size_t bytes() const { size_t n = 0; for (auto& q : l) n += q.size(); return n; } };
Levels levels(const Pic& p, int size, bool light, int bc, bool cover = false /* the alpha is coverage: strands stay as thick in the smaller ones */);
// Everything that one state of a head takes on the card, worked out beside the picture (a thread; in a browser the worker web/headworker.js). near: the finest range and pictures of up to 1024; else the two coarser ones and small pictures
struct Cooked {
    bool near = false; int body = 0, ready = 0, form = 0, beard = 0, flags = 0 /* of the hair */; V3 pivot[2], tone[6], tint; float lid[2] = {1, 1}, metal = 0, lens[4] = {0, 0, 0, 0}; std::vector<Skin> skin; std::vector<int16_t> shape;
    std::vector<Free> v; std::vector<uint32_t> i, tie; /* the last corners of v are single hairs: which corner of the shell each goes with */ uint32_t at[2][5] = {{0, 0, 0, 0, 0}, {0, 0, 0, 0, 0}} /* of each range: where in i hair, beard, frame and lenses begin, and the end */; Levels colour, fold, hair; int layers = 0; /* hair's: that of the hair, that of the beard, all levels of one behind the other */
    std::vector<uint8_t> bytes() const; bool from(const uint8_t* p, size_t n);      // to hand it from the worker to the engine
};
enum { RICH = 0x10000 /* added to most: 50,000 corners of strands instead of 17,000, for strong cards */, DOOR = 0x20000 /* for the portrait at the door */, SHARED = 0x40000 /* the drawn sheet of strands is on the card already: it is left out */, SMALL = 0x80000 /* for telephones: half the hair, drawn on a sheet of half the side */, TELE = 0x100000 /* packed pictures as ETC2 and not as BC */, FIRST = 0x200000 /* the one nearest on an ordinary computer, while at most two are near: 36,000 */, SHEET = 0x100 /* in Cooked::flags: all its hair wears that sheet, which is the same for every head */ };
void cook(const Mean& m, const Head& h, bool near, bool bc, int most /* 1024 or less: side of the largest picture near by */, Cooked& o);
std::vector<uint8_t> lite(const Mean& m, const uint8_t* file, size_t n, size_t most = 50 * 1024); bool liteMove(const Mean& m, const uint8_t* p, size_t n, std::vector<V3>& at); bool liteHair(const uint8_t* p, size_t n, bool beard, FreePart& f);      // the light copy of a whole head, for crowds: headlite.cpp
bool inflate(const uint8_t* p, size_t n, std::vector<uint8_t>& out, size_t most);
}
