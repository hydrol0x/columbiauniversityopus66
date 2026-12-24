// The court before Mathematics Hall and the ground round it: the ramp's hand rails, the black two-rail fences along the lawns, the cameras on a lamp post, edging and planting of the two
// small lawns with the red maples. Places: 2017 lidar, films of December 2021 and 2022 through their solved cameras (tour 412 to 436, feb21 440 to 448, drone1 170, drone2 284 to 316); state as in
// autumn 2026, when the old yews along the bricks had given way to lilyturf and to a row of round box. The outlines of paving and beds are in tools/campus_layout.py.
#include "campus.h"
#include "railkit.h"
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
void build(World& w) {
    const float E = -84.46f, R = -73.80f; railFence(w, {{E, 17.2f}, {E, 33.95f}, {R, 33.95f}, {R, 38.95f}}); railFence(w, {{E, 61.7f}, {E, 47.25f}, {R, 47.25f}, {R, 42.25f}});
    rampRails(w); terraceEdge(w); postCameras(w, {-87.6f, 55.1f});
    MeshBuilder& m = w.st; for (vec2 q : {vec2{-92.35f, 52.8f}, vec2{-92.6f, 26.9f}}) { const int N = 48; std::vector<vec3> t; for (int k = 0; k <= N; k++) { const float a = 2 * PI * k / N, x = q.x + 1.80f * std::cos(a), y = q.y + 1.80f * std::sin(a); t.push_back({x, y, w.groundZ(x, y) + .012f}); } m.frame({0, 0, 0}); m.tint = {34, 33, 32}; m.tube(t, .022f, 6, M_RUBBER); } m.tint = {};
}
void planting(World& w) {
    Rng g(1896); auto u8 = [](float v) { return uint8_t(clampf(v, 0, 255)); };
    // lilyturf along the bricks and round the paving corners before the two lawns
    const std::vector<std::vector<vec2>> T{{{-88.25f, 47.4f}, {-87.47f, 47.4f}, {-87.47f, 56.6f}, {-88.25f, 56.6f}}, {{-93.6f, 44.62f}, {-91.95f, 44.62f}, {-91.95f, 45.3f}, {-93.6f, 45.3f}}, {{-91.95f, 44.62f}, {-91.35f, 44.62f}, {-91.35f, 46.85f}, {-87.5f, 46.85f}, {-87.5f, 47.4f}, {-91.95f, 47.4f}},
        {{-88.25f, 17.6f}, {-87.47f, 17.6f}, {-87.47f, 20.3f}, {-88.25f, 20.3f}}, {{-88.25f, 23.9f}, {-87.47f, 23.9f}, {-87.47f, 29.7f}, {-88.25f, 29.7f}}, {{-93.6f, 36.6f}, {-91.95f, 36.6f}, {-91.95f, 35.9f}, {-93.6f, 35.9f}}, {{-91.95f, 36.6f}, {-91.35f, 36.6f}, {-91.35f, 34.4f}, {-87.5f, 34.4f}, {-87.5f, 33.85f}, {-91.95f, 33.85f}}, {{-89.35f, 20.2f}, {-89.0f, 20.2f}, {-89.0f, 24.0f}, {-89.35f, 24.0f}}, {{-89.35f, 29.6f}, {-89.0f, 29.6f}, {-89.0f, 33.5f}, {-89.35f, 33.5f}}};
    for (auto& p : T) lilyturf(w, p, .27f, {206, 222, 205});
    // a row of clipped box at the foot of the wall, loose azaleas behind the benches, big evergreens at the north corner
    for (int e = 0; e < 2; e++) for (int k = 0; k < (e ? 16 : 12); k++) { const float y = e ? 33.0f - 1.0f * k : 48.6f + 1.02f * k; if (y < 17.9f) continue; plant(w, "box", -97.82f + g.range(-.05f, .05f), y + g.range(-.04f, .04f), g.range(.50f, .57f), g.range(.86f, .98f), {u8(168 + g.f() * 22), 196, 168}); }
    for (int e = 0; e < 2; e++) for (int i = 0; i < 5; i++) for (int j = 0; j < 3; j++) { const float x = -98.2f + 1.02f * i + (j & 1) * .4f + g.range(-.14f, .14f), d = .75f + .88f * j + g.range(-.1f, .1f); if (x > -94.3f + .5f * (j == 0)) continue; plant(w, g.f() < .7f ? "azalea" : "rhodo", x, e ? 36.85f - d : 44.35f + d, g.range(.58f, .72f), g.range(.62f, .80f), {u8(196 + g.f() * 34), u8(200 + g.f() * 30), 176}); }
    plant(w, "yew", -97.7f, 60.9f, 1.05f, 2.0f, {176, 186, 172}); plant(w, "rhodo", -96.6f, 61.9f, 1.0f, 1.6f, {180, 190, 170});
    for (vec2 q : {vec2{-88.15f, 19.95f}}) plant(w, "box", q.x, q.y, .48f, .72f, {176, 200, 172});      // one by each bench of the south walk (drone2 302)
    for (int i = 0; i < 3; i++) for (int j = 0; j < 7; j++) { const float x = -87.85f - .62f * i + g.range(-.08f, .08f), y = 57.2f + .66f * j + (i & 1) * .3f + g.range(-.08f, .08f); if (length(vec2{x + 88.35f, y - 61.7f}) < .42f || y > 61.75f) continue; plant(w, "azalea", x, y, g.range(.40f, .50f), g.range(.46f, .58f), {u8(214 + g.f() * 30), u8(222 + g.f() * 20), 206}); }      // low pale-leaved shrubs at the head of the ramp (autumn 2026, 1376)
    lilyturf(w, {{-89.25f, 24.15f}, {-88.2f, 24.15f}, {-88.2f, 26.6f}, {-88.9f, 26.6f}}, .33f, {206, 222, 205});
    // loosely clipped small mounds close together round the great plane, the pachysandra behind them nearly as high (autumn 2026, 1402 to 1434)
    { const vec2 c[4] = {{-86.68f, 36.78f}, {-76.32f, 36.78f}, {-76.32f, 44.47f}, {-86.68f, 44.47f}}; for (int e = 0; e < 4; e++) { const vec2 a = c[e], d = c[(e + 1) & 3] - a; const int N = int(length(d) / .56f); for (int k = 0; k < N; k++) { const vec2 q = a + d * ((k + g.range(-.12f, .12f)) / N); plant(w, "box", q.x, q.y, g.range(.40f, .47f), g.range(.44f, .56f), {u8(186 + g.f() * 26), u8(208 + g.f() * 20), 172}); } } }
    // against the north side of Earl Hall: azaleas and rhododendrons under the crab, a broad yew at the corner of the walk (autumn 2026, 1462 to 1474)
    for (int k = 0; k < 17; k++) { const float x = -77.2f + 1.12f * k + g.range(-.2f, .2f); if (x > -59.5f) break; plant(w, k % 3 == 1 ? "rhodo" : "azalea", x, 6.4f + g.range(-.25f, .25f), g.range(.62f, .85f), g.range(.85f, 1.25f), {u8(190 + g.f() * 30), u8(200 + g.f() * 26), 176}); if (k % 2) plant(w, "leucothoe", x + .4f, 7.55f + g.range(-.2f, .2f), g.range(.42f, .55f), g.range(.45f, .6f), {190, 210, 180}); }
    plant(w, "yew", -80.6f, 9.6f, 1.45f, 1.65f, {186, 200, 176}); plant(w, "yew", -80.2f, 7.4f, 1.35f, 1.5f, {180, 196, 172}); plant(w, "yew", -78.6f, 8.3f, 1.2f, 1.35f, {184, 198, 174});
    plant(w, "globe", -98.6f, 62.0f, .62f, 1.15f, {186, 206, 178});
    // the dark low strips under the rails
    const std::vector<std::vector<vec2>> D{{{-84.62f, 17.1f}, {-84.28f, 17.1f}, {-84.28f, 33.6f}, {-84.62f, 33.6f}}, {{-84.55f, 33.62f}, {-73.58f, 33.62f}, {-73.58f, 34.40f}, {-84.55f, 34.40f}}, {{-74.02f, 34.4f}, {-73.58f, 34.4f}, {-73.58f, 38.8f}, {-74.02f, 38.8f}},
        {{-84.62f, 47.6f}, {-84.28f, 47.6f}, {-84.28f, 60.9f}, {-84.62f, 60.9f}}, {{-84.55f, 46.85f}, {-73.58f, 46.85f}, {-73.58f, 47.60f}, {-84.55f, 47.60f}}, {{-74.02f, 42.5f}, {-73.58f, 42.5f}, {-73.58f, 46.85f}, {-74.02f, 46.85f}}};
    for (auto& p : D) lilyturf(w, p, .30f, {150, 168, 150});
}
}  // namespace
static Own reg({}, build, 1), reg2({}, planting, 2);
