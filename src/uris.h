// Shared by the files of Uris Hall: b_uris.cpp (wings, tower), b_uris_front.cpp, b_uris_north.cpp (set-back storey, reading room), b_uris_terrace.cpp, b_uris_curl.cpp.
#pragma once
#include "campus.h"
#include <functional>
namespace uris {
const Mat UC = M_TERRACOTTA;                                       // fine smooth stone; the slabs and their joints are laid by ashlar() below
const Tint FRONT{198, 199, 217}, FRONTD{170, 168, 184}, SHADE{94, 95, 122}, CAST{200, 196, 203}, WING{198, 194, 203}, CASTD{94, 91, 104}, ALUM{196, 208, 228}, SAGE{96, 132, 116}, GRILLE{66, 100, 86}, PLINTH{122, 130, 135}, SPAN{58, 59, 62};
const vec3 INDOOR{1.f, .86f, .66f};
const float FY = 69.55f, GZ = 47.75f, WY0 = 75.9f, WY1 = 117.15f, TX = 24.9f, TY0 = 84.6f, TY1 = 104.25f;       // front plane, terrace level, wings, tower

// window seeds by what the glass shader will show: 0 dark empty room, 1 blind drawn, 2 lit room
inline float roomSeed(Rng& g, int kind) { auto h = [](float p) { auto fr = [](float x) { return x - std::floor(x); }; p = fr(p * .1031f); p *= p + 33.33f; p *= p + p; return fr(p); }; for (int k = 0; k < 200; k++) { float s = g.f(), e = s * 911 + 1, b = h(e * 2.17f), l = h(e * 1.93f); if (kind == 0 ? b > .57f && b < .88f && l < .5f : kind == 1 ? b < .5f && l < .5f : b > .57f && b < .88f && l > .93f) return s; } return .3f; }
inline Tint mul(Tint t, float k) { auto f = [&](uint8_t c) { return uint8_t(clampf(c * k, 0, 255)); }; return {f(t.r), f(t.g), f(t.b)}; }

// wall-local drawing frame: x to the right along the wall seen from outside, y into the building, z absolute
struct Wall {
    World& w; MeshBuilder& m; vec2 o; float yaw, cs, sn;
    Wall(World& w_, float x, float y, float yaw_) : w(w_), m(w_.st), o{x, y}, yaw(yaw_), cs(std::cos(yaw_)), sn(std::sin(yaw_)) {}
    vec3 at(float x, float y, float z) const { return {o.x + x * cs - y * sn, o.y + x * sn + y * cs, z}; }
    Wall sub(float x, float y, float dyaw = 0) const { vec3 p = at(x, y, 0); return Wall(w, p.x, p.y, yaw + dyaw); }
    void on(Tint t = {}) { m.frame({o.x, o.y, 0}, yaw); m.tint = t; }
    void off() { m.tint = {}; m.frame({0, 0, 0}); }
    void box(float x0, float x1, float y0, float y1, float z0, float z1, Mat mt, Tint t = {}, int skip = 0) { on(t); m.box({x0, y0, z0}, {x1, y1, z1}, mt, skip); off(); }
    void quad(float x0, float x1, float z0, float z1, float y, Mat mt, Tint t = {}) { on(t); m.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, mt); off(); }
    void flat(float x0, float x1, float y0, float y1, float z, Mat mt, Tint t = {}, bool up = true) { on(t); if (up) m.quad({x0, y0, z}, {x1, y0, z}, {x1, y1, z}, {x0, y1, z}, mt); else m.quad({x0, y1, z}, {x1, y1, z}, {x1, y0, z}, {x0, y0, z}, mt); off(); }
    void side(float x, float y0, float y1, float z0, float z1, bool right, Mat mt, Tint t = {}) { on(t); if (right) m.quad({x, y0, z0}, {x, y1, z0}, {x, y1, z1}, {x, y0, z1}, mt); else m.quad({x, y1, z0}, {x, y0, z0}, {x, y0, z1}, {x, y1, z1}, mt); off(); }       // a face across the wall, looking to +x (right) or -x
    void reveal(float x0, float x1, float z0, float z1, float y0, float y1, Mat mt, Tint t, bool floor = true) { side(x0, y0, y1, z0, z1, true, mt, t); side(x1, y0, y1, z0, z1, false, mt, t); flat(x0, x1, y0, y1, z1, mt, mul(t, .9f), false); if (floor) flat(x0, x1, y0, y1, z0, mt, t); }
    void wallTo(const std::vector<Opening>& op, float L, float z0, float z1, Tint t) { on(t); m.wall(0, L, z0, z1, op, .12f, M_SASH, 0); off(); }
    void win(const char* n, float xc, float y, float z0, float z1, float ww, Tint sash, float seed = -1) { w.put(n, at(xc, y, (z0 + z1) / 2), yaw, ww / 2, (z1 - z0) / 2, sash, 1, seed); }
    void clear(float x0, float x1, float z0, float z1, float y, Tint t = {206, 214, 220}) { MeshBuilder& g = w.gl; g.frame({o.x, o.y, 0}, yaw); g.tint = t; g.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, M_GLASS); g.tint = {}; g.frame({0, 0, 0}); }
    void lampAt(float x, float y, float z, vec3 c, float lm, float r) { light(w, at(x, y, z), c, lm, r); }
};
inline void slab(World& w, float x0, float y0, float x1, float y1, float z, Mat m, Tint t = {}) { w.st.frame({0, 0, 0}); w.st.tint = t; w.st.quad({x0, y0, z}, {x1, y0, z}, {x1, y1, z}, {x0, y1, z}, m); w.st.tint = {}; }
inline void body(World& w, float x0, float x1, float y0, float y1, float z0, float z1, Mat m, Tint t = {}, int skip = 16) { w.st.frame({0, 0, 0}); w.st.tint = t; w.st.box({std::min(x0, x1), std::min(y0, y1), z0}, {std::max(x0, x1), std::max(y0, y1), z1}, m, skip); w.st.tint = {}; }

// ---- ashlar: every slab is a face of its own, 5 mm before the mortar bed, with its own tone -------------------------------------
struct Hole { float x0, x1, z0, z1; };
struct Course { float h, len; };                                   // height of a course and the usual length of its slabs
struct Laying { std::vector<Course> c; float z0 = 0; Tint t, bed; float vary = .07f, gap = .004f; bool random = false; };      // courses from z0 upwards, again and again; random: lengths differ, a slab here and there is halved
inline float h01(uint32_t a, uint32_t b) { return float(hash2(a, b) % 8191) / 8191.f; }
inline void pieces(std::vector<Hole>& r, const Hole& h) { std::vector<Hole> o; for (auto& q : r) { if (h.x0 >= q.x1 - 1e-4f || h.x1 <= q.x0 + 1e-4f || h.z0 >= q.z1 - 1e-4f || h.z1 <= q.z0 + 1e-4f) { o.push_back(q); continue; }
        const float a = std::max(q.z0, h.z0), b = std::min(q.z1, h.z1); if (h.z0 > q.z0 + 1e-3f) o.push_back({q.x0, q.x1, q.z0, a}); if (h.z1 < q.z1 - 1e-3f) o.push_back({q.x0, q.x1, b, q.z1}); if (h.x0 > q.x0 + 1e-3f) o.push_back({q.x0, h.x0, a, b}); if (h.x1 < q.x1 - 1e-3f) o.push_back({h.x1, q.x1, a, b}); } r.swap(o); }
// place: takes a point of the unrolled wall (x, y, z) to the frame in use; for a flat wall the identity
inline void ashlar(MeshBuilder& m, float x0, float x1, float z0, float z1, const Laying& L, const std::vector<Hole>& holes = {}, uint32_t seed = 1, float y = 0, float zTop = 1e9f, const std::function<vec3(float, float, float)>& place = nullptr) {
    auto P = [&](float x, float yy, float z) { return place ? place(x, yy, z) : vec3{x, yy, z}; }; const Tint t0 = m.tint; const size_t v0 = m.v.size();
    float per = 0; for (auto& c : L.c) per += c.h; int row = int(std::floor((z0 - L.z0) / per)) * int(L.c.size()); float z = L.z0 + std::floor((z0 - L.z0) / per) * per; const float len = x1 - x0;
    for (; z < z1 - 1e-3f; row++) { const Course& c = L.c[size_t(((row % int(L.c.size())) + int(L.c.size())) % int(L.c.size()))]; const float a = std::max(z, z0), b = std::min(z + c.h, z1), zc = z; z += c.h; if (b - a < .012f) continue;
        std::vector<Hole> bed{{x0, x1, a, b}}; for (auto& h : holes) pieces(bed, h); m.tint = L.bed; for (auto& q : bed) { const int n = place ? std::max(1, int((q.x1 - q.x0) / .4f + .5f)) : 1; for (int k = 0; k < n; k++) { const float u = mix(q.x0, q.x1, float(k) / n), v = mix(q.x0, q.x1, float(k + 1) / n); m.quad(P(u, y + .005f, q.z0), P(v, y + .005f, q.z0), P(v, y + .005f, q.z1), P(u, y + .005f, q.z1), UC); } }
        const uint32_t r = hash2(seed, uint32_t(row + 1000)); int n = std::max(1, int(len / c.len + .5f)); const float w = len / n, off = L.random ? h01(r, 3) : (row & 1) ? .5f : 0.f; std::vector<float> X{x0}; for (int k = 0; k <= n; k++) { const float x = x0 + (k + off + (L.random ? .34f * (h01(r, 40 + k) - .5f) : 0)) * w; if (x > X.back() + .22f && x < x1 - .22f) X.push_back(x); } X.push_back(x1);
        for (size_t k = 0; k + 1 < X.size(); k++) { const uint32_t id = hash2(r, uint32_t(k + 77)); std::vector<Hole> bl{{X[k], X[k + 1], a, b}}; if (L.random && c.h > 1.f && b - a > c.h * .9f && h01(id, 5) < .16f) { const float s = mix(a, b, h01(id, 6) < .5f ? .38f : .62f); bl = {{X[k], X[k + 1], a, s}, {X[k], X[k + 1], s, b}}; }
            for (size_t j = 0; j < bl.size(); j++) { const Hole q0 = bl[j]; std::vector<Hole> q{q0}; for (auto& h : holes) pieces(q, h); const float v = 1 + L.vary * (2 * h01(id, 9 + uint32_t(j)) - 1), hu = L.vary * .35f * (2 * h01(id, 21 + uint32_t(j)) - 1); auto f8 = [](float f) { return uint8_t(clampf(f, 0, 255)); }; m.tint = {f8(L.t.r * (v + hu)), f8(L.t.g * v), f8(L.t.b * (v - hu))};
                for (auto& e : q) { auto in = [&](float e0, float p, float lim, float s) { return std::fabs(e0 - p) < 1e-3f && std::fabs(e0 - lim) > 1e-3f ? e0 + s * L.gap : e0; }; const float u = in(e.x0, q0.x0, x0, 1), o = in(e.x1, q0.x1, x1, -1), p = e.z0 <= q0.z0 + 1e-3f && q0.z0 > z0 + 1e-3f ? e.z0 + L.gap : e.z0, t = e.z1 >= q0.z1 - 1e-3f && q0.z1 < z1 - 1e-3f ? e.z1 - L.gap : e.z1; if (o - u < .01f || t - p < .01f) continue; const int nn = place ? std::max(1, int((o - u) / .4f + .5f)) : 1; for (int i = 0; i < nn; i++) { const float s0 = mix(u, o, float(i) / nn), s1 = mix(u, o, float(i + 1) / nn); m.quad(P(s0, y, p), P(s1, y, p), P(s1, y, t), P(s0, y, t), UC); } } } }
        (void)zc; }
    if (zTop < 1e8f) for (size_t k = v0; k < m.v.size(); k++) m.v[k].ex[0] = uint8_t(clampf((zTop - m.v[k].p.z) * (127 / 8.f), 0, 127));      // runs of soot below the coping
    m.tint = t0;
}
inline void stone(Wall& f, float x0, float x1, float z0, float z1, const Laying& L, const std::vector<Hole>& h = {}, uint32_t seed = 1, float y = 0, float zTop = 1e9f) { f.on(); ashlar(f.m, x0, x1, z0, z1, L, h, seed, y, zTop); f.off(); }
// random ashlar of 1964: slabs of 1.55 to 1.62 m, single or halved, between bands of .35 m; a storey of the tower is one set
inline Laying random64(Tint t, float z0 = 60.75f) { Laying L; L.c = {{1.62f, .88f}, {.36f, 1.35f}, {1.17f, 1.0f}, {.35f, 1.5f}}; L.z0 = z0; L.t = t; L.bed = mul(t, 1.10f); L.random = true; L.vary = .032f; return L; }
// slabs at given joints: X and Z are the lines of the joints; a hole takes its part out of the slabs it cuts, and a slab that ends at a hole keeps no joint there
struct Slabs { Tint t, joint; float gap = .005f, vary = .03f; std::function<float(float, float)> tone; };      // tone: 0 as the others, down to -1 grey and dark, up to 1 warm
void slabs(Wall& f, const std::vector<float>& X, const std::vector<float>& Z, const Slabs& S, const std::vector<Hole>& H, uint32_t seed, float y = 0, float zTop = 1e9f);
void rise(Wall& f, float x, float y, float z, float hw, float len, float k, Tint t, int seed);      // soot that climbs a wall from a wet ledge at z
float glassSeed(Rng& g, int want);      // seed of a window that shows: 0 a dark bare room, 1 a lit one, 2 a roller shade right down, 3 one part of the way down, 4 and 5 the same before a lit room
// coping in lengths with open joints. Runs along x of the wall frame; y0 its outer edge
inline void coping(Wall& f, float x0, float x1, float y0, float y1, float z0, float z1, float len, Mat mt, Tint t, uint32_t seed, float vary = .10f, Tint joint = {0, 0, 0}) { const int n = std::max(1, int((x1 - x0) / len + .5f)); for (int k = 0; k < n; k++) { const float a = mix(x0, x1, float(k) / n), b = mix(x0, x1, float(k + 1) / n); f.box(a + (k ? .005f : 0), b - (k + 1 < n ? .005f : 0), y0, y1, z0, z1, mt, mul(t, 1 + vary * (2 * h01(seed, uint32_t(k)) - 1)), 0); } f.box(x0 + .01f, x1 - .01f, y0 + .012f, y1 - .012f, z0 + .01f, z1 - .012f, mt, joint.r ? joint : mul(t, .45f), 3); }
// fine upright corrugation: half round ribs, one face each with bent normals
inline void ribs(Wall& f, float x0, float x1, float z0, float z1, float y, float pitch, Mat mt, Tint t) { f.on(t); const int n = std::max(1, int((x1 - x0) / pitch + .5f)); for (int k = 0; k < n; k++) { const float a = mix(x0, x1, float(k) / n), b = mix(x0, x1, float(k + 1) / n), s = .80f, c = .60f; uint32_t q[4] = {f.m.vert({a, y, z0}, {-s, -c, 0}, 0, z0, mt), f.m.vert({b, y, z0}, {s, -c, 0}, .1f, z0, mt), f.m.vert({b, y, z1}, {s, -c, 0}, .1f, z1, mt), f.m.vert({a, y, z1}, {-s, -c, 0}, 0, z1, mt)}; for (int i : {0, 1, 2, 0, 2, 3}) f.m.i.push_back(q[i]); } f.off(); }
// plain capitals drawn with strokes, for cut inscriptions: z baseline, h height, pitch from letter to letter, sw width of the stroke
void inscription(Wall& f, const char* s, float x0, float y, float z, float h, float wide, float pitch, float sw, Mat mt, Tint t);
void front(World& w, Rng& g); void north(World& w); void terrace(World& w); void curl(World& w);
}
