// Shared by the files of St Paul's Chapel: b_stpauls.cpp (church, transepts, roofs) and b_stpauls_porch.cpp (west porch, patterned brick, stone surrounds).
#pragma once
#include "campus.h"
#include "masonry.h"
namespace chapel {
const Mat L = M_LIMESTONE, B = M_BRICK_CHAPEL, TILE = M_FABRIC;
const Tint ST{190, 174, 165}, STD{176, 162, 153}, STO{170, 161, 150}, STG{174, 160, 151}, STP{182, 168, 160}, STC{156, 147, 134}, STI{201, 187, 176}, CV{130, 120, 115}, BK{165, 156, 158}, BKP{128, 114, 118}, BKI{174, 164, 161}, BKF{146, 122, 128}, TL{118, 136, 128}, TLD{92, 96, 92}, TLG{85, 90, 56}, TLB{50, 56, 35}, STU{224, 209, 198}, BKU{158, 139, 139}, WOOD{80, 63, 60}, MARB{196, 187, 179}, DK{26, 25, 26};
const Tint BLK{138, 122, 120}, RED{132, 108, 114}, MORT{150, 138, 134}, CREAM{180, 171, 158};                                              // single bricks laid in patterns: glazed black headers, red ones, their mortar, pale stone
const float ZG = 43.6f, ZP = 46.81f, ZB = 54.60f, ZF = 55.09f, ZQ = 56.08f, ZC = 56.87f, ZK = 57.56f, ZR = 58.52f, ZE = 61.12f;      // foot, brick, stone band, frieze, cornice, its top, foot and top of the balustrades, upper eaves
const float YC = -.30f, XT = 86.44f, CX = 86.15f, CY = -.12f;                                                                     // axis of nave, axis of transepts, centre of the dome
const float PX = 65.65f, PN = 8.80f, PS = -9.40f, PH = 5.62f, PIN = .22f, PD = 4.19f;                                                // porch: front, north and south corner, half width between the piers, set-back of the lintel, depth

struct Wall {               // one wall seen from outside: x to the right, y into the building
    World& w; MeshBuilder& b; Face f;
    Wall(World& w_, vec2 a, vec2 c) : w(w_), b(w_.st), f{{a.x, a.y, 0}, std::atan2(c.y - a.y, c.x - a.x), length(c - a)} { b.frame(f.o, f.yaw); }
    Wall(World& w_, const Face& g) : w(w_), b(w_.st), f(g) { f.o.z = 0; b.frame(f.o, f.yaw); }
    ~Wall() { b.frame({0, 0, 0}); b.tint = {}; }
    void here() { b.frame(f.o, f.yaw); }
    void box(float x0, float x1, float z0, float z1, float proj, Tint t = ST, Mat m = L, float back = .02f, int skip = 8) { b.tint = t; b.box({x0, -proj, z0}, {x1, back, z1}, m, skip); }
    void quad(float x0, float x1, float z0, float z1, Tint t, Mat m, float y = 0) { b.tint = t; b.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, m); }
    void put(const char* n, float x, float y, float z, Tint t = ST, float s = 1) { w.put(n, fp(f, x, y, z), f.yaw, 0, 0, t, s); }
    void pane(float x, float z0, float zt, float hw, float y, bool arch = true) { w.put(arch ? "sp_pane" : "sp_pane_sq", fp(f, x, y, (z0 + zt) / 2), f.yaw, hw, (zt - z0) / 2); }      // window glass from sill to crown
    void sweep(const std::vector<vec2>& p, const std::vector<Prof>& pr, float z, Tint t = ST, Mat m = L) { b.tint = t; b.sweep(p, false, pr, z, m); }      // path in wall coordinates (x, y)
    void run(const std::vector<vec2>& p, const mas::Mould& M, float z, Tint t = ST, Mat m = L) { b.tint = t; mas::run(b, p, false, M, z, m); }              // the same with smooth curves
    // arched moulding between radii r0 and r1, front at y0, back at y1
    void ring(float xc, float zs, float r0, float r1, float y0, float y1, Tint t = ST, Mat m = L, int seg = 24, float a0 = 0, float a1 = PI) {
        b.tint = t; auto P = [&](float r, float a, float y) { return vec3{xc + r * std::cos(a), y, zs + r * std::sin(a)}; };
        for (int s = 0; s < seg; s++) { float u = a0 + (a1 - a0) * s / seg, v = a0 + (a1 - a0) * (s + 1) / seg; b.quad(P(r1, u, y0), P(r1, v, y0), P(r0, v, y0), P(r0, u, y0), m); if (m == B) { Vtx* q = &b.v[b.v.size() - 4]; float rm = (r0 + r1) / 2; for (int k = 0; k < 4; k++) { q[k].u = r0 * 7 + (k < 2 ? r1 - r0 : 0); q[k].v = rm * (k == 0 || k == 3 ? u : v); } }
            if (y1 > y0) { b.quad(P(r1, u, y1), P(r1, v, y1), P(r1, v, y0), P(r1, u, y0), m); b.quad(P(r0, u, y0), P(r0, v, y0), P(r0, v, y1), P(r0, u, y1), m); } }
    }
    // one order of a stepped round-headed reveal: face at depth y between half widths a (outer) and c (inner), then the return back to y2
    void order(float xc, float z0, float zs, float a, float c, float y, float y2, Tint t, Mat m, int seg = 16) {
        ring(xc, zs, c, a, y, y, t, m, seg); b.quad({xc - a, y, z0}, {xc - c, y, z0}, {xc - c, y, zs}, {xc - a, y, zs}, m); b.quad({xc + c, y, z0}, {xc + a, y, z0}, {xc + a, y, zs}, {xc + c, y, zs}, m);
        if (y2 > y) { b.quad({xc - c, y, z0}, {xc - c, y2, z0}, {xc - c, y2, zs}, {xc - c, y, zs}, m); b.quad({xc + c, y2, z0}, {xc + c, y, z0}, {xc + c, y, zs}, {xc + c, y2, zs}, m); for (int s = 0; s < seg; s++) { float u = PI * s / seg, v = PI * (s + 1) / seg; auto P = [&](float k, float q) { return vec3{xc + c * std::cos(k), q, zs + c * std::sin(k)}; }; b.quad(P(u, y), P(v, y), P(v, y2), P(u, y2), m); } }
    }
    void disc(float xc, float zc, float r, float y, Tint t, Mat m, int seg = 28, float a0 = 0, float a1 = 2 * PI) { b.tint = t; for (int s = 0; s < seg; s++) { float a = a0 + (a1 - a0) * s / seg, c = a0 + (a1 - a0) * (s + 1) / seg; b.tri({xc, y, zc}, {xc + r * std::cos(a), y, zc + r * std::sin(a)}, {xc + r * std::cos(c), y, zc + r * std::sin(c)}, m); } }
    void lancet(float xc, float z0, float zs, float r, float y, Tint t, Mat m, int seg = 16) { quad(xc - r, xc + r, z0, zs, t, m, y); disc(xc, zs, r, y, t, m, seg, 0, PI); }      // flat round-headed pane
    void bar(vec2 p, vec2 q, float r, float y, Tint t, Mat m) { b.tint = t; vec2 d = normalize(q - p), n{-d.y * r, d.x * r}; b.quad({p.x - n.x, y, p.y - n.y}, {q.x - n.x, y, q.y - n.y}, {q.x + n.x, y, q.y + n.y}, {p.x + n.x, y, p.y + n.y}, m); }
};
// Stone cut smooth and washed: hardly any run-off on it (the wall shader reads this from the spare byte). From vertex v0 on, joints already drawn stay.
inline void washed(MeshBuilder& b, size_t v0) { for (; v0 < b.v.size(); v0++) { Vtx& q = b.v[v0]; if ((q.mat == L || q.mat == M_MARBLE) && q.ex[3] == 0) q.ex[1] = 77; } }      // plain dressed stone: no joints from the shader, no floor for borders.cpp
// Rain and light keep the upper walls paler than those near the ground: stone and brick lighten from the foot of the blocking course to the height of the eaves (970, drone2 276).
inline void lift(MeshBuilder& b, size_t v0) { for (; v0 < b.v.size(); v0++) { Vtx& q = b.v[v0]; if (q.mat != L && q.mat != B) continue; float f = clampf((q.p.z - 55.0f) / 2.6f, 0, 1); f *= f * (3 - 2 * f) / std::max(f, 1e-3f); const float k[3] = {q.mat == B ? .08f : .14f, q.mat == B ? .12f : .16f, q.mat == B ? .06f : .16f}; for (int e = 0; e < 3; e++) q.c[e] = uint8_t(std::min(255.f, q.c[e] * (1 + k[e] * f))); } }
// A moulded surround round a rectangle, mitred at its corners: (t, p) from the edge outward, t distance from the edge, p how far it stands forward. at(x, z, p) places a point, x right and z up as seen from the front.
struct FP { float t, p; };
template <class F> void surround(MeshBuilder& b, float x0, float x1, float z0, float z1, const std::vector<FP>& f, Mat m, bool foot, F at) {
    for (size_t k = 0; k + 1 < f.size(); k++) { const FP A = f[k], C = f[k + 1]; const float a0 = foot ? z0 - A.t : z0, c0 = foot ? z0 - C.t : z0;
        b.quad(at(x0 - C.t, c0, C.p), at(x0 - A.t, a0, A.p), at(x0 - A.t, z1 + A.t, A.p), at(x0 - C.t, z1 + C.t, C.p), m); b.quad(at(x1 + A.t, a0, A.p), at(x1 + C.t, c0, C.p), at(x1 + C.t, z1 + C.t, C.p), at(x1 + A.t, z1 + A.t, A.p), m);
        b.quad(at(x0 - A.t, z1 + A.t, A.p), at(x1 + A.t, z1 + A.t, A.p), at(x1 + C.t, z1 + C.t, C.p), at(x0 - C.t, z1 + C.t, C.p), m); if (foot) b.quad(at(x0 - C.t, c0, C.p), at(x1 + C.t, c0, C.p), at(x1 + A.t, a0, A.p), at(x0 - A.t, a0, A.p), m); }
}
inline void surround(MeshBuilder& b, float x0, float x1, float z0, float z1, const std::vector<FP>& f, Mat m, bool foot) { surround(b, x0, x1, z0, z1, f, m, foot, [](float x, float z, float p) { return vec3{x, -p, z}; }); }
// a sunk (d > 0) panel in a plane standing p forward: the plane from the outer rectangle to the panel, its moulded edge of width e, its floor
inline void sunkPanel(MeshBuilder& b, float X0, float X1, float Z0, float Z1, float x0, float x1, float z0, float z1, float p, float d, float e, Mat m) {
    b.quad({X0, -p, Z0}, {X1, -p, Z0}, {X1, -p, z0}, {X0, -p, z0}, m); b.quad({X0, -p, z1}, {X1, -p, z1}, {X1, -p, Z1}, {X0, -p, Z1}, m); b.quad({X0, -p, z0}, {x0, -p, z0}, {x0, -p, z1}, {X0, -p, z1}, m); b.quad({x1, -p, z0}, {X1, -p, z0}, {X1, -p, z1}, {x1, -p, z1}, m);
    surround(b, x0 + e, x1 - e, z0 + e, z1 - e, {{0, p - d}, {e * .3f, p - d}, {e * .55f, p - d * .45f}, {e, p - d * .35f}, {e, p}}, m, true); b.quad({x0 + e, d - p, z0 + e}, {x1 - e, d - p, z0 + e}, {x1 - e, d - p, z1 - e}, {x0 + e, d - p, z1 - e}, m);
}
// ---- single bricks laid in patterns, a hair before the wall (b_stpauls_porch.cpp). p0 to p1 runs along the brick, counter-clockwise from the front
void brick(MeshBuilder& b, vec2 p0, vec2 p1, vec2 p2, vec2 p3, float y, Tint t);
void brickRing(MeshBuilder& b, float x, float z, float r0, float r1, float a0, float a1, int n, float y, const std::function<Tint(int)>& t, float j = .004f);
void blackRow(MeshBuilder& b, float x0, float x1, float z, float y, float h = 0);                      // a course of glazed black headers over the wall
void roundel(MeshBuilder& b, float x, float z, float y, bool square, float r = .372f);                  // wheel of black headers round four pale quadrants, or round a white square
void lozenge(MeshBuilder& b, float x, float z, float y, float h = .30f);                                // white square set cornerwise between black and red bricks
void lozengePlain(MeshBuilder& b, float x, float z, float y, float h = .30f);                            // the same without its outer square, a small white tile at each corner (860, 866)
void littleCross(MeshBuilder& b, float x, float z, float y);
void smallDoor(Wall& W, float x, float zf, float dy, Tint t = ST);                                                  // panelled oak door between moulded jambs under its shelf; the wall must be left open
void own(World& w, const char* n, float rad, std::vector<float> dist, std::vector<MeshBuilder> l);
void stoneBand(MeshBuilder& b, const std::vector<vec2>& p, float z = ZB); void stoneCornice(MeshBuilder& b, const std::vector<vec2>& p, float z = ZQ); void blocking(MeshBuilder& b, const std::vector<vec2>& p, float z0, float z1);      // the mouldings that run round the whole church
void porch(World& w); void tintModels(World& w);
}  // namespace chapel
