// The file of an interior (inside.h): written by the bake, read bit by bit while one walks up to the door.
#include "train.h"
#include "inside.h"
#include "inside_mats.h"
#include "render.h"
#include "stb_image.h"
#include <array>
extern "C" unsigned char* stbi_zlib_compress(unsigned char* data, int data_len, int* out_len, int quality);
namespace inside {
namespace {
struct EdgeMap {      // pairs of numbers to a number
    std::vector<uint64_t> key; std::vector<uint32_t> val; size_t n = 0, mask = 0; explicit EdgeMap(size_t most) { size_t c = 64; while (c < most * 2) c *= 2; key.assign(c, ~0ull); val.resize(c); mask = c - 1; }
    uint32_t* at(uint32_t a, uint32_t b, bool& fresh) { if (a > b) std::swap(a, b); const uint64_t k = uint64_t(a) << 32 | b; size_t h = size_t((k * 0x9E3779B97F4A7C15ull) >> 24) & mask; while (key[h] != ~0ull && key[h] != k) h = (h + 1) & mask; fresh = key[h] == ~0ull; key[h] = k; return &val[h]; }
};
vec2 octOf(vec3 n) { const float s = std::fabs(n.x) + std::fabs(n.y) + std::fabs(n.z); vec2 e{n.x / s, n.y / s}; if (n.z < 0) e = {(1 - std::fabs(e.y)) * (e.x >= 0 ? 1.f : -1.f), (1 - std::fabs(e.x)) * (e.y >= 0 ? 1.f : -1.f)}; return e; }
}
void packDir(vec3 n, int16_t o[2]) { const vec2 e = octOf(n); o[0] = int16_t(std::lround(clampf(e.x, -1, 1) * 32767)); o[1] = int16_t(std::lround(clampf(e.y, -1, 1) * 32767)); }
vec3 dirOf(const int16_t o[2]) { const float x = o[0] / 32767.f, y = o[1] / 32767.f; vec3 n{x, y, 1 - std::fabs(x) - std::fabs(y)}; const float t = std::max(-n.z, 0.f); n.x += n.x >= 0 ? -t : t; n.y += n.y >= 0 ? -t : t; return normalize(n); }
void places(Part& p) {
    p.pid.resize(p.v.size()); p.par.clear(); size_t c = 64; while (c < p.v.size() * 2) c *= 2; std::vector<uint32_t> tab(c, ~0u); uint32_t n = 0;
    for (uint32_t k = 0; k < p.v.size(); k++) { const int16_t* q = p.v[k].p; size_t h = size_t(((uint64_t(uint16_t(q[0])) << 32 | uint64_t(uint16_t(q[1])) << 16 | uint16_t(q[2])) * 0x9E3779B97F4A7C15ull) >> 20) & (c - 1); while (tab[h] != ~0u && memcmp(p.v[tab[h]].p, q, 6)) h = (h + 1) & (c - 1); if (tab[h] == ~0u) { tab[h] = k; p.pid[k] = n++; } else p.pid[k] = p.pid[tab[h]]; }
}
int divide(Part& p, const std::function<bool(uint32_t, uint32_t)>& want) {
    const size_t nt = p.i.size() / 3; EdgeMap place(nt * 2 + 64), corner(nt * 2 + 64); std::vector<uint32_t> out; out.reserve(p.i.size() + p.i.size() / 2); uint32_t top = 0; for (uint32_t q : p.pid) top = std::max(top, q + 1); int cut = 0;
    for (size_t t = 0; t < nt; t++) {
        const uint32_t c[3] = {p.i[t * 3], p.i[t * 3 + 1], p.i[t * 3 + 2]}; uint32_t m[3] = {~0u, ~0u, ~0u}; int n = 0;
        for (int e = 0; e < 3; e++) {
            const uint32_t a = c[e], b = c[(e + 1) % 3]; if (p.pid[a] == p.pid[b]) continue; bool fresh; uint32_t* q = place.at(p.pid[a], p.pid[b], fresh); if (fresh) { const bool w = want(a, b); *q = w ? top++ : ~0u; cut += w; } if (*q == ~0u) continue;
            const uint32_t id = *q; uint32_t* v = corner.at(a, b, fresh); if (fresh) { const GVtx &x = p.v[a], &y = p.v[b]; GVtx g = x; for (int k = 0; k < 3; k++) { g.p[k] = int16_t((int(x.p[k]) + y.p[k]) >> 1); g.c[k] = uint8_t((int(x.c[k]) + y.c[k] + 1) >> 1); } for (int k = 0; k < 2; k++) g.uv[k] = int16_t((int(x.uv[k]) + y.uv[k]) >> 1); if (memcmp(x.n, y.n, 4)) packDir(normalize(dirOf(x.n) + dirOf(y.n)), g.n); g.ao = uint8_t((int(x.ao) + y.ao + 1) >> 1);
                *v = uint32_t(p.v.size()); p.v.push_back(g); p.pid.push_back(id); p.par.push_back({a, b}); } m[e] = *v; n++; }
        auto T = [&](uint32_t a, uint32_t b, uint32_t d) { out.push_back(a); out.push_back(b); out.push_back(d); };
        if (!n) T(c[0], c[1], c[2]); else if (n == 3) { T(c[0], m[0], m[2]); T(m[0], c[1], m[1]); T(m[2], m[1], c[2]); T(m[0], m[1], m[2]); }
        else if (n == 1) { const int k = m[0] != ~0u ? 0 : m[1] != ~0u ? 1 : 2; T(c[k], m[k], c[(k + 2) % 3]); T(m[k], c[(k + 1) % 3], c[(k + 2) % 3]); }
        else { const int k = m[0] == ~0u ? 0 : m[1] == ~0u ? 1 : 2, a = (k + 1) % 3, d = (k + 2) % 3; T(c[d], m[d], m[a]); T(c[k], c[a], m[a]); T(c[k], m[a], m[d]); } }
    p.i.swap(out); return cut;
}
// ---- the file: numbers as they are, and streams of records of equal length: byte by byte in planes, each as the difference from the one before, deflated
static const uint32_t MAGIC = 0x34534E49, MAGIC2 = MAGIC + 0x01000000;      // INS4
namespace {
struct Out { std::vector<uint8_t> o; void put(const void* p, size_t n) { const uint8_t* b = (const uint8_t*)p; o.insert(o.end(), b, b + n); } template <class T> void num(T v) { put(&v, sizeof v); }
    void stream(const void* p, size_t bytes, uint32_t st, bool diff) { const uint8_t* b = (const uint8_t*)p; const size_t n = st ? bytes / st : 0; std::vector<uint8_t> t(n * st + 1); for (uint32_t k = 0; k < st; k++) for (size_t i = 0; i < n; i++) t[k * n + i] = uint8_t(b[i * st + k] - (diff && i ? b[(i - 1) * st + k] : 0)); int len = 0; uint8_t* z = n ? stbi_zlib_compress(t.data(), int(n * st), &len, 12) : nullptr; num(uint32_t(n * st)); num(st | (diff ? 0x100u : 0u)); num(uint32_t(len)); if (len) put(z, size_t(len)); free(z); if (getenv("PACKSTAT")) fprintf(stderr, "    %8zu bytes from %9zu, records of %u%s\n", size_t(len), n * st, st, diff ? ", as differences" : ""); }
    // numbers of 16 bits in records: each as its difference from the same one in the record before, low and high halves apart
    void words(const void* p, size_t bytes, uint32_t st) { const size_t n = bytes / st, W = st / 2; std::vector<int16_t> a(n * W); if (!a.empty()) memcpy(a.data(), p, a.size() * 2); std::vector<uint16_t> d(a.size()); for (size_t i = 0; i < n; i++) for (size_t w = 0; w < W; w++) { const int16_t q = int16_t(a[i * W + w] - (i ? a[(i - 1) * W + w] : 0)); d[i * W + w] = uint16_t((uint16_t(q) << 1) ^ uint16_t(q >> 15)); } stream(d.data(), d.size() * 2, st, false); } };
struct BaseRec { int16_t p[3]; int16_t n[2], uv[2]; uint8_t mat, a0, a1, a2, c[3], ao; };      // a corner without its light: seven words, eight bytes
void sumWords(std::vector<uint8_t>& b, size_t W) { std::vector<uint16_t> d(b.size() / 2); if (!d.empty()) memcpy(d.data(), b.data(), d.size() * 2); for (size_t i = 0; i < d.size(); i++) { const int16_t q = int16_t((d[i] >> 1) ^ (0u - (d[i] & 1))); d[i] = uint16_t((i >= W ? d[i - W] : 0) + q); } if (!d.empty()) memcpy(b.data(), d.data(), d.size() * 2); }
struct Corners { std::vector<uint8_t> a, b; void of(const std::vector<BaseRec>& r) { a.resize(r.size() * 14); b.resize(r.size() * 8); for (size_t i = 0; i < r.size(); i++) memcpy(&a[i * 14], &r[i], 14), memcpy(&b[i * 8], (const uint8_t*)&r[i] + 14, 8); } BaseRec at(size_t i) const { BaseRec r; memcpy(&r, &a[i * 14], 14); memcpy((uint8_t*)&r + 14, &b[i * 8], 8); return r; } };
void inOrder(std::vector<GVtx>& v, std::vector<uint32_t>& i) { std::vector<uint32_t> to(v.size(), ~0u); std::vector<GVtx> o; o.reserve(v.size()); for (auto& q : i) { if (to[q] == ~0u) to[q] = uint32_t(o.size()), o.push_back(v[q]); q = to[q]; } v.swap(o); }
struct PutRec { float p[3], yaw, scale; int32_t thing, room; uint8_t c[4]; uint32_t day[12], lamp[12]; uint8_t sun[SUNP], pad[2]; };
void recOf(const GVtx& g, BaseRec& r) { memcpy(r.p, g.p, 6); memcpy(r.n, g.n, 4); memcpy(r.uv, g.uv, 4); r.mat = g.mat; r.a0 = g.a0; r.a1 = g.a1; r.a2 = g.a2; memcpy(r.c, g.c, 3); r.ao = g.ao; }
void ofRec(const BaseRec& r, GVtx& g) { g = {}; memcpy(g.p, r.p, 6); memcpy(g.n, r.n, 4); memcpy(g.uv, r.uv, 4); g.mat = r.mat; g.a0 = r.a0; g.a1 = r.a1; g.a2 = r.a2; memcpy(g.c, r.c, 3); g.ao = r.ao; }
static_assert(sizeof(BaseRec) == 22, "base record");
constexpr int LREC = 14;      // what is kept of the light of a corner: day (brightness, two shares), lamps, six suns
struct LightRec { uint16_t dl; uint8_t dc[2]; uint16_t ll; uint8_t lc[2]; uint8_t sun[SUNP]; }; static_assert(sizeof(LightRec) == LREC, "light record");
// steps in which light is kept: brightness as it is (a 64th of a stop), shares of colour in 64 steps, the suns in 64
LightRec lightRec(const GVtx& g) { LightRec r; r.dl = g.dayL; r.ll = g.lampL; for (int k = 0; k < 2; k++) r.dc[k] = uint8_t((g.dayC[k] + 2) >> 2), r.lc[k] = uint8_t((g.lampC[k] + 2) >> 2); for (int k = 0; k < SUNP; k++) r.sun[k] = uint8_t(std::min(63, (g.sun[k] + 2) >> 2)); return r; }
LightRec between(const LightRec& a, const LightRec& b) { LightRec r; r.dl = uint16_t((a.dl + b.dl) >> 1); r.ll = uint16_t((a.ll + b.ll) >> 1); for (int k = 0; k < 2; k++) r.dc[k] = uint8_t((a.dc[k] + b.dc[k]) >> 1), r.lc[k] = uint8_t((a.lc[k] + b.lc[k]) >> 1); for (int k = 0; k < SUNP; k++) r.sun[k] = uint8_t((a.sun[k] + b.sun[k]) >> 1); return r; }
LightRec sum(const LightRec& a, const LightRec& b, int s) { LightRec r; r.dl = uint16_t(a.dl + s * b.dl); r.ll = uint16_t(a.ll + s * b.ll); for (int k = 0; k < 2; k++) r.dc[k] = uint8_t(a.dc[k] + s * b.dc[k]), r.lc[k] = uint8_t(a.lc[k] + s * b.lc[k]); for (int k = 0; k < SUNP; k++) r.sun[k] = uint8_t(a.sun[k] + s * b.sun[k]); return r; }
void setLight(GVtx& g, const LightRec& r) { g.dayL = r.dl; g.lampL = r.ll; for (int k = 0; k < 2; k++) g.dayC[k] = uint8_t(std::min(255, r.dc[k] << 2)), g.lampC[k] = uint8_t(std::min(255, r.lc[k] << 2)); for (int k = 0; k < SUNP; k++) g.sun[k] = uint8_t(std::min(255, r.sun[k] << 2)); }
// of the last corners the one that stands nearest and looks the same way tells best what light this one has
size_t teller(const std::vector<GVtx>& v, size_t j) { size_t best = j - 1; int64_t most = INT64_MAX; for (size_t k = j; k-- > 0 && k + 24 >= j;) { int64_t d = 0; for (int e = 0; e < 3; e++) { const int64_t q = int(v[k].p[e]) - v[j].p[e]; d += q * q; } int64_t n = 0; for (int e = 0; e < 2; e++) n += std::abs(int(v[k].n[e]) - v[j].n[e]); d += (n * n) >> 9; if (d < most) most = d, best = k; } return best; }
uint16_t zig(uint16_t x) { return uint16_t(uint16_t(x << 1) ^ uint16_t(int16_t(x) >> 15)); } uint16_t zag(uint16_t x) { return uint16_t((x >> 1) ^ (0u - (x & 1))); }
std::vector<uint8_t> diffIndex(const std::vector<uint32_t>& i) { std::vector<uint32_t> d(i.size()); uint32_t top = 0; for (size_t k = 0; k < i.size(); k++) { d[k] = top - i[k]; if (i[k] == top) top++; else if (i[k] > top) { fprintf(stderr, "corners are not in the order of their first use\n"); abort(); } } std::vector<uint8_t> o(d.size() * 4); if (!d.empty()) memcpy(o.data(), d.data(), o.size()); return o; }      // 0: a corner not met before
void sumIndex(const std::vector<uint8_t>& b, std::vector<uint32_t>& i) { i.resize(b.size() / 4); if (!i.empty()) memcpy(i.data(), b.data(), i.size() * 4); uint32_t top = 0; for (auto& q : i) { q = top - q; if (q == top) top++; } }
}
void firstUse(std::vector<GVtx>& v, std::vector<uint32_t>& i) { inOrder(v, i); }
void asKept(GVtx& g) { setLight(g, lightRec(g)); }
std::vector<uint8_t> writePack(const Pack& p, const std::vector<Made>& how) {
    Out o; o.num(p.sunK > 0 ? MAGIC2 : MAGIC); o.num(uint32_t(p.part.size())); o.num(uint32_t(p.thing.size())); o.num(uint32_t(p.put.size())); o.num(uint32_t(p.mirror.size())); o.num(p.lampsByDay); if (p.sunK > 0) o.num(p.sunK);
    for (size_t k = 0; k < p.part.size(); k++) {
        const Part& a = p.part[k]; const Made& h = how[k]; o.num(a.room); o.num(a.org); o.num(a.unit); o.num(h.v); o.num(uint32_t(a.v.size())); o.num(h.rounds); std::vector<BaseRec> b(h.v); for (size_t j = 0; j < h.v; j++) recOf(a.v[j], b[j]); { Corners c; c.of(b); o.words(c.a.data(), c.a.size(), 14); o.stream(c.b.data(), c.b.size(), 8, true); } auto ix = diffIndex(h.base); o.stream(ix.data(), ix.size(), 4, false); std::vector<uint8_t> bits((h.bits.size() + 7) / 8, 0); for (size_t j = 0; j < h.bits.size(); j++) if (h.bits[j]) bits[j >> 3] |= uint8_t(1 << (j & 7)); o.stream(bits.data(), bits.size(), 1, false);
        std::vector<LightRec> l(a.v.size()); for (size_t j = 0; j < a.v.size(); j++) l[j] = !j ? lightRec(a.v[j]) : j < h.v ? sum(lightRec(a.v[j]), lightRec(a.v[teller(a.v, j)]), -1) : sum(lightRec(a.v[j]), between(lightRec(a.v[a.par[j - h.v][0]]), lightRec(a.v[a.par[j - h.v][1]])), -1); for (auto& q : l) { q.dl = zig(q.dl); q.ll = zig(q.ll); } o.stream(l.data(), size_t(h.v) * LREC, LREC, false); o.stream(l.data() + h.v, (l.size() - h.v) * LREC, LREC, false); }
    for (auto& t : p.thing) { o.num(uint8_t(t.name.size())); o.put(t.name.data(), t.name.size()); o.put(t.reach, 12); o.num(t.R); o.num(t.unit); o.num(t.nlod); o.put(t.first, 12); o.put(t.count, 12); std::vector<BaseRec> b(t.v.size()); for (size_t j = 0; j < b.size(); j++) recOf(t.v[j], b[j]); { Corners c; c.of(b); o.words(c.a.data(), c.a.size(), 14); o.stream(c.b.data(), c.b.size(), 8, true); } auto ix = diffIndex(t.i); o.stream(ix.data(), ix.size(), 4, false); }
    { std::vector<PutRec> r(p.put.size()); for (size_t j = 0; j < r.size(); j++) { const Put& q = p.put[j]; PutRec& w = r[j]; w = {}; memcpy(w.p, &q.p, 12); w.yaw = q.yaw; w.scale = q.scale; w.thing = q.thing; w.room = q.room; memcpy(w.c, q.c, 4); memcpy(w.day, q.day, 48); memcpy(w.lamp, q.lamp, 48); memcpy(w.sun, q.sun, SUNP); } o.stream(r.data(), r.size() * sizeof(PutRec), sizeof(PutRec), true); }
    for (auto& m : p.mirror) { o.num(m.box); o.num(m.at); o.put(m.sun, sizeof m.sun); o.put(m.mean, 8); o.stream(m.day.data(), m.day.size() * 4, 4, true); o.stream(m.lamp.data(), m.lamp.size() * 4, 4, true); }
    o.num(p.grid.org); o.num(p.grid.cell); o.put(p.grid.n, 12); o.stream(p.grid.c.data(), p.grid.c.size() * sizeof(Grid::C), sizeof(Grid::C), true);
    { Box b{{1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}}; for (auto& v : p.colV) b.lo = vmin(b.lo, v), b.hi = vmax(b.hi, v); const vec3 c = (b.lo + b.hi) * .5f, d = b.hi - b.lo; const float u = p.colV.empty() ? 1 : std::max(d.x, std::max(d.y, d.z)) / 65000; o.num(c); o.num(u); std::vector<int16_t> q; for (auto& v : p.colV) for (float x : {(v.x - c.x) / u, (v.y - c.y) / u, (v.z - c.z) / u}) q.push_back(int16_t(std::lround(clampf(x, -32700, 32700)))); o.stream(q.data(), q.size() * 2, 18, true); std::vector<uint8_t> m; for (uint32_t x : p.colM) m.push_back(uint8_t(x)); o.stream(m.data(), m.size(), 1, true); }
    return std::move(o.o);
}
size_t cardBytes(const Pack& p) { size_t n = p.mirror.size() * size_t(envSize()) * 4, most = 0, ti = 0; for (auto& a : p.part) n += a.v.size() * sizeof(GVtx) + a.i.size() * (a.v.size() <= 65536 ? 2 : 4); for (auto& t : p.thing) n += t.v.size() * sizeof(GVtx), ti += t.i.size(), most = std::max(most, t.v.size()); return n + ti * (most <= 65536 ? 2 : 4); }
int gLighter = getenv("LIGHTER") ? atoi(getenv("LIGHTER")) : 0;
bool Unpack::take(void* to, size_t n) { if (at + n > d.size()) { bad = true; memset(to, 0, n); return false; } memcpy(to, &d[at], n); at += n; return true; }
bool Unpack::stream(std::vector<uint8_t>& o) {
    uint32_t h[3]; if (!take(h, 12) || at + h[2] > d.size() || h[0] > 400u << 20) { bad = true; o.clear(); return false; } const uint32_t st = h[1] & 255; const bool diff = h[1] >> 8; o.resize(h[0]); if (!h[0]) return true; if (!st) { bad = true; return false; } tmp.resize(h[0]); if (stbi_zlib_decode_buffer((char*)tmp.data(), int(h[0]), (const char*)&d[at], int(h[2])) != int(h[0])) { bad = true; return false; } at += h[2]; const size_t n = h[0] / st;
    for (uint32_t k = 0; k < st; k++) { uint8_t a = 0; const uint8_t* s = &tmp[k * n]; if (diff) for (size_t i = 0; i < n; i++) o[i * st + k] = a = uint8_t(a + s[i]); else for (size_t i = 0; i < n; i++) o[i * st + k] = s[i]; } return true;
}
static constexpr size_t LIT = 3000;      // so many corners get their light at a time: two or three milliseconds
bool Unpack::step() {
    if (bad) return false; std::vector<uint8_t> b;
    if (stage == 0) { uint32_t h[5]; take(h, 20); if (bad || (h[0] != MAGIC && h[0] != MAGIC2)) { bad = true; return false; } p.part.resize(h[1]); p.thing.resize(h[2]); p.put.resize(h[3]); p.mirror.resize(h[4]); take(&p.lampsByDay, 4); if (h[0] == MAGIC2) take(&p.sunK, 4); stage = 1; k = 0; return true; }
    if (stage == 1) { if (k >= int(p.part.size())) { stage = 4; k = 0; return true; } Part& a = p.part[size_t(k)]; take(&a.room, 4); take(&a.org, 12); take(&a.unit, 4); take(&how.v, 4); uint32_t all; take(&all, 4); take(&how.rounds, 4); Corners cs; if (!stream(cs.a) || !stream(cs.b) || cs.a.size() / 14 != cs.b.size() / 8) { bad = true; return false; } sumWords(cs.a, 7); if (!less) a.v.reserve(all); a.v.resize(cs.b.size() / 8); for (size_t j = 0; j < a.v.size(); j++) ofRec(cs.at(j), a.v[j]); if (a.v.size() != how.v) { bad = true; return false; } if (!less) a.par.reserve(all - how.v); stage = 20; return true; }
    if (stage == 20) { Part& a = p.part[size_t(k)]; if (!stream(b)) { bad = true; return false; } sumIndex(b, a.i); for (uint32_t q : a.i) if (q >= a.v.size()) { bad = true; return false; } stage = 21; return true; }
    if (stage == 21) { if (!stream(how.bits)) return false; places(p.part[size_t(k)]); bit = 0; r = 0; stage = 2; return true; }
    if (stage == 2) { Part& a = p.part[size_t(k)]; if (r < how.rounds - std::min(less, 4)) { divide(a, [&](uint32_t, uint32_t) { const size_t q = bit++; return q / 8 < how.bits.size() && (how.bits[q >> 3] >> (q & 7) & 1); }); r++; return true; } stage = 3; next = 0; return true; }
    if (stage == 3) { Part& a = p.part[size_t(k)]; if (!next && (!stream(late) || late.size() != size_t(how.v) * LREC)) { bad = true; return false; } LightRec l; const size_t end = std::min(size_t(how.v), next + LIT); for (size_t j = next; j < end; j++) { memcpy(&l, &late[j * LREC], LREC); l.dl = zag(l.dl); l.ll = zag(l.ll); setLight(a.v[j], j ? sum(l, lightRec(a.v[teller(a.v, j)]), 1) : l); } next = end; if (next < how.v) return true; stage = 30; return true; }
    if (stage == 30) { Part& a = p.part[size_t(k)]; if (!stream(late) || (less ? late.size() < (a.v.size() - how.v) * LREC : late.size() != (a.v.size() - how.v) * LREC)) { bad = true; return false; } next = how.v; stage = 31; return true; }
    if (stage == 31) { Part& a = p.part[size_t(k)]; LightRec l; const size_t end = std::min(a.v.size(), next + LIT); for (size_t j = next; j < end; j++) { memcpy(&l, &late[(j - how.v) * LREC], LREC); l.dl = zag(l.dl); l.ll = zag(l.ll); const auto& q = a.par[j - how.v]; setLight(a.v[j], sum(l, between(lightRec(a.v[q[0]]), lightRec(a.v[q[1]])), 1)); }
        next = end; if (next < a.v.size()) return true; std::vector<uint8_t>().swap(late); std::vector<uint32_t>().swap(a.pid); std::vector<std::array<uint32_t, 2>>().swap(a.par); k++; stage = 1; return true; }
    if (stage == 4) { if (k >= int(p.thing.size())) { stage = 5; return true; } Thing& t = p.thing[size_t(k++)]; uint8_t n; take(&n, 1); t.name.resize(n); take(t.name.data(), n); t.moves = train::part(t.name); take(t.reach, 12); take(&t.R, 4); take(&t.unit, 4); take(&t.nlod, 4); take(t.first, 12); take(t.count, 12); Corners cs; if (!stream(cs.a) || !stream(cs.b) || cs.a.size() / 14 != cs.b.size() / 8) { bad = true; return false; } sumWords(cs.a, 7); t.v.resize(cs.b.size() / 8); for (size_t j = 0; j < t.v.size(); j++) ofRec(cs.at(j), t.v[j]); if (!stream(b)) return false; sumIndex(b, t.i); for (uint32_t q : t.i) if (q >= t.v.size()) { bad = true; return false; } 
        if (t.nlod > 1) {      // the shade of the parts of a thing on each other was traced against its finest version: corners of the plainer ones lie a little within it and came out black, painted flowers and marble curls alike
            std::vector<uint8_t> fine(t.v.size(), 0); for (uint32_t q = 0; q < t.count[0]; q++) fine[t.i[t.first[0] + q]] = 1; for (size_t q = 0; q < t.v.size(); q++) if (!fine[q]) t.v[q].ao = std::max<uint8_t>(t.v[q].ao, 130); }
        return true; }
    if (stage == 5) { if (!stream(b) || b.size() != p.put.size() * sizeof(PutRec)) { bad = true; return false; } for (size_t j = 0; j < p.put.size(); j++) { PutRec w; memcpy(&w, &b[j * sizeof w], sizeof w); Put& q = p.put[j]; memcpy(&q.p, w.p, 12); q.yaw = w.yaw; q.scale = w.scale; q.thing = w.thing; q.room = w.room; memcpy(q.c, w.c, 4); memcpy(q.day, w.day, 48); memcpy(q.lamp, w.lamp, 48); memcpy(q.sun, w.sun, SUNP); if (q.thing < 0 || q.thing >= int(p.thing.size())) { bad = true; return false; } }
        if (less) {      // the closest versions of things go, and the next takes their place: first of what stands about four times or more, then of what takes most, until the card of a telephone has room for it. Sculpture that stands there once is looked at and keeps its own
            std::vector<int> many(p.thing.size(), 0); for (auto& q : p.put) many[size_t(q.thing)]++; auto plain = [&](Thing& t) { std::vector<uint32_t> i2; for (int l = 1; l < t.nlod; l++) { const uint32_t f = uint32_t(i2.size()); i2.insert(i2.end(), t.i.begin() + t.first[l], t.i.begin() + t.first[l] + t.count[l]); t.first[l] = f; } t.first[0] = t.first[1]; t.count[0] = t.count[1]; t.i.swap(i2); firstUse(t.v, t.i); };
            std::vector<std::pair<size_t, size_t>> next; for (size_t j = 0; j < p.thing.size(); j++) { Thing& t = p.thing[j]; if (t.nlod < 2 || t.count[0] <= 3000) continue; size_t cut = 0; int16_t lo[3] = {32767, 32767, 32767}, hi[3] = {-32768, -32768, -32768}; for (auto& v : t.v) for (int e = 0; e < 3; e++) lo[e] = std::min(lo[e], v.p[e]), hi[e] = std::max(hi[e], v.p[e]); const int d[3] = {hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]}; if (std::min({d[0], d[1], d[2]}) * 14 < std::max({d[0], d[1], d[2]})) continue; /* a picture or painted paper: made of nothing but its corners */ for (auto& v : t.v) cut += v.mat == F_MARBLE || v.mat == F_STONE || v.mat == F_BRONZE || v.mat == F_GILT || v.mat == F_PLASTER; if (many[j] >= 4) plain(t); else if (less >= TELEPHONE && !(cut * 2 > t.v.size() && t.count[0] > 7 * t.count[1] / 2)) next.push_back({t.v.size(), j}); }
            std::sort(next.rbegin(), next.rend()); size_t all = cardBytes(p); for (auto& q : next) { if (all < 19000000) break; if (getenv("DROPDBG")) for (auto& u : p.put) if (size_t(u.thing) == q.second) { fprintf(stderr, "plainer %s R %.2f at %.2f %.2f %.2f, %u for %u\n", p.thing[q.second].name.c_str(), p.thing[q.second].R, u.p.x, u.p.y, u.p.z, p.thing[q.second].count[1] / 3, p.thing[q.second].count[0] / 3); break; } plain(p.thing[q.second]); all = cardBytes(p); } }
        stage = 6; k = 0; return true; }
    if (stage == 6) { if (k >= int(p.mirror.size())) { stage = 7; return true; } Mirror& m = p.mirror[size_t(k++)]; take(&m.box, sizeof m.box); take(&m.at, 12); take(m.sun, sizeof m.sun); take(m.mean, 8); for (auto* v : {&m.day, &m.lamp}) { if (!stream(b)) return false; v->resize(b.size() / 4); if (!b.empty()) memcpy(v->data(), b.data(), b.size()); if (int(v->size()) != envSize()) { bad = true; return false; } } return true; }
    if (stage == 7) { take(&p.grid.org, 12); take(&p.grid.cell, 12); take(p.grid.n, 12); if (!stream(b)) return false; p.grid.c.resize(b.size() / sizeof(Grid::C)); if (!b.empty()) memcpy(p.grid.c.data(), b.data(), b.size()); if (p.grid.c.size() != size_t(p.grid.n[0]) * p.grid.n[1] * p.grid.n[2]) { bad = true; return false; } stage = 8; return true; }
    if (stage == 8) { vec3 c; float u; take(&c, 12); take(&u, 4); if (!stream(b)) return false; p.colV.resize(b.size() / 6); for (size_t j = 0; j < p.colV.size(); j++) { int16_t q[3]; memcpy(q, &b[j * 6], 6); p.colV[j] = c + vec3{q[0] * u, q[1] * u, q[2] * u}; } if (!stream(b)) return false; p.colM.assign(b.begin(), b.end()); if (p.colM.size() * 3 != p.colV.size()) bad = true; stage = 9; std::vector<uint8_t>().swap(d); std::vector<uint8_t>().swap(tmp); return false; }
    return false;
}
bool readPack(const std::vector<uint8_t>& d, Pack& p) { Unpack u; u.d = d; while (u.step()) {} if (!u.bad) p = std::move(u.p); return !u.bad; }
// ---- places of the sun: four on the mean course of the year, noon in summer and in winter
}
#include "moment.h"
namespace inside {
vec3 sunSpot(int k) { static const float D[SUNP] = {0, 0, 0, 0, 20, -20}, H[SUNP] = {-62, -20, 20, 62, 0, 0}; return sunOf(D[k] * PI / 180, H[k] * PI / 180); }
void sunMix(vec3 d, float w[SUNP]) { float s = 0; for (int k = 0; k < SUNP; k++) s += w[k] = std::exp(12 * (dot(d, sunSpot(k)) - 1)); for (int k = 0; k < SUNP; k++) w[k] /= s; }
// ---- the plan: lines of text
std::string writePlan(const Plan& p) {
    std::string o = "# made by morningside --insidelight " + p.name + "\ntitle " + p.title + "\n"; char b[256]; if (p.key != 0) { snprintf(b, sizeof b, "key %.2f\n", p.key); o += b; }
    for (size_t k = 0; k < p.room.size(); k++) { o += "room " + p.room[k].name + "\n"; for (auto& h : p.room[k].hull) { snprintf(b, sizeof b, "hull %.3f %.3f %.3f  %.3f %.3f %.3f\n", h.lo.x, h.lo.y, h.lo.z, h.hi.x, h.hi.y, h.hi.z); o += b; } }
    for (auto& g : p.gate) { snprintf(b, sizeof b, "gate %c %d %d  %.3f %.3f %.3f  %.5f  %.3f %.3f  %.3f %.3f  %d  %d %.3f %.3f %.1f  %.3f %.3f\n", g.kind, g.a, g.b, g.at.x, g.at.y, g.at.z, g.yaw, g.w, g.h, g.d0, g.d1, int(g.arch), g.leaves, g.leafH, g.in, g.swing, g.glass, g.lw); o += b; } for (auto& s : p.sun) { snprintf(b, sizeof b, "sun %.2f %.2f %.2f %.2f %.2f %.2f\n", s[0], s[1], s[2], s[3], s[4], s[5]); o += b; } return o;
}
bool readPlan(const std::string& t, Plan& p) {
    size_t a = 0; while (a < t.size()) { size_t e = t.find('\n', a); if (e == std::string::npos) e = t.size(); const std::string l = t.substr(a, e - a); a = e + 1; Box h; Gate g; int arch; std::array<float, SUNP> s;
        if (l.rfind("title ", 0) == 0) p.title = l.substr(6); else if (sscanf(l.c_str(), "key %f", &p.key) == 1) continue; else if (l.rfind("room ", 0) == 0) p.room.push_back({l.substr(5), {}}); else if (sscanf(l.c_str(), "hull %f %f %f %f %f %f", &h.lo.x, &h.lo.y, &h.lo.z, &h.hi.x, &h.hi.y, &h.hi.z) == 6 && !p.room.empty()) p.room.back().hull.push_back(h);
        else if (sscanf(l.c_str(), "gate %c %d %d %f %f %f %f %f %f %f %f %d %d %f %f %f %f %f", &g.kind, &g.a, &g.b, &g.at.x, &g.at.y, &g.at.z, &g.yaw, &g.w, &g.h, &g.d0, &g.d1, &arch, &g.leaves, &g.leafH, &g.in, &g.swing, &g.glass, &g.lw) == 18) { g.arch = arch != 0; p.gate.push_back(g); } else if (sscanf(l.c_str(), "sun %f %f %f %f %f %f", &s[0], &s[1], &s[2], &s[3], &s[4], &s[5]) == 6) p.sun.push_back(s); } if (p.sun.size() != p.room.size()) p.sun.clear();
    p.all = {{1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}}; for (auto& r : p.room) for (auto& h : r.hull) p.all.lo = vmin(p.all.lo, h.lo), p.all.hi = vmax(p.all.hi, h.hi); for (auto& g : p.gate) if (g.b >= int(p.room.size()) || g.a >= int(p.room.size())) return false; return !p.room.empty();
}
int roomAt(const Plan& p, vec3 q, bool* sill) {
    if (sill) *sill = false; if (!p.all.has(q, 3)) return OUT; for (size_t k = 0; k < p.room.size(); k++) for (auto& h : p.room[k].hull) if (h.has(q, .002f)) return int(k);
    for (auto& g : p.gate) if (g.kind != 'w') { const vec3 l = g.from(q); if (std::fabs(l.x) < g.w / 2 + .05f && l.z > -.3f && l.z < g.h + .05f && l.y >= std::min(g.d0, 0.f) - (g.kind == 'd' ? 0.f : .3f) && l.y <= g.d1 + .05f) { if (sill) *sill = true; return g.b; } } return OUT;
}
}
