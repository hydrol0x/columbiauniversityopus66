#include "press.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include "blocks4.h"
#include "stb_dxt.h"
#if defined(__wasm_simd128__) && !defined(STB_ALONE)
#include <wasm_simd128.h>
#define PRESS_SIMD
// The three loops over all pixels, four or eight at a time: the same sums, the same bytes (web/test/press.mjs)
static inline v128_t each(v128_t p, int shift) { return wasm_f32x4_convert_i32x4(wasm_v128_and(wasm_u32x4_shr(p, shift), wasm_i32x4_const_splat(255))); }
static inline v128_t lean(v128_t p, int shift) { return wasm_f32x4_sub(wasm_f32x4_mul(each(p, shift), wasm_f32x4_const_splat(1 / 127.5f)), wasm_f32x4_const_splat(1)); }
static size_t squares(const uint8_t* im, float* var, size_t n) { size_t i = 0; for (; i + 4 <= n; i += 4) { const v128_t p = wasm_v128_load(im + i * 4), x = lean(p, 24), y = lean(p, 8); wasm_v128_store(var + i, wasm_f32x4_add(wasm_f32x4_mul(x, x), wasm_f32x4_mul(y, y))); } return i; }
static size_t rougher(uint8_t* im, const float* var, size_t n) { size_t i = 0; for (; i + 4 <= n; i += 4) { const v128_t p = wasm_v128_load(im + i * 4), x = lean(p, 24), y = lean(p, 8), r = wasm_f32x4_mul(each(p, 0), wasm_f32x4_const_splat(1 / 255.f)), q = wasm_f32x4_mul(r, r), more = wasm_f32x4_max(wasm_f32x4_const_splat(0), wasm_f32x4_sub(wasm_v128_load(var + i), wasm_f32x4_add(wasm_f32x4_mul(x, x), wasm_f32x4_mul(y, y))));
    const v128_t o = wasm_i32x4_trunc_sat_f32x4(wasm_f32x4_add(wasm_f32x4_mul(wasm_f32x4_min(wasm_f32x4_const_splat(1), wasm_f32x4_sqrt(wasm_f32x4_sqrt(wasm_f32x4_add(wasm_f32x4_mul(q, q), more)))), wasm_f32x4_const_splat(255)), wasm_f32x4_const_splat(.5f))); wasm_v128_store(im + i * 4, wasm_v128_or(wasm_v128_and(p, wasm_i32x4_const_splat(int(0xff00ff00))), wasm_v128_or(o, wasm_i32x4_shl(o, 16)))); } return i; }
static int halfRow(const uint8_t* a, const uint8_t* b, uint8_t* d, int n) { int x = 0; for (; x + 4 <= n; x += 4) { v128_t s[2]; for (int k = 0; k < 2; k++) { const v128_t p = wasm_v128_load(a + x * 8 + k * 16), q = wasm_v128_load(b + x * 8 + k * 16), t = wasm_i16x8_add(wasm_u16x8_extend_low_u8x16(p), wasm_u16x8_extend_low_u8x16(q)), u = wasm_i16x8_add(wasm_u16x8_extend_high_u8x16(p), wasm_u16x8_extend_high_u8x16(q)); s[k] = wasm_u16x8_shr(wasm_i16x8_add(wasm_i16x8_add(wasm_i64x2_shuffle(t, u, 0, 2), wasm_i64x2_shuffle(t, u, 1, 3)), wasm_i16x8_const_splat(2)), 2); } wasm_v128_store(d + x * 4, wasm_u8x16_narrow_i16x8(s[0], s[1])); } return x; }
#define PRESS_FROM(done) done      // what is left for the loop that follows
#else
#define PRESS_FROM(done) 0
#endif
std::vector<size_t> pressLevels(int size, bool bc) { std::vector<size_t> at{0}; for (int l = 0; !l || (size >> l) > 0; l++) { const size_t s = size_t(std::max(1, size >> l)), b = std::max<size_t>(1, s / 4); at.push_back(at.back() + (bc ? b * b * 16 : s * s * 4)); } return at; }
void pressHeight(std::vector<uint8_t>& im, const uint8_t* high, int step) { for (size_t i = 0; i < im.size() / 4; i++) im[i * 4 + 3] = high ? high[i * size_t(step)] : 255; }
void pressLean(std::vector<uint8_t>& im, int kind) { if (kind == 1) for (size_t i = 0; i < im.size(); i += 4) { uint8_t nx = im[i], ny = im[i + 1], r = im[i + 2]; im[i] = r; im[i + 1] = ny; im[i + 2] = r; im[i + 3] = nx; } }
std::vector<uint8_t> pressHalf(const std::vector<uint8_t>& s, int n) { std::vector<uint8_t> d(size_t(n / 2) * (n / 2) * 4); for (int y = 0; y < n / 2; y++) for (int x = PRESS_FROM(halfRow(&s[size_t(y * 2 * n) * 4], &s[size_t(y * 2 * n + n) * 4], &d[size_t(y * (n / 2)) * 4], n / 2)); x < n / 2; x++) { const uint8_t *a = &s[size_t(y * 2 * n + x * 2) * 4], *b = a + n * 4; for (int k = 0; k < 4; k++) d[size_t(y * (n / 2) + x) * 4 + k] = uint8_t((a[k] + a[k + 4] + b[k] + b[k + 4] + 2) >> 2); } return d; }
void pressRow(const std::vector<uint8_t>& im, int s, int by, uint8_t* o, int kind) { uint8_t blk[64]; for (int bx = 0; bx < std::max(1, s / 4); bx++) { for (int y = 0; y < 4; y++) for (int x = 0; x < 4; x++) memcpy(&blk[(y * 4 + x) * 4], &im[size_t(std::min(s - 1, by * 4 + y) * s + std::min(s - 1, bx * 4 + x)) * 4], 4); packBlock(&o[size_t(bx) * 16], blk, true, STB_DXT_NORMAL, kind == 1); } }
void pressLayer(std::vector<uint8_t>& im, int w, const Press& p, std::vector<uint8_t>& out) {
    const std::vector<size_t> at = pressLevels(p.size, p.bc); const int levels = int(at.size()) - 1; while (w > p.size) { im = pressHalf(im, w); w /= 2; } pressLean(im, p.kind);
    out.assign(at.back(), 0); int s = w; std::vector<float> var; std::vector<uint8_t> mean; if (p.gloss) { var.resize(size_t(w) * w); for (size_t i = PRESS_FROM(squares(im.data(), var.data(), var.size())); i < var.size(); i++) { float x = im[i * 4 + 3] / 127.5f - 1, y = im[i * 4 + 1] / 127.5f - 1; var[i] = x * x + y * y; } }
    for (int l = 0; l < levels; l++) {
        if (!var.empty()) { mean = im; for (size_t i = PRESS_FROM(rougher(im.data(), var.data(), var.size())); i < var.size(); i++) { float x = im[i * 4 + 3] / 127.5f - 1, y = im[i * 4 + 1] / 127.5f - 1, r = im[i * 4] / 255.f; r = std::sqrt(std::sqrt(r * r * r * r + std::max(0.f, var[i] - x * x - y * y))); im[i * 4] = im[i * 4 + 2] = uint8_t(std::min(1.f, r) * 255 + .5f); } }
        uint8_t* o = &out[at[size_t(l)]]; if (!p.bc) memcpy(o, im.data(), std::min(im.size(), at[size_t(l) + 1] - at[size_t(l)])); else { const int bw = std::max(1, s / 4); for (int by = 0; by < bw; by++) pressRow(im, s, by, &o[size_t(by * bw) * 16], p.kind); }
        if (!var.empty()) { im = mean; if (s > 1) { std::vector<float> v(size_t(s / 2) * (s / 2)); for (int y = 0; y < s / 2; y++) for (int x = 0; x < s / 2; x++) { const float* a = &var[size_t(y * 2) * s + x * 2]; v[size_t(y) * (s / 2) + x] = (a[0] + a[1] + a[s] + a[s + 1]) / 4; } var.swap(v); } }
        if (s > 1) { im = pressHalf(im, s); s /= 2; }
    }
}
bool pressed(const std::vector<uint8_t>& f, const Press& p, size_t bytes) { PressHead h; if (f.size() != sizeof h + bytes || memcmp(f.data(), h.mark, 4)) return false; memcpy(&h, f.data(), sizeof h); return h.size == p.size && bool(h.bc) == p.bc && (!p.bc || bool(h.etc) == gEtc) && h.kind == p.kind && bool(h.gloss) == p.gloss; }
