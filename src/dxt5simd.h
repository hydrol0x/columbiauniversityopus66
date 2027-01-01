// stb_dxt.h's block of colours and opacity (DXT5, one refinement), sixteen pixels at a time with the browser's 128-bit numbers: the same steps in the same order and the same bytes, so that a whole layer takes half the time. Only whole numbers are done side by side; what stb does in
// floats is its own text, line for line. web/test/press.mjs compares the two. Below it the blocks of telephones (ETC2), likewise. For blocks4.cpp alone, and only where there is SIMD in WebAssembly (tools/web_build.sh: -msimd128).
#pragma once
#if defined(__wasm_simd128__) && !defined(STB_ALONE)
#define DXT5_SIMD
#include <algorithm>
#include <wasm_simd128.h>
#include <cstdint>
#include <cstring>
namespace dxt5simd {
struct Tables { uint8_t m5[256][2], m6[256][2]; };      // the best pair for one colour alone: read out of stb, whose tables cannot be reached from here
static const Tables& tables() {
    static Tables T; static const bool once = [] { for (int v = 0; v < 256; v++) for (int c = 0; c < 2; c++) { uint8_t px[64], o[8]; for (int k = 0; k < 16; k++) px[k * 4] = px[k * 4 + 2] = uint8_t(c ? 0 : v), px[k * 4 + 1] = uint8_t(c ? v : 0), px[k * 4 + 3] = 255; stb_compress_dxt_block(o, px, 0, 0);
        uint32_t a = uint32_t(o[0] | o[1] << 8), b = uint32_t(o[2] | o[3] << 8); if (o[4] != 0xaa) std::swap(a, b); /* it lays the larger first and turns the signs round */ if (c) T.m6[v][0] = uint8_t(a >> 5 & 63), T.m6[v][1] = uint8_t(b >> 5 & 63); else T.m5[v][0] = uint8_t(a >> 11), T.m5[v][1] = uint8_t(b >> 11); } return true; }(); (void)once; return T; }
static inline int mul8(int a, int b) { const int t = a * b + 128; return (t + (t >> 8)) >> 8; }
static inline int sum4(v128_t v) { v = wasm_i32x4_add(v, wasm_i32x4_shuffle(v, v, 2, 3, 0, 1)); v = wasm_i32x4_add(v, wasm_i32x4_shuffle(v, v, 1, 0, 3, 2)); return wasm_i32x4_extract_lane(v, 0); }
static inline int sum16(v128_t v) { return sum4(wasm_u32x4_extadd_pairwise_u16x8(wasm_u16x8_extadd_pairwise_u8x16(v))); }
static inline int least(v128_t v) { v = wasm_u8x16_min(v, wasm_i64x2_shuffle(v, v, 1, 0)); v = wasm_u8x16_min(v, wasm_i32x4_shuffle(v, v, 1, 0, 3, 2)); v = wasm_u8x16_min(v, wasm_u16x8_shr(v, 8)); return std::min(wasm_u8x16_extract_lane(v, 0), wasm_u8x16_extract_lane(v, 2)); }
static inline int most(v128_t v) { v = wasm_u8x16_max(v, wasm_i64x2_shuffle(v, v, 1, 0)); v = wasm_u8x16_max(v, wasm_i32x4_shuffle(v, v, 1, 0, 3, 2)); v = wasm_u8x16_max(v, wasm_u16x8_shr(v, 8)); return std::max(wasm_u8x16_extract_lane(v, 0), wasm_u8x16_extract_lane(v, 2)); }
struct Block { v128_t rg[2], b0[2]; v128_t R, G, B; int sum[3]; };      // red and green side by side in 16 bits, blue beside nothing
static inline void dots(const Block& q, int r, int g, int b, v128_t (&d)[4]) { const v128_t m = wasm_i32x4_splat(int(uint32_t(r & 0xffff) | uint32_t(g) << 16)), n = wasm_i32x4_splat(b & 0xffff);
    for (int k = 0; k < 2; k++) { const v128_t a = q.rg[k], z = wasm_i8x16_const_splat(0), c = q.b0[k]; d[k * 2] = wasm_i32x4_add(wasm_i32x4_dot_i16x8(wasm_u16x8_extend_low_u8x16(a), m), wasm_i32x4_dot_i16x8(wasm_i16x8_shuffle(c, z, 0, 8, 1, 8, 2, 8, 3, 8), n)); d[k * 2 + 1] = wasm_i32x4_add(wasm_i32x4_dot_i16x8(wasm_u16x8_extend_high_u8x16(a), m), wasm_i32x4_dot_i16x8(wasm_i16x8_shuffle(c, z, 4, 8, 5, 8, 6, 8, 7, 8), n)); } }
static inline uint32_t spread(uint32_t x) { x = (x | x << 8) & 0x00ff00ff; x = (x | x << 4) & 0x0f0f0f0f; x = (x | x << 2) & 0x33333333; return (x | x << 1) & 0x55555555; }
static inline uint32_t bitsOf(const v128_t (&d)[4]) { return wasm_i8x16_bitmask(wasm_i8x16_narrow_i16x8(wasm_i16x8_narrow_i32x4(d[0], d[1]), wasm_i16x8_narrow_i32x4(d[2], d[3]))); }
static inline void colour(int* o, unsigned v) { const int r = v >> 11 & 31, g = v >> 5 & 63, b = v & 31; o[0] = (r * 33) >> 2 & 255; o[1] = (g * 65) >> 4 & 255; o[2] = (b * 33) >> 2 & 255; }
// two bits for each pixel: `lo` and `hi` are their lower and upper ones
static inline void match(const Block& q, unsigned c0, unsigned c1, uint32_t& lo, uint32_t& hi) {
    int c[4][3]; colour(c[0], c0); colour(c[1], c1); for (int k = 0; k < 3; k++) c[2][k] = (2 * c[0][k] + c[1][k]) / 3, c[3][k] = (2 * c[1][k] + c[0][k]) / 3;
    const int r = c[0][0] - c[1][0], g = c[0][1] - c[1][1], b = c[0][2] - c[1][2]; int s[4]; for (int k = 0; k < 4; k++) s[k] = c[k][0] * r + c[k][1] * g + c[k][2] * b;
    v128_t d[4], l[4], h[4]; dots(q, r, g, b, d); const v128_t half = wasm_i32x4_splat(s[3] + s[2]), first = wasm_i32x4_splat(s[1] + s[3]), last = wasm_i32x4_splat(s[2] + s[0]);
    for (int k = 0; k < 4; k++) { const v128_t x = wasm_i32x4_shl(d[k], 1); l[k] = wasm_i32x4_lt(x, half); h[k] = wasm_v128_bitselect(wasm_i32x4_ge(x, first), wasm_i32x4_lt(x, last), l[k]); } lo = bitsOf(l); hi = bitsOf(h); }
static const float mid5[32] = {0.015686f, 0.047059f, 0.078431f, 0.111765f, 0.145098f, 0.176471f, 0.207843f, 0.241176f, 0.274510f, 0.305882f, 0.337255f, 0.370588f, 0.403922f, 0.435294f, 0.466667f, 0.5f, 0.533333f, 0.564706f, 0.596078f, 0.629412f, 0.662745f, 0.694118f, 0.725490f, 0.758824f, 0.792157f, 0.823529f, 0.854902f, 0.888235f, 0.921569f, 0.952941f, 0.984314f, 1.0f};
static const float mid6[64] = {0.007843f, 0.023529f, 0.039216f, 0.054902f, 0.070588f, 0.086275f, 0.101961f, 0.117647f, 0.133333f, 0.149020f, 0.164706f, 0.180392f, 0.196078f, 0.211765f, 0.227451f, 0.245098f, 0.262745f, 0.278431f, 0.294118f, 0.309804f, 0.325490f, 0.341176f, 0.356863f, 0.372549f, 0.388235f, 0.403922f, 0.419608f, 0.435294f, 0.450980f, 0.466667f, 0.482353f, 0.500000f,
    0.517647f, 0.533333f, 0.549020f, 0.564706f, 0.580392f, 0.596078f, 0.611765f, 0.627451f, 0.643137f, 0.658824f, 0.674510f, 0.690196f, 0.705882f, 0.721569f, 0.737255f, 0.754902f, 0.772549f, 0.788235f, 0.803922f, 0.819608f, 0.835294f, 0.850980f, 0.866667f, 0.882353f, 0.898039f, 0.913725f, 0.929412f, 0.945098f, 0.960784f, 0.976471f, 0.992157f, 1.0f};
static inline unsigned quant5(float x) { x = x < 0 ? 0 : x > 1 ? 1 : x; unsigned short q = (unsigned short)(x * 31); q = (unsigned short)(q + (x > mid5[q])); return q; }
static inline unsigned quant6(float x) { x = x < 0 ? 0 : x > 1 ? 1 : x; unsigned short q = (unsigned short)(x * 63); q = (unsigned short)(q + (x > mid6[q])); return q; }
static void block(uint8_t* o, const uint8_t* px) {
    const v128_t p0 = wasm_v128_load(px), p1 = wasm_v128_load(px + 16), p2 = wasm_v128_load(px + 32), p3 = wasm_v128_load(px + 48);
    const v128_t a0 = wasm_i8x16_shuffle(p0, p1, 0, 4, 8, 12, 16, 20, 24, 28, 1, 5, 9, 13, 17, 21, 25, 29), a1 = wasm_i8x16_shuffle(p2, p3, 0, 4, 8, 12, 16, 20, 24, 28, 1, 5, 9, 13, 17, 21, 25, 29), a2 = wasm_i8x16_shuffle(p0, p1, 2, 6, 10, 14, 18, 22, 26, 30, 3, 7, 11, 15, 19, 23, 27, 31), a3 = wasm_i8x16_shuffle(p2, p3, 2, 6, 10, 14, 18, 22, 26, 30, 3, 7, 11, 15, 19, 23, 27, 31);
    Block q; q.R = wasm_i64x2_shuffle(a0, a1, 0, 2); q.G = wasm_i64x2_shuffle(a0, a1, 1, 3); q.B = wasm_i64x2_shuffle(a2, a3, 0, 2); const v128_t A = wasm_i64x2_shuffle(a2, a3, 1, 3);
    {   // opacity
        const int mn = least(A), mx = most(A), dist = mx - mn, bias = (dist < 8 ? dist - 1 : dist / 2 + 2) - mn * 7; o[0] = uint8_t(mx); o[1] = uint8_t(mn); v128_t n[2]; const v128_t d4 = wasm_i16x8_splat(int16_t(dist * 4)), d2 = wasm_i16x8_splat(int16_t(dist * 2)), d1 = wasm_i16x8_splat(int16_t(dist)), by = wasm_i16x8_splat(int16_t(bias)), seven = wasm_i16x8_const_splat(7);
        for (int k = 0; k < 2; k++) { v128_t a = wasm_i16x8_add(wasm_i16x8_mul(k ? wasm_u16x8_extend_high_u8x16(A) : wasm_u16x8_extend_low_u8x16(A), seven), by), t = wasm_i16x8_ge(a, d4), i = wasm_v128_and(t, wasm_i16x8_const_splat(4)); a = wasm_i16x8_sub(a, wasm_v128_and(t, d4)); t = wasm_i16x8_ge(a, d2); i = wasm_i16x8_add(i, wasm_v128_and(t, wasm_i16x8_const_splat(2))); a = wasm_i16x8_sub(a, wasm_v128_and(t, d2)); n[k] = wasm_i16x8_sub(i, wasm_i16x8_ge(a, d1)); }
        v128_t i = wasm_v128_and(wasm_i8x16_neg(wasm_i8x16_narrow_i16x8(n[0], n[1])), wasm_i8x16_const_splat(7)); i = wasm_v128_xor(i, wasm_v128_and(wasm_i8x16_lt(i, wasm_i8x16_const_splat(2)), wasm_i8x16_const_splat(1)));
        for (int k = 0; k < 2; k++) { uint64_t x = uint64_t(k ? wasm_i64x2_extract_lane(i, 1) : wasm_i64x2_extract_lane(i, 0)); x = (x | x >> 5) & 0x003f003f003f003full; x = (x | x >> 10) & 0x00000fff00000fffull; x = (x | x >> 20) & 0xffffff; o[2 + k * 3] = uint8_t(x); o[3 + k * 3] = uint8_t(x >> 8); o[4 + k * 3] = uint8_t(x >> 16); } }
    o += 8; const Tables& T = tables(); auto lone = [&](int r, int g, int b, int k) { return unsigned(T.m5[r][k] << 11 | T.m6[g][k] << 5 | T.m5[b][k]); }; unsigned max16, min16; uint32_t lo = 0, hi = 0xffff;
    if (wasm_i8x16_all_true(wasm_v128_and(wasm_v128_and(wasm_i8x16_eq(q.R, wasm_i8x16_splat(int8_t(px[0]))), wasm_i8x16_eq(q.G, wasm_i8x16_splat(int8_t(px[1])))), wasm_i8x16_eq(q.B, wasm_i8x16_splat(int8_t(px[2])))))) max16 = lone(px[0], px[1], px[2], 0), min16 = lone(px[0], px[1], px[2], 1);
    else {
        q.rg[0] = wasm_i8x16_shuffle(q.R, q.G, 0, 16, 1, 17, 2, 18, 3, 19, 4, 20, 5, 21, 6, 22, 7, 23); q.rg[1] = wasm_i8x16_shuffle(q.R, q.G, 8, 24, 9, 25, 10, 26, 11, 27, 12, 28, 13, 29, 14, 30, 15, 31); q.b0[0] = wasm_u16x8_extend_low_u8x16(q.B); q.b0[1] = wasm_u16x8_extend_high_u8x16(q.B); q.sum[0] = sum16(q.R); q.sum[1] = sum16(q.G); q.sum[2] = sum16(q.B);
        int cov[6], wide[3]; { const v128_t* c[3] = {&q.R, &q.G, &q.B}; v128_t l[3], h[3]; for (int k = 0; k < 3; k++) { wide[k] = most(*c[k]) - least(*c[k]); const v128_t mu = wasm_i16x8_splat(int16_t((q.sum[k] + 8) >> 4)); l[k] = wasm_i16x8_sub(wasm_u16x8_extend_low_u8x16(*c[k]), mu); h[k] = wasm_i16x8_sub(wasm_u16x8_extend_high_u8x16(*c[k]), mu); }
            for (int a = 0, n = 0; a < 3; a++) for (int b = a; b < 3; b++) cov[n++] = sum4(wasm_i32x4_add(wasm_i32x4_dot_i16x8(l[a], l[b]), wasm_i32x4_dot_i16x8(h[a], h[b]))); }
        float covf[6], vfr, vfg, vfb; for (int k = 0; k < 6; k++) covf[k] = cov[k] / 255.0f; vfr = (float)wide[0]; vfg = (float)wide[1]; vfb = (float)wide[2];
        for (int iter = 0; iter < 4; iter++) { float r = vfr * covf[0] + vfg * covf[1] + vfb * covf[2]; float g = vfr * covf[1] + vfg * covf[3] + vfb * covf[4]; float b = vfr * covf[2] + vfg * covf[4] + vfb * covf[5]; vfr = r; vfg = g; vfb = b; }
        double magn = __builtin_fabs(vfr); if (__builtin_fabs(vfg) > magn) magn = __builtin_fabs(vfg); if (__builtin_fabs(vfb) > magn) magn = __builtin_fabs(vfb); int vr, vg, vb; if (magn < 4.0f) vr = 299, vg = 587, vb = 114; else { magn = 512.0 / magn; vr = (int)(vfr * magn); vg = (int)(vfg * magn); vb = (int)(vfb * magn); }
        {   // the first of the farthest on either side
            v128_t d[4], e[4]; dots(q, vr, vg, vb, d); v128_t x = wasm_i32x4_min(wasm_i32x4_min(d[0], d[1]), wasm_i32x4_min(d[2], d[3])), y = wasm_i32x4_max(wasm_i32x4_max(d[0], d[1]), wasm_i32x4_max(d[2], d[3])); x = wasm_i32x4_min(x, wasm_i32x4_shuffle(x, x, 2, 3, 0, 1)); x = wasm_i32x4_min(x, wasm_i32x4_shuffle(x, x, 1, 0, 3, 2)); y = wasm_i32x4_max(y, wasm_i32x4_shuffle(y, y, 2, 3, 0, 1)); y = wasm_i32x4_max(y, wasm_i32x4_shuffle(y, y, 1, 0, 3, 2));
            for (int k = 0; k < 4; k++) e[k] = wasm_i32x4_eq(d[k], x); const uint8_t* l = px + 4 * __builtin_ctz(bitsOf(e)); for (int k = 0; k < 4; k++) e[k] = wasm_i32x4_eq(d[k], y); const uint8_t* h = px + 4 * __builtin_ctz(bitsOf(e));
            auto as16 = [](const uint8_t* c) { return unsigned(uint16_t((mul8(c[0], 31) << 11) + (mul8(c[1], 63) << 5) + mul8(c[2], 31))); }; max16 = as16(h); min16 = as16(l); }
        if (max16 != min16) match(q, max16, min16, lo, hi); else lo = hi = 0;
        const unsigned was0 = max16, was1 = min16; const uint32_t one = lo & ~hi & 0xffff, two = hi & ~lo & 0xffff, three = lo & hi & 0xffff;
        if (!(lo | hi) || one == 0xffff || two == 0xffff || three == 0xffff) { const int r = (q.sum[0] + 8) >> 4, g = (q.sum[1] + 8) >> 4, b = (q.sum[2] + 8) >> 4; max16 = lone(r, g, b, 0); min16 = lone(r, g, b, 1); }
        else {
            const int n1 = __builtin_popcount(one), n2 = __builtin_popcount(two), n3 = __builtin_popcount(three), n0 = 16 - n1 - n2 - n3, xx = 9 * n0 + 4 * n2 + n3, yy = 9 * n1 + n2 + 4 * n3, xy = 2 * n2 + 2 * n3;
            const v128_t bit = wasm_u8x16_const(1, 2, 4, 8, 16, 32, 64, 128, 1, 2, 4, 8, 16, 32, 64, 128); auto on = [&](uint32_t m) { return wasm_i8x16_ne(wasm_v128_and(wasm_i8x16_shuffle(wasm_i32x4_splat(int(m)), wasm_i32x4_splat(int(m)), 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1), bit), wasm_i8x16_const_splat(0)); };
            const v128_t L = on(lo), H = on(hi), w = wasm_v128_bitselect(wasm_v128_bitselect(wasm_i8x16_const_splat(1), wasm_i8x16_const_splat(2), L), wasm_v128_andnot(wasm_i8x16_const_splat(3), L), H);      // 3, 0, 2, 1 for the four steps
            auto weighed = [&](v128_t c) { return sum4(wasm_i32x4_add(wasm_u32x4_extadd_pairwise_u16x8(wasm_u16x8_extmul_low_u8x16(c, w)), wasm_u32x4_extadd_pairwise_u16x8(wasm_u16x8_extmul_high_u8x16(c, w)))); };
            const int At1_r = weighed(q.R), At1_g = weighed(q.G), At1_b = weighed(q.B), At2_r = 3 * q.sum[0] - At1_r, At2_g = 3 * q.sum[1] - At1_g, At2_b = 3 * q.sum[2] - At1_b; const float f = 3.0f / 255.0f / (xx * yy - xy * xy);
            max16 = quant5((At1_r * yy - At2_r * xy) * f) << 11; max16 |= quant6((At1_g * yy - At2_g * xy) * f) << 5; max16 |= quant5((At1_b * yy - At2_b * xy) * f) << 0;
            min16 = quant5((At2_r * xx - At1_r * xy) * f) << 11; min16 |= quant6((At2_g * xx - At1_g * xy) * f) << 5; min16 |= quant5((At2_b * xx - At1_b * xy) * f) << 0; max16 &= 0xffff; min16 &= 0xffff; }
        if (max16 != was0 || min16 != was1) { if (max16 != min16) match(q, max16, min16, lo, hi); else lo = hi = 0; }
    }
    uint32_t mask = spread(lo & 0xffff) | spread(hi & 0xffff) << 1; if (max16 < min16) { std::swap(max16, min16); mask ^= 0x55555555; } o[0] = uint8_t(max16); o[1] = uint8_t(max16 >> 8); o[2] = uint8_t(min16); o[3] = uint8_t(min16 >> 8); memcpy(o + 4, &mask, 4);
}
// the same for telephones: what `colours` and `opacity` of blocks4.cpp do, pixels side by side instead of one after the other
static const int STEP[8][2] = {{2, 8}, {5, 17}, {9, 29}, {13, 42}, {18, 60}, {24, 80}, {33, 106}, {47, 183}}, GROW[4][8] = {{-3, -6, -9, -15, 2, 5, 8, 14}, {-1, -2, -3, -10, 0, 1, 2, 9}, {-2, -6, -8, -10, 1, 5, 7, 9}, {-3, -5, -7, -9, 2, 4, 6, 8}}, WHICH[4] = {0, 13, 8, 15};
struct Lies { uint16_t at[2][2][256]; };      // eight pixels of a half as bits -> their places in the block, which go down and not across
static const Lies& lies() { static Lies L; static const bool once = [] { for (int f = 0; f < 2; f++) for (int h = 0; h < 2; h++) for (int v = 0; v < 256; v++) { uint16_t o = 0; for (int k = 0; k < 8; k++) if (v >> k & 1) { const int at = f ? h * 8 + k : k / 2 * 4 + (k & 1) + h * 2; o |= uint16_t(1 << (at % 4 * 4 + at / 4)); } L.at[f][h][v] = o; } return true; }(); (void)once; return L; }
struct Planes { v128_t c[4]; };
static inline Planes planes(const uint8_t* px) { const v128_t p0 = wasm_v128_load(px), p1 = wasm_v128_load(px + 16), p2 = wasm_v128_load(px + 32), p3 = wasm_v128_load(px + 48);
    const v128_t a0 = wasm_i8x16_shuffle(p0, p1, 0, 4, 8, 12, 16, 20, 24, 28, 1, 5, 9, 13, 17, 21, 25, 29), a1 = wasm_i8x16_shuffle(p2, p3, 0, 4, 8, 12, 16, 20, 24, 28, 1, 5, 9, 13, 17, 21, 25, 29), a2 = wasm_i8x16_shuffle(p0, p1, 2, 6, 10, 14, 18, 22, 26, 30, 3, 7, 11, 15, 19, 23, 27, 31), a3 = wasm_i8x16_shuffle(p2, p3, 2, 6, 10, 14, 18, 22, 26, 30, 3, 7, 11, 15, 19, 23, 27, 31);
    return {{wasm_i64x2_shuffle(a0, a1, 0, 2), wasm_i64x2_shuffle(a0, a1, 1, 3), wasm_i64x2_shuffle(a2, a3, 0, 2), wasm_i64x2_shuffle(a2, a3, 1, 3)}}; }
static inline int nearest(const v128_t (&q)[3], const int c[3], const int w[3], int& far, int& neg, int& table) {      // q: eight pixels of a half, 16 bits each
    v128_t lo = wasm_i32x4_const_splat(0), hi = lo, so = lo, sh = lo; for (int j = 0; j < 3; j++) { const v128_t d = wasm_i16x8_sub(q[j], wasm_i16x8_splat(int16_t(c[j]))), m = wasm_i16x8_splat(int16_t(w[j])), W = wasm_i32x4_splat(w[j]); lo = wasm_i32x4_add(lo, wasm_i32x4_extmul_low_i16x8(d, m)); hi = wasm_i32x4_add(hi, wasm_i32x4_extmul_high_i16x8(d, m)); so = wasm_i32x4_add(so, wasm_i32x4_mul(wasm_i32x4_extmul_low_i16x8(d, d), W)); sh = wasm_i32x4_add(sh, wasm_i32x4_mul(wasm_i32x4_extmul_high_i16x8(d, d), W)); }
    auto part = [](v128_t x) { return wasm_i32x4_shr(wasm_i32x4_add(x, wasm_u32x4_shr(wasm_i32x4_shr(x, 31), 24)), 8); }; const v128_t l = wasm_i16x8_narrow_i32x4(part(lo), part(hi)), m = wasm_i16x8_abs(l); const int own = sum4(wasm_i32x4_sub(wasm_i32x4_add(wasm_i32x4_shr(so, 8), wasm_i32x4_shr(sh, 8)), wasm_i32x4_dot_i16x8(l, l)));
    int least = 1 << 30; v128_t over = lo; for (int t = 0; t < 8; t++) { const v128_t f = wasm_i16x8_gt(m, wasm_i16x8_splat(int16_t((STEP[t][0] + STEP[t][1]) / 2))), d = wasm_i16x8_sub(m, wasm_v128_bitselect(wasm_i16x8_splat(int16_t(STEP[t][1])), wasm_i16x8_splat(int16_t(STEP[t][0])), f)); const int e = sum4(wasm_i32x4_dot_i16x8(d, d)); if (e < least) least = e, table = t, over = f; }
    far = int(wasm_i16x8_bitmask(over)); neg = int(wasm_i16x8_bitmask(l)); return least + own; }
static void etcColours(uint8_t* o, const Planes& p, const int w[3]) {
    const Lies& L = lies(); int least = 1 << 30; uint32_t hi = 0, lo = 0; for (int f = 0; f < 2; f++) {
        v128_t q[2][3]; int m[2][3], c[2][3], u[2][3]; bool near = true; for (int j = 0; j < 3; j++) { const v128_t s = f ? p.c[j] : wasm_i8x16_shuffle(p.c[j], p.c[j], 0, 1, 4, 5, 8, 9, 12, 13, 2, 3, 6, 7, 10, 11, 14, 15); q[0][j] = wasm_u16x8_extend_low_u8x16(s); q[1][j] = wasm_u16x8_extend_high_u8x16(s);
            for (int h = 0; h < 2; h++) m[h][j] = sum4(wasm_u32x4_extadd_pairwise_u16x8(q[h][j])), u[h][j] = (m[h][j] * 31 + 1020) / 2040; const int d = u[1][j] - u[0][j]; near &= d >= -4 && d <= 3; }
        uint32_t head = 0; for (int j = 0; j < 3; j++) if (near) { for (int h = 0; h < 2; h++) c[h][j] = u[h][j] << 3 | u[h][j] >> 2; head |= uint32_t(u[0][j] << 3 | ((u[1][j] - u[0][j]) & 7)) << (24 - 8 * j); } else { for (int h = 0; h < 2; h++) u[h][j] = (m[h][j] * 15 + 1020) / 2040, c[h][j] = u[h][j] * 17; head |= uint32_t(u[0][j] << 4 | u[1][j]) << (24 - 8 * j); }
        int far[2], neg[2], t[2]; const int e = nearest(q[0], c[0], w, far[0], neg[0], t[0]) + nearest(q[1], c[1], w, far[1], neg[1], t[1]); if (e >= least) continue; least = e; hi = head | uint32_t(t[0]) << 5 | uint32_t(t[1]) << 2 | uint32_t(near) << 1 | uint32_t(f);
        lo = uint32_t(L.at[f][0][far[0]] | L.at[f][1][far[1]]) | uint32_t(L.at[f][0][neg[0]] | L.at[f][1][neg[1]]) << 16; }
    for (int k = 0; k < 4; k++) o[k] = uint8_t(hi >> (24 - 8 * k)), o[4 + k] = uint8_t(lo >> (24 - 8 * k)); }
static void etcOpacity(uint8_t* o, v128_t A) {
    const int lo = dxt5simd::least(A), hi = dxt5simd::most(A); if (lo == hi) { static const uint8_t same[7] = {0x1D, 0x92, 0x49, 0x24, 0x92, 0x49, 0x24}; o[0] = uint8_t(lo); memcpy(o + 1, same, 7); return; }
    int less = 1 << 30; v128_t bits = A; for (int n = 0; n < 4; n++) { const int* T = GROW[n]; const int down = T[3], up = T[7], mul = std::max(1, std::min(15, (hi - lo + (up - down) / 2) / (up - down))), base = std::max(0, std::min(255, lo - down * mul)); v128_t d0 = wasm_i8x16_const_splat(-1), i0 = wasm_i8x16_const_splat(0);
        for (int i = 0; i < 8; i++) { const v128_t v = wasm_i8x16_splat(int8_t(uint8_t(std::max(0, std::min(255, base + T[i] * mul))))), d = wasm_v128_or(wasm_u8x16_sub_sat(v, A), wasm_u8x16_sub_sat(A, v)); if (i) i0 = wasm_v128_bitselect(wasm_i8x16_splat(int8_t(i)), i0, wasm_u8x16_lt(d, d0)); d0 = wasm_u8x16_min(d0, d); }
        const v128_t a = wasm_u16x8_extmul_low_u8x16(d0, d0), b = wasm_u16x8_extmul_high_u8x16(d0, d0); const int e = sum4(wasm_i32x4_add(wasm_u32x4_extadd_pairwise_u16x8(a), wasm_u32x4_extadd_pairwise_u16x8(b))); if (e < less) less = e, bits = i0, o[0] = uint8_t(base), o[1] = uint8_t(mul << 4 | WHICH[n]); }
    bits = wasm_i8x16_shuffle(bits, bits, 0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15); uint8_t i[16]; wasm_v128_store(i, bits); uint64_t b = 0; for (int k = 0; k < 16; k++) b = b << 3 | i[k]; for (int k = 0; k < 6; k++) o[2 + k] = uint8_t(b >> (40 - 8 * k)); }
}
#endif
