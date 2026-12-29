// The page's wasm of src/headmath.cpp: tools/person/own/headmath.sh builds it, web/ownhead/headmath.js calls it. One mean head, one result at a time.
#include <emscripten.h>
#define STBI_ONLY_JPEG
#define STBI_SUPPORT_ZLIB
#define STBI_NO_STDIO
#define STB_IMAGE_IMPLEMENTATION
#include "stb_image.h"
#define STB_IMAGE_WRITE_IMPLEMENTATION
#define STBI_WRITE_NO_STDIO
#include "stb_image_write.h"
#include "headmath.h"
extern "C" void stb_compress_dxt_block(unsigned char*, const unsigned char*, int, int) {}      // src/blocks4.cpp calls it for computers only, and those get their blocks from headmath.cpp
static head::Mean gMean; static std::vector<uint8_t> gOut; static std::vector<head::Skin> gSkin; static head::Head gHead;
extern "C" {
EMSCRIPTEN_KEEPALIVE int hw_mean(const uint8_t* f, int n) { gMean = head::Mean(); return gMean.read(f, size_t(n)); }
EMSCRIPTEN_KEEPALIVE int hw_cook(const uint8_t* f, int n, int near_, int bc, int most) { gOut.clear(); head::Head h; const head::Err e = head::read(gMean, f, size_t(n), h); if (e) return e; head::Cooked c; head::cook(gMean, h, near_, bc, most, c); gOut = c.bytes(); return 0; }
EMSCRIPTEN_KEEPALIVE int hw_lite(const uint8_t* f, int n) { gOut = head::lite(gMean, f, size_t(n)); return gOut.empty() ? 5 : 0; }      // the light copy for crowds, then hw_array 0
EMSCRIPTEN_KEEPALIVE int hw_read(const uint8_t* f, int n) { gHead = head::Head(); return head::read(gMean, f, size_t(n), gHead, false); }      // for hw_array 10 and 11
// what: 0 result of hw_cook, 1 corners of the mean head (36 bytes each), 2 indexes (u32), 3 ranges (u32 x 6 x 3: base, corners, first, count, solid, shapes), 4 to 6 shapes of each range (i16), 7 pivots (f32 x 6), 8 corners in one place are one (u32), 9 names of the shapes (a line each), 10 places of the last hw_read (f32 x 3), 11 its shapes with its own lids, 12 to 14 the corner of the finest range that each stands on
EMSCRIPTEN_KEEPALIVE const void* hw_array(int what, int* bytes) {
    static std::vector<uint32_t> r; static std::vector<char> s; const auto give = [&](const auto& v) -> const void* { *bytes = int(v.size() * sizeof v[0]); return v.data(); };
    switch (what) { case 0: return give(gOut); case 1: return give(gMean.v); case 2: return give(gMean.i); case 3: r.clear(); for (auto& q : gMean.r) r.insert(r.end(), {q.base, q.corners, q.first, q.count, q.solid, q.shapes}); return give(r); case 4: case 5: case 6: return give(gMean.r[what - 4].shape); case 7: *bytes = 24; return gMean.pivot; case 8: return give(gMean.whole);
    case 9: s.clear(); for (auto& q : gMean.name) s.insert(s.end(), q.begin(), q.end()), s.push_back('\n'); return give(s); case 10: return give(gHead.at); case 11: return give(gHead.own); case 12: case 13: case 14: return give(gMean.from[what - 12]); } *bytes = 0; return nullptr;
}
}
