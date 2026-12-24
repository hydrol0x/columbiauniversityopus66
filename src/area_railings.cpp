// Railings that belong to the grounds rather than to one building: the chained posts round the lawns of College Walk (those of Low Plaza: area_lowplaza.cpp). Lines from the leaf-off
// aerial, spacing and heights from seconds 100, 108, 120, 162, 1254 and 1266 of the walking tour. The kit is in railkit.h.
#include "campus.h"
#include "railkit.h"
#include <functional>
namespace rk { void meshFence2(World& w, const std::vector<vec2>& p, float h, float pitch, float lift, float hi); }
namespace {
// the black steel ramp that lies over the steps of the library's side door: a landing on legs, then a turn north and down along the walk (1602, 1684 to 1692)
void sideDoorRamp(World& w) {
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); const size_t v0 = m.v.size(); const Tint BK{32, 32, 34}, DK{66, 70, 78}; const float zd = 41.112f, zp = 40.90f, xa = 40.35f, x0 = 43.95f, xb = 44.70f, x1 = 45.72f, y0 = -225.66f, ym = -224.70f, y1 = -223.90f, yb = -217.0f; auto G = [&](float x, float y) { return w.groundZ(x, y); }; const float zb = G(45.2f, yb) + .016f;
    const std::vector<vec3> A{{xa, y0, zd}, {x0, y0, zp}, {x1, y0, zp}, {x1, y1, zp}, {x1, yb, zb}}, B{{xa, ym, zd}, {x0, ym, zp}, {x0, y1, zp}, {xb, y1, zp}, {xb, yb, zb}};
    auto deck = [&](vec3 a, vec3 b, vec3 c, vec3 d) { m.tint = DK; m.quad(a, b, c, d, M_PAINT); m.tint = BK; const vec3 t{0, 0, -.045f}; m.quad(d + t, c + t, b + t, a + t, M_SASH); for (vec3 q : {a, b, c, a, c, d}) w.colTri.push_back(q); };
    deck({xa, y0, zd}, {x0, y0, zp}, {x0, ym, zp}, {xa, ym, zd}); deck({x0, y0, zp}, {x1, y0, zp}, {x1, y1, zp}, {x0, y1, zp}); deck({xb, y1, zp}, {x1, y1, zp}, {x1, yb, zb}, {xb, yb, zb}); deck({xa - .42f, y0, 41.106f}, {xa, y0, zd}, {xa, ym, zd}, {xa - .42f, ym, 41.106f}); deck({xb, yb, zb}, {x1, yb, zb}, {x1, yb + .34f, G(45.2f, yb + .34f) + .006f}, {xb, yb + .34f, G(45.2f, yb + .34f) + .006f});
    auto zy = [&](float d) { return zb + .004f + d * (zp - zb) / (y1 - yb); }; m.tint = {176, 150, 72}; m.quad({xb + .06f, yb - .19f, zy(-.19f)}, {x1 - .06f, yb - .19f, zy(-.19f)}, {x1 - .06f, yb - .13f, zy(-.13f)}, {xb + .06f, yb - .13f, zy(-.13f)}, M_PAINT); m.tint = BK;
    const rk::Sec ch = rk::bar(.045f, .105f, .004f, 1); auto side = [&](std::vector<vec3> p) { for (auto& q : p) q.z -= .020f; rk::sweep(m, p, ch, M_SASH); }; side(A); side({B[0], B[1]}); side({B[2], B[3], B[4]}); side({{x0, y0, zp}, {x0, y1, zp}}); side({{x0, y1, zp}, {x1, y1, zp}});
    rk::Rail r = rk::pipe(BK, .0215f, M_SASH); r.post = rk::tube(.0215f, 12); r.h = .97f; r.mids = {.53f}; r.mid = rk::tube(.0205f, 12); r.pitch = 1.32f; r.foot = 0; r.bend = .03f; r.e0 = rk::FLUSH; r.e1 = rk::LOOP; r.loop = .11f; r.drop = .44f; r.ext = .02f; rk::rail(w, A, r); rk::rail(w, B, r);
    m.tint = BK; auto leg = [&](float x, float y, float z) { const float g = G(x, y); m.cyl({x, y, g}, {x, y, z}, .0215f, .0215f, 12, M_SASH); m.box({x - .055f, y - .055f, g}, {x + .055f, y + .055f, g + .008f}, M_SASH, 16); m.cyl({x, y, g + .30f}, {x, y, g + .36f}, .027f, .027f, 12, M_SASH); }; auto rod = [&](vec3 a, vec3 b) { m.cyl(a, b, .0165f, .0165f, 10, M_SASH); };
    for (vec2 q : {vec2{x0, y0}, vec2{x0, y1}, vec2{x1, y0}, vec2{x1, y1}}) leg(q.x, q.y, zp - .06f);
    for (float y : {y0 - .045f, ym + .045f}) { const float x = 42.05f, zt = mixf(zd, zp, (x - xa) / (x0 - xa)), b = 40.42f; for (int s = -1; s <= 1; s += 2) { rk::sweep(m, rk::fillet({{x + s * .035f, y, zt + .50f}, {x + s * .20f, y, zt - .12f}, {x + s * .31f, y, b}, {x + s * .31f, y, 40.12f}}, .10f, 4), rk::tube(.0165f, 10), M_SASH); } rod({x - .31f, y, b}, {x + .31f, y, b}); }      // trestles astride the steps
    for (float s : {-.31f, .31f}) rod({42.05f + s, y0 - .045f, 40.42f}, {42.05f + s, ym + .045f, 40.42f});
    for (float y : {-220.75f, -220.10f}) { const float z = mixf(zp, zb, (y - y1) / (yb - y1)) - .06f; for (float x : {xb, x1}) { const float g = G(x, y); rod({x, y, g + .015f}, {x, y, z}); } rod({xb, y, G(xb, y) + .09f}, {x1, y, G(x1, y) + .09f}); } for (float x : {xb, x1}) rod({x, -220.75f, G(x, -220.75f) + .09f}, {x, -220.10f, G(x, -220.10f) + .09f});
    m.tint = {}; rk::quiet(m, v0);
}
// a leaf of the lawns' little gates: a frame of tube filled with wire, a cross bar at the head of the wire and one low down
void lawnLeaf(World& w, vec2 a, vec2 c) {
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = {255, 255, 255}; const size_t v0 = m.v.size(); const vec2 d = normalize(c - a); const vec2 p = a + d * .07f; const float za = w.groundZ(a.x, a.y), L = length(c - p); auto P = [&](float u, float z) { return vec3{p.x + d.x * u, p.y + d.y * u, za + z}; };
    rk::sweep(m, rk::fillet({P(0, .09f), P(0, 1.14f), P(L, 1.14f), P(L, .09f)}, .035f, 3), rk::tube(.021f, 8), M_IRON); for (float z : {.10f, .24f, 1.0f}) rk::sweep(m, {P(0, z), P(L, z)}, rk::tube(.015f, 7), M_IRON, 0); for (float z : {.30f, .95f}) m.box({a.x - .05f, a.y - .05f, za + z}, {a.x + .05f, a.y + .05f, za + z + .035f}, M_IRON);
    m.box({c.x - .022f, c.y - .022f, za + .66f}, {c.x + .022f, c.y + .022f, za + .74f}, M_IRON); const float H = .98f - .11f, z0 = .11f; for (int s = 0; s < 2; s++) for (float x = -H; x < L; x += .0707f) { float x0 = std::max(x, 0.f), x1 = std::min(x + H, L); if (x1 - x0 < .01f) continue; auto Q = [&](float u) { return P(s ? L - u : u, z0 + u - x); }; m.tube({Q(x0), Q(x1)}, .0018f, 3, M_IRON); }
    rk::quiet(m, v0); m.tint = {}; rk::strip(w, {{a.x, a.y, za}, {c.x, c.y, za}}, 1.1f);
}
// the post at the gap in the hedge before Hamilton, with its drop bolt on the lawn's side and a hand of wire over to the hedge (owner's film, 472)
void lawnPost(World& w) {
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = {255, 255, 255}; const size_t v0 = m.v.size(); const float x = 40.31f, y = -136.33f, z = w.groundZ(x, y); m.lathe({{.038f, -.1f}, {.038f, 1.06f}, {.041f, 1.063f}, {.041f, 1.075f}, {.034f, 1.098f}, {.018f, 1.112f}, {0, 1.116f}}, 14, {x, y, z}, M_IRON);
    m.cyl({x, y, z + .74f}, {x, y, z + .78f}, .046f, .046f, 12, M_IRON); m.box({x - .125f, y - .012f, z + .745f}, {x - .03f, y + .012f, z + .775f}, M_IRON); m.tint = {168, 168, 166}; m.cyl({x - .115f, y, z + .60f}, {x - .115f, y, z + .80f}, .0075f, .0075f, 8, M_ALU); m.box({x - .135f, y - .010f, z + .79f}, {x - .085f, y + .010f, z + .806f}, M_ALU); m.tint = {60, 60, 60}; m.box({x - .131f, y - .014f, z + .575f}, {x - .099f, y + .014f, z + .625f}, M_IRON); m.tint = {255, 255, 255};
    rk::sweep(m, {{x, y, z + 1.0f}, {x, y - .75f, z + 1.0f}}, rk::tube(.017f, 8), M_IRON, 0); const float L = .75f, H = .92f; for (int s = 0; s < 2; s++) for (float u = -H; u < L; u += .0707f) { const float a = std::max(u, 0.f), c = std::min(u + H, L); if (c - a < .01f) continue; auto Q = [&](float v) { return vec3{x + s * .003f, y - (s ? L - v : v), z + .06f + v - u}; }; m.tube({Q(a), Q(c)}, .0018f, 3, M_IRON); }
    rk::quiet(m, v0); m.tint = {}; rk::strip(w, {{x, y, z}, {x, y - .75f, z}}, 1.1f);
}
void lawns(World& w) {
    sideDoorRamp(w);
    for (int s = 0; s < 2; s++) { auto X = [&](float x) { return s ? -1 - x : x; }; rk::meshFence(w, {{X(24.4f), -202.72f}, {X(42.72f), -202.72f}, {X(42.72f), -196.f}}, 1.12f, 2.55f); rk::meshFence(w, {{X(13.45f), -194.0f}, {X(13.45f), -186.8f}}, 1.12f, 2.5f); }      // behind the bins by the apron (1780, 1788), and black chain-link inside the hedges by the library's ramps (1692, 1704, 1716, 1812; October film 1802)
    // black chain-link under two rails inside the hedges along the middle walks, open at the two gaps; at the northern ones a narrow leaf stands folded back into the lawn (owner's film, 46, 1858 and 1874)
    for (int s = 0; s < 2; s++) { const float x = s ? -10.56f : 10.13f, e = s ? -1.f : 1.f; rk::meshFence2(w, {{x, -133.55f}, {x, -159.35f}}, 1.02f, 2.4f, 0, 1.16f); rk::meshFence2(w, {{x, -161.35f}, {x, -191.0f}}, 1.02f, 2.4f, 0, 1.16f); lawnLeaf(w, {x, -133.55f}, {x + e * .56f, -133.86f}); }
    lawnPost(w);
    // College Walk: four lawns by the plaza and the four long tree beds
    for (float y : {-101.14f, -114.64f}) for (auto e : {vec2{-41.94f, -5.66f}, vec2{4.66f, 40.84f}, vec2{-112.64f, -49.36f}, vec2{47.76f, 112.64f}}) rk::chainLoop(w, {{e.x, y}, {e.y, y}, {e.y, y + 6.28f}, {e.x, y + 6.28f}}, true, 1.86f);      // just inside the kerbs of gate.cpp
}
// ---- garden gates before Butler's east door (1602, 1686): square openwork piers under a caged finial, leaves whose head sweeps up to the middle ----
int put3(World& w, const char* name, float d0, float d1, float d2, float rad, const std::function<void(MeshBuilder&, int)>& f) { Proto P; P.name = name; P.nlod = 3; P.dist[0] = d0; P.dist[1] = d1; P.dist[2] = d2; P.radius = rad; for (int l = 0; l < 3; l++) { MeshBuilder m; f(m, l); rk::quiet(m, 0); P.lod[l].v = std::move(m.v); P.lod[l].i = std::move(m.i); } return w.addProto(std::move(P)); }
const Tint IRON{33, 34, 37};
void finial(MeshBuilder& m, vec3 c, float s, int seg) { m.lathe({{.016f, 0}, {.030f, .02f}, {.030f, .04f}, {.014f, .055f}, {.013f, .075f}, {.024f, .09f}, {.013f, .105f}, {.018f, .13f}, {.026f, .155f}, {.020f, .20f}, {.010f, .25f}, {0, .29f}}, seg, c, M_SASH); (void)s; }
void gardenGate(World& w) {
    const float H = 2.08f, A = .22f;
    const int pier = put3(w, "rl_gatepier", 12, 40, 260, 1.6f, [&](MeshBuilder& m, int l) {
        m.tint = IRON; const int per = l ? 0 : 1; const rk::Sec st = rk::bar(.036f, .036f, .004f, per), th = rk::bar(.012f, .026f, .003f, per); for (int i = 0; i < 4; i++) { const float a = i & 1 ? A : -A, b = i & 2 ? A : -A; rk::sweep(m, {{a, b, 0}, {a, b, H}}, st, M_SASH, 0); if (l < 2) finial(m, {a, b, H + .055f}, 1, l ? 5 : 8); }
        for (float q : {.03f, .14f, 1.34f, H - .02f}) { const float e = A + .022f; std::vector<vec3> r{{-e, 0, q}}; m.box({-e, -e, q}, {e, -e + .036f, q + .036f}, M_SASH); m.box({-e, e - .036f, q}, {e, e, q + .036f}, M_SASH); m.box({-e, -e + .036f, q}, {-e + .036f, e - .036f, q + .036f}, M_SASH); m.box({e - .036f, -e + .036f, q}, {e, e - .036f, q + .036f}, M_SASH); (void)r; }
        m.sweep({{-A - .02f, -A - .02f}, {A + .02f, -A - .02f}, {A + .02f, A + .02f}, {-A - .02f, A + .02f}}, true, {{0, 0}, {.012f, .008f}, {.020f, .022f}, {.040f, .034f}, {.040f, .050f}, {-.16f, .058f}}, H, M_SASH);
        // sides: two interlaced wavy straps that make a chain of pointed ovals, a rosette where they cross
        const int N = l == 0 ? 56 : l == 1 ? 28 : 14; for (int f = 0; f < 4; f++) { m.frame({0, 0, 0}, f * PI / 2); for (int e = -1; e <= 1; e += 2) { std::vector<vec3> q; for (int k = 0; k <= N; k++) { const float t = float(k) / N; q.push_back({e * .148f * std::sin(t * 7 * PI), -A - e * .006f, mixf(.17f, 1.34f, t)}); } rk::sweep(m, q, th, M_SASH, 0); q.clear(); for (int k = 0; k <= N / 2; k++) { const float t = float(k) / (N / 2); q.push_back({e * .148f * std::sin(t * 3 * PI), -A - e * .006f, mixf(1.376f, H - .16f, t)}); } rk::sweep(m, q, th, M_SASH, 0); }
            if (l < 2) { for (int k = 1; k < 7; k++) m.sphere({0, -A, mixf(.17f, 1.34f, k / 7.f)}, {.022f, .020f, .022f}, l ? 5 : 8, M_SASH); for (int k = 1; k < 3; k++) m.sphere({0, -A, mixf(1.376f, H - .16f, k / 3.f)}, {.022f, .020f, .022f}, l ? 5 : 8, M_SASH); for (int k = 0; k < 7; k++) rk::sweep(m, {{0, -A, mixf(.17f, 1.34f, (k + .18f) / 7)}, {0, -A, mixf(.17f, 1.34f, (k + .82f) / 7)}}, rk::tube(.008f, 5), M_SASH, 0); }
            for (int k = 0; k < 5; k++) { std::vector<vec3> c; for (int q = 0; q <= (l ? 6 : 12); q++) { const float t = 2 * PI * q / (l ? 6 : 12); c.push_back({-.164f + .082f * k + .029f * std::cos(t), -A, H - .09f + .029f * std::sin(t) * 1.6f}); } if (l < 2) rk::sweep(m, c, rk::bar(.009f, .018f, .002f, 0), M_SASH, 0); } }
        m.frame({0, 0, 0}); for (int k = 0; k < 8; k++) { std::vector<vec3> c; const float t = k * PI / 4; for (int q = 0; q <= (l ? 5 : 10); q++) { const float u = q / (l ? 5.f : 10.f), r = .150f * std::pow(std::max(0.f, 1 - std::pow(u, 2.4f)), .5f) + .020f; c.push_back({r * std::cos(t), r * std::sin(t), H + .055f + .30f * u}); } rk::sweep(m, c, rk::bar(.016f, .012f, .003f, 0), M_SASH, 0); }
        m.lathe({{.030f, .33f}, {.046f, .355f}, {.030f, .375f}, {.022f, .41f}, {.040f, .44f}, {.060f, .47f}, {.040f, .485f}, {.030f, .50f}, {.050f, .54f}, {.062f, .59f}, {.052f, .65f}, {.026f, .72f}, {0, .775f}}, l == 0 ? 14 : 7, {0, 0, H}, M_SASH); });
    // the leaf stands on its hinge at u = 0 and is 1.50 m wide; its head rises in a curve from the lock rail to the free stile (1602)
    const float W = 1.50f, ZL = 1.68f, R = .60f; auto head = [=](float u) { return ZL + R * std::pow(clampf(u / W, 0, 1), .66f); };
    const int leaf = put3(w, "rl_gateleaf", 12, 40, 260, 2, [&](MeshBuilder& m, int l) {
        m.tint = IRON; const int per = l ? 0 : 1; const rk::Sec st = rk::bar(.036f, .036f, .004f, per), br = l == 2 ? rk::bar(.022f, .022f, 0, 0) : rk::bar(.019f, .019f, .003f, per), fr = rk::bar(.034f, .040f, .004f, per); rk::sweep(m, {{0, 0, .04f}, {0, 0, ZL + .02f}}, st, M_SASH); rk::sweep(m, {{W, 0, .04f}, {W, 0, ZL + R + .02f}}, st, M_SASH);
        std::vector<vec3> h; for (int k = 0; k <= (l ? 8 : 18); k++) { const float u = W * std::pow(k / (l ? 8.f : 18.f), 1.5f); h.push_back({u, 0, head(u)}); } rk::sweep(m, h, fr, M_SASH, 0); for (float z : {.10f, ZL}) rk::sweep(m, {{0, 0, z}, {W, 0, z}}, fr, M_SASH, 0);
        const int n = 8; for (int k = 1; k < n; k++) { const float u = W * k / n; rk::sweep(m, {{u, 0, .10f}, {u, 0, head(u)}}, br, M_SASH, 0); if (l < 2) finial(m, {u, 0, head(u) + .012f}, 1, l ? 5 : 8); if (l < 2) m.sphere({u, 0, ZL + .055f}, {.019f, .019f, .024f}, l ? 4 : 6, M_SASH); } if (l < 2) for (int k = 0; k < n; k++) { std::vector<vec3> c; const float r = W / n / 2; for (int q = 0; q <= (l ? 4 : 8); q++) { const float t = PI * q / (l ? 4 : 8); c.push_back({W * (k + .5f) / n - r * std::cos(t), 0, ZL - .10f + .085f * std::sin(t)}); } rk::sweep(m, c, rk::bar(.014f, .012f, .002f, 0), M_SASH, 0); }      // little arches under the lock rail
       
        for (float u : {0.f, W}) if (l < 2) { finial(m, {u, 0, u > 0 ? ZL + R + .02f : ZL + .05f}, 1, l ? 6 : 10); } m.box({W - .22f, -.045f, ZL - .30f}, {W - .02f, .045f, ZL - .13f}, M_SASH); for (float z : {.25f, 1.05f}) m.cyl({-.03f, 0, z}, {-.03f, 0, z + .10f}, .018f, .018f, 7, M_SASH); });
for (int s = -1; s <= 1; s += 2) {      // on granite blocks .10 high; the leaves are folded back eastwards along the walk, .25 above it (1590, 1602, 1682, 1684)
        const float x = 48.98f, y = -225.70f + s * 1.79f, z = w.groundZ(x, y), h = z + .10f; MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = {206, 196, 184}; m.box({x - .37f, y - .37f, z - .2f}, {x + .37f, y + .37f, h}, M_GRANITE, 16); m.box({x + .374f, y - s * .20f - .16f, z - .2f}, {x + 1.95f, y - s * .20f + .16f, z + .10f}, M_GRANITE, 16); m.tint = {}; w.put(pier, {x, y, h}); const vec3 o{x + A + .06f, y - s * .20f, h}; const float a = -s * .11f; w.put(leaf, o, a);
        rk::strip(w, {{x - A, y - s * A, z}, {o.x + W, o.y + W * a, z}}, 1.9f); rk::strip(w, {{x - A, y - A, z}, {x - A, y + A, z}}, 1.9f); }
}
void build(World& w) { lawns(w); gardenGate(w); }
}  // namespace
static Own reg({}, build, 1);
