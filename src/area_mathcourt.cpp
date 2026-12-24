// The court before Mathematics Hall and the ground round it: the ramp's hand rails, the black two-rail fences along the lawns, the cameras on a lamp post, edging and planting of the two
// small lawns with the red maples. Places: 2017 lidar, films of December 2021 and 2022 through their solved cameras (tour 412 to 436, feb21 440 to 448, drone1 170, drone2 284 to 316); state as in
// autumn 2026, when the old yews along the bricks had given way to lilyturf and to a row of round box. The outlines of paving and beds are in tools/campus_layout.py.
#include "campus.h"
#include "railkit.h"
#include "flora.h"
namespace {
const Tint BLACK{30, 31, 34};
void sheet(World& w, vec3 a, vec3 b, float h) { const vec3 u{0, 0, h}; for (vec3 v : {a, b, b + u, a, b + u, a + u}) w.colTri.push_back(v); }
// slim posts with acorn tops about two metres apart, two pipes between them
void railFence(World& w, const std::vector<vec2>& P) {
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = BLACK;
    for (size_t s = 0; s + 1 < P.size(); s++) {
        const vec2 a = P[s], d = P[s + 1] - a; const int N = std::max(1, int(length(d) / 2.f + .5f)); vec3 last{};
        for (int k = 0; k <= N; k++) {
            const vec2 q = a + d * (float(k) / N); const vec3 p{q.x, q.y, w.groundZ(q.x, q.y)};
            if (k || !s) { m.cyl(p - vec3{0, 0, .05f}, p + vec3{0, 0, .86f}, .022f, .022f, 8, M_SASH, false); m.lathe({{.022f, .84f}, {.036f, .852f}, {.036f, .868f}, {.020f, .88f}, {.033f, .90f}, {.037f, .92f}, {.031f, .945f}, {.014f, .97f}, {.003f, 1.0f}}, 10, p, M_SASH); }
            if (k) { for (float h : {.40f, .76f}) m.cyl(last + vec3{0, 0, h}, p + vec3{0, 0, h}, .016f, .016f, 7, M_SASH, false); sheet(w, last, p, .8f); }
            last = p;
        }
    }
    m.tint = {};
}
// flat brass bar on flat posts, both sides of the brick ramp up to Havemeyer; it ends in a small scroll at the foot and against the piers at the head
void rampRails(World& w) {
    rk::Rail r; r.m = M_ALU; r.t = {190, 158, 92}; r.h = .90f; r.top = rk::bar(.052f, .016f, .004f, 2); r.post = rk::bar(.040f, .014f, .002f); r.pitch = 1.55f; r.foot = 0; r.inset = .16f; r.e0 = r.e1 = rk::VOLUTE; r.collide = true;
    for (float x : {-87.08f, -84.90f}) { std::vector<vec3> l; for (int k = 0; k <= 10; k++) { const float y = mixf(47.1f, 61.95f, k / 10.f); l.push_back({x, y, w.groundZ(-86.f, y)}); } rk::rail(w, l, r); }
}
// limestone at the edge of the terrace: a balustrade of six balusters between two panelled piers west of the ramp, a single pier east of it
void terraceEdge(World& w) {
    MeshBuilder& m = w.st; const Tint LS{212, 205, 190}, LD{193, 185, 170}; const float Y = 62.36f, z = w.groundZ(-88.f, 63.3f);
    auto pier = [&](float x) {
        const float R[][3] = {{.36f, -.9f, 0}, {.36f, .17f, 0}, {.345f, .19f, 1}, {.30f, .23f, 1}, {.29f, .25f, 1}, {.29f, .84f, 1}, {.305f, .86f, 1}, {.305f, .885f, 1}, {.345f, .93f, 1}, {.365f, .94f, 1}, {.365f, 1.005f, 1}, {.35f, 1.02f, 1}};
        for (int q = 0; q < 4; q++) { m.frame({x, Y, z}, q * PI / 2); for (size_t k = 0; k + 1 < sizeof R / sizeof R[0]; k++) { m.tint = R[k][2] > 0 ? LS : LD; const float a = R[k][0], b = R[k + 1][0]; if (std::fabs(R[k][1] - .25f) > .01f) { m.quad({-a, -a, R[k][1]}, {a, -a, R[k][1]}, {b, -b, R[k + 1][1]}, {-b, -b, R[k + 1][1]}, M_LIMESTONE); continue; }
                const float o = .205f, i = .175f, z0 = .34f, z1 = .76f, d = .022f; m.tint = LS;      // the shaft with a sunk panel
                m.quad({-a, -a, .25f}, {a, -a, .25f}, {a, -a, z0}, {-a, -a, z0}, M_LIMESTONE); m.quad({-a, -a, z1}, {a, -a, z1}, {a, -a, .84f}, {-a, -a, .84f}, M_LIMESTONE); m.quad({-a, -a, z0}, {-o, -a, z0}, {-o, -a, z1}, {-a, -a, z1}, M_LIMESTONE); m.quad({o, -a, z0}, {a, -a, z0}, {a, -a, z1}, {o, -a, z1}, M_LIMESTONE);
                const float e = o - i; m.quad({-o, -a, z0}, {o, -a, z0}, {i, -a + d, z0 + e}, {-i, -a + d, z0 + e}, M_LIMESTONE); m.quad({-i, -a + d, z1 - e}, {i, -a + d, z1 - e}, {o, -a, z1}, {-o, -a, z1}, M_LIMESTONE); m.quad({-o, -a, z0}, {-i, -a + d, z0 + e}, {-i, -a + d, z1 - e}, {-o, -a, z1}, M_LIMESTONE); m.quad({i, -a + d, z0 + e}, {o, -a, z0}, {o, -a, z1}, {i, -a + d, z1 - e}, M_LIMESTONE);
                m.tint = LD; m.quad({-i, -a + d, z0 + e}, {i, -a + d, z0 + e}, {i, -a + d, z1 - e}, {-i, -a + d, z1 - e}, M_LIMESTONE); } }
        m.frame({x, Y, z}); m.tint = LS; m.quad({-.35f, -.35f, 1.02f}, {.35f, -.35f, 1.02f}, {.35f, .35f, 1.02f}, {-.35f, .35f, 1.02f}, M_LIMESTONE); m.frame({0, 0, 0});
    };
    const float a = -90.62f, b = -87.72f; pier(a); pier(b); pier(-84.32f);
    const float x0 = a + .30f, x1 = b - .30f; auto bar = [&](float h, float lo, float hi, Tint t) { m.tint = t; m.box({x0 - .04f, Y - h, z + lo}, {x1 + .04f, Y + h, z + hi}, M_LIMESTONE, 3); };
    bar(.29f, -.9f, .17f, LD); bar(.23f, .17f, .23f, LS); bar(.20f, .84f, .885f, LS); bar(.26f, .885f, .925f, LS); bar(.30f, .925f, 1.01f, LS);
    m.tint = LS; const int N = 6; for (int k = 0; k < N; k++) { const vec3 c{mixf(x0, x1, (k + .5f) / N), Y, z + .23f}; m.box(c + vec3{-.10f, -.10f, 0}, c + vec3{.10f, .10f, .05f}, M_LIMESTONE, 16); m.box(c + vec3{-.10f, -.10f, .565f}, c + vec3{.10f, .10f, .61f}, M_LIMESTONE, 32); m.lathe({{.085f, .05f}, {.092f, .065f}, {.085f, .08f}, {.058f, .095f}, {.055f, .11f}, {.075f, .15f}, {.100f, .20f}, {.108f, .245f}, {.100f, .29f}, {.078f, .35f}, {.058f, .42f}, {.050f, .47f}, {.052f, .50f}, {.070f, .515f}, {.076f, .53f}, {.070f, .545f}, {.088f, .565f}}, 18, c, M_LIMESTONE); }
    m.tint = {};
}
// the ramp and the three steps to the west door of Havemeyer: grey stone, a broad kerb with flat brass rails on both sides, two rails up the steps (autumn 2026, 1373 to 1375)
void westRamp(World& w) {
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); const Tint G{176, 170, 162}, GD{160, 154, 147}; const float XE = -93.66f, XH = -102.0f, Y0 = 71.05f, Y1 = 73.55f, zl = 46.93f; auto z = [&](float x) { return mixf(w.groundZ(XE + .04f, 72), zl, clampf((XE - x) / (XE - XH), 0, 1)); };
    struct S { float x1, y0, z; }; for (const S& s : {S{-99.12f, 70.0f, zl - .465f}, S{-100.25f, 70.35f, zl - .31f}, S{-101.6f, 70.7f, zl - .155f}}) { m.tint = G; m.box({-105.3f, s.y0, s.z - .45f}, {s.x1, Y0 + .02f, s.z}, M_GRANITE, 8 | 16 | 32); m.box({-105.305f, s.y0 - .012f, s.z - .05f}, {s.x1 + .012f, s.y0 + .02f, s.z + .004f}, M_GRANITE, 16); m.box({s.x1 - .02f, s.y0, s.z - .05f}, {s.x1 + .012f, Y0, s.z + .004f}, M_GRANITE, 16); }
    m.tint = G; m.box({-105.5f, Y0, 45.9f}, {XH, 73.6f, zl}, M_GRANITE, 8 | 16 | 32);
    for (float y : {Y0, Y1 - .28f}) { const int N = 6; for (int k = 0; k < N; k++) { const float a = mixf(XH, XE, k / float(N)) + (k ? .003f : 0), c = mixf(XH, XE, (k + 1) / float(N)) - .003f, za = z(a) + .06f, zc = z(c) + .06f, b = 45.9f, y1 = y + .28f; m.tint = k % 3 == 1 ? GD : G;      // six blocks a side
            m.quad({a, y, b}, {c, y, b}, {c, y, zc}, {a, y, za}, M_GRANITE); m.quad({c, y1, b}, {a, y1, b}, {a, y1, za}, {c, y1, zc}, M_GRANITE); m.quad({a, y, za}, {c, y, zc}, {c, y1, zc}, {a, y1, za}, M_GRANITE); if (k + 1 == N) m.quad({c, y, b}, {c, y1, b}, {c, y1, zc}, {c, y, zc}, M_GRANITE); } }
    m.tint = {};
    rk::Rail r; r.m = M_ALU; r.t = {168, 140, 86}; r.h = .90f; r.top = rk::bar(.050f, .016f, .004f, 2); r.post = rk::bar(.040f, .016f, .002f); r.mid = rk::bar(.030f, .012f, .002f); r.mids = {.09f}; r.pitch = 1.38f; r.foot = 0; r.inset = .12f; r.e0 = r.e1 = rk::VOLUTE; r.collide = true;
    for (float y : {Y0 + .14f, Y1 - .14f}) { std::vector<vec3> l; for (int k = 0; k <= 6; k++) { const float x = mixf(XE - .08f, XH + (y > 72 ? .15f : 0), k / 6.f); l.push_back({x, y, z(x) + .06f}); } rk::rail(w, l, r); }
    r.mids.clear(); r.pitch = 1.1f; r.collide = false; for (float x : {-105.18f, -104.15f}) rk::rail(w, {{x, 69.95f, zl - .62f}, {x, Y0 + .02f, zl}, {x, Y0 + .55f, zl}}, r);
}
// open parasol of dark green cloth over a table: eight ribs, a small cap, the edge hanging a hand down (1375)
void parasol(World& w, float x, float y, float a0) {
    if (w.proto("mc_parasol") < 0) { MeshBuilder m; m.tint = {150, 152, 150}; m.cyl({0, 0, 0}, {0, 0, 2.52f}, .019f, .019f, 10, M_ALU); m.tint = {40, 40, 42}; m.cyl({0, 0, 0}, {0, 0, .10f}, .22f, .20f, 18, M_IRON);
    const Tint C{22, 58, 46}; auto P = [](int k, float r, float h) { const float t = k * PI / 4; return vec3{r * std::cos(t), r * std::sin(t), h}; };
    for (int k = 0; k < 8; k++) { const vec3 a = P(k, 1.32f, 2.02f), b = P(k + 1, 1.32f, 2.02f), a1 = P(k, .66f, 2.33f), b1 = P(k + 1, .66f, 2.33f), t{0, 0, 2.55f}, d{0, 0, -.13f}; const vec3 mid = (a + b) * .5f + vec3{0, 0, .035f}, u{0, 0, -.006f}; m.tint = C;
        m.poly({a, mid, b1, a1}, M_FABRIC); m.poly({mid, b, b1}, M_FABRIC); m.poly({a1, b1, t}, M_FABRIC); m.poly({a1 + u, b1 + u, b + u, a + u}, M_FABRIC); m.poly({a1 + u, t + u, b1 + u}, M_FABRIC); m.quad(a + d, b + d, b, a, M_FABRIC); m.quad(b + d, a + d, a, b, M_FABRIC); m.tint = {120, 122, 120}; m.tube({P(k, .03f, 2.46f), P(k, .66f, 2.30f), P(k, 1.31f, 2.00f)}, .006f, 5, M_ALU); }
    m.tint = C; m.lathe({{.0f, 2.60f}, {.10f, 2.575f}, {.16f, 2.54f}}, 8, {0, 0, 0}, M_FABRIC); Proto Q; Q.name = "mc_parasol"; Q.nlod = 1; Q.dist[0] = 700; Q.radius = 2.9f; Q.lod[0].v = m.v; Q.lod[0].i = m.i; w.addProto(std::move(Q)); }
    w.put("mc_parasol", {x, y, w.groundZ(x, y)}, a0);
}
// three dome cameras on short bent arms at two and a half metres, one small box behind each, and a flood light at the foot
void postCameras(World& w, vec2 q) {
    MeshBuilder& m = w.st; const vec3 o{q.x, q.y, w.groundZ(q.x, q.y)}; const float S[3][2] = {{2.72f, 2.75f}, {2.42f, .45f}, {2.38f, -1.15f}};
    for (auto& s : S) {
        const vec3 f{std::cos(s[1]), std::sin(s[1]), 0}; m.frame(o + f * .085f, s[1] - PI / 2); m.tint = {44, 46, 50}; m.box({-.075f, -.05f, s[0] - .13f}, {.075f, .035f, s[0] + .13f}, M_PAINT);
        m.frame({0, 0, 0}); const vec3 a = o + f * .11f + vec3{0, 0, s[0] + .05f}, c = o + f * .43f + vec3{0, 0, s[0]}; m.tube({a, a + f * .14f, a + f * .22f + vec3{0, 0, .015f}, c + vec3{0, 0, .06f}, c}, .024f, 8, M_PAINT);
        m.lathe({{.0f, .02f}, {.045f, .02f}, {.10f, -.02f}, {.118f, -.05f}, {.118f, -.10f}, {.125f, -.105f}, {.125f, -.13f}, {.085f, -.135f}}, 18, c, M_PAINT); m.tint = {22, 24, 28}; m.lathe({{.080f, -.13f}, {.078f, -.16f}, {.058f, -.195f}, {.03f, -.212f}, {.0f, -.217f}}, 16, c, M_CARGLASS);
    }
    const vec3 f{1, 0, 0}; m.tint = {36, 38, 42}; m.cyl(o + f * .09f + vec3{0, 0, .52f}, o + f * .20f + vec3{0, 0, .52f}, .03f, .03f, 8, M_PAINT); m.cyl(o + f * .19f + vec3{0, 0, .47f}, o + f * .29f + vec3{0, 0, .56f}, .055f, .075f, 14, M_PAINT); m.tint = {};
}
// the pair of lamps before the door: taller than the other bronze lamps, on an eight-sided bell foot, the eagle's wings raised. They stand at the outer end of their slabs, 4.7 m before the wall
// (places through the homography of the paving, heights by scale; autumn 2026, 1440 and 1442)
void doorLamps(World& w) {
    const Tint V{226, 246, 206}, D{164, 184, 156}; Proto P; P.name = "math_lamp"; P.nlod = 2; P.dist[0] = 26; P.dist[1] = 420; P.radius = 2.5f; P.collide = true;
    for (int l = 0; l < 2; l++) {
        MeshBuilder b; const int s = l ? 10 : 32; auto rev = [&](const std::vector<vec2>& q, int n, Tint t, bool smooth = true, float a0 = 0) { b.tint = t; b.lathe(q, n, {0, 0, 0}, M_VERDIGRIS, a0, a0 + 2 * PI, smooth); };
        rev({{.455f, -.04f}, {.455f, .045f}, {.425f, .07f}, {.395f, .12f}, {.375f, .20f}, {.355f, .215f}}, 8, V, false, PI / 8);
        rev({{.352f, .20f}, {.345f, .245f}, {.325f, .27f}, {.300f, .31f}, {.265f, .345f}, {.215f, .37f}}, s, V); rev({{.19f, .365f}, {.205f, .385f}, {.205f, .42f}, {.185f, .445f}, {.13f, .465f}, {.115f, .50f}}, s, D);
        rev({{.115f, .495f}, {.165f, .52f}, {.215f, .565f}, {.225f, .60f}, {.205f, .64f}, {.145f, .67f}, {.095f, .685f}}, s, V);
        if (!l) for (int k = 0; k < 10; k++) { const float a = 2 * PI * k / 10; b.sphere({.195f * std::cos(a), .195f * std::sin(a), .595f}, {.050f, .050f, .065f}, 7, M_VERDIGRIS); }      // the leaves turned over at the foot of the post
        rev({{.092f, .68f}, {.088f, .84f}, {.105f, .855f}, {.105f, .885f}, {.088f, .90f}}, s, V); rev({{.086f, .89f}, {.082f, 1.2f}, {.063f, 2.95f}, {.062f, 2.98f}}, l ? 8 : 16, V, false);
        rev({{.064f, 2.965f}, {.082f, 2.98f}, {.082f, 3.00f}, {.066f, 3.015f}, {.066f, 3.06f}, {.078f, 3.10f}, {.070f, 3.13f}, {.10f, 3.165f}, {.175f, 3.20f}, {.212f, 3.225f}, {.212f, 3.245f}, {.15f, 3.262f}, {.125f, 3.28f}, {.135f, 3.33f}, {.145f, 3.36f}, {.11f, 3.375f}}, s, D);
        b.tint = {}; b.sphere({0, 0, 3.58f}, {.233f, .233f, .233f}, l ? 12 : 26, M_GLOBE);
        rev({{.13f, 3.775f}, {.155f, 3.80f}, {.150f, 3.835f}, {.075f, 3.85f}, {.050f, 3.88f}, {.062f, 3.93f}, {.040f, 3.96f}, {.034f, 4.20f}, {.055f, 4.215f}, {.03f, 4.23f}}, s, D); b.tint = D; b.sphere({0, 0, 4.262f}, {.045f, .045f, .04f}, l ? 6 : 12, M_VERDIGRIS);
        b.sphere({0, .01f, 4.36f}, {.036f, .042f, .075f}, l ? 5 : 10, M_VERDIGRIS); b.sphere({0, -.02f, 4.445f}, {.020f, .030f, .022f}, l ? 4 : 8, M_VERDIGRIS);
        for (int e = -1; e <= 1; e += 2) for (int k = 0; k < 5; k++) b.cyl({e * (.022f + .006f * k), .012f, 4.34f + .012f * k}, {e * (.105f - .011f * k), .035f, 4.52f + .017f * k}, .016f, .005f, l ? 3 : 6, M_VERDIGRIS, false);
        P.lod[l].v = b.v; P.lod[l].i = b.i;
    }
    w.addProto(std::move(P));
    for (float y : {38.27f, 42.95f}) { const vec3 q{-95.53f, y, w.groundZ(-95.53f, y)}; w.put("math_lamp", q, PI / 2, 0, 0, {}, 1, -1, 9); light(w, {q.x, q.y, q.z + 3.55f}, WARM, 2200, 14); w.lights.back().from = .0135f; }
}
void build(World& w) {
    const float E = -84.0f, R = -73.62f; railFence(w, {{E, 17.2f}, {E, 33.95f}, {R, 33.95f}, {R, 38.95f}}); railFence(w, {{E, 47.25f}, {R, 47.25f}, {R, 42.25f}});
    rampRails(w); terraceEdge(w); doorLamps(w); westRamp(w); parasol(w, -108.0f, 65.6f, .3f); parasol(w, -112.8f, 71.6f, .1f); postCameras(w, {-87.6f, 55.1f});
    MeshBuilder& m = w.st; for (vec2 q : {vec2{-92.35f, 52.8f}, vec2{-92.6f, 26.9f}}) { const int N = 48; std::vector<vec3> t; for (int k = 0; k <= N; k++) { const float a = 2 * PI * k / N, x = q.x + 1.80f * std::cos(a), y = q.y + 1.80f * std::sin(a); t.push_back({x, y, w.groundZ(x, y) + .012f}); } m.frame({0, 0, 0}); m.tint = {34, 33, 32}; m.tube(t, .022f, 6, M_RUBBER); } m.tint = {};
}
void planting(World& w) {
    Rng g(1896); auto u8 = [](float v) { return uint8_t(clampf(v, 0, 255)); };
    // lilyturf along the bricks and round the paving corners before the two lawns
    const std::vector<std::vector<vec2>> T{{{-88.25f, 47.4f}, {-87.47f, 47.4f}, {-87.47f, 58.4f}, {-88.25f, 58.4f}}, {{-93.6f, 44.62f}, {-91.95f, 44.62f}, {-91.95f, 45.3f}, {-93.6f, 45.3f}}, {{-91.95f, 44.62f}, {-91.35f, 44.62f}, {-91.35f, 46.85f}, {-87.5f, 46.85f}, {-87.5f, 47.4f}, {-91.95f, 47.4f}},
        {{-88.25f, 17.6f}, {-87.47f, 17.6f}, {-87.47f, 20.3f}, {-88.25f, 20.3f}}, {{-88.25f, 23.9f}, {-87.47f, 23.9f}, {-87.47f, 29.7f}, {-88.25f, 29.7f}}, {{-93.6f, 36.6f}, {-91.95f, 36.6f}, {-91.95f, 35.9f}, {-93.6f, 35.9f}}, {{-91.95f, 36.6f}, {-91.35f, 36.6f}, {-91.35f, 34.4f}, {-87.5f, 34.4f}, {-87.5f, 33.85f}, {-91.95f, 33.85f}}, {{-89.35f, 20.2f}, {-89.0f, 20.2f}, {-89.0f, 24.0f}, {-89.35f, 24.0f}}, {{-89.35f, 29.6f}, {-89.0f, 29.6f}, {-89.0f, 33.5f}, {-89.35f, 33.5f}}};
    auto turf = [&](const std::vector<vec2>& p, float gap, float h, Tint t) {      // full clumps, leaves half as long as the arm hanging over the stone (autumn 2026, 1434 and 1462)
        vec2 lo = p[0], hi = p[0]; for (auto& q : p) lo = {std::min(lo.x, q.x), std::min(lo.y, q.y)}, hi = {std::max(hi.x, q.x), std::max(hi.y, q.y)}; for (float y = lo.y + gap * .4f; y < hi.y; y += gap) for (float x = lo.x + gap * .4f; x < hi.x; x += gap) {
            const vec2 q{x + g.range(-.3f, .3f) * gap, y + g.range(-.3f, .3f) * gap}; bool in = false; for (size_t i = 0, j = p.size() - 1; i < p.size(); j = i++) if ((p[i].y > q.y) != (p[j].y > q.y) && q.x < (p[j].x - p[i].x) * (q.y - p[i].y) / (p[j].y - p[i].y) + p[i].x) in = !in;
            if (in) { const float k = g.range(.80f, 1.05f); plant(w, "lilyturf", q.x, q.y, g.range(.27f, .35f), h * g.range(.82f, 1.15f), {u8(t.r * k), u8(t.g * k), u8(t.b * k)}); } } };
    for (auto& p : T) turf(p, .27f, .36f, {182, 208, 164});
    // a row of clipped box at the foot of the wall, loose azaleas behind the benches, big evergreens at the north corner
    for (int e = 0; e < 2; e++) for (int k = 0; k < (e ? 16 : 12); k++) { const float y = e ? 33.0f - 1.0f * k : 48.6f + 1.02f * k; if (y < 17.9f) continue; plant(w, "box", -97.82f + g.range(-.05f, .05f), y + g.range(-.04f, .04f), g.range(.50f, .57f), g.range(.86f, .98f), {u8(168 + g.f() * 22), 196, 168}); }
    for (int e = 0; e < 2; e++) for (int i = 0; i < 5; i++) for (int j = 0; j < 3; j++) { const float x = -98.2f + 1.02f * i + (j & 1) * .4f + g.range(-.14f, .14f), d = .75f + .88f * j + g.range(-.1f, .1f); if (x > -94.3f + .5f * (j == 0)) continue; plant(w, j == 0 && i > 2 ? "euonymus" : "yew", x, e ? 36.85f - d : 44.35f + d, g.range(.60f, .74f), g.range(.58f, .72f), {u8(186 + g.f() * 30), u8(200 + g.f() * 30), 178}); }
    for (vec2 q : {vec2{-88.15f, 19.95f}}) plant(w, "box", q.x, q.y, .48f, .72f, {176, 200, 172});      // one by each bench of the south walk (drone2 302)
    for (int i = 0; i < 5; i++) for (int j = 0; j < 5; j++) { const float x = -87.85f - .62f * i + g.range(-.08f, .08f), y = 58.9f + .60f * j + (i & 1) * .3f + g.range(-.08f, .08f); if (length(vec2{x + 88.35f, y - 61.7f}) < .42f || y > 61.75f) continue; plant(w, "euonymus", x, y, g.range(.40f, .50f), g.range(.46f, .58f), {u8(214 + g.f() * 30), u8(226 + g.f() * 20), 214}); }      // low pale-leaved shrubs at the head of the ramp (autumn 2026, 1376)
    lilyturf(w, {{-89.25f, 24.15f}, {-88.2f, 24.15f}, {-88.2f, 26.6f}, {-88.9f, 26.6f}}, .33f, {182, 208, 164});
    // loosely clipped small mounds close together round the great plane, the pachysandra behind them nearly as high (autumn 2026, 1402 to 1434)
    { const vec2 c[4] = {{-86.68f, 36.78f}, {-76.32f, 36.78f}, {-76.32f, 44.47f}, {-86.68f, 44.47f}}; for (int e = 0; e < 4; e++) { const vec2 a = c[e], d = c[(e + 1) & 3] - a; const vec2 n{-(d.y) / length(d), d.x / length(d)}; const int N = int(length(d) / .44f); for (int k = 0; k < N; k++) { const vec2 q = a + d * ((k + g.range(-.2f, .2f)) / N) + n * g.range(-.09f, .12f); plant(w, "box", q.x, q.y, g.range(.36f, .47f), g.range(.42f, .54f), {u8(170 + g.f() * 40), u8(196 + g.f() * 30), 164}); } } }
    // against the north side of Earl Hall: a broad yew at the corner of the walk (autumn 2026, 1462 to 1474)
    plant(w, "yew", -80.6f, 9.6f, 1.45f, 1.65f, {186, 200, 176}); plant(w, "yew", -80.2f, 7.4f, 1.35f, 1.5f, {180, 196, 172}); plant(w, "yew", -78.6f, 8.3f, 1.2f, 1.35f, {184, 198, 174});
    plant(w, "globe", -98.3f, 62.4f, .60f, 1.12f, {186, 206, 178});
    // before the granite of Earl Hall's south side: two golden yews (sept 1524 to 1528); what is low there comes with floraEarl()
    plant(w, "yew", -72.3f, -8.55f, 1.05f, .85f, {226, 232, 158}); plant(w, "yew", -68.75f, -8.75f, 1.45f, 1.0f, {226, 234, 150});
    // before Lewisohn: a row of box balls along the north edge of the lawn; low hoops where the walk south of Earl Hall meets the bricks (autumn 2026, 1538 to 1546)
    for (int k = 0; k < 9 * 5; k++) g.f();      // the row of box balls stands at the kerb, in area_lewisohncourt.cpp
    rk::hoops(w, {{-83.2f, -13.40f}, {-87.9f, -13.40f}}, .40f, .20f);
    // the low strips under the rails
    const std::vector<std::vector<vec2>> D{{{-84.42f, 17.1f}, {-83.9f, 17.1f}, {-83.9f, 33.6f}, {-84.42f, 33.6f}}, {{-84.42f, 33.62f}, {-73.55f, 33.62f}, {-73.55f, 34.42f}, {-84.42f, 34.42f}}, {{-74.02f, 34.4f}, {-73.55f, 34.4f}, {-73.55f, 38.8f}, {-74.02f, 38.8f}},
        {{-84.42f, 47.6f}, {-83.9f, 47.6f}, {-83.9f, 61.6f}, {-84.42f, 61.6f}}, {{-84.42f, 46.85f}, {-73.55f, 46.85f}, {-73.55f, 47.60f}, {-84.42f, 47.60f}}, {{-74.02f, 42.5f}, {-73.55f, 42.5f}, {-73.55f, 46.85f}, {-74.02f, 46.85f}}};
    for (auto& p : D) turf(p, .27f, .34f, {176, 202, 160});
}
}  // namespace
static Own reg({}, build, 1), reg2({}, planting, 2);
void floraEarl(World& w) {
    // the bed south of Earl Hall between the branch walk and the shrubs of area_earlcourt.cpp (sept 1524 to 1532): bare brown earth along the walk and under the lace-leaf maple, a drift of yellow-green false spirea, low cover in the sun
    { Rng e(1526); for (vec2 q : {vec2{-72.95f, -12.35f}, vec2{-72.25f, -12.55f}, vec2{-72.60f, -11.80f}, vec2{-71.80f, -12.05f}, vec2{-71.15f, -12.40f}, vec2{-71.25f, -11.60f}, vec2{-70.55f, -11.95f}, vec2{-73.30f, -11.45f}, vec2{-71.95f, -11.30f}, vec2{-70.65f, -11.25f}, vec2{-72.75f, -10.95f}}) flora(w, "ferny", q.x + e.range(-.08f, .08f), q.y - .35f + e.range(-.08f, .08f), e.range(.52f, .74f), e.range(.46f, .60f), {uint8_t(222 + e.f() * 30), 255, uint8_t(205 + e.f() * 30)});
      // a light green mat of small leaves from the walk to the shrubs, thin and brown at the edge of the concrete
      for (float y = -13.80f; y < -7.0f; y += .25f) for (float x = -74.0f; x < -57.45f; x += .27f) { const float X = x + e.range(-.09f, .09f), Y = y + e.range(-.08f, .08f), edge = Y + 14.0f; const bool shrubs = X < -70.2f && X > -73.6f && Y > -13.05f && Y < -11.1f, bare = length(vec2{X + 70.05f, Y + 9.9f}) < 1.15f + .25f * e.f() || (Y > -10.35f + .25f * e.f() && X < -61.9f) || (X < -73.4f && Y < -11.6f) || edge < .10f + .35f * e.f() * e.f(); if (shrubs || bare || e.f() < .04f) continue; flora(w, "lowmat", X, Y, e.range(.10f, .16f), e.range(.20f, .26f), {uint8_t(226 + e.f() * 28), 250, uint8_t(196 + e.f() * 24)}); }
      // in the corner beside the porch a broad dome of small pale leaves, a man's height; before it a knee-high leafy bush (1524)
      flora(w, "paledome", -65.35f, -7.75f, 1.95f, 1.75f); flora(w, "rhodo", -64.1f, -9.75f, .92f, .68f, {236, 246, 196}); flora(w, "rhodo", -62.9f, -9.45f, .80f, .60f, {228, 240, 190});
    }
}
