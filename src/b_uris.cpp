// Uris Hall (Moore & Hutchins 1964, front addition by Peter Gluck 1986) and Meadmore's Curl on the lawn before it.
// Heights and outlines come from the city's 2017 lidar and the 2025 orthophoto; the bay layout, window frames, recess depths
// and the sculpture's corners were triangulated from the reference walk (372-382 s for the front, 464-532 s for the other sides).
#include "campus.h"
namespace {
const Mat UC = M_TERRACOTTA;                                       // smooth stone without a masonry pattern
const Tint FRONT{174, 176, 203}, FRONTD{164, 166, 191}, SHADE{98, 98, 112}, CAST{144, 141, 150}, WING{184, 173, 163}, CASTD{94, 92, 100}, ALUM{216, 220, 222}, SAGE{110, 130, 122}, GRILLE{84, 102, 97}, PLINTH{150, 150, 156}, SPAN{70, 68, 76};
const vec3 INDOOR{1.f, .86f, .66f};
const float FY = 69.55f, GZ = 47.75f, WY0 = 75.9f, WY1 = 117.15f, TX = 24.9f, TY0 = 84.6f, TY1 = 104.25f;       // front plane, terrace level, wings, tower

// window seeds by what the glass shader will show: 0 dark empty room, 1 blind drawn, 2 lit room
float roomSeed(Rng& g, int kind) { auto h = [](float p) { auto fr = [](float x) { return x - std::floor(x); }; p = fr(p * .1031f); p *= p + 33.33f; p *= p + p; return fr(p); }; for (int k = 0; k < 200; k++) { float s = g.f(), e = s * 911 + 1, b = h(e * 2.17f), l = h(e * 1.93f); if (kind == 0 ? b > .57f && b < .88f && l < .5f : kind == 1 ? b < .5f && l < .5f : b > .57f && b < .88f && l > .93f) return s; } return .3f; }
// wall-local drawing frame: x to the right along the wall seen from outside, y into the building, z absolute
struct Wall {
    World& w; MeshBuilder& m; vec2 o; float yaw, cs, sn;
    Wall(World& w_, float x, float y, float yaw_) : w(w_), m(w_.st), o{x, y}, yaw(yaw_), cs(std::cos(yaw_)), sn(std::sin(yaw_)) {}
    vec3 at(float x, float y, float z) const { return {o.x + x * cs - y * sn, o.y + x * sn + y * cs, z}; }
    void on(Tint t = {}) { m.frame({o.x, o.y, 0}, yaw); m.tint = t; }
    void off() { m.tint = {}; m.frame({0, 0, 0}); }
    void box(float x0, float x1, float y0, float y1, float z0, float z1, Mat mt, Tint t = {}, int skip = 0) { on(t); m.box({x0, y0, z0}, {x1, y1, z1}, mt, skip); off(); }
    void quad(float x0, float x1, float z0, float z1, float y, Mat mt, Tint t = {}) { on(t); m.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, mt); off(); }
    void wall(float x0, float x1, float z0, float z1, const std::vector<Opening>& op, float rev, Mat mt, Tint t = {}, float y = 0) { on(t); m.wall(x0, x1, z0, z1, op, rev, mt, y); off(); }
    void win(const char* n, float xc, float y, float z0, float z1, float ww, Tint sash, float seed = -1) { w.put(n, at(xc, y, (z0 + z1) / 2), yaw, ww / 2, (z1 - z0) / 2, sash, 1, seed); }
};
void slab(World& w, float x0, float y0, float x1, float y1, float z, Mat m, Tint t = {}) { w.st.frame({0, 0, 0}); w.st.tint = t; w.st.quad({x0, y0, z}, {x1, y0, z}, {x1, y1, z}, {x0, y1, z}, m); w.st.tint = {}; }
void body(World& w, float x0, float x1, float y0, float y1, float z0, float z1, Mat m, Tint t = {}, int skip = 16) { w.st.frame({0, 0, 0}); w.st.tint = t; w.st.box({std::min(x0, x1), y0, z0}, {std::max(x0, x1), y1, z1}, m, skip); w.st.tint = {}; }

// ---- curtain wall of the 1964 building ----
struct Band { float z0, z1; int kind; };        // 0 ribbed spandrel, 1 window, 2 pale metal, 3 dark screen
struct Curtain { float finW, jamb, mull, proud, zMull, sill; Tint stone, alu; };   // concrete fin, aluminium jamb either side, middle mullion (up to zMull), projection of the fins
void curtain(Wall f, float x0, int n, float pitch, const std::vector<Band>& bands, float zf0, float zf1, Curtain c, Rng& g) {
    const float hw = c.finW / 2; for (int k = 0; k <= n; k++) { float x = x0 + k * pitch; f.box(x - hw, x + hw, -c.proud, .05f, zf0, zf1, UC, c.stone, 8 | 16); }
    for (int k = 0; k < n; k++) { const float a = x0 + k * pitch + hw, b = x0 + (k + 1) * pitch - hw, m = (a + b) / 2, h = c.mull / 2;
        f.box(m - h, m + h, -c.proud * .55f, .05f, zf0, c.zMull, M_SASH, c.alu, 8 | 16); f.box(a, a + c.jamb, -c.proud * .45f, .05f, zf0, c.zMull, M_SASH, c.alu, 1 | 8 | 16); f.box(b - c.jamb, b, -c.proud * .45f, .05f, zf0, c.zMull, M_SASH, c.alu, 2 | 8 | 16);
        for (auto& q : bands) {
            if (q.kind == 2) { f.quad(a, b, q.z0, q.z1, -.02f, M_SASH, {176, 186, 200}); f.on({150, 160, 178}); for (int i = 1; i < 6; i++) { const float z = q.z0 + (q.z1 - q.z0) * i / 6; f.m.quad({a, -.026f, z}, {b, -.026f, z}, {b, -.026f, z + .03f}, {a, -.026f, z + .03f}, M_SASH); } f.off(); continue; }
            if (q.kind == 1) f.box(a, b, -.05f, .02f, q.z0, q.z0 + c.sill, M_SASH, c.alu, 1 | 2 | 8), f.box(a, b, -.03f, .02f, q.z0 + .50f, q.z0 + .57f, M_SASH, c.alu, 1 | 2 | 8);      // sill and the low transom
            for (int s = 0; s < 2; s++) { const float l = s ? m + h : a + c.jamb, r = s ? b - c.jamb : m - h;
                if (q.kind == 1) { f.win("win_fixed", (l + r) / 2, .02f, q.z0 + .05f, q.z1, r - l, c.alu, roomSeed(g, g.f() < .10f ? 2 : g.f() < .12f ? 1 : 0)); }
                else if (q.kind == 3) { f.quad(l, r, q.z0, q.z1, 0, M_SASH, {40, 44, 60}); f.on({112, 120, 138}); const int nr = 19, nc = 5; const float dz = (q.z1 - q.z0) / nr, dx = (r - l) / nc; for (int i = 0; i <= nr; i++) { const float z = std::min(q.z0 + i * dz, q.z1 - .06f); f.m.quad({l, -.006f, z}, {r, -.006f, z}, {r, -.006f, z + .06f}, {l, -.006f, z + .06f}, M_SASH); } for (int i = 1; i < nc; i++) { const float x = l + i * dx; f.m.quad({x - .025f, -.007f, q.z0}, {x + .025f, -.007f, q.z0}, {x + .025f, -.007f, q.z1}, {x - .025f, -.007f, q.z1}, M_SASH); } f.off(); }
                else { f.quad(l, r, q.z0, q.z1, 0, M_SASH, SPAN); f.on({50, 48, 55}); for (float x = l + .05f; x < r - .03f; x += .12f) f.m.quad({x, -.006f, q.z0}, {x + .045f, -.006f, q.z0}, {x + .045f, -.006f, q.z1}, {x, -.006f, q.z1}, M_SASH); f.off(); f.box(l, r, -.05f, .02f, q.z1 - .05f, q.z1, M_SASH, c.alu, 1 | 2 | 8); } } } }
}

// ---- the 1980s front ----
void front(World& w, Rng& g) {
    Wall f(w, 0, FY, 0); auto& m = w.st; const size_t v0 = m.v.size(); const float X = 24.6f, HW = 1.5f, SX = 4.80f, SW = .585f, GX = 2.2f; const float col[3] = {8.88f, 14.85f, 20.6f};
    const float up[2] = {57.02f, 60.29f}, lo[2] = {53.27f, 56.55f}, gr[2] = {GZ, 52.45f};       // recess sill and head of each storey
    const float sm[3][2] = {{51.35f, 52.50f}, {54.51f, 55.66f}, {58.22f, 59.37f}};              // the little square windows
    const float notch = 61.1f, mid = 60.95f, top = 62.12f, gtop = 60.45f, gbot = 53.62f, head = 51.25f;
    auto row = [&](const float* r, const float* s, float z0, float z1) { std::vector<Opening> q; for (int k = 2; k >= 0; k--) q.push_back({-col[k], r[0], r[1], HW}); q.push_back({-SX, s[0], s[1], SW}); if (z1 > z0) q.push_back({0, z0, z1, GX + .02f}); q.push_back({SX, s[0], s[1], SW}); for (int k = 0; k < 3; k++) q.push_back({col[k], r[0], r[1], HW}); return q; };
    f.wall(-X, X, 47.2f, 53.0f, row(gr, sm[0], GZ, head), .9f, UC, FRONT); f.wall(-X, X, 53.0f, 56.8f, row(lo, sm[1], gbot, 56.8f), .9f, UC, FRONT);
    f.wall(-X, X, 56.8f, notch, row(up, sm[2], 56.8f, gtop), .9f, UC, FRONT);
    for (float s : {-1.f, 1.f}) { const float a = std::min(s * 5.3f, s * X), b = std::max(s * 5.3f, s * X); f.box(a, b, 0, .5f, notch, top, UC, FRONT, 16); f.box(std::min(s * 2.15f, s * 5.3f), std::max(s * 2.15f, s * 5.3f), .02f, .5f, notch - .03f, notch, UC, FRONT, 16); }
    // parapet drops over the entrance axis; behind it a low screen wall swells into a shallow arc
    { std::vector<vec2> p{{-6.45f, 1.75f}, {-2.6f, 1.75f}}; for (int k = 1; k < 10; k++) { float t = -1 + k / 5.f; p.push_back({2.6f * t, 1.75f + .8f * std::sqrt(std::max(0.f, 1 - t * t))}); } p.push_back({2.6f, 1.75f}); p.push_back({6.45f, 1.75f}); for (size_t k = 0; k + 1 < p.size(); k++) { vec2 a = p[k], b = p[k + 1]; f.on(FRONT); m.quad({a.x, a.y, 60.7f}, {b.x, b.y, 60.7f}, {b.x, b.y, 61.8f}, {a.x, a.y, 61.8f}, UC); m.quad({b.x, b.y + .3f, 60.7f}, {a.x, a.y + .3f, 60.7f}, {a.x, a.y + .3f, 61.8f}, {b.x, b.y + .3f, 61.8f}, UC); m.quad({a.x, a.y, 61.8f}, {b.x, b.y, 61.8f}, {b.x, b.y + .3f, 61.8f}, {a.x, a.y + .3f, 61.8f}, UC); f.off(); } for (float s : {-1.f, 1.f}) f.box(s * 6.3f - .15f, s * 6.3f + .15f, .5f, 2.05f, 60.7f, 61.8f, UC, FRONT, 16); }
    // grey granite plinth, cut by the ground-floor recesses
    { float at = -X - .02f; for (float x : {-20.6f, -14.85f, -8.88f, 0.f, 8.88f, 14.85f, 20.6f, 99.f}) { const float h = x == 0 ? GX : HW, e = std::min(x - h, X + .02f); f.box(at, e, -.03f, .02f, 47.2f, 48.58f, M_GRANITE, PLINTH, 8 | 16); at = x + h; } }
    // the two upper storeys: a frame set .4 back, the window half a metre deeper with a sage-green cross well above the middle
    for (float s : {-1.f, 1.f}) for (int k = 0; k < 3; k++) { const float x = s * col[k];
        for (int r = 0; r < 2; r++) { const float a = r ? up[0] : lo[0], c = r ? up[1] : lo[1], z0 = a + .80f, z1 = z0 + 2.03f; const bool lamp = r && s > 0 && k == 0;
            f.wall(x - HW, x + HW, a, c, {{x, z0, z1, 1.04f}}, .56f, UC, FRONT, .40f); f.win("win_fixed", x, .94f, z0, z1, 2.08f, SAGE, roomSeed(g, !lamp && g.f() < .12f ? 1 : 0));
            f.box(x - .085f, x + .085f, .80f, .94f, z0, z1, M_SASH, SAGE, 8 | 16 | 32); f.box(x - 1.04f, x + 1.04f, .82f, .94f, z1 - .91f, z1 - .74f, M_SASH, SAGE, 1 | 2 | 8);
            if (lamp) f.box(x + .26f, x + .46f, .925f, .935f, z0 + .62f, z0 + .84f, M_LAMPGLOW, {255, 206, 140}, 8);
            f.box(x - HW, x + HW, .02f, .40f, c - .045f, c - .001f, UC, SHADE, 1 | 2 | 8 | 32); f.box(x - 1.04f, x + 1.04f, .42f, .92f, z1 - .04f, z1 - .001f, UC, SHADE, 1 | 2 | 8 | 32); }
        // ground floor: a pier between two slots; high lights on the inner columns, open vestibules at the ends
        f.box(x - HW, x + HW, .02f, .9f, gr[1] - .045f, gr[1] - .001f, UC, SHADE, 1 | 2 | 8 | 32); f.box(x - .35f, x + .35f, .10f, .92f, GZ, gr[1], UC, FRONT, 8 | 16 | 32);
        if (k < 2) { for (float e : {-1.f, 1.f}) { const float a = std::min(x + e * .35f, x + e * HW), b = std::max(x + e * .35f, x + e * HW); f.box(a, b, .20f, .92f, GZ, 51.17f, UC, FRONTD, 1 | 2 | 8 | 16); f.box(a, b, .16f, .22f, GZ, GZ + .14f, M_GRANITE, {70, 70, 76}, 1 | 2 | 8 | 16); f.win("win_fixed", (a + b) / 2, .88f, 51.17f, 52.45f, b - a, {90, 104, 98}, roomSeed(g, g.f() < .12f ? 1 : 0)); } }
        else if (s < 0) f.quad(x - HW, x + HW, GZ, gr[1], .9f, UC, {150, 143, 150});
        else { const Tint BRN{122, 88, 66}; f.box(x - HW, x - HW + .02f, .9f, 2.1f, GZ, gr[1], M_PAINT, BRN, 1); f.box(x + HW - .02f, x + HW, .9f, 2.1f, GZ, gr[1], M_PAINT, BRN, 2); f.box(x - HW, x + HW, .9f, 2.1f, gr[1], gr[1] + .05f, M_PAINT, {150, 120, 96}, 32); f.quad(x - HW, x + HW, GZ, gr[1], 2.1f, M_PAINT, BRN);
            for (float e : {-1.f, 1.f}) { f.win("door_bronze", x + e * .74f, 2.04f, GZ, 50.35f, 1.40f, {72, 52, 40}); f.win("win_fixed", x + e * .74f, 2.04f, 50.4f, 52.3f, 1.40f, {92, 70, 54}, .3f); f.box(x + e * .8f - .14f, x + e * .8f + .14f, 1.2f, 1.48f, gr[1] - .02f, gr[1] + .01f, M_LAMPGLOW, {}, 32); }
            f.box(x - HW + .02f, x - HW + .14f, .52f, .68f, 50.35f, 50.75f, M_LAMPGLOW); light(w, f.at(x, .9f, 51.6f), INDOOR, 620, 7); light(w, f.at(x - 1.2f, .4f, 50.5f), INDOOR, 260, 5); } }
    for (float s : {-1.f, 1.f}) for (int r = 0; r < 3; r++) { f.win("win_fixed", s * SX, .87f, sm[r][0], sm[r][1], SW * 2, {60, 70, 68}, roomSeed(g, 0)); f.box(s * SX - SW, s * SX + SW, .02f, .86f, sm[r][1] - .04f, sm[r][1] - .001f, UC, SHADE, 1 | 2 | 8 | 32); }
    // the green grille: nine deep fins on five rails before two storeys of glass
    for (int k = 0; k < 4; k++) { const float x = -1.65f + 1.1f * k; f.win("win_fixed", x, .52f, 56.95f, gtop, 1.1f, {96, 116, 114}, roomSeed(g, 0)); f.win("win_fixed", x, .52f, gbot, 56.75f, 1.1f, {40, 50, 48}, roomSeed(g, 0)); }
    f.box(-GX, GX, .30f, .55f, 56.72f, 56.98f, M_SASH, {70, 86, 82}, 1 | 2 | 8);
    for (int k = 0; k < 10; k++) { const float x = -2.025f + .45f * k; if (k == 9) break; f.box(x + .225f - .085f, x + .225f + .085f, -.20f, .06f, gbot, gtop + .05f, M_SASH, GRILLE, 0); }
    for (float s : {-1.f, 1.f}) f.box(s * 2.17f - .05f, s * 2.17f + .05f, -.20f, .06f, gbot, gtop + .05f, M_SASH, GRILLE, 0);
    for (float z : {53.62f, 55.09f, 56.80f, 57.10f, 58.80f, 60.42f}) f.box(-GX - .02f, GX + .02f, -.14f, .10f, z, z + .08f, M_SASH, GRILLE, 0);
    for (float z : {55.09f, 58.80f}) for (float s : {-1.f, 1.f}) { const float a = s * GX, b = s * (SX - SW); f.box(std::min(a, b), std::max(a, b), -.06f, .01f, z - .01f, z + .10f, M_SASH, {62, 84, 78}, 8); }
    f.box(-GX - .03f, GX + .03f, -.05f, .2f, 53.02f, gbot, UC, FRONT, 0); f.box(-GX, GX, -.055f, -.045f, 53.22f, 53.28f, UC, SHADE, 8);
    // entrance: a dim coppery band in two lights over four pale-framed leaves, each with a tall upper and a low lower light
    { const Tint AL{132, 136, 152}, CU{104, 68, 52}; const float yd = .90f; f.quad(-GX, GX, 50.25f, head, yd + .12f, M_SASH, CU); for (float x : {-1.45f, -.75f, 1.0f}) f.box(x - .07f, x + .07f, yd + .06f, yd + .11f, 50.90f, 50.98f, M_LAMPGLOW);
      f.box(-GX, GX, yd - .06f, yd + .12f, 49.98f, 50.25f, M_SASH, AL, 1 | 2 | 8); f.box(-.07f, .07f, yd - .04f, yd + .12f, 50.25f, head, M_SASH, AL, 8 | 16 | 32); f.box(-.20f, .20f, yd - .04f, yd + .12f, GZ, 49.98f, M_SASH, AL, 8 | 16 | 32);
      for (float s : {-1.f, 1.f}) { f.box(std::min(s * 2.12f, s * GX), std::max(s * 2.12f, s * GX), yd - .03f, yd + .12f, GZ, 49.98f, M_SASH, AL, 8 | 16 | 32); f.box(s * 1.16f - .12f, s * 1.16f + .12f, yd - .02f, yd + .12f, GZ, 49.98f, M_SASH, AL, 8 | 16 | 32);
          for (float x : {.62f, 1.70f}) { const float ww = .84f, a = s * x - ww / 2, b = s * x + ww / 2; f.win("win_fixed", s * x, yd + .04f, 48.95f, 49.98f, ww, AL, roomSeed(g, 0)); f.win("win_fixed", s * x, yd + .04f, 48.08f, 48.66f, ww, AL, roomSeed(g, 0)); f.box(a, b, yd, yd + .08f, GZ, 48.10f, M_SASH, AL, 1 | 2 | 8 | 16); f.box(a, b, yd - .01f, yd + .06f, 48.64f, 48.97f, M_SASH, AL, 1 | 2 | 8); f.box(a + .10f, b - .10f, yd + .02f, yd + .03f, 49.08f, 49.80f, M_PAINT, x < 1 ? Tint{52, 54, 104} : Tint{46, 58, 100}, 8); }
          f.on(); for (float x : {1.09f, 1.23f}) m.tube({{s * x, yd - .02f, 48.70f}, {s * x, yd - .09f, 48.74f}, {s * x, yd - .09f, 49.24f}, {s * x, yd - .02f, 49.28f}}, .014f, 6, M_ALU); f.off(); }
      f.quad(-GX, GX, 47.2f, GZ, .0f, M_GRANITE, PLINTH); slab(w, -GX, FY, GX, FY + yd + .2f, GZ + .004f, M_GRANITE, {120, 116, 118});
      light(w, f.at(0, -.6f, 50.7f), INDOOR, 700, 9); }
    for (float s : {-1.f, 1.f}) for (int k = 0; k < 3; k++) slab(w, s * col[k] - HW, FY, s * col[k] + HW, FY + (k == 2 && s > 0 ? 2.1f : .92f), GZ + .004f, M_GRANITE, {120, 116, 118});
    // blue folding sign beside the doors
    { const float x = 3.12f, z = GZ, y = -.95f; f.box(x - .43f, x + .43f, y, y + .05f, z + .84f, z + 1.98f, M_PAINT, {30, 100, 172}); for (float e : {1.68f, 1.36f, 1.06f}) f.box(x + .10f, x + .32f, y - .005f, y, z + e, z + e + .13f, M_SASH, {196, 212, 226}); f.box(x - .40f, x + .40f, y, y + .04f, z + .62f, z + .72f, M_PAINT, {176, 186, 196}); for (float e : {-.38f, .38f}) { f.on({120, 124, 128}); m.tube({{x + e, y + .03f, z}, {x + e, y + .03f, z + 1.9f}}, .016f, 6, M_ALU); m.tube({{x + e, y + .55f, z}, {x + e, y + .05f, z + 1.1f}}, .016f, 6, M_ALU); f.off(); } f.box(x - .38f, x + .38f, y + .01f, y + .05f, z + .10f, z + .14f, M_ALU, {120, 124, 128}); }
    for (size_t k = v0; k < m.v.size(); k++) if (m.v[k].mat == UC && m.v[k].p.z > 60.5f) { const float t = 1 - .30f * clampf((m.v[k].p.z - 60.4f) / 1.7f, 0, 1); for (int c = 0; c < 3; c++) m.v[k].c[c] = uint8_t(m.v[k].c[c] * t); }      // the parapet has darkened towards its top
    for (float x : {-2.3f, 0.f, 2.3f}) { m.tint = {60, 58, 62}; const float za = w.groundZ(x, 64.6f); m.tube({{x, 64.7f, za + .55f}, {x, 64.62f, za + .80f}, {x, 64.8f, za + .90f}, {x, 68.95f, GZ + .92f}, {x, 69.12f, GZ + .84f}, {x, 69.06f, GZ + .60f}}, .022f, 7, M_IRON); for (float yy : {65.0f, 66.9f, 68.8f}) { const float zz = mix(za, GZ, clampf((yy - 64.9f) / 4.f, 0, 1)); m.cyl({x, yy, zz - .1f}, {x, yy, zz + .90f}, .022f, .022f, 7, M_IRON, false); } m.tint = {}; }
    // block sides, roof, stair heads and skylights
    for (int s = 0; s < 2; s++) { Wall e(w, s ? X : -X, s ? FY : TY0, s ? PI / 2 : -PI / 2); const float L = TY0 - FY;
        if (s) e.wall(0, L, 47.2f, 62.12f, {}, 0, UC, FRONTD); else { e.wall(0, L, 47.2f, 62.12f, {{L - 2.6f, 50.5f, 52.4f, 1.7f}}, 1.4f, UC, FRONTD); e.quad(L - 4.3f, L - .9f, 50.5f, 52.4f, 1.4f, UC, CASTD); for (float x : {L - 3.4f, L - 1.8f}) { e.box(x - .12f, x + .12f, .6f, .84f, 52.36f, 52.41f, M_LAMPGLOW, {}, 32); light(w, e.at(x, .7f, 52.1f), INDOOR, 260, 5); } }
        body(w, s ? X - .4f : -X, s ? X : -X + .4f, FY + .5f, TY0, 60.7f, 62.12f, UC, FRONT, 16 | (s ? 2 : 1)); body(w, s ? 16.1f : -21.0f, s ? 20.7f : -16.2f, 76.2f, 83.0f, 60.7f, 62.8f, UC, CAST); slab(w, s ? 16.4f : -20.7f, 76.5f, s ? 20.4f : -16.5f, 82.7f, 62.81f, M_ROOFTAR); body(w, s ? 18.0f : -19.0f, s ? 19.0f : -18.0f, 79.0f, 80.0f, 62.8f, 63.2f, M_SASH, {210, 212, 214}); }
    slab(w, -X + .3f, FY + .3f, X - .3f, TY0, 60.75f, M_ROOFTAR, {120, 118, 130}); body(w, -1.55f, 1.55f, 77.4f, 80.6f, 60.7f, 61.15f, M_SASH, ALUM); body(w, -1.4f, 1.4f, 77.55f, 80.45f, 61.1f, 61.22f, M_GLASS, {150, 176, 168}); body(w, 5.7f, 8.8f, 75.8f, 80.0f, 60.7f, 61.2f, M_SASH, ALUM); body(w, 5.95f, 8.55f, 76.05f, 79.75f, 61.15f, 61.27f, M_GLASS, {110, 130, 122});
    body(w, 10.4f, 12.6f, 79.8f, 81.6f, 60.75f, 62.0f, M_ALU, {190, 192, 194}); body(w, 11.1f, 11.9f, 76.8f, 77.6f, 60.75f, 61.4f, M_ALU, {200, 202, 204});
}

// ---- side wings: twelve curtain bays on a projecting lip, recessed ground floor of piers and blinds ----
void wings(World& w, Rng& g) {
    const float len = WY1 - WY0, p = 2.95f, a0 = (len - 12 * p) / 2, zl = 51.5f, zr = 61.55f, X = 24.6f; const std::vector<Band> B{{zl, 54.0f, 0}, {54.0f, 55.97f, 1}, {55.97f, 57.67f, 0}, {57.67f, 59.65f, 1}, {59.65f, zr, 0}};
    for (int s = 0; s < 2; s++) { const float x = s ? 34.75f : -34.7f, xi = s ? X : -X; Wall f(w, x, s ? WY0 : WY1, s ? PI / 2 : -PI / 2); const float pr = .42f, back = pr;       // the curtain hangs inside the outer plane, fins end on it
        Wall c(w, f.at(0, back, 0).x, f.at(0, back, 0).y, f.yaw); curtain(c, a0, 12, p, B, zl, zr, {.55f, .02f, .09f, pr, zr, .06f, WING, {132, 142, 158}}, g);
        f.wall(0, a0 - .275f, 47.2f, 61.75f, {}, 0, UC, WING); f.wall(a0 + 12 * p + .275f, len, 47.2f, 61.75f, {}, 0, UC, WING); f.box(a0 - .275f, a0 - .27f, 0, back + .3f, 47.2f, zr, UC, WING, 1 | 8); f.box(a0 + 12 * p + .27f, a0 + 12 * p + .275f, 0, back + .3f, 47.2f, zr, UC, WING, 2 | 8);
        f.box(-.03f, len + .03f, -.03f, .5f, 61.6f, 61.78f, M_SASH, {86, 84, 92}, 0); for (int k = 0; k < 4; k++) { const float t = a0 + p * (1.5f + 3 * k); f.box(t - .16f, t + .16f, -.22f, -.02f, 61.72f, 61.95f, M_PAINT, {28, 28, 30}); }          // roof edge and its floodlights
        const float e0 = a0 - .80f, e1 = a0 + 12 * p + .80f; f.box(e0, e1, -.46f, back, zl - .20f, zl + .02f, UC, {236, 236, 250}, 8); f.box(e0, e1, -.42f, back, zl - .45f, zl - .20f, UC, CASTD, 8 | 32);
        for (int k = 0; k <= 12; k++) { const float t = a0 + k * p; f.box(t - .30f, t + .30f, .12f, .8f, 47.2f, zl - .45f, UC, WING, 8 | 16 | 32); }
        for (int k = 0; k < 12; k++) { const float a = a0 + k * p + .30f, b = a + p - .60f, m = (a + b) / 2; f.box(a, b, .42f, .8f, 47.2f, 48.75f, UC, {104, 100, 108}, 1 | 2 | 8 | 16); const bool lit = g.f() < .22f; for (float e : {-1.f, 1.f}) f.win("win_transom", m + e * (b - a) / 4, .66f, 48.75f, zl - .45f, (b - a) / 2 - .03f, {150, 152, 150}, roomSeed(g, lit ? 2 : g.f() < .25f ? 1 : 0)); if (k % 5 == 3) f.box(m + .25f, m + .95f, .32f, .62f, 48.8f, 49.25f, M_ALU, {170, 172, 170}, 8); }
        // blank south return with the glazed stair slit in the corner, blank north end
        const float l = std::fabs(x - xi); Wall r(w, s ? xi : x, WY0, 0); const float sa = s ? 0 : l - 1.0f, sb = s ? 1.0f : l; r.wall(s ? 1.0f : 0, s ? l : l - 1.0f, 47.2f, 61.75f, {}, 0, UC, WING); r.box(s ? 1.0f : l - 1.005f, s ? 1.005f : l - 1.0f, 0, .7f, 47.2f, 61.75f, UC, WING, 8); r.box(sa, sb, .1f, .75f, 61.45f, 61.75f, UC, CASTD, 8);
        for (int k = 0; k < 9; k++) { const float z = 47.75f + 1.52f * k; r.win("win_fixed", (sa + sb) / 2 - .24f, .60f, z, z + 1.5f, .46f, {44, 44, 48}, roomSeed(g, 0)); r.win("win_fixed", (sa + sb) / 2 + .24f, .60f, z, z + 1.5f, .46f, {44, 44, 48}, roomSeed(g, 0)); r.box(sa, sb, .46f, .62f, z - .07f, z + .05f, M_PAINT, {38, 38, 42}, 1 | 2 | 8); }
        Wall n(w, s ? x : xi, WY1, PI); n.wall(0, l, 47.2f, 61.75f, {}, 0, UC, WING); if (s) { n.box(4.6f, 7.2f, -.04f, .05f, 50.8f, 52.3f, M_SASH, {70, 68, 66}); for (int k = 0; k < 9; k++) n.box(4.68f, 7.12f, -.08f, -.03f, 50.88f + .155f * k, 50.94f + .155f * k, M_SASH, {112, 108, 104}, 8); n.box(4.4f, 5.3f, -.05f, .05f, 60.1f, 60.8f, M_SASH, {96, 92, 88}); }
        slab(w, std::min(x, xi), WY0, std::max(x, xi), WY1, 60.75f, M_GRAVEL, {214, 204, 190}); body(w, s ? x - .35f : x, s ? x : x + .35f, WY0, WY1, 60.7f, 61.6f, UC, WING, 16 | (s ? 2 : 1)); body(w, x, xi, WY0, WY0 + .35f, 60.7f, 61.75f, UC, WING, 4 | 16); body(w, x, xi, WY1 - .35f, WY1, 60.7f, 61.75f, UC, WING, 8 | 16);
        for (float yy : {80.6f, 88.0f, 96.4f, 103.0f}) body(w, s ? 27.4f : -28.2f, s ? 28.2f : -27.4f, yy, yy + .8f, 60.7f, 61.15f, M_ALU, {170, 168, 164}); }
}

// ---- the slab: fourteen bays between blank ends, an open slot under the crown, cooling plant on the roof ----
void tower(World& w, Rng& g) {
    const float len = 2 * TX, p = 2.92f, a0 = (len - 14 * p) / 2, z0 = 60.6f, cap = 85.62f, pr = .45f; const std::vector<Band> B{{60.75f, 62.95f, 1}, {62.95f, 64.32f, 0}, {64.32f, 66.52f, 1}, {66.52f, 67.88f, 0}, {67.88f, 70.07f, 1}, {70.07f, 71.45f, 0}, {71.45f, 73.66f, 1}, {73.66f, 75.04f, 0}, {75.04f, 77.19f, 1}, {77.19f, 78.63f, 0}, {78.63f, 82.3f, 3}, {82.3f, 84.72f, 2}};
    for (int s = 0; s < 2; s++) { Wall f(w, s ? TX : -TX, s ? TY1 : TY0, s ? PI : 0); Wall c(w, f.at(0, pr, 0).x, f.at(0, pr, 0).y, f.yaw); const float a = a0 - .35f, b = len - a, top = s ? 85.92f : cap; curtain(c, a0, 14, p, B, z0, cap - .28f, {.70f, .06f, .22f, pr, 82.3f, .09f, CAST, {186, 194, 206}}, g);
        f.wall(0, a, z0, cap, {}, 0, UC, CAST); f.wall(b, len, z0, cap, {}, 0, UC, CAST); f.box(a - .005f, a, 0, .8f, z0, cap, UC, CAST, 1 | 8); f.box(b, b + .005f, 0, .8f, z0, cap, UC, CAST, 2 | 8);
        f.on(CAST); f.m.quad({a, pr - .02f, 84.72f}, {b, pr - .02f, 84.72f}, {b, pr + .35f, 84.72f}, {a, pr + .35f, 84.72f}, M_SASH); f.m.quad({b, pr + .35f, 83.1f}, {a, pr + .35f, 83.1f}, {a, pr + .35f, 84.72f}, {b, pr + .35f, 84.72f}, UC); f.off();        // the panels stop short of the crown: sky or plant shows through the slot
        f.box(0, len, -.02f, .9f, cap - .30f, cap, UC, CAST); if (top > cap) f.box(a0 + 1, len - a0 - 1, .4f, .9f, cap, top, UC, CAST, 16);
        Wall e(w, s ? -TX : TX, s ? TY1 : TY0, s ? -PI / 2 : PI / 2); e.wall(0, TY1 - TY0, z0, cap, {}, 0, UC, CAST); e.on(CAST); e.m.quad({TY1 - TY0, .4f, 83.1f}, {0, .4f, 83.1f}, {0, .4f, cap}, {TY1 - TY0, .4f, cap}, UC); e.off(); e.box(0, TY1 - TY0, 0, .4f, cap - .01f, cap, UC, CAST, 16);
        for (float t : {0.f, a}) { const float t1 = t == 0 ? a : len, t0 = t == 0 ? 0 : b; f.on(CAST); f.m.quad({t1, .8f, 83.1f}, {t0, .8f, 83.1f}, {t0, .8f, cap}, {t1, .8f, cap}, UC); f.off(); } }
    slab(w, -TX, TY0 + .3f, TX, TY1 - .3f, 83.12f, M_ROOFTAR);
    // screened plant deck: pale frame, steel cross beams, six fans on four cooling towers, a small penthouse between them
    const float px0 = -20.8f, px1 = 20.9f, py0 = 89.2f, py1 = 102.9f, zp = 90.18f; const Tint ST{118, 92, 88}, CT{206, 206, 200}; for (int s = 0; s < 2; s++) { body(w, px0, px1, s ? py1 - .3f : py0, s ? py1 : py0 + .3f, 83.1f, 88.9f, UC, CASTD); body(w, px0, px1, s ? py1 - .4f : py0, s ? py1 : py0 + .4f, 89.55f, zp, UC, CAST, 0); body(w, s ? px1 - .3f : px0, s ? px1 : px0 + .3f, py0, py1, 83.1f, 88.9f, UC, CASTD); body(w, s ? px1 - .4f : px0, s ? px1 : px0 + .4f, py0, py1, 89.55f, zp, UC, CAST, 0); for (int k = 0; k <= 14; k++) { const float x = mix(px0 + .15f, px1 - .15f, k / 14.f); body(w, x - .12f, x + .12f, s ? py1 - .35f : py0 + .05f, s ? py1 - .05f : py0 + .35f, 88.9f, 89.55f, UC, CAST, 16 | 32); } }
    slab(w, px0, py0, px1, py1, 87.1f, M_ROOFTAR, {110, 104, 106}); for (float x : {-13.0f, -3.0f, 3.0f, 13.3f}) body(w, x - .12f, x + .12f, py0, py1, 89.9f, 90.2f, M_PAINT, ST, 0); for (float s : {-1.f, 1.f}) { body(w, s * 3.0f, s * 13.2f, 92.3f, 92.5f, 90.1f, 90.35f, M_PAINT, ST, 0); w.st.tint = {190, 188, 184}; for (int k = 0; k < 4; k++) { const float x = s * (13.9f + 1.55f * k); w.st.tube({{x, py0 + .3f, 89.9f}, {x + s * 1.3f * (k & 1 ? -1 : 1), 93.0f, 89.9f}}, .07f, 5, M_PAINT); } w.st.tint = {}; }
    struct Ct { float x0, x1; std::vector<float> f; float r; }; for (auto& c : std::vector<Ct>{{-19.0f, -14.1f, {-16.5f}, 2.15f}, {-12.3f, -4.3f, {-10.2f, -6.4f}, 1.9f}, {4.6f, 12.7f, {6.4f, 10.1f}, 1.85f}, {14.2f, 19.1f, {16.4f}, 2.1f}}) { body(w, c.x0, c.x1, 93.2f, 100.4f, 87.1f, 91.72f, M_ALU, CT); for (int k = 0; k < 6; k++) body(w, c.x0 - .02f, c.x1 + .02f, 93.17f, 100.43f, 87.8f + .55f * k, 87.95f + .55f * k, M_SASH, {120, 122, 122}, 16 | 32); for (float x : c.f) { w.st.tint = {150, 152, 152}; w.st.lathe({{c.r + .05f, 0}, {c.r, .25f}, {c.r, 1.18f}, {c.r - .08f, 1.18f}, {c.r - .08f, .1f}}, 24, {x, 97.2f, 91.7f}, M_ALU); w.st.tint = {40, 42, 46}; w.st.lathe({{c.r, .55f}, {0, .55f}}, 20, {x, 97.2f, 91.7f}, M_PAINT); w.st.tint = {170, 172, 172}; w.st.cyl({x, 97.2f, 92.2f}, {x, 97.2f, 92.75f}, .35f, .35f, 10, M_ALU); for (int k = 0; k < 4; k++) { const float t = k * PI / 2 + .3f; w.st.cyl({x, 97.2f, 92.5f}, {x + c.r * std::cos(t), 97.2f + c.r * std::sin(t), 92.5f}, .05f, .05f, 5, M_ALU, false); } w.st.tint = {}; } }
    body(w, -3.1f, 3.4f, 94.4f, 99.8f, 87.1f, 88.7f, UC, CASTD); body(w, -2.1f, 2.7f, 96.0f, 96.7f, 88.7f, 90.1f, M_ALU, CT);
    // oval stair drums rising past the parapet at both back corners, and the low walls beside the plant
    for (float s : {-1.f, 1.f}) { const float x = s > 0 ? 22.4f : -22.4f; body(w, x - 2.3f, x + 2.3f, 100.4f, TY1 - .1f, 83.1f, 90.55f, UC, CAST); w.st.frame({x, 102.3f, 0}); w.st.tint = CAST; std::vector<vec2> q; for (int k = 0; k < 20; k++) { float t = 2 * PI * k / 20; q.push_back({2.0f * std::cos(t), 1.5f * std::sin(t)}); } w.st.sweep(q, true, {{0, 0}, {0, .75f}, {-.45f, .75f}, {-.45f, 0}}, 90.5f, UC); w.st.tint = {}; w.st.frame({0, 0, 0}); body(w, x - 1.2f, x + 1.2f, 101.6f, 103.0f, 90.55f, 90.6f, M_DARK, {40, 40, 44}); }
    body(w, -23.9f, -23.6f, 91.0f, 100.4f, 83.1f, 86.6f, UC, CAST); body(w, -23.6f, -21.2f, 93.0f, 100.4f, 83.1f, 85.6f, UC, CAST); body(w, 21.0f, 24.5f, 93.3f, 100.4f, 83.1f, 85.6f, UC, {236, 232, 226});
}

// ---- low links between the slab and the round reading room ----
void links(World& w) {
    auto& m = w.st; const float X = 24.6f; body(w, -X, X, TY1 - .1f, WY1, 47.2f, 61.6f, UC, CAST, 16 | 4); for (float s : {-1.f, 1.f}) body(w, s * 21.15f - .17f, s * 21.15f + .17f, TY1, WY1, 61.6f, 62.7f, UC, CAST); body(w, -21.2f, 21.2f, 115.9f, 116.25f, 61.6f, 62.7f, UC, CAST); body(w, -17.0f, 17.5f, 108.0f, 110.5f, 61.6f, 63.1f, UC, CAST); slab(w, -21, TY1, 21, 116, 61.62f, M_ROOFTAR);
    body(w, -X, 24.4f, WY1, 123.3f, 47.2f, 58.2f, UC, CAST, 16 | 4 | 32); slab(w, -X, WY1, 24.4f, 123.3f, 57.65f, M_ROOFTAR); for (float s : {-1.f, 1.f}) body(w, s > 0 ? 24.05f : -X + .35f, s > 0 ? 24.0f : -X + .3f, WY1, 123.3f, 57.6f, 58.2f, UC, CAST); body(w, -X, 24.4f, 122.9f, 123.3f, 57.6f, 58.21f, UC, CAST); m.tint = {};
}

// ---- Curl (Clement Meadmore, 1968): one square steel beam, seven metres from end to end: up from the right-hand stub, over ----
// towards the north, down behind itself and out again as the long left arm. Each station gives the centre line and one axis of the
// section; they were fitted to the outline at 372, 374, 380 and 382 s, the ends and the crest also to the lidar and the orthophoto.
void curl(World& w) {
    const vec3 K[][2] = {{{3.71f, 52.33f, 48.18f}, {-0.56f, 0.24f, 0.79f}}, {{2.67f, 53.13f, 47.59f}, {-0.57f, 0.27f, 0.78f}}, {{1.93f, 53.40f, 47.20f}, {0.00f, 0.00f, 1.00f}}, {{1.15f, 53.37f, 47.20f}, {0.30f, 0.00f, 0.95f}}, {{0.52f, 53.20f, 47.62f}, {0.80f, 0.00f, 0.60f}}, {{0.25f, 53.07f, 48.28f}, {1.00f, 0.00f, 0.10f}}, {{0.00f, 53.31f, 48.92f}, {1.00f, 0.05f, 0.00f}}, {{-0.19f, 54.05f, 49.52f}, {0.99f, 0.15f, 0.00f}}, {{-0.84f, 54.68f, 49.37f}, {0.76f, 0.53f, 0.37f}}, {{-1.45f, 55.05f, 48.25f}, {0.00f, 1.00f, 0.05f}}, {{-1.65f, 54.30f, 47.25f}, {0.00f, 0.45f, -0.89f}}, {{-1.45f, 53.10f, 47.28f}, {0.00f, -0.10f, -1.00f}}, {{-1.80f, 52.25f, 47.98f}, {-0.05f, -0.63f, -0.77f}}, {{-2.39f, 51.80f, 48.49f}, {-0.05f, -0.63f, -0.77f}}, {{-2.98f, 51.35f, 49.00f}, {-0.05f, -0.63f, -0.77f}}};
    const int n = int(sizeof(K) / sizeof(K[0])), sub = 6; const float h = .62f; auto& m = w.st; m.frame({0, 0, 0}); m.tint = {44, 46, 72}; auto cr = [&](int k, float t, int c) { auto g = [&](int i) { return K[std::clamp(i, 0, n - 1)][c]; }; vec3 a = g(k - 1), b = g(k), d = g(k + 1), e = g(k + 2); if (k == 0) a = b * 2.f - d; if (k == n - 2) e = d * 2.f - b; return (b * 2.f + (d - a) * t + (a * 2.f - b * 5.f + d * 4.f - e) * (t * t) + (b * 3.f - a - d * 3.f + e) * (t * t * t)) * .5f; };
    struct St { vec3 c, u, v; }; std::vector<St> s; for (int i = 0; i <= (n - 1) * sub; i++) { int k = std::min(i / sub, n - 2); float t = float(i) / sub - k; vec3 c = cr(k, t, 0), d = normalize(cr(k, std::min(1.f, t + .05f), 0) - cr(k, std::max(0.f, t - .05f), 0)), v = cr(k, t, 1); v = normalize(v - d * dot(v, d)); s.push_back({c, normalize(cross(d, v)), v}); }
    auto P = [&](const St& q, float a, float b) { return q.c + q.u * (a * h) + q.v * (b * h); };
    for (size_t i = 0; i + 1 < s.size(); i++) for (int f = 0; f < 4; f++) { const float c[5][2] = {{1, 1}, {-1, 1}, {-1, -1}, {1, -1}, {1, 1}}; auto N = [&](const St& q) { return f == 0 ? q.v : f == 1 ? q.u * -1.f : f == 2 ? q.v * -1.f : q.u; }; const St &a = s[i], &b = s[i + 1]; const float L = float(i) * .15f; uint32_t q0 = m.vert(P(a, c[f][0], c[f][1]), N(a), L, 0, M_PAINT), q1 = m.vert(P(a, c[f + 1][0], c[f + 1][1]), N(a), L, 1.2f, M_PAINT), q2 = m.vert(P(b, c[f + 1][0], c[f + 1][1]), N(b), L + .15f, 1.2f, M_PAINT), q3 = m.vert(P(b, c[f][0], c[f][1]), N(b), L + .15f, 0, M_PAINT); for (uint32_t t : {q0, q2, q1, q0, q3, q2}) m.i.push_back(t); }
    { const St &a = s.front(), &b = s.back(); m.quad(P(a, 1, -1), P(a, 1, 1), P(a, -1, 1), P(a, -1, -1), M_PAINT); m.quad(P(b, -1, -1), P(b, -1, 1), P(b, 1, 1), P(b, 1, -1), M_PAINT); }
    m.tint = {28, 28, 30}; m.box({.9f, 53.0f, 46.3f}, {2.0f, 53.8f, 46.8f}, M_PAINT, 16 | 32); m.box({-1.9f, 53.6f, 46.3f}, {-1.3f, 54.3f, 46.8f}, M_PAINT, 16 | 32); m.tint = {};      // feet hidden under the beam
}

void build(World& w) { hero(w, 1084473)->hero = true; Rng g(4473); front(w, g); wings(w, g); tower(w, g); links(w); curl(w); }
Own reg({1084473}, build);
}
