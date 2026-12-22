// Ground round Low Library that the cooked layout cannot express: the flagged slope to the basement door on the north-east diagonal with its stone cheeks,
// iron gully grates and slot drains in the brick, pale service covers before Kent, and the winter shrubs of the beds by the great steps and the curved seats.
// Plan and levels: 2017 lidar; what is there and how it looks: the walking tour (278, 286, 312, 346 to 350, 394 to 404, 1212 to 1230).
#include "campus.h"
namespace {
const Tint CHEEK{206, 200, 188}, STEEL{62, 64, 66}, GAP{12, 12, 13}, PLATE{150, 164, 160};
// block with softly worn upper edges, standing in the current frame; the top may slope from za to zb along x
void coped(MeshBuilder& m, float x0, float x1, float y0, float y1, float z0, float za, float zb, Mat mt, float e = .028f) {
    auto Z = [&](float x) { return mixf(za, zb, (x - x0) / (x1 - x0)); }; const vec2 q[4] = {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}, i[4] = {{x0 + e, y0 + e}, {x1 - e, y0 + e}, {x1 - e, y1 - e}, {x0 + e, y1 - e}};
    for (int k = 0; k < 4; k++) { const vec2 a = q[k], b = q[(k + 1) & 3], c = i[k], d = i[(k + 1) & 3], ma = mix(a, c, .3f), mb = mix(b, d, .3f); m.quad({a.x, a.y, z0}, {b.x, b.y, z0}, {b.x, b.y, Z(b.x) - e}, {a.x, a.y, Z(a.x) - e}, mt); m.quad({a.x, a.y, Z(a.x) - e}, {b.x, b.y, Z(b.x) - e}, {mb.x, mb.y, Z(b.x) - e * .3f}, {ma.x, ma.y, Z(a.x) - e * .3f}, mt); m.quad({ma.x, ma.y, Z(a.x) - e * .3f}, {mb.x, mb.y, Z(b.x) - e * .3f}, {d.x, d.y, Z(d.x)}, {c.x, c.y, Z(c.x)}, mt); }
    m.quad({i[0].x, i[0].y, Z(i[0].x)}, {i[1].x, i[1].y, Z(i[1].x)}, {i[2].x, i[2].y, Z(i[2].x)}, {i[3].x, i[3].y, Z(i[3].x)}, mt);
}
// cheeks of the slope: 38 cm wide, 27 cm above the flags, in three stones each, ending in a heavier block with a sunk front (350)
void slope(World& w) {
    MeshBuilder& m = w.st; const float D = std::sqrt(.5f); const vec2 O{20.9f, 20.9f}; const float L = 5.35f;
    for (float s : {-1.f, 1.f}) {
        const vec2 c = O + vec2{D, -D} * (s * 1.04f); m.frame({c.x, c.y, 0}, PI / 4); auto G = [&](float t) { const vec2 p = O + vec2{D, D} * t; return w.groundZ(p.x, p.y); };
        const float cut[4] = {-.35f, 1.6f, 3.4f, L}; for (int k = 0; k < 3; k++) { const float a = cut[k] + (k ? .004f : 0), b = cut[k + 1] - .004f; m.tint = k == 1 ? Tint{198, 193, 182} : CHEEK; coped(m, a, b, -.19f, .19f, G(L) - .15f, G(std::max(0.f, a)) + .27f, G(b) + .27f, M_LIMESTONE); }
        m.tint = CHEEK; const float z = G(L + .2f); coped(m, L + .004f, L + .42f, -.22f, .22f, z - .15f, z + .34f, z + .34f, M_LIMESTONE, .035f); coped(m, L + .02f, L + .46f, -.25f, .25f, z - .15f, z + .09f, z + .09f, M_LIMESTONE, .03f);
    }
    m.frame({0, 0, 0}); m.tint = {};
}
// cast-iron gully grate: a frame level with the bricks, bars across a dark pit
void grate(World& w, float x, float y, float deg, float l = .60f, float b = .30f) {
    MeshBuilder& m = w.st; m.frame({x, y, w.groundZ(x, y)}, deg * PI / 180); const float h = l / 2, d = b / 2, t = .012f; m.tint = GAP; m.quad({-h, -d, .003f}, {h, -d, .003f}, {h, d, .003f}, {-h, d, .003f}, M_DARK); m.tint = STEEL;
    m.box({-h, -d, -.02f}, {h, -d + .03f, t}, M_IRON, 16); m.box({-h, d - .03f, -.02f}, {h, d, t}, M_IRON, 16); m.box({-h, -d + .03f, -.02f}, {-h + .03f, d - .03f, t}, M_IRON, 16); m.box({h - .03f, -d + .03f, -.02f}, {h, d - .03f, t}, M_IRON, 16); m.box({-h, -.012f, 0}, {h, .012f, t * .8f}, M_IRON, 16);
    const int n = int((l - .06f) / .036f); for (int k = 1; k < n; k++) { const float u = -h + .03f + (l - .06f) * k / n; m.box({u - .008f, -d + .03f, 0}, {u + .008f, d - .03f, t * .9f}, M_IRON, 16); } m.frame({0, 0, 0}); m.tint = {};
}
// slot drain: steel plates in a row with a dark slit down the middle
void slot(World& w, vec2 a, vec2 b, float wd = .16f) {
    MeshBuilder& m = w.st; const vec2 d = normalize(b - a); const float L = length(b - a), yaw = std::atan2(d.y, d.x); const int n = std::max(1, int(L / .92f + .5f));
    for (int k = 0; k < n; k++) { const float s0 = L * k / n, s1 = L * (k + 1) / n; const vec2 p = a + d * s0, q = a + d * s1; m.frame({p.x, p.y, 0}, yaw); const float za = w.groundZ(p.x, p.y) + .006f, zb = w.groundZ(q.x, q.y) + .006f, h = wd / 2, l = s1 - s0 - .006f; m.tint = GAP; m.quad({0, -h, za - .003f}, {s1 - s0, -h, zb - .003f}, {s1 - s0, h, zb - .003f}, {0, h, za - .003f}, M_DARK); m.tint = PLATE;
        for (float s : {-1.f, 1.f}) { const float y0 = s < 0 ? -h : .011f, y1 = s < 0 ? -.011f : h; m.quad({.006f, y0, za}, {l, y0, zb}, {l, y1, zb}, {.006f, y1, za}, M_IRON); } }
    m.frame({0, 0, 0}); m.tint = {};
}
void cover(World& w, float x, float y, float s = .58f) {      // pale chequer plate in a dark frame
    MeshBuilder& m = w.st; m.frame({x, y, w.groundZ(x, y)}); const float h = s / 2, k = s * .39f; m.tint = GAP; m.quad({-h, -k, .003f}, {h, -k, .003f}, {h, k, .003f}, {-h, k, .003f}, M_DARK); m.tint = {196, 204, 206}; const float e = .012f; m.quad({-h + e, -k + e, .007f}, {h - e, -k + e, .007f}, {h - e, k - e, .007f}, {-h + e, k - e, .007f}, M_CONCRETE); m.frame({0, 0, 0}); m.tint = {};
}
void flags(World& w); void limpFlags(World& w); void stands(World& w); void wellhead(World& w, float x, float y);
void ironwork(World& w) {
    slope(w); flags(w); wellhead(w, -49.3f, -.2f); limpFlags(w); stands(w);
    for (auto& g : std::vector<vec3>{{-22.9f, 39.0f, 0}, {-23.4f, 42.6f, 0}, {-39.6f, 38.6f, 90}, {-42.7f, 37.3f, 90}, {42.2f, 4.2f, 90}, {43.0f, -10.4f, 90}, {43.0f, -4.9f, 90}, {42.5f, 18.9f, 90}, {42.9f, -16.4f, 90}, {22.3f, -47.4f, 0}, {22.5f, 39.2f, 0}}) grate(w, g.x, g.y, g.z);
    slot(w, {-27.6f, 38.6f}, {-27.6f, 42.9f}); slot(w, {-26.0f, 35.6f}, {-24.2f, 35.6f}, .22f); slot(w, {-39.2f, 38.3f}, {-38.7f, 38.3f}); slot(w, {38.6f, -26.9f}, {38.6f, -24.2f});
    for (vec2 q : {vec2{70.4f, -62.9f}, vec2{76.4f, -63.0f}, vec2{90.6f, -63.7f}, vec2{94.5f, -62.8f}, vec2{94.5f, -63.6f}, vec2{98.2f, -62.6f}, vec2{103.7f, -65.2f}, vec2{109.0f, -65.2f}, vec2{52.4f, -70.5f}, vec2{52.4f, -72.4f}}) cover(w, q.x, q.y);
}
// blue-grey flags of the two courts before Uris, four by three feet, joints in line (372, 390, 396)
void flags(World& w) {
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); Rng g(43); const float Y0 = 43.2f, Y1 = 59.9f, X[2][2] = {{13.05f, 26.75f}, {-27.4f, -13.65f}};
    for (auto& q : X) {
        const float dx = q[1] - q[0], dy = Y1 - Y0, z[4] = {w.groundZ(q[0] + .1f, Y0 + .5f), w.groundZ(q[1] - .1f, Y0 + .5f), w.groundZ(q[1] - .1f, Y1 - .1f), w.groundZ(q[0] + .1f, Y1 - .1f)}; const int nx = int(dx / 1.22f + .5f), ny = int(dy / .92f + .5f);
        auto P = [&](float u, float v) { return vec3{q[0] + dx * u, Y0 + dy * v, mixf(mixf(z[0], z[1], u), mixf(z[3], z[2], u), v) + .009f}; };
        m.tint = {74, 80, 84}; m.quad(P(0, 0) - vec3{0, 0, .004f}, P(1, 0) - vec3{0, 0, .004f}, P(1, 1) - vec3{0, 0, .004f}, P(0, 1) - vec3{0, 0, .004f}, M_CONCRETE);
        const float ex = .004f / dx, ey = .004f / dy; for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) { const int k = g.i(26), b = g.i(12); m.tint = {uint8_t(196 + k), uint8_t(204 + k - b / 3), uint8_t(212 + k - b)}; m.quad(P(float(i) / nx + ex, float(j) / ny + ey), P(float(i + 1) / nx - ex, float(j) / ny + ey), P(float(i + 1) / nx - ex, float(j + 1) / ny - ey), P(float(i) / nx + ex, float(j + 1) / ny - ey), M_BLUESTONE); }
    }
    m.tint = {};
}
// medieval wellhead on the lawn before Earl Hall: eight sides with pointed niches and worn figures under a heavy rim (seen from the air only: drone1 170, 172; the figures are guessed)
void wellhead(World& w, float x, float y) {
    MeshBuilder& m = w.st; const float z = w.groundZ(x, y) - .03f; const Tint ST{214, 206, 190}, SH{150, 143, 130}; m.frame({x, y, z}); m.tint = ST;
    m.lathe({{.66f, 0}, {.66f, .12f}, {.60f, .15f}}, 8, {0, 0, 0}, M_LIMESTONE, PI / 8, 2 * PI + PI / 8, false); m.lathe({{.60f, .15f}, {.53f, .21f}, {.53f, .84f}, {.58f, .88f}, {.60f, .93f}, {.60f, 1.0f}, {.57f, 1.03f}, {.44f, 1.03f}, {.41f, 1.0f}}, 8, {0, 0, 0}, M_LIMESTONE, PI / 8, 2 * PI + PI / 8, false);
    m.tint = SH; m.lathe({{.41f, 1.0f}, {.41f, .45f}, {.0f, .45f}}, 8, {0, 0, 0}, M_LIMESTONE, PI / 8, 2 * PI + PI / 8, false);
    const float ap = .53f * std::cos(PI / 8), hw = .53f * std::sin(PI / 8); for (int k = 0; k < 8; k++) {
        m.frame({x, y, z}, k * PI / 4); const float f = -ap, b = hw - .045f; std::vector<vec3> arch; for (int i = 0; i <= 6; i++) { const float t = i / 6.f * 1.047f; arch.push_back({b - 2 * b * (1 - std::cos(t)), f, .50f + 2 * b * .86f * std::sin(t) * .9f}); } std::vector<vec3> rib{{b, f - .008f, .24f}}; for (auto& q : arch) rib.push_back({q.x, f - .008f, q.z}); for (int i = 5; i >= 0; i--) rib.push_back({-arch[size_t(i)].x, f - .008f, arch[size_t(i)].z}); rib.push_back({-b, f - .008f, .24f});
        std::vector<vec3> in; for (auto& q : rib) in.push_back({q.x, f - .003f, q.z}); std::reverse(in.begin(), in.end()); std::vector<vec3> in2(in.rbegin(), in.rend()); m.tint = SH; m.poly(vec3(cross(in2[1] - in2[0], in2[2] - in2[0])).y < 0 ? in2 : in, M_LIMESTONE); m.tint = ST; m.tube(rib, .017f, 6, M_LIMESTONE); m.tube({{-hw, f, .22f}, {hw, f, .22f}}, .02f, 6, M_LIMESTONE);
        m.lathe({{.055f, 0}, {.062f, .10f}, {.045f, .26f}, {.05f, .32f}, {.02f, .37f}}, 8, {0, f - .005f, .24f}, M_LIMESTONE); m.sphere({0, f - .012f, .65f}, {.034f, .034f, .042f}, 8, M_LIMESTONE); }
    m.frame({0, 0, 0}); m.tint = {}; for (int k = 0; k < 8; k++) { const vec3 a{x + .6f * std::cos(k * PI / 4), y + .6f * std::sin(k * PI / 4), z}, b{x + .6f * std::cos((k + 1) * PI / 4), y + .6f * std::sin((k + 1) * PI / 4), z}, u{0, 0, 1}; for (vec3 q : {a, b, b + u, a, b + u, a + u}) w.colTri.push_back(q); }
}
// limp flags on the two poles: the pale blue one of the university to the east (224, 236, 1240), the national one to the west (drone1 172)
void limpFlags(World& w) {
    MeshBuilder& m = w.st; for (int s = 0; s < 2; s++) {
        const float x = s ? -41.2f : 41.2f, y = s ? -46.5f : -46.3f, zt = w.groundZ(x, y) + 24.1f; m.frame({x, y, 0}, s ? 2.3f : -2.2f); const int R = 14, C = 9; vec3 p[R + 1][C + 1];
        for (int r = 0; r <= R; r++) for (int c = 0; c <= C; c++) { const float v = float(r) / R, u = float(c) / C, wd = .10f + .44f * std::sin(std::min(1.f, v * 1.25f) * PI / 2) * (v > .8f ? 1 - .75f * (v - .8f) / .2f : 1), a = .035f + .085f * v; p[r][c] = {.11f + wd * u, a * std::sin(u * 13 + v * 2.2f) * (1 - .3f * u), zt - 3.6f * v - .55f * u * v}; }
        for (int r = 0; r < R; r++) for (int c = 0; c < C; c++) { const bool canton = r < 6 && c > 1; m.tint = !s ? Tint{uint8_t(112 + 6 * (c & 1)), 176, 222} : canton ? Tint{42, 52, 98} : c % 2 ? Tint{178, 38, 50} : Tint{232, 230, 226}; m.quad(p[r + 1][c], p[r + 1][c + 1], p[r][c + 1], p[r][c], M_FABRIC); }
    }
    m.frame({0, 0, 0}); m.tint = {};
}
// campus map in a black frame among the leaves of the south-east bed (278, 286), and the small "no dogs" sign at the end of the hedge before the chapel (326, 328)
void stands(World& w) {
    MeshBuilder& m = w.st; auto pl = [&](float x0, float x1, float z0, float z1, float y, Tint t) { m.tint = t; m.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, M_SIGN); }; const Tint BK{26, 26, 29};
    { const float x = 29.3f, y = -42.5f; m.frame({x, y, w.groundZ(x, y)}, .17f); m.tint = BK; for (float s : {-.44f, .44f}) m.box({s - .035f, -.05f, -.05f}, {s + .035f, .05f, 2.32f}, M_PAINT, 16); for (float z : {.45f, .88f, 2.26f}) m.box({-.41f, -.035f, z - .03f}, {.41f, .035f, z + .03f}, M_PAINT); m.box({-.41f, -.02f, .9f}, {.41f, .02f, 2.24f}, M_PAINT);
      for (float s : {-1.f, 1.f}) m.tube({{s * .40f, 0, .06f}, {-s * .40f, 0, .86f}}, .012f, 4, M_PAINT); Rng g(286);
      for (int e = 0; e < 2; e++) { m.frame({x, y, w.groundZ(x, y)}, .17f + e * PI); pl(-.385f, .385f, 1.45f, 2.21f, -.0215f, {178, 204, 170}); pl(-.385f, .385f, .93f, 1.44f, -.0215f, {110, 126, 140});
          for (float q : {-.31f, -.10f, .12f, .30f}) pl(q - .012f, q + .012f, 1.45f, 2.21f, -.0222f, {232, 234, 226}); for (float q : {1.52f, 1.70f, 1.86f, 2.0f, 2.13f}) pl(-.385f, .385f, q - .010f, q + .010f, -.0224f, {232, 234, 226});
          for (int k = 0; k < 34; k++) { const float a = -.36f + .72f * g.f(), b = 1.47f + .70f * g.f(), c = g.range(.02f, .07f), d = g.range(.018f, .05f); pl(a, std::min(.38f, a + c), b, std::min(2.2f, b + d), -.0228f, k % 3 ? Tint{96, 112, 126} : Tint{150, 116, 104}); }
          for (int c = 0; c < 4; c++) for (int k = 0; k < 13; k++) pl(-.35f + .18f * c, -.35f + .18f * c + g.range(.06f, .14f), 1.38f - .033f * k, 1.394f - .033f * k, -.0222f, {212, 218, 224}); } }
    { const float x = 44.1f, y = 3.85f; m.frame({x, y, w.groundZ(x, y)}, -1.05f); m.tint = BK; m.box({-.018f, -.012f, -.05f}, {.018f, .012f, .62f}, M_PAINT, 16); m.box({-.16f, -.018f, .36f}, {.16f, -.010f, .78f}, M_PAINT); pl(-.155f, .155f, .365f, .775f, -.0185f, {40, 44, 66}); pl(-.13f, .13f, .70f, .735f, -.019f, {214, 218, 226});
      m.tint = {226, 228, 232}; std::vector<vec3> ring; for (int k = 0; k <= 20; k++) ring.push_back({.105f * std::cos(k * PI / 10), -.020f, .53f + .105f * std::sin(k * PI / 10)}); m.tube(ring, .009f, 4, M_PAINT); m.tube({{-.075f, -.020f, .605f}, {.075f, -.020f, .455f}}, .009f, 4, M_PAINT); pl(-.055f, .045f, .505f, .555f, -.0195f, {226, 228, 232}); pl(.03f, .07f, .54f, .585f, -.0195f, {226, 228, 232}); pl(-.05f, -.03f, .465f, .505f, -.0195f, {226, 228, 232}); pl(.02f, .04f, .465f, .505f, -.0195f, {226, 228, 232}); }
    m.frame({0, 0, 0}); m.tint = {};
}
// kind, x, y, scale; colours of late December
struct Bush { const char* n; float x, y, s; Tint t; };
void shrubs(World& w) {
    const Tint RED{206, 142, 118}, TAN{226, 196, 150}, GREEN{238, 248, 184}, LIME{230, 244, 150}; Rng g(2711);
    std::vector<Bush> B; auto both = [&](const char* n, float x, float y, float s, Tint t) { B.push_back({n, x, y, s, t}); B.push_back({n, -.3f - x, y, s, t}); };
    // beside the great steps (274 to 278): red-brown twigs behind the wrapped box, low azaleas in the middle, a ring of low green round the hornbeam
    for (float x : {22.6f, 23.2f}) both("shrub_twig", x, -41.6f, 1.0f, RED); for (int k = 0; k < 14; k++) both("shrub_twig", 15.5f + .5f * (k % 7) + g.range(-.12f, .12f), k < 7 ? -41.7f : -40.8f, g.range(.95f, 1.15f), {220, 146, 116});
    for (vec2 q : {vec2{19.6f, -41.2f}, vec2{20.5f, -40.6f}, vec2{21.2f, -41.3f}, vec2{19.2f, -39.8f}, vec2{20.6f, -39.3f}}) both("shrub_low", q.x, q.y, 1.0f, GREEN);
    for (int k = 0; k < 9; k++) { const float a = k * .698f; both("shrub_low", 19.4f + 1.9f * std::cos(a), -35.6f + 1.9f * std::sin(a), .8f, GREEN); }
    for (vec2 q : {vec2{20.4f, -26.0f}, vec2{19.6f, -24.4f}, vec2{21.4f, -26.8f}}) both("shrub_dome", q.x, q.y, .95f, GREEN);
    // behind the curved seats (312 to 318): rust grasses to the south, a yellow-green shrub in the middle, heather at the ends
    for (vec2 q : {vec2{34.4f, -4.6f}, vec2{33.4f, -3.6f}, vec2{35.6f, -5.2f}, vec2{32.8f, -2.4f}, vec2{33.3f, 3.6f}, vec2{34.6f, 4.7f}}) both("shrub_twig", q.x, q.y, .95f, TAN);
    for (vec2 q : {vec2{32.9f, .2f}, vec2{33.0f, 1.8f}, vec2{32.8f, -1.1f}}) both("shrub_leafy", q.x, q.y, 1.05f, LIME);
    for (float y : {-5.1f, 5.1f}) { both("shrub_low", 37.2f, y, .7f, {176, 128, 140}); both("shrub_low", 36.3f, y, .75f, GREEN); }
    // Low's north-west door (400): one round bare shrub beside the walk; the north-east slope (346 to 350): low planting on both sides
    B.push_back({"shrub_twig", -20.7f, 28.6f, 1.25f, RED}); B.push_back({"shrub_twig", -20.9f, 27.3f, 1.1f, RED}); for (vec2 q : {vec2{21.6f, 25.9f}, vec2{22.4f, 27.4f}, vec2{20.5f, 24.2f}, vec2{20.2f, 27.6f}, vec2{26.6f, 21.6f}, vec2{25.0f, 20.6f}, vec2{27.9f, 20.6f}}) B.push_back({g.f() < .5f ? "shrub_low" : "shrub_twig", q.x, q.y, g.range(.65f, .9f), GREEN});
    // thicket of bare red-brown twigs between the west walk and the lawn before Earl and Lewisohn (drone1 170, drone2 284)
    for (float y = -42.4f; y < -14.6f; y += 1.12f) for (float x = -52.2f; x < -44.5f; x += 1.2f) { if (y > -17.6f && x > -46.0f) continue; B.push_back({"shrub_twig", x + g.range(-.4f, .4f), y + g.range(-.4f, .4f), g.range(1.0f, 1.3f), {uint8_t(176 + g.i(40)), uint8_t(120 + g.i(24)), uint8_t(108 + g.i(20))}}); }
    // before Buell's west front: tall bare shrubs over dark ground (278, 286, drone1 158)
    for (vec2 q : {vec2{46.6f, -42.0f}, vec2{47.9f, -39.8f}, vec2{49.6f, -41.4f}, vec2{50.2f, -37.4f}, vec2{52.0f, -35.0f}, vec2{50.6f, -32.6f}, vec2{53.0f, -31.6f}, vec2{51.6f, -28.8f}, vec2{53.4f, -36.6f}, vec2{48.6f, -35.4f}}) B.push_back({"shrub_twig", q.x, q.y, g.range(1.2f, 1.45f), {182, 126, 116}});
    // lawns of the two planes north of Low: loose yews at the edge towards the flags (390, 396)
    for (int k = 0; k < 4; k++) { both("shrub_dome", 27.5f + .15f * (k & 1), 44.2f + 1.05f * k, .62f + .08f * (k & 1), {216, 236, 184}); }
    // cover round the Curl
    for (int k = 0; k < 64; k++) { const float a = g.f() * 6.283f, r = std::sqrt(g.f()), x = 4.3f * r * std::cos(a), y = 1.75f * r * std::sin(a) + .30f * x; B.push_back({k % 3 ? "shrub_strap" : "shrub_low", -.6f + x, 52.9f + y, g.range(.34f, .5f), k % 3 ? Tint{150, 176, 150} : GREEN}); }
    // raised beds before Uris (370, 372, 390, 392): box balls at the ends, blue-green straps and low yew in front, tan and red twigs, olive shrubs behind
    { const Tint YEW{214, 232, 170}, OLIVE{250, 240, 170}, STRAP{140, 200, 176}, BURN{214, 40, 74}, PALE{216, 226, 190}, ROSE{190, 128, 120};
      for (auto& q : std::vector<Bush>{{"shrub_dome", 18.7f, 46.5f, .86f, {208, 236, 178}}, {"shrub_dome", 23.4f, 46.6f, .74f, {208, 236, 178}}, {"shrub_dome", 20.9f, 49.6f, .60f, {176, 196, 160}}, {"shrub_dome", 20.2f, 56.7f, .74f, {208, 232, 176}}, {"shrub_dome", 23.0f, 54.8f, .70f, {186, 208, 164}},
             {"shrub_twig", 19.0f, 48.2f, 1.0f, TAN}, {"shrub_twig", 19.7f, 47.6f, .92f, TAN}, {"shrub_twig", 19.2f, 49.6f, 1.05f, TAN}, {"shrub_twig", 20.7f, 47.0f, .70f, BURN}, {"shrub_twig", 20.8f, 46.8f, .66f, BURN}, {"shrub_twig", 22.5f, 52.2f, .72f, BURN}, {"shrub_loose", 22.8f, 48.5f, 1.35f, OLIVE}, {"shrub_loose", 23.4f, 49.9f, 1.25f, OLIVE}, {"shrub_twig", 22.4f, 49.0f, 1.25f, TAN}, {"shrub_twig", 23.2f, 51.4f, 1.15f, TAN}, {"shrub_twig", 19.4f, 52.6f, 1.1f, ROSE}, {"shrub_twig", 20.4f, 54.2f, 1.05f, TAN}, {"shrub_twig", 22.2f, 55.6f, 1.0f, ROSE}, {"shrub_loose", 19.4f, 54.6f, .9f, OLIVE}, {"shrub_low", 23.9f, 47.6f, .55f, PALE}}) B.push_back(q);
      for (auto& q : std::vector<Bush>{{"shrub_dome", -18.9f, 46.7f, .70f, {208, 236, 178}}, {"shrub_dome", -22.0f, 46.2f, .72f, {208, 236, 178}}, {"shrub_dome", -20.6f, 48.8f, .86f, {214, 206, 160}}, {"shrub_loose", -22.6f, 50.2f, 1.75f, {255, 246, 130}}, {"shrub_loose", -21.6f, 51.4f, 1.65f, {250, 236, 130}}, {"shrub_dome", -19.6f, 51.6f, 1.25f, {160, 186, 148}}, {"shrub_dome", -20.4f, 52.8f, 1.15f, {166, 190, 150}}, {"shrub_twig", -19.0f, 49.4f, .75f, BURN}, {"shrub_twig", -23.6f, 48.0f, .8f, BURN}, {"shrub_twig", -20.2f, 54.8f, 1.2f, TAN}, {"shrub_twig", -21.8f, 55.4f, 1.2f, TAN}, {"shrub_twig", -19.2f, 55.8f, 1.05f, RED}, {"shrub_loose", -22.8f, 53.6f, 1.2f, {204, 176, 120}}, {"shrub_twig", -23.4f, 52.0f, 1.15f, RED}, {"shrub_low", -21.0f, 45.7f, .6f, PALE}, {"shrub_twig", -21.8f, 48.0f, .9f, ROSE}, {"shrub_twig", -23.8f, 50.0f, 1.0f, ROSE}}) B.push_back(q);
      const float edge[17][2] = {{18.2f, 47.6f}, {19.4f, 45.9f}, {20.2f, 45.5f}, {21.2f, 45.5f}, {22.2f, 45.6f}, {23.9f, 48.6f}, {24.1f, 50.4f}, {24.1f, 52.4f}, {24.0f, 54.0f}, {23.7f, 55.8f}, {22.4f, 57.0f}, {21.2f, 57.2f}, {18.6f, 56.2f}, {18.3f, 54.6f}, {18.8f, 51.6f}, {18.6f, 50.4f}, {21.6f, 46.3f}};
      for (int s = 0; s < 2; s++) for (int k = 0; k < 17; k++) { const float x = edge[k][0], y = edge[k][1]; const bool st = (k * 5 + s * 3) % 7 < 3; for (int j = 0; j < 3; j++) B.push_back({st ? "shrub_strap" : "shrub_low", (s ? -.6f - x : x) + g.range(-.4f, .4f), y + g.range(-.35f, .35f), st ? g.range(.42f, .55f) : g.range(.30f, .40f), st ? STRAP : YEW}); } }
    // dense tan and rust stems among them
    for (int s = 0; s < 2; s++) for (int k = 0; k < 22; k++) { const float y = g.range(47.6f, 56.2f), x = g.range(19.4f, 23.3f); B.push_back({"shrub_twig", s ? -.6f - x : x, y, g.range(.8f, 1.1f), k % 3 ? Tint{236, 196, 150} : Tint{196, 124, 108}}); }
    // lawn before Philosophy: a dark red bush at its corner (drone2 316, 390)
    B.push_back({"shrub_dome", 88.1f, -47.2f, .95f, {200, 84, 88}});
    for (auto& b : B) { std::string n = b.n; if (n == "shrub_twig") n += g.f() < .5f ? "0" : "1"; if (w.proto(n) >= 0) w.put(n, {b.x, b.y, w.groundZ(b.x, b.y) - .02f}, g.f() * 6.283f, 0, 0, b.t, b.s * g.range(.92f, 1.08f), g.f()); }
}
}  // namespace
static Own reg({}, ironwork, 1), reg2({}, shrubs, 2);
