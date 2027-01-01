// The court before Mathematics Hall and the ground round it: the ramp's hand rails, the black two-rail fences along the lawns, the cameras on a lamp post, edging and planting of the two
// small lawns with the red maples. Places: 2017 lidar, films of December 2021 and 2022 through their solved cameras (tour 412 to 436, feb21 440 to 448, drone1 170, drone2 284 to 316); state as in
// autumn 2026, when the old yews along the bricks had given way to lilyturf and to a row of round box. The outlines of paving and beds are in tools/campus_layout.py.
#include "masonry.h"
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
    MeshBuilder& m = w.st; const Tint LS{212, 205, 190}, LD{193, 185, 170}; const float Y = 62.03f, z = w.groundZ(-88.f, 63.3f);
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
    // laid blocks about a metre and a half long, each of its own shade, with a worn arris and an open joint; the three steps go round the corner to the ramp, the landing is of eight slabs (sept 1374)
    struct S { float x1, y0, z; }; const S st[4] = {{-99.12f, 70.0f, zl - .465f}, {-100.25f, 70.35f, zl - .31f}, {-101.6f, 70.7f, zl - .155f}, {XH, Y0, zl}}; const float xw = -105.3f; const vec3 STONE{.176f, .167f, .156f};      // the treads are half as light as the pale strips beside them and a quarter to a half lighter than the ramp's kerb (sept 1374)
    auto row = [&](vec2 o, float yaw, float L, float len, float dep, float z1, float rise, int seed) { const int n = std::max(1, int(L / len + .5f)); auto cut = [&](int k) { return k <= 0 ? 0.f : k >= n ? L : L * k / n + .3f * (hashf(seed, k) - .5f); }; const vec2 d{std::cos(yaw), std::sin(yaw)};
        for (int k = 0; k < n; k++) { const float a = cut(k) + (k ? .0025f : 0), c = cut(k + 1) - (k + 1 < n ? .0025f : 0), h = hashf(seed + 31, k) - .5f, q = hashf(seed + 57, k) - .5f; m.frame({o.x + d.x * a, o.y + d.y * a, 0}, yaw); const size_t v0 = m.v.size(); stepLane(a, L, z1 > zl - .01f ? 0.f : .009f /* the landing lies on the ground, which came through a hollow */); laidBlock(m, c - a, dep, z1, rise, STONE * (1 + .18f * h) * vec3{1 + .04f * q, 1, 1 - .05f * q}, seed * 31 + k, M_STEP, k == 0, k == n - 1); if (rise > .175f) for (size_t v = v0; v < m.v.size(); v++) if (m.v[v].v < 0) m.v[v].v *= .17f / rise; /* the shader counts risers up to 17 cm */ } m.frame({0, 0, 0}); };
    // the free ends: every step runs on under the next as one course of stone, so its end is one plane with the ends above it, down to the bricks. Each face is laid like a riser (stone.glsl) in the colour of its row;
    // its normals differ by a hair, for a plain rectangle under a lip was blackened as the foot of a ledge (weather.cpp)
    auto side = [&](vec2 a, vec2 c, float z0, float z1, float rise, vec3 alb, int seed) { const float L = length(c - a); const vec2 d = (c - a) * (1 / L); const vec3 o{d.y, -d.x, 0}; const int N = std::max(1, int(L / .4f + .5f)), R = 2; const uint32_t v0 = uint32_t(m.v.size()); m.tint = stoneTint(alb);
        for (int i = 0; i <= N; i++) for (int r = 0; r <= R; r++) { const float s = L * i / N, t = float(r) / R; const vec2 p = a + d * s; const uint32_t q = m.vert({p.x, p.y, mixf(z0, z1, t)}, normalize(o + vec3{d.x, d.y, 0} * (.010f * (i & 1 ? 1 : -1)) + vec3{0, 0, .012f * (r - 1)}), 8.f * (seed % 250) + 1 + s, mixf(-rise + .004f, -.003f, t), M_STEP); Vtx& x = m.v[q]; x.ex[0] = uint8_t(clampf(L / 5.1f * 255 + .5f, 1, 255)); x.ex[1] = uint8_t((.38f + .16f) / 2.04f * 255 + .5f); x.ex[3] = uint8_t(4 * 16 + int(clampf((rise - .10f) / .005f + .5f, 0, 14))); }
        for (int i = 0; i < N; i++) for (int r = 0; r < R; r++) { const uint32_t p = v0 + uint32_t(i * (R + 1) + r), q = p + R + 1; m.i.insert(m.i.end(), {p, q, q + 1, p, q + 1, p + 1}); } m.tint = {}; };
    auto tone = [&](int seed, int k = 0) { const float h = hashf(seed + 31, k) - .5f, q = hashf(seed + 57, k) - .5f; return STONE * (1 + .18f * h) * vec3{1 + .04f * q, 1, 1 - .05f * q}; };      // as the first (k-th) block of the row
    for (int k = 0; k < 3; k++) { const S &a = st[k], &n = st[k + 1]; const float dy = n.y0 - a.y0 + .03f, dx = a.x1 - n.x1 + .03f; m.tint = GD; m.box({xw + .04f, a.y0 + .04f, a.z - .6f}, {a.x1 - .04f, Y0 + .02f, a.z - .06f}, M_GRANITE, 8 | 16); side({xw + .002f, Y0 + .02f}, {xw + .002f, a.y0 + .006f}, k ? a.z - .155f - .009f : w.groundZ(xw - .1f, 70.5f) - .05f, a.z - .009f, .16f, tone(1374 + k), 104 + k); const float rise = k ? .17f : a.z - w.groundZ(a.x1 + .2f, a.y0 - .2f) + .03f; row({xw, a.y0}, 0, a.x1 - xw, 1.55f, dy, a.z, rise, 1374 + k); row({a.x1, a.y0 + dy + .003f}, PI / 2, Y0 - a.y0 - dy, 1.5f, dx, a.z, rise, 1384 + k);
        side({a.x1 - .002f, a.y0 + .006f}, {a.x1 - .002f, a.y0 + dy + .001f}, k ? a.z - .155f - .009f : w.groundZ(a.x1 + .2f, 70.2f) - .05f, a.z - .009f, .16f, tone(1374 + k, std::max(1, int((a.x1 - xw) / 1.55f + .5f)) - 1), 116 + k); }      // the free end of the front row too: only its upper two centimetres were there, and behind them the dark core
    m.tint = GD; m.box({-105.46f, Y0 + .04f, 45.9f}, {XH, 73.6f, zl - .06f}, M_GRANITE, 8 | 16); { const float g = w.groundZ(-105.6f, 72) - .05f, zb = zl - .165f; const float J[2][3] = {{Y0 + .006f, Y0 + 1.2025f, 73.6f}, {Y0 + .006f, Y0 + .78f, 73.6f}}; for (int c = 0; c < 2; c++) { const float z0 = c ? g : zb + .003f, z1 = c ? zb : zl + .001f, r = c ? .17f : .16f; for (int q = 0; q < 2; q++) side({-105.498f, J[c][q + 1] - (q ? 0 : .0025f)}, {-105.498f, J[c][q] + (q ? .0025f : 0)}, z0, z1, r, tone(c ? 1398 + q : 1394 + q), 108 + 2 * c + q); side({-105.498f, Y0 + .008f}, {xw + .06f, Y0 + .008f}, z0, z1, r, tone(c ? 1398 : 1394), 112 + c); } }      // the landing: slabs a hand thick on a course of blocks
    row({-105.5f, Y0}, 0, XH + 105.5f, .9f, 1.20f, zl + .010f, .17f, 1394); row({-105.5f, Y0 + 1.205f}, 0, XH + 105.5f, .9f, 1.34f, zl + .010f, .17f, 1395);      /* a centimetre over the ground's own landing, which showed through at the same height */ m.tint = G;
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
// the pair of lamps before the door: eight-sided bell foot, eagle (tools/blender/b_posts.py). Places and height triangulated from six cameras of the September film (1426 to 1446): globes at 48.88 m
void doorLamps(World& w) {
    for (float y : {38.25f, 42.92f}) { const vec3 q{-95.58f, y, w.groundZ(-95.58f, y)}; w.put("campus_lamp_bronze", q, PI / 2, 0, 0, {}, 1, -1, 9); light(w, {q.x, q.y, q.z + 3.30f}, WARM, 2200, 14); w.lights.back().from = .0135f; }
}
void build(World& w) {
    const float E = -84.0f, R = -73.62f; railFence(w, {{E, 17.2f}, {E, 33.95f}, {R, 33.95f}, {R, 38.95f}}); railFence(w, {{E, 47.25f}, {R, 47.25f}, {R, 42.25f}});
    rampRails(w); terraceEdge(w); doorLamps(w); westRamp(w); parasol(w, -108.0f, 65.6f, .3f); parasol(w, -112.8f, 71.6f, .1f); postCameras(w, {-87.6f, 55.1f});
    MeshBuilder& m = w.st; for (vec2 q : {vec2{-92.35f, 52.8f}, vec2{-92.6f, 26.9f}}) { const int N = 48; std::vector<vec3> t; for (int k = 0; k <= N; k++) { const float a = 2 * PI * k / N, x = q.x + 1.80f * std::cos(a), y = q.y + 1.80f * std::sin(a); t.push_back({x, y, w.groundZ(x, y) + .012f}); } m.frame({0, 0, 0}); m.tint = {34, 33, 32}; m.tube(t, .022f, 6, M_RUBBER); } m.tint = {};
}
void planting(World& w) {
    Rng g(1896); auto u8 = [](float v) { return uint8_t(clampf(v, 0, 255)); };
    // lilyturf along the bricks and round the paving corners before the two lawns
    const std::vector<std::vector<vec2>> T{{{-88.25f, 47.4f}, {-87.47f, 47.4f}, {-87.47f, 58.4f}, {-88.25f, 58.4f}}, {{-94.4f, 44.50f}, {-90.9f, 44.50f}, {-90.9f, 45.05f}, {-94.4f, 45.05f}}, {{-90.9f, 44.50f}, {-90.35f, 44.50f}, {-90.35f, 46.95f}, {-87.6f, 46.95f}, {-87.6f, 47.4f}, {-90.9f, 47.4f}},
        {{-88.25f, 17.6f}, {-87.47f, 17.6f}, {-87.47f, 20.3f}, {-88.25f, 20.3f}}, {{-88.25f, 23.9f}, {-87.47f, 23.9f}, {-87.47f, 29.7f}, {-88.25f, 29.7f}}, {{-94.4f, 36.46f}, {-90.9f, 36.46f}, {-90.9f, 35.91f}, {-94.4f, 35.91f}}, {{-90.9f, 36.46f}, {-90.35f, 36.46f}, {-90.35f, 33.91f}, {-87.5f, 33.91f}, {-87.5f, 33.5f}, {-90.9f, 33.5f}}, {{-89.35f, 20.2f}, {-89.0f, 20.2f}, {-89.0f, 24.0f}, {-89.35f, 24.0f}}, {{-89.35f, 29.6f}, {-89.0f, 29.6f}, {-89.0f, 33.5f}, {-89.35f, 33.5f}}};
    auto turf = [&](const std::vector<vec2>& p, float gap, float h, Tint t) {      // full clumps, leaves half as long as the arm hanging over the stone (autumn 2026, 1434 and 1462)
        vec2 lo = p[0], hi = p[0]; for (auto& q : p) lo = {std::min(lo.x, q.x), std::min(lo.y, q.y)}, hi = {std::max(hi.x, q.x), std::max(hi.y, q.y)}; for (float y = lo.y + gap * .4f; y < hi.y; y += gap) for (float x = lo.x + gap * .4f; x < hi.x; x += gap) {
            const vec2 q{x + g.range(-.3f, .3f) * gap, y + g.range(-.3f, .3f) * gap}; bool in = false; for (size_t i = 0, j = p.size() - 1; i < p.size(); j = i++) if ((p[i].y > q.y) != (p[j].y > q.y) && q.x < (p[j].x - p[i].x) * (q.y - p[i].y) / (p[j].y - p[i].y) + p[i].x) in = !in;
            if (in) { const float k = g.range(.80f, 1.05f); plant(w, "lilyturf", q.x, q.y, g.range(.27f, .35f), h * g.range(.82f, 1.15f), {u8(t.r * k), u8(t.g * k), u8(t.b * k)}); } } };
    for (auto& p : T) turf(p, .17f, .12f, {150, 166, 130});      // low and pale at its edges on 16 April 2026
    // a row of clipped box at the foot of the wall, loose azaleas behind the benches, big evergreens at the north corner
    for (int e = 0; e < 2; e++) for (int k = 0; k < (e ? 16 : 12); k++) { const float y = e ? 33.0f - 1.0f * k : 48.6f + 1.02f * k; if (y < 17.9f) continue; plant(w, "box", -97.82f + g.range(-.05f, .05f), y + g.range(-.04f, .04f), g.range(.50f, .57f), g.range(.86f, .98f), {u8(168 + g.f() * 22), 196, 168}); }
    for (int e = 0; e < 2; e++) for (int i = 0; i < 5; i++) for (int j = 0; j < 3; j++) { const float x = -98.2f + 1.02f * i + (j & 1) * .4f + g.range(-.14f, .14f), d = .75f + .88f * j + g.range(-.1f, .1f); if (x > -94.3f + .5f * (j == 0)) continue; plant(w, j == 0 && i > 2 ? "euonymus" : "yew", x, e ? 36.85f - d : 44.35f + d, g.range(.60f, .74f), g.range(.58f, .72f), {u8(186 + g.f() * 30), u8(200 + g.f() * 30), 178}); }
    for (int i = 0; i < 5; i++) for (int j = 0; j < 5; j++) { const float x = -87.85f - .62f * i + g.range(-.08f, .08f), y = 58.9f + .60f * j + (i & 1) * .3f + g.range(-.08f, .08f); if (length(vec2{x + 88.35f, y - 61.7f}) < .42f || y > 61.75f) continue; plant(w, "euonymus", x, y, g.range(.40f, .50f), g.range(.46f, .58f), {u8(214 + g.f() * 30), u8(226 + g.f() * 20), 214}); }      // low pale-leaved shrubs at the head of the ramp (autumn 2026, 1376)
    lilyturf(w, {{-89.25f, 24.15f}, {-88.2f, 24.15f}, {-88.2f, 26.6f}, {-88.9f, 26.6f}}, .33f, {156, 182, 142});
    // loosely clipped small mounds close together round the great plane, the pachysandra behind them nearly as high (autumn 2026, 1402 to 1434)
    { Rng h(1432); const vec2 c[4] = {{-86.92f, 37.12f}, {-76.32f, 37.0f}, {-76.32f, 43.96f}, {-86.92f, 43.84f}}; for (int e = 0; e < 4; e++) { const vec2 a = c[e], d = c[(e + 1) & 3] - a; const vec2 n{-(d.y) / length(d), d.x / length(d)}; const int N = int(length(d) / .44f); for (int k = 0; k < 6 * N; k++) g.f();      /* so many throws of the dice the single row had: whatever is planted after it keeps its place */
        const int M = int(length(d) / .31f); for (int r = 0; r < 2; r++) for (int k = 0; k < M; k++) { const vec2 q = a + d * ((k + (r ? .5f : 0) + h.range(-.25f, .25f)) / M) + n * (r * .36f + h.range(-.05f, .05f)); plant(w, "box", q.x, q.y, h.range(.40f, .50f), h.range(.50f, .60f) - .04f * r, {u8(182 + h.f() * 20), u8(204 + h.f() * 16), 164}); } } }      // two rows close behind each other, grown into one lumpy hedge (sept 1428, 1432)
    // against the north side of Earl Hall: a broad yew at the corner of the walk (autumn 2026, 1462 to 1474)
    plant(w, "yew", -80.6f, 9.6f, 1.45f, 1.65f, {186, 200, 176}); plant(w, "yew", -80.2f, 7.4f, 1.35f, 1.5f, {180, 196, 172}); plant(w, "yew", -78.6f, 8.3f, 1.2f, 1.35f, {184, 198, 174});
    plant(w, "globe", -98.3f, 62.4f, .60f, 1.12f, {186, 206, 178});
    // before the granite of Earl Hall's south side: two golden yews (sept 1524 to 1528); what is low there comes with floraEarl()
    plant(w, "yew", -72.3f, -8.55f, 1.05f, .85f, {226, 232, 158}); plant(w, "yew", -68.75f, -8.75f, 1.45f, 1.0f, {255, 232, 120});
    // The hedges of the walk south of Earl Hall are gone since the spring of 2026: rows of clipped box balls, two feet high and touching each other, with the lamps standing in gaps of the southern one (two photographs of 11 April)
    { Rng h(411); auto ball = [&](float x, float y) { for (vec2 q : {vec2{-84.6f, -16.9f}, vec2{-75.7f, -16.4f}, vec2{-66.1f, -16.4f}, vec2{-55.8f, -16.35f}}) if (length(vec2{x - q.x, y - q.y}) < .52f) return; plant(w, "box", x + h.range(-.03f, .03f), y + h.range(-.03f, .03f), h.range(.34f, .39f), h.range(.61f, .71f), {u8(148 + h.f() * 18), u8(164 + h.f() * 14), 124}); };
      for (float x = -84.75f; x < -56.5f; x += .655f) ball(x, -16.15f); for (float x = -74.0f; x < -57.8f; x += .655f) ball(x, -13.32f); for (float y = -12.66f; y < -9.0f; y += .655f) ball(-57.95f, y); for (float x = -54.95f; x < -44.9f; x += .655f) ball(x, -13.30f); for (float y = -12.62f; y < -10.6f; y += .655f) ball(-54.75f, y); }
    plant(w, "magyoung", -64.9f, -10.4f, 1.30f, 4.3f, {}); plant(w, "rhodo", -77.4f, -9.6f, 1.05f, 1.85f, {236, 244, 214}); plant(w, "rhodo", -73.6f, -9.4f, .95f, 1.75f, {236, 244, 214});
    // before Lewisohn: a row of box balls along the north edge of the lawn; low hoops where the walk south of Earl Hall meets the bricks (autumn 2026, 1538 to 1546)
    for (int k = 0; k < 9 * 5; k++) g.f();      // the row of box balls stands at the kerb, in area_lewisohncourt.cpp
    rk::hoops(w, {{-83.2f, -13.40f}, {-85.5f, -13.40f}}, .40f, .20f);      // along the concrete only, the bricks have a kerb (1539, 1542)
    // the low strips under the rails
    const std::vector<std::vector<vec2>> D{{{-84.42f, 17.1f}, {-83.9f, 17.1f}, {-83.9f, 33.6f}, {-84.42f, 33.6f}}, {{-84.42f, 33.42f}, {-73.55f, 33.42f}, {-73.55f, 34.14f}, {-84.42f, 34.14f}}, {{-74.02f, 34.4f}, {-73.55f, 34.4f}, {-73.55f, 38.8f}, {-74.02f, 38.8f}},
        {{-84.42f, 47.6f}, {-83.9f, 47.6f}, {-83.9f, 61.6f}, {-84.42f, 61.6f}}, {{-84.42f, 46.85f}, {-73.55f, 46.85f}, {-73.55f, 47.60f}, {-84.42f, 47.60f}}, {{-74.02f, 42.5f}, {-73.55f, 42.5f}, {-73.55f, 46.85f}, {-74.02f, 46.85f}}};
    for (auto& p : D) turf(p, .21f, .22f, {166, 188, 146});
}
}  // namespace
static Own reg({}, build, 1), reg2({}, planting, 2);
void floraEarl(World& w) {
    // the bed south of Earl Hall between the branch walk and the shrubs of area_earlcourt.cpp (sept 1524 to 1532): bare brown earth along the walk and under the lace-leaf maple, a drift of yellow-green false spirea, low cover in the sun
    { Rng e(1526); for (vec2 q : {vec2{-72.95f, -12.35f}, vec2{-72.25f, -12.55f}, vec2{-72.60f, -11.80f}, vec2{-71.80f, -12.05f}, vec2{-71.15f, -12.40f}, vec2{-71.25f, -11.60f}, vec2{-70.55f, -11.95f}, vec2{-73.30f, -11.45f}, vec2{-71.95f, -11.30f}, vec2{-70.65f, -11.25f}, vec2{-72.75f, -10.95f}}) flora(w, "ferny", q.x + e.range(-.08f, .08f), q.y - .35f + e.range(-.08f, .08f), e.range(.52f, .74f), e.range(.46f, .60f), {uint8_t(222 + e.f() * 30), 255, uint8_t(205 + e.f() * 30)});
      // a light green mat of small leaves from the walk to the shrubs, thin and brown at the edge of the concrete
      for (float y = -13.80f; y < -7.0f; y += .25f) for (float x = -74.0f; x < -57.45f; x += .27f) { const float X = x + e.range(-.09f, .09f), Y = y + e.range(-.08f, .08f), edge = Y + 14.0f; const bool shrubs = X < -70.2f && X > -73.6f && Y > -13.05f && Y < -11.1f, bare = length(vec2{X + 70.05f, Y + 9.9f}) < 1.15f + .25f * e.f() || (Y > -10.35f + .25f * e.f() && X < -61.9f) || (X < -73.4f && Y < -11.6f) || edge < .10f + .35f * e.f() * e.f(); if (shrubs || bare || e.f() < .04f) continue; flora(w, "lowmat", X, Y, e.range(.10f, .16f), e.range(.20f, .26f), {uint8_t(226 + e.f() * 28), 250, uint8_t(196 + e.f() * 24)}); }
      // in the corner beside the porch a broad dome of small pale leaves, a man's height; before it a knee-high leafy bush (1524)
      flora(w, "paledome", -65.35f, -7.75f, 1.95f, 1.75f); flora(w, "hydrangea", -64.2f, -9.35f, .82f, .52f, {236, 246, 190}); flora(w, "rhodo", -62.9f, -8.95f, .70f, .50f, {236, 246, 196});
    }
}
