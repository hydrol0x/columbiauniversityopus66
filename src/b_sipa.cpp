// International Affairs Building (School of International and Public Affairs; Harrison & Abramovitz, 1970), BIN 1059497.
// Measured in the films with cameras solved on this building (tour 1110, 1112; walk with children 1942; October 2023 946; drone 278, 282), in the city's lidar and in its survey:
// nine office storeys of 3.69 m between ledges, two wings of ten windows, a middle of twelve between two shafts, end walls of four windows and a slit at each corner; an open
// ground storey behind troughs of concrete; the podium towards Amsterdam Avenue (tour 960 to 966). In no film: the north front (drawn like the wings), the podium on 118th Street.
#include "walllamp.h"
#include "campus.h"
#include "masonry.h"
#include "railkit.h"
#include "lettering.h"
#include "wallfit.h"
#include "metaldoor.h"
void plantRow(World& w, const char* species, vec2 a, vec2 b, float wd, float h, Tint t = {}, float z = -1e9f);      // area_shrubs.cpp
namespace {
const float D = 48.4f, ZG = 50.0f, ZP = 49.6f;                                    // Revson Plaza; ground storey and its terraces; landing before the doors
const float SILL = 55.6f, DZ = 3.69f, BAND = .93f, SHELF = 54.70f, BEAM = 52.65f; // joint under the first windows, storey, height of the spandrels, foot of the first aprons, underside of the deep beam
const float COPE = 91.05f, ENDS = 89.92f, ROOF = 89.98f, SHAFT = 94.05f, PENT = 97.45f;
const float XW = 160.45f, XE = 218.95f, YS = 27.35f, YC = 22.85f, YN = 45.35f, YT = 21.32f;     // outer faces: ledges of the end walls; mullions of the wings, the middle, the north; the shafts
const float HF = .155f, HB = .255f, DP = .58f, SP = .08f, PNL = .27f;             // mullion: half its width in front and at the glass, depth of the glass, of the spandrels, of the panels at the corners
const Mat PC = M_PRECAST, SA = M_SASH;
const Tint CON{255, 244, 252}, BZ{74, 62, 54}, WOOD{50, 43, 40}, DARKJ{146, 140, 128}, BLIND{214, 212, 204}, TAN{255, 240, 248}, TERR{206, 200, 190};
Building* take(World& w, int bin) { Building* b = w.byBin(bin); if (b) b->hero = true; else fprintf(stderr, "sipa: missing BIN %d\n", bin); return b; }
float roomSeed(Rng& g, int kind) {      // seed whose window shows: 0 nothing special, 1 a blind, 2 lamps on (the hashes of shadeGlass in facade.glsl)
    auto h = [](float p) { auto fr = [](float x) { return x - std::floor(x); }; p = fr(p * .1031f); p *= p + 33.33f; p *= p + p; return fr(p); };
    for (int k = 0; k < 400; k++) { float s = g.f(), e = s * 911 + 1, b = h(e * 2.17f), l = h(e * 1.93f); if (kind == 1 ? b < .55f && l < .55f : kind == 2 ? b >= .55f && l > .93f : b >= .56f && l < .55f) return s; } return g.f();
}
// ---- windows: nine-slice prototypes; x and z are (anchor -1..1, offset) ----
bool gFar = false;
void bar(MeshBuilder& m, vec2 a, vec2 b, vec2 c, vec2 d, float y0, float y1, Mat mat, bool inst = true, int skip = 0, int coat = 0) {      // skip 1 left, 2 right, 4 top, 8 bottom
    auto V = [&](vec2 x, vec2 z, float y, vec3 n) { uint32_t k = m.vert({x.y, y, z.y}, n, x.x, z.x, mat); m.v[k].ex[1] = inst ? 255 : 0; m.v[k].ex[3] = uint8_t(coat); return k; };
    auto Q = [&](uint32_t p, uint32_t q, uint32_t r, uint32_t s) { m.i.insert(m.i.end(), {p, q, r, p, r, s}); };
    const vec3 F{0, -1, 0}, W{-1, 0, 0}, E{1, 0, 0}, T{0, 0, 1}, B{0, 0, -1}; Q(V(a, c, y0, F), V(b, c, y0, F), V(b, d, y0, F), V(a, d, y0, F)); if (y1 <= y0 || gFar) return;
    if (!(skip & 1)) Q(V(a, c, y1, W), V(a, c, y0, W), V(a, d, y0, W), V(a, d, y1, W)); if (!(skip & 2)) Q(V(b, c, y0, E), V(b, c, y1, E), V(b, d, y1, E), V(b, d, y0, E));
    if (!(skip & 4)) Q(V(a, d, y0, T), V(b, d, y0, T), V(b, d, y1, T), V(a, d, y1, T)); if (!(skip & 8)) Q(V(a, c, y1, B), V(b, c, y1, B), V(b, c, y0, B), V(a, c, y0, B));
}
vec2 in(vec2 a, float d) { return {a.x, a.y + d}; }
const vec2 L_{-1, 0}, R_{1, 0};
void frame(MeshBuilder& m, vec2 a, vec2 b, vec2 c, vec2 d, float f, float y0, float y1) {
    bar(m, a, in(a, f), c, d, y0, y1, SA, true, 1); bar(m, in(b, -f), b, c, d, y0, y1, SA, true, 2); bar(m, in(a, f), in(b, -f), c, in(c, f), y0, y1, SA, true, 11); bar(m, in(a, f), in(b, -f), in(d, -f), d, y0, y1, SA, true, 7);
}
void windows(World& w) {
    auto add = [&](const char* n, float near, float far, auto fn) { Proto p; p.name = n; p.radius = 2.6f; p.nlod = 2; p.dist[0] = near; p.dist[1] = far; p.collide = true; for (int l = 0; l < 2; l++) { gFar = l == 1; MeshBuilder m; fn(m); p.lod[l].v = m.v; p.lod[l].i = m.i; } gFar = false; w.addProto(std::move(p)); };
    auto glass = [](MeshBuilder& m, vec2 a, vec2 b, vec2 c, vec2 d, float y, int coat = 0) { bar(m, a, b, c, d, y, y, M_GLASS, false, 0, coat); };
    // office window: brown aluminium, a solid panel at its foot (946: .24 high), one large fixed light in a second, thinner frame
    add("si_win", 70, 1500, [&](MeshBuilder& m) { const vec2 B{-1, 0}, T{1, 0}; frame(m, L_, R_, B, T, .045f, 0, .10f); bar(m, in(L_, .045f), in(R_, -.045f), in(B, .045f), in(B, .235f), .045f, .045f, SA); bar(m, in(L_, .045f), in(R_, -.045f), in(B, .235f), in(B, .27f), .004f, .09f, SA, true, 3);
        if (!gFar) frame(m, in(L_, .045f), in(R_, -.045f), in(B, .27f), in(T, -.045f), .025f, .03f, .07f); glass(m, in(L_, .045f), in(R_, -.045f), in(B, .27f), in(T, -.045f), .055f); });
    // tall light of the ground storey; the second has its roller blind a quarter down
    for (int k = 0; k < 2; k++) add(k ? "si_tallb" : "si_tall", 70, 900, [&](MeshBuilder& m) { const vec2 B{-1, 0}, T{1, 0}, h{.50f, 0}; frame(m, L_, R_, B, T, .035f, 0, .12f); if (k) { glass(m, in(L_, .035f), in(R_, -.035f), in(B, .035f), h, .05f); m.tint = BLIND; glass(m, in(L_, .035f), in(R_, -.035f), h, in(T, -.035f), .05f, 12); m.tint = {}; } else glass(m, in(L_, .035f), in(R_, -.035f), in(B, .035f), in(T, -.035f), .05f); });
    // glazed double doors, 2.25 high under a transom light, with long pulls
    add("si_door", 70, 900, [&](MeshBuilder& m) { const vec2 B{-1, 0}, T{1, 0}; bar(m, L_, in(L_, .06f), B, T, 0, .14f, SA, true, 1); bar(m, in(R_, -.06f), R_, B, T, 0, .14f, SA, true, 2); bar(m, in(L_, .06f), in(R_, -.06f), in(T, -.06f), T, 0, .14f, SA, true, 7); bar(m, in(L_, .06f), in(R_, -.06f), {-1, 2.24f}, {-1, 2.34f}, -.006f, .14f, SA, true, 3);
        for (int e = 0; e < 2; e++) { const vec2 a = e ? vec2{0, .004f} : in(L_, .064f), c = e ? in(R_, -.064f) : vec2{0, -.004f}; bar(m, a, in(a, .08f), {-1, .012f}, {-1, 2.23f}, .03f, .08f, SA, true, 12); bar(m, in(c, -.08f), c, {-1, .012f}, {-1, 2.23f}, .03f, .08f, SA, true, 12); bar(m, in(a, .08f), in(c, -.08f), {-1, 2.14f}, {-1, 2.23f}, .03f, .08f, SA, true, 7); bar(m, in(a, .08f), in(c, -.08f), {-1, .012f}, {-1, .24f}, .03f, .08f, SA, true, 11);
            glass(m, in(a, .08f), in(c, -.08f), {-1, .24f}, {-1, 2.14f}, .055f); m.tint = {190, 184, 172}; const vec2 h = e ? in(a, .045f) : in(c, -.045f); bar(m, in(h, -.012f), in(h, .012f), {-1, .85f}, {-1, 1.45f}, -.04f, -.015f, SA, false); m.tint = {}; }
        glass(m, in(L_, .06f), in(R_, -.06f), {-1, 2.34f}, in(T, -.06f), .055f); });
}
// ---- a wall's own drawing frame: x to the right seen from outside, y into the building, z absolute ----
struct Wall {
    World& w; float ox, oy, yaw; MeshBuilder& m;
    Wall(World& W, float x, float y, float a) : w(W), ox(x), oy(y), yaw(a), m(W.st) {}
    void on(Tint t = CON) { m.frame({ox, oy, 0}, yaw); m.tint = t; }
    void off() { m.tint = {}; m.frame({0, 0, 0}); }
    vec3 at(float u, float v, float z) const { float c = std::cos(yaw), s = std::sin(yaw); return {ox + u * c - v * s, oy + u * s + v * c, z}; }
    void face(float a, float b, float z0, float z1, float y, Mat t = PC) { m.quad({a, y, z0}, {b, y, z0}, {b, y, z1}, {a, y, z1}, t); }
    void wet(float a, float b, float z0, float z1, float y, float top) { size_t v0 = m.v.size(); face(a, b, z0, z1, y); mas::rain(m, v0, top); }      // streaks hanging from a lip at `top`
    void left(float x0, float y0, float x1, float y1, float z0, float z1, Mat t = PC) { m.quad({x0, y0, z0}, {x1, y1, z0}, {x1, y1, z1}, {x0, y0, z1}, t); }      // upright strip from (x0,y0) to (x1,y1), seen from the right of that line
    void up(float a0, float b0, float y0, float a1, float b1, float y1, float z, Mat t = PC) { m.quad({a0, y0, z}, {b0, y0, z}, {b1, y1, z}, {a1, y1, z}, t); }
    void down(float a0, float b0, float y0, float a1, float b1, float y1, float z, Mat t = PC) { m.quad({a1, y1, z}, {b1, y1, z}, {b0, y0, z}, {a0, y0, z}, t); }
    void put(const char* n, float a, float b, float y, float z0, float z1, Tint t, float seed) { w.put(n, at((a + b) / 2, y, (z0 + z1) / 2), yaw, (b - a) / 2, (z1 - z0) / 2, t, 1, seed); }
    // a run of dirt below an edge: dark at its head, gone at its foot and at both sides (946: under every mullion, black where the ledges end)
    void run(float x, float hw, float zt, float len, float y, vec3 dirt, float wet, float y1 = 1e9f) {
        const Tint t = m.tint; const float X[5] = {-1, -.38f, .05f, .5f, 1}, K[5] = {0, .72f, 1, .6f, 0}, Z[4] = {0, .22f, .58f, 1}, Q[4] = {1, .74f, .30f, 0}; if (y1 > 1e8f) y1 = y; auto C = [&](int i, int j) { const float k = K[i] * Q[j]; return vec3{t.r * mixf(1, dirt.x, k), t.g * mixf(1, dirt.y, k), t.b * mixf(1, dirt.z, k)}; };
        for (int j = 0; j < 3; j++) for (int i = 0; i < 4; i++) { const size_t v0 = m.v.size(); const float ya = mixf(y, y1, Z[j]) - .0025f, yb = mixf(y, y1, Z[j + 1]) - .0025f; m.quad({x + hw * X[i], yb, zt - len * Z[j + 1]}, {x + hw * X[i + 1], yb, zt - len * Z[j + 1]}, {x + hw * X[i + 1], ya, zt - len * Z[j]}, {x + hw * X[i], ya, zt - len * Z[j]}, PC); const vec3 c[4] = {C(i, j + 1), C(i + 1, j + 1), C(i + 1, j), C(i, j)}; for (size_t q = 0; q < 4; q++) { auto& v = m.v[v0 + q]; v.c[0] = uint8_t(c[q].x); v.c[1] = uint8_t(c[q].y); v.c[2] = uint8_t(c[q].z); } if (wet > 0) mas::rain(m, v0, wet); }
    }
    void hj(float a, float b, float z, float y) { Tint t = m.tint; m.tint = DARKJ; face(a, b, z - .007f, z + .007f, y - .004f, PC); m.tint = t; }      // open joints
    void vj(float x, float z0, float z1, float y) { Tint t = m.tint; m.tint = DARKJ; face(x - .007f, x + .007f, z0, z1, y - .004f, PC); m.tint = t; }
};
struct Edge { float x, s; float at(float y) const { return x + s * y; } };          // side of a bay: x at depth y
const float SL = (HB - HF) / DP;
// one bay of windows from the shelf to the coping; loggia: the top storey is open. l, r: its sides
void bay(Wall& f, Rng& g, Edge l, Edge r, bool sideL, bool sideR, bool apron, bool loggia, float jx) {
    MeshBuilder& m = f.m; const float xl = l.at(SP), xr = r.at(SP), gl = l.at(DP), gr = r.at(DP);
    if (apron) {        // the first apron leans in towards its foot; under the lip hang a hundred storms' worth of dirt
        const float ya = .36f, zl = SHELF + .055f; m.tint = mas::vary(CON, uint32_t(g.i(1 << 20)), .035f); size_t v0 = m.v.size(); m.quad({l.at(ya), ya, zl}, {r.at(ya), ya, zl}, {xr, SP, SILL}, {xl, SP, SILL}, PC); mas::rain(m, v0, SILL + 2.5f); for (int e = 0; e < 3; e++) { const float hw = g.range(.14f, .30f), u = e == 0 ? xl + hw + .05f : e == 1 ? xr - hw - .05f : mixf(xl, xr, g.range(.3f, .7f)); if (e < 2 || g.i(2)) f.run(u, hw, SILL - .01f, g.range(.6f, .97f) * (SILL - zl), SP, vec3{.62f, .59f, .57f} * g.range(.85f, 1.35f), SILL + 2.5f, mixf(SP, ya, .8f)); } f.face(l.at(ya), r.at(ya), SHELF, zl, ya); m.tint = CON; f.up(l.at(0), r.at(0), 0, l.at(ya), r.at(ya), ya, SHELF);
        if (sideL) m.poly({{l.at(ya), ya, SHELF}, {l.at(0), 0, SHELF}, {l.at(0), 0, SILL}, {l.at(SP), SP, SILL}}, PC); if (sideR) m.poly({{r.at(0), 0, SHELF}, {r.at(ya), ya, SHELF}, {r.at(SP), SP, SILL}, {r.at(0), 0, SILL}}, PC);
        if (jx > 0) { Tint t = m.tint; m.tint = DARKJ; m.quad({jx - .006f, ya - .004f, zl}, {jx + .006f, ya - .004f, zl}, {jx + .006f, SP - .004f, SILL}, {jx - .006f, SP - .004f, SILL}, PC); m.tint = t; }
    }
    for (int k = 0; k < 9; k++) {
        const float zs = SILL + k * DZ, zt = zs + DZ, zh = zt - BAND, zc = k == 8 ? COPE : zt; m.tint = CON; const bool open = loggia && k == 8; const float dp = open ? 2.4f : DP;
        if (sideL) { f.left(l.at(0), 0, gl, DP, zs, zh); f.left(l.at(0), 0, xl, SP, zh, zc); } if (sideR) { f.left(gr, DP, r.at(0), 0, zs, zh); f.left(xr, SP, r.at(0), 0, zh, zc); }
        f.up(xl, xr, SP, gl, gr, DP, zs); f.down(xl, xr, SP, gl, gr, DP, zh);
        m.tint = mas::vary(CON, uint32_t(g.i(1 << 20)), .035f); f.wet(xl, xr, zh, zc, SP, zc + (k == 8 ? .3f : 1.1f)); if (k < 8) for (int e = 0; e < 2; e++) if (g.i(100) < (k < 3 ? 62 : 40)) { const float hw = g.range(.07f, .22f); const bool rust = g.i(100) < 9; f.run(e ? xr - hw - .01f : xl + hw + .01f, hw, zc, g.range(.25f, .88f), SP, rust ? vec3{.86f, .66f, .46f} : vec3{.72f, .70f, .67f} * g.range(.90f, 1.25f), zc + 1.1f); } m.tint = CON;
        if (k == 8) f.hj(xl, xr, zt, SP); else if (g.i(100) < 36) f.vj(xl + (xr - xl) * (.38f + .1f * g.f()), zh, zc, SP);
        if (open) { m.tint = CON; f.face(xl - .3f, xr + .3f, zs, zh, dp); f.up(gl, gr, DP, gl, gr, dp, zs + .01f); f.down(gl, gr, DP, gl, gr, dp, zh); m.tint = {60, 56, 52}; for (float z : {zs + .55f, zs + 1.05f}) m.box({gl - .02f, .30f, z}, {gr + .02f, .34f, z + .05f}, SA, 1 | 2); m.tint = CON; continue; }
        const int q = g.i(100); f.put("si_win", gl, gr, DP - .10f, zs, zh, BZ, roomSeed(g, q < 46 ? 1 : q < 58 ? 2 : 0));
    }
}
void mullion(Wall& f, float c, float from) {      // the narrow front of a mullion, jointed at every sill
    f.m.tint = CON; f.face(c - HF, c + HF, from, SILL, 0); for (int k = 0; k < 9; k++) { const float z = SILL + k * DZ, t = k == 8 ? COPE : z + DZ; f.face(c - HF, c + HF, z, t, 0); f.hj(c - HF, c + HF, z, 0); } f.hj(c - HF, c + HF, SILL + 9 * DZ, 0);
}
// deep beam under the first aprons, in panels with open joints either side of every pier's half-way line
void beam(Wall& f, const std::vector<float>& c, float x0, float x1, const std::vector<float>& jt, float from, float to) {
    std::vector<float> e{x0}; for (float x : c) { e.push_back(x - HF); e.push_back(x + HF); } e.push_back(x1); f.m.tint = CON;
    for (size_t k = 0; k + 1 < e.size(); k++) { const float a = e[k], b = e[k + 1]; if (b - a < .01f) continue; f.m.tint = (k & 1) || a < from || b > to ? Tint{uint8_t(std::min(255, CON.r + 6)), uint8_t(std::min(255, CON.g + 6)), uint8_t(std::min(255, CON.b + 6))} : CON; f.wet(a, b, BEAM, SHELF, 0, SHELF + .8f); }
    Rng g(uint64_t(x1 * 100) + c.size()); for (size_t k = 0; k + 1 < e.size(); k++) {      // dirt washed off the shelf: a thin dark lip, a few long runs; the strips under the mullions stay clean
        const float a = e[k] + .01f, b = e[k + 1] - .01f; const bool dry = (k & 1) || a < from || b > to; if (b - a < .5f) continue; const float wt = SHELF + .8f; (void)dry;
        for (float x = a; x < b - .1f;) { const float hw = std::min(g.range(.18f, .55f), (b - x) / 2); if (g.i(100) < 62) f.run(x + hw, hw, SHELF - .003f, g.i(4) ? g.range(.16f, .42f) : g.range(.7f, 1.6f), 0, g.i(100) < 7 ? vec3{.90f, .74f, .54f} : vec3{.58f, .55f, .53f} * g.range(.85f, 1.45f), wt); x += hw * 1.7f; } }
    for (int k = 0; k < int((x1 - x0) / 6.5f); k++) { const float a = x0 + (x1 - x0) * g.range(.05f, .86f), wd = g.range(.5f, 1.5f), z = BEAM + g.range(.35f, .8f), h = g.range(.45f, 1.05f); f.m.tint = mas::vary({255, 252, 248}, uint32_t(k * 91), .05f); f.wet(a, std::min(a + wd, x1 - .1f), z, z + h, -.0015f, SHELF + .8f); }      // mended with a paler mix
    f.m.tint = CON; for (float x : jt) f.vj(x, BEAM, SHELF, 0);
    f.m.tint = CON;
}
// panels at a corner of the building: recessed between ledges that run out past them. a, b: from the free end to the first mullion (or the other way round); lo: outer end of the ledges, pn: of the panels
void corner(Wall& f, Rng& g, float lo, float pn, float mu, bool atLeft) {
    MeshBuilder& m = f.m; auto F = [&](float o, float z0, float z1, float y) { if (atLeft) f.face(o, mu, z0, z1, y); else f.face(mu, o, z0, z1, y); };
    for (int k = 0; k < 9; k++) {
        const float zs = SILL + k * DZ, zt = zs + DZ, zh = zt - BAND, zc = k == 8 ? ENDS : zt; m.tint = mas::vary(CON, uint32_t(g.i(1 << 20)), .03f); F(pn, zs, zh, PNL); m.tint = mas::vary(CON, uint32_t(g.i(1 << 20)), .04f); size_t v0 = m.v.size(); F(lo, zh, zc, SP); mas::rain(m, v0, zc + .9f); { const float sg = atLeft ? 1.f : -1.f; for (int e = 0; e < 4; e++) { const float hw = g.range(.12f, .34f), u = lo + sg * (hw + .01f + (e ? g.range(0, std::fabs(mu - lo) * .7f) : 0)); if (std::fabs(u - mu) < hw) continue; f.run(u, hw, zc, g.range(.35f, .95f) * (zc - zh), SP, vec3{.34f, .32f, .31f} * (e ? g.range(1.1f, 2.f) : g.range(.7f, 1.4f)), zc + .9f); } } m.tint = CON;
        const float a = atLeft ? lo : mu, b = atLeft ? mu : lo; f.up(a, b, SP, a, b, PNL + .3f, zc); f.down(a, b, SP, a, b, PNL + .3f, zh); if (atLeft) f.left(mu, PNL, mu, 0, zs, zh); else f.left(mu, 0, mu, PNL, zs, zh); if (atLeft) f.left(mu, SP, mu, 0, zh, zc); else f.left(mu, 0, mu, SP, zh, zc);
        m.tint = {46, 42, 38}; for (int e = 0; e < 3; e++) { const float x = (pn + mu) / 2 + (atLeft ? .12f : -.12f), z = zs + .42f + e * .92f; m.box({x - .016f, PNL - .003f, z - .016f}, {x + .016f, PNL + .01f, z + .016f}, SA, 1 | 2 | 8 | 16 | 32); } m.tint = CON;
    }
    if (atLeft) f.left(mu, .6f, mu, 0, ENDS, COPE); else f.left(mu, 0, mu, .6f, ENDS, COPE);
}
void coping(Wall& f, float a, float b, float roof) { f.m.tint = CON; f.up(a, b, 0, a, b, .55f, COPE); f.m.quad({b, .55f, roof}, {a, .55f, roof}, {a, .55f, COPE}, {b, .55f, COPE}, PC); }
// ---- the ground storey: piers under the beam, bronze glazing in lights of 1.54, the trough of concrete before it ----------------------------------
// number of a pane whose roller shade hangs down (facade.glsl, 2.17) or not
float pane(Rng& g, bool shade) { auto h11 = [](float p) { p = p * .1031f - std::floor(p * .1031f); p *= p + 33.33f; p *= p + p; return p - std::floor(p); }; float s = g.f(); for (int i = 0; i < 400; i++, s = g.f()) { const float h = h11((s * 911 + 1) * 2.17f); if (shade ? h > .06f && h < .20f : h > .58f && h < .88f) break; } return s; }
void lights(Wall& f, Rng& g, float a, float b, float y, float z0, float z1, float phase, float blind, int kind) {
    const float p = 1.54f; std::vector<float> e{a}; for (float x = phase + std::ceil((a + .35f - phase) / p) * p; x < b - .35f; x += p) e.push_back(x); e.push_back(b);
    for (size_t k = 0; k + 1 < e.size(); k++) { const char* n = "si_tall"; f.put(n, e[k], e[k + 1], y, z0, z1, kind == 3 ? WOOD : BZ, pane(g, g.f() < blind)); f.w.commonRoom(n, kind, kind == 3 ? ZP : ZG, kind == 3 ? 3.6f : 4.2f); }
}
void pier(Wall& f, float c, float hw, float y0, float y1, float z0, float z1 = BEAM) { f.m.tint = CON; const float a = c - hw, b = c + hw; f.face(a, b, z0, z1, y0); f.left(b, y0, b, y1, z0, z1); f.left(a, y1, a, y0, z0, z1); }
void trough(Wall& f, float a, float b, const std::vector<float>& jt, const std::vector<float>& pr, int ca, int cb) {      // y counts from the front of the trough; ca, cb: what happens at its ends. 0: it stops at a wall, 1: it goes round a corner and this run fills the square there, 2: the other run fills it
    MeshBuilder& m = f.m; const float zt = 49.97f, zb = 49.10f, w = 1.25f, in = w - .12f; auto A = [&](float one, float two) { return a + (ca == 1 ? one : ca == 2 ? two : 0); }; auto B = [&](float one, float two) { return b - (cb == 1 ? one : cb == 2 ? two : 0); };
    m.tint = mas::vary(CON, 77, .02f); f.wet(a, b, zb, zt, 0, zt + .02f); m.tint = CON; { const float p = A(0, .13f), q = B(0, .13f); f.up(p, q, 0, p, q, .13f, zt); } { const float p = A(in, w), q = B(in, w); f.up(p, q, in, p, q, w, zt + .03f); }
    { const float p = A(.13f, .13f), q = B(.13f, .13f); m.quad({q, .13f, zt - .2f}, {p, .13f, zt - .2f}, {p, .13f, zt}, {q, .13f, zt}, PC); } f.face(A(in, in), B(in, in), zt - .2f, zt + .03f, in); m.tint = {104, 92, 78}; { const float p = A(.13f, in), q = B(.13f, in); f.up(p, q, .13f, p, q, in, zt - .12f, M_SOIL); } m.tint = CON; { const float p = A(0, 1.15f), q = B(0, 1.15f); f.down(p, q, 0, p, q, 1.15f, zb); }
    f.hj(a, b, 49.27f, 0); for (float x : jt) f.vj(x, zb, zt, 0); m.tint = {46, 42, 38}; for (float x = a + .8f; x < b - .3f; x += 1.02f) m.box({x - .014f, -.003f, 49.755f}, {x + .014f, .01f, 49.783f}, SA, 1 | 2 | 8 | 16 | 32);
    // under it a low band of glass down to the plaza, on short piers
    m.tint = {}; float x = a; for (float c : pr) { if (c - .55f > x + .2f) f.put("si_tall", x, c - .55f, 1.05f, D + .02f, zb, BZ, hashf(int(c * 10), 5)); pier(f, c, .55f, .85f, 1.2f, D - .1f, zb);      /* they carry the trough and stop under it: they went on up to the beam of the house and stood on the terrace as hollow shells, open at the back (flag 128) */ f.m.tint = CON; x = c + .55f; } if (b - x > .3f) f.put("si_tall", x, b, 1.05f, D + .02f, zb, BZ, .37f); m.tint = {150, 144, 134}; m.box({a, .93f, D - .05f}, {b, 1.10f, D + .05f}, PC, 1 | 2 | 8 | 16); m.tint = CON;
}
// ---- the two shafts of stairs and lifts ----------------------------------------------------------------------------------------------------------------
void shaft(World& w, Rng& g, float x0, float x1, int lit) {
    Wall f(w, x0, YT, 0); MeshBuilder& m = f.m; f.on(); const float W = x1 - x0, B = 30 - YT, a = .39f, c = .68f, e = W - .68f, h = W - .38f, d = .46f, z0 = D - .1f, zs = 49.35f;
    std::vector<float> zj{49.11f, 50.02f}; for (float z = 54.65f; z < SHAFT - 1; z += DZ) { zj.push_back(z); zj.push_back(z + .92f); }
    zj.insert(zj.begin(), z0); zj.push_back(SHAFT); 
    for (size_t k = 0; k + 1 < zj.size(); k++) {        // panel by panel, each of a slightly different cast
        const float p = zj[k], q = zj[k + 1]; const bool tall = q - p > 1.5f; auto T = [&](int s) { m.tint = mas::vary(CON, uint32_t(k * 7 + s + x0 * 13), .035f); };
        T(1); f.face(0, a, p, q, 0); T(2); f.wet(c, e, p, q, 0, q > SHAFT - .1f ? SHAFT : q + 4); T(3); f.face(h, W, p, q, 0); T(4); f.left(W, 0, W, B, p, q); T(5); f.left(0, B, 0, 0, p, q); m.tint = CON;
        if (k) { f.hj(0, a, p, 0); f.hj(c, e, p, 0); f.hj(h, W, p, 0); m.tint = DARKJ; f.left(W + .004f, 0, W + .004f, B, p - .008f, p + .008f, SA); f.left(-.004f, B, -.004f, 0, p - .008f, p + .008f, SA); m.tint = CON; }
        if (tall && k > 2) { f.vj(W * .5f, p, q, 0); m.tint = {46, 42, 38}; for (float z = p + .45f; z < q - .2f; z += .92f) for (float x : {W * .5f - .51f, W * .5f + .51f}) m.box({x - .016f, -.003f, z - .016f}, {x + .016f, .01f, z + .016f}, SA, 1 | 2 | 8 | 16 | 32); m.tint = CON; }
    }
    // the two slits: panes 1.23 high one over the other, a pipe in the corner of each; at dusk some of the lower ones are lit from the stair
    for (int s = 0; s < 2; s++) { const float u = s ? e : a, v = s ? h : c; m.tint = CON; f.left(u, 0, u, d, zs, SHAFT - .35f); f.left(v, d, v, 0, zs, SHAFT - .35f); f.face(u, v, z0, zs, 0); f.face(u, v, SHAFT - .35f, SHAFT, 0); f.up(u, v, 0, u, v, d, zs); f.down(u, v, 0, u, v, d, SHAFT - .35f);
        // September film 856: per storey four panes .85 m high and a grey band of .27 m at the floor (its middle .8 m under the lower joint of the shaft); pale sea-green wired glass that one does not see through, (112,128,124) in the sun beside concrete of (232,232,220)
        const float x0 = u + .035f, x1 = v - .035f, y = d - .075f, P = (DZ - .27f) / 4; int k = 0; for (float zb = 53.85f - 2 * DZ; zb < SHAFT; zb += DZ) {
            auto clip = [&](float p, float q, Tint t, bool on) { p = std::max(p, zs + .02f); q = std::min(q, SHAFT - .37f); if (q - p < .05f) return; m.tint = t; const size_t v0 = m.v.size(); f.face(x0, x1, p, q, y, M_SASH); if (on) for (size_t n = v0; n < m.v.size(); n++) { m.v[n].ex[0] = 95; m.v[n].ex[1] = m.v[n].ex[2] = m.v[n].ex[3] = 0; } };
            clip(zb - .115f, zb + .115f, {104, 101, 96}, false); for (int n = 0; n < 4; n++, k++) { const float p = zb + .135f + n * P, c = .90f + .18f * g.f(); const bool on = lit == s && (k == 6 || k == 7 || k == 14 || k == 23); clip(p + .02f, p + P - .02f, on ? Tint{104, 110, 94} : Tint{uint8_t(74 * c), uint8_t(88 * c), uint8_t(84 * c)}, on); } }
        m.tint = BZ; f.face(u, v, zs, SHAFT - .35f, y + .012f, SA); m.tint = CON;
        m.tint = {58, 54, 52}; m.cyl({v - .05f, .16f, zs}, {v - .05f, .16f, SHAFT - .4f}, .035f, .035f, 6, M_IRON, false); m.tint = CON; }
    f.up(0, W, 0, 0, W, B, SHAFT); m.quad({W, B, 88}, {0, B, 88}, {0, B, SHAFT}, {W, B, SHAFT}, PC); f.off();
}
// ---- an end wall: a slit by each corner, four windows between two blank panels, ledges that stand out before all of it ----------------------------
void endWall(World& w, Rng& g, bool east) {
    const float y0 = YS + SP, y1 = YN - SP, L = y1 - y0; Wall f(w, east ? XE : XW, east ? y0 : y1, east ? PI / 2 : -PI / 2); MeshBuilder& m = f.m; f.on(); auto X = [&](float u) { return east ? L - u : u; };      // u runs from the north corner to the south one
    auto F = [&](float a, float b, float z0, float z1, float y, Mat t = PC) { f.face(std::min(X(a), X(b)), std::max(X(a), X(b)), z0, z1, y, t); }; auto S = [&](float ua, float ya, float ub, float yb, float z0, float z1) { if (east) f.left(X(ub), yb, X(ua), ya, z0, z1); else f.left(ua, ya, ub, yb, z0, z1); };
    const float M = .12f, P = .15f, B = .30f, G = M + DP, C[5] = {5.86f, 7.40f, 8.94f, 10.48f, 15.88f}, pn = .18f, ps = L - .18f;
    auto pane = [&](float ua, float ub, float z0, float z1, int kind) { f.put("si_win", std::min(X(ua), X(ub)), std::max(X(ua), X(ub)), G - .10f, z0, z1, BZ, roomSeed(g, kind)); };
    for (int k = -1; k < 9; k++) {
        const float zs = SILL + k * DZ, zt = zs + DZ, zh = zt - BAND, zc = k == 8 ? ENDS : zt; const float a = k < 0 ? 1.1f : 0, b = L - a;
        m.tint = mas::vary(CON, uint32_t(g.i(1 << 20)), .03f); { size_t v0 = m.v.size(); for (float u = a; u < b - .01f; ) { const float e = std::min(b, std::fabs(u - a) < .01f && a < .5f ? 1.80f : u + 5.0f); F(u, e, zh, zc, 0); u = e; } mas::rain(m, v0, zc + .9f); } m.tint = CON; f.up(0, L, 0, 0, L, k == 8 ? .2f : G, zc); if (k < 0) continue; f.down(0, L, 0, 0, L, G, zh);
        for (float u : {5.52f, 8.17f, 11.85f}) if (g.i(3)) f.vj(X(u), zh, zc, 0);
        // piers and slits at the corners
        F(pn, .75f, zs, zh, P); S(.75f, P, .85f, G, zs, zh); pane(.85f, 1.80f, zs, zh, 0); S(1.80f, G, 1.80f, B, zs, zh); F(ps - .57f, ps, zs, zh, P); S(ps - .57f, G, ps - .57f, P, zs, zh); pane(C[4] + HB, ps - .57f, zs, zh, 0);
        for (int s = 0; s < 2; s++) { m.tint = mas::vary(CON, uint32_t(g.i(1 << 20)), .035f); const float u0 = s ? 11.85f : 1.80f, u1 = s ? 15.55f : 5.50f; f.wet(std::min(X(u0), X(u1)), std::max(X(u0), X(u1)), zs, zh, B, zh + .3f); m.tint = {46, 42, 38}; for (float u = u0 + .6f; u < u1; u += 1.25f) for (float z : {zs + .5f, zs + 1.45f, zs + 2.35f}) m.box({X(u) - .015f, B - .003f, z - .015f}, {X(u) + .015f, B + .01f, z + .015f}, SA, 1 | 2 | 8 | 16 | 32); m.tint = CON; }
        // a dark groove between the panel and the first mullion, then the mullions and their panes
        for (int s = 0; s < 2; s++) { const float u = s ? 15.55f : 5.50f, c = C[s ? 4 : 0] - HF; S(u, B, u, .55f, zs, zh); F(u, c, zs, zh, .55f); S(c, .55f, c, M, zs, zh); }
        for (int s = 0; s < 5; s++) { F(C[s] - HF, C[s] + HF, zs, zh, M); S(C[s] + HF, M, C[s] + HB, G, zs, zh); if (s && s < 4) S(C[s] - HB, G, C[s] - HF, M, zs, zh); if (s < 3) pane(C[s] + HB, C[s + 1] - HB, zs, zh, g.i(100) < 40 ? 1 : 0); } pane(C[3] + HB, 11.85f, zs, zh, 0); S(11.85f, G, 11.85f, B, zs, zh);
    }
    // under the first ledge the concrete slants back to the glass of the ground storey, 2.5 m behind it
    const float za = SILL - BAND, zb = 53.15f, d = 2.5f; m.tint = CON; { const float p = X(1.1f), q = X(L - 1.1f), a = std::min(p, q), b = std::max(p, q); m.quad({a, d, zb}, {b, d, zb}, {b, 0, za}, {a, 0, za}, PC); lights(f, g, a, b, d, ZG, zb, a + 1.2f, .75f, 3); }
    f.off();
}
void podium(World& w, Building* b);
void penthouse(World& w);
// ---- the way in: landing and steps, planters, ramp, evergreens, letters ------------------------------------------------------------------------------------
// ramp of raw aluminium in sections of 2.4 metres (September film 854 to 866): from the plaza west to a landing, back east over the steps to the doors; square pickets under a double rail, round handrails inside
void aluRamp(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); const Tint AL{244, 247, 249}, DK{188, 192, 196}; const float ya = 17.50f, yb = 18.70f, yc = 18.85f, yd = 20.05f, xw = 173.10f, xl = 174.75f, xa = 179.06f, xc = 187.45f, xe = 189.03f, zl = 48.76f, z0 = D + .012f, zt = ZP + .035f;
    auto zlow = [&](float x) { return mix(zl, z0, clampf((x - xl) / (xa - xl), 0, 1)); }; auto zup = [&](float x) { return mix(zl, zt, clampf((x - xl) / (xc - xl), 0, 1)); };
    auto tread = [&](float x, float y) { const int k = int(std::floor(std::min(y - 17.1f, x - 181.5f) / .28f)) + 1; return D + clampf(float(k), 0, 8) * (ZP - D) / 8; };      // the steps under it
    auto deck = [&](float x0, float x1, float y0, float y1, float h0, float h1) { m.tint = DK; m.quad({x0, y0, h0}, {x1, y0, h1}, {x1, y1, h1}, {x0, y1, h0}, M_ALU); m.quad({x0, y1, h0 - .04f}, {x1, y1, h1 - .04f}, {x1, y0, h1 - .04f}, {x0, y0, h0 - .04f}, M_ALU); m.tint = AL; };
    auto side = [&](float x0, float x1, float y, float h0, float h1, bool south, float gap) { const float a = std::min(.17f, h0 - gap), c = std::min(.17f, h1 - gap); const vec3 A{x0, y, h0 - a}, B{x1, y, h1 - c}, C{x1, y, h1 + .03f}, E{x0, y, h0 + .03f}; if (south) m.quad(A, B, C, E, M_ALU); else m.quad(B, A, E, C, M_ALU); const float t = south ? .04f : -.04f; const vec3 I{0, t, 0}; if (south) m.quad(B + I, A + I, E + I, C + I, M_ALU); else m.quad(A + I, B + I, C + I, E + I, M_ALU); if (south) m.quad(E, C, C + I, E + I, M_ALU); else m.quad(C, E, E + I, C + I, M_ALU); };
    deck(xl, xa, ya, yb, zl, z0); deck(xw, xl, ya, yd, zl, zl); deck(xl, xc, yc, yd, zl, zt); deck(xc, xe, yc, yd, zt, zt); m.tint = AL;
    side(xl, xa, ya, zl, z0, true, D); side(xl, xa, yb, zl, z0, false, D); side(xw, xl, ya, zl, zl, true, D); side(xw, xl, yd, zl, zl, false, D); side(xl, xc, yc, zl, zt, true, D); side(xl, xc, yd, zl, zt, false, D); side(xc, xe, yc, zt, zt, true, ZP); side(xc, xe, yd, zt, zt, false, ZP); m.quad({xw, yd, zl - .17f}, {xw, ya, zl - .17f}, {xw, ya, zl + .03f}, {xw, yd, zl + .03f}, M_ALU); m.quad({xe, yc, ZP}, {xe, yd, ZP}, {xe, yd, zt}, {xe, yc, zt}, M_ALU);
    rk::Rail g; g.m = M_ALU; g.t = AL; g.h = 1.07f; g.top = rk::bar(.048f, .040f, .004f, 1); g.post = rk::bar(.040f, .040f, .003f, 1); g.pick = rk::bar(.019f, .019f, .002f, 0); g.mid = rk::bar(.030f, .025f, .002f, 0); g.mids = {.095f, .955f}; g.bars = .112f; g.barLo = .10f; g.barHi = 1.05f; g.foot = 0; g.bend = 0; g.pitch = 2.45f;
    rk::Rail h; h.m = M_ALU; h.t = AL; h.h = .86f; h.top = rk::tube(.019f, 10); h.post = rk::tube(.008f, 6); h.mid = h.top; h.foot = 0; h.bend = .05f; h.collide = false; h.e1 = rk::LOOP; h.loop = .17f; h.ext = .16f; h.drop = .34f; h.ends = false; h.pitch = 1.6f;
    auto leg = [&](float x, float y, float top) { const float zg = tread(x, y); if (top - zg < .10f) return; m.tint = AL; for (float e : {-.034f, .034f}) m.box({x + e - .02f, y - .02f, zg + .006f}, {x + e + .02f, y + .02f, top}, M_ALU, 48); m.box({x - .085f, y - .05f, zg}, {x + .085f, y + .05f, zg + .008f}, M_ALU, 16); };
    auto panels = [&](const std::vector<float>& X, float y, auto z, bool first, bool last) { std::vector<vec3> l; std::vector<float> at; float s = 0; for (size_t k = 0; k < X.size(); k++) { const vec3 p{X[k], y, z(X[k]) + .03f}; if (k) s += length(p - l.back()); l.push_back(p); if (k || first) at.push_back(std::max(0.f, s - .034f)); if ((k && k + 1 < X.size()) || (!k && !first)) at.push_back(s + .034f); if (k + 1 == X.size() && !last) at.pop_back(); leg(X[k], y, p.z); } rk::rail(w, l, g, at); };
    const std::vector<float> low{xl, 176.5f, 177.9f, xa}, up{xl, 176.12f, 178.56f, 181.02f, 183.42f, 185.78f, xc};
    panels(low, ya, zlow, true, true); panels(low, yb, zlow, true, true); auto flat = [&](float) { return zl; }; panels({xw, xl - .07f}, ya, flat, true, true); panels({xw, xl - .07f}, yd, flat, true, true); rk::rail(w, {{xw, ya + .05f, zl + .03f}, {xw, yd - .05f, zl + .03f}}, g, {0.f, 1.24f, 1.31f, yd - ya - .10f});
    { std::vector<float> n = up; n.push_back(xe); panels(n, yc, zup, true, true); panels(up, yd, zup, true, true); } m.tint = AL;
    auto pipes = [&](float y, float in, float x0, float x1, auto z) { std::vector<vec3> l{{x0, y + in, z(x0) + .02f}, {x1, y + in, z(x1) + .02f}}; m.tint = AL; h.mids = {.52f}; rk::rail(w, l, h, {.0f}); for (float x = x0 + .5f; x < x1; x += 1.22f) for (float u : {.50f, .84f}) m.box({x - .012f, y + std::min(0.f, in), z(x) + .02f + u}, {x + .012f, y + std::max(0.f, in), z(x) + .035f + u}, M_ALU); };
    pipes(ya, .085f, xl, xa, zlow); pipes(yb, -.085f, xl, xa, zlow); pipes(yc, .085f, xl, xe - .2f, zup); pipes(yd, -.085f, xl, xc, zup); m.tint = {};
}
void entrance(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); const Tint ST = stoneTint({.350f, .342f, .322f}) /* pale and hardly warm: a little lighter than the wall behind them in the sun (sept 862, 868), never white or blue */; const float x0 = 181.5f, x1 = 197.6f, y0 = 17.1f, t = .28f, h = (ZP - D) / 8;
    // eight steps on three sides, mitred at the corners; pale granite washed nearly white
    for (int k = 0; k < 8; k++) { const float a = x0 + t * k, b = x1 - t * k, y = y0 + t * k, za = D + h * k, z = za + h, yb = 21.4f; m.tint = mas::vary(ST, uint32_t(k * 31 + 5), .03f); const float n = .32f;
        m.quad({a, y, za - .02f}, {b, y, za - .02f}, {b, y, z}, {a, y, z}, M_GRANITE_PALE); m.quad({b, y, za - .02f}, {b, yb, za - .02f}, {b, yb, z}, {b, y, z}, M_GRANITE_PALE); m.quad({a, yb, za - .02f}, {a, y, za - .02f}, {a, y, z}, {a, yb, z}, M_GRANITE_PALE);
        if (k < 7) { m.quad({a, y, z}, {b, y, z}, {b - n, y + n, z}, {a + n, y + n, z}, M_GRANITE_PALE); m.quad({b, y, z}, {b, yb, z}, {b - n, yb, z}, {b - n, y + n, z}, M_GRANITE_PALE); m.quad({a, yb, z}, {a, y, z}, {a + n, y + n, z}, {a + n, yb, z}, M_GRANITE_PALE); } }
    m.tint = ST; { const float g = t * 7, zq = ZP - .002f; auto fl = [&](float a, float c, float d, float e) { m.quad({a, c, zq}, {d, c, zq}, {d, e, zq}, {a, e, zq}, M_GRANITE_PALE); }; for (int k = 0; k < 6; k++) { const float a = x0 + g + .0f + (x1 - x0 - 2 * g) * k / 6, b = x0 + g + (x1 - x0 - 2 * g) * (k + 1) / 6; m.tint = mas::vary(ST, uint32_t(k * 7 + 1), .025f); fl(a + .004f, y0 + g, b - .004f, y0 + g + 1.9f); fl(a + .004f, y0 + g + 1.908f, b - .004f, YC + .1f); } }      // landing
    // concrete planters either side of the porch, in two tiers
    m.tint = CON; auto tub = [&](float a, float b, float ya, float yb, float z0, float z1, float e) { size_t v0 = m.v.size(); m.box({a, ya, z0}, {b, ya + e, z1}, PC, 8 | 16); m.box({a, yb - e, z0}, {b, yb, z1}, PC, 4 | 16); m.box({a, ya + e, z0}, {a + e, yb - e, z1}, PC, 4 | 8 | 16); m.box({b - e, ya + e, z0}, {b, yb - e, z1}, PC, 4 | 8 | 16); mas::rain(m, v0, z1 + .1f); m.tint = {104, 92, 78}; m.quad({a + e, ya + e, z1 - .1f}, {b - e, ya + e, z1 - .1f}, {b - e, yb - e, z1 - .1f}, {a + e, yb - e, z1 - .1f}, M_SOIL); m.tint = CON; };
    tub(193.3f, 197.95f, 20.75f, 22.8f, D - .05f, 49.94f, .16f); tub(193.7f, 196.8f, 21.55f, 23.6f, 49.8f, 50.56f, .16f); tub(181.0f, 185.6f, 20.95f, 22.8f, D - .05f, 49.94f, .16f); tub(181.2f, 185.5f, 21.55f, 23.6f, 49.8f, 50.60f, .16f);
    // long low masses of a brown-green arching shrub fill the upper tier from end to end; juniper falls over the outer corners (1112)
    Rng g(282); for (int s = 0; s < 2; s++) { const float a = s ? 193.9f : 181.4f, b = s ? 196.6f : 185.3f; const int n = int((b - a) / .24f); for (int k = 0; k <= n; k++) { const int q = k % 3; plant(w, q == 0 ? "azalea" : q == 1 ? "fall" : "haze", a + (b - a) * k / n + g.range(-.08f, .08f), 22.25f + g.range(-.45f, .40f), g.range(.50f, .72f), g.range(.68f, .98f), q == 0 ? Tint{uint8_t(150 + g.i(26)), uint8_t(150 + g.i(24)), 122} : q == 1 ? Tint{170, 150, 140} : Tint{186, 156, 146}, 50.46f); } }
    for (int k = 0; k < 5; k++) { plant(w, "juniper", 196.6f + .28f * k, 21.45f + g.range(-.3f, .1f), g.range(.45f, .62f), g.range(.40f, .85f) + (k > 2 ? .2f : 0), {210, 240, 170}, 49.86f); if (k < 4) plant(w, "juniper", 181.45f + .26f * k, 21.35f + g.range(-.2f, .15f), g.range(.42f, .58f), g.range(.40f, .75f), {210, 240, 170}, 49.86f); }
    // clipped evergreens in black square tubs before the two piers
    for (float x : {186.32f, 192.58f}) { m.tint = {44, 46, 52}; const float y = 21.35f, a = .34f, T = .66f; /* the picture of 878: .68 m wide, tree and tub just under the beam */ m.box({x - a, y - a, ZP}, {x + a, y + a, ZP + T}, SA, 16 | 32); for (int e = 0; e < 4; e++) { const bool s = e & 1, v = e > 1; const float o = s ? a - .025f : -a; m.box(v ? vec3{x + o, y - a, ZP + T - .02f} : vec3{x - a, y + o, ZP + T - .02f}, v ? vec3{x + o + .025f, y + a, ZP + T + .012f} : vec3{x + a, y + o + .025f, ZP + T + .012f}, SA, 0); } m.tint = {104, 92, 78}; m.quad({x - a, y - a, ZP + T + .002f}, {x + a, y - a, ZP + T + .002f}, {x + a, y + a, ZP + T + .002f}, {x - a, y + a, ZP + T + .002f}, M_SOIL); m.tint = CON; plant(w, "yewcone", x, y, .31f, 1.88f, {206, 214, 150}, ZP + T - .02f); }
    aluRamp(w);
    // two handrails on the steps: a flat dark brown bar on square posts, one at the foot, one on the top step (September film 866, 868)
    for (float x : {186.75f, 192.7f}) { rk::Rail r; r.m = M_SASH; r.t = {54, 50, 49}; r.top = rk::bar(.076f, .050f, .004f, 1); r.post = rk::bar(.076f, .050f, .004f, 1); /* tube of about 3 by 2 inches: as broad as a third of a riser is high (882) */ r.foot = 0; r.bend = 0; r.h = .80f; rk::rail(w, {{x, y0 - .02f, D}, {x, y0 + t * 7 + .04f, ZP}}, r, {.0f, 2.32f}); m.tint = r.t; m.box({x - .038f, y0 - .045f, D}, {x + .038f, y0 + .005f, D + .5f}, M_SASH, 48); m.tint = {}; }
    Wall f(w, 0, YC, 0); f.on(); Type q; q.face = T_ROMAN; q.cap = .175f; q.ink = {40, 39, 38}; q.m = M_PAINT; q.cut = RAISED; q.depth = .025f; q.track = .28f; q.fit = 3.66f; type(m, ahead(189.42f, -.002f, 52.80f), "INTERNATIONAL AFFAIRS", q); f.off();
}
void sipa(World& w) {
    Building* b = take(w, 1059497); if (!b) return; windows(w); Rng g(1059497); auto& m = w.st;
    const float pw = 1.53f, pc = 1.546f, pn = (217.1f - 162.2f) / 36; std::vector<float> cw, ce, cm, cn; for (int k = 0; k < 10; k++) { cw.push_back(162.2f + pw * k); ce.push_back(217.1f - pw * (9 - k)); } for (int k = 0; k < 11; k++) cm.push_back(189.55f + pc * (k - 5)); for (int k = 0; k <= 36; k++) cn.push_back(162.2f + pn * k);
    const float S0 = 177.08f, S1 = 180.56f, S2 = 198.53f, S3 = 201.88f; const std::vector<float> PW{162.3f, 168.5f, 174.65f}, PE{204.65f, 210.8f, 217.0f}; auto mids = [](const std::vector<float>& p) { std::vector<float> r; for (size_t k = 0; k + 1 < p.size(); k++) for (float s : {-.77f, .77f}) r.push_back((p[k] + p[k + 1]) / 2 + s); return r; };
    auto bays = [&](Wall& f, const std::vector<float>& c, bool logg, const std::vector<float>& jt) { for (float x : c) mullion(f, x, SHELF); for (size_t k = 0; k + 1 < c.size(); k++) { float j = 0; for (float x : jt) if (x > c[k] + HB + .1f && x < c[k + 1] - HB - .1f) j = x; bay(f, g, {c[k] + HF, SL}, {c[k + 1] - HF, -SL}, true, true, true, logg, j); } };
    // the south front: two wings and the middle, which stands 4.5 m before them
    { Wall f(w, 0, YS, 0); f.on(); std::vector<float> jw = mids(PW), je = mids(PE); beam(f, cw, 160.1f, S0, jw, 162.f, 400); beam(f, ce, S3, 219.3f, je, 0, 217.2f); bays(f, cw, false, jw); bays(f, ce, false, je); bay(f, g, {cw[9] + HF, SL}, {S0, 0}, true, false, true, false, 0); bay(f, g, {S3, 0}, {ce[0] - HF, -SL}, false, true, true, false, 0);
      corner(f, g, XW, XW + .15f, cw[0] - HF, true); corner(f, g, XE, XE - .15f, ce[9] + HF, false); coping(f, cw[0] - HF, S0, ROOF); coping(f, S3, ce[9] + HF, ROOF);
      for (int s = 0; s < 2; s++) { const std::vector<float>& P = s ? PE : PW; const float a = s ? S3 : 162.95f, c = s ? 216.45f : S0; for (float x : P) pier(f, x, .55f, .15f, .97f, ZG - .05f); float x = a; for (float p : P) { if (p - .55f > x + .3f) lights(f, g, x, p - .55f, .95f, ZG, BEAM, p + .55f + .8f, .25f, 4); x = p + .55f; } if (c > x + .3f) lights(f, g, x, c, .95f, ZG, BEAM, x + .8f, .25f, 4); m.tint = CON; f.down(s ? S3 : 160.1f, s ? 219.3f : S0, 0, s ? S3 : 160.1f, s ? 219.3f : S0, 1.1f, BEAM); } f.off(); }
    { Wall f(w, 0, YC, 0); f.on(); const std::vector<float> P{186.42f, 192.38f}, jt{184.0f, 188.65f, 190.2f, 192.42f, 194.68f, 196.23f}; beam(f, cm, S1, S2, jt, 0, 400); bays(f, cm, true, jt); bay(f, g, {S1, 0}, {cm[0] - HF, -SL}, false, true, true, true, 0); bay(f, g, {cm[10] + HF, SL}, {S2, 0}, true, false, true, true, 0); coping(f, S1, S2, 90.9f);
      const float yg = 3.05f; m.tint = CON; f.down(S1, S2, 0, S1, S2, yg, BEAM); for (float x : P) pier(f, x, .55f, .12f, 2.3f, ZP - .05f); m.tint = {238, 232, 224}; f.up(S1, S2, .1f, S1, S2, yg, ZP - .004f, M_SLAB); m.tint = CON;
      lights(f, g, S1, P[0] - .3f, yg, ZP, BEAM, 183.0f, 0, 3); lights(f, g, P[1] + .3f, S2, yg, ZP, BEAM, 194.2f, 0, 3); { const float a = P[0] - .3f, c = P[1] + .3f, x[6] = {a, 187.40f, 189.28f, 189.52f, 191.40f, c}; for (int k = 0; k < 5; k++) { const char* n = k == 1 || k == 3 ? "si_door" : "si_tall"; f.put(n, x[k], x[k + 1], yg, ZP, BEAM, WOOD, pane(g, false)); w.commonRoom(n, 3, ZP, 3.6f); } }
      for (float x : {182.0f, 184.4f, 188.2f, 190.7f, 194.9f, 197.0f}) { m.tint = {60, 54, 48}; m.lathe({{.13f, 0}, {.13f, -.012f}, {.105f, -.012f}, {.10f, .02f}}, 16, {x, 1.5f, BEAM}, SA); m.tint = {255, 214, 150}; m.lathe({{.10f, -.004f}, {0, -.004f}}, 16, {x, 1.5f, BEAM}, M_LAMPGLOW); w.lights.push_back({f.at(x, 1.5f, BEAM - .25f), 6.5f, {1.f, .62f, .30f}, 230}); } f.off(); }
    // the north front, drawn like the wings (in no film)
    { Wall f(w, XE + XW, YN, PI); f.on(); std::vector<float> c, P; for (int k = 0; k <= 36; k++) c.push_back(XE + XW - cn[size_t(36 - k)]); for (int k = 0; k < 10; k++) P.push_back(162.4f + 6.0667f * k); auto jt = mids(P); beam(f, c, 160.1f, 219.3f, jt, c[0], c[36]); bays(f, c, false, jt); corner(f, g, XW, XW + .15f, c[0] - HF, true); corner(f, g, XE, XE - .15f, c[36] + HF, false); coping(f, c[0] - HF, c[36] + HF, ROOF);
      for (float x : P) pier(f, x, .55f, .15f, .97f, ZG - .05f); for (size_t k = 0; k + 1 < P.size(); k++) lights(f, g, P[k] + .55f, P[k + 1] - .55f, .95f, ZG, BEAM, P[k] + 1.35f, .3f, 4); m.tint = CON; f.down(160.1f, 219.3f, 0, 160.1f, 219.3f, 1.1f, BEAM); f.off(); }
    // ends of the deep beams: blocks that stand out past the end walls
    m.tint = CON; for (int s = 0; s < 2; s++) { const float x0 = s ? 216.5f : 160.1f, x1 = s ? 219.3f : 162.9f; for (int n = 0; n < 2; n++) { const float a = n ? YN - 1.1f : YS, c = n ? YN : YS + 1.1f; m.box({x0, a, BEAM}, {x1, c, SILL}, PC, (s ? 1 : 2) | (n ? 8 : 4) | 16); Wall f(w, n ? XE + XW : 0, n ? YN : YS, n ? PI : 0); f.on(); const bool right = (s == 1) != (n == 1); f.face(right ? 217.1f + HF : 160.1f, right ? 219.3f : 162.2f - HF, SHELF, SILL, 0); f.off(); m.tint = CON; } }
    endWall(w, g, false); endWall(w, g, true); shaft(w, g, S0, S1, 0); shaft(w, g, S2, S3, 1);
    // ring of troughs round the open storey, the terraces behind them
    const float TX0 = 154.6f, TX1 = 224.6f, TY0 = 25.5f, TY1 = 46.4f, tw = 1.25f; { auto jw = mids(PW), je = mids(PE); jw.push_back(158.6f); je.push_back(221.2f); Wall f(w, 0, TY0, 0); f.on(); trough(f, TX0, S0, jw, PW, 1, 0); trough(f, S3, TX1, je, PE, 0, 1); f.off(); }
    { std::vector<float> P; for (int k = 0; k < 12; k++) P.push_back(156.5f + 6.0667f * k); Wall f(w, TX0 + TX1, TY1, PI); f.on(); trough(f, TX0, TX1, mids(P), P, 1, 1); f.off(); } for (int s = 0; s < 2; s++) { const std::vector<float> P{2.6f, 7.8f, 13.1f, 18.3f}; Wall f(w, s ? TX1 : TX0, s ? TY0 : TY1, s ? PI / 2 : -PI / 2); f.on(); trough(f, 0, TY1 - TY0, mids(P), P, 2, 2); f.off(); }
    { m.tint = TERR; auto flat = [&](float a, float c, float d, float e, Mat t) { m.quad({a, c, ZG}, {d, c, ZG}, {d, e, ZG}, {a, e, ZG}, t); }; flat(TX0 + tw, TY0 + tw, 163.1f, TY1 - tw, M_SLAB); flat(163.1f, TY0 + tw, S0, 28.5f, M_SLAB); flat(163.1f, 44.2f, 216.4f, TY1 - tw, M_SLAB); flat(S3, TY0 + tw, 216.4f, 28.5f, M_SLAB); m.tint = {}; flat(216.4f, TY0 + tw, TX1 - tw, TY1 - tw, M_DECKBRICK); m.tint = CON; m.box({222.3f, 30.0f, ZG}, {222.75f, 39.2f, ZG + .46f}, PC, 16); }
    for (int s = 0; s < 2; s++) plantRow(w, "yewblock", {s ? S3 + .3f : TX0 + 1.4f, TY0 + .66f}, {s ? TX1 - .2f : S0 - .2f, TY0 + .66f}, .43f, .82f, {}, 49.84f); plantRow(w, "yewblock", {TX0 + .2f, TY1 - .66f}, {TX1 - .2f, TY1 - .66f}, .43f, .62f, {}, 49.84f); plantRow(w, "yewblock", {TX1 - .66f, TY0 + 1.2f}, {TX1 - .66f, TY1 - 1.2f}, .43f, .60f, {}, 49.84f); plantRow(w, "yewblock", {TX0 + .66f, TY0 + .3f}, {TX0 + .66f, TY1 - 1.2f}, .43f, .55f, {}, 49.84f);
    entrance(w); penthouse(w); podium(w, b);
    for (float x : {165.4f, 171.6f, 207.7f, 213.9f}) w.lights.push_back({{x, YS + .4f, 51.9f}, 7, {1.f, .76f, .48f}, 480});
}
// ---- the roofs ------------------------------------------------------------------------------------------------------------------------------------------------
void penthouse(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); const float x0 = 164.6f, x1 = 215.0f, y0 = 28.3f, y1 = 43.9f; m.tint = {172, 169, 163};
    auto R = [&](float a, float c, float d, float e, float z, Mat t) { m.quad({a, c, z}, {d, c, z}, {d, e, z}, {a, e, z}, t); }; R(XW + .1f, YS + .3f, x0, YN - .3f, ROOF, M_SLAB); R(x1, YS + .3f, XE - .1f, YN - .3f, ROOF, M_SLAB); R(x0, YS + .3f, x1, y0, ROOF, M_SLAB); R(x0, y1, x1, YN - .3f, ROOF, M_SLAB); m.tint = {150, 148, 142}; R(180.56f, YC + .5f, 198.53f, y0, 90.9f, M_ROOFTAR);
    // plant storey: a screen of upright concrete fins, dark behind, under a flat white roof with a well for two wooden water tanks
    m.tint = {58, 56, 54}; m.box({x0 + .5f, y0 + .5f, ROOF - .1f}, {x1 - .5f, y1 - .5f, PENT - .35f}, SA, 16 | 32); m.tint = CON; for (int s = 0; s < 4; s++) { const bool e = s & 1; Wall f(w, s == 0 ? x0 : s == 1 ? x1 : s == 2 ? x1 : x0, s < 2 ? y0 : y1, s * PI / 2); f.on(); const float L = e ? y1 - y0 : x1 - x0; std::vector<vec2> F;      // broad fins at the pitch of the windows below, narrow dark slots between them; a wide slot next to each corner of the long sides, the slots of the short sides open at the top (984, 1010)
        if (e) { const int n = int((L - 1.05f) / 1.54f + .5f); const float p = (L - 1.05f) / n; for (int k = 0; k <= n; k++) F.push_back({p * k, p * k + 1.05f}); } else { const float o = 1.45f, W = L - 2 * o - 1.08f; const int n = int(W / 1.54f + .5f); F.push_back({0, .30f}); for (int k = 0; k <= n; k++) F.push_back({o + W * k / n, o + W * k / n + 1.08f}); F.push_back({L - .30f, L}); }
        const float zf = e ? PENT : PENT - .34f; for (size_t k = 0; k < F.size(); k++) { const vec2 q = F[k]; m.tint = mas::vary(CON, uint32_t(k * 13 + s * 101), .03f); f.wet(q.x, q.y, ROOF, zf, 0, PENT); f.left(q.y, 0, q.y, .5f, ROOF, zf); f.left(q.x, .5f, q.x, 0, ROOF, zf); if (e) f.up(q.x, q.y, 0, q.x, q.y, .5f, PENT); } m.tint = CON; if (!e) { f.face(0, L, zf, PENT, 0); f.down(0, L, 0, 0, L, .5f, zf); f.up(0, L, 0, 0, L, .5f, PENT); } f.off(); }
    const float wx0 = 205.3f, wx1 = 210.8f, wy0 = 31.2f, wy1 = 40.7f, zw = 93.6f; m.tint = {184, 184, 179}; const float zr = PENT - .02f; R(x0 + .5f, y0 + .3f, wx0, y1 - .3f, zr, M_CITYROOF); R(wx1, y0 + .3f, x1 - .5f, y1 - .3f, zr, M_CITYROOF); R(wx0, y0 + .3f, wx1, wy0, zr, M_CITYROOF); R(wx0, wy1, wx1, y1 - .3f, zr, M_CITYROOF);
    m.tint = {120, 116, 108}; R(wx0, wy0, wx1, wy1, zw, M_ROOFTAR); m.tint = CON; m.quad({wx0, wy0, zw}, {wx0, wy1, zw}, {wx0, wy1, PENT + .25f}, {wx0, wy0, PENT + .25f}, PC); m.quad({wx1, wy1, zw}, {wx1, wy0, zw}, {wx1, wy0, PENT + .25f}, {wx1, wy1, PENT + .25f}, PC); m.quad({wx1, wy0, zw}, {wx0, wy0, zw}, {wx0, wy0, PENT + .25f}, {wx1, wy0, PENT + .25f}, PC); m.quad({wx0, wy1, zw}, {wx1, wy1, zw}, {wx1, wy1, PENT + .25f}, {wx0, wy1, PENT + .25f}, PC); for (int s = 0; s < 2; s++) { m.box({s ? wx1 : wx0 - .2f, wy0 - .2f, PENT - .05f}, {s ? wx1 + .2f : wx0, wy1 + .2f, PENT + .25f}, PC, 16); m.box({wx0, s ? wy1 : wy0 - .2f, PENT - .05f}, {wx1, s ? wy1 + .2f : wy0, PENT + .25f}, PC, 16 | 1 | 2); }
    for (float y : {33.6f, 38.3f}) { m.tint = {128, 112, 96}; const int n = 48; for (int k = 0; k < n; k++) { const float a = 2 * PI * k / n, c = 2 * PI * (k + 1) / n, r = 2.12f; const uint8_t v = uint8_t(118 + int(hash2(k, int(y)) % 26)); m.tint = {v, uint8_t(v * .90f), uint8_t(v * .78f)}; m.quad({208.05f + r * std::cos(a), y + r * std::sin(a), zw + .5f}, {208.05f + r * std::cos(c), y + r * std::sin(c), zw + .5f}, {208.05f + r * std::cos(c), y + r * std::sin(c), 97.5f}, {208.05f + r * std::cos(a), y + r * std::sin(a), 97.5f}, M_WOOD); }
        m.tint = {92, 88, 84}; for (float z = zw + .8f; z < 97.4f; z += .46f) m.lathe({{2.125f, 0}, {2.14f, .012f}, {2.125f, .024f}}, 32, {208.05f, y, z}, M_IRON); m.tint = {150, 146, 140}; m.lathe({{2.3f, 97.5f}, {2.3f, 97.6f}, {0, 98.35f}}, 28, {208.05f, y, 0}, M_ROOFTAR); m.tint = {}; }
    m.tint = {92, 90, 86}; m.box({165.6f, 34.9f, PENT - .03f}, {168.1f, 37.4f, PENT + .30f}, SA, 16); for (float x = 169.2f; x < 204.8f; x += 1.02f) m.box({x - .19f, 34.5f, PENT - .02f}, {x + .19f, 34.9f, PENT + .22f}, SA, 16); for (float y = 35.8f; y < 40.8f; y += .95f) m.box({177.6f, y - .19f, PENT - .02f}, {178.0f, y + .19f, PENT + .22f}, SA, 16); m.box({201.2f, 35.4f, PENT}, {201.6f, 38.2f, PENT + .8f}, SA, 16);
    // dishes: a large one at the south-west corner, small ones behind the west parapet; a low rail along the west edge
    auto dish = [&](vec3 p, float r, float az, float el) { const vec3 n{std::cos(az) * std::cos(el), std::sin(az) * std::cos(el), std::sin(el)}, u = normalize(cross(n, vec3{0, 0, 1})), v = cross(u, n); const vec3 c = p + vec3{0, 0, r * 1.1f}; m.tint = {176, 176, 170}; const int N = 22; for (int k = 0; k < 3; k++) for (int i = 0; i < N; i++) { auto V = [&](int kk, int ii) { const float q = r * kk / 3, a = 2 * PI * ii / N; return c + u * (q * std::cos(a)) + v * (q * std::sin(a)) + n * (q * q / r * .28f); }; m.quad(V(k, i), V(k, i + 1), V(k + 1, i + 1), V(k + 1, i), M_PAINT); } m.tint = {120, 122, 122}; m.cyl(p, c - n * .06f, .06f * r + .02f, .05f * r + .02f, 8, M_ALU, false); for (int k = 0; k < 3; k++) { const float a = 2 * PI * k / 3; m.cyl(c + u * (r * .9f * std::cos(a)) + v * (r * .9f * std::sin(a)) + n * (r * .22f), c + n * (r * .85f), .012f, .012f, 5, M_ALU, false); } m.lathe({{0, -.07f}, {.06f, -.05f}, {.06f, .05f}, {0, .07f}}, 8, c + n * (r * .85f), M_PAINT); };
    dish({163.0f, 30.8f, ROOF}, 1.30f, -2.4f, .75f); dish({162.2f, 36.0f, ROOF}, .55f, -1.9f, .6f); dish({216.6f, 31.6f, ROOF}, .6f, -1.9f, .65f); dish({184.0f, 25.6f, 90.9f}, .5f, -2.0f, .6f);
    m.tint = {226, 226, 222}; m.box({168.7f, 27.46f, 91.75f}, {169.65f, 27.62f, 92.40f}, M_PAINT); m.tint = {92, 92, 90}; for (float x : {168.9f, 169.45f}) m.cyl({x, 27.66f, ROOF}, {x, 27.66f, 92.3f}, .025f, .025f, 6, M_IRON, false);      // a white panel on two posts (984, 1010)
    m.tint = {92, 92, 90}; for (int s = 1; s < 2; s++) { const float x = s ? XE - .5f : XW + .5f; for (float z : {.5f, 1.02f}) m.cyl({x, YS + .5f, ROOF + z}, {x, YN - .5f, ROOF + z}, .02f, .02f, 6, M_IRON, false); for (float y = YS + .5f; y < YN; y += 1.88f) m.cyl({x, y, ROOF}, {x, y, ROOF + 1.02f}, .02f, .02f, 6, M_IRON, false); } m.tint = {};
}
// ---- the podium towards Amsterdam Avenue (tour 960 to 966) and 118th Street (in no film: drawn to match) --------------------------------------------------------
// The door from 118th Street, number 420 (Columbia's page calls it the main entrance; no picture): a pair of bronze coloured aluminium leaves in the opening the wall has, card reader, push plate, number and name beside it. Leaves, letters and lamp are guesses.
void streetDoor(World& w, Wall& f, float a, float b, float z0, float z1, float yw, float d) {
    auto& m = w.st; const float c = (a + b) / 2; f.off(); md::Spec s; s.name = "si_street"; s.w = b - a - .10f; s.h = z1 - z0 - .055f; s.leaves = 2; s.frame = .05f; s.stile = .09f; s.tint = {74, 64, 56}; s.trim = {60, 52, 46}; s.ware = md::PULL; s.rows = {{.26f, s.h - .11f, dk::PANE}}; s.seed = .44f; md::put(w, s, f.at(c, yw + d - .06f, z0), f.yaw);
    f.on({150, 144, 134}); m.box({a, yw, z0 - .02f}, {b, yw + d, z0 + .004f}, M_CONCRETE, 8 | 16); m.tint = {58, 52, 48}; m.box({a - .25f, yw - .95f, z1 + .16f}, {b + .25f, yw, z1 + .30f}, SA, 8); m.tint = {188, 184, 172}; m.box({a - .15f, yw - .85f, z1 + .150f}, {b + .15f, yw - .05f, z1 + .162f}, M_PAINT, 8 | 32); f.off();
    wf::reader(w, f.at(b + .32f, yw, z0 + 1.10f), f.yaw); wf::box(w, f.at(a - .34f, yw, z0 + 1.45f), f.yaw, .20f, .30f, .06f, {170, 172, 172}); light(w, f.at(c, yw - .45f, z1 + .05f), {1.f, .80f, .54f}, 520, 7);
    f.on(); Type t; t.face = T_HELV; t.m = SA; t.cut = RAISED; t.depth = .02f; t.ink = {40, 38, 36}; t.cap = .26f; type(m, ahead(b + .95f, yw - .001f, z0 + 1.72f), "420", t); t.cap = .11f; t.track = .10f; t.align = -1; type(m, ahead(b + .62f, yw - .001f, z0 + 1.42f), "INTERNATIONAL AFFAIRS", t); f.off(); f.on(TAN);
}
void podium(World& w, Building* b) {
    auto& m = w.st; const float X = 148.45f, Y = 51.35f, FX = 147.7f, FY = 52.1f, yc = 23.7f, xe = 226.0f, zf = 47.15f, zt = 48.5f, z0 = 38.7f; const Tint BRZ{58, 52, 48};
    for (auto& s : b->surf) { float zh = -1e9f, xl = 1e9f, xh = -1e9f, yl = 1e9f, yh = -1e9f; for (auto& p : s.p) { zh = std::max(zh, p.z); xl = std::min(xl, p.x); xh = std::max(xh, p.x); yl = std::min(yl, p.y); yh = std::max(yh, p.y); }
        if (s.t != 'W' || zh > 48.6f || (xh < 148.8f && yl > 23.6f) || (yl > 51.f && xh < 226.3f) || (xl > 180.5f && xh < 198.6f && yl > -22.5f) || (xl > 160.5f && xh < 170.5f && yh < 24.5f)) continue; m.tint = TAN; m.poly(s.p, PC); }      // court and lane: area_revsoncourt.cpp
    struct Hole { float a, b, z0, z1; int k; }; auto side = [&](Wall f, float L, const std::vector<Hole>& hs, const std::vector<float>& vj) {      // k 0: ribbon window, 1: louvre, 2: window with a sill, 3: steel doors
        f.on(TAN); const float yw = .75f; m.tint = mas::vary(TAN, 3, .02f); f.wet(0, L, zf, zt, 0, zt + .1f); m.tint = TAN; f.up(0, L, 0, 0, L, .55f, zt); f.down(0, L, 0, 0, L, yw + .5f, zf); f.hj(0, L, 47.52f, 0); for (float x : vj) f.vj(x, zf, zt, 0);
        std::vector<float> U{0, L}; for (auto& h : hs) { U.push_back(h.a); U.push_back(h.b); } for (float x : vj) U.push_back(x); std::sort(U.begin(), U.end());
        for (size_t k = 0; k + 1 < U.size(); k++) { const float a = U[k], c = U[k + 1], u = (a + c) / 2; if (c - a < .01f) continue; const Hole* h = nullptr; for (auto& q : hs) if (u > q.a && u < q.b) h = &q; m.tint = mas::vary(TAN, uint32_t(k * 13 + int(L)), .035f); if (!h) { f.wet(a, c, z0, zf, yw, zf + 1); continue; } f.wet(a, c, z0, h->z0, yw, h->z0); if (h->z1 < zf - .05f) f.wet(a, c, h->z1, zf, yw, zf + 1); }
        for (auto& h : hs) { const float zz = std::min(h.z1, zf), d = h.k == 1 ? .22f : h.k == 3 ? .4f : .34f; m.tint = TAN; f.left(h.a, yw, h.a, yw + d, h.z0, zz); f.left(h.b, yw + d, h.b, yw, h.z0, zz); f.up(h.a, h.b, yw, h.a, h.b, yw + d, h.z0); f.down(h.a, h.b, yw, h.a, h.b, yw + d, zz);
            if (h.k == 0 || h.k == 2) { const int n = std::max(1, int((h.b - h.a) / 1.72f + .5f)); for (int k = 0; k < n; k++) f.put("si_tall", h.a + (h.b - h.a) * k / n, h.a + (h.b - h.a) * (k + 1) / n, yw + d - .12f, h.z0, zz, BRZ, hashf(k + int(h.a * 3), 7)); }
            else if (h.k == 1) { m.tint = BRZ; f.face(h.a, h.b, h.z0, zz, yw + d, M_DARK); const int n = int((zz - h.z0) / .115f); for (int i = 0; i < n; i++) { const float z = h.z0 + (zz - h.z0) * i / n; m.quad({h.a, yw + .05f, z}, {h.b, yw + .05f, z}, {h.b, yw + .16f, z + .10f}, {h.a, yw + .16f, z + .10f}, SA); } for (float x : {h.a, h.b - .06f}) m.box({x, yw + .02f, h.z0}, {x + .06f, yw + d, zz}, SA, 8); }
            else if (h.b - h.a < 3 && zf > 47) streetDoor(w, f, h.a, h.b, h.z0, zz, yw, d); else { m.tint = {70, 74, 78}; f.face(h.a, h.b, h.z0, zz, yw + d, SA); m.tint = {40, 42, 44}; for (float x : {h.a + .02f, (h.a + h.b) / 2, h.b - .03f}) m.box({x - .012f, yw + d - .012f, h.z0}, {x + .012f, yw + d, zz}, SA, 8); for (float x : {(h.a + h.b) / 2 - .16f, (h.a + h.b) / 2 + .10f}) m.box({x, yw + d - .07f, h.z0 + 1.0f}, {x + .06f, yw + d, h.z0 + 1.1f}, SA, 8); } }
        // the wall is cast in panels: an upright joint at every pier and twice under each ribbon; brown and black water from the ledge and from the sills (photographs of 2010 and 2014)
        { std::vector<float> J(vj); for (auto& h : hs) if (h.b - h.a > 6) { J.push_back(h.a + (h.b - h.a) / 3); J.push_back(h.a + (h.b - h.a) * 2 / 3); } m.tint = TAN; for (float x : J) { float zt1 = zf; bool cut = false; for (auto& h : hs) if (x > h.a - .05f && x < h.b + .05f) { zt1 = h.z0; cut = h.k == 3; } if (cut) continue; m.tint = TAN; f.vj(x, z0, zt1, yw); }
          for (int k = 0; k * 1.05f + .4f < L; k++) { const uint32_t e = uint32_t(k * 31 + int(L) * 7); const float x = .4f + 1.05f * k + .5f * hashf(e, 3); float top = zf; bool no = false; for (auto& h : hs) if (x > h.a - .35f && x < h.b + .35f) { top = h.z0; no = h.k == 3; } if (no || hashf(e, 5) < .22f) continue; const float q = hashf(e, 9); m.tint = TAN; f.run(x, .16f + .42f * q, top, (top - 41.2f) * (.35f + .6f * hashf(e, 11)), yw, q > .55f ? vec3{.66f, .53f, .39f} : vec3{.56f, .52f, .46f}, 0); } }
        m.tint = {96, 90, 80}; for (float x = .9f; x < L; x += 1.22f) for (float z : {41.6f, 43.4f, 45.1f}) { bool in = false; for (auto& h : hs) in |= x > h.a - .1f && x < h.b + .1f && z > h.z0 - .1f && z < h.z1 + .1f; if (!in) m.cyl({x, yw - .0015f, z}, {x, yw + .01f, z}, .013f, .013f, 8, M_CONCRETE); }
        f.off(); };
    { Wall f(w, FX, FY, -PI / 2); const float L = FY - yc; side(f, L, {{FY - 46.8f, FY - 29.75f, 45.40f, zf, 0}, {FY - 29.7f, FY - 27.55f, 43.95f, 46.0f, 2}, {FY - 25.8f, FY - 23.95f, 43.75f, 46.0f, 1}}, {FY - 40.6f, FY - 34.6f, FY - 26.7f});
      f.on(); const float u = FY - 44.0f, yw = .75f; m.tint = {40, 40, 42}; wallPack(m, u, yw, 44.86f, .20f, .30f, .15f, {38, 38, 42});      // wall lamp; the red twin inlet of the sprinklers and its plate; a vent
      const float s = FY - 32.7f; m.tint = {176, 24, 26}; for (float x : {-.11f, .11f}) { m.cyl({s + x, yw, 41.02f}, {s + x * 1.5f, yw - .17f, 40.98f}, .05f, .06f, 12, M_CARPAINT); } m.tint = {150, 118, 60}; m.box({s - .22f, yw - .012f, 40.86f}, {s + .22f, yw, 41.16f}, SA, 8); m.tint = {48, 46, 44}; m.box({FY - 31.45f, yw - .02f, 40.75f}, {FY - 31.0f, yw, 41.05f}, SA, 8); f.off(); }
    { Wall f(w, xe, FY, PI); const float L = xe - FX; std::vector<Hole> h; auto H = [&](float a, float b, float q, float r, int k) { h.push_back({xe - b, xe - a, q, r, k}); }; H(150.2f, 162.0f, 45.4f, zf, 0); H(164.4f, 176.2f, 45.4f, zf, 0); H(178.6f, 181.0f, 41.02f, 43.3f, 3); H(183.4f, 195.2f, 45.4f, zf, 0); H(197.6f, 203.6f, 44.2f, 46.4f, 1); H(206.0f, 217.8f, 45.4f, zf, 0); side(f, L, h, {xe - 163.2f, xe - 177.4f, xe - 182.2f, xe - 196.4f, xe - 204.8f, xe - 219.0f});
      m.tint = {184, 177, 166}; m.box({177.9f, FY - 1.15f, 40.2f}, {181.7f, FY + .32f, 41.02f}, M_CONCRETE, 16); }
    m.tint = {};
}
}  // namespace
static Own reg({1059497}, sipa);
