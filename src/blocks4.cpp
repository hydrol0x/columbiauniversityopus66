#include "blocks4.h"
#include <algorithm>
#include <cstdlib>
#include "stb_dxt.h"
#include "dxt5simd.h"
bool gEtc = false;
unsigned packedForm(bool srgb, bool alpha) { return gEtc ? alpha ? srgb ? 0x9279 : 0x9278 : srgb ? 0x9275 : 0x9274 : alpha ? srgb ? 0x8C4F : 0x83F3 : srgb ? 0x8C4C : 0x83F0; }
// ETC: two halves of a block, each with one colour and a table of four steps lighter or darker. Both ways of halving are tried, and for each half the table that lies nearest.
static const int kStep[8][2] = {{2, 8}, {5, 17}, {9, 29}, {13, 42}, {18, 60}, {24, 80}, {33, 106}, {47, 183}};
static int best(const uint8_t* px, const int* at, const int c[3], const int w[3], uint32_t& bits, int& table) {      // eight pixels of a half; bits: of each pixel its step, set at its place of the block
    int l[8]; long long own = 0; for (int k = 0; k < 8; k++) { const uint8_t* p = px + at[k] * 4; const int d[3] = {p[0] - c[0], p[1] - c[1], p[2] - c[2]}; l[k] = (d[0] * w[0] + d[1] * w[1] + d[2] * w[2]) / 256; own += (d[0] * d[0] * w[0] + d[1] * d[1] * w[1] + d[2] * d[2] * w[2]) / 256 - l[k] * l[k]; }
    long long least = 1LL << 40; for (int t = 0; t < 8; t++) { const int a = kStep[t][0], b = kStep[t][1], mid = (a + b) / 2; long long e = 0; for (int k = 0; k < 8 && e < least; k++) { const int m = std::abs(l[k]), d = m - (m > mid ? b : a); e += d * d; } if (e < least) least = e, table = t; }
    const int mid = (kStep[table][0] + kStep[table][1]) / 2; bits = 0; for (int k = 0; k < 8; k++) { const int col = at[k] % 4 * 4 + at[k] / 4; const uint32_t far = std::abs(l[k]) > mid, neg = l[k] < 0; bits |= far << col | neg << (col + 16); } return int(std::min(least + own, 1LL << 30));
}
static void colours(uint8_t* o, const uint8_t* px, const int w[3]) {
    static const int half[2][2][8] = {{{0, 1, 4, 5, 8, 9, 12, 13}, {2, 3, 6, 7, 10, 11, 14, 15}}, {{0, 1, 2, 3, 4, 5, 6, 7}, {8, 9, 10, 11, 12, 13, 14, 15}}}; int least = 1 << 30; uint32_t hi = 0, lo = 0;
    for (int f = 0; f < 2; f++) {
        int m[2][3]; for (int h = 0; h < 2; h++) for (int j = 0; j < 3; j++) { int s = 0; for (int k = 0; k < 8; k++) s += px[half[f][h][k] * 4 + j]; m[h][j] = s; }      // eight times the mean
        int q[2][3], c[2][3]; bool near = true; for (int j = 0; j < 3; j++) { for (int h = 0; h < 2; h++) q[h][j] = (m[h][j] * 31 + 1020) / 2040; const int d = q[1][j] - q[0][j]; near &= d >= -4 && d <= 3; }
        uint32_t head = 0; if (near) for (int j = 0; j < 3; j++) { for (int h = 0; h < 2; h++) c[h][j] = q[h][j] << 3 | q[h][j] >> 2; head |= uint32_t(q[0][j] << 3 | ((q[1][j] - q[0][j]) & 7)) << (24 - 8 * j); } else for (int j = 0; j < 3; j++) { for (int h = 0; h < 2; h++) { q[h][j] = (m[h][j] * 15 + 1020) / 2040; c[h][j] = q[h][j] * 17; } head |= uint32_t(q[0][j] << 4 | q[1][j]) << (24 - 8 * j); }
        uint32_t b[2]; int t[2]; const int e = best(px, half[f][0], c[0], w, b[0], t[0]) + best(px, half[f][1], c[1], w, b[1], t[1]); if (e >= least) continue; least = e; hi = head | uint32_t(t[0]) << 5 | uint32_t(t[1]) << 2 | uint32_t(near) << 1 | uint32_t(f); lo = b[0] | b[1];
    }
    for (int k = 0; k < 4; k++) o[k] = uint8_t(hi >> (24 - 8 * k)), o[4 + k] = uint8_t(lo >> (24 - 8 * k));
}
static void opacity(uint8_t* o, const uint8_t* px) {      // EAC: a middle, a table of eight steps and by how much they are stretched
    static const int T[16][8] = {{-3, -6, -9, -15, 2, 5, 8, 14}, {-3, -7, -10, -13, 2, 6, 9, 12}, {-2, -5, -8, -13, 1, 4, 7, 12}, {-2, -4, -6, -13, 1, 3, 5, 12}, {-3, -6, -8, -12, 2, 5, 7, 11}, {-3, -7, -9, -11, 2, 6, 8, 10}, {-4, -7, -8, -11, 3, 6, 7, 10}, {-3, -5, -8, -11, 2, 4, 7, 10}, {-2, -6, -8, -10, 1, 5, 7, 9}, {-2, -5, -8, -10, 1, 4, 7, 9}, {-2, -4, -8, -10, 1, 3, 7, 9}, {-2, -5, -7, -10, 1, 4, 6, 9}, {-3, -4, -7, -10, 2, 3, 6, 9}, {-1, -2, -3, -10, 0, 1, 2, 9}, {-4, -6, -8, -9, 3, 5, 7, 8}, {-3, -5, -7, -9, 2, 4, 6, 8}};
    int lo = 255, hi = 0; for (int k = 0; k < 16; k++) { const int a = px[k * 4 + 3]; lo = std::min(lo, a); hi = std::max(hi, a); } if (lo == hi) { o[0] = uint8_t(lo); o[1] = 0x1D; const uint64_t b = 0x924924924924ull; for (int k = 0; k < 6; k++) o[2 + k] = uint8_t(b >> (40 - 8 * k)); return; }      // table 13 has a step of nothing: number 4
    static const int TRY[4] = {0, 13, 8, 15}; int least = 1 << 30; uint64_t bits = 0; for (int n = 0; n < 4; n++) { const int t = TRY[n], down = T[t][3], up = T[t][7], mul = std::max(1, std::min(15, (hi - lo + (up - down) / 2) / (up - down))), base = std::max(0, std::min(255, lo - down * mul)); int e = 0; uint64_t b = 0;
        for (int k = 0; k < 16 && e < least; k++) { const int a = px[k * 4 + 3]; int d0 = 1 << 20, i0 = 0; for (int i = 0; i < 8; i++) { const int d = std::abs(std::max(0, std::min(255, base + T[t][i] * mul)) - a); if (d < d0) d0 = d, i0 = i; } e += d0 * d0; const int col = k % 4 * 4 + k / 4; b |= uint64_t(i0) << (45 - 3 * col); }
        if (e < least) { least = e; bits = b; o[0] = uint8_t(base); o[1] = uint8_t(mul << 4 | t); } }
    for (int k = 0; k < 6; k++) o[2 + k] = uint8_t(bits >> (40 - 8 * k));
}
void packBlock(uint8_t* o, const uint8_t* px, bool alpha, int mode, bool slopes) {
#ifdef DXT5_SIMD
    if (!gEtc && alpha && mode == STB_DXT_NORMAL) { dxt5simd::block(o, px); return; }
#endif
    if (!gEtc) { stb_compress_dxt_block(o, px, alpha, mode); return; } static const int see[3] = {77, 150, 29}, lean[3] = {40, 196, 20};
#ifdef DXT5_SIMD
    { const dxt5simd::Planes p = dxt5simd::planes(px); if (alpha) { dxt5simd::etcOpacity(o, p.c[3]); o += 8; } dxt5simd::etcColours(o, p, slopes ? lean : see); return; }
#endif
    if (alpha) { opacity(o, px); o += 8; } colours(o, px, slopes ? lean : see);
}
