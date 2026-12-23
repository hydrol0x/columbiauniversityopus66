// Northwest Corner Building (Rafael Moneo, 2010), Broadway and West 120th Street, with its bridges to Pupin and Chandler.
// Planes, column lines and storeys were fitted to six 4K views at once (plaza, Broadway, two drone flights); fin and louvre
// spacings were measured on squared-up walls: fins every .265 m up the wall (.204 m across them), louvres every .178 m.
//
// The whole box is one storey-high truss: storeys of 5.68 m between bays of about 6.5 m. A bay with a brace in it is closed by
// sheet metal with fins parallel to the brace; seen along the fins it is pale, seen across them dark, and the fins here are real
// blades, so that comes by itself. A bay without a brace has, from the top: a hood of louvres standing forward, a strip window, close louvres.
#include "campus.h"
namespace {
const float XW = -117.9f, XE = -98.0f, XG = -97.37f, XL = -98.2f, YS = 139.63f, YN = 199.51f, YG = 138.73f, XC = -104.97f, GE = 172.76f;      // walls; XG YG XC GE: the glass wall hung in front of them; XL: glazing of the campus level
const float Z0 = 53.28f, GH = 5.68f, ZT = 104.49f, ZR = 105.39f, ZF = 47.05f, TH = 2.84f, T0 = 59.32f;      // middle of the lowest ledge, storey, head of the top bays, roof edge, campus level, half storey of the glass wall and its foot
const std::vector<float> PE{YS, 146.64f, 153.13f, 159.65f, 166.34f, 173.15f, 179.38f, 185.87f, 192.3f, YN}, PV{YS, 147.25f, 153.78f, 160.44f, 167.0f, 173.65f, 180.0f, 186.1f, 192.64f, YN}, PS{XW, -110.89f, -104.82f, XE};
const Tint ALU{206, 208, 212}, SHADE{98, 124, 121}, PALE{164, 200, 192}, GRAN{212, 206, 204}, MUL{176, 190, 192}, W1{255, 255, 255}, STEEL{222, 226, 224}, INK{38, 42, 46};
const int NOB = 8;

struct Fr {     // one wall: x to the right seen from outside, y into the building
    World& w; MeshBuilder& m; vec2 o; float yaw, c, s;
    Fr(World& W, float x, float y, float a) : w(W), m(W.st), o{x, y}, yaw(a), c(std::cos(a)), s(std::sin(a)) {}
    vec3 at(float x, float y, float z) const { return {o.x + x * c - y * s, o.y + x * s + y * c, z}; }
    void on(Tint t = {}) { m.frame({o.x, o.y, 0}, yaw); m.tint = t; }
    void off() { m.tint = {}; m.frame({0, 0, 0}); }
    void box(float x0, float x1, float y0, float y1, float z0, float z1, Mat k, Tint t = {}, int skip = NOB) { on(t); m.box({x0, y0, z0}, {x1, y1, z1}, k, skip); off(); }
    void quad(float x0, float x1, float z0, float z1, float y, Mat k, Tint t = {}) { on(t); m.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, k); off(); }
    void put(const char* n, float x0, float x1, float z0, float z1, float y, Tint t, float seed = -1) { w.put(n, at((x0 + x1) / 2, y, (z0 + z1) / 2), yaw, (x1 - x0) / 2, (z1 - z0) / 2, t, 1, seed); }
    void clear(float x0, float x1, float z0, float z1, float y, Tint t = {214, 226, 222}, bool solid = true) { MeshBuilder& g = w.gl; g.frame({o.x, o.y, 0}, yaw); g.tint = t; g.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, M_GLASS); g.tint = {}; g.frame({0, 0, 0}); if (!solid) return; vec3 A = at(x0, y, z0), B = at(x1, y, z0), U{0, 0, std::min(3.f, z1 - z0)}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q); }
    void bar(vec2 a, vec2 b, float hw, float y0, float y1, Mat k, Tint t, bool back = false) { vec2 d = normalize(b - a), n{-d.y * hw, d.x * hw}; vec3 P[4] = {{a.x - n.x, y0, a.y - n.y}, {b.x - n.x, y0, b.y - n.y}, {b.x + n.x, y0, b.y + n.y}, {a.x + n.x, y0, a.y + n.y}}, U{0, y1 - y0, 0}; if (b.x < a.x) { std::swap(P[0], P[1]); std::swap(P[2], P[3]); std::swap(P[0], P[3]); std::swap(P[1], P[2]); } on(t); m.quad(P[0], P[1], P[2], P[3], k); m.quad(P[0] + U, P[1] + U, P[1], P[0], k); m.quad(P[3], P[2], P[2] + U, P[3] + U, k); if (back) m.quad(P[1] + U, P[0] + U, P[3] + U, P[2] + U, k); off(); }
    // face of sheet metal in panels about p long, a shut line between them
    void panels(float x0, float x1, float y0, float y1, float z0, float z1, float p, Tint t, int skip = NOB, Mat k = M_SASH) { int n = std::max(1, int((x1 - x0) / p + .5f)); float d = (x1 - x0) / n; Rng g(uint64_t((x0 + 200) * 71 + z0 * 13)); box(x0, x1, y0 + .02f, y1, z0, z1, k, {uint8_t(t.r / 3), uint8_t(t.g / 3), uint8_t(t.b / 3)}, skip | 1 | 2 | 16 | 32); for (int i = 0; i < n; i++) { float q = g.range(.97f, 1.02f); box(x0 + d * i + (i ? .006f : 0), x0 + d * (i + 1) - (i < n - 1 ? .006f : 0), y0, y1, z0, z1, k, {uint8_t(std::min(255.f, t.r * q)), uint8_t(std::min(255.f, t.g * q)), uint8_t(std::min(255.f, t.b * q))}, skip | (i ? 1 : 0) | (i < n - 1 ? 2 : 0)); } }
};
// seeds for the room shader: a bare window with its lamps on
float litSeed(Rng& g) { auto h = [](float p) { auto fr = [](float x) { return x - std::floor(x); }; p = fr(p * .1031f); p *= p + 33.33f; p *= p + p; return fr(p); }; for (int k = 0; k < 400; k++) { float s = g.f(), e = s * 911 + 1, b = h(e * 2.17f); if (b > .57f && b < .88f && h(e * 1.93f) > .93f) return s; } return .3f; }
Tint mul(Tint t, float q) { auto f = [&](uint8_t c) { return uint8_t(clampf(c * q, 0, 255)); }; return {f(t.r), f(t.g), f(t.b)}; }

// ---- prototypes, stretched to the bay ------------------------------------------------------
struct Skin {       // corners = offset in metres + anchor (-1..1) in the stretched square; the winding follows from the normal
    Mesh& M; float HW, HH;
    void quad(const std::array<vec3, 4>& p, const std::array<vec2, 4>& a, vec3 n, int c, int ao0 = 255, int ao1 = -1, bool own = true) {
        auto P = [&](int i) { return vec3{p[size_t(i)].x + a[size_t(i)].x * HW, p[size_t(i)].y, p[size_t(i)].z + a[size_t(i)].y * HH}; }; vec3 g = cross(P(2) - P(0), P(3) - P(1)); bool rev = dot(g, n) < 0; uint32_t b = uint32_t(M.v.size()); if (ao1 < 0) ao1 = ao0;
        for (int i = 0; i < 4; i++) { Vtx t{}; t.p = p[size_t(i)]; t.n = packN(normalize(n)); t.u = a[size_t(i)].x; t.v = a[size_t(i)].y; t.c[0] = t.c[1] = t.c[2] = uint8_t(c); t.mat = M_SASH; t.ex[0] = 128; t.ex[1] = own ? 255 : 0; t.ex[2] = uint8_t(i < 2 ? ao0 : ao1); t.ex[3] = 0; M.v.push_back(t); }
        if (rev) M.i.insert(M.i.end(), {b, b + 2, b + 1, b, b + 3, b + 2}); else M.i.insert(M.i.end(), {b, b + 1, b + 2, b, b + 2, b + 3}); }
    // bar along x from anchor u0 to u1: a quad between two edges given as (y, z)
    void strip(float u0, float u1, vec2 a, vec2 b, vec3 n, int c, int ao0 = 255, int ao1 = -1, float in0 = 0, float in1 = 0, bool own = true) { quad({vec3{in0, a.x, a.y}, vec3{-in1, a.x, a.y}, vec3{-in1, b.x, b.y}, vec3{in0, b.x, b.y}}, {vec2{u0, 0}, vec2{u1, 0}, vec2{u1, 0}, vec2{u0, 0}}, n, c, ao0, ao1, own); }
    void side(float u, float dx, vec2 lo, vec2 hi, float nx, int c, int ao = 255, bool own = true) { quad({vec3{dx, lo.x, lo.y}, vec3{dx, hi.x, lo.y}, vec3{dx, hi.x, hi.y}, vec3{dx, lo.x, hi.y}}, {vec2{u, 0}, vec2{u, 0}, vec2{u, 0}, vec2{u, 0}}, {nx, 0, 0}, c, ao, ao, own); }
    void post(float u, float w, float y0, float y1, float z0, float z1, int c, int ao = 255, bool own = true) { quad({vec3{-w, y0, z0}, vec3{w, y0, z0}, vec3{w, y0, z1}, vec3{-w, y0, z1}}, {vec2{u, 0}, vec2{u, 0}, vec2{u, 0}, vec2{u, 0}}, {0, -1, 0}, c, ao, ao, own); side(u, -w, {y0, z0}, {y1, z1}, -1, c, ao, own); side(u, w, {y0, z0}, {y1, z1}, 1, c, ao, own); }
};
const float FS = .204f, BR = .235f;      // spacing of the fins across them, half width of the flat brace
// the fins of a braced bay. m: this level draws every m-th fin, m times as large, so that light falls on it alike; open: no sheet behind
void fins(Mesh& M, int m, bool Nn, bool open) {
    Skin k{M, 3.05f, 2.62f}; const float L = std::sqrt(k.HW * k.HW + k.HH * k.HH), D = k.HW * k.HH / L, sg = Nn ? -1.f : 1.f, tip = -.085f, base = tip + .19f * m, b0 = .021f * m / D, b1 = .008f * m / D; const vec3 n{-k.HH / L, 0, k.HW / L};
    auto lo = [](float t) { return std::max(-1.f, -1.f - t); }; auto hi = [](float t) { return std::min(1.f, 1.f - t); };
    auto quad = [&](std::array<vec3, 4> p, vec3 nn, int c, int a0, int a1) { std::array<vec3, 4> o; std::array<vec2, 4> a; for (size_t i = 0; i < 4; i++) { o[i] = {0, p[i].y, 0}; a[i] = {p[i].x * sg, p[i].z}; } k.quad(o, a, {nn.x * sg, nn.y, nn.z}, c, a0, a1); };
    auto P = [&](float t, float y, bool end) { float u = end ? hi(t) : lo(t); return vec3{u, y, u + t}; };
    auto ridge = [&](float t, float hb, float ht, float yb, float yt, int c, int aob, bool caps) {     // tapered bar along v = u + t
        if (std::fabs(t) + hb > 1.97f) return; quad({P(t - hb, yb, false), P(t - hb, yb, true), P(t - ht, yt, true), P(t - ht, yt, false)}, n * -1.f, c, aob, 235); quad({P(t + hb, yb, false), P(t + hb, yb, true), P(t + ht, yt, true), P(t + ht, yt, false)}, n, c, aob, 255); quad({P(t - ht, yt, false), P(t - ht, yt, true), P(t + ht, yt, true), P(t + ht, yt, false)}, {0, -1, 0}, c, 255, 255);
        if (caps) for (bool e : {false, true}) quad({P(t - hb, yb, e), P(t + hb, yb, e), P(t + ht, yt, e), P(t - ht, yt, e)}, (t > 0) != e ? vec3{e ? 1.f : -1.f, 0, 0} : vec3{0, 0, e ? 1.f : -1.f}, c, aob, 255); };
    if (!open) { quad({vec3{-1, base, -1}, vec3{1, base, -1}, vec3{1, base, 1}, vec3{-1, base, 1}}, {0, -1, 0}, 246, 158, 158); if (m == 1) for (float u : {-.5f, 0.f, .5f}) k.quad({vec3{-.007f, base - .003f, 0}, vec3{.007f, base - .003f, 0}, vec3{.007f, base - .003f, 0}, vec3{-.007f, base - .003f, 0}}, {vec2{u, -1}, vec2{u, -1}, vec2{u, 1}, vec2{u, 1}}, {0, -1, 0}, 96, 150); }
    for (float t = (BR + FS * m * .62f) / D; t < 2; t += FS * m / D) for (float q : {-t, t}) ridge(q, b0, b1, base, tip, 255, open ? 190 : 118, m < 3);
    ridge(0, BR / D, BR / D, base, -.012f, 255, 170, true); if (m == 1) for (float u : {-.5f, 0.f, .5f}) quad({vec3{u - .0025f, -.015f, u - BR / D}, vec3{u + .0025f, -.015f, u - BR / D}, vec3{u + .0025f, -.015f, u + BR / D}, vec3{u - .0025f, -.015f, u + BR / D}}, {0, -1, 0}, 120, 220, 220);
}
// an open bay from its lower ledge up: close louvres, strip window (glass put in separately), hood. z = 0 is the middle of the ledge
void louvres(Mesh& M, int m) {
    Skin k{M, 3.05f, 0}; const float p = .178f * m; auto blade = [&](float z, float yo, float yi, float h, int c, bool ret) { k.strip(-1, 1, {yo, z}, {yi, z + h}, {0, -h, yo < yi ? yi - yo : .1f}, c, 235, 150); k.strip(-1, 1, {yo, z - .012f * m}, {yo, z}, {0, -1, 0}, c); k.strip(-1, 1, {yi, z + h - .03f * m}, {yo, z - .012f * m}, {0, h * .3f, -1}, c, 120, 190); if (ret) for (float s : {-1.f, 1.f}) k.side(s, 0, {yo, z - .012f * m}, {.12f, z + h * .55f}, s, c, 200); };
    // hood: dark glass far behind, uprights, blades 30 cm in front of the wall, the lip that carries them
    k.strip(-1, 1, {.34f, 2.9f}, {.34f, 5.48f}, {0, -1, 0}, 40, 150, 150, 0, 0, false); if (m < 4) for (float u : {-1.f, -.5f, 0.f, .5f, 1.f}) k.post(u, u * u > .9f ? .05f : .035f, -.10f, .30f, 2.95f, 5.46f, 176, 120);
    for (int i = 0; i < 13 / m; i++) blade(3.10f + p * i, -.34f, -.34f + .085f * m, .072f * m, 250, true); const float y = -.40f;
    k.strip(-1, 1, {y, 2.88f}, {y, 2.97f}, {0, -1, 0}, 255); k.strip(-1, 1, {y, 2.97f}, {.34f, 3.02f}, {0, 0, 1}, 255, 255, 110); k.strip(-1, 1, {.34f, 2.88f}, {y, 2.88f}, {0, 0, -1}, 214, 120, 210); for (float s : {-1.f, 1.f}) k.side(s, 0, {y, 2.88f}, {.30f, 2.97f}, s, 250, 230);
    // strip window: frame of thin bars on four panes, sill
    for (float u : {-1.f, -.5f, 0.f, .5f, 1.f}) k.post(u, .025f, .09f, .20f, 1.62f, 2.88f, 210, 200); k.strip(-1, 1, {-.11f, 1.52f}, {-.11f, 1.60f}, {0, -1, 0}, 255); k.strip(-1, 1, {-.11f, 1.60f}, {.20f, 1.63f}, {0, 0, 1}, 255, 255, 190);
    // close louvres before a pale sheet
    k.strip(-1, 1, {.05f, .2f}, {.05f, 1.55f}, {0, -1, 0}, 190, 90); for (int i = 0; i < 8 / m; i++) { float z = .235f + (m == 1 ? .165f : 1.32f / (8 / m)) * i; blade(z, -.10f, -.03f, .10f * m, 252, false); }
}
void kit(World& w) {
    auto glass = [&](const char* n, int code) { Proto q; q.name = n; q.dist[0] = 1e9f; q.radius = 4; q.shadow = false; MeshBuilder b; b.quad({-1, 0, -1}, {1, 0, -1}, {1, 0, 1}, {-1, 0, 1}, M_GLASS); for (auto& v : b.v) { v.u = v.p.x; v.v = v.p.z; v.p = {}; v.ex[0] = 128; v.ex[1] = 0; v.ex[3] = uint8_t(code); } q.lod[0].v = b.v; q.lod[0].i = b.i; w.addProto(std::move(q)); };
    glass("nc_tint", 14); glass("nc_dim", 17); glass("nc_room", 19);       // what stands behind the pane is one colour (the tint), an unlit room, a room chosen by the seed
    for (int v = 0; v < 4; v++) { Proto q; q.name = std::string(v & 2 ? "nc_open_" : "nc_fins_") + "ZN"[v & 1]; q.nlod = 3; q.dist[0] = 65; q.dist[1] = 170; q.dist[2] = 1e9f; q.radius = 5; q.shadow = false; for (int l = 0; l < 3; l++) fins(q.lod[l], l + 1, v & 1, v & 2); w.addProto(std::move(q)); }
    Proto q; q.name = "nc_louv"; q.nlod = 3; q.dist[0] = 70; q.dist[1] = 180; q.dist[2] = 1e9f; q.radius = 5; q.shadow = false; for (int l = 0; l < 3; l++) louvres(q.lod[l], 1 << l); w.addProto(std::move(q));
}
// ---- one wall of the truss: rows from the top storey down, columns left to right. Z N: brace rising to the right or to the left; w o: louvres and strip window, dark or lamp-lit; n: N whose far third is glass
void skin(Fr& f, const std::vector<float>& x, const std::vector<std::string>& rows, uint64_t seed, float endL, float endR) {
    Rng g(seed); const int n = int(x.size()) - 1, R = int(rows.size()); auto at = [&](int r, int c) { return r < 0 || r >= R || c < 0 || c >= n ? ' ' : rows[size_t(r)][size_t(c)]; }; auto blank = [](char k) { return k == ' ' || k == 'L'; };
    auto X0 = [&](int c) { return x[size_t(c)] + (c ? .19f : endL); }; auto X1 = [&](int c) { return x[size_t(c) + 1] - (c < n - 1 ? .19f : endR); };
    for (int r = 0; r < R; r++) { const float zb = Z0 + GH * (8 - r), zt = r ? zb + GH - .21f : ZT; for (int c = 0; c < n; c++) { const char k = at(r, c); const float a = X0(c), b = X1(c); if (blank(k)) continue;
            const float lo = r == 8 ? .44f : .21f; f.panels(a, b, 0, .75f, zb - (r == 8 ? .28f : .21f), zb + lo, 1.62f, ALU);
            if (k == 'Z' || k == 'N' || k == 'n') { f.put(k == 'Z' ? "nc_fins_Z" : "nc_fins_N", a + .01f, b - .01f, zb + lo + .01f, zt - .01f, 0, ALU); if (k == 'n') f.quad(a + (b - a) * .68f, b, zb + lo + .01f, zt - .01f, .098f, M_SASH, {44, 46, 48}); continue; }
            if (k == 'O' || k == 'P') { f.put(k == 'O' ? "nc_open_Z" : "nc_open_N", a + .01f, b - .01f, zb + lo + .01f, zt - .01f, 0, ALU); continue; }
            const float s = (zt - zb - .21f) / 5.26f; f.w.put("nc_louv", f.at((a + b) / 2, 0, zb), f.yaw, (b - a) / 2, 0, ALU, s); const float p = (b - a) / 4, z0 = zb + 1.6f * s, z1 = zb + 2.88f * s; const bool lit = k == 'o'; int lamp = g.f() < .3f ? int(g.range(0, 3.99f)) : -1;
            for (int i = 0; i < 4; i++) { float q = g.range(.85f, 1.1f), u = a + p * i; if (lit) f.put("nc_tint", u, u + p, z0, z1, .16f, mul({206, 150, 96}, q)); else if (g.f() < .42f) f.put("nc_tint", u, u + p, z0, z1, .16f, mul(SHADE, q * .92f)); else f.put("nc_dim", u, u + p, z0, z1, .16f, W1); if (i == lamp) f.quad(u + .3f, u + 1.0f, z1 - .30f, z1 - .22f, .145f, M_SIGN, {255, 238, 206}); } } }
    for (int c = 0; c <= n; c++) for (int r = 0; r < R; r++) { char l = at(r, c - 1), q = at(r, c); if (blank(l) && blank(q)) continue; const float zb = Z0 + GH * (8 - r) - .21f, zt = r ? zb + GH : ZT, zm = zb + (r ? GH : 5.98f) / 2, u = x[size_t(c)], a = c ? u - .19f : 0, b = c == 0 ? endL : c == n ? u : u + .19f, a1 = c == n ? u - endR : a;
        f.box(a1, b, .02f, .75f, zb, zt, M_SASH, {70, 71, 73}, NOB | 16 | 32); f.box(a1, b, 0, .75f, zb, zm - .006f, M_SASH, ALU, NOB | 16 | 32); f.box(a1, b, 0, .75f, zm + .006f, zt, M_SASH, mul(ALU, g.range(.975f, 1.015f)), NOB | 16 | 32); }
}
