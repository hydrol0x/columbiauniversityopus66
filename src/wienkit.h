// Shared parts of Wien Hall, Faculty House and the President's House: parts that stretch to their opening, windows, balusters, channelled strips.
#pragma once
#include "halls_kit.h"
#include "masonry.h"
namespace wn {
const Mat BRK = M_BRICK_CHAPEL, LI = M_LIMESTONE;
const Tint WHITE{206, 210, 208}, BLK{44, 45, 48};
inline Face mk(vec2 a, vec2 b) { vec2 d = b - a; return {{a.x, a.y, 0}, std::atan2(d.y, d.x), length(d)}; }
// ---- parts that stretch to their opening: "anchor * half-size + offset" vertices, as in facade.cpp ---------------------------------
struct Pt { float a, o; };
struct Kt : MeshBuilder {
    bool inst = true;
    uint32_t kv(Pt x, float y, Pt z, vec3 n, Mat m, float cy = 0) { Vtx t{}; t.p = {x.o, y, z.o}; t.n = packN(n); t.u = x.a; t.v = z.a; t.c[0] = tint.r; t.c[1] = tint.g; t.c[2] = tint.b; t.mat = uint8_t(m); t.ex[0] = uint8_t(std::lround(cy * 127) + 128); t.ex[1] = inst ? 255 : 0; t.ex[2] = 255; t.ex[3] = 0; v.push_back(t); return uint32_t(v.size() - 1); }
    void q4(uint32_t a, uint32_t b, uint32_t c, uint32_t d) { i.insert(i.end(), {a, b, c, a, c, d}); }
    void fc(Pt x0, Pt x1, Pt z0, Pt z1, float y, Mat m) { vec3 n{0, -1, 0}; uint32_t a = kv(x0, y, z0, n, m), b = kv(x1, y, z0, n, m), c = kv(x1, y, z1, n, m), d = kv(x0, y, z1, n, m); q4(a, b, c, d); }
    void bx(Pt x0, Pt x1, Pt z0, Pt z1, float y0, float y1, Mat m, bool ends = true, bool sides = true) {
        fc(x0, x1, z0, z1, y0, m); vec3 r{1, 0, 0}, l{-1, 0, 0}, u{0, 0, 1}, d{0, 0, -1};
        if (sides) { q4(kv(x1, y0, z0, r, m), kv(x1, y1, z0, r, m), kv(x1, y1, z1, r, m), kv(x1, y0, z1, r, m)); q4(kv(x0, y1, z0, l, m), kv(x0, y0, z0, l, m), kv(x0, y0, z1, l, m), kv(x0, y1, z1, l, m)); }
        if (ends) { q4(kv(x0, y0, z1, u, m), kv(x1, y0, z1, u, m), kv(x1, y1, z1, u, m), kv(x0, y1, z1, u, m)); q4(kv(x0, y1, z0, d, m), kv(x1, y1, z0, d, m), kv(x1, y0, z0, d, m), kv(x0, y0, z0, d, m)); }
    }
    // half ring round the springing point (the rectangle below it ends at anchor 1, cy -1): radius anchor r, offsets o0 (inside) to o1
    void ring(float r, float o0, float o1, float y0, float y1, Mat m, int S, bool edges = true) {
        auto V = [&](float t, float o, float y, vec3 n) { float c = std::cos(t), s = std::sin(t); return kv({r * c, o * c}, y, {1, o * s}, n, m, r * s - 1); };
        for (int k = 0; k < S; k++) { float a = PI * k / S, b = PI * (k + 1) / S; vec3 n{0, -1, 0}, na{std::cos(a), 0, std::sin(a)}, nb{std::cos(b), 0, std::sin(b)}; q4(V(a, o0, y0, n), V(a, o1, y0, n), V(b, o1, y0, n), V(b, o0, y0, n)); if (edges) { q4(V(a, o0, y1, -na), V(a, o0, y0, -na), V(b, o0, y0, -nb), V(b, o0, y1, -nb)); q4(V(a, o1, y0, na), V(a, o1, y1, na), V(b, o1, y1, nb), V(b, o1, y0, nb)); } }
    }
    void spoke(float t, float r0, float r1, float w, float y, Mat m) { float c = std::cos(t), s = std::sin(t); vec3 n{0, -1, 0}; auto V = [&](float r, float e) { return kv({r * c, -s * e}, y, {1, c * e}, n, m, r * s - 1); }; q4(V(r0, -w), V(r1, -w), V(r1, w), V(r0, w)); }
    void lunette(float y, Mat m, int S) { vec3 n{0, -1, 0}; uint32_t c = kv({0, 0}, y, {1, 0}, n, m, -1); for (int k = 0; k <= S; k++) { float t = PI * k / S; kv({std::cos(t), 0}, y, {1, 0}, n, m, std::sin(t) - 1); } for (int k = 0; k < S; k++) i.insert(i.end(), {c, c + 1 + uint32_t(k), c + 2 + uint32_t(k)}); }
    void spring(size_t s0) { for (size_t q = s0; q < v.size(); q++) if (v[q].v > .99f && v[q].ex[0] == 128) v[q].ex[0] = 1; }      // rectangles built up to anchor 1 stop at the springing instead
};
inline void addKit(World& w, const char* nm, Kt* k, int n, float d0, float d1, float d2, bool sh = false) { Proto p; p.name = nm; p.nlod = n; p.dist[0] = d0; p.dist[1] = d1; p.dist[2] = d2; p.shadow = sh; p.radius = 1; for (int l = 0; l < n; l++) { p.lod[l].v = k[l].v; p.lod[l].i = k[l].i; } w.addProto(std::move(p)); }

// Hung sash in a broad frame. nx by nu panes in the upper, nl in the lower light; arch: half round head; deep: how far the frame stands in front of the glass
inline void sash(World& w, const char* nm, float fr, int nx = 1, int nu = 1, int nl = 1, float deep = .13f) {
    Kt k[3]; const Mat F = M_SASH; const Pt A{-1, 0}, B{1, 0}, C{-1, 0}, D{1, 0};
    for (int l = 0; l < 3; l++) {
        Kt& q = k[l]; const bool e = l < 2; auto bar = [&](Pt x0, Pt x1, Pt z0, Pt z1, float y0, float y1, bool ends) { if (e) q.bx(x0, x1, z0, z1, y0, y1, F, ends, !ends || l == 0); else q.fc(x0, x1, z0, z1, y0, F); };
        bar(A, {-1, fr}, C, D, -deep, .06f, false); bar({1, -fr}, B, C, D, -deep, .06f, false); bar({-1, fr}, {1, -fr}, C, {-1, fr * .8f}, -deep, .06f, true); bar({-1, fr}, {1, -fr}, {1, -fr}, D, -deep, .06f, true);
        for (int u = 0; u < 2; u++) { Pt x0{-1, fr}, x1{1, -fr}, z0 = u ? Pt{0, -.025f} : Pt{-1, fr * .8f}, z1 = u ? Pt{1, -fr} : Pt{0, .025f}; float y0 = u ? -.045f : -.005f, y1 = y0 + .045f, s = .042f; if (l == 2) { if (u) q.fc(x0, x1, {0, -.032f}, {0, .032f}, y0, F); }
            else { bar(x0, {-1, fr + s}, z0, z1, y0, y1, false); bar({1, -fr - s}, x1, z0, z1, y0, y1, false); bar(x0, x1, z0, {z0.a, z0.o + s * 1.2f}, y0, y1, true); bar(x0, x1, {z1.a, z1.o - s}, z1, y0, y1, true); }
            const int nz = u ? nu : nl; const float m = l == 0 ? .010f : l == 1 ? .012f : .016f; for (int c = 1; c < nx; c++) { float a = -1 + 2.f * c / nx; q.fc({a, -m - a * fr}, {a, m - a * fr}, z0, z1, y0 + .008f, F); } for (int r = 1; r < nz; r++) { float a = float(r) / nz + (u ? 0 : -1); q.fc(x0, x1, {a, -m}, {a, m}, y0 + .008f, F); } }
        q.inst = false; q.tint = l == 2 ? Tint{190, 198, 202} : Tint{}; q.fc(A, B, {0, 0}, D, -.020f, M_GLASS); q.fc(A, B, C, {0, 0}, .02f, M_GLASS); q.tint = {}; q.inst = true;
    }
    addKit(w, nm, k, 3, 30, 90, 1200);
}
// French window: a transom light over two leaves of three panes each
inline void french(World& w, const char* nm) {
    Kt k[3]; const Mat F = M_SASH; const Pt A{-1, 0}, B{1, 0}, C{-1, 0}, D{1, 0}; const float fr = .07f;
    for (int l = 0; l < 3; l++) { Kt& q = k[l]; const bool e = l < 2; auto bar = [&](Pt x0, Pt x1, Pt z0, Pt z1, float y0, float y1, bool ends) { if (e) q.bx(x0, x1, z0, z1, y0, y1, F, ends, !ends || l == 0); else q.fc(x0, x1, z0, z1, y0, F); };
        bar(A, {-1, fr}, C, D, -.10f, .06f, false); bar({1, -fr}, B, C, D, -.10f, .06f, false); bar({-1, fr}, {1, -fr}, {1, -fr}, D, -.10f, .06f, true); bar({-1, fr}, {1, -fr}, {.56f, 0}, {.56f, .09f}, -.08f, .05f, true); bar({0, -.05f}, {0, .05f}, C, D, -.03f, .05f, false);
        if (l < 2) { for (int s = 0; s < 2; s++) { Pt a = s ? Pt{0, .05f} : Pt{-1, fr}, b = s ? Pt{1, -fr} : Pt{0, -.05f}; bar(a, {a.a, a.o + .05f}, C, {.56f, 0}, -.01f, .04f, false); bar({b.a, b.o - .05f}, b, C, {.56f, 0}, -.01f, .04f, false); bar(a, b, C, {-1, .18f}, -.01f, .04f, true); for (int r = 1; r < 3; r++) q.fc(a, b, {-1 + r * .52f, .03f}, {-1 + r * .52f, .055f}, .0f, F); } }
        q.inst = false; q.tint = l == 2 ? Tint{190, 198, 202} : Tint{}; q.fc(A, B, C, D, .02f, M_GLASS); q.tint = {}; q.inst = true; }
    addKit(w, nm, k, 3, 36, 110, 1200);
}
// Arcade window: half round head with a cobweb fanlight, a broad transom at the springing, below it side lights beside a hung sash of nx by 2 * nz panes
inline void fan(World& w, const char* nm, int nx, int nz, bool door) {
    Kt k[3]; const Mat F = M_SASH; const Pt A{-1, 0}, B{1, 0}, C{-1, 0}, D{1, 0};
    for (int l = 0; l < 3; l++) { Kt& q = k[l]; const bool e = l < 2; const int S = l == 0 ? 24 : l == 1 ? 14 : 10; auto bar = [&](Pt x0, Pt x1, Pt z0, Pt z1, float y0, float y1, bool ends) { if (e) q.bx(x0, x1, z0, z1, y0, y1, F, ends); else q.fc(x0, x1, z0, z1, y0, F); };
        const float fr = .10f, mu = .52f; bar(A, {-1, fr}, C, D, -.08f, .08f, false); bar({1, -fr}, B, C, D, -.08f, .08f, false); bar(A, B, {1, -.12f}, {1, .02f}, -.11f, .08f, true); if (!door) bar(A, B, C, {-1, .12f}, -.08f, .08f, true);
        for (int s = -1; s <= 1; s += 2) bar({s * mu, -.06f}, {s * mu, .06f}, C, {1, -.12f}, -.07f, .07f, false);
        const float m = l == 0 ? .011f : l == 1 ? .014f : .02f; for (int c = 1; c < nx; c++) { float a = -mu + 2 * mu * c / nx; q.fc({a, -m}, {a, m}, {-1, door ? .9f : .12f}, {1, -.12f}, .0f, F); } for (int r = 1; r < 2 * nz; r++) { float a = -1 + 2.f * r / (2 * nz); bool mid = r == nz && !door; for (int s = -1; s < 2; s++) q.fc(s < 0 ? Pt{-1, fr} : s ? Pt{mu, .06f} : Pt{-mu, .06f}, s < 0 ? Pt{-mu, -.06f} : s ? Pt{1, -fr} : Pt{mu, -.06f}, {a, mid ? -.035f : -m}, {a, mid ? .035f : m}, mid ? -.02f : .0f, F); }
        if (door) { q.bx({-1, fr}, {1, -fr}, C, {-1, .9f}, -.02f, .05f, F, false, false); bar({0, -.05f}, {0, .05f}, C, {.55f, 0}, -.05f, .05f, false); bar({-1, fr}, {1, -fr}, {.55f, 0}, {.55f, .10f}, -.06f, .05f, true); }
        q.spring(0); q.ring(1, -fr, 0, -.08f, .08f, F, S, e); if (e) { q.ring(.24f, -.05f, 0, -.03f, .03f, F, S / 2, false); for (float r : {.46f, .66f, .84f}) for (int n = 0; n < 8; n++) { const int J = l ? 2 : 4; for (int j = 0; j < J; j++) { auto P = [&](int i) { float t = PI * (n + float(i) / J) / 8, sag = 1 - .10f * std::sin(PI * float(i) / J); return vec2{std::cos(t) * r * sag, std::sin(t) * r * sag}; }; vec2 a = P(j), b = P(j + 1); vec3 nn{0, -1, 0}; auto V = [&](vec2 p, float o) { return q.kv({p.x, 0}, -.004f, {1, o}, nn, F, p.y - 1); }; q.q4(V(a, -m), V(a, m), V(b, m), V(b, -m)); } } for (int n = 1; n < 8; n++) q.spoke(PI * n / 8, .24f, .96f, m, -.006f, F); }
        size_t g0 = q.v.size(); q.inst = false; q.tint = l == 2 ? Tint{190, 198, 202} : Tint{}; q.fc(A, B, C, {1, 0}, .03f, M_GLASS); q.spring(g0); q.lunette(.03f, M_GLASS, S); q.tint = {}; q.inst = true; }
    addKit(w, nm, k, 3, 30, 100, 1200);
}
inline Mesh balusterMesh(int l) {      // 1 m high, round, on a square foot; belly below the middle
    MeshBuilder b; const int seg = l == 0 ? 12 : l == 1 ? 7 : 4; b.tint = {}; const float r = .115f; if (l < 2) { b.box({-r, -r, 0}, {r, r, .09f}, LI, 16); b.box({-r, -r, .92f}, {r, r, 1}, LI, 32); }
    std::vector<vec2> p = l == 0 ? std::vector<vec2>{{.080f, .09f}, {.108f, .115f}, {.080f, .15f}, {.066f, .18f}, {.108f, .27f}, {.122f, .36f}, {.110f, .45f}, {.074f, .60f}, {.058f, .74f}, {.056f, .80f}, {.086f, .825f}, {.060f, .85f}, {.098f, .92f}} : l == 1 ? std::vector<vec2>{{.10f, .09f}, {.066f, .18f}, {.120f, .35f}, {.060f, .74f}, {.086f, .82f}, {.095f, .92f}} : std::vector<vec2>{{.115f, 0}, {.085f, .17f}, {.12f, .36f}, {.062f, .76f}, {.115f, 1}};
    b.lathe(p, seg, {0, 0, 0}, LI); Mesh m; m.v = b.v; m.i = b.i; return m;
}
inline void protos(World& w) {
    if (w.proto("wn_dh") >= 0) return; sash(w, "wn_dh", .085f); sash(w, "wn_low", .085f, 1, 1, 1, .10f); sash(w, "wn_six", .080f, 3, 2, 2, .11f); sash(w, "wn_mez", .075f, 3, 2, 2, .09f); french(w, "wn_french"); fan(w, "wn_fan", 3, 4, false); fan(w, "wn_fandoor", 2, 3, true);
    Proto p; p.name = "wn_balus"; p.nlod = 3; p.dist[0] = 14; p.dist[1] = 45; p.dist[2] = 420; p.radius = .7f; for (int l = 0; l < 3; l++) p.lod[l] = balusterMesh(l); w.addProto(std::move(p));
}
// ---- walls -----------------------------------------------------------------------------------------------------------------------
struct Skin { Mat m = BRK; Tint t{137, 173, 189}; Tint ls{250, 247, 241}; };
inline void frame(World& w, const Face& f) { w.st.frame({f.o.x, f.o.y, 0}, f.yaw); }
inline void done(World& w) { w.st.tint = {}; w.st.frame({0, 0, 0}); }
// diamond of stone let into the brick
inline void lozenge(MeshBuilder& b, float x, float z, float hw, float hh, float y, Tint t) { b.tint = t; mas::block(b, {{x - hw, z}, {x, z - hh}, {x + hw, z}, {x, z + hh}}, y, .018f, .010f, LI); }
// keystone over a flat arch
inline void key(MeshBuilder& b, float x, float z, float h, float w0, float w1, float d, Tint t) { b.tint = t; mas::block(b, {{x - w0, z}, {x + w0, z}, {x + w1, z + h}, {x - w1, z + h}}, 0, d, .012f, LI); }
// channelled strip of stone before the wall; proud: how far. The sides run back to the wall
inline void strip(MeshBuilder& b, float x0, float x1, float z0, float z1, float ch, Tint t, float proud = .045f, bool sl = true, bool sr = true) { b.tint = t; const size_t v0 = b.v.size(); mas::channels(b, x0, x1, z0, z1, std::max(1, int(std::round((z1 - z0) / ch))), -proud, LI, 0, 0, .030f, .024f, .60f); if (sl) b.quad({x0, .01f, z0}, {x0, -proud, z0}, {x0, -proud, z1}, {x0, .01f, z1}, LI); if (sr) b.quad({x1, -proud, z0}, {x1, .01f, z0}, {x1, .01f, z1}, {x1, -proud, z1}, LI); for (size_t v = v0; v < b.v.size(); v++) b.v[v].ex[1] = b.v[v].ex[3] = 0; }
// smooth stone foot of a wall with a sloped top; z1: its top
inline void foot(MeshBuilder& b, float x0, float x1, float z0, float z1, float d, Mat m, Tint t, float ch = .45f) { b.tint = t; const size_t v0 = b.v.size(); b.quad({x0 - d, -d, z0}, {x1 + d, -d, z0}, {x1 + d, -d, z1 - .05f}, {x0 - d, -d, z1 - .05f}, m); if (kMat[m].layer == M_LIMESTONE || m == LI) mas::joints(b, v0, ch, z1); b.quad({x0 - d, -d, z1 - .05f}, {x1 + d, -d, z1 - .05f}, {x1, .01f, z1}, {x0, .01f, z1}, m); }
// ---- balustrade along a path (outside on the right): dies at the ends of every side and at the distances given from its start
struct Die { float s, w; };
inline void balustrade(World& w, vec2 a, vec2 c, float z0, float z1, std::vector<Die> dies, Tint t, float in = .02f, float th = .26f, float pitch = .245f) {
    MeshBuilder& b = w.st; Face f = mk(a, c); frame(w, f); const float L = f.len, ph = .13f, rh = .13f; b.tint = t; std::sort(dies.begin(), dies.end(), [](const Die& p, const Die& q) { return p.s < q.s; });
    auto cop = [&](float x0, float x1, float y0, float y1, float za, float zb, float o) { b.tint = t; b.box({x0, y0 - o, za}, {x1, y1 + o, zb}, LI, 0); }; const float y0 = in, y1 = in + th;
    cop(0, L, y0, y1, z0, z0 + ph, .015f); b.tint = t; b.box({0, y0 - .03f, z1 - rh}, {L, y1 + .03f, z1 - .03f}, LI, 0); b.box({0, y0 - .015f, z1 - .03f}, {L, y1 + .015f, z1}, LI, 16);
    float p = 0; auto fill = [&](float x0, float x1) { float l = x1 - x0; if (l < .16f) return; int n = std::max(1, int(l / pitch + .3f)); for (int k = 0; k < n; k++) { float x = x0 + l * (k + .5f) / n; uint32_t h = hash2(int((f.o.x + x) * 37), int(f.o.y * 41) + k); w.put("wn_balus", fp(f, x, (y0 + y1) / 2, z0 + ph), f.yaw, 0, 0, mas::vary(mas::shade(t, .93f), h, .07f), z1 - rh - z0 - ph); } };
    for (auto& d : dies) { float x0 = std::max(0.f, d.s - d.w / 2), x1 = std::min(L, d.s + d.w / 2); if (x1 <= x0) continue; fill(p, x0); b.tint = mas::vary(t, hash2(int(d.s * 91), int(f.o.x * 7 + f.o.y)), .05f); b.box({x0, y0 - .008f, z0 + ph}, {x1, y1 + .008f, z1 - rh}, LI, 16 | 32); p = x1; } fill(p, L); done(w);
}
// copper or tile slope with standing seams or rows (seam: cm), lamb p counter-clockwise from outside
inline void slope(World& w, const std::vector<vec3>& p, Mat m, Tint t, int seam = 0) { MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = t; size_t v0 = b.v.size(); b.poly(p, m); if (seam) for (; v0 < b.v.size(); v0++) b.v[v0].ex[3] = uint8_t(seam); b.tint = {}; }
// hipped roof over a rectangle: eaves z0, ridge z1, the ridge runs along the longer side
inline void hip(World& w, float x0, float y0, float x1, float y1, float z0, float z1, Mat m, Tint t, int seam = 0) { float dx = x1 - x0, dy = y1 - y0, h = std::min(dx, dy) / 2; vec3 a{x0, y0, z0}, b{x1, y0, z0}, c{x1, y1, z0}, d{x0, y1, z0}; vec3 r0, r1; if (dx >= dy) { r0 = {x0 + h, (y0 + y1) / 2, z1}; r1 = {x1 - h, (y0 + y1) / 2, z1}; slope(w, {a, b, r1, r0}, m, t, seam); slope(w, {b, c, r1}, m, t, seam); slope(w, {c, d, r0, r1}, m, t, seam); slope(w, {d, a, r0}, m, t, seam); } else { r0 = {(x0 + x1) / 2, y0 + h, z1}; r1 = {(x0 + x1) / 2, y1 - h, z1}; slope(w, {a, b, r0}, m, t, seam); slope(w, {b, c, r1, r0}, m, t, seam); slope(w, {c, d, r1}, m, t, seam); slope(w, {d, a, r0, r1}, m, t, seam); } }
inline void flat(World& w, const std::vector<vec2>& p, float z, Mat m, Tint t) { std::vector<vec3> q; for (auto& v : p) q.push_back({v.x, v.y, z}); w.st.frame({0, 0, 0}); w.st.tint = t; w.st.poly(q, m); w.st.tint = {}; }
inline void rect(World& w, float x0, float y0, float x1, float y1, float z, Mat m, Tint t) { flat(w, {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}, z, m, t); }
// window air conditioner: a pale metal box with a louvred back, half out of the sash
inline void cooler(World& w, const Face& f, float x, float z, float y = 0) { MeshBuilder& b = w.st; frame(w, f); b.tint = {176, 178, 176}; b.box({x - .25f, y - .24f, z}, {x + .25f, y + .16f, z + .35f}, M_PAINT); b.tint = {104, 106, 108}; for (int k = 0; k < 6; k++) b.quad({x - .21f, y - .243f, z + .04f + k * .046f}, {x + .21f, y - .243f, z + .04f + k * .046f}, {x + .21f, y - .243f, z + .078f + k * .046f}, {x - .21f, y - .243f, z + .078f + k * .046f}, M_PAINT); done(w); }
const Skin SK; const Tint STN{250, 247, 241}, STD{222, 219, 212}, CORN{218, 218, 213};
inline uint32_t cell(const Face& f, float x, int r) { vec3 p = fp(f, x, 0, 0); return hash2(int(std::floor(p.x * 7.3f)) * 13 + int(std::floor(p.y * 7.1f)), r * 31 + 5); }
inline void pane(World& w, const Face& f, const char* nm, float x, float y, float z0, float z1, float hw, Tint t = WHITE) { w.put(nm, fp(f, x, y, (z0 + z1) / 2), f.yaw, hw, (z1 - z0) / 2, t, 1, hashf(int(cell(f, x, int(z0 * 10)) & 0xffff), 77)); }
inline void ledge(World& w, const std::vector<vec2>& p, bool closed, float z, float h, float d, Tint t) { w.st.frame({0, 0, 0}); w.st.tint = t; mas::run(w.st, p, closed, mas::profile("string", h, d), z, LI); done(w); }
// weathered cornice with its architrave: z0 to z1, projection d
inline void crown(World& w, const std::vector<vec2>& p, bool closed, float z0, float z1, float d, int seed, float soot = .42f) { const float h = z1 - z0; std::vector<Prof> q{{0, z0}, {.05f, z0}, {.05f, z0 + h * .26f}, {.10f, z0 + h * .32f}, {.12f, z0 + h * .42f}, {d * .72f, z0 + h * .46f}, {d * .72f, z0 + h * .66f}, {d * .80f, z0 + h * .68f}, {d * .92f, z0 + h * .80f}, {d, z0 + h * .86f}, {d, z0 + h * .94f}, {0, z1}}; w.st.frame({0, 0, 0}); w.st.tint = CORN; mas::stones(w.st, p, closed, q, LI, 1.5f, soot, seed); done(w); }
}  // namespace wn
