// The engineering block on 120th Street: Seeley W. Mudd (1961) and the Computer Science building (1983), with the high basement they
// share along the street (the Schapiro Center beside them is in b_cepsr.cpp). Wall planes, sills, ledges, window spacing and roof
// levels are read off the city's 2017 lidar; stone, glass, joints and interiors follow the reference walk, seconds 440 to 760.
#include "campus.h"
#include "lettering.h"
namespace {
const float HP = PI / 2; const Mat ST = M_JURA, BK = M_BRICK_RED;
const Tint PALE{222, 236, 250}, PALED{186, 194, 204}, JOINT{92, 94, 102}, JFINE{112, 116, 124}, JDEEP{62, 62, 68}, BRICK{224, 222, 232}, TEAL{104, 134, 132}, TRIM{206, 203, 198}, DK{34, 34, 36}, STUC{218, 236, 248}, ROSE{190, 191, 208};
const vec3 INDOOR{1.f, .86f, .66f};
// what a pane will show: 0 dark empty room, 1 blind drawn, 2 lit room (the hashes of shaders/facade.glsl)
float roomSeed(Rng& g, int kind) { auto h = [](float p) { auto fr = [](float x) { return x - std::floor(x); }; p = fr(p * .1031f); p *= p + 33.33f; p *= p + p; return fr(p); }; for (int k = 0; k < 200; k++) { float s = g.f(), e = s * 911 + 1, b = h(e * 2.17f), l = h(e * 1.93f); if (kind == 0 ? b > .57f && b < .88f && l < .5f : kind == 1 ? b < .5f && l < .5f : b > .57f && b < .88f && l > .93f) return s; } return .3f; }
float anySeed(Rng& g, float blind = .3f, float lit = .12f) { float r = g.f(); return roomSeed(g, r < blind ? 1 : r < blind + lit ? 2 : 0); }

// ---- a wall's own drawing frame: x to the right seen from outside, y into the building, z absolute ----
struct Wall {
    World& w; MeshBuilder& m; vec2 o; float yaw, cs, sn;
    Wall(World& w_, float x, float y, float yaw_) : w(w_), m(w_.st), o{x, y}, yaw(yaw_), cs(std::cos(yaw_)), sn(std::sin(yaw_)) {}
    vec3 at(float x, float y, float z) const { return {o.x + x * cs - y * sn, o.y + x * sn + y * cs, z}; }
    void on(Tint t = {}) { m.frame({o.x, o.y, 0}, yaw); m.tint = t; }
    void off() { m.tint = {}; m.frame({0, 0, 0}); }
    void box(float x0, float x1, float y0, float y1, float z0, float z1, Mat mt, Tint t = {}, int skip = 0) { on(t); m.box({x0, y0, z0}, {x1, y1, z1}, mt, skip); off(); }
    void quad(float x0, float x1, float z0, float z1, float y, Mat mt, Tint t = {}) { on(t); m.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, mt); off(); }
    void wall(float x0, float x1, float z0, float z1, const std::vector<Opening>& op, float rev, Mat mt, Tint t = {}, float y = 0, float eave = 0) { size_t v0 = m.v.size(); on(t); m.wall(x0, x1, z0, z1, op, rev, mt, y); off(); if (eave > 0) rain(v0, eave); }
    void course(size_t v0, float z0, float ch) { for (size_t i = v0; i < m.v.size(); i++) { m.v[i].ex[3] = uint8_t(ch * 100); m.v[i].ex[1] = uint8_t(255 * (z0 / ch - std::floor(z0 / ch))); } }        // ashlar joints
    void rain(size_t v0, float eave) { for (size_t i = v0; i < m.v.size(); i++) m.v[i].ex[0] = uint8_t(clampf((eave - m.v[i].p.z) * 127 / 8, 0, 255)); }        // distance below a ledge: soot runs
    // Schapiro's pale stone: smooth panels, their joints drawn one by one
    void clean(size_t v0) { for (size_t i = v0; i < m.v.size(); i++) m.v[i].ex[3] = 3; }
    void stone(float x0, float x1, float z0, float z1, const std::vector<Opening>& op = {}, float rev = 0, float y = 0, Tint t = PALE, float eave = 0) { size_t v0 = m.v.size(); wall(x0, x1, z0, z1, op, rev, ST, t, y, eave); clean(v0); }
    void slab(float x0, float x1, float y0, float y1, float z0, float z1, int skip = 0, Tint t = PALE) { size_t v0 = m.v.size(); box(x0, x1, y0, y1, z0, z1, ST, t, skip); clean(v0); }
    void hline(float x0, float x1, float z, float h, Tint t, float y = 0, const std::vector<Opening>& op = {}) { float a = x0; for (auto& o : op) if (z > o.z0 - h && z < o.z1 + h) { if (o.x - o.hw > a) quad(a, o.x - o.hw, z - h / 2, z + h / 2, y - .005f, M_SASH, t); a = std::max(a, o.x + o.hw); } if (x1 > a) quad(a, x1, z - h / 2, z + h / 2, y - .005f, M_SASH, t); }
    void vline(float x, float z0, float z1, float h, Tint t, float y = 0) { quad(x - h / 2, x + h / 2, z0, z1, y - .005f, M_SASH, t); }
    void win(const char* n, float xc, float y, float z0, float z1, float ww, Tint sash, float seed) { w.put(n, at(xc, y, (z0 + z1) / 2), yaw, ww / 2, (z1 - z0) / 2, sash, 1, seed); }
    void pane(float x0, float x1, float z0, float z1, float y, Tint t = {226, 236, 232}) { MeshBuilder& g = w.gl; g.frame({o.x, o.y, 0}, yaw); g.tint = t; g.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, M_GLASS); g.tint = {}; g.frame({0, 0, 0}); }
};
// a furnished interior behind clear glass: its surfaces carry the light of its own lamps (zero occlusion, see gbuffer.frag)
struct Room {
    Wall& f; MeshBuilder& m; std::vector<vec3> lamps; float gain = 1, amb = .05f, day = .035f;
    explicit Room(Wall& q) : f(q), m(q.m) {}
    void lit(size_t v0) { for (size_t i = v0; i < m.v.size(); i++) { auto& v = m.v[i]; vec3 n = unpackN(v.n); float e = amb; for (vec3 l : lamps) { vec3 d = l - v.p; float r2 = dot(d, d); if (r2 < 200) e += .75f * std::max(.10f, dot(d, n) / std::sqrt(r2 + .01f)) / (r2 + 1.8f); } v.ex[0] = uint8_t(255 * std::sqrt(clampf(1 - std::exp(-e * gain), 0, 1))); v.ex[1] = uint8_t(255 * std::sqrt(day)); v.ex[2] = 0; v.ex[3] = 0; } }
    void quad(vec3 a, vec3 b, vec3 c, vec3 d, Tint t, float cell = 2.f) { size_t v0 = m.v.size(); f.on(t); int nu = std::max(1, int(length(b - a) / cell + .5f)), nv = std::max(1, int(length(d - a) / cell + .5f)); auto P = [&](int i, int j) { float u = float(i) / nu, q = float(j) / nv; return mix(mix(a, b, u), mix(d, c, u), q); }; for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) m.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), M_SASH); f.off(); lit(v0); }
    void box(float x0, float x1, float y0, float y1, float z0, float z1, Tint t, int skip = 0) { size_t v0 = m.v.size(); f.box(x0, x1, y0, y1, z0, z1, M_SASH, t, skip); lit(v0); }
    void lamp(float x, float y, float z) { lamps.push_back(f.at(x, y, z)); }
    void tube(float x0, float x1, float y0, float y1, float z, Tint t = {214, 228, 255}) { size_t v0 = m.v.size(); f.box(x0, x1, y0, y1, z, z + .06f, M_SASH, t, 0); for (size_t i = v0; i < m.v.size(); i++) { m.v[i].ex[0] = 225; m.v[i].ex[1] = 0; m.v[i].ex[2] = 0; m.v[i].ex[3] = 255; } }
    void shell(float x0, float x1, float y0, float y1, float z0, float z1, Tint wt, Tint fl, Tint ce, bool front = false) {
        quad({x0, y1, z0}, {x1, y1, z0}, {x1, y1, z1}, {x0, y1, z1}, wt); quad({x0, y0, z0}, {x0, y1, z0}, {x0, y1, z1}, {x0, y0, z1}, wt); quad({x1, y1, z0}, {x1, y0, z0}, {x1, y0, z1}, {x1, y1, z1}, wt);
        quad({x0, y0, z0}, {x1, y0, z0}, {x1, y1, z0}, {x0, y1, z0}, fl); quad({x0, y1, z1}, {x1, y1, z1}, {x1, y0, z1}, {x0, y0, z1}, ce); if (front) quad({x1, y0, z0}, {x0, y0, z0}, {x0, y0, z1}, {x1, y0, z1}, wt); }
};
std::vector<vec2> rect(float x0, float y0, float x1, float y1) { return {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}; }
void roofAt(World& w, const std::vector<vec2>& p, float z, Mat m = M_ROOFTAR, Tint t = {}) { std::vector<vec3> q; for (auto& a : p) q.push_back({a.x, a.y, z}); w.st.frame({0, 0, 0}); w.st.tint = t; w.st.poly(q, m); w.st.tint = {}; }
void parapetAt(World& w, const std::vector<vec2>& p, float z0, float z1, float t, Mat m, Tint c) { w.st.frame({0, 0, 0}); w.st.tint = c; w.st.sweep(p, true, {{0, 0}, {0, z1 - z0}, {-t, z1 - z0}, {-t, 0}}, z0, m); w.st.tint = {}; }
void block(World& w, float x0, float x1, float y0, float y1, float z0, float z1, Mat m, Tint t = {}, int skip = 16) { boxW(w, {x0, y0, z0}, {x1, y1, z1}, m, t, skip); }

// ---- sashes: nine-slice prototypes, x and z are (anchor -1..1, offset); what is `inst` takes the colour given at placing ----
void bar(MeshBuilder& m, vec2 a, vec2 b, vec2 c, vec2 d, float y0, float y1, Mat mat, bool inst = true) {
    auto V = [&](vec2 x, vec2 z, float y, vec3 n) { uint32_t k = m.vert({x.y, y, z.y}, n, x.x, z.x, mat); m.v[k].ex[1] = inst ? 255 : 0; return k; };
    auto Q = [&](uint32_t p, uint32_t q, uint32_t r, uint32_t s) { m.i.insert(m.i.end(), {p, q, r, p, r, s}); };
    const vec3 F{0, -1, 0}, W{-1, 0, 0}, E{1, 0, 0}, U{0, 0, 1}, D{0, 0, -1}; { uint32_t p = V(a, c, y0, F), q = V(b, c, y0, F), r = V(b, d, y0, F), s = V(a, d, y0, F); Q(p, q, r, s); } if (y1 <= y0) return;
    { uint32_t p = V(a, c, y1, W), q = V(a, c, y0, W), r = V(a, d, y0, W), s = V(a, d, y1, W); Q(p, q, r, s); } { uint32_t p = V(b, c, y0, E), q = V(b, c, y1, E), r = V(b, d, y1, E), s = V(b, d, y0, E); Q(p, q, r, s); }
    { uint32_t p = V(a, d, y0, U), q = V(b, d, y0, U), r = V(b, d, y1, U), s = V(a, d, y1, U); Q(p, q, r, s); } { uint32_t p = V(a, c, y1, D), q = V(b, c, y1, D), r = V(b, c, y0, D), s = V(a, c, y0, D); Q(p, q, r, s); }
}
void sashes(World& w) {
    auto add = [&](const char* n, auto fn, float far = 700) { MeshBuilder m; auto fr = [&](float t, float y0, float y1, vec2 z0, vec2 z1) { bar(m, {-1, 0}, {-1, t}, z0, z1, y0, y1, M_SASH); bar(m, {1, -t}, {1, 0}, z0, z1, y0, y1, M_SASH); bar(m, {-1, t}, {1, -t}, z0, {z0.x, z0.y + t}, y0, y1, M_SASH); bar(m, {-1, t}, {1, -t}, {z1.x, z1.y - t}, z1, y0, y1, M_SASH); }; fn(m, fr); Proto p; p.name = n; p.radius = 2.f; p.dist[0] = far; p.collide = true; p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p)); };
    const vec2 B{-1, 0}, U{1, 0}; auto glass = [](MeshBuilder& m, vec2 a, vec2 b, vec2 c, vec2 d, float y) { bar(m, a, b, c, d, y, y, M_GLASS, false); };
    add("mu_one", [&](MeshBuilder& m, auto& fr) { fr(.05f, .0f, .08f, B, U); glass(m, {-1, .04f}, {1, -.04f}, {-1, .04f}, {1, -.04f}, .045f); });
    add("mu_two", [&](MeshBuilder& m, auto& fr) { fr(.05f, .0f, .08f, B, U); bar(m, {0, -.03f}, {0, .03f}, {-1, .05f}, {1, -.05f}, .01f, .08f, M_SASH); glass(m, {-1, .04f}, {1, -.04f}, {-1, .04f}, {1, -.04f}, .045f); });
    add("mu_four", [&](MeshBuilder& m, auto& fr) { fr(.05f, .0f, .08f, B, U); for (float a : {-.5f, 0.f, .5f}) bar(m, {a, -.03f}, {a, .03f}, {-1, .05f}, {1, -.05f}, .01f, .08f, M_SASH); glass(m, {-1, .04f}, {1, -.04f}, {-1, .04f}, {1, -.04f}, .045f); });
    // Mudd: double-hung between two stone jambs
    add("mu_dh", [&](MeshBuilder& m, auto& fr) { fr(.05f, .10f, .22f, B, U); bar(m, {-1, .05f}, {1, -.05f}, {0, -.03f}, {0, .035f}, .11f, .18f, M_SASH); bar(m, {-1, .05f}, {-1, .10f}, {0, 0}, {1, -.05f}, .12f, .17f, M_SASH); bar(m, {1, -.10f}, {1, -.05f}, {0, 0}, {1, -.05f}, .12f, .17f, M_SASH); glass(m, {-1, .05f}, {1, -.05f}, {0, 0}, {1, -.05f}, .14f); glass(m, {-1, .05f}, {1, -.05f}, {-1, .05f}, {0, 0}, .19f);
        m.tint = TRIM; bar(m, {-1, -.17f}, {-1, 0}, {-1, -.10f}, {1, .02f}, -.02f, .10f, M_LIMESTONE, false); bar(m, {1, 0}, {1, .17f}, {-1, -.10f}, {1, .02f}, -.02f, .10f, M_LIMESTONE, false); m.tint = {150, 146, 142}; bar(m, {-1, 0}, {1, 0}, {-1, -.10f}, {-1, .01f}, -.03f, .12f, M_LIMESTONE, false); m.tint = {}; });
    add("mu_quad", [&](MeshBuilder& m, auto& fr) { fr(.065f, -.03f, .08f, B, U); bar(m, {0, -.028f}, {0, .028f}, {-1, .06f}, {1, -.06f}, -.01f, .06f, M_SASH); bar(m, {-1, .06f}, {1, -.06f}, {0, -.028f}, {0, .028f}, -.01f, .06f, M_SASH); glass(m, {-1, .05f}, {1, -.05f}, {-1, .05f}, {1, -.05f}, .03f); });
    // the street front's pair of lights under a transom, pale frame
    add("mu_tee", [&](MeshBuilder& m, auto& fr) { fr(.06f, .0f, .10f, B, U); bar(m, {0, -.06f}, {0, .06f}, {-1, .06f}, {1, -.06f}, -.01f, .10f, M_SASH); bar(m, {-1, .06f}, {1, -.06f}, {.48f, -.04f}, {.48f, .04f}, .0f, .10f, M_SASH); glass(m, {-1, .05f}, {1, -.05f}, {-1, .05f}, {1, -.05f}, .06f); });
    // tall light with a transom at three quarters, dark metal
    add("mu_tall", [&](MeshBuilder& m, auto& fr) { fr(.06f, .0f, .10f, B, U); bar(m, {-1, .06f}, {1, -.06f}, {.44f, -.035f}, {.44f, .035f}, .01f, .1f, M_SASH); glass(m, {-1, .05f}, {1, -.05f}, {-1, .05f}, {1, -.05f}, .06f); });
    // pair of glazed doors under a transom light
    add("mu_door", [&](MeshBuilder& m, auto& fr) { fr(.06f, .0f, .12f, B, U); bar(m, {-1, .06f}, {1, -.06f}, {-1, 2.15f}, {-1, 2.25f}, .0f, .12f, M_SASH); bar(m, {0, -.10f}, {0, .10f}, {-1, 0}, {-1, 2.15f}, .02f, .08f, M_SASH); for (float a : {-1.f, 1.f}) { bar(m, a < 0 ? vec2{-1, .06f} : vec2{1, -.16f}, a < 0 ? vec2{-1, .16f} : vec2{1, -.06f}, {-1, 0}, {-1, 2.15f}, .02f, .08f, M_SASH); } bar(m, {-1, .1f}, {1, -.1f}, {-1, 0}, {-1, .24f}, .02f, .08f, M_SASH); m.tint = {170, 172, 172}; bar(m, {-.9f, 0}, {-.12f, 0}, {-1, 1.02f}, {-1, 1.08f}, -.05f, -.01f, M_SASH, false); bar(m, {.12f, 0}, {.9f, 0}, {-1, 1.02f}, {-1, 1.08f}, -.05f, -.01f, M_SASH, false); m.tint = {}; glass(m, {-1, .05f}, {1, -.05f}, {-1, .05f}, {1, -.05f}, .06f); });
}
// ==== Seeley W. Mudd ==================================================================================================
// brown brick, single sashes between stone jambs, over a pale base; bowed glass pavilion at the plaza corner, workshop front beside it
const float MX0 = 37.05f, MX1 = 112.28f, MY0 = 173.42f, MY1 = 195.38f, MZB = 50.7f, MZT = 86.72f, MC = 74.67f, MP = 3.357f, MZS[9] = {51.45f, 55.15f, 58.85f, 62.5f, 66.2f, 69.95f, 73.6f, 77.3f, 81.0f};
float mx(int k) { return MC + MP * (k - 10.5f); }
// ==== Computer Science ================================================================================================
// two storeys let into the block behind Schermerhorn: a planted court four steps of terrace deep, a pale stone storey on a granite wall along the avenue
void compsci(World& w) {
    hero(w, 1084475)->hero = true; MeshBuilder& m = w.st; Rng g(4475); const float xe = 117.62f, zr = 53.4f, zt = 50.02f, zc = 46.24f; const Mat L = M_LIMESTONE, GRN = M_GRANITE; const Tint LT{232, 228, 220}, GT{250, 238, 234}, BZ{56, 60, 60}, BD{104, 100, 96};
    // Amsterdam Avenue: blank granite up to the campus level, one stringcourse, then a range of nine windows between lower ends
    { const float y0 = 132.9f, y1 = 173.0f; Wall e(w, 118.02f, y0, HP); size_t v0 = m.v.size(); e.wall(0, y1 - y0, 31.5f, zc - .16f, {}, 0, GRN, GT, 0, zc); e.course(v0, 33.0f, .62f); e.box(0, y1 - y0, -.10f, .1f, 31.5f, 36.6f, GRN, {206, 198, 196}, 8); e.box(0, y1 - y0, -.09f, .1f, 43.28f, 43.5f, GRN, GT, 8); e.box(-.05f, y1 - y0, -.16f, .5f, zc - .16f, zc, GRN, GT, 8);
      Wall f(w, xe, 134.9f, HP); const float LF = 170.8f - 134.9f, a = 137.8f - 134.9f, c = 167.6f - 134.9f, p = (c - a) / 9; std::vector<Opening> q; for (int k = 0; k < 9; k++) q.push_back({a + p * (k + .5f), 47.2f, 50.5f, .95f}); v0 = m.v.size(); f.wall(0, LF, zc, 53.75f, q, .34f, L, LT, 0, 54.7f); f.course(v0, zc, .60f); for (auto& o : q) { f.win("mu_four", o.x, .24f, 47.2f, 49.55f, 1.9f, BZ, anySeed(g, .35f, .3f)); f.win("mu_two", o.x, .24f, 49.55f, 50.5f, 1.9f, BZ, anySeed(g, .3f, .3f)); } f.box(0, LF, -.09f, .1f, 47.02f, 47.2f, L, LT, 8); f.box(0, LF, -.11f, .1f, 50.66f, 50.86f, L, LT, 8); v0 = m.v.size(); f.wall(a, c, 53.75f, 54.85f, {}, 0, L, LT, 0, 54.85f); f.course(v0, zc, .60f); f.box(a - .08f, c + .08f, -.12f, .34f, 54.72f, 54.88f, L, LT, 0); f.box(-.1f, a, -.12f, .34f, 53.72f, 53.9f, L, LT, 0); f.box(c, LF + .1f, -.12f, .34f, 53.72f, 53.9f, L, LT, 0); f.box(a, c, .02f, .33f, 53.3f, 54.72f, L, LT, 4); f.box(0, LF, .02f, .33f, 53.3f, 53.73f, L, LT, 4);
      for (int k = 0; k < 2; k++) { Wall n(w, k ? 118.0f : 112.0f, k ? 173.0f : 132.9f, k ? PI : 0); (void)n; } block(w, 112.0f, 117.9f, 170.8f, 173.0f, zc, zt, L, LT, 16); block(w, 111.9f, 118.0f, 172.75f, 173.1f, zt - .05f, 50.85f, L, LT, 0); block(w, 117.65f, 118.0f, 170.8f, 173.1f, zt - .05f, 50.85f, L, LT, 0); }
    // the body and its roof; the court side steps back in saw teeth where the two arms meet
    { const std::vector<vec2> o{{98.4f, 134.9f}, {xe, 134.9f}, {xe, 170.8f}, {103.7f, 170.8f}, {103.7f, 153.3f}, {102.3f, 153.3f}, {102.3f, 152.0f}, {100.9f, 152.0f}, {100.9f, 150.7f}, {99.6f, 150.7f}, {99.6f, 147.6f}, {98.4f, 147.6f}}; roofAt(w, o, zr, M_CONCRETE, {214, 206, 192}); const int n = int(o.size()); for (int k = 0; k < n; k++) { if (k == 1) continue; vec2 a = o[k], b = o[(k + 1) % n], d = b - a; const float len = length(d); Wall f(w, a.x, a.y, std::atan2(d.y, d.x)); const bool west = k == 3 || k == 11, south = k == 0; const float zb = south || k == 11 ? 35.6f : zt - .06f; std::vector<Opening> q; if (west) { const int c = int(len / 2.9f); for (int i = 0; i < c; i++) q.push_back({len * (i + .5f) / c, zt + .75f, zr - .75f, .95f}); }
          f.wall(0, len, zb, zr - .4f, q, .28f, west || south ? BK : L, west || south ? BRICK : LT, 0, zr); for (auto& p : q) { f.win("mu_four", p.x, .2f, p.z0, p.z1, 1.9f, BZ, anySeed(g, .3f, .3f)); f.box(p.x - 1.05f, p.x + 1.05f, -.05f, .1f, p.z0 - .14f, p.z0, L, LT, 8); f.box(p.x - 1.05f, p.x + 1.05f, -.03f, .1f, p.z1, p.z1 + .24f, L, LT, 8); } f.box(0, len, -.05f, .30f, zr - .42f, zr + (k >= 4 && k <= 9 ? 1.2f : .5f), L, LT, 0); f.box(-.06f, len + .06f, -.13f, .36f, zr + (k >= 4 && k <= 9 ? 1.2f : .5f), zr + (k >= 4 && k <= 9 ? 1.34f : .64f), L, LT, 0); if (zb < 40) { f.box(0, len, -.08f, .1f, zb, 46.2f, GRN, GT, 8); f.box(0, len, -.12f, .1f, 46.0f, 46.24f, L, LT, 8); } }
      block(w, 107.9f, 112.0f, 170.7f, MY0 + .1f, zc, 53.75f, L, LT, 16); block(w, 105.3f, 110.3f, 132.8f, 135.0f, 35.6f, 50.5f, BK, BRICK, 16); block(w, 105.2f, 110.4f, 132.7f, 135.0f, 50.3f, 50.55f, L, LT, 16); for (float x : {99.5f, 110.3f}) { block(w, x, x + 5.8f, 133.0f, 135.0f, 35.6f, 47.0f, GRN, GT, 16); block(w, x, x + 5.8f, 132.9f, 135.0f, 46.85f, 47.08f, L, LT, 16); }
      for (vec2 q : {vec2{108.6f, 151.2f}, vec2{109.0f, 145.4f}}) { block(w, q.x - 1.3f, q.x + 1.3f, q.y - 1.0f, q.y + 1.0f, zr + .3f, zr + 1.7f, M_ALU, {200, 202, 202}, 0); m.frame({0, 0, 0}); m.tint = {60, 62, 64}; m.cyl({q.x, q.y, zr + 1.7f}, {q.x, q.y, zr + 1.95f}, .6f, .6f, 16, M_SASH); m.tint = {190, 192, 192}; m.tube({{q.x + 1.3f, q.y, zr + .7f}, {q.x + 3.4f, q.y, zr + .5f}, {q.x + 3.4f, q.y - 3, zr + .3f}}, .18f, 8, M_ALU); m.tint = {}; } }
    // terrace round the planted court, its fronts glazed between brick piers
    { const Tint PV{196, 186, 172}; roofAt(w, {{77.5f, 146.2f}, {98.4f, 146.2f}, {98.4f, 147.6f}, {99.6f, 147.6f}, {99.6f, 150.7f}, {100.9f, 150.7f}, {100.9f, 152.0f}, {102.3f, 152.0f}, {102.3f, 153.3f}, {103.7f, 153.3f}, {103.7f, 156.0f}, {77.5f, 156.0f}}, zt, M_CONCRETE, PV); roofAt(w, rect(77.5f, 156.0f, 82.0f, MY0 + .05f), zt, M_CONCRETE, PV); roofAt(w, rect(98.3f, 156.0f, 103.7f, MY0 + .05f), zt, M_CONCRETE, PV); roofAt(w, rect(82.0f, 172.25f, 98.3f, MY0 + .05f), zt, M_CONCRETE, PV); roofAt(w, rect(103.7f, 170.8f, 107.9f, MY0 + .05f), zt, M_CONCRETE, PV);
      auto front = [&](float x, float y, float yaw, float len, int n) { Wall f(w, x, y, yaw); std::vector<Opening> q; const float p = len / n; for (int k = 0; k < n; k++) q.push_back({p * (k + .5f), zc + .45f, zt - .75f, p / 2 - .42f}); f.wall(0, len, zc - .3f, zt, q, .3f, BK, BRICK, 0, zt); for (auto& o : q) { f.win("mu_four", o.x, .22f, o.z0, o.z1, o.hw * 2, BZ, anySeed(g, .2f, .45f)); f.box(o.x - o.hw - .08f, o.x + o.hw + .08f, -.05f, .1f, o.z0 - .16f, o.z0, L, LT, 8); } f.box(0, len, -.05f, .1f, zt - .62f, zt - .3f, L, LT, 8); f.box(0, len, -.06f, .24f, zt - .3f, zt + .86f, L, LT, 0); f.box(-.03f, len + .03f, -.10f, .28f, zt + .80f, zt + .92f, L, LT, 0); };
      front(82.0f, 172.3f, -HP, 16.3f, 5); front(98.3f, 156.0f, HP, 16.3f, 5); front(82.0f, 172.25f, 0, 16.3f, 5); front(85.5f, 156.0f, PI, 3.5f, 1); front(98.3f, 156.0f, PI, 2.8f, 1);
      const vec2 C{90.5f, 145.7f}; const float R = 11.45f; m.frame({0, 0, 0}); const int N = 14; const float t0 = std::acos(-5.0f / R), t1 = std::acos(5.0f / R); std::vector<vec3> top; for (int k = 0; k < N; k++) { const float p = t1 + (t0 - t1) * k / N, q = t1 + (t0 - t1) * (k + 1) / N; auto V = [&](float a, float r, float z) { return vec3{C.x + r * std::cos(a), C.y + r * std::sin(a), z}; }; m.tint = BRICK; m.quad(V(p, R, zc - .3f), V(q, R, zc - .3f), V(q, R, 49.3f), V(p, R, 49.3f), BK); m.tint = LT; m.quad(V(p, R + .05f, 49.3f), V(q, R + .05f, 49.3f), V(q, R + .05f, 51.4f), V(p, R + .05f, 51.4f), L); m.quad(V(p, R + .05f, 51.4f), V(q, R + .05f, 51.4f), V(q, R - .45f, 51.4f), V(p, R - .45f, 51.4f), L); m.quad(V(q, R - .45f, zt), V(p, R - .45f, zt), V(p, R - .45f, 51.4f), V(q, R - .45f, 51.4f), L); m.tint = PV; m.quad(V(p, R - .4f, zt + .005f), V(q, R - .4f, zt + .005f), {V(q, R, 0).x, 155.9f, zt + .005f}, {V(p, R, 0).x, 155.9f, zt + .005f}, M_CONCRETE); m.tint = {}; } (void)top;
      { Wall f(w, 77.5f, 146.2f, 0); f.wall(0, 20.9f, 35.6f, zt, {}, 0, BK, BRICK, 0, zt); f.box(0, 20.9f, -.10f, .30f, zt - .32f, zt + .55f, L, {214, 190, 178}, 0); f.box(0, 20.9f, -.14f, .34f, zt + .5f, zt + .62f, L, LT, 0); } { Wall f(w, 77.5f, MY0, -HP); f.wall(0, MY0 - 146.2f, zc - .3f, zt, {}, 0, BK, BRICK, 0, zt); f.box(0, MY0 - 146.2f, -.06f, .30f, zt - .3f, zt + .95f, BK, BRICK, 0); f.box(0, MY0 - 146.2f, -.12f, .36f, zt + .95f, zt + 1.08f, L, LT, 0); } }
    (void)BD;
}
void build(World& w) { sashes(w); compsci(w); }
}
// the strip of terrace between Mudd and Amsterdam Avenue: the survey's paving stops at the building line and left a hole there
void muddGround(World& w) {
    auto& v = w.ground["panel"]; const float z = 46.2f; for (int k = 0; k < 7; k++) { const float a = mixf(173.2f, 195.3f, k / 7.f), b = mixf(173.2f, 195.3f, (k + 1) / 7.f); v.push_back({{112.2f, a, z}, {118.0f, a, z}, {118.0f, b, z}}); v.push_back({{112.2f, a, z}, {118.0f, b, z}, {112.2f, b, z}}); }
    auto& q = w.ground["pinkgranite"]; for (int k = 0; k < 22; k++) { const float a = 30.6f + 3.98f * k, b = a + 3.98f; q.push_back({{a, 198.38f, z}, {b, 198.38f, z}, {b, 198.64f, z}}); q.push_back({{a, 198.38f, z}, {b, 198.64f, z}, {a, 198.64f, z}}); }       // and stopped short of the parapet
}
static Own reg({1084475}, build);
