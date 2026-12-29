// See tight.h. The format of the rows is that of meshoptimizer's vertex codec, version 1 (third_party/meshoptimizer/vertexcodec.cpp): blocks of at most 256 things; for each block two bits a plane say how its bytes lie (0: groups of 16 in 0, 1, 2 or 4 bits, 1: in 1, 2, 4 or 8, 2: all
// nothing, 3: as they are); at the end the first thing and how the differences were taken. Which of these ways it takes hangs on the differences alone, so they need not be told.
#include "tight.h"
#include <cstring>
#if defined(__wasm_simd128__)
#include <wasm_simd128.h>
#elif defined(__SSE2__)
#include <emmintrin.h>
#endif
namespace {
const size_t GROUP = 16; const uint32_t MARK = 0x31484754;      // "TGH1"
size_t blockOf(size_t s) { const size_t r = (8192 / s) & ~(GROUP - 1); return r < 256 ? r : 256; }
size_t tailOf(size_t s) { return s + s / 4 < 24 ? 24 : s + s / 4; }
// For 16 bytes: which are at least 1, 3, 15
struct Masks { uint32_t a, b, c; };
#if defined(__wasm_simd128__)
inline Masks masks(const uint8_t* p) { const v128_t v = wasm_v128_load(p); return {uint32_t(wasm_i8x16_bitmask(wasm_i8x16_ne(v, wasm_i8x16_splat(0)))), uint32_t(wasm_i8x16_bitmask(wasm_u8x16_ge(v, wasm_i8x16_splat(3)))), uint32_t(wasm_i8x16_bitmask(wasm_u8x16_ge(v, wasm_i8x16_splat(15))))}; }
#elif defined(__SSE2__)
inline Masks masks(const uint8_t* p) { const __m128i v = _mm_loadu_si128((const __m128i*)p); auto ge = [&](char k) { const __m128i q = _mm_set1_epi8(k); return uint32_t(_mm_movemask_epi8(_mm_cmpeq_epi8(_mm_max_epu8(v, q), v))); }; return {ge(1), ge(3), ge(15)}; }
#else
inline Masks masks(const uint8_t* p) { Masks m{0, 0, 0}; for (uint32_t k = 0; k < 16; k++) m.a |= uint32_t(p[k] >= 1) << k, m.b |= uint32_t(p[k] >= 3) << k, m.c |= uint32_t(p[k] >= 15) << k; return m; }
#endif
inline size_t many(uint32_t m) { return size_t(__builtin_popcount(m)); }
inline uint8_t* rest(uint8_t* to, const uint8_t* p, uint32_t m) { for (; m; m &= m - 1) *to++ = p[__builtin_ctz(m)]; return to; }
uint8_t* group(uint8_t* to, const uint8_t* p, int bits, const Masks& m) {
    if (bits == 0) return to; if (bits == 8) { memcpy(to, p, 16); return to + 16; } if (bits == 1) { to[0] = uint8_t(m.a); to[1] = uint8_t(m.a >> 8); return rest(to + 2, p, m.a); }
    if (bits == 2) { for (int k = 0; k < 4; k++) { uint32_t v; memcpy(&v, p + k * 4, 4); const uint32_t h = (m.b >> (k * 4)) & 15, f = ((h * 0x00204081u) & 0x01010101u) * 3; v = (v & ~(f * 85)) | f; /* those that are too large: all ones */ to[k] = uint8_t(((v & 3) << 6) | ((v >> 8 & 3) << 4) | ((v >> 16 & 3) << 2) | (v >> 24 & 3)); } return rest(to + 4, p, m.b); }
    for (int k = 0; k < 8; k++) { const uint8_t a = p[2 * k] < 15 ? p[2 * k] : 15, b = p[2 * k + 1] < 15 ? p[2 * k + 1] : 15; to[k] = uint8_t(a << 4 | b); } return rest(to + 8, p, m.c); }
}
size_t bitsAgain(uint8_t* to, size_t room, const uint8_t* planes, size_t n, size_t s, const uint8_t* first, const uint8_t* channels) {
    uint8_t* const begin = to; uint8_t* const end = to + room; if (room < 1) return 0; *to++ = 0xa1; const size_t B = blockOf(s); uint8_t last[256]; Masks M[16];
    for (size_t from = 0; from < n; from += B) {
        const size_t c = n - from < B ? n - from : B, groups = (c + GROUP - 1) / GROUP; if (size_t(end - to) < s / 4) return 0; uint8_t* control = to; memset(control, 0, s / 4); to += s / 4;
        for (size_t k = 0; k < s; k++) {
            const uint8_t* p = planes + k * n + from; if (c % GROUP) { memcpy(last, p, c); memset(last + c, 0, groups * GROUP - c); p = last; }
            size_t head = (groups + 3) / 4, e0 = head, e1 = head; uint32_t any = 0; for (size_t g = 0; g < groups; g++) { const Masks m = M[g] = masks(p + g * GROUP); any |= m.a; size_t q = 2 + many(m.a), q2 = 4 + many(m.b), q4 = 8 + many(m.c); q = q < q2 ? q : q2; q = q < q4 ? q : q4; e0 += m.a ? q : 0; e1 += q < 16 ? q : 16; }
            const int how = !any ? 2 : e0 < c || e1 < c ? e0 < e1 ? 0 : 1 : 3; control[k / 4] |= uint8_t(how << ((k % 4) * 2)); if (how == 2) continue; if (how == 3) { if (size_t(end - to) < c) return 0; memcpy(to, p, c); to += c; continue; }
            if (size_t(end - to) < head) return 0; uint8_t* h = to; memset(h, 0, head); to += head; static const int BITS[5] = {0, 1, 2, 4, 8}; const int* bits = BITS + how; int was = -1;
            for (size_t g = 0; g < groups; g++) {
                if (size_t(end - to) < 24) return 0; const Masks& m = M[g]; const size_t NONE = size_t(-1), size[4] = {how ? 2 + many(m.a) : m.a ? NONE : 0, how ? 4 + many(m.b) : 2 + many(m.a), how ? 8 + many(m.c) : 4 + many(m.b), how ? 16 : 8 + many(m.c)};
                int best = 3; size_t least = size[3]; for (int j = 0; j < 3; j++) if (size[j] < least || (size[j] == least && bits[j] == was && bits[best] != 8)) best = j, least = size[j];
                h[g / 4] |= uint8_t(best << ((g % 4) * 2)); was = bits[best]; to = group(to, p + g * GROUP, was, m); } } }
    const size_t tail = s + s / 4, pad = tailOf(s); if (size_t(end - to) < pad) return 0; memset(to, 0, pad - tail); to += pad - tail; memcpy(to, first, s); to += s; memcpy(to, channels, s / 4); return size_t(to + s / 4 - begin);
}
// ---- the other way, in the bundler ---------------------------------------------------------------------------------------------------------------------
namespace {
// One plane of one block: reads c bytes of it to o (which has room for whole groups). null: this is no such plane
const uint8_t* plane(const uint8_t* p, const uint8_t* end, int how, size_t c, uint8_t* o) {
    if (how == 2) { memset(o, 0, c); return p; } if (how == 3) { if (size_t(end - p) < c) return nullptr; memcpy(o, p, c); return p + c; }
    const size_t groups = (c + GROUP - 1) / GROUP, head = (groups + 3) / 4; if (size_t(end - p) < head) return nullptr; const uint8_t* h = p; p += head; static const int BITS[5] = {0, 1, 2, 4, 8};
    for (size_t g = 0; g < groups; g++) {
        const int bits = BITS[how + ((h[g / 4] >> ((g % 4) * 2)) & 3)]; uint8_t* q = o + g * GROUP; if (!bits) { memset(q, 0, 16); continue; } const size_t fixed = size_t(bits) * 2; if (size_t(end - p) < fixed) return nullptr; if (bits == 8) { memcpy(q, p, 16); p += 16; continue; }
        const uint8_t full = uint8_t((1 << bits) - 1); const uint8_t* more = p + fixed; for (size_t k = 0; k < 16; k++) { const uint8_t v = bits == 1 ? (p[k / 8] >> (k % 8)) & 1 : bits == 2 ? (p[k / 4] >> (6 - 2 * (k % 4))) & 3 : (p[k / 2] >> (k % 2 ? 0 : 4)) & 15; if (v < full) { q[k] = v; continue; } if (more >= end) return nullptr; q[k] = *more++; } p = more; }
    return p;
}
struct Row { size_t s = 0, n = 0; std::vector<uint8_t> planes; };
// Is this a row, and of how many things of what size? Neither is told by the bytes; whatever gives the same bytes again will do
bool rowOf(const uint8_t* d, size_t len, Row& r) {
    std::vector<uint8_t> again; uint8_t b[256 + 16]; static std::vector<uint8_t> block; block.resize(256 * 272);
    for (size_t s = 4; s <= 256; s += 4) {
        const size_t tail = tailOf(s), B = blockOf(s); if (len < 1 + s / 4 + tail) break; const uint8_t* const end = d + len - tail; const uint8_t* ch = d + len - s / 4; bool well = true; for (size_t k = 0; k < s / 4 && well; k++) well = ch[k] < 2 || ((ch[k] & 15) == 2 && ch[k] >> 4 < 8); for (size_t k = s + s / 4; k < tail && well; k++) well = !end[k - s - s / 4]; if (!well) continue;
        const uint8_t* p = d + 1; std::vector<std::vector<uint8_t>> P(s); size_t n = 0, same = 0;
        for (;;) {
            const size_t left = size_t(end - p); if (left < s / 4) break; bool plain = false; for (size_t k = 0; k < s; k++) plain |= ((p[k / 4] >> ((k % 4) * 2)) & 3) == 3; size_t found = 0;
            auto take = [&](size_t c) { const uint8_t* q = p + s / 4; for (size_t k = 0; k < s && q; k++) { q = plane(q, end, (p[k / 4] >> ((k % 4) * 2)) & 3, c, b); if (q && !n && b[0]) q = nullptr; /* the first thing is compared with itself */ if (q) memcpy(&block[k * 272], b, c); } return q; };
            if (left <= s / 4 + s * (B + 16)) for (size_t c = B; c >= 1 && !found; c--) {      // is it the last one?
                if (!plain && c % 16) continue; if (take(c) != end) continue;
                for (size_t e = c; e >= 1 && (plain ? e == c : e + 16 > c) && !found; e--) {
                    r.s = s; r.n = n + e; r.planes.clear(); for (size_t k = 0; k < s; k++) { r.planes.insert(r.planes.end(), P[k].begin(), P[k].end()); r.planes.insert(r.planes.end(), &block[k * 272], &block[k * 272] + e); }
                    again.resize(len + 32); if (bitsAgain(again.data(), again.size(), r.planes.data(), r.n, s, ch - s, ch) == len && !memcmp(again.data(), d, len)) found = e; } }
            if (found) return true; const uint8_t* q = take(B); if (!q || q == end) break; bool still = true; for (size_t k = 0; k < s / 4; k++) still &= p[k] == 0xaa; if ((same = still ? same + 1 : 0) > 64) break; /* a stretch of zeroes in a picture, not thousands of things that are all alike */ for (size_t k = 0; k < s; k++) P[k].insert(P[k].end(), &block[k * 272], &block[k * 272] + B); n += B; p = q; } }
    return false;
}
void put(std::vector<uint8_t>& o, const void* p, size_t n) { o.insert(o.end(), (const uint8_t*)p, (const uint8_t*)p + n); }
}
std::vector<uint8_t> tight(const uint8_t* d, size_t n) {
    std::vector<uint8_t> o; put(o, &MARK, 4); const uint32_t all = uint32_t(n); put(o, &all, 4); size_t from = 0, at = 0; auto literal = [&] { if (at == from) return; const uint8_t op = 1; const uint32_t m = uint32_t(at - from); put(o, &op, 1); put(o, &m, 4); put(o, d + from, m); }; Row r;
    while (at + 6 < n) {
        uint32_t len; memcpy(&len, d + at, 4); if (d[at + 4] != 0xa1 || len < 26 || len > 1u << 21 /* no row is longer: 65,535 things at most */ || len > n - at - 4 || !rowOf(d + at + 4, len, r)) { at++; continue; }
        literal(); const uint8_t op = 2; const uint16_t s = uint16_t(r.s); const uint32_t m = uint32_t(r.n); put(o, &op, 1); put(o, &s, 2); put(o, &m, 4); put(o, d + at + 4 + len - r.s - r.s / 4, r.s + r.s / 4); put(o, r.planes.data(), r.planes.size()); at += 4 + len; from = at; }
    at = n; literal(); o.push_back(0); return o;
}
// ---- in the page ---------------------------------------------------------------------------------------------------------------------------------------
void Loose::on(const uint8_t* d, size_t k) { if (k > size - at) { good = false; return; } at += k; give(who, d, k); }
void Loose::row() {
    const size_t B = blockOf(s), blocks = (n + B - 1) / B, room = 4 + 1 + blocks * (s / 4 + s * (B + 4)) + tailOf(s) + 32; if (rows.size() < room) rows.resize(room); const size_t len = bitsAgain(&rows[4], room - 4, planes.data(), n, s, small + 6, small + 6 + s); if (!len) { good = false; return; }
    const uint32_t l = uint32_t(len); memcpy(&rows[0], &l, 4); on(&rows[0], 4 + len); state = OP; want = 1; have = 0;
}
void Loose::turn() {      // `small` holds all that was wanted
    if (state == HEAD) { uint32_t m; memcpy(&m, small, 4); memcpy(&size, small + 4, 4); if (m != MARK || size > 1u << 30) { good = false; return; } state = OP; want = 1; have = 0; return; }
    if (state == OP) { const uint8_t op = small[0]; have = 0; if (!op) { done = true; good = at == size; return; } if (op == 1) { state = LITERAL; want = 4; return; } if (op == 2) { state = ROW; want = 6; return; } good = false; return; }
    if (state == LITERAL) { memcpy(&left, small, 4); if (left > size - at) good = false; return; }
    if (state == ROW) { if (want == 6) { uint16_t q; memcpy(&q, small, 2); s = q; memcpy(&n, small + 2, 4); if (!s || s % 4 || s > 256 || !n || uint64_t(n) * s > 1u << 30) { good = false; return; } want = 6 + s + s / 4; return; } planes.resize(size_t(n) * s); got = 0; state = PLANES; }
}
void Loose::feed(const uint8_t* d, size_t m) {
    while (m && good && !done) {
        if (state == LITERAL && left) { const size_t k = m < left ? m : left; on(d, k); left -= uint32_t(k); d += k; m -= k; if (!left) state = OP, want = 1, have = 0; continue; }
        if (state == PLANES) { const size_t k = m < planes.size() - got ? m : planes.size() - got; memcpy(planes.data() + got, d, k); got += k; d += k; m -= k; if (got == planes.size()) row(); continue; }
        const size_t k = m < want - have ? m : want - have; memcpy(small + have, d, k); have += k; d += k; m -= k; if (have == want) turn(); }
}
