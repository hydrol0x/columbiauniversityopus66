// The city beyond the detailed blocks: about forty thousand buildings between Harlem, the Bronx, Queens, the harbour and the New Jersey shore, their land, water and trees, in
// one mesh with a shader of its own. Whoever walks sees all this from the campus only, so it is cut once and for all to what a pixel shows from there: tools/cook_skyline.py.
// Everything lies in the index buffer from near to far and is drawn in that order with "nearer than what is there": at seven kilometres one step of the depth buffer is 20 m,
// and the first to be drawn keeps its place.
#include <algorithm>
#include <array>
#include <cstring>
#include <functional>
#include <memory>
#include <unordered_map>
#include "cook.h"
#include "meshoptimizer/meshoptimizer.h"
#include "render.h"
#include "lists.h"
#include "meter.h"
#include "switches.h"
#include "skyline.h"
#include "slabs.h"
extern "C" char* stbi_zlib_decode_malloc(const char* buffer, int len, int* outlen); float roofAt(vec2 q, int skip);
namespace {
struct FV { vec3 p; int8_t n[4]; uint8_t c[4]; uint16_t uv[2]; uint8_t e[4]; };      // e: sky it sees, seed, width of a bay and height of a floor in 1/40 m; c.a: what it is, see kind()
static_assert(sizeof(FV) == 28, "skyline vertex");
enum { WALL = 0, ROOF = 1, LAND = 2, WATER = 3, STEEL = 4, STREET = 5, LAMP = 6 }; const uint32_t ROADS = 30000;
struct Mesh2 { std::vector<FV> v; std::vector<uint32_t> i; };
struct Piece { uint32_t cell, first, n; int back; };      // a run of indices of one building
struct Cell { vec3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f}; uint32_t first = 0, n = 0, low = 0, mid = 0, back = 0; };      // what eyes up to 62 m can see, what eyes up to 155 m see besides, what eyes up to 245 m see besides, the rest
std::vector<Cell> cells, trees, roads; GLuint vao = 0, vaoT = 0, tex = 0; std::vector<uint8_t> hgt; const int HN = 1024; const float HC = 8;
int state = -1; std::vector<uint8_t> file;
// Of a cooked world only the cells that show lie on the card: from the ground houses hide six in seven of them. All are kept packed in ordinary memory, and one that is wanted is unpacked at once, so none is ever late.
struct Folded { uint32_t at, size, nv, ni; }; struct There { Slabs::Spot spot; double last = -1e9; }; std::vector<uint8_t> folded; std::vector<Folded> fold[3]; std::vector<There> there[3]; std::unique_ptr<Slabs> slabs; const std::vector<Cell>& listOf(int l) { return l == 0 ? cells : l == 1 ? roads : trees; }
bool bring(int l, size_t k, double now) {
    auto& t = there[l][k]; t.last = now; if (t.spot.in()) return true; const Folded& f = fold[l][k]; if (!f.ni || size_t(f.at) + f.size > folded.size()) return false; static std::vector<Slabs::Raw> v; static std::vector<uint32_t> i; static Slabs::Mesh m; v.resize(f.nv); i.resize(f.ni);
    Ark a; a.out = false; a.d.assign(folded.begin() + std::ptrdiff_t(f.at), folded.begin() + std::ptrdiff_t(f.at + f.size)); a.row(v.data(), f.nv, sizeof(Slabs::Raw)); a.index(i.data(), f.ni); if (!a.good) return false; Slabs::squares(v.data(), nullptr, v.size(), false, m); return slabs->put(t.spot, m, i.data(), f.ni); }
bool block(const std::vector<uint8_t>& file, size_t& at, std::vector<uint8_t>& raw) {
    uint32_t h[3]; if (at + 12 > file.size()) return false; memcpy(h, &file[at], 12); int len = 0; char* t = stbi_zlib_decode_malloc((char*)&file[at + 12], int(h[2]), &len); at += 12 + h[2]; if (!t || len != int(h[0])) return false;
    raw.resize(h[0]); const size_t st = h[1], n = h[0] / st; for (size_t k = 0; k < st; k++) { uint8_t a = 0; for (size_t i = 0; i < n; i++) { a = uint8_t(a + uint8_t(t[k * n + i])); raw[i * st + k] = a; } } free(t); return true;
}
template <class T> T rd(const std::vector<uint8_t>& b, size_t at) { T t; memcpy(&t, &b[at], sizeof t); return t; }
FV vtx(vec3 p, vec3 n, const uint8_t* rgb, int kind, float u, float v, int ao, int seed, int bay, int fl) {
    FV f; f.p = p; f.n[0] = int8_t(std::lround(n.x * 127)); f.n[1] = int8_t(std::lround(n.y * 127)); f.n[2] = int8_t(std::lround(n.z * 127)); f.n[3] = 0; memcpy(f.c, rgb, 3); f.c[3] = uint8_t(kind); f.uv[0] = uint16_t(clampf(u * 256, 0, 65535)); f.uv[1] = uint16_t(clampf(v * 256, 0, 65535)); f.e[0] = uint8_t(ao); f.e[1] = uint8_t(seed); f.e[2] = uint8_t(bay); f.e[3] = uint8_t(fl); return f;
}
// ear clipping with holes bridged in: outlines here have few corners
void fan(const std::vector<std::vector<vec2>>& ring, std::vector<vec2>& P, std::vector<uint32_t>& T) {
    P = ring[0]; std::vector<int> o; for (size_t h = 1; h < ring.size(); h++) {      // each hole is joined to the corner that sees it best: the nearest one
        auto& H = ring[h]; float best = 1e18f; size_t a = 0, b = 0; for (size_t i = 0; i < P.size(); i++) for (size_t j = 0; j < H.size(); j++) { vec2 d = P[i] - H[j]; float q = dot(d, d); if (q < best) best = q, a = i, b = j; }
        std::vector<vec2> N(P.begin(), P.begin() + long(a) + 1); for (size_t j = 0; j <= H.size(); j++) N.push_back(H[(b + j) % H.size()]); N.insert(N.end(), P.begin() + long(a), P.end()); P.swap(N); }
    const int n = int(P.size()); std::vector<int> q(static_cast<size_t>(n)); for (int i = 0; i < n; i++) q[size_t(i)] = i; auto cr = [&](int a, int b, int c) { return (P[size_t(b)].x - P[size_t(a)].x) * (P[size_t(c)].y - P[size_t(a)].y) - (P[size_t(c)].x - P[size_t(a)].x) * (P[size_t(b)].y - P[size_t(a)].y); };
    int guard = 0; size_t i = 0; while (q.size() > 2 && guard < int(q.size()) + 2) {
        const size_t m = q.size(); int a = q[(i + m - 1) % m], b = q[i % m], c = q[(i + 1) % m]; bool ear = cr(a, b, c) > 1e-6f; if (ear) for (int k : q) if (k != a && k != b && k != c) { if (cr(a, b, k) > 1e-5f && cr(b, c, k) > 1e-5f && cr(c, a, k) > 1e-5f) { ear = false; break; } }
        const bool flat = std::fabs(cr(a, b, c)) <= 1e-6f; if (ear || flat) { if (ear) { T.push_back(uint32_t(a)); T.push_back(uint32_t(b)); T.push_back(uint32_t(c)); } q.erase(q.begin() + long(i % m)); guard = 0; if (i) i--; } else { i++; guard++; } if (!q.empty()) i %= q.size(); }
}
uint32_t cellOf(vec2 c) {      // rings round the campus, cut into sectors: far rings are longer than near ones
    static const float R[] = {700, 950, 1250, 1600, 2000, 2500, 3200, 4200, 5500, 7500, 10000, 14000}; const float d = length(c); uint32_t r = 0; while (r < 12 && d > R[r]) r++; const uint32_t a = uint32_t((std::atan2(c.y, c.x) / (2 * PI) + .5f) * 47.999f); return r * 48 + a;
}
void raise(const std::vector<vec2>& r, float z) {      // into the map of heights that shadows are followed through
    float x0 = 1e9f, x1 = -1e9f, y0 = 1e9f, y1 = -1e9f; for (auto& p : r) { x0 = std::min(x0, p.x); x1 = std::max(x1, p.x); y0 = std::min(y0, p.y); y1 = std::max(y1, p.y); } const float O = -HN * HC / 2; if (x1 < O || y1 < O || x0 > -O || y0 > -O) return;
    for (int j = std::max(0, int((y0 - O) / HC)); j <= std::min(HN - 1, int((y1 - O) / HC)); j++) for (int i = std::max(0, int((x0 - O) / HC)); i <= std::min(HN - 1, int((x1 - O) / HC)); i++) { const vec2 q{O + (i + .5f) * HC, O + (j + .5f) * HC}; bool in = false; for (size_t a = 0, b = r.size() - 1; a < r.size(); b = a++) if ((r[a].y > q.y) != (r[b].y > q.y) && q.x < (r[b].x - r[a].x) * (q.y - r[a].y) / (r[b].y - r[a].y) + r[a].x) in = !in; if (in) { auto& h = hgt[size_t(j) * HN + size_t(i)]; h = std::max(h, uint8_t(clampf(z, 0, 255))); } }
}
void layout() { auto A = [](GLuint k, int n, GLenum t, GLboolean norm, size_t o) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, n, t, norm, sizeof(FV), (void*)o); }; A(0, 3, GL_FLOAT, 0, 0); A(1, 4, GL_BYTE, 1, 12); A(2, 4, GL_UNSIGNED_BYTE, 1, 16); A(3, 2, GL_UNSIGNED_SHORT, 0, 20); A(4, 4, GL_UNSIGNED_BYTE, 1, 24); }
struct Maker {
    Mesh2 m; std::vector<Piece> pc; uint32_t from = 0, cell = 0; int back = 0;
    void begin(uint32_t c) { flush(); cell = c; } void side(int b) { if (b != back) { flush(); back = b; } } void flush() { if (m.i.size() > from) pc.push_back({cell, from, uint32_t(m.i.size()) - from, back}); from = uint32_t(m.i.size()); }
    void tri(const FV& a, const FV& b, const FV& c) { for (const FV* q : {&a, &b, &c}) { m.i.push_back(uint32_t(m.v.size())); m.v.push_back(*q); } }
    void quad(const FV& a, const FV& b, const FV& c, const FV& d) { const uint32_t k = uint32_t(m.v.size()); m.v.push_back(a); m.v.push_back(b); m.v.push_back(c); m.v.push_back(d); for (uint32_t q : {0u, 1u, 2u, 0u, 2u, 3u}) m.i.push_back(k + q); }
};
// A wall that turns its back on every place from which this world is looked at (or that other houses hide from all of them: bit 4, cook_skyline.py) needs drawing only for whoever flies out there.
bool away(vec2 p, vec2 n) { float b = -1e9f; for (float x : {-1100.f, 1000.f}) for (float y : {-1300.f, 1300.f}) b = std::max(b, (x - p.x) * n.x + (y - p.y) * n.y); return b < 0; }
void tank(Maker& M, vec3 p, float r, float h, uint32_t seed) {      // cedar tank on its steel legs
    const int age = int(seed * 7 % 60), grey = int(seed * 13 % 22); uint8_t w[3] = {uint8_t(84 + age * 2 / 3), uint8_t(80 + age * 2 / 3 - grey / 4), uint8_t(74 + age * 2 / 3 - grey / 3)}, s[3] = {50, 50, 52}; const bool small = p.x * p.x + p.y * p.y > 1200.f * 1200; const bool tiny = p.x * p.x + p.y * p.y > 1650.f * 1650; const int N = tiny ? 3 : small ? 4 : 6; vec2 c[6]; for (int k = 0; k < N; k++) { float a = 2 * PI * k / N + .3f; c[k] = {std::cos(a), std::sin(a)}; } const float z1 = p.z + 1.6f + float(seed * 5 % 9) * .4f + h, z0 = tiny ? p.z : z1 - h;
    for (int k = 0; k < N; k++) { const vec2 a = c[k], b = c[(k + 1) % N]; vec2 n = normalize(a + b); vec3 N3{n.x, n.y, 0}; auto V = [&](vec2 q, float z, float R, const uint8_t* t, vec3 nn) { return vtx({p.x + q.x * R, p.y + q.y * R, z}, nn, t, STEEL, 0, 0, 235, 0, 40, 40); }; M.quad(V(a, z0, r, w, N3), V(b, z0, r, w, N3), V(b, z1, r, w, N3), V(a, z1, r, w, N3)); vec3 u = normalize(vec3{n.x * .6f, n.y * .6f, 1}); M.tri(V(a, z1, r * 1.06f, w, u), V(b, z1, r * 1.06f, w, u), V({0, 0}, z1 + r * .55f, 0, w, u)); }
    for (int k = 0; k < (tiny ? 0 : small ? 1 : 2); k++) { vec2 d = k ? vec2{.7f, .7f} : vec2{.7f, -.7f}; vec2 n{-d.y, d.x}; for (float e : {-1.f, 1.f}) { const vec2 q = d * (e * r * .85f); auto V = [&](float o, float z, vec3 nn) { return vtx({p.x + q.x + n.x * o, p.y + q.y + n.y * o, z}, nn, s, STEEL, 0, 0, 200, 0, 40, 40); }; vec3 a{n.y, -n.x, 0}; M.quad(V(-.22f, p.z, a), V(.22f, p.z, a), V(.22f, z0, a), V(-.22f, z0, a)); M.quad(V(.22f, p.z, a * -1), V(-.22f, p.z, a * -1), V(-.22f, z0, a * -1), V(.22f, z0, a * -1)); } }
}
// a lamp seen as a point: it grows with the distance, so that it never falls between two pixels
void beacon(Maker& M, vec3 p, const uint8_t* c, float big = 1) { const float d = length(vec2{p.x, p.y}), r = clampf(d * .0008f, 1.2f, 6) * big; const vec2 n{-p.x / d, -p.y / d}, s{-n.y, n.x}; auto V = [&](float a, float b) { return vtx({p.x + s.x * a * r, p.y + s.y * a * r, p.z + b * r}, {n.x, n.y, 0}, c, LAMP, a + 1, b + 1, 255, 0, 40, 40); }; M.quad(V(-1, -1), V(1, -1), V(1, 1), V(-1, 1)); }
const uint8_t RED[3] = {255, 30, 16}, WHITE[3] = {250, 246, 236};
bool within(const std::vector<vec2>& r, vec2 p) { bool in = false; for (size_t i = 0, j = r.size() - 1; i < r.size(); j = i++) if ((r[i].y > p.y) != (r[j].y > p.y) && p.x < (r[j].x - r[i].x) * (p.y - r[i].y) / (r[j].y - r[i].y) + r[i].x) in = !in; return in; }
// A strip along the edge of a flat roof on which the shader draws the parapet (uv: metres from the edge, 1): the ring moved inwards, each corner along its bisector. How far, 0: too narrow for it.
float inset(const std::vector<vec2>& r, std::vector<vec2>& q) {
    const size_t n = r.size(); if (n < 3) return 0; for (float d : {1.6f, .9f}) { q.clear(); bool ok = true; for (size_t i = 0; i < n && ok; i++) { const vec2 a = r[(i + n - 1) % n], b = r[i], c = r[(i + 1) % n], u = normalize(b - a), v = normalize(c - b); vec2 m{-(u.y + v.y), u.x + v.x}; const float h = 1 + dot(u, v); if (length(b - a) < .05f || length(c - b) < .05f || h < .12f) { ok = false; break; } q.push_back(b + m * (d / h)); ok = within(r, q.back()); }
        for (size_t i = 0; i < n && ok; i++) ok = dot(q[(i + 1) % n] - q[i], r[(i + 1) % n] - r[i]) > 0; if (!ok) continue; for (size_t i = 0; i < n && ok; i++) for (auto& p : r) if (within(q, p)) { ok = false; break; } if (ok) return d; }
    return 0;
}
// the house over the stairs and the lift, square to the longest front, where the roof has room for it
void stairs(Maker& M, const std::vector<vec2>& r, float z, uint32_t s, const uint8_t* wall) {
    vec2 d{1, 0}; float best = 0, ar = 0; vec2 c{0, 0}; for (size_t i = 0; i < r.size(); i++) { const vec2 e = r[(i + 1) % r.size()] - r[i]; const float l = length(e); if (l > best) best = l, d = e * (1 / l); const float k = r[i].x * r[(i + 1) % r.size()].y - r[(i + 1) % r.size()].x * r[i].y; ar += k * .5f; c = c + (r[i] + r[(i + 1) % r.size()]) * (k / 6); } if (std::fabs(ar) < 110) return; c = c * (1 / ar);
    const vec2 n{-d.y, d.x}; const int many = std::fabs(ar) > 700 ? 2 : 1; for (int k = 0; k < many; k++) { const uint32_t h = hash2(s * 7 + 3, k * 31 + 5); const float hx = 1.4f + float(h & 7) * .22f, hy = 1.2f + float(h >> 3 & 7) * .15f, H = 2.5f + float(h >> 6 & 7) * .25f; const vec2 q = c + d * (best * (float(h >> 9 & 63) / 63 - .5f) * .7f) + n * (3.f * (float(h >> 15 & 63) / 63 - .5f)); vec2 p[4] = {q - d * hx - n * hy, q + d * hx - n * hy, q + d * hx + n * hy, q - d * hx + n * hy}; bool ok = true; for (auto& v : p) ok &= within(r, v); if (!ok) continue;
        const int pale = int(h >> 21 & 3); uint8_t t[3]; for (int i = 0; i < 3; i++) t[i] = pale == 0 ? uint8_t((wall[i] * 3 + (wall[0] + wall[1] + wall[2]) / 3 * 2) / 5) : uint8_t((pale == 1 ? 150 : pale == 2 ? 112 : 84) - i * 6); const uint8_t top[3] = {126, 126, 124}; const float Z = z + H;
        for (int i = 0; i < 4; i++) { const vec2 a = p[i], b = p[(i + 1) & 3], e = normalize(b - a); const vec3 N{e.y, -e.x, 0}; auto V = [&](vec2 v, float zz) { return vtx({v.x, v.y, zz}, N, t, STEEL, 0, 0, 235, 0, 40, 40); }; M.quad(V(a, z), V(b, z), V(b, Z), V(a, Z)); } auto V = [&](vec2 v) { return vtx({v.x, v.y, Z}, {0, 0, 1}, top, STEEL, 0, 0, 255, 0, 40, 40); }; M.quad(V(p[0]), V(p[1]), V(p[2]), V(p[3])); }
}
void houses(Maker& M, const std::vector<uint8_t>& hd, const std::vector<uint8_t>& lv, const std::vector<uint8_t>& rg, const std::vector<uint8_t>& ed) {
    size_t L = 0, R = 0, E = 0; const size_t n = hd.size() / 20; std::vector<std::vector<vec2>> ring; std::vector<vec2> P, in; std::vector<uint32_t> T;
    struct Lev { float a, b; size_t ring, nr, edge; int roof; }; std::vector<Lev> lev;
    for (size_t k = 0; k < n; k++) {
        const uint8_t* h = &hd[k * 20]; const float X = rd<float>(hd, k * 20), Y = rd<float>(hd, k * 20 + 4), z0 = rd<int16_t>(hd, k * 20 + 8) * .1f; const int kind = h[10], roof = h[11]; const float fl = h[15] / 40.f, bay = h[16] / 40.f; const int tk = h[17], nl = h[18]; 
        const uint8_t* rgb = h + 12; const int seed = int(hash2(uint32_t(k), 911) & 255); M.begin(cellOf({X, Y})); const bool far = !(std::fabs(X) < 2600 && std::fabs(Y) < 2600);
        lev.clear(); for (int l = 0; l < nl; l++, L++) { Lev q{rd<uint16_t>(lv, L * 6) * .1f, rd<uint16_t>(lv, L * 6 + 2) * .1f, R, size_t(rd<uint16_t>(lv, L * 6 + 4) & 0x1fff), E, rd<uint16_t>(lv, L * 6 + 4) >> 13}; for (size_t r = 0; r < q.nr; r++, R++) E += rd<uint16_t>(rg, R * 3); lev.push_back(q); }
        vec2 lo{X, Y}, hi{X, Y}; for (int pass = 0; pass < 4; pass++) { M.side(pass); for (int l = nl - 1; l >= 0; l--) {      // from the top down
            auto& q = lev[size_t(l)]; const float a = z0 + q.a, b = z0 + q.b; const bool top = l == nl - 1; size_t e = q.edge; const int floors = std::max(1, int((q.b - (top ? 1.f : .8f)) / fl + .5f)); const float f2 = std::max(2.2f, (q.b - (top ? 1.f : .8f)) / floors); ring.clear(); (void)a;
            auto cap = [&]() { if (pass != (q.roof & 2 ? 3 : q.roof & 4 ? 2 : q.roof & 1 ? 1 : 0) || ring.empty()) return; T.clear(); const uint8_t* c = rgb; float d = 0; if (X * X + Y * Y < 1300.f * 1300 && q.b > 6 && roof != 5 && (d = inset(ring[0], in)) > 0) { for (size_t h = 1; h < ring.size() && d > 0; h++) for (auto& p : ring[h]) if (!within(in, p)) { d = 0; break; } }
                if (d > 0) { const auto V = [&](vec2 p, float e) { return vtx({p.x, p.y, b}, {0, 0, 1}, c, ROOF | roof << 3, e, 1, top ? 255 : 215, seed, h[16], h[15]); }; const auto& o = ring[0]; for (size_t i = 0; i < o.size(); i++) { const size_t j = (i + 1) % o.size(); M.quad(V(o[i], 0), V(o[j], 0), V(in[j], d), V(in[i], d)); } ring[0] = in; }
                fan(ring, P, T); if (T.empty()) return; const uint32_t at = uint32_t(M.m.v.size()); for (auto& p : P) M.m.v.push_back(vtx({p.x, p.y, b}, {0, 0, 1}, c, ROOF | roof << 3, d, d > 0, top ? 255 : 215, seed, h[16], h[15])); for (uint32_t t : T) M.m.i.push_back(at + t); };
            for (size_t r = 0; r < q.nr; r++) {
                const int m = rd<uint16_t>(rg, (q.ring + r) * 3); const bool hole = rg[(q.ring + r) * 3 + 2]; std::vector<vec2> c(static_cast<size_t>(m)); for (int j = 0; j < m; j++) c[size_t(j)] = {X + rd<int16_t>(ed, (e + size_t(j)) * 9) * .1f, Y + rd<int16_t>(ed, (e + size_t(j)) * 9 + 2) * .1f};
                if (!hole) { cap(); ring.clear(); if (!pass) raise(c, b); } ring.push_back(c);
                for (int j = 0; j < m; j++) {
                    const size_t w = (e + size_t(j)) * 9; if (!(ed[w + 8] & 1)) continue; const vec2 p = c[size_t(j)], s = c[size_t((j + 1) % m)]; const vec2 d = s - p; const float len = length(d); if (len < .05f) continue; const vec2 nn{d.y / len, -d.x / len}; if (pass != ((ed[w + 8] & 4) || (far && away(p, nn)) ? 3 : ed[w + 8] & 8 ? 2 : ed[w + 8] & 16 ? 1 : 0)) continue;
                    const float cut = rd<uint16_t>(ed, w + 4) * .1f, lo = z0 + cut - (l == 0 && cut < .3f ? 5.f : 0.f); const int nb = std::max(1, int(len / bay + .4f)); const bool party = ed[w + 8] & 2 || len < 1.8f; const float v0 = (b - lo) / f2 + 1 - (top ? 1.f : .8f) / f2, v1 = 1 - (top ? 1.f : .8f) / f2; const int K = WALL | kind << 3 | (party ? 64 : 0) | (top ? 128 : 0), B8 = int(clampf(len / nb * 40, 1, 255)), F8 = int(clampf(f2 * 40, 1, 255)); const vec3 N{nn.x, nn.y, 0};
                    M.quad(vtx({p.x, p.y, lo}, N, rgb, K, 0, v0, ed[w + 6], seed, B8, F8), vtx({s.x, s.y, lo}, N, rgb, K, float(nb), v0, ed[w + 6], seed, B8, F8), vtx({s.x, s.y, b}, N, rgb, K, float(nb), v1, ed[w + 7], seed, B8, F8), vtx({p.x, p.y, b}, N, rgb, K, 0, v1, ed[w + 7], seed, B8, F8));
                }
                e += size_t(m);
            }
            cap();
            if (top && !pass && !ring.empty()) { lo = hi = ring[0][0]; for (auto& p : ring[0]) { lo = {std::min(lo.x, p.x), std::min(lo.y, p.y)}; hi = {std::max(hi.x, p.x), std::max(hi.y, p.y)}; } }
            if (top && !pass && !ring.empty() && X * X + Y * Y < 1300.f * 1300 && q.b > 8 && kind != 7) stairs(M, ring[0], b, uint32_t(k), rgb);
            if (top && tk && !pass && !ring.empty()) { vec2 c{0, 0}; for (auto& p : ring[0]) c = c + p; c = c * (1.f / ring[0].size()); for (int s = 0; s < tk; s++) { const vec2 t = ring[0][(size_t(seed) + size_t(s) * (ring[0].size() / 2)) % ring[0].size()]; tank(M, {mixf(c.x, t.x, .35f), mixf(c.y, t.y, .35f), b}, 1.35f + (seed & 7) * .12f, 2.7f + (seed >> 3 & 7) * .25f, uint32_t(seed + s * 5)); } }
        } }
        M.side(0);
        if (nl > 0 && !lev.empty()) { const float H = lev.back().b; if ((H > 150 || (H > 85 && seed % 3 == 0)) ) { const float z = z0 + H + 2; if (H > 150) { beacon(M, {lo.x, lo.y, z}, RED); beacon(M, {hi.x, hi.y, z}, RED); } else beacon(M, {(lo.x + hi.x) / 2, (lo.y + hi.y) / 2, z + 1}, RED); } }      // red lamps on the high roofs
    }
    M.flush();
}
// What stands out against the sky and is no building of the survey: masts, needles, the bridges over the East River.
struct Steel {
    Maker& M; uint8_t c[3]; FV at(vec3 p, vec3 n) { return vtx(p, n, c, STEEL, 0, 0, 235, 0, 40, 40); }
    void cone(vec2 q, float r0, float r1, float z0, float z1, int n = 8) { for (int k = 0; k < n; k++) { const float a = 2 * PI * k / n, b = 2 * PI * (k + 1) / n; const vec2 u{std::cos(a), std::sin(a)}, w{std::cos(b), std::sin(b)}; const vec3 N = normalize(vec3{(u.x + w.x) / 2, (u.y + w.y) / 2, (r0 - r1) / (z1 - z0)}); M.quad(at({q.x + u.x * r0, q.y + u.y * r0, z0}, N), at({q.x + w.x * r0, q.y + w.y * r0, z0}, N), at({q.x + w.x * r1, q.y + w.y * r1, z1}, N), at({q.x + u.x * r1, q.y + u.y * r1, z1}, N)); } }
    void beam(vec3 a, vec3 b, float w, float h) { const vec3 d = normalize(b - a); vec3 r = std::fabs(d.z) > .95f ? vec3{1, 0, 0} : normalize(vec3{d.y, -d.x, 0}); const vec3 u = cross(r, d); const vec3 R = r * (w / 2), U = u * (h / 2); const vec3 o[4] = {R * -1 - U, R - U, R + U, U - R}, n[4] = {u * -1, r, u, r * -1}; for (int k = 0; k < 4; k++) M.quad(at(a + o[k], n[k]), at(a + o[(k + 1) % 4], n[k]), at(b + o[(k + 1) % 4], n[k]), at(b + o[k], n[k])); }
    void paint(int r, int g, int b) { c[0] = uint8_t(r); c[1] = uint8_t(g); c[2] = uint8_t(b); }
    void sag(vec3 a, vec3 b, float low, float w) { const int n = 14; vec3 p = a; for (int k = 1; k <= n; k++) { const float t = float(k) / n; vec3 q = mix(a, b, t); q.z -= 4 * low * t * (1 - t); beam(p, q, w, w); p = q; } }
};
void landmarks(Maker& M) {
    Steel S{M, {0, 0, 0}}; auto go = [&](float x, float y) { M.begin(cellOf({x, y})); };
    struct Mast { float x, y, z0, z1, r0, r1; uint8_t c[3]; }; static const Mast K[] = {{-261, -1133.5f, 119.4f, 121.2f, 6, 5.2f, {46, 44, 46}}, {-261, -1133.5f, 121.2f, 123.3f, 4.6f, 3.8f, {46, 44, 46}}, {-261, -1133.5f, 123.3f, 125.2f, 2.8f, 1.9f, {46, 44, 46}}, {-261, -1133.5f, 125.2f, 126.6f, 1.4f, 1, {46, 44, 46}},      /* the dark stepped crown of the Master on 103rd Street and Riverside Drive */
        {1444, -6785, 330, 378, 6.5f, 5, {165, 165, 162}}, {1444, -6785, 378, 396, 5, 1.8f, {150, 152, 154}}, {1444, -6785, 396, 458, 1.6f, .5f, {130, 132, 134}}, {2027, -6059, 235, 268, 9, 4.5f, {185, 188, 192}}, {2027, -6059, 268, 334, 4.5f, .3f, {185, 188, 192}}, {1727, -6054, 395, 442, 2.6f, .6f, {160, 166, 172}},
        {1132, -6054, 282, 381, 2.4f, .5f, {170, 176, 182}}, {1030, -6053, 255, 356, 1.8f, .8f, {150, 140, 138}}, {722, -6228, 235, 334, 1.3f, .4f, {175, 176, 178}}, {1306, -11354, 415, 546, 3, .8f, {160, 164, 168}}}; for (auto& k : K) { go(k.x, k.y); S.paint(k.c[0], k.c[1], k.c[2]); S.cone({k.x, k.y}, k.r0, k.r1, k.z0, k.z1); if (k.r1 < 1) beacon(M, {k.x, k.y, k.z1 + 1}, RED, 1.2f); }
    go(602, -934); S.paint(96, 116, 114); S.beam({602.45f, -934.4f, 38}, {602.45f, -934.4f, 94.8f}, 4.9f, 5.0f);      // the green glass corner of 455 Central Park West
    go(1444, -6785); for (float z = 316; z < 385; z += 9) beacon(M, {1444, -6776, z}, WHITE, z > 340 ? 1.1f : .8f); for (float z = 392; z < 450; z += 12) beacon(M, {1444, -6783, z}, WHITE, .7f);      // the floodlit top of the Empire State Building
    { const vec2 C{4124, -1342}, d = normalize(vec2{4485 - 3769.f, -1558 + 1130.f}), n{-d.y, d.x}; auto P = [&](float s, float o, float z) { return vec3{C.x + d.x * s + n.x * o, C.y + d.y * s + n.y * o, z}; }; go(C.x, C.y); S.paint(112, 120, 124);      // the Triborough Bridge: suspended span, then its viaduct over the islands
      for (float t : {-210.f, 210.f}) { for (float o : {-14.f, 14.f}) S.beam(P(t, o, 0), P(t, o, 96), 6, 6); for (float z : {40.f, 66.f, 93.f}) S.beam(P(t, -14, z), P(t, 14, z), 5, 6); } S.beam(P(-425, 0, 44), P(425, 0, 44), 30, 6); for (float o : {-14.f, 14.f}) { S.sag(P(-210, o, 95), P(210, o, 95), 44, 1.2f); S.sag(P(-425, o, 46), P(-210, o, 95), 8, 1.2f); S.sag(P(210, o, 95), P(425, o, 46), 8, 1.2f); }
      static const vec2 V[] = {{3769, -1130}, {3669, -1051}, {3585, -929}, {3561, -778}, {3569, -659}, {3598, -324}, {3628, -8}, {3659, 394}, {3670, 679}, {3673, 1189}}; for (size_t k = 0; k + 1 < sizeof V / sizeof *V; k++) { const float a = 44 - 3.f * k, b = 41 - 3.f * k; S.beam({V[k].x, V[k].y, a}, {V[k + 1].x, V[k + 1].y, b}, 28, 4); const float L = length(V[k + 1] - V[k]); for (float s = 0; s < L; s += 40) { const vec2 q = V[k] + (V[k + 1] - V[k]) * (s / L); S.beam({q.x, q.y, 0}, {q.x, q.y, b - 2}, 16, 3); } }
      for (float x : {2811.f, 3033.f}) for (float y : {600.f, 636.f}) S.beam({x, y, 0}, {x, y, 64}, 7, 7); S.beam({2720, 610, 22}, {3650, 640, 24}, 26, 4); }      // the lift span over the Harlem River
    { const vec2 A{4176, -836}, B{4474, -913}, d = normalize(B - A), n{-d.y, d.x}; const float L = length(B - A); go(4325, -870); auto P = [&](float s, float o, float z) { return vec3{A.x + d.x * s + n.x * o, A.y + d.y * s + n.y * o, z}; };      // Hell Gate: an arch between towers of stone
      S.paint(118, 78, 74); for (float o : {-9.f, 9.f}) for (int k = 0; k < 16; k++) { auto z = [&](float t, float h) { return h * (1 - (2 * t - 1) * (2 * t - 1)); }; const float a = k / 16.f, b = (k + 1) / 16.f; S.beam(P(a * L, o, 8 + z(a, 72)), P(b * L, o, 8 + z(b, 72)), 2, 3); S.beam(P(a * L, o, 48 + z(a, 45)), P(b * L, o, 48 + z(b, 45)), 2, 3); S.beam(P(a * L, o, 8 + z(a, 72)), P(b * L, o, 48 + z(b, 45)), 1.2f, 1.2f); S.beam(P(b * L, o, 8 + z(b, 72)), P(b * L, o, 48 + z(b, 45)), 1.2f, 1.2f); }
      S.beam(P(-700, 0, 41), P(L + 700, 0, 41), 18, 4); S.paint(150, 140, 126); for (float t : {-9.f, L + 9}) S.beam(P(t, 0, 0), P(t, 0, 67), 32, 16); for (float s = 40; s < 700; s += 28) { S.beam(P(-s, 0, 0), P(-s, 0, 39), 14, 3); S.beam(P(L + s, 0, 0), P(L + s, 0, 39), 14, 3); } }
    { go(3250, -4697); S.paint(134, 122, 104); const float X[] = {2705, 2832, 3192, 3384, 3684, 3839}; for (float o : {-13.f, 13.f}) { for (int k = 1; k < 5; k++) { S.beam({X[k], -4697 + o, 0}, {X[k], -4697 + o, 104}, 6, 6); } for (int k = 0; k < 5; k++) { const vec3 a{X[k], -4697 + o, k ? 98.f : 46.f}, b{X[k + 1], -4697 + o, k < 4 ? 98.f : 46.f}; S.sag(a, b, k && k < 4 ? 40.f : 6.f, 2.4f); const float L = X[k + 1] - X[k]; for (float s = 12; s < L; s += 18) { const float t = s / L; const float z = mixf(a.z, b.z, t) - 4 * (k && k < 4 ? 40.f : 6.f) * t * (1 - t); S.beam({X[k] + s, -4697 + o, 42}, {X[k] + s, -4697 + o, z}, .9f, .9f); } } } S.beam({2560, -4690, 40}, {4300, -4712, 40}, 28, 8); }      // Queensboro
    // a tug with its barge under the Jersey shore, a tanker at anchor, a ferry off Edgewater
    { auto box = [&](vec2 c, vec2 d, float s0, float s1, float w, float z0, float z1) { const vec2 a = c + d * s0, b = c + d * s1; S.beam({a.x, a.y, (z0 + z1) / 2}, {b.x, b.y, (z0 + z1) / 2}, w, z1 - z0); for (float s : {s0, s1}) { const vec2 q = c + d * s; const vec2 n{-d.y, d.x}; auto P = [&](float o, float z) { return vec3{q.x + n.x * o, q.y + n.y * o, z}; }; const vec3 N{d.x * (s == s1 ? 1 : -1), d.y * (s == s1 ? 1 : -1), 0}; const float h = w / 2 * (s == s1 ? 1 : -1); M.quad(S.at(P(-h, z0), N), S.at(P(h, z0), N), S.at(P(h, z1), N), S.at(P(-h, z1), N)); } };
      const vec2 up = normalize(vec2{-.12f, 1}); go(-1500, -200); S.paint(96, 62, 52); box({-1420, 260}, up, 0, 78, 15, .2f, 3.2f); S.paint(60, 62, 66); box({-1420, 260}, up, -30, -4, 9, .2f, 3); S.paint(200, 198, 190); box({-1420, 260}, up, -20, -9, 6, 3, 9);
      go(-1150, -1900); S.paint(70, 74, 88); box({-1080, -2100}, up, 0, 150, 22, .2f, 6.5f); S.paint(206, 204, 198); box({-1080, -2100}, up, 6, 26, 18, 6.5f, 19); S.paint(120, 70, 60); box({-1080, -2100}, up, 10, 16, 5, 19, 25);
      go(-1500, -1200); S.paint(214, 216, 220); box({-1560, -1250}, up, 0, 26, 8, .3f, 3); S.paint(70, 92, 128); box({-1560, -1250}, up, 5, 21, 6.5f, 3, 6); }
    M.flush();
}
// Ground and rivers. The land goes first: it lies a metre above the water, which at two kilometres is less than a step of the depth buffer.
void land(Maker& M, const std::vector<uint8_t>& vb, const std::vector<uint8_t>& ib, const std::vector<uint8_t>& wb) {
    struct V { float x, y; int16_t z; uint16_t k; }; const size_t nv = vb.size() / 12, nt = ib.size() / 12; std::vector<V> v(nv); memcpy(v.data(), vb.data(), nv * 12); std::vector<uint32_t> t(nt * 3); memcpy(t.data(), ib.data(), nt * 12); std::vector<vec3> n(nv, vec3{0, 0, 0}); auto P = [&](uint32_t k) { return vec3{v[k].x, v[k].y, v[k].z * .1f}; };
    std::unordered_map<uint64_t, vec3> flatN; auto key = [&](uint32_t k) { return uint64_t(uint32_t(int(std::lround(v[k].x * 4)))) << 32 | uint32_t(int(std::lround(v[k].y * 4))); };      // the kinds of ground share their light where they meet
    for (size_t k = 0; k < nt; k++) { const vec3 a = P(t[k * 3]), b = P(t[k * 3 + 1]), c = P(t[k * 3 + 2]), q = cross(b - a, c - a); for (int j = 0; j < 3; j++) { auto& o = flatN[key(t[k * 3 + size_t(j)])]; o = o + q; } } for (uint32_t k = 0; k < nv; k++) n[k] = normalize(flatN[key(k)] + vec3{0, 0, 1e-3f});
    const uint32_t base = uint32_t(M.m.v.size()); static const uint8_t col[3][3] = {{74, 73, 72}, {84, 78, 66}, {100, 104, 72}}; for (uint32_t k = 0; k < nv; k++) M.m.v.push_back(vtx(P(k), n[k], col[v[k].k % 3], LAND | v[k].k << 3, 0, 0, v[k].k ? 225 : std::hypot(v[k].x, v[k].y) < 5000 ? 120 : 200, 0, 40, 40));
    for (size_t k = 0; k < nt; k++) { const vec3 c = (P(t[k * 3]) + P(t[k * 3 + 1]) + P(t[k * 3 + 2])) * (1 / 3.f); M.begin(cellOf({c.x, c.y})); for (int j = 0; j < 3; j++) M.m.i.push_back(base + t[k * 3 + size_t(j)]); }
    // the edge of the land goes down into the water, or the sky would shine through under it
    { std::unordered_map<uint64_t, std::pair<int, std::pair<uint32_t, uint32_t>>> E; auto low = [&](uint32_t a) { return v[a].z < 45; }; for (size_t k = 0; k < nt; k++) for (size_t j = 0; j < 3; j++) { const uint32_t a = t[k * 3 + j], b = t[k * 3 + (j + 1) % 3]; if (!low(a) || !low(b)) continue; const uint64_t A = key(a), B = key(b); auto& e = E[(A < B ? A : B) * 0x9E3779B97F4A7C15ull ^ (A < B ? B : A)]; e.first++; e.second = {a, b}; }
      static const uint8_t stone[3] = {92, 88, 84}; for (auto& e : E) if (e.second.first == 1) { const vec3 a = P(e.second.second.first), b = P(e.second.second.second); const vec2 d{b.x - a.x, b.y - a.y}; if (length(d) < .5f || std::hypot(a.x, a.y) > 9000) continue; const vec3 N = normalize(vec3{d.y, -d.x, 0}); M.begin(cellOf({a.x, a.y})); auto V = [&](vec3 p, float z) { return vtx({p.x, p.y, z}, N, stone, STEEL, 0, 0, 190, 0, 40, 40); }; M.quad(V(a, -.5f), V(b, -.5f), V(b, b.z), V(a, a.z)); } }
    const uint8_t w[3] = {40, 46, 45}; for (size_t k = 0; k < wb.size() / 12; k++) { const float x = rd<float>(wb, k * 12), y = rd<float>(wb, k * 12 + 4), s = rd<float>(wb, k * 12 + 8); M.begin(cellOf({x, y}) + 10000); auto C = [&](float a, float b) { return vtx({x + a * s, y + b * s, .5f}, {0, 0, 1}, w, WATER, 0, 0, 255, 0, 40, 40); }; M.quad(C(-1, -1), C(1, -1), C(1, 1), C(-1, 1)); }
    M.flush();
}
}
// Streets: strips from house to house laid over the ground wherever no detailed ground lies, painted by the shader; along the avenues near by the parked cars are bodies.
bool groundAt(const World& w, float x, float y, float& z);      // world.cpp
namespace {
struct Road { float ax, ay, bx, by; uint8_t half, kind, c0, c1, left, right, lanes, seed; uint8_t pad[4]; }; static_assert(sizeof(Road) == 28, "skyroad record");
struct Relief {      // height of the land mesh, or of the plain ground between the near blocks
    const World& w; std::unordered_map<int, std::vector<std::array<vec3, 3>>> T; static int key(float x, float y) { return int(std::floor(x / 100)) * 4096 + int(std::floor(y / 100)); }
    Relief(const World& w_, const std::vector<uint8_t>& vb, const std::vector<uint8_t>& ib) : w(w_) { for (size_t k = 0; k + 12 <= ib.size(); k += 12) { std::array<vec3, 3> t; for (size_t j = 0; j < 3; j++) { const size_t v = size_t(rd<uint32_t>(ib, k + j * 4)) * 12; t[j] = {rd<float>(vb, v), rd<float>(vb, v + 4), rd<int16_t>(vb, v + 8) * .1f}; }
        const vec3 lo = vmin(t[0], vmin(t[1], t[2])), hi = vmax(t[0], vmax(t[1], t[2])); if (lo.x > 4200 || hi.x < -4200 || lo.y > 4200 || hi.y < -4200) continue; for (float x = std::max(-4200.f, std::floor(lo.x / 100) * 100); x <= std::min(hi.x, 4200.f); x += 100) for (float y = std::max(-4200.f, std::floor(lo.y / 100) * 100); y <= std::min(hi.y, 4200.f); y += 100) T[key(x + 1, y + 1)].push_back(t); } }
    bool at(vec2 p, float& z) const { const auto i = T.find(key(p.x, p.y)); if (i != T.end()) for (auto& t : i->second) { const vec2 a{t[0].x, t[0].y}, b{t[1].x, t[1].y}, c{t[2].x, t[2].y}; const float A = cross(b - a, c - a); if (std::fabs(A) < 1e-3f) continue; const float u = cross(b - p, c - p) / A, v = cross(c - p, a - p) / A, q = 1 - u - v; if (u > -1e-3f && v > -1e-3f && q > -1e-3f) { z = u * t[0].z + v * t[1].z + q * t[2].z + .4f; return true; } }
        if (Skyline::mine(p)) return false; z = std::max(1.6f, w.terrain.at(clampf(p.x, -2990, 2990), clampf(p.y, -3290, 3690))) - .22f + .3f; return true; }
    // Whether there is ground, not whether its height is another than the relief's: many roads lie exactly on the relief, and a far strip, without grain or cracks, lay over the island of Broadway at 110th Street
    bool detailed(vec2 p) const { float z; return !Skyline::mine(p) && (groundAt(w, p.x, p.y, z) || std::fabs(w.groundZ(p.x, p.y) - w.terrain.at(p.x, p.y)) > 1e-5f); }
};
void parked(Maker& M, vec3 p, vec2 d, uint32_t h) {      // a car at the kerb: body and cabin
    static const uint8_t C[8][3] = {{40, 41, 44}, {58, 60, 64}, {196, 198, 200}, {150, 153, 156}, {214, 214, 210}, {46, 58, 92}, {118, 34, 32}, {92, 96, 100}}; const uint8_t* c = C[h & 7]; static const uint8_t glass[3] = {30, 34, 38}; const vec2 n{-d.y, d.x}; const float L = 2.2f + float(h >> 3 & 7) * .04f, W = .92f, H = .92f, T = 1.45f + float(h >> 6 & 3) * .12f;
    auto box = [&](const uint8_t* wall, const uint8_t* top, float a0, float a1, float b0, float b1, float w0, float w1, float z0, float z1) { auto P = [&](float s, float o, float z) { return vec3{p.x + d.x * s + n.x * o, p.y + d.y * s + n.y * o, p.z + z}; }; const vec3 lo[4] = {P(a0, -w0, z0), P(a1, -w0, z0), P(a1, w0, z0), P(a0, w0, z0)}, hi[4] = {P(b0, -w1, z1), P(b1, -w1, z1), P(b1, w1, z1), P(b0, w1, z1)};
        for (int k = 0; k < 4; k++) { const int j = (k + 1) & 3; const vec3 N = normalize(cross(lo[j] - lo[k], hi[k] - lo[k])); auto V = [&](vec3 q) { return vtx(q, N, wall, STEEL, 0, 0, 170, 0, 40, 40); }; M.quad(V(lo[k]), V(lo[j]), V(hi[j]), V(hi[k])); } auto V = [&](vec3 q) { return vtx(q, {0, 0, 1}, top, STEEL, 0, 0, 200, 0, 40, 40); }; M.quad(V(hi[0]), V(hi[1]), V(hi[2]), V(hi[3])); };
    if (p.x * p.x + p.y * p.y > 1150.f * 1150) { box(c, c, -L, L, -L + .9f, L - 1.3f, W, W - .2f, .25f, T - .1f); return; }      // far off: one body
    box(c, c, -L, L, -L + .1f, L - .15f, W, W - .05f, .22f, H); box(glass, c, -L + .5f, L - .95f, -L + 1.1f, L - 1.75f, W - .08f, W - .25f, H, T);
}
// Lamps that are seen as points of light: along the walk on the Jersey shore and on the cables of the George Washington Bridge.
void lamps(Maker& M, const Relief& R) {
    auto one = [&](vec3 p, float r, const uint8_t* c) { const vec2 n = normalize(vec2{-p.x, -p.y}), s{-n.y, n.x}; M.begin(cellOf({p.x, p.y})); auto V = [&](float a, float b) { return vtx({p.x + s.x * a * r, p.y + s.y * a * r, p.z + b * r}, {n.x, n.y, 0}, c, LAMP, a + 1, b + 1, 255, 0, 40, 40); }; M.quad(V(-1, -1), V(1, -1), V(1, 1), V(-1, 1)); };
    static const uint8_t warm[3] = {255, 208, 140}, cold[3] = {236, 240, 255};
    for (float y = -4100; y < 4100; y += 42) { float z = 0, x = -1450; while (x > -2400 && !R.at({x, y}, z)) x -= 6; if (x <= -2400) continue; const uint32_t h = hash2(uint32_t(int(y)), 77); if ((h & 7) > 5) continue; for (float d : {8.f, 120.f + float(h >> 3 & 63)}) if (R.at({x - d, y + float(h >> 9 & 15)}, z) && z < 30) one({x - d, y + float(h >> 9 & 15), z + (d > 9 ? 8.f : 4.5f)}, 1.6f, warm); }
    const vec2 A{-1135, 4739}, B{-2203, 4528}, d = normalize(B - A), n{-d.y, d.x}; const float span = length(B - A), deck = 65, top = 184; for (float s = -180; s < span + 180; s += 18) { const float t = s / span, z = s < 0 ? mixf(top, deck - 6, -s / 200) : s > span ? mixf(top, deck - 6, (s - span) / 190) : deck + 8 + (top - deck - 8) * 4 * (t - .5f) * (t - .5f); for (float o : {-16.f, 16.f}) one({A.x + d.x * s + n.x * o, A.y + d.y * s + n.y * o, z + 1.5f}, 2.2f, cold); } for (vec2 q : {A, B}) { M.begin(cellOf(q)); beacon(M, {q.x, q.y, 190}, RED, 1.4f); }
    M.flush();
}
void streets(Maker& M, const World& w, const std::vector<uint8_t>& vb, const std::vector<uint8_t>& ib) {
    std::vector<uint8_t> f, r; size_t at = 4; if (!readFile(assetPath("assets/world/skyroad.pak"), f) || !block(f, at, r)) return; const Relief R(w, vb, ib); lamps(M, R); size_t np = 0, nc = 0;
    for (size_t k = 0; k + sizeof(Road) <= r.size(); k += sizeof(Road)) { const Road q = rd<Road>(r, k); const vec2 A{q.ax, q.ay}, B{q.bx, q.by}, d = normalize(B - A); const float L = length(B - A), half = q.half * .25f, w0 = std::min(L / 2, q.c0 ? q.c0 * .25f + 9 : 0.f), w1 = std::min(L / 2, q.c1 ? q.c1 * .25f + 9 : 0.f); const int sort = q.kind & 3, lanes = std::min<int>(q.lanes, 15);
        auto run = [&](float s0, float s1, bool node, bool back) {      // back: counted from the far end, so that s is always the way from the crossing
            if (s1 - s0 < .1f) return; const vec2 O = back ? B : A, e = back ? d * -1.f : d, n{-e.y, e.x}; const float lt = (back ? q.right : q.left) * .25f, rt = (back ? q.left : q.right) * .25f; const bool ml = q.kind & (back ? 16 : 8), mr = q.kind & (back ? 8 : 16); const vec2 mid = O + e * ((s0 + s1) / 2); const bool near = !Skyline::mine(mid) || std::max(std::fabs(mid.x), std::fabs(mid.y)) < 1500; const float step = near ? 9.f : 25.f; const int m = std::max(1, int(std::ceil((s1 - s0) / step)));
            for (int i = 0; i < m; i++) { const float a = mixf(s0, s1, float(i) / m), b = mixf(s0, s1, float(i + 1) / m); const vec2 c = O + e * ((a + b) / 2); if (R.detailed(c) || R.detailed(c + n * half) || R.detailed(c - n * half)) continue; const vec2 p[4] = {O + e * a - n * (half + rt), O + e * b - n * (half + rt), O + e * b + n * (half + lt), O + e * a + n * (half + lt)}; float z[4]; bool ok = true; for (int j = 0; j < 4; j++) ok = ok && R.at(p[j], z[j]); if (!ok) continue;
                const bool solid = sort == 1 && !node && std::fabs(e.y) > .8f && c.x > -700 && c.x < 700 && c.y > -1500 && c.y < 1500; const uint8_t rgb[3] = {q.half, back ? q.c1 : q.c0, uint8_t(lanes | (q.kind & 4 ? 16 : 0) | (solid ? 32 : 0))}; const float u = std::fmod(a, 180.f), base = u + (b - a); const int id = STREET | (node ? 8 : 0) | sort << 4 | (ml ? 64 : 0) | (mr ? 128 : 0);
                M.begin(ROADS + uint32_t(std::min(9, int(length(c) / 400))) * 64 + uint32_t(int(std::floor((c.x + 4000) / 1000)) * 8 + int(std::floor((c.y + 4000) / 1000)))); auto V = [&](int j, float s, float o) { return vtx({p[j].x, p[j].y, z[j]}, {0, 0, 1}, rgb, id, s, o + 32, 185, q.seed, back ? q.right : q.left, back ? q.left : q.right); }; M.quad(V(0, u, -half - rt), V(1, base, -half - rt), V(2, base, half + lt), V(3, u, half + lt)); np++;
                if (solid) { M.begin(cellOf(c)); for (float side : {-1.f, 1.f}) if (!(side > 0 ? ml : mr)) for (float s = std::ceil(a / 6) * 6; s < b; s += 6) { const uint32_t h = hash2(uint32_t(k * 2 + (side > 0)), uint32_t(int(s))); if ((h >> 16 & 15) > 12) continue; const float t = (s - a) / (b - a), o = side * (half - 1.15f), v = (o + half + rt) / (2 * half + lt + rt); const vec2 g = O + e * s + n * o; parked(M, {g.x, g.y, mixf(mixf(z[0], z[1], t), mixf(z[3], z[2], t), v) - .1f}, e, h); nc++; } } } };
        run(0, w0, true, false); run(0, w1, true, true); if (L - w0 - w1 > .1f) run(w0, L - w1, false, false); }
    M.flush(); fprintf(stderr, "skyline: %zu strips of street, %zu parked cars\n", np, nc);
}
}
bool Skyline::tone(int bin, vec3& a) {
    static std::unordered_map<int, vec3> T; static bool read = false; if (!read) { read = true; std::vector<uint8_t> r; size_t at = 4; bool ok = ready(); for (int k = 0; k < 4 && ok; k++) { uint32_t h[3]; ok = at + 12 <= file.size(); if (ok) { memcpy(h, &file[at], 12); at += 12 + h[2]; } } if (ok && block(file, at, r)) for (size_t k = 0; k + 8 <= r.size(); k += 8) { auto q = [&](size_t j) { const float v = r[k + 4 + j] / 255.f; return v * v; }; T[int(rd<uint32_t>(r, k))] = {q(0), q(1), q(2)}; } }
    auto i = T.find(bin); if (i == T.end()) return false; a = i->second; return true;
}
// how much a tint takes from a sheet of the wall library: gbuffer.frag squares it and a little more
static uint8_t tintFor(float f) { const float y = clampf(f, .02f, 1); float x = std::sqrt(y); for (int i = 0; i < 4; i++) x -= (x * x * (.7f + .3f * x) - y) / (1.4f * x + .9f * x * x + 1e-4f); return uint8_t(clampf(x * 255 + .5f, 0, 255)); }
bool Skyline::brick(int bin, Mat& m, Tint& t) {
    vec3 a; if (!ready() || !tone(bin, a)) return false; struct K { Mat m; vec3 c; }; static const K C[] = {{M_BRICK_RED, {.204f, .155f, .111f}}, {M_BRICK_BUFF, {.299f, .257f, .173f}}, {M_BRICK_PALE, {.366f, .336f, .252f}}, {M_BRICK_MIXED, {.169f, .071f, .047f}}, {M_LIMESTONE, {.362f, .326f, .284f}}};      // the sheets' mean colours as the finished picture shows them, soot and weather included: measured on 36 drone pictures
    const K* k = &C[4]; if (m != M_LIMESTONE) { float best = 1e9f; for (int i = 0; i < 4; i++) { const vec3 r{a.x / C[i].c.x, a.y / C[i].c.y, a.z / C[i].c.z}; const float hi = std::max(r.x, std::max(r.y, r.z)), lo = std::min(r.x, std::min(r.y, r.z)), e = std::log(hi / lo) + std::max(0.f, std::log(hi)) * 2 + std::max(0.f, std::log(.22f / hi)); if (e < best) best = e, k = &C[i]; } }
    m = k->m; { const float hi = std::max(a.x / k->c.x, std::max(a.y / k->c.y, a.z / k->c.z)); if (hi > 1) a = a * (1 / hi); }      // brighter than the sheet can be: at least the right hue
    t = {tintFor(a.x / k->c.x), tintFor(a.y / k->c.y), tintFor(a.z / k->c.z)};
    if (m == M_BRICK_RED) { const float v = std::max<float>(152, std::max(t.r, std::max(t.g, t.b))), r = std::min(255.f, (v - 150) / .46f); auto f = [&](uint8_t c, float e) { return uint8_t(clampf(r * std::pow(std::min(1.f, c / v), 1 / e), 0, 255)); }; t = {uint8_t(r), f(t.g, .62f), f(t.b, .84f)}; }      // redBrick() turns it back
    return true;
}
bool Skyline::ready() { if (state < 0) { state = !getenv("OLDCITY") && readFile(assetPath("assets/world/skyline.pak"), file) && file.size() > 8 && !memcmp(file.data(), "SKY1", 4); } return state > 0; }
void Skyline::load(Renderer& r, World& w) {
    if (!ready()) return; const double t0 = nowSeconds(); hgt.assign(size_t(HN) * HN, 0); std::vector<uint8_t> hd, lv, rg, ed; size_t at = 4; if (!block(file, at, hd) || !block(file, at, lv) || !block(file, at, rg) || !block(file, at, ed)) { fprintf(stderr, "skyline.pak is damaged\n"); state = 0; return; }
    Maker M; houses(M, hd, lv, rg, ed); landmarks(M); std::vector<uint8_t> lf, vb, ib, wb, tb; at = 4; if (readFile(assetPath("assets/world/skyland.pak"), lf) && block(lf, at, vb) && block(lf, at, ib) && block(lf, at, wb) && block(lf, at, tb)) { land(M, vb, ib, wb); streets(M, w, vb, ib); }
    std::vector<Piece>& pc = M.pc; std::stable_sort(pc.begin(), pc.end(), [](const Piece& a, const Piece& b) { return a.cell != b.cell ? a.cell < b.cell : a.back < b.back; });
    std::vector<uint32_t> idx; idx.reserve(M.m.i.size()); cells.clear(); roads.clear(); uint32_t last = ~0u; for (auto& p : pc) { auto& cs = p.cell >= ROADS ? roads : cells; if (p.cell != last) { cs.push_back({}); cs.back().first = uint32_t(idx.size()); last = p.cell; } auto& c = cs.back(); for (uint32_t k = 0; k < p.n; k++) { const uint32_t i = M.m.i[p.first + k]; idx.push_back(i); c.lo = vmin(c.lo, M.m.v[i].p); c.hi = vmax(c.hi, M.m.v[i].p); } (p.back == 3 ? c.back : p.back == 2 ? c.mid : p.back ? c.low : c.n) += p.n; }
    // the near blocks stand in the way of the sun too
    { const float O = -HN * HC / 2; for (int j = 0; j < HN; j++) for (int i = 0; i < HN; i++) { const vec2 q{O + (i + .5f) * HC, O + (j + .5f) * HC}; if (!mine(q)) { const float z = roofAt(q, -1); hgt[size_t(j) * HN + size_t(i)] = uint8_t(clampf(z, 0, 255)); } } }
    glGenTextures(1, &tex); glBindTexture(GL_TEXTURE_2D, tex); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, HN, HN, 0, GL_RED, GL_UNSIGNED_BYTE, hgt.data()); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
    GLuint b[2]; glGenVertexArrays(1, &vao); glBindVertexArray(vao); glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); stillBuffer(GL_ARRAY_BUFFER, M.m.v.size() * sizeof(FV), M.m.v.data()); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); stillBuffer(GL_ELEMENT_ARRAY_BUFFER, idx.size() * 4, idx.data()); layout();
    // trees: one card each that turns to the eye
    { std::vector<FV> q; std::vector<uint32_t> ti; const size_t n = tb.size() / 12; trees.clear(); struct T { float x, y; int16_t z; uint8_t s, k; }; std::vector<std::pair<uint32_t, T>> o(n); for (size_t k = 0; k < n; k++) { T t = rd<T>(tb, k * 12); o[k] = {cellOf({t.x, t.y}), t}; } std::stable_sort(o.begin(), o.end(), [](auto& a, auto& b) { return a.first < b.first; }); uint32_t last = ~0u;
      for (auto& e : o) { const T& t = e.second; const vec3 p{t.x, t.y, t.z * .1f}; const float s = t.s * .25f; if (e.first != last) { trees.push_back({}); trees.back().first = uint32_t(ti.size()); last = e.first; } auto& c = trees.back(); c.lo = vmin(c.lo, p - vec3{s, s, 2}); c.hi = vmax(c.hi, p + vec3{s, s, 20}); c.n += 6;
          const uint32_t b = uint32_t(q.size()), h = hash2(uint32_t(int(t.x * 10)), uint32_t(int(t.y * 10))); const uint8_t rgb[3] = {uint8_t(h & 255), uint8_t(h >> 8 & 255), uint8_t(h >> 16 & 255)}; for (int k = 0; k < 4; k++) { FV f = vtx(p, {0, 0, 1}, rgb, t.k, 0, 0, 255, 0, t.s, 0); f.n[0] = int8_t(k == 1 || k == 2 ? 127 : -127); f.n[1] = int8_t(k > 1 ? 127 : 0); q.push_back(f); } for (uint32_t k : {0u, 1u, 2u, 0u, 2u, 3u}) ti.push_back(b + k); }
      if (n) { GLuint b[2]; glGenVertexArrays(1, &vaoT); glBindVertexArray(vaoT); glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); stillBuffer(GL_ARRAY_BUFFER, q.size() * sizeof(FV), q.data()); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); stillBuffer(GL_ELEMENT_ARRAY_BUFFER, ti.size() * 4, ti.data()); layout(); } fprintf(stderr, "skyline: %zu trees\n", n); }
    std::vector<uint8_t>().swap(file); std::vector<uint8_t>().swap(hgt); size_t nb = 0; for (auto& c : cells) nb += c.back; fprintf(stderr, "skyline: %zu buildings, %zu tris (%zu turned away), %zu verts, %zu cells, %.0f MB, %.2fs\n", hd.size() / 20, idx.size() / 3, nb / 3, M.m.v.size(), cells.size(), (M.m.v.size() * sizeof(FV) + idx.size() * 4) * 1e-6, nowSeconds() - t0); (void)r; (void)w;
}
void Skyline::draw(Renderer& r, const vec4 pl[6], const Camera& c) {
    if ((!vao && !slabs) || !sw(SW_SKYLINE)) return; static Renderer::Prog prog[2]; Renderer::Prog& p = prog[r.idPass]; const std::string as = slabs ? "#define SURFACE\n#define PACKED\n" : "#define SURFACE\n"; if (!p.id) p = r.build("skyline.vert", "skyline.frag", r.idPass ? as + "#define MATID\n" : as); if (!r.madeYet(p)) return;
    const bool out = std::fabs(c.p.x) > 1100 || std::fabs(c.p.y) > 1300 || c.p.z > 245, low = out || c.p.z > 62 || std::fabs(c.p.x) > 670 || std::fabs(c.p.y) > 970; static Renderer::Runs runs; runs.clear(); size_t n = 0, nc = 0; const double now = slabs ? nowSeconds() : 0; static std::vector<std::pair<uint32_t, uint32_t>> show; show.clear();
    // those of one list that show, near ones first; draw(): in this order, too, from one slab after the other
    auto list = [&](int l, auto many) { show.clear(); size_t all = 0; const auto& of = listOf(l); for (size_t j = 0; j < of.size(); j++) { const auto& q = of[j]; if (!seen(pl, q.lo, q.hi) || (r.occOn && r.occ.hidden(q.lo, q.hi))) continue; const uint32_t k = many(q); if (!k || (slabs && !bring(l, j, now))) continue; show.push_back({slabs ? there[l][j].spot.at : q.first, k}); all += k; } return all; };
    auto draw = [&] { for (size_t j = 0; j < show.size(); j++) { if (slabs && j && Slabs::slabOf(show[j].first) != Slabs::slabOf(show[j - 1].first)) r.drawRuns(runs, slabs.get()); runs.add(Renderer::Range{show[j].first, show[j].second, {}, {}}); } r.drawRuns(runs, slabs.get()); };
    if (slabs) for (int l = 0; l < 3; l++) for (size_t j = size_t(r.frameNo) % 16, some = 0; j < there[l].size(); j += 16) { const auto& q = listOf(l)[j]; auto& t = there[l][j]; if (!r.occOn || !r.occ.hidden(q.lo, q.hi)) { if (t.spot.in() || some++ < 1) bring(l, j, now); } else if (t.spot.in() && now - t.last > 20) slabs->drop(t.spot); }      // what one would see on turning round is there before; what has long been hidden goes
    n = list(0, [&](const Cell& q) { return q.n + (low ? q.low : 0) + (out || c.p.z > 157 ? q.mid : 0) + (out ? q.back : 0); }); nc = show.size();
    if (!n) return; glUseProgram(p.id); if (slabs) glUniform1i(p.u("uTable"), Slabs::TABLE); r.bind(0, GL_TEXTURE_2D, tex, p, "uHgt"); glUniform4f(p.u("uHgtR"), -HN * HC / 2, -HN * HC / 2, 1 / (HN * HC), 0); glBindVertexArray(vao); glEnable(GL_CULL_FACE); glDepthFunc(GL_LESS); draw(); r.stats[0] += int(n / 3); size_t nt = list(1, [](const Cell& q) { return q.n; });
    if (nt) { glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(-2, -2); draw(); glPolygonOffset(0, 0); glDisable(GL_POLYGON_OFFSET_FILL); r.stats[0] += int(nt / 3); nt = 0; } glDepthFunc(GL_LEQUAL);
    if (vaoT || slabs) { nt = list(2, [](const Cell& q) { return q.n; }); if (nt) { static Renderer::Prog tree[2]; Renderer::Prog& p = tree[r.idPass]; if (!p.id) p = r.build("skyline.vert", "skytree.frag", as + (r.idPass ? "#define TREES\n#define MATID\n" : "#define TREES\n")); if (!r.madeYet(p)) return; glUseProgram(p.id); if (slabs) glUniform1i(p.u("uTable"), Slabs::TABLE); glBindVertexArray(vaoT); glDisable(GL_CULL_FACE); draw(); glEnable(GL_CULL_FACE); r.stats[0] += int(nt / 3); } }
    static const bool say = getenv("SKYSTATS"); if (say) fprintf(stderr, "skyline: %zu tris, %zu cells, %zu trees\n", n / 3, nc, nt / 6);
}
#ifndef __EMSCRIPTEN__
// each cell for itself, in steps of 1 / 64 m
void skylineFold(Ark& a, const std::vector<uint8_t> v[2], const std::vector<uint32_t> i[2], const std::vector<uint8_t> list[3]) {
    std::vector<uint8_t> all; std::vector<Folded> f[3]; std::vector<Cell> of[3]; for (int l = 0; l < 3; l++) {
        const FV* V = reinterpret_cast<const FV*>(v[l == 2].data()); const auto& I = i[l == 2]; std::vector<uint32_t> to(v[l == 2].size() / sizeof(FV), ~0u); of[l].resize(list[l].size() / sizeof(Cell)); if (!of[l].empty()) memcpy(of[l].data(), list[l].data(), list[l].size());
        for (auto& c : of[l]) { const uint32_t n = c.n + c.low + c.mid + c.back; std::vector<uint32_t> li(I.begin() + c.first, I.begin() + c.first + n), was; std::vector<Slabs::Raw> w; for (uint32_t& x : li) { if (to[x] == ~0u) { to[x] = uint32_t(w.size()); was.push_back(x); const FV& q = V[x]; Slabs::Raw o; for (int j = 0; j < 3; j++) o.p[j] = int32_t(std::lround(q.p[j] * 64)); memcpy(&o.n, q.n, 4); o.uv[0] = q.uv[0]; o.uv[1] = q.uv[1]; memcpy(o.c, q.c, 4); memcpy(o.e, q.e, 4); w.push_back(o); } x = to[x]; } for (uint32_t x : was) to[x] = ~0u;
            Ark b; b.row(w.data(), w.size(), sizeof(Slabs::Raw)); b.index(li.data(), li.size()); f[l].push_back({uint32_t(all.size()), uint32_t(b.d.size()), uint32_t(w.size()), n}); all.insert(all.end(), b.d.begin(), b.d.end()); c.first = 0; } }
    uint32_t n = uint32_t(all.size()); a(of[0], of[1], of[2], f[0], f[1], f[2], n); a.raw(all.data(), n); }
#endif
void skylineArk(Ark& a) {
    if (!a.out && gPacked) {
        state = 1; uint32_t n = 0; a(cells, roads, trees, fold[0], fold[1], fold[2], n); if (!a.good || a.at + n > a.d.size()) { a.good = false; return; } folded.resize(n); a.raw(folded.data(), n); slabs = std::make_unique<Slabs>(Slabs::SQUARES, 32768, 73728, 16384); for (int l = 0; l < 3; l++) { a.good &= fold[l].size() == listOf(l).size(); there[l].assign(fold[l].size(), {}); }
        a.texture(GL_TEXTURE_2D, tex); return; }
    if (!a.out) { state = 1; glGenVertexArrays(1, &vao); glGenVertexArrays(1, &vaoT); }
#ifndef __EMSCRIPTEN__
    const auto keep = cells, keepR = roads; std::vector<uint8_t> V[2]; std::vector<uint32_t> I[2];
#endif
    for (int k = 0; k < 2; k++) {
        GLuint b[2] = {}; const void *pv = nullptr, *pi = nullptr; size_t nv = 0, ni = 0; glBindVertexArray(k ? vaoT : vao);
#ifndef __EMSCRIPTEN__
        std::vector<FV> v; std::vector<uint32_t> i;      // corners that are alike once; telephones do without what only somebody high in the air sees
        if (a.out) { GLint q = 0; glGetVertexAttribiv(0, GL_VERTEX_ATTRIB_ARRAY_BUFFER_BINDING, &q); b[0] = GLuint(q); glGetIntegerv(GL_ELEMENT_ARRAY_BUFFER_BINDING, &q); b[1] = GLuint(q); v.resize(bytesOf(b[0]) / sizeof(FV)); i.resize(bytesOf(b[1]) / 4); bytesFrom(b[0], v.data(), v.size() * sizeof(FV)); bytesFrom(b[1], i.data(), i.size() * 4);
            if (!k && a.tier < 2) { std::vector<uint32_t> o; for (auto* l : {&cells, &roads}) for (auto& c : *l) { const uint32_t f = c.first; if (a.tier == 0) c.mid = c.back = 0; const uint32_t n = c.n + c.low + c.mid + c.back; c.first = uint32_t(o.size()); o.insert(o.end(), i.begin() + f, i.begin() + f + n); } i.swap(o); }
            if (a.tier < 3 && !i.empty()) { for (auto& q : v) { q.p.x = std::round(q.p.x * 64) / 64; q.p.y = std::round(q.p.y * 64) / 64; q.p.z = std::round(q.p.z * 64) / 64; } std::vector<uint32_t> m(v.size()); size_t n = meshopt_generateVertexRemap(m.data(), i.data(), i.size(), v.data(), v.size(), sizeof(FV)); std::vector<FV> w(n); meshopt_remapVertexBuffer(w.data(), v.data(), v.size(), sizeof(FV), m.data()); meshopt_remapIndexBuffer(i.data(), i.data(), i.size(), m.data()); v.resize(n); n = meshopt_optimizeVertexFetch(v.data(), i.data(), i.size(), w.data(), n, sizeof(FV)); v.resize(n); }
            pv = v.data(); pi = i.data(); nv = v.size(); ni = i.size(); glBindVertexArray(k ? vaoT : vao); if (a.tier < 3) { V[k].resize(nv * sizeof(FV)); if (nv) memcpy(V[k].data(), v.data(), V[k].size()); I[k].swap(i); continue; } }
#endif
        a.buffer(GL_ARRAY_BUFFER, b[0], sizeof(FV), pv, nv); a.buffer(GL_ELEMENT_ARRAY_BUFFER, b[1], 4, pi, ni); if (!a.out) layout();
    }
#ifndef __EMSCRIPTEN__
    if (a.out && a.tier < 3) { std::vector<uint8_t> list[3]; for (int l = 0; l < 3; l++) { auto& c = listOf(l); list[l].resize(c.size() * sizeof(Cell)); if (!c.empty()) memcpy(list[l].data(), c.data(), list[l].size()); } skylineFold(a, V, I, list); } else
#endif
    a(cells, roads, trees);
    a.texture(GL_TEXTURE_2D, tex);
#ifndef __EMSCRIPTEN__
    if (a.out) cells = keep, roads = keepR;
#endif
}
#ifndef __EMSCRIPTEN__
int skyCells(const std::string& file, const std::function<void(bool trees, const std::vector<Slabs::Raw>&)>& f) {      // some of the cells, for a test (corners.cpp)
    Ark a; a.out = false; if (!readFile(file, a.d)) return 0; skylineArk(a); int n = 0; if (a.good) for (int l = 0; l < 3; l++) for (size_t k = 2; k < fold[l].size(); k += fold[l].size() / 5 + 1) { const Folded& q = fold[l][k]; Ark b; b.out = false; b.d.assign(folded.begin() + std::ptrdiff_t(q.at), folded.begin() + std::ptrdiff_t(q.at + q.size)); std::vector<Slabs::Raw> v(q.nv); b.row(v.data(), v.size(), sizeof(Slabs::Raw)); if (b.good && !v.empty()) f(l == 2, v), n++; } return n; }
#endif
