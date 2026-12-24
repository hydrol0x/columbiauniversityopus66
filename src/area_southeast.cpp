// The south-east quadrangle: the court between Hamilton, Hartley, Wallach and John Jay with the round Van Amringe memorial, the forecourt between Butler and
// John Jay, and the walk down to 114th Street. Levels, paving, hedges, lamps and trees are authored in tools/campus_layout.py; this file has the stonework,
// the edgings, the furniture and the planting. Read off seconds 1336 to 1640 of the walk, the 2017 lidar and the leaf-off aerial.
#include "campus.h"
#include "railkit.h"
#include <functional>
#include <array>
#include "halls_kit.h"
void amringe(World& w);      // the round memorial in the middle, area_amringe.cpp
#include "lettering.h"
Tint stoneTint(vec3 albedo); void paleStone(MeshBuilder& b, size_t v0, float top);      // stonework.cpp
namespace {
const Tint PS{232, 226, 214}, PSD{206, 200, 188}, BLK{28, 29, 31}, VG{150, 196, 176};
const vec2 MEM{85.95f, -191.02f};
void solid(World& w, vec2 a, vec2 b, float z0, float z1) { vec3 A{a.x, a.y, z0}, B{b.x, b.y, z0}, U{0, 0, z1 - z0}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q); }
void solidBox(World& w, float x0, float y0, float x1, float y1, float z0, float z1) { solid(w, {x0, y0}, {x1, y0}, z0, z1); solid(w, {x1, y0}, {x1, y1}, z0, z1); solid(w, {x1, y1}, {x0, y1}, z0, z1); solid(w, {x0, y1}, {x0, y0}, z0, z1); }
void bx(World& w, float x0, float y0, float z0, float x1, float y1, float z1, Mat m, Tint t, int skip = 0) { boxW(w, {std::min(x0, x1), std::min(y0, y1), z0}, {std::max(x0, x1), std::max(y0, y1), z1}, m, t, skip); }
std::vector<vec2> arc(float r, float a0, float a1, int n = 14) { std::vector<vec2> p; for (int k = 0; k <= n; k++) { float a = (a0 + (a1 - a0) * k / n) * PI / 180; p.push_back({MEM.x + r * std::cos(a), MEM.y + r * std::sin(a)}); } return p; }
void addP(World& w, const char* n, MeshBuilder& m, float far, float r, bool collide) { Proto p; p.name = n; p.radius = r; p.collide = collide; p.dist[0] = far; p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p)); }

// ---- pieces that repeat ----
void ribbon(Mesh& m, vec3 o, vec3 d, float h, float reach, float wd, int sg, Tint t, float wind, Mat mat = M_LEAF) {      // arching leaf or upright twig, seen from both sides
    vec3 s{-d.y, d.x, 0}; uint32_t b = uint32_t(m.v.size()); for (int q = 0; q <= sg; q++) { float u = float(q) / sg; vec3 p = o + vec3{0, 0, h * std::sin(u * 2.0f) / .91f} + d * (reach * u * u); float hw = wd * (1 - .8f * u * u); for (int e = -1; e <= 1; e += 2) { Vtx v{}; v.p = p + s * (hw * e); v.n = packN(normalize(vec3{0, 0, 1} + d * -.4f + s * (.4f * e))); v.v = u; v.c[0] = t.r; v.c[1] = t.g; v.c[2] = t.b; v.mat = mat; v.ex[0] = 128; v.ex[1] = uint8_t(wind * 255 * u); v.ex[2] = uint8_t(120 + 135 * u); v.ex[3] = 255; m.v.push_back(v); } }
    for (int q = 0; q < sg; q++) for (uint32_t i : {0u, 1u, 3u, 0u, 3u, 2u, 1u, 0u, 3u, 3u, 0u, 2u}) m.i.push_back(b + uint32_t(q) * 2 + i);
}
void protos(World& w) {
    { MeshBuilder h; h.tint = {40, 41, 42}; for (int k = 0; k < 4; k++) { float x = -.45f + .225f * k; std::vector<vec3> q; q.push_back({x, (k & 1) * .012f, 0}); for (int i = 0; i <= 8; i++) { float t = PI * i / 8; q.push_back({x + .17f - .17f * std::cos(t), (k & 1) * .012f, .13f + .15f * std::sin(t)}); } q.push_back({x + .34f, (k & 1) * .012f, 0}); h.tube(q, .0065f, 4, M_IRON); } h.tube({{-.45f, .006f, .09f}, {.56f, .006f, .09f}}, .005f, 3, M_IRON); addP(w, "se_hoop", h, 45, .8f, false); }
}

// ---- edgings ----
// pale stone kerb along a line; `in` is the side the bed lies on (+1 left of the direction), hoops stand just inside it; hw 0: only the hoops, the kerb is in tools/campus_layout.py (OWNKERBS)
void kerb(World& w, const std::vector<vec2>& p, float in, float h, bool hoops, float hw = .09f) {
    auto& m = w.st; for (size_t k = 0; k + 1 < p.size(); k++) { vec2 a = p[k], b = p[k + 1], d = normalize(b - a), n{-d.y * in, d.x * in}; float L = length(b - a); int c = hw > 0 ? std::max(1, int(L / 2.4f + .5f)) : 0; for (int i = 0; i < c; i++) { vec2 q0 = a + d * (L * i / c), q1 = a + d * (L * (i + 1) / c), u = (q0 + q1) * .5f + n * .45f; float z = w.groundZ(u.x, u.y) + h; m.frame({q0.x, q0.y, 0}, std::atan2(d.y, d.x)); m.tint = PS; m.box({i ? 0 : -hw, -hw, z - .5f}, {L / c + (i + 1 == c ? hw : 0), hw, z}, M_JURA, 16); }
        if (hoops) rk::hoops(w, {a + n * .16f, b + n * .16f}, .42f, .158f, 0); }
    m.frame({0, 0, 0}); m.tint = {};
}
bool inside(const std::vector<vec2>& p, vec2 q) { bool in = false; for (size_t i = 0, j = p.size() - 1; i < p.size(); j = i++) if ((p[i].y > q.y) != (p[j].y > q.y) && q.x < (p[j].x - p[i].x) * (q.y - p[i].y) / (p[j].y - p[i].y) + p[i].x) in = !in; return in; }
float edge(const std::vector<vec2>& p, vec2 q) { float d = 1e9f; for (size_t i = 0; i < p.size(); i++) { vec2 a = p[i], b = p[(i + 1) % p.size()], e = b - a; float t = clampf(dot(q - a, e) / std::max(1e-6f, dot(e, e)), 0, 1); d = std::min(d, length(q - a - e * t)); } return d; }
// plants of one kind strewn over a bed, clear of its edge and of the things listed in `keep` (x, y, radius)
void strew(World& w, const std::vector<vec2>& bed, const char* n, float step, float margin, float s0, float s1, float sink, Tint t0, Tint t1, uint64_t seed, const std::vector<vec3>& keep = {}) {
    if (w.proto(n) < 0) return; Rng g(seed); vec2 lo{1e9f, 1e9f}, hi{-1e9f, -1e9f}; for (auto& p : bed) { lo = {std::min(lo.x, p.x), std::min(lo.y, p.y)}; hi = {std::max(hi.x, p.x), std::max(hi.y, p.y)}; }
    int r = 0; for (float y = lo.y; y < hi.y; y += step * .87f, r++) for (float x = lo.x + (r & 1) * step * .5f; x < hi.x; x += step) { vec2 q{x + g.gauss() * step * .16f, y + g.gauss() * step * .16f}; float u = g.f(), s = g.range(s0, s1), yaw = g.f() * 6.283f; if (!inside(bed, q) || edge(bed, q) < margin) continue; bool ok = true; for (auto& k : keep) ok &= length(q - vec2{k.x, k.y}) > k.z; if (!ok) continue; w.put(n, {q.x, q.y, w.groundZ(q.x, q.y) - sink * s}, yaw, 0, 0, {uint8_t(mixf(t0.r, t1.r, u)), uint8_t(mixf(t0.g, t1.g, u)), uint8_t(mixf(t0.b, t1.b, u))}, s, g.f()); }
}

// ---- the court ----
const std::vector<vec2> join(std::initializer_list<std::vector<vec2>> l) { std::vector<vec2> r; for (auto& p : l) r.insert(r.end(), p.begin(), p.end()); return r; }
void court(World& w) {
    // kerbs with hoops round both halves, open where the dark paving runs out to the walks
    kerb(w, {{83.55f, -152.7f}, {81.95f, -152.7f}, {79.2f, -155.65f}, {79.2f, -180.15f}, {81.95f, -183.4f}, {89.95f, -183.4f}, {92.75f, -180.15f}, {92.75f, -155.65f}, {90.05f, -152.7f}, {88.05f, -152.7f}}, 1, 0, true, 0);
    kerb(w, {{83.25f, -226.6f}, {81.95f, -226.6f}, {79.2f, -223.65f}, {79.2f, -201.85f}, {81.95f, -198.6f}, {89.95f, -198.6f}, {92.75f, -201.85f}, {92.75f, -223.65f}, {90.05f, -226.6f}, {88.35f, -226.6f}}, -1, 0, true, 0);
    // the benches on the edge of the paving are in area_benches.cpp, the tables in area_tables.cpp, here only the places the planting has to leave free
    struct B { float x, y; }; std::vector<vec3> keep; for (B b : {B{80.75f, -163.3f}, B{81.55f, -173.0f}, B{90.3f, -163.9f}, B{90.2f, -173.65f}, B{82.7f, -220.3f}, B{80.95f, -208.5f}, B{90.35f, -218.9f}, B{90.4f, -208.9f}}) for (float d : {-.8f, 0.f, .8f}) keep.push_back({b.x, b.y + d, .85f});
    // spreading juniper over ivy down the long sides, coral and yellow twigs towards the memorial
    const Tint J0{236, 228, 198}, J1{255, 246, 216}; for (vec2 t : {vec2{80.4f, -156.6f}, vec2{80.2f, -165.6f}, vec2{79.95f, -178.2f}, vec2{91.6f, -158.8f}, vec2{92.0f, -168.9f}, vec2{91.6f, -178.9f}, vec2{80.1f, -204.3f}, vec2{79.9f, -214.2f}, vec2{91.1f, -204.1f}, vec2{90.9f, -213.8f}, vec2{91.5f, -222.1f}, vec2{80.0f, -222.2f}}) keep.push_back({t.x, t.y, .6f});
    strew(w, {{79.62f, -179.6f}, {79.62f, -155.6f}, {81.9f, -152.7f}, {83.5f, -152.7f}, {81.6f, -156.6f}, {81.0f, -159.0f}, {81.0f, -179.0f}}, "se_juniper", .92f, .42f, .66f, .94f, .04f, J0, J1, 41, keep);
    strew(w, {{92.33f, -179.6f}, {90.9f, -179.0f}, {90.9f, -159.0f}, {90.2f, -156.4f}, {88.1f, -152.7f}, {90.1f, -152.7f}, {92.33f, -155.6f}}, "se_juniper", .92f, .42f, .66f, .94f, .04f, J0, J1, 43, keep);
    strew(w, {{79.62f, -202.6f}, {81.0f, -203.2f}, {81.0f, -220.5f}, {82.0f, -223.2f}, {83.2f, -226.1f}, {81.9f, -226.1f}, {79.62f, -223.1f}}, "se_juniper", .92f, .42f, .66f, .94f, .04f, J0, J1, 47, keep);
    strew(w, {{92.33f, -202.6f}, {92.33f, -223.1f}, {90.1f, -226.1f}, {88.4f, -226.1f}, {89.8f, -223.2f}, {90.9f, -220.5f}, {90.9f, -203.2f}}, "se_juniper", .92f, .42f, .66f, .94f, .04f, J0, J1, 53, keep);
    // the corners towards the memorial are full of it, broad leaves standing over it before the seats (autumn 2026, 360 and 364)
    strew(w, {{79.62f, -204.4f}, {79.62f, -202.1f}, {82.15f, -199.1f}, {89.75f, -199.1f}, {92.33f, -202.1f}, {92.33f, -204.4f}, {90.8f, -203.0f}, {89.6f, -201.4f}, {82.4f, -201.4f}, {81.1f, -203.0f}}, "se_juniper", .80f, .36f, .80f, 1.10f, .04f, J0, J1, 59, keep);
    { Rng g(61); for (int k = 0; k < 12; k++) plant(w, "rhodo", 82.3f + .62f * k + g.range(-.15f, .15f), -200.55f + g.range(-.3f, .3f), g.range(.55f, .75f), g.range(.95f, 1.30f), {uint8_t(205 + g.i(30)), uint8_t(215 + g.i(30)), 200}); }
    // beds of lilyturf at the mouth of the cross walk
    const Tint A{232, 250, 214}, B2{255, 255, 240};
    lilyturf(w, {{71.55f, -189.4f}, {75.3f, -189.4f}, {75.3f, -185.15f}}, .24f, {222, 245, 255}, "sedge"); lilyturf(w, {{71.75f, -192.8f}, {75.3f, -197.05f}, {75.3f, -192.8f}}, .24f, {222, 245, 255}, "sedge");      // a mat of pale sedge round the lamps (1458)
}

// ---- between Butler and John Jay ----
void forecourt(World& w) {
    auto& m = w.st; const float ZU = w.groundZ(53.7f, -226.4f), ZL = w.groundZ(56.6f, -226.4f), XT = 53.95f, XF = 55.75f, SL = (ZL - ZU) / (XF - XT);
    for (int s = 0; s < 2; s++) {                                             // broad granite cheeks in one slope from the walk down to an upright foot; green posts with a rail on the steps beside them (second 1592)
        const float y0 = s ? -224.70f : -228.95f, y1 = s ? -223.85f : -228.10f, xa = XT - .35f, xc = XF + .12f, h = .10f; m.frame({0, 0, 0}); m.tint = stoneTint({.190f, .190f, .188f}); const size_t v0 = m.v.size();
        const vec2 P[4] = {{xa, ZU + h}, {XT - .02f, ZU + h}, {XF - .16f, ZL + .30f}, {xc, ZL + .28f}}; for (int k = 0; k < 3; k++) m.quad({P[k].x, y0, P[k].y}, {P[k + 1].x, y0, P[k + 1].y}, {P[k + 1].x, y1, P[k + 1].y}, {P[k].x, y1, P[k].y}, M_GRANITE_PALE);
        m.quad({xc, y0, ZL - .3f}, {xc, y1, ZL - .3f}, {xc, y1, P[3].y}, {xc, y0, P[3].y}, M_GRANITE_PALE); m.quad({xa, y1, ZL - .3f}, {xa, y0, ZL - .3f}, {xa, y0, P[0].y}, {xa, y1, P[0].y}, M_GRANITE_PALE);
        for (int q = 0; q < 2; q++) { const float y = q ? y1 : y0; std::vector<vec3> f{{xa, y, ZL - .3f}, {xc, y, ZL - .3f}}; for (int k = 3; k >= 0; k--) f.push_back({P[k].x, y, P[k].y}); if (q) std::reverse(f.begin(), f.end()); m.poly(f, M_GRANITE_PALE); }
        paleStone(m, v0, ZU + h);
        const float yr = s ? y0 - .14f : y1 + .14f; m.tint = {126, 140, 134}; auto Z = [&](float x) { return x < XT ? ZU : ZU + SL * (x - XT); }; { rk::Rail r; r.m = M_SASH; r.t = {112, 136, 120}; r.tTop = {62, 60, 58}; r.h = .92f; r.top = rk::bar(.046f, .034f, .012f, 3); r.post = rk::tube(.019f, 10); r.footR = .040f; r.pitch = 1.1f; r.e0 = rk::VOLUTE; r.e1 = rk::VOLUTE; r.collide = false; r.ground = true; rk::rail(w, {{XT - .25f, yr, Z(XT - .25f)}, {XT, yr, Z(XT)}, {XF - .04f, yr, Z(XF - .04f)}}, r); } m.tint = {}; solid(w, {XT - .35f, s ? y0 : y1}, {XF + .1f, s ? y0 : y1}, ZL, ZU + 1.1f);
    }
    bx(w, XF + .12f, -228.5f, ZL - .1f, XF + .42f, -224.3f, ZL + .006f, M_IRON, {70, 72, 74}); bx(w, XF + .12f, -224.6f, ZL - .1f, 58.4f, -224.3f, ZL + .006f, M_IRON, {70, 72, 74});     // drain at the foot
    // the wall that holds up the forecourt's beds, a deep stone seat on brackets before it, a pier at its south end (lidar: coping 40.57, seat 39.86, walk 39.45)
    const float zg = ZL, zt = 40.57f, zs = 39.86f; bx(w, 54.32f, -221.0f, zg - .4f, 54.72f, -211.45f, zt - .12f, M_JURA, PSD, 16); bx(w, 54.32f, -211.82f, zg - .4f, 72.4f, -211.42f, zt - .12f, M_JURA, PSD, 16); bx(w, 54.26f, -221.0f, zt - .12f, 54.78f, -211.88f, zt, M_JURA, PS); bx(w, 54.26f, -211.88f, zt - .12f, 72.46f, -211.36f, zt, M_JURA, PS);
    bx(w, 54.74f, -220.1f, zs - .13f, 55.50f, -211.84f, zs, M_JURA, PS); bx(w, 55.50f, -212.60f, zs - .13f, 72.40f, -211.84f, zs, M_JURA, PS); for (float y = -219.2f; y < -212.6f; y += 1.55f) bx(w, 54.72f, y - .09f, zg - .1f, 55.36f, y + .09f, zs - .13f, M_JURA, PSD, 32); for (float x = 56.3f; x < 72.3f; x += 1.55f) bx(w, x - .09f, -212.46f, zg - .1f, x + .09f, -211.82f, zs - .13f, M_JURA, PSD, 32);
    solidBox(w, 54.32f, -221.0f, 55.50f, -211.4f, zg - .2f, zt + .6f); solidBox(w, 54.32f, -212.60f, 72.4f, -211.4f, zg - .2f, zt + .6f); bx(w, 54.96f, -220.94f, zg - .4f, 55.74f, -220.12f, zt - .12f, M_JURA, PSD, 16); bx(w, 54.88f, -221.02f, zt - .12f, 55.82f, -220.04f, zt + .02f, M_JURA, PS); bx(w, 54.91f, -220.99f, zg - .4f, 55.79f, -220.07f, zg + .20f, M_JURA, PSD, 16); solidBox(w, 54.9f, -221.0f, 55.8f, -220.0f, zg - .2f, zt + .4f);
    kerb(w, {{55.62f, -224.2f}, {55.62f, -221.0f}}, 1, .02f, false, .06f);
    // planting: a bed of leaf litter that slopes down beside the steps, clipped mounds, tan and red twigs above the wall
    struct Q { const char* n; float x, y, s; Tint t; }; const Tint DK{150, 172, 150}, TN{196, 138, 104}, RD{150, 34, 58}; for (Q q : {Q{"se_juniper", 54.15f, -222.95f, 1.12f, {170, 190, 176}}, Q{"shrub_box", 55.05f, -223.75f, .33f, DK}, Q{"shrub_dome", 53.2f, -221.7f, .95f, DK}, Q{"se_twig", 54.5f, -221.75f, .45f, TN}, Q{"shrub_dome", 53.1f, -219.9f, .92f, DK}, Q{"shrub_dome", 52.0f, -217.2f, .90f, DK}, Q{"shrub_dome", 52.7f, -223.2f, .60f, DK}, Q{"se_twig", 53.8f, -220.8f, .62f, RD}, Q{"se_twig", 53.5f, -219.0f, .85f, TN}, Q{"se_twig", 53.6f, -218.4f, .9f, TN}, Q{"se_twig", 53.4f, -217.8f, .85f, TN}, Q{"se_twig", 53.0f, -216.6f, .6f, RD}, Q{"shrub_loose", 53.2f, -215.4f, .55f, {205, 215, 170}}, Q{"se_juniper", 53.4f, -213.4f, .7f, {}}})
        if (w.proto(q.n) >= 0) w.put(q.n, {q.x, q.y, w.groundZ(q.x, q.y) - .05f}, q.x * 3 + q.y, 0, 0, q.t, q.s, .4f);
    strew(w, {{54.9f, -223.3f}, {55.5f, -223.3f}, {55.5f, -222.0f}, {54.9f, -222.0f}}, "se_lily", .24f, .06f, .85f, 1.15f, 0, {232, 250, 214}, {255, 255, 240}, 81);
    strew(w, {{56.0f, -211.0f}, {72.0f, -211.0f}, {72.0f, -208.6f}, {56.0f, -208.6f}}, "se_juniper", 1.5f, .5f, .6f, .95f, .04f, {200, 212, 206}, {255, 255, 240}, 83); strew(w, {{56.0f, -211.0f}, {72.0f, -211.0f}, {72.0f, -209.6f}, {56.0f, -209.6f}}, "se_twig", 2.6f, .4f, .8f, 1.1f, 0, {150, 70, 62}, {200, 160, 118}, 89);
    // John Jay's north bed: kerb and hoops, a light variegated row before the dark hedge, four slab benches on the walk
    kerb(w, {{55.5f, -229.62f}, {74.05f, -229.62f}, {74.05f, -235.4f}}, -1, .05f, true, .11f); { Rng g(91); for (float x = 55.9f; x < 73.9f; x += .62f) { plant(w, "euonymus", x, -230.02f + .06f * g.gauss(), g.range(.54f, .66f), g.range(.88f, 1.06f), {uint8_t(230 + g.i(25)), uint8_t(232 + g.i(23)), uint8_t(215 + g.i(40))}); } }      // variegated euonymus, knee high
    for (vec3 q : {vec3{42.9f, -229.35f, .92f}, vec3{42.6f, -230.9f, .80f}, vec3{43.0f, -222.2f, .80f}, vec3{42.7f, -220.8f, .72f}}) w.put("se_rhodo", {q.x, q.y, w.groundZ(q.x, q.y)}, q.x * 7, 0, 0, {}, q.z, .5f);      // broad evergreens by the library's side door
    // along Hamilton's south wall: two dark pads framed in pale stone for the bicycles, a stone seat between them, round-headed bollards (1360)
    for (vec2 q : {vec2{57.2f, 65.45f}, vec2{67.65f, 72.7f}}) { const float z = std::max(w.groundZ(q.x, -138.3f), w.groundZ(q.y, -138.3f)) + .012f; bx(w, q.x, -138.53f, z - .1f, q.y, -136.84f, z, M_CONCRETE, {212, 210, 204}, 16); for (vec2 p : q.x < 60 ? std::vector<vec2>{{57.6f, 61.95f}, {62.4f, 65.1f}} : std::vector<vec2>{{68.0f, 72.35f}}) bx(w, p.x, -137.65f, z - .05f, p.y, -136.85f, z + .004f, M_ASPHALT, {110, 122, 138}, 16); }
}

// ---- the corner of the library between its ramp and its side door ----
// Low burlap over plants, fixed for the winter: with the covers of b_winter.cpp (T takes them off).
void wrap(World& w, const char* name, vec2 a, vec2 b, float wd, float h, uint64_t seed) {
    const vec2 c = (a + b) * .5f, d = normalize(b - a), n{-d.y, d.x}; const float L = length(b - a), z0 = w.groundZ(c.x, c.y); Proto p; p.name = name; p.nlod = 2; p.dist[0] = 26; p.dist[1] = p.dist[2] = 1e9f; p.radius = 0; p.day = true; Rng r(seed); float ph[8]; for (float& q : ph) q = r.range(0, 6.28f);
    for (int l = 0; l < 2; l++) {
        MeshBuilder m; m.tint = {192, 148, 104}; const int nu = std::max(6, int(L / (l ? .40f : .07f))), nv = l ? 7 : 20;
        auto P = [&](float u, float v) { const float s = L * u, t = PI * v, e = std::min(s, L - s), end = std::pow(clampf(e / std::min(.45f, L * .5f), 0, 1), .45f), k = 1 + .05f * std::sin(s * 3.7f + ph[0]) + .035f * std::sin(s * 8.3f + ph[1] + t * 2.5f) + .022f * std::sin(s * 21 + ph[2] + 5 * t) * std::sin(t) + .02f * std::sin(s * 5 + t * 11 + ph[4]) + .06f * std::sin(s * 1.7f + ph[3]);
            const float y = -std::cos(t) * (.84f + .16f * std::pow(std::max(0.f, std::sin(t)), .12f)) * wd * .5f * (.52f + .48f * end) * k, z = std::pow(std::max(0.f, std::sin(t)), .55f) * h * (.30f + .70f * end) * k; const vec2 q = a + d * s + n * y; return vec3{q.x - c.x, q.y - c.y, w.groundZ(q.x, q.y) - z0 + z - .02f}; };
        std::vector<uint32_t> id; for (int j = 0; j <= nv; j++) for (int i = 0; i <= nu; i++) { const float u = float(i) / nu, v = float(j) / nv, e = .012f; vec3 q = P(u, v), du = P(std::min(1.f, u + e), v) - P(std::max(0.f, u - e), v), dv = P(u, std::min(1.f, v + e)) - P(u, std::max(0.f, v - e)), N = cross(du, dv); N = length(N) > 1e-7f ? normalize(N) : vec3{0, 0, 1}; id.push_back(m.vert(q, N, L * u, v * (wd * .6f + 2 * h), M_BURLAP)); }
        for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { uint32_t A = id[size_t(j) * (nu + 1) + i], B = A + 1, C = id[size_t(j + 1) * (nu + 1) + i + 1], D = C - 1; for (uint32_t q : {A, B, C, A, C, D}) m.i.push_back(q); }
        p.lod[l] = m; for (auto& v : m.v) p.radius = std::max(p.radius, length(v.p));
    }
    w.addProto(std::move(p)); w.put(name, {c.x, c.y, z0});
}
// A burlap screen hung on stakes round a bed for the winter, sagging between them and trailing outwards at its foot (right of the line) (tour 166, 1338, 1350).
void screen(World& w, const char* name, const std::vector<vec2>& P, float h, uint64_t seed) {
    std::vector<float> S{0}; for (size_t k = 1; k < P.size(); k++) S.push_back(S.back() + length(P[k] - P[k - 1])); const float L = S.back(), step = L / std::max(1.f, std::floor(L / 2.1f + .5f)); const vec2 c = (P.front() + P.back()) * .5f; const float z0 = w.groundZ(c.x, c.y); Rng r(seed); float ph[4]; for (float& q : ph) q = r.range(0, 6.28f);
    auto at = [&](float s, vec2& n) { size_t k = 1; while (k + 1 < P.size() && s > S[k]) k++; const vec2 d = normalize(P[k] - P[k - 1]); n = {d.y, -d.x}; return P[k - 1] + d * (s - S[k - 1]); };
    auto pos = [&](float s, float t) { vec2 n, q = at(clampf(s, 0, L), n); const float u = s / step - std::floor(s / step), sag = std::pow(std::sin(PI * u), 2.f), top = h * (1 - .17f * sag + .03f * std::sin(s * 2.3f + ph[0])), b = 1 - t, out = .02f + .22f * b * b * b + .05f * sag * std::sin(PI * t) + .018f * std::sin(s * 7.1f + ph[1] + 3 * t) * sag + .012f * std::sin(s * 17.f + ph[2] - 5 * t) * (.3f + sag); q = q + n * out; return vec3{q.x - c.x, q.y - c.y, w.groundZ(q.x, q.y) - z0 - .02f + (top + .02f) * t}; };
    Proto p; p.name = name; p.nlod = 2; p.dist[0] = 24; p.dist[1] = p.dist[2] = 1e9f; p.radius = 0; p.day = true;
    for (int l = 0; l < 2; l++) { MeshBuilder m; m.tint = {218, 172, 114}; const int nu = std::max(4, int(L / (l ? .45f : .07f))), nv = l ? 4 : 16; for (int side = 0; side < 2; side++) { std::vector<uint32_t> id; for (int j = 0; j <= nv; j++) for (int i = 0; i <= nu; i++) { const float s = L * i / nu, t = float(j) / nv; const vec3 q = pos(s, t); vec3 N = normalize(cross(pos(s + .02f, t) - pos(s - .02f, t), pos(s, std::min(1.f, t + .02f)) - pos(s, std::max(0.f, t - .02f)))); id.push_back(m.vert(q, side ? N * -1.f : N, s * .25f, t * h * .25f, M_FABRIC)); }
            for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { const uint32_t A = id[size_t(j) * (nu + 1) + i], B = A + 1, C = id[size_t(j + 1) * (nu + 1) + i + 1], D = C - 1; for (uint32_t q : side ? std::array<uint32_t, 6>{A, C, B, A, D, C} : std::array<uint32_t, 6>{A, B, C, A, C, D}) m.i.push_back(q); } }
        m.tint = {176, 140, 96}; for (float s = 0; s < L + .1f; s += step) { vec2 n, q = at(std::min(s, L), n) - c - n * .03f; const float z = w.groundZ(q.x + c.x, q.y + c.y) - z0; m.box({q.x - .02f, q.y - .02f, z - .05f}, {q.x + .02f, q.y + .02f, z + h + .03f}, M_WOOD); }
        p.lod[l] = m; for (auto& v : m.v) p.radius = std::max(p.radius, length(v.p)); }
    w.addProto(std::move(p)); w.put(name, {c.x, c.y, z0});
    for (size_t k = 1; k < P.size(); k++) { const vec3 A{P[k - 1].x, P[k - 1].y, z0 - .3f}, B{P[k].x, P[k].y, z0 - .3f}, U{0, 0, h + 1.1f}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q); }
}
// Hamilton's west end: yews and red twigs behind burlap at the corner (1350, 1356)
void hamiltonBed(World& w) {
    screen(w, "burlap_h", {{48.95f, -128.2f}, {48.95f, -138.05f}, {54.3f, -138.25f}}, 1.12f, 21);
}
void cornerPlants(World& w) {
    // right of the ramp down to John Jay: round yews behind the kerb, leafy and twiggy shrubs over dark soil under the bronze maple (sept 314 to 318)
    for (vec4 q : {vec4{50.35f, -228.75f, .46f, .78f}, vec4{51.15f, -228.62f, .50f, .86f}, vec4{51.98f, -228.60f, .44f, .74f}, vec4{52.72f, -228.62f, .40f, .66f}, vec4{53.40f, -228.66f, .36f, .56f}}) plant(w, "yew", q.x, q.y, q.z, q.w);
    plant(w, "laurel", 52.9f, -229.75f, .62f, 1.15f, {214, 226, 176}); plant(w, "canes", 51.9f, -229.55f, .55f, 1.35f, {170, 156, 140}); plant(w, "leucothoe", 50.9f, -230.2f, .75f, .95f, {190, 210, 170}); plant(w, "laurel", 53.8f, -230.3f, .55f, .95f, {200, 214, 176});
    for (float y : {-129.2f, -130.9f, -132.6f, -134.3f}) plant(w, "yew", 53.1f, y, .85f, .85f); for (float x : {50.6f, 52.0f, 53.3f}) plant(w, "yew", x, -135.9f, .75f, .8f); for (vec2 q : {vec2{51.2f, -136.9f}, {52.6f, -137.0f}, {53.7f, -136.9f}, {50.2f, -134.2f}, {50.1f, -131.4f}}) plant(w, "canes", q.x, q.y, .62f, 1.25f, {176, 120, 110});
     plant(w, "euonymus", 29.2f, -209.3f, .5f, .7f, {255, 255, 200}); plant(w, "leucothoe", 34.3f, -209.4f, 1.05f, 2.1f, {176, 156, 150}); plant(w, "canes", 28.7f, -210.35f, .7f, 2.7f, {170, 130, 110});
    for (auto& q : std::vector<std::array<float, 4>>{{39.7f, -210.5f, .95f, 2.0f}, {41.35f, -210.8f, .8f, 1.6f}, {41.5f, -216.4f, 1.15f, 2.0f}, {41.6f, -219.2f, 1.1f, 1.9f}}) plant(w, "laurel", q[0], q[1], q[2], q[3], {150, 164, 158});      // pieris with its red young leaves (1700)
}
// Common ivy lying over a bed: mats of leaves on a loose grid, wherever ok() lets them
void carpet(World& w, vec2 lo, vec2 hi, float step, uint64_t seed, const std::function<bool(vec2, float)>& ok) {
    Rng r(seed); const int nx = int((hi.x - lo.x) / step + .5f), ny = int((hi.y - lo.y) / step + .5f);
    for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) { const vec2 q{mixf(lo.x, hi.x, (i + .5f + r.range(-.25f, .25f)) / nx), mixf(lo.y, hi.y, (j + .5f + r.range(-.25f, .25f)) / ny)}; const float s = r.range(1.05f, 1.40f), a = r.f() * 6.28f, u = r.f(); const uint8_t g = uint8_t(172 + r.i(54)); const int v = r.i(2); if (ok(q, u)) w.put(v ? "ivy_mat0" : "ivy_mat1", {q.x, q.y, w.groundZ(q.x, q.y) - .01f + .05f * r.f()}, a, 0, 0, {uint8_t(g * (u > .88f ? 1.12f : .95f)), uint8_t(g * .98f), uint8_t(g * 1.01f)}, s, u); }
}
// Dark ivy among fallen leaves inside a low hoop fence, broad evergreens, a dome and a bush of yellow-green leaves; wrapped plants beside the ramp (tour 1696, 1700, 1704, 1720)
void cornerBed(World& w) {
    ivyMat(w, {41.0f, -209.6f, w.groundZ(41.0f, -209.6f) - .02f}, 1.1f, 401); auto ivy = [&](vec2 lo, vec2 hi, float step, uint64_t seed, vec3 keep) { carpet(w, lo, hi, step, seed, [&](vec2 q, float) { return length(q - vec2{keep.x, keep.y}) > keep.z; }); };
    ivy({40.6f, -222.5f}, {44.42f, -207.95f}, .41f, 401, {43.35f, -212.2f, .42f}); ivy({33.5f, -210.6f}, {40.6f, -207.95f}, .44f, 403, {}); ivy({24.6f, -210.6f}, {33.5f, -207.95f}, .52f, 405, {});
    for (int k = 0; k < 24; k++) { const float y = -208.62f - 1.125f * float(k / 2) - .14f * float(k & 1); w.put("se_hoop", {44.45f + .02f * (k & 1), y, w.groundZ(44.46f, y) + .01f}, PI / 2, 0, 0, {}, 1.25f); }
    wrap(w, "burlap_s1", {37.4f, -208.5f}, {33.9f, -208.5f}, .90f, .72f, 13); wrap(w, "burlap_s3", {28.4f, -208.6f}, {27.8f, -208.6f}, .66f, .60f, 15);
}

// The bolted steel ramp from the library's side door over its steps: a sloping deck, a square landing on legs, a steeper run down along the walk, pipe rails (tour 1672, 1680, 1690)
void steelRamp(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); const Tint BLK{34, 35, 38}, DECK{84, 88, 94}; auto gz = [&](float x, float y) { return w.groundZ(x, y); };
    auto slab = [&](vec3 a, vec3 b, float hw) { const vec2 d = normalize(vec2{b.x - a.x, b.y - a.y}); const vec3 s{-d.y * hw, d.x * hw, 0}, t{0, 0, .09f}; m.tint = DECK; m.quad(a - s, b - s, b + s, a + s, M_IRON); m.tint = BLK; m.quad(a - s - t, b - s - t, b - s, a - s, M_IRON); m.quad(b + s - t, a + s - t, a + s, b + s, M_IRON); m.quad(b - s - t, b + s - t, b + s, b - s, M_IRON); m.quad(a + s - t, a - s - t, a - s, a + s, M_IRON); m.quad(a + s - t, b + s - t, b - s - t, a - s - t, M_IRON); };
    auto rail = [&](vec3 a, vec3 b, int n) { m.tint = BLK; for (float h : {.48f, .96f}) m.tube({a + vec3{0, 0, h}, b + vec3{0, 0, h}}, h > .9f ? .021f : .017f, 6, M_IRON); for (int k = 0; k <= n; k++) { const vec3 p = a + (b - a) * (float(k) / n); m.cyl(p - vec3{0, 0, .09f}, p + vec3{0, 0, .96f}, .019f, .019f, 6, M_IRON, false); } };
    auto leg = [&](float x, float y, float z) { m.tint = BLK; m.cyl({x, y, gz(x, y) - .02f}, {x, y, z - .05f}, .019f, .019f, 6, M_IRON, false); m.box({x - .05f, y - .05f, gz(x, y) - .02f}, {x + .05f, y + .05f, gz(x, y) + .012f}, M_IRON, 16); };
    const float ys = -224.92f, yn = -223.92f, x0 = 40.05f, x1 = 43.72f, x2 = 45.38f, yp = -223.28f, ye = -220.15f, xw = 44.28f, z0 = 41.30f, z1 = 41.04f, z2 = gz(44.8f, ye) + .035f, ym = (ys + yn) / 2, xm = (xw + x2) / 2;
    slab({x0, ym, z0}, {x1, ym, z1}, .50f); slab({x1, (ys + yp) / 2, z1}, {x2, (ys + yp) / 2, z1}, (yp - ys) / 2); slab({xm, yp, z1}, {xm, ye, z2}, (x2 - xw) / 2);
    rail({x0, ys, z0}, {x1, ys, z1}, 3); rail({x0 + .9f, yn, z0 - .06f}, {x1, yn, z1}, 2); rail({x1, ys, z1}, {x2, ys, z1}, 1); rail({x1, yn, z1}, {x1, yp, z1}, 1); rail({x1, yp, z1}, {xw, yp, z1}, 1); rail({x2, ys, z1}, {x2, yp, z1}, 1); rail({x2, yp, z1}, {x2, ye, z2}, 2); rail({xw, yp, z1}, {xw, ye, z2}, 2);
    for (float x : {x1, x2}) for (float y : {ys, yp}) leg(x, y, z1); for (float y : {ys, yn}) { const float z = z0 + (z1 - z0) * .55f; leg(41.95f, y, z); m.cyl({41.55f, y, z}, {42.35f, y, gz(42.35f, y) + .30f}, .014f, .014f, 5, M_IRON, false); m.cyl({42.35f, y, z - .03f}, {41.55f, y, gz(42.0f, y) + .30f}, .014f, .014f, 5, M_IRON, false); } for (float y : {-222.2f, -221.3f}) { const float z = mixf(z1, z2, (y - yp) / (ye - yp)); for (float x : {xw, x2}) leg(x, y, z); m.tube({{xw, y, gz(xw, y) + .03f}, {x2, y, gz(x2, y) + .03f}}, .017f, 5, M_IRON); }
    m.tint = {};
}

// ---- 114th Street ----
// XL, XR: axes of the two piers; x0, x1: walls of the halls on either side
void gate114(World& w, float XL, float XR, float x0, float x1, bool words) {
    auto& m = w.st; const float y = -260.0f, ZH = w.groundZ((XL + XR) / 2, -254.0f), ZS = w.groundZ((XL + XR) / 2, -260.4f), YH = -254.55f; const Mat J = M_LIMESTONE; const Tint S1{156, 164, 172}, S2{166, 174, 182};      // weathered grey-brown (1656 to 1664)
    for (float x : {XL, XR}) { const float e = x < XL + 1 ? 1.f : -1.f;            // parapets either side of the steps: solid below, balusters under a level coping, a square pedestal at the head
        bx(w, x - .76f, y - .76f, ZS - .4f, x + .76f, y + .76f, ZH + .1f, J, S1, 16 | 32); const bool wide = words && x < XL + 1; const float xa = x + e * (wide ? .62f : .10f), xb = x + e * (wide ? 1.12f : .62f); /* the flight to Hamilton stands .35 m east of the gate's axis */ const float yq = YH - .42f; bx(w, xa, y + .6f, ZS - .4f, xb, yq, ZH + .16f, J, S1, 16); bx(w, xa, yq, ZS - .4f, xb, YH, ZH + .06f, J, S1); bx(w, xa - e * .03f, y + .6f, ZH + .16f, xb + e * .03f, yq - .1f, ZH + .28f, J, S2); bx(w, xa - e * .06f, y + .6f, ZH + .98f, xb + e * .06f, yq - .1f, ZH + 1.12f, J, S2);
        const float yp = YH - 1.78f, xo = x < XL + 1 ? xa : xb, xi = x < XL + 1 ? xb : xa, s = x < XL + 1 ? 1.f : -1.f, z1 = ZH + 1.02f; auto blk = [&](float o, float za, float zb, Tint t, int skip) { bx(w, std::min(xo - s * .02f, xi + s * o), yp - o, za, std::max(xo - s * .02f, xi + s * o), yq + o, zb, J, t, skip); };      // the pedestal stands two steps below the head (1660, 1664): base course with a roll, sunk panel, three-part cap
        blk(.05f, ZS - .4f, z1, S1, 16 | 32); blk(.10f, ZS - .4f, ZH - .42f, S1, 16); blk(.08f, ZH - .42f, ZH - .37f, S2, 0); blk(.065f, ZH - .37f, ZH - .34f, S2, 0); blk(.075f, z1, z1 + .05f, S2, 0); blk(.11f, z1 + .05f, z1 + .10f, S2, 0); blk(.14f, z1 + .10f, z1 + .20f, S2, 0);
        { const float X = xi + s * .05f, e = .16f, t = .045f; const vec3 lo{std::min(X, X + s * .012f), yp + e, ZH - .22f}, hi{std::max(X, X + s * .012f), yq - e, z1 - .16f}; const Tint R{196, 194, 190}; boxW(w, {lo.x, lo.y, lo.z}, {hi.x, hi.y, lo.z + t}, J, R, 0); boxW(w, {lo.x, lo.y, hi.z - t}, {hi.x, hi.y, hi.z}, J, R, 0); boxW(w, {lo.x, lo.y, lo.z + t}, {hi.x, lo.y + t, hi.z - t}, J, R, 16 | 32); boxW(w, {lo.x, hi.y - t, lo.z + t}, {hi.x, hi.y, hi.z - t}, J, R, 16 | 32); }
        int id = w.proto("jj_balus"); const int n = 9; const float ya = y + .72f; if (id >= 0) for (int k = 0; k < n; k++) w.put(id, {(xa + xb) / 2, mixf(ya, yp, (k + .5f) / n), ZH + .28f}, PI / 2, 0, 0, {180, 178, 174}, .70f, k * .13f);      // stout vases
        solidBox(w, std::min(xa, xb), y - .7f, std::max(xa, xb), YH + .1f, ZS - .2f, ZH + 1.6f);
        bx(w, x < XL + 1 ? x0 : x + .5f, y - .24f, ZS - .4f, x < XL + 1 ? x - .5f : x1, y + .5f, ZH, J, S1, 16); }
    const float xm = (XL + XR) / 2, xr = xm + (words ? .25f : 0), zb = ZS, a = XL + .74f, b = XR - .74f; m.frame({0, 0, 0}); { const float yt = YH + .10f, yk = YH - .15f, yf = -259.55f, ye = -259.85f; rk::Rail r; r.m = M_ALU; r.t = {214, 216, 220}; r.tPost = {112, 86, 66}; r.h = .90f; r.top = rk::tube(.0245f, 16); r.mid = rk::tube(.017f, 12); r.mids = {.54f}; r.post = rk::tube(.0205f, 12); r.foot = 1; r.footR = .045f; r.bend = .05f; r.e0 = rk::FLUSH; r.e1 = rk::LEVEL; r.ext = .10f; r.ground = true; r.pitch = 1.35f;
        rk::rail(w, {{xr, yt, ZH}, {xr, yk, ZH}, {xr, yf, ZS + .02f}, {xr, ye, ZS + .02f}}, r, {.02f, .25f + .27f * (yk - yf) * 1.16f, .25f + .55f * (yk - yf) * 1.16f, .25f + .83f * (yk - yf) * 1.16f, .25f + (yk - yf) * 1.16f}); }
    { const size_t v0 = m.v.size(); const float yt = YH + .10f; m.tint = {150, 134, 118}; rk::sweep(m, rk::fillet({{xr, yt + .002f, ZH + .90f}, {xr, yt + .20f, ZH + .81f}, {xr, yt + .215f, ZH + .545f}, {xr, yt + .002f, ZH + .54f}}, .04f, 5), rk::tube(.0205f, 14), M_ALU, 0); m.tint = {}; rk::quiet(m, v0); }      // one bright steel tube down the middle with a thinner one below it, on brown posts, joined by a loop past the top post (1662 to 1666)
    // the iron gate: leaves folded back, a lintel with the donors' line, scrolls and a lantern over it
    m.tint = BLK; const float zh = zb + 2.62f; m.box({a, y - .05f, zh}, {b, y + .05f, zh + .46f}, M_IRON); m.box({a, y - .08f, zh + .44f}, {b, y + .08f, zh + .50f}, M_IRON); m.box({a, y - .08f, zh - .03f}, {b, y + .08f, zh + .02f}, M_IRON); for (float e : {-1.f, 1.f}) { float x = e < 0 ? a + .05f : b - .05f; m.box({x - .04f, y - .04f, zb}, {x + .04f, y + .04f, zh + .9f}, M_IRON); m.lathe({{.05f, 0}, {.02f, .08f}, {0, .22f}}, 6, {x, y, zh + .9f}, M_IRON);
        const size_t v0 = m.v.size(); const float W = 1.66f; const rk::Sec br = rk::bar(.022f, .022f, .003f), fr = rk::bar(.030f, .044f, .004f), st = rk::bar(.040f, .040f, .004f), th = rk::bar(.012f, .020f, .002f); auto L = [&](float u, float z) { return vec3{x, y + u, zb + z}; };      // leaf (1656, 1660): square bars at .125 m, a band of rings and lozenges at the height of the lock, a double rail at the head
        for (float u : {.05f, W}) rk::sweep(m, {L(u, .05f), L(u, 2.52f)}, st, M_PAINT); for (float q : {.10f, .74f, 1.00f, 2.28f, 2.50f}) rk::sweep(m, {L(.05f, q), L(W, q)}, fr, M_PAINT, 0); const int nb = 13; const float pb = (W - .05f) / nb; for (int k = 1; k < nb; k++) { rk::sweep(m, {L(.05f + pb * k, .10f), L(.05f + pb * k, .74f)}, br, M_PAINT, 0); rk::sweep(m, {L(.05f + pb * k, 1.00f), L(.05f + pb * k, 2.50f)}, br, M_PAINT, 0); }
        for (int k = 0; k < 7; k++) { const float c = .05f + (W - .05f) * (k + .5f) / 7, r = .098f; std::vector<vec3> t; for (int q = 0; q <= 16; q++) t.push_back(L(c + r * std::cos(q * PI / 8), .87f + r * std::sin(q * PI / 8))); rk::sweep(m, t, th, M_PAINT, 0); const float e = .115f; rk::sweep(m, {L(c - e, .87f), L(c, .87f + e * .95f), L(c + e, .87f), L(c, .87f - e * .95f), L(c - e, .87f)}, th, M_PAINT, 0); } m.box(L(W - .16f, .80f) - vec3{.03f, 0, 0}, L(W - .04f, .96f) + vec3{.03f, 0, 0}, M_PAINT); rk::quiet(m, v0); rk::strip(w, {L(.05f, 0), L(W, 0)}, 2.5f); }
    m.tint = {}; if (words) { text3d(w, "txt_class1929", {xm, y - .052f, zh + .215f}, 0); text3d(w, "txt_class1929", {xm, y + .052f, zh + .215f}, PI); } m.tint = BLK;
    auto curl = [&](float cx, float cz, float r, float sg, float t0, float turns) { std::vector<vec3> c; for (int q = 0; q <= 18; q++) { float t = q / 18.f, an = t0 + sg * t * turns * 2 * PI, rr = r * (1 - .72f * t); c.push_back({cx + rr * std::cos(an), y, cz + rr * std::sin(an)}); } m.tube(c, .016f, 5, M_IRON); };
    for (float e : {-1.f, 1.f}) { std::vector<vec3> c; for (int q = 0; q <= 12; q++) { float t = q / 12.f; c.push_back({xm + e * mixf(1.72f, .20f, t), y, zh + .50f + .62f * t * t * (3 - 2 * t)}); } m.tube(c, .020f, 5, M_IRON); curl(xm + e * 1.46f, zh + .72f, .20f, e, e < 0 ? PI : 0, 1.3f); curl(xm + e * .95f, zh + .72f, .19f, -e, -PI / 2, 1.3f); curl(xm + e * .48f, zh + 1.24f, .20f, e, -PI / 2, 1.4f); for (int k = 0; k < 4; k++) { float x = xm + e * (1.80f - .11f * k); m.lathe({{.014f, 0}, {.012f, .16f}, {.030f, .20f}, {.018f, .27f}, {0, .36f}}, 6, {x, y, zh + .5f}, M_IRON); } }
    m.lathe({{.05f, 0}, {.17f, .05f}, {.19f, .10f}, {.14f, .14f}}, 6, {xm, y, zh + .92f}, M_IRON, 0, 2 * PI, false); m.lathe({{.27f, .62f}, {.30f, .66f}, {.16f, .82f}, {.08f, .86f}, {.07f, .92f}, {.10f, .95f}, {0, 1.06f}}, 6, {xm, y, zh + .92f}, M_IRON, 0, 2 * PI, false); m.tint = {236, 232, 214}; m.lathe({{.14f, .14f}, {.25f, .62f}}, 6, {xm, y, zh + .92f}, M_GLOBE, 0, 2 * PI, false); m.tint = BLK; for (int k = 0; k < 6; k++) { float q = k * PI / 3; m.cyl({xm + .145f * std::cos(q), y + .145f * std::sin(q), zh + 1.05f}, {xm + .258f * std::cos(q), y + .258f * std::sin(q), zh + 1.55f}, .012f, .012f, 5, M_IRON, false); } m.tint = {}; light(w, {xm, y, zh + 1.3f}, WARM, 900, 9);
}

// ---- the low stone pavilion that closes the alley between Hamilton and Hartley (seconds 1372 and 1380) ----
void pavilion(World& w) {
    auto& m = w.st; const float X = 110.45f, XB = 117.9f, Y0 = -144.45f, Y1 = -136.75f, Z = w.groundZ(108, -141) - .2f, ZC = 46.35f, ZP = 47.02f; const Mat L = M_LIMESTONE; const Tint T{250, 250, 252}, TD{226, 224, 222}, TS{208, 206, 204}; const float yc = -141.45f, r = .86f, zs = 44.45f;      // arch: centre, half width, springing
    m.frame({X, Y1, 0}, -PI / 2); const float LN = Y1 - Y0, zs0 = zs; auto U = [&](float yy) { return Y1 - yy; };           // u runs south along the front, the wall lies on +y
    const float ua = U(yc), w0 = U(-138.45f), w1 = U(-139.15f), d0 = U(-142.95f), d1 = U(-143.95f); m.tint = T; const int SK = 16;
    auto wall = [&](float u0, float u1, float z0, float z1) { if (u1 - u0 > .01f && z1 - z0 > .01f) m.quad({u0, 0, z0}, {u1, 0, z0}, {u1, 0, z1}, {u0, 0, z1}, L); };
    wall(0, w0, Z, ZC); wall(w0, w1, Z, 42.75f); wall(w0, w1, 44.35f, ZC); wall(w1, ua - r, Z, ZC); wall(ua + r, d0, Z, ZC); wall(d0, d1, 44.35f, ZC); wall(d1, LN, Z, ZC);
    { const int n = 14; vec3 pv{ua - r, 0, zs}; for (int k = 1; k <= n; k++) { float a = PI - PI * k / n; vec3 q{ua + r * std::cos(a), 0, zs + r * std::sin(a)}; m.quad(pv, q, {q.x, 0, ZC}, {pv.x, 0, ZC}, L); m.quad({pv.x, .22f, pv.z}, {q.x, .22f, q.z}, q, pv, L); pv = q; } std::vector<vec3> f{{ua - r, .22f, Z}, {ua + r, .22f, Z}}; for (int k = 0; k <= n; k++) { float a = PI * k / n; f.push_back({ua + r * std::cos(a), .22f, zs + r * std::sin(a)}); } m.tint = TD; m.poly(f, L); m.quad({ua - r, 0, Z}, {ua - r, .22f, Z}, {ua - r, .22f, zs}, {ua - r, 0, zs}, L); m.quad({ua + r, .22f, Z}, {ua + r, 0, Z}, {ua + r, 0, zs}, {ua + r, .22f, zs}, L);
      m.tint = T; for (int k = 0; k < n; k++) { float a0 = PI * k / n, a1 = PI * (k + 1) / n; auto P = [&](float a, float R, float yy) { return vec3{ua + R * std::cos(a), yy, zs + R * std::sin(a)}; }; m.quad(P(a1, r, -.06f), P(a1, r + .26f, -.06f), P(a0, r + .26f, -.06f), P(a0, r, -.06f), L); m.quad(P(a0, r + .26f, -.06f), P(a1, r + .26f, -.06f), P(a1, r + .26f, 0), P(a0, r + .26f, 0), L); m.quad(P(a1, r, -.06f), P(a0, r, -.06f), P(a0, r, .02f), P(a1, r, .02f), L); } m.box({ua - .13f, -.13f, zs + r - .03f}, {ua + .13f, .02f, zs + r + .36f}, L); }
    { halls::Ashlar A; A.proud = .024f; A.joint = .024f; A.len = 40; A.spread = 0; A.uneven = 0; A.seed = 5; std::vector<float> zs{40.6f}; for (int k = 6; k >= 0; k--) zs.push_back(45.29f - .62f * k); zs.push_back(ZC - .29f); const size_t v0 = m.v.size(); halls::ashlar(m, .01f, LN, zs, {{(w0 + w1) / 2, (w1 - w0) / 2, 42.75f, 44.35f}, {(d0 + d1) / 2, (d1 - d0) / 2, 40.0f, 44.35f}, {ua, r + .26f, 40.0f, zs0 + r + .26f, true}}, A, [](float, float, float h) { return Tint{uint8_t(240 + 12 * h), uint8_t(240 + 12 * h), uint8_t(244 + 11 * h)}; }); for (size_t i = v0; i < m.v.size(); i++) m.v[i].ex[1] = m.v[i].ex[3] = 0; m.tint = T; }      // the channelled courses of Hamilton run on across it (1380)
    m.tint = TS; m.box({-.02f, -.05f, Z}, {w0, .02f, 41.25f}, L, SK); m.box({w0, -.05f, Z}, {ua - r - .02f, .02f, 41.25f}, L, SK); m.box({ua + r + .02f, -.05f, Z}, {d0 - .02f, .02f, 41.25f}, L, SK);
    m.tint = T; m.box({w0 - .12f, -.05f, 42.63f}, {w1 + .12f, .06f, 42.75f}, L); m.box({w0, .20f, 42.75f}, {w1, .24f, 44.35f}, M_SASH); m.tint = {}; m.tint = {206, 142, 46}; m.box({w0 + .05f, .17f, 42.80f}, {w1 - .05f, .205f, 43.98f}, M_SIGN, 8); m.tint = {70, 58, 44}; m.box({w0 + .05f, .17f, 43.98f}, {w1 - .05f, .205f, 44.30f}, M_SIGN, 8); m.tint = {44, 40, 40}; for (float zz : {43.22f, 43.68f}) m.box({w0 + .04f, .14f, zz}, {w1 - .04f, .18f, zz + .035f}, M_SASH, 8); m.tint = T; for (float u : {w0, w1}) m.box({u - .01f, 0, 42.75f}, {u + .01f, .22f, 44.35f}, L); m.box({w0, 0, 44.33f}, {w1, .22f, 44.36f}, L);
    m.tint = {52, 44, 42}; m.box({d0, .24f, Z}, {d1, .30f, 44.35f}, M_WOOD); m.tint = {190, 150, 50}; m.box({d0 + .27f, .215f, 42.35f}, {d1 - .27f, .245f, 43.0f}, M_SIGN, 8); m.tint = T; for (float u : {d0, d1}) m.box({u - .01f, 0, Z}, {u + .01f, .26f, 44.35f}, L); m.box({d0, 0, 44.33f}, {d1, .26f, 44.36f}, L); m.box({d0 - .15f, -.60f, Z}, {d1 + .15f, .02f, Z + .36f}, M_GRANITE, SK);
    m.tint = T; m.box({-.05f, -.03f, ZC - .28f}, {LN, .02f, ZC - .22f}, L); m.box({-.1f, -.10f, ZC}, {LN, .02f, ZC + .10f}, L); m.box({-.1f, -.24f, ZC + .10f}, {LN, .02f, ZC + .26f}, L); m.box({-.1f, -.30f, ZC + .26f}, {LN, .10f, ZC + .32f}, L); m.box({0, 0, ZC + .32f}, {LN, .35f, ZP - .1f}, L, SK); m.box({-.1f, -.06f, ZP - .1f}, {LN, .41f, ZP}, L);
    { const float a = ua - 2.05f, b = ua + 1.65f, c0 = ua - 1.1f, c1 = ua + .9f, h = .38f; for (int f = 0; f < 2; f++) { float yy = f ? .38f : -.03f; vec3 A{a, yy, ZP}, B{b, yy, ZP}, C{c1, yy, ZP + h}, D{c0, yy, ZP + h}; if (f) m.quad(B, A, D, C, L); else m.quad(A, B, C, D, L); } auto cap = [&](float u0, float z0, float u1, float z1) { m.quad({u0, -.09f, z0 + .06f}, {u1, -.09f, z1 + .06f}, {u1, .44f, z1 + .06f}, {u0, .44f, z0 + .06f}, L); m.quad({u0, -.09f, z0 - .03f}, {u1, -.09f, z1 - .03f}, {u1, -.09f, z1 + .06f}, {u0, -.09f, z0 + .06f}, L); m.quad({u1, .44f, z1 - .03f}, {u0, .44f, z0 - .03f}, {u0, .44f, z0 + .06f}, {u1, .44f, z1 + .06f}, L); }; cap(a, ZP, c0, ZP + h); cap(c0, ZP + h, c1, ZP + h); cap(c1, ZP + h, b, ZP); }
    m.frame({0, 0, 0}); m.tint = {120, 118, 114}; m.quad({X + .3f, Y0, 46.24f}, {XB, Y0, 46.24f}, {XB, Y1, 46.24f}, {X + .3f, Y1, 46.24f}, M_CONCRETE); m.tint = {200, 194, 186}; m.quad({XB, Y0, Z}, {XB, Y1, Z}, {XB, Y1, 46.6f}, {XB, Y0, 46.6f}, L); m.box({XB - .3f, Y0, 46.2f}, {XB + .02f, Y1, 46.62f}, L, SK); m.tint = {}; solid(w, {X, Y0}, {X, Y1}, Z, 46); solid(w, {XB, Y0}, {XB, Y1}, Z - 2, 46);
    // before it: bins
    for (int k = 0; k < 3; k++) w.put("trash_campus", {80.85f - .45f * k, -153.2f - .55f * k, w.groundZ(80.4f, -153.75f)}, 2.4f + k);      // before the hoops at the corner of the junipers (1392)
    for (int k = 0; k < 2; k++) w.put("trash_campus", {X - .55f, -140.15f - 2.75f * k, w.groundZ(X - .8f, -141)}, PI / 2);
}
// the lamps along Hamilton's south walk, nine metres apart (1336 and 1360)
void walkLamps(World& w) { for (float x : {51.04f, 60.0f, 69.0f}) { float z = w.groundZ(x, -144.65f); w.put("campus_lamp", {x, -144.65f, z}, 0, 0, 0, {}, 1, -1, 9); light(w, {x, -144.65f, z + 3.95f}, WARM, 2600, 15); w.lights.back().from = .0135f; } }
// white tapering flagpoles, 7.8 m: at the corner of Hamilton's lawn (1336) and at the north-east corner of South Field (1340)
void poles(World& w) { auto& m = w.st; for (vec2 q : {vec2{53.6f, -145.8f}, vec2{39.8f, -129.95f}}) { float z = w.groundZ(q.x, q.y); m.frame({q.x, q.y, z}); m.tint = {158, 161, 166}; m.lathe({{.16f, -.05f}, {.16f, .04f}, {.12f, .10f}, {.085f, .12f}, {.082f, 2.6f}, {.045f, 7.62f}, {.06f, 7.64f}, {.03f, 7.68f}}, 16, {0, 0, 0}, M_PAINT); m.sphere({0, 0, 7.76f}, {.085f, .085f, .085f}, 12, M_PAINT); m.tint = {150, 152, 154}; m.box({.06f, -.03f, 1.15f}, {.12f, .03f, 1.30f}, M_IRON); m.cyl({.10f, 0, 1.2f}, {.075f, 0, 7.6f}, .006f, .006f, 4, M_IRON, false); m.frame({0, 0, 0}); m.tint = {}; for (int k = 0; k < 4; k++) { float a = k * PI / 2; solid(w, {q.x + .12f * std::cos(a), q.y + .12f * std::sin(a)}, {q.x + .12f * std::cos(a + PI / 2), q.y + .12f * std::sin(a + PI / 2)}, z, z + 2.5f); } } }
// three white poles with the university's pale blue flags hanging in folds, in the bed east of South Lawn (sept 22 and 472: places from both, tops 8 m over the walk)
void flagRow(World& w) {
    auto& m = w.st; const float top = 48.08f; int s = 0;
    for (vec2 q : {vec2{50.7f, -162.5f}, vec2{50.75f, -166.55f}, vec2{50.7f, -170.4f}}) {
        const float z = w.groundZ(q.x, q.y), h = top - z; m.frame({q.x, q.y, z}); m.tint = {172, 174, 176};
        m.lathe({{.19f, -.05f}, {.19f, .04f}, {.13f, .10f}, {.095f, .12f}, {.09f, h * .34f}, {.05f, h - .20f}, {.065f, h - .18f}, {.03f, h - .14f}}, 14, {0, 0, 0}, M_PAINT); m.sphere({0, 0, h - .07f}, {.075f, .075f, .075f}, 10, M_PAINT);
        m.tint = {150, 152, 154}; m.box({.07f, -.03f, 1.25f}, {.13f, .03f, 1.40f}, M_IRON); m.cyl({.10f, 0, 1.3f}, {.075f, 0, h - .25f}, .006f, .006f, 4, M_IRON, false);
        // the free end sinks and swings in under the halyard, the cloth falls in deep folds from the upper corner
        m.frame({q.x, q.y, 0}, .92f + .16f * float(s)); const int R = 14, C = 14; vec3 p[R + 1][C + 1];
        for (int r = 0; r <= R; r++) for (int c = 0; c <= C; c++) { const float v = float(r) / R, u = float(c) / C, sw = .82f - .10f * s; p[r][c] = {.09f + sw * u * (.42f + .58f * std::min(1.f, v * 1.5f)) * (1 - .35f * std::max(0.f, v - .55f)), (.02f + .10f * std::min(1.f, u * 3)) * std::sin(u * 12.5f + v * 1.4f + s), top - .62f - 1.55f * v - (.95f - .12f * s) * std::pow(u, .85f) * (1 - .18f * v)}; }
        for (int r = 0; r < R; r++) for (int c = 0; c < C; c++) { const bool seam = r == 0 || r == R - 1, mark = std::abs(r - 7) < 3 && std::abs(c - 7) < 2; m.tint = mark ? Tint{190, 202, 216} : seam ? Tint{82, 126, 176} : Tint{90, 138, 192}; m.quad(p[r + 1][c], p[r + 1][c + 1], p[r][c + 1], p[r][c], M_FABRIC); }
        m.frame({0, 0, 0}); m.tint = {}; for (int k = 0; k < 4; k++) { const float a = k * PI / 2; solid(w, {q.x + .12f * std::cos(a), q.y + .12f * std::sin(a)}, {q.x + .12f * std::cos(a + PI / 2), q.y + .12f * std::sin(a + PI / 2)}, z, z + 2.5f); } s++;
    }
}
// maroon board on two short posts at the corner of the hedge, for people coming down the steps by Hamilton (1316)
void build(World& w) { protos(w); cornerPlants(w); steelRamp(w); walkLamps(w); poles(w); flagRow(w); amringe(w); court(w); forecourt(w); gate114(w, 44.2f, 49.4f, 41.4f, 55.0f, true); gate114(w, -50.7f, -45.5f, -54.45f, -42.6f, false); pavilion(w); }
}  // namespace
static Own reg({}, build, 1), late({}, [](World& w) { cornerBed(w); hamiltonBed(w); }, 2);
