// The kept world, see kept.h. One file for the world and one for every part, all under one name: KEY.world.world, KEY.walls.world ... So a start that needs a part which no other start has made (the walk needs walls, a
// picture does not) only adds that one, and of a damaged file only that part is made anew. A file: blocks of up to a megabyte, each packed for itself and with a number that tells whether it is whole; at the end a list of them.
#include "kept.h"
#include "core.h"
#include "load.h"
#include "world.h"
#include <algorithm>
#include <atomic>
#include <cerrno>
#include <cmath>
#include <csignal>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <new>
#ifndef __EMSCRIPTEN__
#include <dirent.h>
#include <sys/stat.h>
#include <unistd.h>
#ifdef _WIN32
#include "winfile.h"
#define stat _stat64      // sizes beyond two gigabytes
static const void* memmem(const void* hay, size_t n, const void* needle, size_t m) { const char *h = static_cast<const char*>(hay), *q = static_cast<const char*>(needle); while (n >= m) { const char* p = static_cast<const char*>(memchr(h, *q, n - m + 1)); if (!p) return nullptr; if (!memcmp(p, q, m)) return p; n -= size_t(p + 1 - h); h = p + 1; } return nullptr; }
#else
#include <fcntl.h>
#include <sys/mman.h>
#include <sys/statvfs.h>
#endif
#ifdef __APPLE__
#include <mach-o/dyld.h>
#endif
#ifndef _WIN32
extern char** environ;
#endif
std::string cacheDir();      // render.cpp
void keepsTraffic(kept::File&); void keepsRoofs(kept::File&); void keepsSprigs(kept::File&); void keepsMarkings(kept::File&); void keepsRooms(kept::File&); void keepsFlora(kept::File&); void keepsStrings(kept::File&); void keepsFountains(kept::File&); void keepsCascade(kept::File&); void keepsParks(kept::File&); namespace chapel { void keeps(kept::File&); }      // variables outside of World, each beside the ones it hands over
namespace kept {
// ---- numbers that tell whether something is the same --------------------------------------------------------------------
static inline uint64_t mix(uint64_t a, uint64_t b) { const unsigned __int128 m = (unsigned __int128)(a ^ 0x9E3779B97F4A7C15ull) * (b ^ 0xE7037ED1A0B428DBull); return uint64_t(m) ^ uint64_t(m >> 64); }
static uint64_t sum(const uint8_t* p, size_t n, uint64_t s = 1) {      // four rows, each of which keeps what it has seen: nothing that follows, zeros least of all, may make them forget it
    uint64_t a[4] = {s, s ^ 0x8EBC6AF09C88C6E3ull, s ^ 0x589965CC75374CC3ull, s ^ 0x1D8E4E27C47D124Full}, w[8]; const size_t all = n; auto take = [&] { for (int k = 0; k < 4; k++) a[k] = mix(w[k * 2] ^ a[k], w[k * 2 + 1]) + (a[k] << 23 | a[k] >> 41); };
    for (; n >= 64; n -= 64, p += 64) { memcpy(w, p, 64); take(); } memset(w, 0, 64); if (n) memcpy(w, p, n); take(); return mix(mix(mix(a[0] ^ all, a[1]) ^ a[2], a[3]) + a[0], a[1] ^ a[2]);
}
// ---- packing: differences from one record to the next, byte by byte in rows of their own, then what repeats is only named --------------
static void spread(const uint8_t* s, size_t n, size_t st, uint8_t* d) {      // records of st bytes, a multiple of four
    const size_t r = n / st, q = st / 4; for (size_t c = 0; c < q; c++) { uint32_t was = 0; uint8_t* o = d + c * 4 * r; for (size_t k = 0; k < r; k++) { uint32_t x; memcpy(&x, s + k * st + c * 4, 4); const uint32_t e = x - was; was = x; o[k] = uint8_t(e); o[k + r] = uint8_t(e >> 8); o[k + 2 * r] = uint8_t(e >> 16); o[k + 3 * r] = uint8_t(e >> 24); } }
    memcpy(d + r * st, s + r * st, n - r * st);
}
static void gather(const uint8_t* s, size_t n, size_t st, uint8_t* d) {
    const size_t r = n / st, q = st / 4; for (size_t c = 0; c < q; c++) { uint32_t was = 0; const uint8_t* o = s + c * 4 * r; for (size_t k = 0; k < r; k++) { was += uint32_t(o[k]) | uint32_t(o[k + r]) << 8 | uint32_t(o[k + 2 * r]) << 16 | uint32_t(o[k + 3 * r]) << 24; memcpy(d + k * st + c * 4, &was, 4); } }
    memcpy(d + r * st, s + r * st, n - r * st);
}
// Runs of plain bytes and repeats from up to 64 KB back: a byte with both lengths (15: more follows), the plain bytes, two bytes how far back. The last run has no repeat.
static void lengthOut(std::vector<uint8_t>& o, size_t n) { for (; n >= 255; n -= 255) o.push_back(255); o.push_back(uint8_t(n)); }
static bool squeeze(const uint8_t* s, size_t n, std::vector<uint8_t>& o) {      // false: not worth it
    o.clear(); o.reserve(n); static thread_local std::vector<uint32_t> tab; tab.assign(1 << 14, 0); size_t from = 0, k = 1, miss = 0; auto word = [&](size_t i) { uint32_t x; memcpy(&x, s + i, 4); return x; };
    auto put = [&](size_t upto, size_t len, size_t back) { const size_t lit = upto - from, m = len ? len - 4 : 0; o.push_back(uint8_t(std::min<size_t>(lit, 15) << 4 | std::min<size_t>(m, 15))); if (lit >= 15) lengthOut(o, lit - 15); o.insert(o.end(), s + from, s + upto); if (!len) return; o.push_back(uint8_t(back)); o.push_back(uint8_t(back >> 8)); if (m >= 15) lengthOut(o, m - 15); };
    while (k + 12 < n) {
        const uint32_t x = word(k), h = (x * 2654435761u) >> 18; const size_t c = tab[h]; tab[h] = uint32_t(k); if (k - c > 65535 || word(c) != x || c >= k) { k += 1 + (miss++ >> 6); continue; } miss = 0;
        size_t len = 4; while (k + len + 8 < n) { uint64_t a, b; memcpy(&a, s + k + len, 8); memcpy(&b, s + c + len, 8); if (a != b) { len += size_t(__builtin_ctzll(a ^ b)) / 8; break; } len += 8; }
        put(k, len, k - c); k += len; from = k; if (o.size() > n - n / 16) return false;
    }
    put(n, 0, 0); return o.size() < n - n / 16;
}
static bool loosen(const uint8_t* s, size_t m, uint8_t* d, size_t n) {
    const uint8_t *e = s + m; size_t at = 0; auto more = [&](size_t& l) { uint8_t b; do { if (s >= e) return false; b = *s++; l += b; } while (b == 255); return true; };
    while (s < e) {
        const uint8_t t = *s++; size_t lit = t >> 4, len = (t & 15); if (lit == 15 && !more(lit)) return false; if (size_t(e - s) < lit || n - at < lit) return false; if (lit <= 16 && e - s >= 16 && n - at >= 16) memcpy(d + at, s, 16); else memcpy(d + at, s, lit); s += lit; at += lit; if (s == e) return at == n;
        if (e - s < 2) return false; const size_t back = size_t(s[0]) | size_t(s[1]) << 8; s += 2; if (len == 15 && !more(len)) return false; len += 4; if (!back || back > at || n - at < len) return false;
        uint8_t* to = d + at; const uint8_t* f = to - back; at += len; if (back >= 16 && n - at >= 16) { for (size_t k = 0; k < len; k += 16) memcpy(to + k, f + k, 16); } else if (back == 1) memset(to, *f, len); else for (size_t k = 0; k < len; k++) to[k] = f[k];
    }
    return at == n;
}
// Common bytes in fewer bits (range coding with fixed shares, four rows side by side so that a processor can work at them at once). Shares of 4096: a bit for each byte that occurs, then its share.
static void share(const uint8_t* p, size_t n, uint32_t* f, double& bytes) {
    uint32_t h[4][256] = {}; size_t k = 0; for (; k + 4 <= n; k += 4) { h[0][p[k]]++; h[1][p[k + 1]]++; h[2][p[k + 2]]++; h[3][p[k + 3]]++; } for (; k < n; k++) h[0][p[k]]++; uint32_t sum = 0, best = 0; for (int s = 0; s < 256; s++) { const uint32_t c = h[0][s] + h[1][s] + h[2][s] + h[3][s]; f[s] = c ? std::max<uint32_t>(1, uint32_t(uint64_t(c) * 4096 / n)) : 0; h[0][s] = c; sum += f[s]; if (f[s] > f[best]) best = uint32_t(s); }
    while (sum > 4096) { uint32_t m = 0; for (uint32_t s = 1; s < 256; s++) if (f[s] > f[m]) m = s; const uint32_t d = std::min(sum - 4096, std::max(1u, f[m] / 8)); f[m] -= d; sum -= d; } f[best] += 4096 - sum;
    bytes = 48; for (int s = 0; s < 256; s++) if (f[s]) bytes += 2 + h[0][s] * (12 - std::log2(double(f[s]))) / 8;
}
static void shrink(const uint8_t* p, size_t n, const uint32_t* f, std::vector<uint8_t>& o) {
    uint32_t from[256], at = 0; uint8_t bits[32] = {}; std::vector<uint16_t> w; for (int s = 0; s < 256; s++) { from[s] = at; at += f[s]; if (f[s]) { bits[s >> 3] |= uint8_t(1 << (s & 7)); w.push_back(uint16_t(f[s])); } }
    std::vector<uint16_t> z(n + 8); size_t e = z.size(); uint32_t x[4] = {65536, 65536, 65536, 65536}; for (size_t k = n; k--;) { uint32_t& y = x[k & 3]; const uint32_t q = f[p[k]]; if (y >= q << 20) { z[--e] = uint16_t(y); y >>= 16; } y = (y / q << 12) + y % q + from[p[k]]; }
    auto add = [&](const void* d, size_t m) { auto* b = static_cast<const uint8_t*>(d); o.insert(o.end(), b, b + m); }; add(bits, 32); add(w.data(), w.size() * 2); add(x, 16); add(&z[e], (z.size() - e) * 2);
}
static bool grow(const uint8_t* s, size_t m, uint8_t* d, size_t n) {
    if (m < 48) return false; const uint8_t *b = s, *e = s + m; s += 32; static thread_local std::vector<uint32_t> tab; tab.resize(4096); uint32_t at = 0; for (uint32_t c = 0; c < 256; c++) if (b[c >> 3] >> (c & 7) & 1) { uint16_t f; if (e - s < 18) return false; memcpy(&f, s, 2); s += 2; if (!f || f > 4095 || at + f > 4096) return false; for (uint32_t k = 0; k < f; k++) tab[at + k] = uint32_t(f) << 20 | k << 8 | c; at += f; } if (at != 4096) return false;
    uint32_t x[4]; memcpy(x, s, 16); s += 16; uint32_t x0 = x[0], x1 = x[1], x2 = x[2], x3 = x[3]; const uint32_t* T = tab.data(); size_t k = 0; auto one = [&](uint32_t& y) { const uint32_t t = T[y & 4095]; y = (t >> 20) * (y >> 12) + (t >> 8 & 4095); if (y < 65536) { uint16_t w; memcpy(&w, s, 2); y = y << 16 | w; s += 2; } return uint8_t(t); };
    for (; k + 4 <= n && e - s >= 8; k += 4) { d[k] = one(x0); d[k + 1] = one(x1); d[k + 2] = one(x2); d[k + 3] = one(x3); }
    uint32_t* X[4] = {&x0, &x1, &x2, &x3}; for (; k < n; k++) { uint32_t& y = *X[k & 3]; const uint32_t t = T[y & 4095]; y = (t >> 20) * (y >> 12) + (t >> 8 & 4095); d[k] = uint8_t(t); if (y < 65536) { if (e - s < 2) return false; uint16_t w; memcpy(&w, s, 2); y = y << 16 | w; s += 2; } }
    return s == e;
}
// A row of bytes in the way that is shortest: 0 as it is, 1 what repeats only named, 2 common ones short, 3 both, 4 all the same. A byte with the way, the length, with 3 the length between.
static void row(const uint8_t* p, size_t n, std::vector<uint8_t>& o) {
    auto head = [&](uint8_t way, size_t len) { const uint32_t l = uint32_t(len); o.push_back(way); const uint8_t* b = reinterpret_cast<const uint8_t*>(&l); o.insert(o.end(), b, b + 4); return o.size() - 4; };
    if (n && !memcmp(p, p + 1, n - 1)) { head(4, 1); o.push_back(p[0]); return; } if (n < 256) { head(0, n); o.insert(o.end(), p, p + n); return; }
    static thread_local std::vector<uint8_t> z; uint32_t f[256], g[256]; double a, b = 1e18; const bool rep = squeeze(p, n, z); share(p, n, f, a); if (rep) { share(z.data(), z.size(), g, b); for (uint32_t x : g) if (x > 4095) b = 1e18; }
    const double least = std::min({double(n), a, rep ? double(z.size()) : 1e18, b}); const int way = rep && double(z.size()) < least * 1.04 ? 1 : a < least * 1.02 && a < double(n) * .97 ? 2 : rep && b < double(n) * .97 ? 3 : 0;
    const size_t at = head(uint8_t(way), 0), was = o.size(); if (way == 0) o.insert(o.end(), p, p + n); else if (way == 1) o.insert(o.end(), z.begin(), z.end()); else if (way == 2) shrink(p, n, f, o); else { const uint32_t l = uint32_t(z.size()); const uint8_t* q = reinterpret_cast<const uint8_t*>(&l); o.insert(o.end(), q, q + 4); shrink(z.data(), z.size(), g, o); }
    const uint32_t l = uint32_t(o.size() - was); memcpy(&o[at], &l, 4);
}
static bool unrow(const uint8_t*& s, const uint8_t* e, uint8_t* d, size_t n) {
    if (e - s < 5) return false; const int way = *s; uint32_t l; memcpy(&l, s + 1, 4); s += 5; if (size_t(e - s) < l) return false; const uint8_t* p = s; s += l;
    if (way == 0) { if (l != n) return false; if (n) memcpy(d, p, n); return true; } if (way == 1) return loosen(p, l, d, n); if (way == 2) return grow(p, l, d, n); if (way == 4) { if (l != 1) return false; memset(d, *p, n); return true; }
    if (way != 3 || l < 4) return false; uint32_t m; memcpy(&m, p, 4); if (m > n) return false; static thread_local std::vector<uint8_t> z; z.resize(m); return grow(p + 4, l - 4, z.data(), m) && loosen(z.data(), m, d, n);
}
static bool pressed(const uint8_t* p, size_t n, size_t st, std::vector<uint8_t>& o) { static thread_local std::vector<uint8_t> t; t.resize(n); spread(p, n, st, t.data()); const size_t r = n / st; o.clear(); o.reserve(n); for (size_t c = 0; c < st; c++) row(&t[c * r], r, o); o.insert(o.end(), t.begin() + long(r * st), t.end()); return o.size() < n - n / 16; }
static bool unpressed(const uint8_t* s, size_t m, uint8_t* d, size_t n, size_t st) { static thread_local std::vector<uint8_t> t; t.resize(n); const size_t r = n / st, rest = n - r * st; const uint8_t* e = s + m; for (size_t c = 0; c < st; c++) if (!unrow(s, e, &t[c * r], r)) return false; if (size_t(e - s) != rest) return false; if (rest) memcpy(&t[r * st], s, rest); gather(t.data(), n, st, d); return true; }
// ---- the file --------------------------------------------------------------------------------------------------
struct Block { uint64_t at, sum; uint32_t size, plain, stride /* 0: as it was */, unused; };
struct Section { uint64_t small = 0; std::vector<Block> block; };
static const uint64_t MARK = 0x3130544B4E524F4Dull; static const size_t PIECE = 1 << 20;
static std::string keptDir() { const char* e = getenv("KEPTDIR"); return e ? e : cacheDir(); }      // KEPTDIR: for --keep-check
static std::string gName /* folder and key */; static FILE* gOut = nullptr; static uint64_t gAt = 0; static bool gFailed = false; static int gMay = 0 /* write: 0 not asked yet, 1 yes, -1 no */; static const uint8_t* gMap = nullptr; static size_t gLen = 0; static double gRead = 0, gWritten = 0, gReadMB = 0, gWrittenMB = 0; static const bool gHash = getenv("KEPTHASH");
static std::string fileOf(const char* part) { std::string s = gName + "."; for (const char* c = part; *c; c++) s += *c == ' ' ? '_' : *c; return s + ".world"; }
static size_t strideOf(size_t one) { return one % 4 ? 4 : one; }
static size_t stepOf(size_t one) { return PIECE / strideOf(one) * strideOf(one); }
static void put(const void* p, size_t n) { if (gFailed || !gOut) return; if (n && fwrite(p, 1, n, gOut) != n) gFailed = true; gAt += n; }
static void pack(File& f) {      // writing: everything on the list
    struct Piece { const uint8_t* p; size_t n, st; std::vector<uint8_t> z; bool packed; uint64_t sum; }; std::vector<Piece> P; for (auto& j : f.jobs) for (size_t o = 0; o < j.bytes; o += stepOf(j.stride)) P.push_back({static_cast<const uint8_t*>(j.data) + o, std::min(stepOf(j.stride), j.bytes - o), strideOf(j.stride), {}, false, 0});
    const size_t some = 96; for (size_t a = 0; a < P.size() && !gFailed; a += some) {
        const size_t b = std::min(P.size(), a + some); parallelFor(int(b - a), [&](int k) { Piece& p = P[a + size_t(k)]; p.packed = pressed(p.p, p.n, p.st, p.z); p.sum = p.packed ? sum(p.z.data(), p.z.size()) : sum(p.p, p.n); });
        for (size_t k = a; k < b; k++) { Piece& p = P[k]; const size_t n = p.packed ? p.z.size() : p.n; f.sec->block.push_back({gAt, p.sum, uint32_t(n), uint32_t(p.n), p.packed ? uint32_t(p.st) : 0, 0}); put(p.packed ? p.z.data() : p.p, n); std::vector<uint8_t>().swap(p.z); } }
    f.jobs.clear(); f.waiting = 0;
}
static bool open(const Block& b, uint8_t* to) {
    const uint8_t* s = gMap + b.at; if (!b.stride) { if (b.size != b.plain) return false; memcpy(to, s, b.size); return true; } return b.stride % 4 == 0 && unpressed(s, b.size, to, b.plain, b.stride);
}
void File::raw(void* p, size_t n) {
    if (writing) { const uint8_t* b = static_cast<const uint8_t*>(p); small.insert(small.end(), b, b + n); return; } if (bad || small.size() - at < n) { bad = true; memset(p, 0, n); return; } memcpy(p, &small[at], n); at += n;
}
void File::big(void* data, size_t bytes, size_t stride) {
    if (sum) { *sum = kept::sum(static_cast<const uint8_t*>(data), bytes, *sum); return; } jobs.push_back({data, bytes, stride, nullptr, 0, 0}); waiting += bytes; if (waiting > size_t(256) << 20) pack(*this);
}
void File::big(void* vec, void* (*size)(void*, size_t), size_t n, size_t one) { if (bad) { size(vec, 0); return; } jobs.push_back({vec, n * one, one, size, n, block}); block += (n * one + stepOf(one) - 1) / stepOf(one); }
static bool unpack(File& f) {      // reading: everything on the list
    const auto& B = f.sec->block; struct Piece { uint8_t* to; size_t n, block; }; std::vector<Piece> P; std::vector<size_t> from(f.jobs.size()); size_t n = 0; for (size_t k = 0; k < from.size(); k++) { from[k] = n; n += (f.jobs[k].bytes + stepOf(f.jobs[k].stride) - 1) / stepOf(f.jobs[k].stride); } P.resize(n); std::vector<size_t> order(from.size()); for (size_t k = 0; k < order.size(); k++) order[k] = k; std::stable_sort(order.begin(), order.end(), [&](size_t a, size_t b) { return f.jobs[a].bytes > f.jobs[b].bytes; });
    parallelFor(int(order.size()), [&](int q) { const size_t k = order[size_t(q)]; auto& j = f.jobs[k]; uint8_t* d = static_cast<uint8_t*>(j.size(j.data, j.n)); size_t i = from[k], b = j.block; for (size_t o = 0; o < j.bytes; o += stepOf(j.stride)) P[i++] = {d + o, std::min(stepOf(j.stride), j.bytes - o), b++}; });
    std::atomic<bool> ok{true}; parallelFor(int((n + 3) / 4), [&](int q) { for (size_t k = size_t(q) * 4; k < std::min(n, size_t(q) * 4 + 4); k++) if (P[k].block >= B.size() || B[P[k].block].plain != P[k].n || !open(B[P[k].block], P[k].to)) ok = false; }); f.jobs.clear(); return ok;
}
void hash(const char* what, const void* p, size_t n) { if (gHash) fprintf(stderr, "hash %016llx %12zu %s\n", (unsigned long long)sum(static_cast<const uint8_t*>(p), n), n, what); }
static void tell(const char* name, const std::function<void(File&)>& f) { if (!gHash) return; uint64_t s = 1; File F; F.writing = true; F.sum = &s; f(F); s = sum(F.small.data(), F.small.size(), s); fprintf(stderr, "hash %016llx %12zu %s\n", (unsigned long long)s, F.small.size(), name); }
static bool list(Section& s) {      // the end of the file: the list of its blocks, then where it begins, its number, the mark and the length of the whole
    uint64_t e[4], q[2]; if (gLen < 48) return false; memcpy(e, gMap + gLen - 32, 32); if (e[2] != MARK || e[3] != gLen || e[0] > gLen - 48 || sum(gMap + e[0], gLen - 32 - e[0]) != e[1]) return false; memcpy(q, gMap + e[0], 16); if (q[1] > gLen / 8 || gLen - 48 - e[0] != q[1] * sizeof(Block)) return false;
    s.small = q[0]; s.block.resize(q[1]); if (q[1]) memcpy(s.block.data(), gMap + e[0] + 16, q[1] * sizeof(Block)); for (auto& b : s.block) if (b.at > e[0] || b.size > e[0] - b.at || b.plain > PIECE || !b.stride != (b.size == b.plain)) return false; return true;
}
#ifdef _WIN32
static void unmap() { winfile::unmap(gMap); gMap = nullptr; gLen = 0; }
static bool map(const char* part) { gMap = winfile::map(fileOf(part).c_str(), gLen); return gMap; }
static double room() { return winfile::freeBytes(keptDir().c_str()); }
static bool put(const std::string& from, const std::string& to) { return winfile::put(from.c_str(), to.c_str()); }
static bool gone(int pid) { return !winfile::runs(pid); }
#else
static double room() { struct statvfs v; return statvfs(keptDir().c_str(), &v) ? -1 : double(v.f_bavail) * double(v.f_frsize); }      // free on the disk; -1: not known
static bool put(const std::string& from, const std::string& to) { return !rename(from.c_str(), to.c_str()); }
static bool gone(int pid) { return kill(pid, 0) && errno == ESRCH; }
static void unmap() { if (gMap) munmap(const_cast<uint8_t*>(gMap), gLen); gMap = nullptr; gLen = 0; }
static bool map(const char* part) {
    const int f = ::open(fileOf(part).c_str(), O_RDONLY); if (f < 0) return false; struct stat s; if (!fstat(f, &s) && s.st_size > 0) { void* m = mmap(nullptr, size_t(s.st_size), PROT_READ, MAP_PRIVATE, f, 0); if (m != MAP_FAILED) { gMap = static_cast<const uint8_t*>(m); gLen = size_t(s.st_size); madvise(m, gLen, MADV_WILLNEED); } } ::close(f); return gMap;
}
#endif
bool read(const char* name, const std::function<void(File&)>& f) {
    if (gName.empty()) return false; bool ok = false; load::away([&] {
        const double t = nowSeconds(); if (!map(name)) return; Section S; if (!list(S)) { fprintf(stderr, "kept world: the file of %s is damaged, made anew\n", name); unmap(); return; }
        // first look whether every block is whole, only then touch anything
        const auto& B = S.block; std::atomic<bool> whole{true}; parallelFor(int((B.size() + 3) / 4), [&](int q) { for (size_t k = size_t(q) * 4; k < std::min(B.size(), size_t(q) * 4 + 4); k++) if (sum(gMap + B[k].at, B[k].size) != B[k].sum) whole = false; }); if (!whole) { fprintf(stderr, "kept world: %s is damaged, made anew\n", name); unmap(); return; }
        File F; F.sec = &S; F.small.resize(S.small); const size_t ns = (S.small + PIECE - 1) / PIECE; ok = ns <= B.size(); for (size_t k = 0; k < ns && ok; k++) ok = B[B.size() - ns + k].plain == std::min<uint64_t>(PIECE, S.small - k * PIECE) && open(B[B.size() - ns + k], &F.small[k * PIECE]);
        if (ok) { f(F); ok = !F.bad && F.at == F.small.size() && F.block == B.size() - ns && unpack(F); } if (!ok) { fprintf(stderr, "kept world: %s does not fit, made anew\n", name); File E; E.bad = true; f(E); } gReadMB += double(gLen) * 1e-6; unmap(); gRead += nowSeconds() - t; });
    if (ok) tell(name, f); return ok;
}
static void tidy();
void write(const char* name, const std::function<void(File&)>& f) {
    tell(name, f); if (gName.empty() || gMay < 0) return; load::away([&] {
        const double t = nowSeconds(); if (!gMay) { tidy(); const double b = room(); gMay = b >= 0 && b < 5e9 ? -1 : 1; if (gMay < 0) { fprintf(stderr, "kept world: less than 5 GB free, nothing is kept\n"); return; } }
        const std::string to = fileOf(name), part = to + "." + std::to_string(getpid()) + ".new"; gOut = fopen(part.c_str(), "wb"); if (!gOut) { gMay = -1; fprintf(stderr, "kept world: cannot be written\n"); return; } setvbuf(gOut, nullptr, _IOFBF, 1 << 20); gAt = 0; gFailed = false;
        Section S; File F; F.writing = true; F.sec = &S; f(F); pack(F); S.small = F.small.size(); if (!F.small.empty()) { F.jobs.push_back({F.small.data(), F.small.size(), 4, nullptr, 0, 0}); pack(F); }
        const uint64_t from = gAt, q[2] = {S.small, S.block.size()}; std::vector<uint8_t> d(16 + S.block.size() * sizeof(Block)); memcpy(d.data(), q, 16); if (!S.block.empty()) memcpy(&d[16], S.block.data(), S.block.size() * sizeof(Block)); put(d.data(), d.size()); const uint64_t e[4] = {from, sum(d.data(), d.size()), MARK, gAt + 32}; put(e, 32);
        const bool bad = fclose(gOut) || gFailed; gOut = nullptr; if (bad || !put(part, to)) { unlink(part.c_str()); gMay = -1; fprintf(stderr, "kept world: could not be written\n"); } else { gWrittenMB += double(gAt) * 1e-6; if (getenv("PASSTIME")) fprintf(stderr, "kept world: %s %.1f MB\n", name, double(gAt) * 1e-6); } gWritten += nowSeconds() - t; });
}
// ---- the name: program, assets, options, and every variable of the environment whose name occurs in the program ---------------
static uint64_t nameOf(const std::string& options) {
    uint64_t h = sum(reinterpret_cast<const uint8_t*>(options.data()), options.size()); std::string exe = "/proc/self/exe";
#ifdef _WIN32
    exe = winfile::program();
#elif defined(__APPLE__)
    char b[4096]; uint32_t n = sizeof b; if (_NSGetExecutablePath(b, &n)) return 0; exe = b;
#endif
    std::vector<uint8_t> d; if (!readFile(exe, d) || d.empty()) return 0; h = sum(d.data(), d.size(), h);
    static const char* harmless[] = {"HOME", "PATH", "PWD", "OLDPWD", "USER", "LOGNAME", "SHELL", "TERM", "LANG", "TMPDIR", "TMP", "TEMP", "DISPLAY", "XAUTHORITY", "SHLVL", "_", "PASSTIME", "MORNINGSIDE_CACHE", "LOADSHOTS", "STARTONLY", "KEPTHASH", "KEEPWORLD", "HUDSHOT", "DRAWSTATS", "HDRSHOT", "LOSSLESS", "KEPTDIR", "GLSUMS", "KEEPLOGS"};
    std::vector<std::string> env; for (char** e = environ; e && *e; e++) { const std::string s = *e, k = s.substr(0, s.find('=')); bool on = !k.empty(); for (auto* q : harmless) on &= k != q; if (on) env.push_back(s); } std::sort(env.begin(), env.end());
    std::vector<uint8_t> in(env.size(), 0); parallelFor(int(env.size()), [&](int k) { const std::string n = std::string(1, '\0') + env[size_t(k)].substr(0, env[size_t(k)].find('=')) + '\0'; in[size_t(k)] = memmem(d.data(), d.size(), n.data(), n.size()) != nullptr; }); for (size_t k = 0; k < env.size(); k++) if (in[k]) { h = sum(reinterpret_cast<const uint8_t*>(env[k].data()), env[k].size(), h); }
    std::vector<std::string> todo{assetPath("shaders"), assetPath("assets")}, files; const std::string skip = assetPath("assets/cache"); while (!todo.empty()) { const std::string dir = todo.back(); todo.pop_back(); DIR* D = opendir(dir.c_str()); if (!D) return 0; while (dirent* e = readdir(D)) { if (e->d_name[0] == '.') continue; const std::string p = dir + "/" + e->d_name; struct stat s; if (p == skip || stat(p.c_str(), &s)) continue; if (S_ISDIR(s.st_mode)) { todo.push_back(p); continue; }
#ifdef __APPLE__
        const auto m = s.st_mtimespec, c = s.st_ctimespec;
#elif defined(_WIN32)
        const struct { long long tv_sec, tv_nsec; } m{s.st_mtime, 0}, c{0, 0};      // the time a file was made changes with nothing but a copy of the folder
#else
        const auto m = s.st_mtim, c = s.st_ctim;
#endif
        files.push_back(p + " " + std::to_string(s.st_size) + " " + std::to_string(m.tv_sec) + "." + std::to_string(m.tv_nsec) + " " + std::to_string(c.tv_sec) + "." + std::to_string(c.tv_nsec) + " " + std::to_string(s.st_ino)); } closedir(D); }
    std::sort(files.begin(), files.end()); for (auto& f : files) h = sum(reinterpret_cast<const uint8_t*>(f.data()), f.size(), h); return h;
}
static void tidy() {      // half-written files of starts that were broken off, and the worlds of older programs: only one is kept
    DIR* D = opendir(keptDir().c_str()); if (!D) return; std::vector<std::string> away; const std::string mine = gName.substr(gName.rfind('/') + 1) + "."; while (dirent* e = readdir(D)) {
        const std::string n = e->d_name; const size_t at = n.find(".world"), end = n.rfind(".world"); if (at == std::string::npos) continue; if (n.size() > end + 6) { const int pid = atoi(n.c_str() + end + 7); if (pid <= 0 || pid == getpid() || !gone(pid)) continue; } else if (!n.compare(0, mine.size(), mine)) continue; away.push_back(keptDir() + "/" + n); }
    closedir(D); for (auto& p : away) unlink(p.c_str());
}
bool begin(const std::string& options, bool wanted) {
    if (!wanted || keptDir().empty()) return false; const double t = nowSeconds(); const uint64_t h = nameOf(options); if (!h) return false; char b[40]; snprintf(b, sizeof b, "/%016llx", (unsigned long long)h); gName = keptDir() + b;
    struct stat s; const bool on = !stat(fileOf("world").c_str(), &s); fprintf(stderr, "kept world: %s, %.2fs\n", on ? "found" : "none yet", nowSeconds() - t); return on;
}
void away(const std::function<void()>& f) {      // KEPTHASH=2: names the variables that the work of a part changes, to see whether one is read later (Linux)
    static const bool tellAll = gHash && !strcmp(getenv("KEPTHASH"), "2"); if (tellAll) staticsBefore(); load::away(f); if (tellAll) for (auto& c : staticsAfter()) fprintf(stderr, "sets %7zu %s %s\n", c.size, c.file.c_str(), c.name.c_str());
}
static void last(); void end() {
    if (gReadMB > 0) fprintf(stderr, "kept world: read, %.0f MB, %.2fs\n", gReadMB, gRead); if (gWrittenMB > 0) fprintf(stderr, "kept world: written, %.0f MB, %.2fs\n", gWrittenMB, gWritten); gName.clear(); last();
}
// ---- the world ------------------------------------------------------------------------------------------------
// Every member by name, and as many names as there are members. IF THIS DOES NOT BUILD (names provided for structured binding): a member was added; write its name into both lists of its line.
void fields(File& f, Mesh& m) { f(m.v, m.i); }
void fields(File& f, Proto& p) { auto& [name, ink, lod, dist, radius, body, tree, foliage, shadow, collide, day, eve, snowy, fair, veil, leafy, clear, nlod, vehicle, farAs, shadeAs, shadowLod, wideLod] = p; f(name, ink, lod[0], lod[1], lod[2], dist, radius, body, tree, foliage, shadow, collide, day, eve, snowy, fair, veil, leafy, clear, nlod, vehicle, farAs, shadeAs, shadowLod, wideLod); }
void fields(File& f, Building::Surf& s) { auto& [t, p, tone] = s; f(t, p, tone); }
void fields(File& f, Building& b) { auto& [bin, year, levels, z0, z1, c, name, mat, style, type, surf, lo, hi, hero] = b; f(bin, year, levels, z0, z1, c, name, mat, style, type, surf, lo, hi, hero); }
void fields(File& f, Tree& t) { auto& [p, dbh, species] = t; f(p, dbh, species); }
void fields(File& f, Terrain::Grid& g) { auto& [x0, y0, st, w, h, z] = g; f(x0, y0, st, w, h, z); }
void fields(File& f, Terrain& t) { auto& [a, b, c, d] = t; f(a, b, c, d); }
void fields(File& f, Json& j) { auto& [t, n, s, a, o] = j; f(t, n, s, a, o); }
static void all(File& f, World& w) {
    if (f.writing) for (auto& r : w.stairR) { World::StairR t; memset(static_cast<void*>(&t), 0, sizeof t); memcpy(t.r, r.r, sizeof t.r); t.d = r.d; memcpy(t.a, r.a, sizeof t.a); memcpy(t.b, r.b, sizeof t.b); memcpy(static_cast<void*>(&r), &t, sizeof t); }      // nothing between the members: two starts shall give the same file
    auto& [st, gl, stains, ink, mirrorTree, protos, inst, lights, bld, trees, terrain, feat, corners, ground, curbFaces, edges, protoId, colTri, owed, rng, cityRadius, stairR, gIdx, gAll] = w;
    f(static_cast<Mesh&>(st), static_cast<Mesh&>(gl), static_cast<Mesh&>(stains), ink, mirrorTree, protos, inst, lights, bld, trees, terrain, feat, corners, ground, curbFaces, edges, protoId, colTri, rng, cityRadius, stairR, gIdx, gAll.own);
    keepsTraffic(f); keepsRoofs(f); keepsSprigs(f); keepsMarkings(f); keepsFlora(f); keepsStrings(f); keepsFountains(f); keepsCascade(f); keepsParks(f); chapel::keeps(f);
}
static bool gEarly = false; bool early() { return gEarly = gEarly || read("rooms", keepsRooms); }
static void members(World& w, const std::string& when) {      // to see which one differs
    if (!gHash) return;
    auto& [st, gl, stains, ink, mirrorTree, protos, inst, lights, bld, trees, terrain, feat, corners, ground, curbFaces, edges, protoId, colTri, owed, rng, cityRadius, stairR, gIdx, gAll] = w; auto one = [&](const char* n, auto& x) { tell((when + n).c_str(), [&](File& f) { f(x); }); };
    one("st.v", st.v); one("gl.v", gl.v); one("stains.v", stains.v); one("ink", ink); one("mirrorTree", mirrorTree); one("protos", protos); one("inst", inst); one("lights", lights); one("bld", bld); one("trees", trees); one("terrain", terrain); one("feat", feat); one("corners", corners); one("ground", ground); one("curbFaces", curbFaces); one("edges", edges); one("protoId", protoId); one("colTri", colTri); one("rng", rng); one("gIdx", gIdx); one("gAll", gAll.own); one("radius", cityRadius); one("stairR", stairR); one("st.i", st.i); one("gl.i", gl.i); one("stains.i", stains.i);
    tell((when + "traffic").c_str(), keepsTraffic); tell((when + "roofs").c_str(), keepsRoofs); tell((when + "sprigs").c_str(), keepsSprigs); tell((when + "markings").c_str(), keepsMarkings); tell((when + "flora").c_str(), keepsFlora); tell((when + "strings").c_str(), keepsStrings); tell((when + "fountains").c_str(), keepsFountains); tell((when + "cascade").c_str(), keepsCascade); tell((when + "parks").c_str(), keepsParks); tell((when + "chapel").c_str(), chapel::keeps);
}
static World* gWorld = nullptr; void after(const char* name) { if (gHash && gWorld) tell((std::string("world after ") + name).c_str(), [](File& f) { all(f, *gWorld); }); }
bool world(World& w) { gWorld = &w; if (early() && read("world", [&](File& f) { all(f, w); })) { members(w, "  "); return true; } const float r = w.cityRadius; w.~World(); new (&w) World; w.cityRadius = r; return false; }
static void last() { if (gWorld) members(*gWorld, "at the end: "); }
void keepWorld(World& w) { gWorld = &w; write("rooms", keepsRooms); write("world", [&](File& f) { all(f, w); }); members(w, "  "); }
}
#else
namespace kept { void File::raw(void*, size_t) {} void File::big(void*, size_t, size_t) {} void File::big(void*, void* (*)(void*, size_t), size_t, size_t) {} bool begin(const std::string&, bool) { return false; } bool early() { return false; } bool world(World&) { return false; } void keepWorld(World&) {} bool read(const char*, const std::function<void(File&)>&) { return false; } void write(const char*, const std::function<void(File&)>&) {} void end() {} void away(const std::function<void()>& f) { load::away(f); } void hash(const char*, const void*, size_t) {} void after(const char*) {} }
#endif
