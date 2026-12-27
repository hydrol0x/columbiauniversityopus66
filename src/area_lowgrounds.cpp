// Ground round Low Library that the cooked layout cannot express: the flagged slope to the basement door on the north-east diagonal with its stone cheeks,
// iron gully grates and slot drains in the brick, pale service covers before Kent, and the winter shrubs of the beds by the great steps and the curved seats.
// Plan and levels: 2017 lidar; what is there and how it looks: the walking tour (278, 286, 312, 346 to 350, 394 to 404, 1212 to 1230).
#include "campus.h"
#include "railkit.h"
#include "print.h"
#include "lettering.h"
namespace {
const float SHEET = .70710678f;      // the herringbone sheet lies at 45 degrees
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
    MeshBuilder& m = w.st; m.frame({x, y, w.groundZ(x, y)}); const float h = s / 2, k = s * .39f; m.tint = GAP; m.quad({-h, -k, .003f}, {h, -k, .003f}, {h, k, .003f}, {-h, k, .003f}, M_DARK); m.tint = {140, 146, 145}; const float e = .012f; m.quad({-h + e, -k + e, .007f}, {h - e, -k + e, .007f}, {h - e, k - e, .007f}, {-h + e, k - e, .007f}, M_CONCRETE); m.frame({0, 0, 0}); m.tint = {};
}
// a border of the paving's own bricks round a cover: s stretchers along its sides, S soldiers standing to it; hx, hy half the opening
void bricksRound(World& w, vec2 c, float hx, float hy, const char* rows, uint64_t seed) {
    MeshBuilder& m = w.st; const float BW = .0590f, BL = .2065f; Rng g(seed); m.frame({0, 0, 0}); m.tint = {52, 44, 42};      // the sand in the joints below
    float all = 0; for (const char* r = rows; *r; r++) all += *r == 'S' ? BL : BW; auto Z = [&](float x, float y, float up) { return vec3{x, y, w.groundZ(x, y) + up}; }; auto bed = [&](float x0, float y0, float x1, float y1) { m.quad(Z(x0, y0, .0022f), Z(x1, y0, .0022f), Z(x1, y1, .0022f), Z(x0, y1, .0022f), M_CONCRETE); };
    bed(c.x - hx - all, c.y - hy - all, c.x + hx + all, c.y - hy); bed(c.x - hx - all, c.y + hy, c.x + hx + all, c.y + hy + all); bed(c.x - hx - all, c.y - hy, c.x - hx, c.y + hy); bed(c.x + hx, c.y - hy, c.x + hx + all, c.y + hy);
    auto one = [&](vec2 o, vec2 d, float l, float h, bool along) {      // one brick: its picture is one whole brick of the herringbone sheet (area_edging.cpp)
        const vec2 s{-d.y, d.x}; const int i = g.i(14), j = g.i(4); const bool f = g.f() < .5f, q = g.f() < .5f; const float up = .0034f + .0016f * g.f(); m.tint = {}; auto uv = [&](float a, float b) { float u = along ? a : b, v = along ? b : 1 - a; if (f) u = 1 - u; if (q) v = 1 - v; const float A = i * BW + j * BL + clampf(u, .001f, .999f) * BL, B = -i * BW + j * BL + clampf(v, .004f, .996f) * BW; return vec2{(A - B) * SHEET, (A + B) * SHEET}; };
        uint32_t id[4]; for (int k = 0; k < 4; k++) { const float a = k == 1 || k == 2, b = k > 1; const vec2 p = o + d * (.0012f + a * (l - .0024f)) + s * (.0012f + b * (h - .0024f)), t = uv(a, b); id[k] = m.vert(Z(p.x, p.y, up), {0, 0, 1}, t.x, t.y, M_HERRINGBONE); m.v[id[k]].ex[1] = 1; } m.i.insert(m.i.end(), {id[0], id[1], id[2], id[0], id[2], id[3]}); };
    float v = 0; for (const char* r = rows; *r; r++) { const bool so = *r == 'S'; const float h = so ? BL : BW, X = hx + v, Y = hy + v; for (int e = 0; e < 4; e++) {      // two long rows run through, the two others fit between them
            const bool wide = e < 2; const float L = wide ? 2 * (X + h) : 2 * Y; const vec2 d = e == 0 ? vec2{-1, 0} : e == 1 ? vec2{1, 0} : e == 2 ? vec2{0, 1} : vec2{0, -1}, o = c + (e == 0 ? vec2{X + h, -Y} : e == 1 ? vec2{-X - h, Y} : e == 2 ? vec2{-X, -Y} : vec2{X, Y});
            const int n = std::max(1, int(L / (so ? BW : BL) + .5f)); const float step = L / n; for (int k = 0; k < n; k++) one(o + d * (step * k), d, step, h, !so); } v += h; }
    m.tint = {};
}
// gully under a pressed steel sheet with round holes, galvanised, in a raised frame of the same steel, a row of bricks round it (film of September 2026, 688 and 692)
void sieve(World& w, float x, float y) {
    const float hx = .235f, hy = .285f; if (w.proto("gully_sieve") < 0) signProto(w, "gully_sieve", {7, 16, 90}, [=](MeshBuilder& b, int l) {
        const Tint Z{146, 156, 158}, D{104, 111, 113}; b.tint = {20, 20, 21}; b.quad({-hx - .012f, -hy - .012f, .003f}, {hx + .012f, -hy - .012f, .003f}, {hx + .012f, hy + .012f, .003f}, {-hx - .012f, hy + .012f, .003f}, M_DARK);
        const float f = .024f; b.tint = Z; b.box({-hx, -hy, -.02f}, {hx, -hy + f, .0085f}, M_SASH, 16); b.box({-hx, hy - f, -.02f}, {hx, hy, .0085f}, M_SASH, 16); b.box({-hx, -hy + f, -.02f}, {-hx + f, hy - f, .0085f}, M_SASH, 16); b.box({hx - f, -hy + f, -.02f}, {hx, hy - f, .0085f}, M_SASH, 16);
        const float sx = hx - f - .004f, sy = hy - f - .004f; b.tint = l ? D : Z; b.quad({-sx, -sy, .0062f}, {sx, -sy, .0062f}, {sx, sy, .0062f}, {-sx, sy, .0062f}, M_SASH); if (l == 2) return;
        b.tint = {14, 14, 15}; const int nx = 15, ny = 18, s = l ? 4 : 8; for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) { const float u = sx * (-.93f + 1.86f * i / (nx - 1)), v = sy * (-.94f + 1.88f * j / (ny - 1)); std::vector<vec3> p; for (int k = 0; k < s; k++) { const float a = 2 * PI * (k + .5f) / s; p.push_back({u + .0082f * std::cos(a), v + .0082f * std::sin(a), .0068f}); } b.poly(p, M_DARK); } b.tint = {}; });
    bricksRound(w, {x, y}, hx + .012f, hy + .012f, "s", uint64_t(x * 100)); w.put("gully_sieve", {x, y, w.groundZ(x, y) + .002f}, 0);
}
// flat cover of galvanised sheet over a shaft, worn blank where feet go, in three courses of brick (692)
void sheet(World& w, float x, float y, float hx, float hy) {
    MeshBuilder& m = w.st; bricksRound(w, {x, y}, hx + .010f, hy + .010f, "sSs", uint64_t(x * 100) + 7); auto P = [&](float a, float b, float up) { return vec3{x + a, y + b, w.groundZ(x + a, y + b) + up}; }; auto q = [&](float a, float b, float up, Mat k) { m.quad(P(-a, -b, up), P(a, -b, up), P(a, b, up), P(-a, b, up), k); };
    m.tint = GAP; q(hx + .010f, hy + .010f, .003f, M_DARK); m.tint = {112, 119, 120}; q(hx, hy, .0055f, M_SASH); m.tint = {150, 158, 159}; q(hx - .004f, hy - .004f, .0068f, M_SASH); m.tint = {92, 98, 99}; for (vec2 s : {vec2{-1, -1}, vec2{1, -1}, vec2{1, 1}, vec2{-1, 1}}) { std::vector<vec3> c; for (int k = 0; k < 10; k++) c.push_back(P(s.x * (hx - .06f) + .011f * std::cos(PI * k / 5), s.y * (hy - .06f) + .011f * std::sin(PI * k / 5), .0074f)); m.poly(c, M_SASH); } m.tint = {};
}
void stands(World& w);
void ironwork(World& w) {
    slope(w);
    for (auto& g : std::vector<vec3>{{-22.9f, 39.0f, 0}, {-23.4f, 42.6f, 0}, {-39.6f, 38.6f, 90}, {-42.9f, 38.1f, 90}, {42.85f, 4.1f, 90}, {42.8f, -13.3f, 90}, {42.8f, 16.6f, 90}, {42.8f, 11.3f, 90}, {42.8f, -18.0f, 90}, {22.3f, -47.4f, 0}, {22.5f, 39.2f, 0}}) grate(w, g.x, g.y, g.z);
    slot(w, {-26.0f, 35.6f}, {-24.2f, 35.6f}, .22f); slot(w, {-39.2f, 38.3f}, {-38.7f, 38.3f}); slot(w, {38.6f, -26.9f}, {38.6f, -24.2f}); slot(w, {-28.0f, -127.31f}, {-36.7f, -127.31f}, .14f);      /* the last along the kerb south of the steps (owner's film, 86) */
    for (vec2 q : {vec2{63.5f, -62.95f}, vec2{70.3f, -63.4f}, vec2{75.3f, -63.5f}, vec2{96.5f, -63.45f}}) sieve(w, q.x, q.y);      // read off the film's ground unrolled into a plan, against the bands of granite (sept 678 to 710)
    for (vec2 q : {vec2{103.7f, -65.2f}, vec2{109.0f, -65.2f}}) sheet(w, q.x, q.y, .30f, .24f); cover(w, 52.6f, -72.7f);
}
// kind, x, y, scale; colours of late December
struct Bush { const char* n; float x, y, s; Tint t; };
void shrubs(World& w) {
    const Tint RED{206, 142, 118}, TAN{226, 196, 150}, GREEN{176, 188, 150}, LIME{206, 224, 140}; Rng g(2711);
    std::vector<Bush> B; auto both = [&](const char* n, float x, float y, float s, Tint t) { B.push_back({n, x, y, s, t}); B.push_back({n, -.3f - x, y, s, t}); };
    // beside the great steps: a tight row of clipped box behind the high kerb, back round the recess with the bench and on round the corner, one tall ball behind the bench (September 2026, 626 to 632 and 1716 to
    // 1722; the leaves behind them: flora_lawns.cpp). The twigs and azaleas that stood here before (274 to 278) are only counted, not set, so that every other bush keeps its place; a ring of low green round the hornbeam
    { Rng q(632); const Tint BX{206, 220, 172}; auto ball = [&](float x, float y, float r, float h) { for (int e = 0; e < 2; e++) plant(w, "box", e ? -.3f - x : x, y + q.range(-.025f, .025f), r * q.range(.97f, 1.05f), h * q.range(.95f, 1.06f), BX); };
      auto row = [&](float x0, float y0, float x1, float y1, int n) { for (int k = 0; k < n; k++) { const float t = float(k) / float(n - 1); ball(mixf(x0, x1, t), mixf(y0, y1, t), .33f, .60f); } };
      row(15.62f, -42.70f, 17.38f, -42.70f, 4); row(21.32f, -42.70f, 23.18f, -42.70f, 4); row(17.38f, -42.08f, 17.38f, -41.48f, 2); row(21.32f, -42.08f, 21.32f, -41.48f, 2); row(17.98f, -41.12f, 20.74f, -41.12f, 5); row(23.18f, -42.08f, 23.18f, -40.10f, 4); ball(19.7f, -40.35f, .46f, .92f); }
    auto gone = [](float x, float y) { const float a = x < 0 ? -.3f - x : x; return y < -38.5f && y > -43.5f && a > 15 && a < 24; };
    for (float x : {22.6f, 23.2f}) both("shrub_twig", x, -41.6f, 1.0f, RED); for (int k = 0; k < 14; k++) both("shrub_twig", 15.5f + .5f * (k % 7) + g.range(-.12f, .12f), k < 7 ? -41.7f : -40.8f, g.range(.95f, 1.15f), {220, 146, 116});
    for (vec2 q : {vec2{19.6f, -41.2f}, vec2{20.5f, -40.6f}, vec2{21.2f, -41.3f}, vec2{19.2f, -39.8f}, vec2{20.6f, -39.3f}}) both("shrub_low", q.x, q.y, 1.0f, GREEN);
    for (int k = 0; k < 9; k++) { const float a = k * .698f; both("shrub_low", 19.4f + 1.9f * std::cos(a), -35.6f + 1.9f * std::sin(a), .8f, GREEN); }
    for (vec2 q : {vec2{20.4f, -26.0f}, vec2{19.6f, -24.4f}, vec2{21.4f, -26.8f}}) both("shrub_dome", q.x, q.y, .95f, GREEN);
    // behind the eastern seat (312 to 318): rust grasses to the south, a yellow-green shrub in the middle, heather at the ends
    auto east = [&](const char* n, float x, float y, float s, Tint t) { B.push_back({n, x, y, s, t}); };
    for (vec2 q : {vec2{34.4f, -4.6f}, vec2{33.4f, -3.6f}, vec2{35.6f, -5.2f}, vec2{32.8f, -2.4f}, vec2{33.3f, 3.6f}, vec2{34.6f, 4.7f}}) east("shrub_twig", q.x, q.y, .95f, TAN);
    for (vec2 q : {vec2{32.9f, .2f}, vec2{33.0f, 1.8f}, vec2{32.8f, -1.1f}}) east("shrub_leafy", q.x, q.y, 1.05f, LIME);
    for (float y : {-5.1f, 5.1f}) { east("shrub_low", 37.2f, y, .7f, {176, 128, 140}); east("shrub_low", 36.3f, y, .75f, GREEN); }
    // behind and beside the western one, from north to south (summer film 650 to 658; places and heights also from the lidar): box mounds along the edge, dogwoods, hydrangeas in the middle, rhododendrons at both ends. All of it clear of the stone
    { struct Pl { const char* n; float x, y, r, h; Tint t; }; const Tint BX{236, 240, 214}, RH{244, 246, 186}, DW{186, 150, 96}, HY{236, 240, 210};
      for (auto& q : {Pl{"box", -37.95f, 3.95f, .50f, .52f, BX}, Pl{"box", -36.95f, 3.80f, .50f, .50f, BX}, Pl{"box", -36.05f, 3.35f, .46f, .55f, BX}, Pl{"rhodo", -36.5f, 5.2f, .80f, 1.15f, RH}, Pl{"rhodo", -35.0f, 5.1f, .85f, 1.3f, RH}, Pl{"hydrangea", -35.05f, 3.35f, .60f, .85f, HY},
          Pl{"dogwood", -34.2f, 2.65f, .72f, 1.42f, DW}, Pl{"dogwood", -33.95f, 1.35f, .72f, 1.38f, DW}, Pl{"hydrangea", -34.15f, .10f, .72f, 1.22f, HY}, Pl{"hydrangea", -34.05f, -1.05f, .66f, 1.12f, HY}, Pl{"dogwood", -34.35f, -2.35f, .85f, 1.72f, DW}, Pl{"hydrangea", -32.95f, .55f, .70f, 1.3f, HY},
          Pl{"box", -36.05f, -2.95f, .48f, .60f, BX}, Pl{"box", -36.95f, -3.50f, .58f, .66f, BX}, Pl{"box", -37.90f, -3.75f, .60f, .70f, BX}, Pl{"rhodo", -34.95f, -4.35f, 1.05f, 1.7f, RH}, Pl{"rhodo", -36.55f, -5.05f, 1.0f, 1.45f, RH}, Pl{"rhodo", -33.5f, -4.0f, .75f, 1.2f, RH}, Pl{"euonymus", -37.95f, -4.75f, .42f, .52f, {}}}) plant(w, q.n, q.x, q.y, q.r, q.h, q.t); }
    // Low's north-west door (400): one round bare shrub beside the walk; the north-east slope (346 to 350): low planting on both sides
    B.push_back({"shrub_twig", -20.7f, 28.6f, 1.25f, RED}); B.push_back({"shrub_twig", -20.9f, 27.3f, 1.1f, RED}); for (vec2 q : {vec2{21.6f, 25.9f}, vec2{22.4f, 27.4f}, vec2{20.5f, 24.2f}, vec2{20.2f, 27.6f}, vec2{26.6f, 21.6f}, vec2{25.0f, 20.6f}, vec2{27.9f, 20.6f}}) B.push_back({g.f() < .5f ? "shrub_low" : "shrub_twig", q.x, q.y, g.range(.65f, .9f), GREEN});
    // thicket of grey-brown twigs behind the hedge of the west walk, tall in a row, low before it (feb21 344 to 348; rows and heights from the lidar)
    for (float y = -37.2f; y < -21.6f; y += .56f) for (float x : {-52.5f, -51.6f, -50.7f, -49.8f}) { const bool low = y < -35.2f; plant(w, g.f() < .72f ? "barberry" : "canes", x + g.range(-.22f, .22f), y + g.range(-.2f, .2f), g.range(.62f, .82f), low ? g.range(1.05f, 1.3f) : g.range(1.35f, 1.8f), {uint8_t(168 + g.i(30)), uint8_t(196 + g.i(30)), uint8_t(186 + g.i(24))}); }
    for (float y = -36.8f; y < -21.5f; y += .7f) for (float x : {-48.9f, -48.0f, -47.1f}) plant(w, g.f() < .6f ? "barberry" : "canes", x + g.range(-.2f, .2f), y + g.range(-.2f, .2f), g.range(.55f, .7f), g.range(.75f, 1.05f), {uint8_t(170 + g.i(24)), uint8_t(196 + g.i(24)), 190});
    // before Buell's west front: tall bare shrubs over dark ground (278, 286, drone1 158)
    for (vec2 q : {vec2{46.6f, -42.0f}, vec2{47.9f, -39.8f}, vec2{49.6f, -41.4f}, vec2{50.2f, -37.4f}, vec2{52.0f, -35.0f}, vec2{50.6f, -32.6f}, vec2{53.0f, -31.6f}, vec2{51.6f, -28.8f}, vec2{53.4f, -36.6f}, vec2{48.6f, -35.4f}}) B.push_back({"shrub_twig", q.x, q.y, g.range(1.2f, 1.45f), {182, 126, 116}});
    // lawns of the two planes north of Low: a low loose row of yews along the whole edge towards the flags (390, 396, 420)
    for (int k = 0; k < 24; k++) for (int e = -1; e <= 1; e += 2) for (int r = 0; r < (k < 3 || k > 20 ? 2 : 1); r++) plant(w, "yew", e * (27.93f - .80f * r + g.range(-.05f, .05f)), 43.95f + .675f * k + g.range(-.06f, .06f), g.range(.50f, .60f), g.range(.52f, .66f), {uint8_t(190 + g.i(20)), 208, 186});      // two deep at the corners, where the bed comes forward before and behind the benches (lidar)
    rk::hoops(w, {{-38.4f, 60.46f}, {-26.7f, 60.46f}}, .48f, .235f, 0);      // low hoops along the north side of the western lawn of the planes, which has no kerb (418, 424); the southern ones: area_uppercampus.cpp
    // lawn before Philosophy: a dark red bush at its corner (drone2 316, 390)
    for (auto& b : B) { std::string n = b.n; if (n == "shrub_twig") n += g.f() < .5f ? "0" : "1"; const bool out = gone(b.x, b.y); const size_t had = w.proto(n) >= 0 ? w.inst[size_t(w.proto(n))].size() : 0; if (w.proto(n) >= 0) w.put(n, {b.x, b.y, w.groundZ(b.x, b.y) - .02f}, g.f() * 6.283f, 0, 0, b.t, b.s * g.range(.92f, 1.08f), g.f()); if (out && w.proto(n) >= 0) w.inst[size_t(w.proto(n))].resize(had); }
}
}  // namespace
static Own reg({}, ironwork, 1), reg2({}, shrubs, 2);
