// Parts of the long brick halls McKim, Mead & White built from 1896 on: Mathematics (first Engineering), and for later use
// its near twins Fayerweather, Havemeyer and Schermerhorn. Every measure is in metres and heights count from the top of the
// stone water table, which is the floor line of the first storey. The numbers were taken from the 1903 Library of Congress
// view of Mathematics (campus side) and that of 1907 (Broadway side) by camera resection on the surveyed corners, 1 px = 2-4 cm,
// and checked against the walk-through video.
//
// A hall is put together from a Spec: walls() makes the masonry of all four sides, openings included; base(), belts(),
// cornice() and roof() run round the whole outline, which steps back between the end pavilions; porchDoric() is the campus
// door. Window surrounds are instanced prototypes named h96_*, made once by kit().
#pragma once
#include "campus.h"
namespace h96 {
struct Bay { float x; char k; };                                          // k: W wide window, P wide with the pediment, N narrow one
struct Sash { int storey; float x; float seed; int shade = 0; };          // fixes one window: storey 0..3, position along the face, the seed of the room behind it, quarters of the glass covered by a blind
struct Spec {
    int bin = 0; float x0 = 0, y0 = 0, x1 = 0, y1 = 0, zf = 47.62f;        // wall planes of the end pavilions; level of the water table top
    float foot[4] = {-7, -3, -3, -7};                                     // how far down the walls go on the S, E, N, W side
    bool street[4] = {true, false, true, true};                           // tall plain base storey below the water table (side towards the street)
    int door = 1;                                                         // side with the frontispiece and the porch; the opposite long side gets the plain stone centre
    float pav = 10.9f, rec = .30f, cen = .05f, cenHalf = 3.70f, pier = 1.06f, pierIn = .99f;       // length of a pavilion, set-back of the wall between, how far the stone centre stands out again, pier widths
    std::vector<Bay> pavBays{{3.30f, 'W'}, {7.62f, 'W'}}, linkBays{{1.55f, 'N'}, {4.23f, 'P'}, {6.90f, 'N'}}, endBays{{3.30f, 'W'}, {5.90f, 'N'}, {8.575f, 'P'}, {11.25f, 'N'}, {13.85f, 'W'}};
    float sill[4] = {0, 5.80f, 11.14f, 16.07f}, high[4] = {3.54f, 3.27f, 2.89f, 1.98f}, wide[4] = {1.71f, 1.60f, 1.49f, 1.30f}, thin[4] = {1.03f, 1.03f, 1.03f, 1.03f};
    float joint0 = .315f, course = .5f, wallTop = 14.82f, attic = 15.95f, eave = 18.46f;           // first joint and course height of the stone, brick top, attic floor, underside of the cornice
    Tint brick{238, 233, 229}, stone{235, 219, 205}, blind{136, 156, 158}, copper{216, 218, 222}, sash{52, 50, 46};      // brick to stone to copper as in the footage
    std::vector<Sash> rooms[4];                                           // rooms[side]
};
constexpr int S = 0, E = 1, N = 2, WE = 3;
inline Face side(const Spec& s, int k) { if (k == S) return {{s.x0, s.y0, s.zf}, 0, s.x1 - s.x0}; if (k == E) return {{s.x1, s.y0, s.zf}, PI / 2, s.y1 - s.y0}; if (k == N) return {{s.x1, s.y1, s.zf}, PI, s.x1 - s.x0}; return {{s.x0, s.y1, s.zf}, -PI / 2, s.y1 - s.y0}; }
inline bool isLong(const Spec& s, int k) { return ((s.y1 - s.y0) > (s.x1 - s.x0)) == (k == E || k == WE); }

// ---- mesh helpers --------------------------------------------------------------------------------------------------------
struct Op { float x, z0, z1, hw; int t = 0; };                            // t: 0 rectangle, 1 round head, 2 circle
// vertical wall in the current frame between x0 and x1 at depth y, with openings and V-shaped joints at the heights in `jt`
inline void wall(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, const std::vector<Op>& op, float rev, Mat m, const std::vector<float>& jt = {}, float g = .024f, float d = .030f) {
    std::vector<float> z{z0, z1}; auto add = [&](float a) { if (a > z0 && a < z1) z.push_back(a); };
    for (float j : jt) { add(j - g); add(j); add(j + g); }
    for (auto& o : op) { add(o.z0); add(o.z1); if (o.t == 1) for (int k = 0; k < 12; k++) add(o.z1 - o.hw + o.hw * std::sin(PI / 2 * k / 12)); if (o.t == 2) for (int k = 1; k < 16; k++) add((o.z0 + o.z1) / 2 - o.hw * std::cos(PI * k / 16)); }
    std::sort(z.begin(), z.end()); std::vector<float> q; for (float f : z) if (q.empty() || f - q.back() > .002f) q.push_back(f);
    auto half = [](const Op& o, float zz) { if (!o.t) return o.hw; float c = o.t == 2 ? (o.z0 + o.z1) / 2 : o.z1 - o.hw; if (o.t == 1 && zz < c) return o.hw; float t = (zz - c) / o.hw; return o.hw * std::sqrt(std::max(0.f, 1 - t * t)); };
    auto dep = [&](float zz) { for (float j : jt) { float t = std::fabs(zz - j) / g; if (t < 1) return y + d * (1 - t); } return y; };
    for (size_t k = 0; k + 1 < q.size(); k++) {
        float a = q[k], c = q[k + 1], mid = (a + c) / 2, ya = dep(a), yc = dep(c), l0 = x0, l1 = x0; std::vector<const Op*> act; for (auto& o : op) if (o.z0 < mid && o.z1 > mid) act.push_back(&o); std::sort(act.begin(), act.end(), [](auto* p, auto* r) { return p->x < r->x; });
        auto seg = [&](float r0, float r1) { if (r0 - l0 > 1e-3f || r1 - l1 > 1e-3f) b.quad({l0, ya, a}, {r0, ya, a}, {r1, yc, c}, {l1, yc, c}, m); };
        for (auto* o : act) { float h0 = half(*o, a), h1 = half(*o, c); seg(o->x - h0, o->x - h1); l0 = o->x + h0; l1 = o->x + h1; if (rev > 0) { b.quad({o->x - h0, ya, a}, {o->x - h0, y + rev, a}, {o->x - h1, y + rev, c}, {o->x - h1, yc, c}, m); b.quad({l0, y + rev, a}, {l0, ya, a}, {l1, yc, c}, {l1, y + rev, c}, m); } }
        seg(x1, x1);
    }
    if (rev > 0) for (auto& o : op) if (o.t != 2) { b.quad({o.x - o.hw, y, o.z0}, {o.x + o.hw, y, o.z0}, {o.x + o.hw, y + rev, o.z0}, {o.x - o.hw, y + rev, o.z0}, m); if (!o.t) b.quad({o.x - o.hw, y + rev, o.z1}, {o.x + o.hw, y + rev, o.z1}, {o.x + o.hw, y, o.z1}, {o.x - o.hw, y, o.z1}, m); }
}
// moulding along a path without end caps; the outside is on the right of the path
inline void run(MeshBuilder& b, const std::vector<vec2>& P, bool closed, const std::vector<Prof>& pr, float z, Mat m) {
    int n = int(P.size()); auto nr = [&](int a, int c) { vec2 d = normalize(P[c] - P[a]); return vec2{d.y, -d.x}; }; std::vector<vec2> M(n);
    for (int k = 0; k < n; k++) { vec2 a = closed || k ? nr((k + n - 1) % n, k) : nr(k, k + 1), c = closed || k + 1 < n ? nr(k, (k + 1) % n) : a, h = normalize(a + c); M[k] = h * (1 / std::max(.3f, dot(h, a))); }
    for (int k = 0; k < (closed ? n : n - 1); k++) { int e = (k + 1) % n; auto at = [&](int i, const Prof& f) { return vec3{P[i].x + M[i].x * f.o, P[i].y + M[i].y * f.o, z + f.z}; }; for (size_t q = 0; q + 1 < pr.size(); q++) b.quad(at(k, pr[q]), at(e, pr[q]), at(e, pr[q + 1]), at(k, pr[q + 1]), m); }
}
// front-facing prism: outline (x, z) counter-clockwise seen from outside, bevelled towards the front
inline void prism(MeshBuilder& b, const std::vector<vec2>& p, float yf, float yb, float bev, Mat m) {
    int n = int(p.size()); std::vector<vec2> q(n); for (int k = 0; k < n; k++) { vec2 a = normalize(p[k] - p[(k + n - 1) % n]), c = normalize(p[(k + 1) % n] - p[k]); vec2 na{a.y, -a.x}, nc{c.y, -c.x}, h = na + nc; float l = dot(h, h) / 2; q[k] = p[k] - h * (bev / std::max(l, .3f)); }
    std::vector<vec3> f; for (auto& v : q) f.push_back({v.x, yf, v.y}); b.poly(f, m);
    for (int k = 0; k < n; k++) { int e = (k + 1) % n; float y1 = yf + bev; if (bev > 0) b.quad({p[k].x, y1, p[k].y}, {p[e].x, y1, p[e].y}, {q[e].x, yf, q[e].y}, {q[k].x, yf, q[k].y}, m); b.quad({p[k].x, yb, p[k].y}, {p[e].x, yb, p[e].y}, {p[e].x, y1, p[e].y}, {p[k].x, y1, p[k].y}, m); }
}
// moulding round a rectangular opening, open at the foot; prof: (distance from the opening, projection)
inline void frameOf(MeshBuilder& b, float hw, float h, const std::vector<vec2>& pr, Mat m, float zb = 0) {
    for (size_t q = 0; q + 1 < pr.size(); q++) { float o0 = pr[q].x, o1 = pr[q + 1].x, y0 = -pr[q].y, y1 = -pr[q + 1].y;
        b.quad({-hw - o1, y1, zb}, {-hw - o0, y0, zb}, {-hw - o0, y0, h + o0}, {-hw - o1, y1, h + o1}, m); b.quad({hw + o0, y0, zb}, {hw + o1, y1, zb}, {hw + o1, y1, h + o1}, {hw + o0, y0, h + o0}, m); b.quad({-hw - o0, y0, h + o0}, {hw + o0, y0, h + o0}, {hw + o1, y1, h + o1}, {-hw - o1, y1, h + o1}, m); }
}
// ring round (0, z) in the wall plane, a0..a1 measured from +x; prof: (radius, projection), inner edge first
inline void ringOf(MeshBuilder& b, float z, const std::vector<vec2>& pr, int seg, Mat m, float a0 = 0, float a1 = 2 * PI) {
    for (int k = 0; k < seg; k++) { float t0 = a0 + (a1 - a0) * k / seg, t1 = a0 + (a1 - a0) * (k + 1) / seg; vec2 u{std::cos(t0), std::sin(t0)}, v{std::cos(t1), std::sin(t1)}; for (size_t q = 0; q + 1 < pr.size(); q++) b.quad({u.x * pr[q].x, -pr[q].y, z + u.y * pr[q].x}, {u.x * pr[q + 1].x, -pr[q + 1].y, z + u.y * pr[q + 1].x}, {v.x * pr[q + 1].x, -pr[q + 1].y, z + v.y * pr[q + 1].x}, {v.x * pr[q].x, -pr[q].y, z + v.y * pr[q].x}, m); }
}
// a shelf-like stone moulding on the wall with returned ends: prof (projection, height) bottom to top
inline void ledge(MeshBuilder& b, float x0, float x1, const std::vector<Prof>& pr, Mat m, float y = 0) { run(b, {{x0, y + .04f}, {x0, y}, {x1, y}, {x1, y + .04f}}, false, pr, 0, m); b.quad({x0 - pr.back().o, y - pr.back().o, pr.back().z}, {x1 + pr.back().o, y - pr.back().o, pr.back().z}, {x1 + pr.back().o, y + .02f, pr.back().z}, {x0 - pr.back().o, y + .02f, pr.back().z}, m); }

// ---- prototypes ----------------------------------------------------------------------------------------------------------
inline void proto(World& w, const std::string& nm, const std::function<void(MeshBuilder&, int)>& f, float d0 = 34, float d1 = 1e9f, float d2 = 1e9f, bool shadow = true) {
    if (w.proto(nm) >= 0) return; Proto p; p.name = nm; p.nlod = d1 > 1e8f ? 2 : 3; p.dist[0] = d0; p.dist[1] = d1; p.dist[2] = d2; p.shadow = shadow; p.radius = 3;
    for (int l = 0; l < p.nlod; l++) { MeshBuilder b; f(b, l); for (auto& v : b.v) { v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = v.mat == M_GLASS ? 0 : 255; v.ex[2] = 255; v.ex[3] = 0; } p.lod[l].v = b.v; p.lod[l].i = b.i; } w.addProto(std::move(p));
}
inline std::vector<vec2> archi(float o, float back, bool fine) { return fine ? std::vector<vec2>{{0, -back}, {0, .015f}, {o * .27f, .015f}, {o * .27f, .032f}, {o * .58f, .032f}, {o * .58f, .050f}, {o * .76f, .055f}, {o * .84f, .080f}, {o * .93f, .100f}, {o, .102f}, {o, 0}} : std::vector<vec2>{{0, -back}, {0, .02f}, {o * .76f, .05f}, {o, .10f}, {o, 0}}; }
inline const std::vector<Prof>& sillProf() { static const std::vector<Prof> p{{0, -.29f}, {.075f, -.29f}, {.085f, -.20f}, {.115f, -.17f}, {.145f, -.15f}, {.150f, -.05f}, {.135f, -.03f}}; return p; }
inline void sillWith(MeshBuilder& b, float half, bool fine) { ledge(b, -half + .145f, half - .145f, fine ? sillProf() : std::vector<Prof>{{0, -.29f}, {.10f, -.29f}, {.145f, -.15f}, {.14f, -.03f}}, M_LIMESTONE); for (int s = -1; s <= 1; s += 2) { float x = s * (half - .34f); b.box({x - .22f, -.085f, -.38f}, {x + .22f, .02f, -.29f}, M_LIMESTONE, 8 | 32); if (fine) b.box({x - .17f, -.06f, -.45f}, {x + .17f, .02f, -.38f}, M_LIMESTONE, 8 | 32); } }
inline void slab(MeshBuilder& b, float hw, float low = .05f) { b.box({-hw - .01f, -.01f, -low}, {hw + .01f, .27f, .006f}, M_LIMESTONE, 8 | 16 | 1 | 2); }
inline void segPediment(MeshBuilder& b, float z, float half, float rise, bool fine) {                                         // cornice slab, arched moulding and a sunk field for the carving
    ledge(b, -half + .26f, half - .26f, {{0, z - .17f}, {.06f, z - .15f}, {.08f, z - .09f}, {.22f, z - .07f}, {.23f, z}, {.26f, z + .02f}}, M_LIMESTONE); float R = (half * half + rise * rise) / (2 * rise), zc = z + .02f + rise - R, a = std::asin(half / R); int n = fine ? 18 : 7; const float t = .19f;
    for (int k = 0; k < n; k++) { float t0 = -a + 2 * a * k / n, t1 = -a + 2 * a * (k + 1) / n; auto P = [&](float th, float r, float y) { return vec3{std::sin(th) * r, y, std::max(z + .02f, zc + std::cos(th) * r)}; }; const float r[4] = {R - t, R - t * .55f, R - t * .5f, R}, y[4] = {-.12f, -.16f, -.24f, -.27f}; b.quad(P(t0, r[0], .0f), P(t1, r[0], .0f), P(t1, r[0], y[0]), P(t0, r[0], y[0]), M_LIMESTONE); for (int q = 0; q < 3; q++) b.quad(P(t0, r[q], y[q]), P(t1, r[q], y[q]), P(t1, r[q + 1], y[q + 1]), P(t0, r[q + 1], y[q + 1]), M_LIMESTONE); b.quad(P(t0, R, -.27f), P(t1, R, -.27f), P(t1, R, .02f), P(t0, R, .02f), M_LIMESTONE); vec3 a0 = P(t0, r[0], -.05f), a1 = P(t1, r[0], -.05f); b.quad({a0.x, -.05f, z + .01f}, {a1.x, -.05f, z + .01f}, a1, a0, M_LIMESTONE); }
}
inline std::string key(const char* a, int st) { return std::string("h96_") + a + char('1' + st); }
inline void kit(World& w, const Spec& s) {
    const Mat L = M_LIMESTONE;
    {   // first storey: blocks with rounded edges beside the window, five wedge stones over it
        float hw = s.wide[0] / 2, H = s.high[0]; proto(w, key("W", 0), [&](MeshBuilder& b, int l) {
            float in = hw + .085f, o = hw + .625f, top = H + .60f; float bv = l ? 0 : .035f; b.box({-in, -.02f, 0}, {-hw, .25f, H}, L, 8 | 1 | 16); b.box({hw, -.02f, 0}, {in, .25f, H}, L, 8 | 2 | 16);
            for (int e = -1; e <= 1; e += 2) { auto blk = [&](float z0, float z1, float p, float bevel) { float a = e < 0 ? -o : in, c = e < 0 ? -in : o; prism(b, {{a, z0}, {c, z0}, {c, z1}, {a, z1}}, -p, .02f, bevel, L); }; blk(0, .315f, .115f, 0); for (int k = 0; k < 6; k++) blk(.325f + k * .5f, .315f + (k + 1) * .5f - .012f, .12f, bv); }
            slab(b, hw); if (!l) for (int e = -1; e <= 1; e += 2) b.box({e < 0 ? -o + .02f : in, -.075f, .3f}, {e < 0 ? -in : o - .02f, .02f, H - .18f}, L, 8 | 16 | 32);
            auto rib = [&](float xb, float z) { return xb * (z - 2.18f) / (H - 2.18f); }; const float xs[4] = {.19f, .52f, hw, 0}; float g = .006f;
            for (int e = -1; e <= 1; e += 2) { auto P = [&](std::vector<vec2> p) { for (auto& v : p) v.x *= e; if (e < 0) std::reverse(p.begin(), p.end()); return p; };
                prism(b, P({{xs[0] + g, H}, {xs[1] - g, H}, {rib(xs[1], top) - g, top}, {rib(xs[0], top) + g, top}}), -.12f, .25f, bv, L); prism(b, P({{xs[1] + g, H}, {hw, H}, {rib(hw, top) - g, top}, {rib(xs[1], top) + g, top}}), -.12f, .25f, bv, L);
                prism(b, P({{in, 3.327f}, {o, 3.327f}, {o, top}, {rib(hw, top) + g, top}, {in, H + .12f}}), -.12f, .02f, bv, L); }
            prism(b, {{-.185f, H + .03f}, {.185f, H + .03f}, {.285f, H + .85f}, {-.285f, H + .85f}}, -.19f, .25f, l ? 0 : .04f, L); });
    }
    for (int t = 0; t < 4; t++) {       // narrow windows: plain moulded architrave, with a sill on brackets above the first storey
        float hw = s.thin[t] / 2, H = s.high[t], o = t == 3 ? .385f : .375f; proto(w, key("N", t), [&, hw, H, o, t](MeshBuilder& b, int l) { frameOf(b, hw, H, archi(o, .25f, !l), L, t == 3 ? -.12f : 0); slab(b, hw, t == 3 ? .13f : .05f); if (t == 1 || t == 2) sillWith(b, hw + .47f, !l); });
    }
    proto(w, key("W", 1), [&](MeshBuilder& b, int l) { float hw = s.wide[1] / 2, H = s.high[1]; frameOf(b, hw, H, archi(.44f, .25f, !l), L); slab(b, hw); sillWith(b, 1.34f, !l); prism(b, {{-.225f, H - .0f}, {.225f, H - .0f}, {.33f, H + .78f}, {-.33f, H + .78f}}, -.17f, .02f, l ? 0 : .02f, L); if (!l) prism(b, {{-.15f, H - .0f}, {.15f, H - .0f}, {.225f, H + .78f}, {-.225f, H + .78f}}, -.215f, -.16f, .015f, L); });
    auto third = [&](MeshBuilder& b, int l) { float hw = s.wide[2] / 2, H = s.high[2]; frameOf(b, hw, H, archi(.375f, .25f, !l), L); slab(b, hw); sillWith(b, 1.20f, !l); };
    proto(w, key("W", 2), [&](MeshBuilder& b, int l) { third(b, l); float H = s.high[2]; b.box({-1.12f, -.045f, H + .375f}, {1.12f, .02f, H + .83f}, L, 8 | 16 | 32); ledge(b, -1.12f, 1.12f, l ? std::vector<Prof>{{.04f, H + .77f}, {.24f, H + .91f}, {.24f, H + 1.03f}} : std::vector<Prof>{{.03f, H + .75f}, {.07f, H + .79f}, {.09f, H + .85f}, {.20f, H + .87f}, {.21f, H + .97f}, {.24f, H + 1.01f}, {.24f, H + 1.03f}}, L); });
    proto(w, key("C", 2), [&](MeshBuilder& b, int l) { third(b, l); });
    proto(w, key("P", 2), [&](MeshBuilder& b, int l) { third(b, l); float H = s.high[2]; std::vector<Prof> p; int n = l ? 3 : 7; for (int k = 0; k <= n; k++) { float a = PI * k / n; p.push_back({.045f + .055f * std::sin(a), H + .43f + .13f * (1 - std::cos(a))}); } run(b, {{-1.03f, .04f}, {-1.03f, 0}, {1.03f, 0}, {1.03f, .04f}}, false, p, 0, L); segPediment(b, H + .97f, 1.31f, .61f, !l); });
    proto(w, key("W", 3), [&](MeshBuilder& b, int l) { frameOf(b, s.wide[3] / 2, s.high[3], archi(.415f, .25f, !l), L, -.12f); slab(b, s.wide[3] / 2, .13f); });
    proto(w, "h96_round", [&](MeshBuilder& b, int l) { ringOf(b, 0, l ? std::vector<vec2>{{.62f, -.25f}, {.62f, .05f}, {.72f, .11f}, {.89f, .10f}, {.90f, -.02f}} : std::vector<vec2>{{.56f, -.25f}, {.60f, -.03f}, {.63f, .03f}, {.68f, .05f}, {.70f, .09f}, {.76f, .125f}, {.82f, .125f}, {.87f, .10f}, {.90f, .05f}, {.90f, -.06f}}, l ? 16 : 40, L); });
    if (w.proto("h96_eye") < 0) {       // round sash, stretched like the other windows so that the room behind it is drawn the same way
        Proto p; p.name = "h96_eye"; p.nlod = 1; p.shadow = false; p.radius = 1; MeshBuilder b; ringOf(b, 0, {{.86f, -.02f}, {.88f, .02f}, {1.f, .02f}}, 24, M_SASH); b.quad({-1, 0, -.03f}, {1, 0, -.03f}, {1, 0, .03f}, {-1, 0, .03f}, M_SASH); ringOf(b, 0, {{0, -.02f}, {.88f, -.02f}}, 24, M_GLASS); for (auto& v : b.v) { v.u = v.p.x; v.v = v.p.z; v.p.x = v.p.z = 0; v.ex[0] = 128; v.ex[1] = v.mat == M_GLASS ? 0 : 255; v.ex[2] = 255; v.ex[3] = 0; } p.lod[0].v = b.v; p.lod[0].i = b.i; w.addProto(std::move(p));
    }
    for (int c = 1; c <= 4; c++) if (w.proto("h96_shade" + std::to_string(c)) < 0) {                          // pale blind right behind the glass of win_dh, c quarters of the way down
        Proto p; p.name = "h96_shade" + std::to_string(c); p.nlod = 1; p.shadow = false; p.radius = 2; MeshBuilder b; auto pane = [&](float z0, float o0, float z1, float o1, float y) { uint32_t n = uint32_t(b.v.size()); b.quad({-1, y, 0}, {1, y, 0}, {1, y, 1}, {-1, y, 1}, M_PAINT); for (uint32_t i = n; i < b.v.size(); i++) { auto& v = b.v[i]; bool up = v.p.z > .5f; v.u = v.p.x; v.v = up ? z1 : z0; v.p.x *= -.105f; v.p.z = up ? o1 : o0; v.ex[0] = 128; v.ex[1] = 255; v.ex[2] = 255; v.ex[3] = 0; } };
        pane(c > 1 ? 0.f : .5f, c > 1 ? .025f : 0.f, 1, -.105f, -.012f); if (c > 2) pane(c == 4 ? -1.f : -.5f, c == 4 ? .105f : 0.f, 0, -.025f, .022f); p.lod[0].v = b.v; p.lod[0].i = b.i; w.addProto(std::move(p));
    }
    proto(w, "h96_block", [&](MeshBuilder& b, int l) { b.box({-.16f, -.40f, .20f}, {.16f, .10f, .33f}, L, 8 | 32); if (!l) b.box({-.175f, -.415f, .28f}, {.175f, .10f, .33f}, L, 8 | 32); b.box({-.125f, -.29f, 0}, {.125f, .10f, .20f}, L, 8 | 32); }, 40);      // bracket of the main cornice
    proto(w, "h96_grille", [&](MeshBuilder& b, int l) { float hw = .97f, h = 1.37f; for (int k = 0; k <= 3; k++) b.box({-hw + k * hw * 2 / 3 - .02f, -.03f, 0}, {-hw + k * hw * 2 / 3 + .02f, .03f, h}, M_IRON, 8); for (int k = 0; k <= 2; k++) b.box({-hw, -.03f, k * h / 2 - .02f}, {hw, .03f, k * h / 2 + .02f}, M_IRON, 8); for (int i = 0; i < 3; i++) for (int j = 0; j < 2; j++) { vec3 c{-hw + (i + .5f) * hw * 2 / 3, 0, (j + .5f) * h / 2}; float a = hw / 3, e = h / 4; for (int q = 0; q < 4; q++) { vec3 d = q == 0 ? vec3{a, 0, e} : q == 1 ? vec3{a, 0, -e} : q == 2 ? vec3{a, 0, 0} : vec3{0, 0, e}; b.cyl(c - d, c + d, .014f, .014f, l ? 3 : 5, M_IRON, false); } if (!l) b.sphere(c, {.035f, .03f, .035f}, 6, M_IRON); } }, 25);
}

// ---- masonry ---------------------------------------------------------------------------------------------------------------
inline std::vector<vec2> sideLine(const Spec& s, int k, bool centre) {    // plan of one side in its own frame: x along the wall, y inwards
    float L = side(s, k).len, m = L / 2, c = s.cenHalf, r = s.rec, q = r - s.cen; if (!isLong(s, k)) return {{0, 0}, {L, 0}};
    if (!centre) return {{0, 0}, {s.pav, 0}, {s.pav, r}, {L - s.pav, r}, {L - s.pav, 0}, {L, 0}}; return {{0, 0}, {s.pav, 0}, {s.pav, r}, {m - c, r}, {m - c, q}, {m + c, q}, {m + c, r}, {L - s.pav, r}, {L - s.pav, 0}, {L, 0}};
}
inline std::vector<vec2> outline(const Spec& s, bool centre) { std::vector<vec2> r; for (int k = 0; k < 4; k++) { auto q = facePath(side(s, k), sideLine(s, k, centre)).p; r.insert(r.end(), q.begin(), q.end() - 1); } return r; }
// seeds of rooms without a blind of their own (hash of the glass shader between .6 and .87), from the least to the most often lit
inline float clearRoom(float r) { static const float q[32] = {.5349f, .5249f, .6425f, .3462f, .6008f, .7789f, .3857f, .5936f, .3724f, .6930f, .2618f, .4745f, .3208f, .8028f, .0515f, .2853f, .8719f, .8929f, .1775f, .3837f, .1255f, .7139f, .5055f, .6522f, .1529f, .4261f, .3624f, .5199f, .6424f, .3792f, .2846f, .1276f}; return q[std::min(31, int(r * 32))]; }
inline void sashAt(World& w, const Spec& s, const Face& f, int k, int st, float x, float y, float z0, float hw, float h, Rng& r, const char* nm = "win_dh") { float sd = clearRoom(r.f()), v = r.f(); int c = v < .52f ? 0 : v < .62f ? 1 : v < .80f ? 2 : v < .90f ? 3 : 4; for (auto& q : s.rooms[k]) if (q.storey == st && std::fabs(q.x - x) < .3f) { sd = q.seed; c = q.shade; }
    vec3 p = fp(f, x, y + .20f, s.zf + z0 + h / 2); w.put(nm, p, f.yaw, hw, h / 2, s.sash, 1, sd); if (c && !strcmp(nm, "win_dh")) w.put(std::string("h96_shade") + char('0' + c), p, f.yaw, hw, h / 2, s.blind); }
inline std::vector<float> joints(const Spec& s, float z1) { std::vector<float> j; for (float z = s.joint0; z < z1 - .1f; z += s.course) j.push_back(z); return j; }
// brick field with its windows, from the water table to the cornice
inline void brickField(World& w, const Spec& s, int k, float a, float b1, float y, const std::vector<Bay>& bays, Rng& rng) {
    Face f = side(s, k); MeshBuilder& b = w.st; std::vector<Op> op, at; auto fr = [&] { b.frame(f.o, f.yaw); };
    for (auto& q : bays) { bool thin = q.k == 'N'; for (int t = 0; t < 4; t++) {
            float x = a + q.x, hw = (thin ? s.thin[t] : s.wide[t]) / 2, rz = s.sill[3] + 1.05f;
            if (t == 3 && q.k == 'P') { at.push_back({x, rz - .60f, rz + .60f, .60f, 2}); w.put("h96_round", fp(f, x, y + .05f, s.zf + rz), f.yaw, 0, 0, s.stone); sashAt(w, s, f, k, t, x, y + .04f, rz - .58f, .58f, 1.16f, rng, "h96_eye"); continue; }
            (t == 3 ? at : op).push_back({x, s.sill[t], s.sill[t] + s.high[t] + .02f, hw + .02f, 0}); sashAt(w, s, f, k, t, x, y, s.sill[t], hw, s.high[t], rng);
            w.put(key(thin ? "N" : q.k == 'P' && t == 2 ? "P" : "W", t), fp(f, x, y, s.zf + s.sill[t]), f.yaw, 0, 0, s.stone); if (q.k == 'P' && t == 2) w.put("h96_lunette", fp(f, x, y - .05f, s.zf + s.sill[2] + s.high[2] + 1.f), f.yaw, 0, 0, s.stone); } }
    fr(); b.tint = s.brick; wall(b, a, b1, 0, s.wallTop, y, op, .26f, M_BRICK_HALL);
    // attic: the wall between two window frames is sunk in two steps
    std::vector<Op> sunk; for (size_t q = 0; q <= bays.size(); q++) { auto edge = [&](size_t i) { return bays[i].k == 'P' ? 0.f : (bays[i].k == 'N' ? s.thin[3] : s.wide[3]) / 2 + .40f; }; if (q && q < bays.size() && (bays[q].k == 'P' || bays[q - 1].k == 'P')) { if (bays[q].k == 'P') { float l = a + bays[q - 1].x + edge(q - 1), r = a + bays[q + 1].x - edge(q + 1); sunk.push_back({(l + r) / 2, s.attic + .29f, s.eave - .36f, (r - l) / 2 - .17f, 0}); } continue; }
        float l = q ? a + bays[q - 1].x + edge(q - 1) : a, r = q < bays.size() ? a + bays[q].x - edge(q) : b1; if (r - l > .95f) sunk.push_back({(l + r) / 2, s.attic + .29f, s.eave - .36f, (r - l) / 2 - .24f, 0}); }
    std::vector<Op> flat = sunk; for (auto& o : at) if (!o.t) flat.push_back(o); wall(b, a, b1, s.attic, s.eave, y, flat, .045f, M_BRICK_HALL); for (auto& o : at) if (!o.t) { float v = .26f; b.quad({o.x - o.hw, y, o.z0}, {o.x - o.hw, y + v, o.z0}, {o.x - o.hw, y + v, o.z1}, {o.x - o.hw, y, o.z1}, M_BRICK_HALL); b.quad({o.x + o.hw, y + v, o.z0}, {o.x + o.hw, y, o.z0}, {o.x + o.hw, y, o.z1}, {o.x + o.hw, y + v, o.z1}, M_BRICK_HALL); }
    for (auto& o : sunk) { Op in{o.x, o.z0 + .15f, o.z1 - .15f, o.hw - .16f, 0}; std::vector<Op> r; for (auto& q : at) if (q.t && std::fabs(q.x - o.x) < o.hw) r.push_back(q); wall(b, o.x - o.hw, o.x + o.hw, o.z0, o.z1, y + .045f, {in}, .045f, M_BRICK_HALL); wall(b, in.x - in.hw, in.x + in.hw, in.z0, in.z1, y + .09f, r, r.empty() ? 0 : .2f, M_BRICK_HALL); }
    b.tint = {}; b.frame({0, 0, 0});
}
// smooth stone pier with V joints, bent round whatever corner its plan has; the carved slab stands on it in the attic
inline void pier(World& w, const Spec& s, const std::vector<vec2>& path, float out = .035f) {
    std::vector<Prof> p{{out + .02f, 0}, {out + .02f, s.joint0 - .03f}, {out - .025f, s.joint0}}; auto j = joints(s, s.wallTop); for (size_t k = 0; k < j.size(); k++) { p.push_back({out, j[k] + .024f}); float n = k + 1 < j.size() ? j[k + 1] : s.wallTop + .05f; p.push_back({out, n - .024f}); p.push_back({out - .028f, n}); }
    w.st.frame({0, 0, s.zf}); w.st.tint = s.stone; run(w.st, path, false, p, 0, M_LIMESTONE); w.st.tint = {}; w.st.frame({0, 0, 0});
}
inline void piers(World& w, const Spec& s) {
    for (int k = 0; k < 4; k++) {
        Face f = side(s, k), g = side(s, (k + 1) % 4); auto P = [](const Face& a, float x, float y) { vec3 q = fp(a, x, y, 0); return vec2{q.x, q.y}; }; pier(w, s, {P(f, f.len - s.pier, .06f), P(f, f.len - s.pier, 0), P(f, f.len, 0), P(g, s.pier, 0), P(g, s.pier, .06f)});
        w.put("h96_carving", fp(f, f.len - .515f, 0, s.zf + s.attic + .05f), f.yaw, 0, 0, s.stone); w.put("h96_carving", fp(f, .515f, 0, s.zf + s.attic + .05f), f.yaw, 0, 0, s.stone); if (!isLong(s, k)) continue;
        pier(w, s, {P(f, s.pav - s.pierIn, .06f), P(f, s.pav - s.pierIn, 0), P(f, s.pav, 0), P(f, s.pav, s.rec)}); pier(w, s, {P(f, f.len - s.pav, s.rec), P(f, f.len - s.pav, 0), P(f, f.len - s.pav + s.pierIn, 0), P(f, f.len - s.pav + s.pierIn, .06f)});
        for (float x : {s.pav - .50f, f.len - s.pav + .50f}) w.put("h96_carving", fp(f, x, 0, s.zf + s.attic + .05f), f.yaw, 0, 0, s.stone); w.st.frame(f.o, f.yaw); w.st.tint = s.brick; for (int e = 0; e < 2; e++) { float x = e ? f.len - s.pav : s.pav; if (e) w.st.quad({x, s.rec, s.attic}, {x, 0, s.attic}, {x, 0, s.eave}, {x, s.rec, s.eave}, M_BRICK_HALL); else w.st.quad({x, 0, s.attic}, {x, s.rec, s.attic}, {x, s.rec, s.eave}, {x, 0, s.eave}, M_BRICK_HALL); } w.st.tint = {}; w.st.frame({0, 0, 0});
    }
}
// stone centre of the campus front: a tall arch over the porch with a brick back, a pedimented window and a blank tablet
inline void frontispiece(World& w, const Spec& s, int k, Rng& rng) {
    Face f = side(s, k); float m = f.len / 2, y = s.rec - s.cen; MeshBuilder& b = w.st; auto fr = [&] { b.frame(fp(f, m, y, s.zf), f.yaw); }; auto J = joints(s, s.wallTop); const Mat L = M_LIMESTONE; Tint st = s.stone; auto put = [&](const char* n, float x, float yy, float z, float sc = 1) { w.put(n, fp(f, m + x, y + yy, s.zf + z), f.yaw, 0, 0, st, sc); };
    const float ar = 1.77f, spring = 12.12f, floor = 5.86f; fr(); b.tint = st; wall(b, -s.cenHalf, -2.735f, 0, s.wallTop, 0, {}, 0, L, J); wall(b, 2.735f, s.cenHalf, 0, s.wallTop, 0, {}, 0, L, J); wall(b, -2.735f, -2.705f, 0, s.wallTop, .03f, {}, 0, L); wall(b, 2.705f, 2.735f, 0, s.wallTop, .03f, {}, 0, L); wall(b, -2.705f, 2.705f, 0, s.wallTop, 0, {{0, floor, spring + ar, ar, 1}}, .30f, L, J);
    b.quad({-s.cenHalf, s.cen, 0}, {-s.cenHalf, 0, 0}, {-s.cenHalf, 0, s.wallTop}, {-s.cenHalf, s.cen, s.wallTop}, L); b.quad({s.cenHalf, 0, 0}, {s.cenHalf, s.cen, 0}, {s.cenHalf, s.cen, s.wallTop}, {s.cenHalf, 0, s.wallTop}, L);
    for (int e = -1; e <= 1; e += 2) { float a = e < 0 ? -2.36f : 1.79f, c = a + .57f; b.box({a, -.07f, floor}, {c, .02f, 11.62f}, L, 8 | 16 | 32); b.box({a + .13f, -.085f, floor + .5f}, {c - .13f, -.07f, 11.45f}, L, 8 | 16 | 32); auto lg = [&](float z, std::vector<Prof> p) { for (auto& q : p) q.z += z; ledge(b, a, c, p, L, -.07f); }; b.box({a, -.07f, 11.62f}, {c, .02f, spring}, L, 8 | 16 | 32); lg(11.52f, {{0, 0}, {.03f, .01f}, {.03f, .05f}, {0, .06f}}); lg(11.90f, {{0, 0}, {.05f, .04f}, {.05f, .09f}, {.10f, .11f}, {.10f, .19f}, {.08f, .22f}}); for (float x : {a + .16f, c - .16f}) b.sphere({x, -.07f, 11.76f}, {.06f, .03f, .06f}, 8, L); }
    ringOf(b, spring, {{ar, 0}, {ar, .05f}, {ar + .14f, .05f}, {ar + .14f, .075f}, {ar + .36f, .075f}, {ar + .40f, .11f}, {ar + .52f, .14f}, {ar + .59f, .15f}, {ar + .59f, 0}}, 32, L, 0, PI);
    b.tint = s.brick; float wy = .28f, hw = .80f, z0 = floor + .15f, H = 10.67f - z0; wall(b, -ar - .05f, ar + .05f, floor - .1f, spring + ar + .05f, wy, {{0, z0, z0 + H, hw, 0}}, .22f, M_BRICK_HALL); b.tint = st; b.frame(fp(f, m, y + wy, s.zf + z0), f.yaw); frameOf(b, hw, H, archi(.335f, .22f, true), L); fr();
    b.box({-1.14f, wy - .05f, 11.0f}, {1.14f, wy, 11.62f}, L, 8 | 16 | 32); for (int q = -8; q <= 8; q++) b.box({q * .13f - .04f, wy - .17f, 11.60f}, {q * .13f + .04f, wy - .05f, 11.72f}, L, 8 | 32); ledge(b, -ar + .30f, ar - .30f, {{.02f, 11.72f}, {.10f, 11.74f}, {.12f, 11.80f}, {.38f, 11.82f}, {.38f, 11.92f}, {.42f, 11.95f}, {.47f, 12.04f}, {.47f, 12.07f}}, L, wy); b.box({-1.2f, wy - .30f, 12.07f}, {1.2f, wy, 12.20f}, L, 8 | 16);
    for (int e = -1; e <= 1; e += 2) w.put("h96_console", fp(f, m + e * 1.35f, y + wy, s.zf + 11.72f), f.yaw, 0, 0, st);
    prism(b, {{-1.08f, 12.70f}, {1.08f, 12.70f}, {1.08f, 12.86f}, {1.03f, 12.86f}, {1.03f, 13.38f}, {1.08f, 13.38f}, {1.08f, 13.54f}, {-1.08f, 13.54f}, {-1.08f, 13.38f}, {-1.03f, 13.38f}, {-1.03f, 12.86f}, {-1.08f, 12.86f}}, wy - .10f, wy, .03f, L); prism(b, {{-.92f, 12.84f}, {.92f, 12.84f}, {.92f, 13.40f}, {-.92f, 13.40f}}, wy - .125f, wy - .10f, .02f, L);
    put("h96_shield", 0, .0f, 13.90f); sashAt(w, s, f, k, 1, m, y + wy - .02f, z0, hw, H * .74f, rng); w.put("win_dh", fp(f, m, y + wy + .17f, s.zf + z0 + H * .875f), f.yaw, hw, H * .125f, s.sash, 1, rng.f());
    // attic over the arch: three plain openings in brick between two carved piers
    b.tint = s.brick; std::vector<Op> op{{-1.735f, s.sill[3], s.sill[3] + s.high[3], .35f, 0}, {0, s.sill[3], s.sill[3] + s.high[3], .765f, 0}, {1.735f, s.sill[3], s.sill[3] + s.high[3], .35f, 0}}; wall(b, -s.cenHalf, s.cenHalf, s.attic, s.eave, s.cen * .5f, op, .26f, M_BRICK_HALL); for (auto& o : op) sashAt(w, s, f, k, 3, m + o.x, y + .03f, o.z0, o.hw, s.high[3], rng); for (int e = -1; e <= 1; e += 2) put("h96_carving", e * 3.28f, .0f, s.attic + .05f); b.tint = {}; b.frame({0, 0, 0});
}
// stone centre of the street front: a window under a fan of wedge stones, two storeys of a wide window between slits, the upper
// one with a pointed pediment, and a framed slab in the attic
inline void stoneCentre(World& w, const Spec& s, int k, Rng& rng) {
    Face f = side(s, k); float m = f.len / 2, y = s.rec - s.cen; MeshBuilder& b = w.st; const Mat L = M_LIMESTONE; auto J = joints(s, s.wallTop); std::vector<Op> op{{0, .0f, s.high[0], .86f, 0}}; for (int t = 1; t < 3; t++) { op.push_back({0, s.sill[t], s.sill[t] + s.high[t] + .02f, s.wide[t] / 2 + .02f, 0}); for (int e = -1; e <= 1; e += 2) op.push_back({e * 1.97f, s.sill[t] - .12f, s.sill[t] + s.high[t] - .42f + (t == 2 ? .22f : 0), .355f, 0}); }
    auto put = [&](const std::string& n, float x, float yy, float z) { w.put(n, fp(f, m + x, y + yy, s.zf + z), f.yaw, 0, 0, s.stone); };
    b.frame(fp(f, m, y, s.zf), f.yaw); b.tint = s.stone; float e0 = -s.cenHalf; for (float g : {-2.72f, 2.72f, s.cenHalf + .012f}) { std::vector<Op> in; for (auto& o : op) if (o.x > e0 && o.x < g) in.push_back(o); wall(b, e0, g - .012f, 0, s.wallTop, 0, in, .26f, L, J); if (g < 3) wall(b, g - .012f, g + .012f, 0, s.wallTop, .03f, {}, 0, L); e0 = g + .012f; }
    for (int e = -1; e <= 1; e += 2) { float x = e * s.cenHalf; if (e < 0) b.quad({x, s.cen, 0}, {x, 0, 0}, {x, 0, s.wallTop}, {x, s.cen, s.wallTop}, L); else b.quad({x, 0, 0}, {x, s.cen, 0}, {x, s.cen, s.wallTop}, {x, 0, s.wallTop}, L); }
    for (auto& o : op) sashAt(w, s, f, k, o.z0 < 1 ? 0 : o.z0 < 9 ? 1 : 2, m + o.x, y, o.z0, o.hw, o.z1 - o.z0, rng);
    // first storey: flat frame, blocks beside it, five long wedge stones that rise into the courses above
    frameOf(b, .86f, s.high[0], {{0, -.24f}, {0, .05f}, {.22f, .05f}, {.24f, .03f}, {.24f, 0}}, L); slab(b, .86f); for (int e = -1; e <= 1; e += 2) { float a = e < 0 ? -1.78f : 1.22f, c = a + .56f; prism(b, {{a, 0}, {c, 0}, {c, .315f}, {a, .315f}}, -.075f, .02f, 0, L); for (int q = 0; q < 7; q++) prism(b, {{a, .325f + q * .5f}, {c, .325f + q * .5f}, {c, .803f + q * .5f}, {a, .803f + q * .5f}}, -.085f, .02f, .03f, L); }
    auto rib = [&](float xb, float z) { return xb * (z - 1.95f) / (3.72f - 1.95f); }; const float xs[4] = {-.0f, .20f, .60f, 1.08f}, tp[4] = {5.02f, 5.02f, 4.56f, 4.30f}; prism(b, {{-.194f, 3.72f}, {.194f, 3.72f}, {rib(.2f, 5.02f) - .006f, 5.02f}, {-rib(.2f, 5.02f) + .006f, 5.02f}}, -.10f, .02f, .025f, L);
    for (int q = 1; q < 3; q++) for (int e = -1; e <= 1; e += 2) { std::vector<vec2> p{{xs[q] + .006f, 3.72f}, {xs[q + 1] - .006f, 3.72f}, {rib(xs[q + 1], tp[q + 1]) - .006f, tp[q + 1]}, {rib(xs[q], tp[q + 1]) + .006f, tp[q + 1]}}; for (auto& v : p) v.x *= e; if (e < 0) std::reverse(p.begin(), p.end()); prism(b, p, -.085f, .02f, .025f, L); }
    put(key("W", 1), 0, 0, s.sill[1]); put(key("C", 2), 0, 0, s.sill[2]); put("h96_boss", 0, -.02f, s.sill[2] + s.high[2] + .08f); prism(b, {{-1.20f, 9.98f}, {1.20f, 9.98f}, {1.20f, 10.62f}, {-1.20f, 10.62f}}, -.03f, .02f, .012f, L);
    // pointed pediment: level cornice cut short by the shield, two raking ones
    float zp = 14.92f, hw = 1.46f, rise = .66f; for (int e = -1; e <= 1; e += 2) ledge(b, e < 0 ? -hw + .22f : .78f, e < 0 ? -.78f : hw - .22f, {{0, zp - .20f}, {.05f, zp - .18f}, {.07f, zp - .12f}, {.18f, zp - .10f}, {.19f, zp - .02f}, {.22f, zp}}, L); vec3 ap{0, 0, zp + rise}; for (int e = -1; e <= 1; e += 2) { vec3 q{e * hw, 0, zp - .02f}, d = ap - q; vec3 n = normalize(vec3{e > 0 ? d.z : -d.z, 0, e > 0 ? -d.x : d.x}); const float o[4] = {-.17f, -.09f, -.06f, 0}, pr[4] = {.02f, .10f, .22f, .26f}; for (int i = 0; i < 3; i++) { vec3 A = q + n * o[i], B = ap + vec3{0, 0, o[i] * 1.1f}, C = ap + vec3{0, 0, o[i + 1] * 1.1f}, D = q + n * o[i + 1]; A.y = B.y = -pr[i]; C.y = D.y = -pr[i + 1]; if (e < 0) b.quad(A, B, C, D, L); else b.quad(B, A, D, C, L); } vec3 T{0, -.26f, 0}, U{0, .03f, 0}; if (e < 0) b.quad(q + T, ap + T, ap + U, q + U, L); else b.quad(ap + T, q + T, q + U, ap + U, L); }
    b.tri({-hw + .2f, -.03f, zp - .05f}, {hw - .2f, -.03f, zp - .05f}, {0, -.03f, zp + rise - .1f}, L);
    // attic
    b.tint = s.brick; wall(b, -s.cenHalf, s.cenHalf, s.attic, s.eave, s.cen * .5f, {}, 0, M_BRICK_HALL); b.tint = s.stone; const float a = 2.50f, c = 2.40f, z0 = 16.12f, z1 = 18.04f; prism(b, {{-a, z0}, {-c + .16f, z0}, {-c + .16f, z0 + .06f}, {c - .16f, z0 + .06f}, {c - .16f, z0}, {a, z0}, {a, z0 + .24f}, {c, z0 + .24f}, {c, z1 - .24f}, {a, z1 - .24f}, {a, z1}, {-a, z1}, {-a, z1 - .24f}, {-c, z1 - .24f}, {-c, z0 + .24f}, {-a, z0 + .24f}}, -.06f, .02f, .02f, L); prism(b, {{-c + .16f, z0 + .22f}, {c - .16f, z0 + .22f}, {c - .16f, z1 - .16f}, {-c + .16f, z1 - .16f}}, -.085f, -.06f, .02f, L); for (int e = -1; e <= 1; e += 2) put("h96_carving", e * 3.24f, 0, s.attic + .05f); b.tint = {}; b.frame({0, 0, 0});
}
// what runs round the building: water table and base, the two belts, cornice with its copper cresting
inline void base(World& w, const Spec& s) {
    MeshBuilder& b = w.st; const Mat L = M_LIMESTONE; b.tint = s.stone; const float sl = .56f, lo = .34f, gap = 1.6f; std::vector<vec2> O;      // the base stops behind the porch: the path starts on one side of the door and ends on the other
    { Face d = side(s, s.door); auto at = [&](float x) { vec3 q = fp(d, x, s.rec, 0); return vec2{q.x, q.y}; }; O.push_back(at(d.len / 2 + gap)); for (int j = 0; j < 5; j++) { auto l = sideLine(s, (s.door + j) % 4, false); auto q = facePath(side(s, (s.door + j) % 4), l).p; size_t i0 = j ? 0 : 3, i1 = j == 4 ? 3 : q.size() - 1; for (size_t i = i0; i < i1; i++) O.push_back(q[i]); } O.push_back(at(d.len / 2 - gap)); }
    b.frame({0, 0, s.zf}); run(b, O, false, {{sl, -1.04f}, {sl + .035f, -.98f}, {sl + .04f, -.90f}, {sl + .02f, -.84f}, {sl - .02f, -.80f}, {.25f, -.78f}, {.25f, -.66f}, {.22f, -.62f}, {.155f, -.60f}, {.155f, -.21f}, {.18f, -.19f}, {.215f, -.15f}, {.215f, -.05f}, {.19f, -.01f}, {0, .012f}}, 0, L); Rng rng(hash2(s.bin, 77));
    for (int k = 0; k < 4; k++) {
        Face f = side(s, k); bool lg = isLong(s, k), st = s.street[k]; auto line = sideLine(s, k, false); for (size_t q = 0; q + 1 < line.size(); q++) {
            vec2 a = line[q], c = line[q + 1]; b.frame(f.o, f.yaw); if (std::fabs(a.x - c.x) < .01f) { bool in = c.y > a.y; for (int g = 0; g < 2; g++) { float p = g ? lo : sl, z0 = g || !st ? s.foot[k] : -1.46f, z1 = g ? -2.05f : -1.04f; if (g && !st) continue; float x = a.x + (in ? p : -p); if (in) b.quad({x, a.y - p, z0}, {x, c.y - p, z0}, {x, c.y - p, z1}, {x, a.y - p, z1}, L); else b.quad({x, a.y - p, z0}, {x, c.y - p, z0}, {x, c.y - p, z1}, {x, a.y - p, z1}, L); } continue; }
            std::vector<Bay> bays; float x0 = a.x, x1 = c.x; bool mid = lg && a.y > .1f; if (!lg) bays = s.endBays; else if (!mid) for (auto v : s.pavBays) { v.x += x0; bays.push_back(v); } else { for (auto v : s.linkBays) { v.x += x0; bays.push_back(v); } for (auto v : s.linkBays) { v.x = f.len - s.pav - v.x; bays.push_back(v); } }
            float l = x0 - (mid ? -sl : sl), r = x1 + (mid ? -sl : sl); std::vector<Op> cel, str; auto free = [&](float x, float z) { vec3 g = fp(f, x, a.y - 1.4f, 0); return s.zf + z > w.groundZ(g.x, g.y) + .12f; };
            for (auto& v : bays) { float hw = v.k == 'N' ? .50f : .76f; if (!st && free(v.x, -1.6f)) cel.push_back({v.x, -2.16f, -1.34f, hw, 0}); if (st && free(v.x, -3.9f)) str.push_back({v.x, -4.77f, -3.02f, v.k == 'N' ? .42f : .74f, 0}); }
            float y = a.y - sl; if (mid && k == s.door) { std::vector<Op> c0, c1; for (auto& o : cel) (o.x < f.len / 2 ? c0 : c1).push_back(o); wall(b, l, f.len / 2 - gap, s.foot[k], -1.04f, y, c0, .30f, L); wall(b, f.len / 2 + gap, r, s.foot[k], -1.04f, y, c1, .30f, L); } else wall(b, l, r, st ? -1.46f : s.foot[k], -1.04f, y, cel, .30f, L); for (auto& o : cel) { b.quad({o.x - o.hw, y + .30f, o.z0}, {o.x + o.hw, y + .30f, o.z0}, {o.x + o.hw, y + .30f, o.z1}, {o.x - o.hw, y + .30f, o.z1}, M_DARK); int nb = o.hw > .6f ? 7 : 5; for (int i = 0; i < nb; i++) { float x = o.x - o.hw + o.hw * 2 * (i + .5f) / nb; b.cyl({x, y + .03f, o.z0}, {x, y + .03f, o.z1}, .014f, .014f, 4, M_IRON, false); } for (int i = 0; i < 4; i++) { float z = o.z0 + .1f + i * .21f; b.cyl({o.x - o.hw, y + .03f, z}, {o.x + o.hw, y + .03f, z}, .014f, .014f, 4, M_IRON, false); } }
            if (!st) continue; y = a.y - lo; l = x0 - (mid ? -lo : lo); r = x1 + (mid ? -lo : lo); size_t v0 = b.v.size(); bool dr = mid && k == (s.door + 2) % 4; if (dr) str.push_back({f.len / 2, s.zf - 47.62f - 5.95f, -3.02f, .95f, 0}); wall(b, l, r, s.foot[k], -2.05f, y, str, .30f, L); float ch = .62f, zz = s.zf + s.foot[k], ph = zz / ch - std::floor(zz / ch); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = uint8_t(ch * 100); b.v[i].ex[1] = uint8_t(ph * 255); }
            for (auto& o : str) if (o.hw < .9f) { w.put("win_dh", fp(f, o.x, y + .24f, s.zf + (o.z0 + o.z1) / 2), f.yaw, o.hw, (o.z1 - o.z0) / 2, s.sash, 1, rng.f()); ledge(b, o.x - o.hw - .06f, o.x + o.hw + .06f, {{0, o.z0 - .16f}, {.05f, o.z0 - .15f}, {.06f, o.z0 - .01f}}, L, y); }
            if (dr) { float d = y + .26f; b.tint = {58, 60, 58}; b.box({f.len / 2 - .95f, d, -5.85f}, {f.len / 2 + .95f, d + .05f, -3.10f}, M_PAINT, 8); for (int i = 0; i < 9; i++) b.box({f.len / 2 - .8f, d - .03f, -4.05f + i * .09f}, {f.len / 2 + .8f, d, -4.0f + i * .09f}, M_PAINT, 8); b.box({f.len / 2 - .02f, d - .02f, -5.8f}, {f.len / 2 + .02f, d, -4.15f}, M_IRON, 8); b.tint = s.stone; }
        }
        if (st && !s.street[(k + 3) % 4]) { std::vector<vec2> q; for (int j = k; s.street[j % 4] && j < k + 4; j++) { auto p = facePath(side(s, j % 4), sideLine(s, j % 4, false)).p; q.insert(q.end(), p.begin() + (j > k), p.end()); } b.frame({0, 0, s.zf}); run(b, q, false, {{lo, -2.06f}, {lo + .05f, -2.04f}, {lo + .05f, -1.92f}, {lo + .09f, -1.89f}, {lo + .20f, -1.78f}, {lo + .32f, -1.72f}, {lo + .34f, -1.70f}, {lo + .34f, -1.50f}, {lo + .31f, -1.47f}, {sl, -1.45f}}, 0, L); }
    }
    b.tint = {}; b.frame({0, 0, 0});
}
inline void belts(World& w, const Spec& s) {
    MeshBuilder& b = w.st; const Mat L = M_LIMESTONE; b.frame({0, 0, s.zf}); b.tint = s.stone; auto O = outline(s, true); const float lo = s.wallTop, hi = s.attic;
    run(b, O, true, {{0, lo - .02f}, {.03f, lo - .01f}, {.045f, lo + .04f}, {.085f, lo + .08f}, {.10f, lo + .13f}, {.11f, lo + .23f}, {.03f, lo + .265f}, {.02f, lo + .27f}, {.02f, hi - .29f}, {.04f, hi - .27f}, {.06f, hi - .21f}, {.115f, hi - .16f}, {.13f, hi - .05f}, {.11f, hi - .015f}, {-.02f, hi + .01f}}, 0, L);
    for (int k = 0; k < 4; k++) { Face f = side(s, k); b.frame(f.o, f.yaw); std::vector<std::pair<float, float>> P{{.02f, s.pier}, {f.len - s.pier, f.len - .02f}}; if (isLong(s, k)) { P.push_back({s.pav - s.pierIn, s.pav - .02f}); P.push_back({f.len - s.pav + .02f, f.len - s.pav + s.pierIn}); } for (auto& q : P) b.box({q.first, -.045f, lo + .30f}, {q.second, 0, hi - .32f}, L, 8); }
    b.tint = {}; b.frame({0, 0, 0});
}
inline void cornice(World& w, const Spec& s) {
    MeshBuilder& b = w.st; const Mat L = M_LIMESTONE; b.frame({0, 0, s.zf}); auto O = outline(s, false); b.tint = s.stone; const float e = s.eave; Path p{O, true};
    run(b, O, true, {{0, e - .20f}, {.03f, e - .19f}, {.03f, e - .11f}, {.045f, e - .10f}, {.055f, e - .03f}, {.09f, e}, {.10f, e + .06f}, {.12f, e + .34f}, {.47f, e + .345f}, {.47f, e + .36f}, {.495f, e + .37f}, {.50f, e + .56f}}, 0, L);
    along(p, .755f, .06f, [&](vec2 q, float yaw) { w.put("h96_block", {q.x, q.y, s.zf + e + .01f}, yaw, 0, 0, s.stone); });
    b.tint = s.copper; run(b, O, true, {{.50f, e + .56f}, {.53f, e + .57f}, {.535f, e + .61f}, {.55f, e + .63f}, {.60f, e + .73f}, {.605f, e + .79f}, {.55f, e + .80f}, {.55f, e + 1.14f}, {.43f, e + 1.14f}, {.43f, e + .86f}, {.0f, e + .92f}}, 0, M_COPPER);
    for (size_t k = 0; k < O.size(); k++) { vec2 a = O[k], c = O[(k + 1) % O.size()]; float len = length(c - a); if (len < 2) continue; vec2 d = (c - a) * (1 / len), n{d.y, -d.x}; vec2 pr = normalize(a - O[(k + O.size() - 1) % O.size()]), nx = normalize(O[(k + 2) % O.size()] - c); auto turn = [](vec2 u, vec2 v) { return u.x * v.y - u.y * v.x > 0; }; bool c0 = length(a - O[(k + O.size() - 1) % O.size()]) > 2, c1 = length(O[(k + 2) % O.size()] - c) > 2; float x0 = c0 ? -.23f : turn(pr, d) ? -.23f : .72f, x1 = c1 ? len + .23f : turn(d, nx) ? len + .23f : len - .72f; int m = std::max(1, int((x1 - x0) / .756f / 2)) * 2 + 1, mid = m / 2; float yaw = std::atan2(d.y, d.x); auto fin = [&](int i) { int q = std::abs(i - mid); return q % 3 == 2; };
        for (int i = 0; i < m; i++) { vec2 q = a + d * (x0 + (x1 - x0) * (i + .5f) / m) + n * .55f; w.put(fin(i) ? "h96_crestF" : i + 1 < m && !fin(i + 1) ? "h96_crestB" : "h96_crestC", {q.x, q.y, s.zf + e + .79f}, yaw); } }
    for (int k = 0; k < 4; k++) { Face f = side(s, k); auto acro = [&](float x, float y, float yaw) { w.put("h96_acro", fp(f, x, y, s.zf + e + .79f), yaw); }; acro(f.len + .55f, -.55f, f.yaw); if (isLong(s, k)) { acro(s.pav + .55f, -.55f, f.yaw); acro(f.len - s.pav - .55f, -.55f, f.yaw - PI / 2); } }
    b.tint = {}; b.frame({0, 0, 0});
}
inline void roof(World& w, const Spec& s, float ridge) { float d = std::min(s.x1 - s.x0, s.y1 - s.y0) / 2, z = s.zf + s.eave + .86f; hipRoof(w, rectPath(s.x0, s.y0, s.x1, s.y1), z, .44f, d - .10f, ridge - z, M_COPPER, M_COPPER, s.copper, s.copper); boxW(w, {s.x0 + .95f, s.y0 + .95f, s.zf - 5}, {s.x1 - .95f, s.y1 - .95f, z}, M_DARK, W0); }
// copper ventilator astride the ridge: panelled box, open sides with posts, low hipped cap. len runs along y
inline void ventilator(World& w, const Spec& s, float x, float y, float zb, float len, float dep, float zs, float zt) {
    MeshBuilder& b = w.st; b.frame({x, y, 0}); b.tint = s.copper; float a = dep / 2, l = len / 2; const Mat C = M_COPPER; b.box({-a, -l, zb}, {a, l, zs}, C, 16); b.box({-a - .05f, -l - .05f, zs - .09f}, {a + .05f, l + .05f, zs}, C); b.box({-a + .12f, -l + .12f, zs}, {a - .12f, l - .12f, zt}, M_DARK, 16 | 32); int n = 3; for (int e = -1; e <= 1; e += 2) { for (int k = 0; k <= n; k++) { float v = -l + .06f + (len - .12f) * k / n; b.box({e * (a - .06f) - .055f, v - .06f, zs}, {e * (a - .06f) + .055f, v + .06f, zt}, C, 16 | 32); if (k < n) b.box({e * a - .018f, v + (len - .12f) / n / 2 - .018f, zb}, {e * a + .018f, v + (len - .12f) / n / 2 + .018f, zs - .09f}, C, 16 | 32); } for (int k = 0; k <= 2; k++) { float v = -a + .06f + (dep - .12f) * k / 2; b.box({v - .06f, e * (l - .06f) - .055f, zs}, {v + .06f, e * (l - .06f) + .055f, zt}, C, 16 | 32); } for (int k = 0; k < 5; k++) { float z = zs + .08f + k * (zt - zs - .1f) / 5; b.quad({e * (a - .02f), e > 0 ? -l + .1f : l - .1f, z}, {e * (a - .02f), e > 0 ? l - .1f : -l + .1f, z}, {e * (a - .11f), e > 0 ? l - .1f : -l + .1f, z + .10f}, {e * (a - .11f), e > 0 ? -l + .1f : l - .1f, z + .10f}, M_COPPERDARK); } }
    b.box({-a - .16f, -l - .16f, zt}, {a + .16f, l + .16f, zt + .10f}, C); b.tint = {}; b.frame({0, 0, 0}); hipRoof(w, rectPath(x - a, y - l, x + a, y + l), zt + .10f, .16f, a * .9f, .42f, C, C, s.copper, s.copper);
}
// the campus porch: two fluted Doric columns before a solid stone block, balustrade on top, bronze lattice over the door
// The pair of bronze lamp standards in front of the porch (profile and place from the 1903 photograph; both globes still show in the walk-through at 412 s).
// gz: height of the ground, half: distance from the axis of the door, out: distance in front of the wall
inline void porchLamps(World& w, const Spec& s, int k, float gz, float half, float out, bool dark = false) {      // dark: switched on only when the light has gone
    const bool cast = w.proto("campus_lamp_bronze") >= 0; if (!cast && w.proto("h96_lamp") < 0) {
        MeshBuilder m; m.tint = {}; m.lathe({{.335f, 0}, {.31f, .10f}, {.275f, .13f}, {.263f, .26f}, {.215f, .29f}, {.13f, .34f}, {.12f, .38f}, {.19f, .43f}, {.20f, .48f}, {.145f, .56f}, {.085f, .60f}, {.085f, .76f}, {.066f, .78f}, {.058f, 2.64f}, {.075f, 2.67f}, {.085f, 2.82f}, {.17f, 2.92f}, {.16f, 2.96f}, {.10f, 3.05f}}, 16, {0, 0, 0}, M_VERDIGRIS);
        m.sphere({0, 0, 3.27f}, {.237f, .237f, .237f}, 18, M_GLOBE); m.lathe({{.11f, 3.46f}, {.12f, 3.53f}, {.05f, 3.56f}, {.03f, 3.75f}, {.045f, 3.81f}, {.024f, 3.90f}, {.05f, 3.99f}, {.055f, 4.12f}, {.012f, 4.21f}}, 10, {0, 0, 0}, M_VERDIGRIS);
        Proto p; p.name = "h96_lamp"; p.nlod = 1; p.dist[0] = 400; p.radius = 4.3f; p.collide = true; p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p));
    }
    Face f = side(s, k); MeshBuilder& b = w.st; for (float e : {-half, half}) { vec3 q = fp(f, f.len / 2 + e, -out, gz); b.frame({q.x, q.y, gz}, f.yaw); b.tint = s.stone; b.box({-.42f, -.42f, -.5f}, {.42f, .42f, .07f}, M_LIMESTONE, 16); q.z += .07f; w.put(cast ? "campus_lamp_bronze" : "h96_lamp", q, f.yaw, 0, 0, {}, 1, -1, dark ? 9 : 0); light(w, {q.x, q.y, q.z + 3.22f}, WARM, 2200, 14); if (dark) w.lights.back().from = .0135f; }
}
inline void porchDoric(World& w, const Spec& s, int k, float zGround) {
    Face f = side(s, k); float m = f.len / 2; MeshBuilder& b = w.st; const Mat L = M_LIMESTONE; Tint st = s.stone; b.frame(fp(f, m, 0, s.zf), f.yaw); b.tint = st; const float bh = 3.10f, by = -.65f, back = s.rec - s.cen, cu = 2.31f, cy = -1.20f, dh = 1.065f, foot = zGround - s.zf + .16f, dt = 1.48f, low = foot - .8f; auto put = [&](const char* n, float x, float y, float z, float sc = 1) { w.put(n, fp(f, m + x, y, s.zf + z), f.yaw, 0, 0, st, sc); };
    // block with the doorway: the moulded frame, a sunk frieze with a small cornice and the lattice window above
    wall(b, -bh, bh, low, 4.47f, by, {{0, foot, dt, dh, 0}, {0, 2.88f, 4.25f, .97f, 0}}, .45f, L); b.quad({-bh, back, low}, {-bh, by, low}, {-bh, by, 4.47f}, {-bh, back, 4.47f}, L); b.quad({bh, by, low}, {bh, back, low}, {bh, back, 4.47f}, {bh, by, 4.47f}, L); b.quad({-.97f, by + .40f, 2.88f}, {.97f, by + .40f, 2.88f}, {.97f, by + .40f, 4.25f}, {-.97f, by + .40f, 4.25f}, M_DARK); w.put("h96_grille", fp(f, m, by + .12f, s.zf + 2.88f), f.yaw);
    b.frame(fp(f, m, by, s.zf + foot), f.yaw); frameOf(b, dh, dt - foot, archi(.30f, .10f, true), L); b.frame(fp(f, m, 0, s.zf), f.yaw);
    prism(b, {{-1.42f, 1.92f}, {1.42f, 1.92f}, {1.42f, 2.52f}, {-1.42f, 2.52f}}, by - .06f, by, 0, L); prism(b, {{-1.02f, 2.02f}, {1.02f, 2.02f}, {1.02f, 2.42f}, {-1.02f, 2.42f}}, by - .085f, by - .06f, .02f, L); for (int e = -1; e <= 1; e += 2) b.box({e * 1.24f - .13f, by - .10f, 1.94f}, {e * 1.24f + .13f, by - .06f, 2.5f}, L, 8); for (int q = -10; q <= 10; q++) b.box({q * .135f - .035f, by - .15f, 2.53f}, {q * .135f + .035f, by - .05f, 2.62f}, L, 8 | 32); ledge(b, -1.46f, 1.46f, {{.04f, 2.50f}, {.08f, 2.54f}, {.10f, 2.62f}, {.22f, 2.64f}, {.23f, 2.74f}, {.28f, 2.80f}, {.28f, 2.83f}}, L, by);
    for (int e = -1; e <= 1; e += 2) { float x = e * 1.27f; b.box({x - .23f, by - .05f, 2.83f}, {x + .23f, by, 4.25f}, L, 8 | 16); for (int q = -2; q <= 2; q++) b.box({x + q * .085f - .026f, by - .066f, 3.02f}, {x + q * .085f + .026f, by - .05f, 4.06f}, L, 8); b.box({x - .26f, by - .08f, 2.83f}, {x + .26f, by, 2.96f}, L, 8); b.box({x - .26f, by - .08f, 4.12f}, {x + .26f, by, 4.25f}, L, 8);       // little pilasters beside the lattice
        b.box({e * cu - .42f, by - .09f, -.40f}, {e * cu + .42f, by, 4.05f}, L, 8 | 16);
        // pedestal, base and column
        auto ped = [&](float x0, float x1, float y0) { b.box({x0, y0, low}, {x1, by + .02f, -1.02f}, L, 8 | 16); ledge(b, x0, x1, {{0, -1.04f}, {.035f, -.98f}, {.04f, -.88f}, {0, -.84f}}, L, y0); b.box({x0 - .04f, y0 + .0f, -1.04f}, {x1 + .04f, by + .02f, -.84f}, L, 4 | 8 | 16); b.box({x0 - .06f, y0 - .06f, low}, {x1 + .06f, by + .02f, foot + .20f}, L, 8 | 16); }; ped(e * cu - .44f, e * cu + .44f, cy - .44f); b.box({e * cu - .40f, cy - .40f, -.84f}, {e * cu + .40f, by, -.58f}, L, 8 | 16); put("h96_doric", e * cu, cy, -.58f); }
    // doors stand in shadow behind the frame
    float dy = by + .42f; b.tint = {58, 46, 38}; b.box({-.03f, dy - .06f, foot + .02f}, {.03f, dy - .02f, .60f}, M_WOOD, 8 | 16 | 32 | 1 | 2);      // strip over the joint of the two leaves
    for (int e = -1; e <= 1; e += 2) { float a = e < 0 ? -dh + .02f : .012f, c = e < 0 ? -.012f : dh - .02f, z0 = foot + .02f, z1 = .60f; b.tint = {58, 46, 38}; auto rail = [&](float x0, float x1, float g0, float g1) { b.box({x0, dy - .05f, g0}, {x1, dy + .02f, g1}, M_WOOD, 8 | 16 | 32 | 1 | 2); }; rail(a, a + .12f, z0, z1); rail(c - .12f, c, z0, z1); rail(a + .12f, c - .12f, z0, z0 + .26f); rail(a + .12f, c - .12f, z0 + .88f, z0 + 1.04f); rail(a + .12f, c - .12f, z1 - .13f, z1); b.box({a + .12f, dy - .01f, z0 + .26f}, {c - .12f, dy + .02f, z0 + .88f}, M_WOOD, 8);
        w.put("win_fixed", fp(f, m + (a + c) / 2, dy, s.zf + (z0 + 1.04f + z1 - .13f) / 2), f.yaw, (c - a) / 2 - .10f, (z1 - .13f - z0 - 1.04f) / 2 + .02f, {58, 46, 38}, 1, .5349f + .0f * e); b.cyl({e * .075f, dy - .11f, z0 + .92f}, {e * .075f, dy - .11f, z0 + 1.28f}, .014f, .014f, 6, M_BRONZE); } b.tint = st;
    w.put("win_dh", fp(f, m, dy, s.zf + (.72f + dt) / 2), f.yaw, dh, (dt - .72f) / 2, s.sash, 1, .37f); b.box({-dh, dy - .1f, .62f}, {dh, dy + .1f, .72f}, L, 8); b.box({-dh - .5f, by - .5f, low}, {dh + .5f, by + .5f, foot}, M_GRANITE, 8 | 16); b.box({-dh - .5f, by - .85f, low}, {dh + .5f, by - .5f, foot - .13f}, M_GRANITE, 8 | 16);
    // entablature: straight over the block and brought forward over each column, then the balcony
    std::vector<vec2> P; auto pt = [&](float x, float y) { P.push_back({x, y}); }; float yo = cy - .36f, yi = by - .12f, r = .36f; pt(-bh, back + .04f); pt(-bh, yi); pt(-cu - r, yi); pt(-cu - r, yo); pt(-cu + r, yo); pt(-cu + r, yi); pt(cu - r, yi); pt(cu - r, yo); pt(cu + r, yo); pt(cu + r, yi); pt(bh, yi); pt(bh, back + .04f);
    run(b, P, false, {{-.02f, 4.47f}, {0, 4.47f}, {0, 4.60f}, {.025f, 4.61f}, {.025f, 4.76f}, {.055f, 4.77f}, {.055f, 4.83f}, {0, 4.84f}, {0, 5.40f}}, 0, L); std::vector<vec2> Q{{-bh, back + .04f}, {-bh, yi}, {-cu - r, yi}, {-cu - r, yo}, {cu + r, yo}, {cu + r, yi}, {bh, yi}, {bh, back + .04f}};
    b.quad({cu - r, yi, 5.40f}, {cu - r, yo, 5.40f}, {-cu + r, yo, 5.40f}, {-cu + r, yi, 5.40f}, L); for (int e = -1; e <= 1; e += 2) { float x = e * cu; b.quad({x - r, by, 4.47f}, {x + r, by, 4.47f}, {x + r, yo, 4.47f}, {x - r, yo, 4.47f}, L); for (int q = -1; q <= 1; q++) b.box({x + q * .15f - .055f, yo - .03f, 4.86f}, {x + q * .15f + .055f, yo, 5.36f}, L, 8 | 16); for (int q = -2; q <= 2; q++) b.box({x + q * .085f - .022f, yo - .05f, 4.70f}, {x + q * .085f + .022f, yo - .02f, 4.76f}, L, 8 | 32); }
    run(b, Q, false, {{0, 5.38f}, {.05f, 5.41f}, {.08f, 5.48f}, {.30f, 5.52f}, {.31f, 5.66f}, {.36f, 5.72f}, {.40f, 5.82f}, {.40f, 5.85f}, {-.12f, 5.88f}}, 0, L); for (float x = -2.55f; x <= 2.56f; x += .17f) b.box({x - .045f, yo - .13f, 5.42f}, {x + .045f, yo - .04f, 5.51f}, L, 8 | 32); b.quad({-bh, yo + .1f, 5.87f}, {bh, yo + .1f, 5.87f}, {bh, back, 5.90f}, {-bh, back, 5.90f}, L);
    float z0 = 5.88f, zp = 6.42f, zr = 7.02f; b.box({-2.66f, yo + .06f, z0}, {2.66f, yo + .42f, zp - .16f}, L, 16); auto post = [&](float x, float y, float h) { b.box({x - h, y - h, z0}, {x + h, y + h, 7.06f}, L, 16 | 32); b.box({x - h - .05f, y - h - .05f, z0}, {x + h + .05f, y + h + .05f, z0 + .34f}, L, 16); prism(b, {{x - h + .1f, z0 + .48f}, {x + h - .1f, z0 + .48f}, {x + h - .1f, 6.94f}, {x - h + .1f, 6.94f}}, y - h - .02f, y - h, .015f, L); b.box({x - h - .07f, y - h - .07f, 7.04f}, {x + h + .07f, y + h + .07f, 7.17f}, L); }; post(-cu, yo + .36f, .34f); post(cu, yo + .36f, .34f); for (int e = -1; e <= 1; e += 2) { post(e * 2.72f, back - .34f, .30f); b.box({e * 2.72f - .15f, yo + .7f, z0}, {e * 2.72f + .15f, back - .6f, 7.04f}, L, 16); b.box({e * 2.72f - .2f, yo + .7f, 7.02f}, {e * 2.72f + .2f, back - .6f, 7.15f}, L); }
    b.box({-cu + .3f, yo + .12f, zr}, {cu - .3f, yo + .50f, 7.15f}, L); b.box({-cu + .3f, yo + .14f, zp - .16f}, {cu - .3f, yo + .46f, zp - .10f}, L, 16); for (int q = 0; q < 11; q++) put("baluster", (q - 5) * .355f, yo + .30f, zp - .10f, .85f);
    b.tint = {}; b.frame({0, 0, 0});
}
inline void walls(World& w, const Spec& s) {
    kit(w, s); for (int k = 0; k < 4; k++) { Rng rng(hash2(s.bin, 31 + k)); float L = side(s, k).len; if (!isLong(s, k)) { brickField(w, s, k, 0, L, 0, s.endBays, rng); continue; } std::vector<Bay> r = s.pavBays; for (auto& q : r) q.x = s.pav - q.x; std::reverse(r.begin(), r.end()); std::vector<Bay> l2 = s.linkBays; float ln = L / 2 - s.cenHalf - s.pav; for (auto& q : l2) q.x = ln - q.x; std::reverse(l2.begin(), l2.end());
        brickField(w, s, k, 0, s.pav, 0, s.pavBays, rng); brickField(w, s, k, s.pav, L / 2 - s.cenHalf, s.rec, s.linkBays, rng); if (k == s.door) frontispiece(w, s, k, rng); else stoneCentre(w, s, k, rng); brickField(w, s, k, L / 2 + s.cenHalf, L - s.pav, s.rec, l2, rng); brickField(w, s, k, L - s.pav, L, 0, r, rng); }
    piers(w, s);
}
}
