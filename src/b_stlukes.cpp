// St Luke's Hospital (Mount Sinai Morningside), the tan brick buildings of 1954 to 1968 along Amsterdam Avenue and 113th and 114th Street: Clark and Stuyvesant, the tall service building (BIN 1084028)
// and the block north of 114th Street (1056036, 1056037). Volumes from the survey; storeys, windows, window bands and the plant on the roofs measured in the drone film (drone1, 152 and 154 s).
// The pavilions of Ernest Flagg east of them are in b_stlukes_pavilions.cpp.
#include "frontkit.h"
using namespace fk;
namespace {
const Tint BRK{193, 184, 181}, COPE{180, 172, 164}, GRAV{150, 138, 122}, PALE{206, 202, 192}, STEELW{198, 202, 200}, SASH{120, 122, 118}, SPAND{118, 108, 98}, DUCT{188, 190, 190}, BASE{150, 146, 138};
const Mat BM = M_BRICK_BUFF;
void parts(World& w) {
    if (w.proto("sl_win") >= 0) return; Mat F = M_SASH;
    part(w, "sl_win", 3, 34, 110, 560, [F](Kit& k, int l) { k.useInst = 1; const Kit::P L{-1, 0}, R{1, 0}, B{-1, 0}, T{1, 0}; const float y0 = -.045f; int sk = l ? 15 : 12;      // white frame: a narrow fixed light at the left, on the right a tall one over a low hopper
        k.bx(L, {-1, .06f}, B, T, y0, .05f, F, l ? 15 : 13); k.bx({1, -.06f}, R, B, T, y0, .05f, F, l ? 15 : 14); k.bx({-1, .06f}, {1, -.06f}, B, {-1, .07f}, y0, .05f, F, l ? 15 : 11); k.bx({-1, .06f}, {1, -.06f}, {1, -.06f}, T, y0, .05f, F, 15); k.bx({.02f, -.045f}, {.02f, .045f}, {-1, .07f}, {1, -.06f}, y0, .02f, F, sk); if (l < 2) k.bx({.02f, .045f}, {1, -.06f}, {-.42f, -.04f}, {-.42f, .04f}, y0, .02f, F, l ? 15 : 3);
        if (l < 2) { k.tint = {226, 222, 212}; k.useInst = 0; k.bx({-1, -.08f}, {1, .08f}, {-1, -.12f}, {-1, 0}, -.27f, .02f, M_LIMESTONE, 0); k.useInst = 1; k.tint = {255, 255, 255}; }
        k.useInst = 0; k.tint = {2, 1, 77}; k.q4({L, .02f, B}, {R, .02f, B}, {R, .02f, T}, {L, .02f, T}, {0, -1, 0}, M_GLASS); });
    part(w, "sl_sill", 2, 70, 240, 0, [](Kit& k, int l) { k.useInst = 1; k.bx({-1, -.06f}, {1, .06f}, {-1, -.10f}, {-1, 0}, -.05f, .16f, M_LIMESTONE, l ? 3 : 0); });
    solid(w, "sl_fan", 2, 60, 0, [](MeshBuilder& b, int l) { const int n = l ? 10 : 24; b.tint = {120, 92, 84}; b.lathe({{2.05f, 0}, {1.9f, .5f}, {1.95f, 1.25f}, {1.86f, 1.25f}, {1.8f, .5f}}, n, {0, 0, 0}, M_PAINT); b.tint = {40, 40, 42}; b.lathe({{0, .42f}, {1.82f, .42f}}, n, {0, 0, 0}, M_DARK); if (l) return; b.tint = {86, 84, 82}; for (int k = 0; k < 8; k++) { float a = k * PI / 4; vec3 u{std::cos(a), std::sin(a), 0}, v{-u.y, u.x, 0}; b.quad(u * .2f - v * .12f + vec3{0, 0, .82f}, u * 1.75f - v * .26f + vec3{0, 0, .82f}, u * 1.75f + v * .26f + vec3{0, 0, .98f}, u * .2f + v * .12f + vec3{0, 0, .92f}, M_PAINT); } b.cyl({0, 0, .4f}, {0, 0, 1.05f}, .28f, .28f, 8, M_PAINT); for (int k = 0; k < 3; k++) { float a = k * PI / 3; vec3 u{std::cos(a) * 1.9f, std::sin(a) * 1.9f, 1.2f}; b.cyl(u, {-u.x, -u.y, 1.2f}, .025f, .025f, 4, M_PAINT, false); } }, true, 2.2f);
}
struct Band { float c, hw, z0, z1; int lights; bool fins; };      // a band of windows several storeys high in one frame: c along the wall in world coordinates
struct Plan { std::vector<vec2> col; std::vector<float> head; float h = 1.88f; std::vector<Band> bands; std::vector<Op> extra; const char* win = "win_dh"; Tint sash = SASH; float below = 0; };      // col: centre and half width
float local(const Front& F, int s, float c) { return s == 0 ? c - F.f.o.x : s == 1 ? c - F.f.o.y : s == 2 ? F.f.o.x - c : F.f.o.y - c; }
// Wall of tan brick with its windows. The survey cuts a wall where the roof steps, so openings may run over the end of a face: each face draws the part it holds
void tan(World& w, const WallFace& q, const Plan& P, float low) {
    Front F(w, q); const int s = sideOf(q.f); const float L = F.len(), z0 = q.z0, z1 = q.z1; std::vector<Op> o, wins, strips; float gz = std::min(F.ground(0), F.ground(L));
    std::vector<std::pair<Op, Band>> B; for (auto& b : P.bands) { Op p{local(F, s, b.c), b.hw, b.z0, b.z1}; if (p.x + p.hw < .05f || p.x - p.hw > L - .05f || p.z0 > z1 - .6f || p.z1 < z0 + .6f) continue; B.push_back({p, b}); o.push_back(p); }
    auto place = [&](const Op& p) { if (p.x + p.hw < .02f || p.x - p.hw > L - .02f || p.z1 > z1 - .35f || p.z0 < z0 + .25f || p.z0 < gz + .5f) return; if ((p.x - p.hw < .1f && p.x < .2f) || (p.x + p.hw > L - .1f && p.x > L - .2f)) if (P.bands.empty()) return; for (auto& b : B) if (std::fabs(p.x - b.first.x) < p.hw + b.first.hw && p.z0 < b.first.z1 && p.z1 > b.first.z0) return; o.push_back(p); if (p.x >= 0 && p.x < L) wins.push_back(p); };
    for (float h : P.head) for (auto& c : P.col) place({local(F, s, c.x), c.y, h - P.h, h}); for (auto& e : P.extra) place({local(F, s, e.x), e.hw, e.z0, e.z1});
    if (z0 < low - 1) { F.wall(0, L, z0, low, o, M_GRANITE_PALE, BASE, .24f, 0, .62f); F.wall(0, L, low, z1, o, BM, BRK, .24f); F.band(low - .12f, .2f, .05f, M_LIMESTONE, PALE); } else F.wall(0, L, z0, z1, o, BM, BRK, .24f);
    for (auto& p : wins) { F.win(P.win, p, .16f, P.sash); if (P.win[0] == 'w') F.trim("sl_sill", p, PALE); }
    for (auto& e : B) { const Op& p = e.first; const Band& b = e.second; if (p.x < 0 || p.x >= L) continue; const float a = p.x - p.hw, c = p.x + p.hw, d = (c - a) / b.lights; int n = std::max(1, int(std::round((p.z1 - p.z0) / 3.66f))); const float st = (p.z1 - p.z0) / n;      // storeys inside the frame
        for (int k = 0; k < n; k++) { float t = p.z1 - k * st, u = t - std::min(2.15f, st - .9f); if (t < z0) break; if (u > z0) F.box(a, c, .17f, .22f, t - st, u, b.fins ? M_PAINT : M_PALESTONE, SPAND, 1 | 2 | 8 | 16); for (int j = 0; j < b.lights; j++) F.win("win_dh", {a + d * (j + .5f), d / 2 - (b.fins ? .06f : .03f), u, t}, .17f, SASH); }
        for (int j = 0; j <= b.lights; j++) { float x = a + d * j, hw = b.fins ? .075f : (j == 0 || j == b.lights) ? .07f : .05f; F.box(x - hw, x + hw, b.fins ? -.16f : -.03f, .2f, std::max(z0, p.z0), p.z1, b.fins ? M_PALESTONE : M_PAINT, PALE, 8 | 16 | 32); } F.box(a - .1f, c + .1f, b.fins ? -.17f : -.04f, .2f, p.z1 - .04f, p.z1 + .12f, M_PALESTONE, PALE); F.box(a - .1f, c + .1f, b.fins ? -.17f : -.04f, .2f, p.z0 - .14f, p.z0 + .02f, M_PALESTONE, PALE); }
}
// parapets with their coping on the free edges of the roofs, the roof itself lying .8 m lower
void lids(World& w, const Building& b, const std::vector<WallFace>& W, float zMin, float pale) {
    MeshBuilder& m = w.st; const float D = .8f; m.frame({0, 0, 0}); for (auto& s : b.surf) if (s.t == 'R') { std::vector<vec3> p = s.p; for (auto& v : p) v.z -= D; m.tint = p[0].z > pale ? Tint{212, 196, 174} : GRAV; m.poly(p, M_CITYROOF); }
    for (auto& q : W) { if (q.f.len < .25f || q.z1 < zMin) continue; Front F(w, q); const float L = F.len(); F.in(); m.tint = COPE; m.box({-.05f, -.06f, q.z1 - .1f}, {L + .05f, .34f, q.z1 + .02f}, M_PALESTONE, 0); m.tint = BRK; m.quad({L, .30f, q.z1 - D - .02f}, {0, .30f, q.z1 - D - .02f}, {0, .30f, q.z1 - .1f}, {L, .30f, q.z1 - .1f}, BM); F.out(); }
}
std::vector<float> heads(float top, float step, int n) { std::vector<float> r; for (int k = 0; k < n; k++) r.push_back(top - k * step); return r; }
std::vector<vec2> even(float a, float b, float step, float hw) { std::vector<vec2> r; int n = std::max(1, int((b - a) / step)); for (int k = 0; k < n; k++) r.push_back({a + (b - a) * (k + .5f) / n, hw}); return r; }
void rail(World& w, const std::vector<vec3>& p) { w.st.tint = {170, 172, 172}; w.st.railing(p, 1.05f, M_PAINT, 1.8f); w.st.tint = {}; }
void duct(World& w, const std::vector<vec3>& c, float hw, float h, Tint t) {      // square sheet-metal duct along a line of points
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = t; std::vector<vec3> n; for (size_t k = 0; k < c.size(); k++) { vec3 a = k ? normalize(c[k] - c[k - 1]) : normalize(c[1] - c[0]), d = k + 1 < c.size() ? normalize(c[k + 1] - c[k]) : a; vec3 u = normalize(a + d); n.push_back(normalize(vec3{u.y, -u.x, 0})); }
    for (size_t k = 0; k + 1 < c.size(); k++) { vec3 A = c[k] - n[k] * hw, B = c[k] + n[k] * hw, C = c[k + 1] + n[k + 1] * hw, E = c[k + 1] - n[k + 1] * hw, u{0, 0, h}; b.quad(B, C, C + u, B + u, M_PAINT); b.quad(E, A, A + u, E + u, M_PAINT); b.quad(B + u, C + u, E + u, A + u, M_PAINT); b.quad(A, E, C, B, M_PAINT); } vec3 u{0, 0, h}; b.quad(c[0] - n[0] * hw, c[0] + n[0] * hw, c[0] + n[0] * hw + u, c[0] - n[0] * hw + u, M_PAINT); size_t z = c.size() - 1; b.quad(c[z] + n[z] * hw, c[z] - n[z] * hw, c[z] - n[z] * hw + u, c[z] + n[z] * hw + u, M_PAINT); b.tint = {};
}
Building only(const Building& b, const std::function<bool(vec3)>& keep) { Building c = b; c.surf.clear(); for (auto& s : b.surf) { vec3 m{0, 0, 0}; for (auto& p : s.p) m += p; m = m * (1.f / s.p.size()); if (keep(m)) c.surf.push_back(s); } return c; }
void south(World& w) {
    Building* b0 = hero(w, 1084028); if (!b0) return; b0->hero = true; Building b = only(*b0, [](vec3 c) { return !(c.x > 210.95f && c.y < -301.75f && !(c.x < 217.6f && c.y < -328.5f)); });
    std::vector<WallFace> W = wallFaces(b); const std::vector<float> H = heads(69.2f, 3.66f, 9), S = heads(84.05f, 3.66f, 13); const float hw = .75f;
    for (auto& q : W) { const int s = sideOf(q.f); const float p = s & 1 ? q.f.o.x : q.f.o.y; const bool ns = !(s & 1); Plan P; P.head = q.f.o.x > 184 && q.z1 > 80 ? S : H; auto is = [&](int side, float at) { return s == side && std::fabs(p - at) < .6f; }; const float cx = q.f.o.x + std::cos(q.f.yaw) * q.f.len / 2, cy = q.f.o.y + std::sin(q.f.yaw) * q.f.len / 2; float low = 0; WallFace f = q; if (f.z0 > 41) f.z0 -= .8f;
        if (is(2, -280.1f) && cx < 172) { P.col = {{160.97f, hw}, {164.6f, hw}, {168.3f, hw}}; P.head = heads(69.3f, 3.65f, 5); for (float x : {160.95f, 164.6f, 168.3f}) P.bands.push_back({x, 1.2f, 41.7f, 51.05f, 3, false}); low = 40.2f; }
        else if (is(3, 157.7f) && cy > -304) { P.col = {{-284.75f, 1.05f}, {-288.45f, .59f}, {-290.3f, .59f}, {-292.2f, .59f}, {-295.25f, .59f}, {-297.15f, .59f}, {-300.3f, .59f}, {-302.15f, .59f}}; }
        else if (is(2, -303.2f) && cx < 158) P.col = {{154.8f, .63f}, {151.55f, .63f}};
        else if (is(3, 148)) { P.col = {{-307.f, .68f}, {-311.f, .68f}, {-315.1f, .68f}}; P.head = heads(69.4f, 3.65f, 4); for (float y : {-307.f, -311.05f, -315.2f}) P.bands.push_back({y, 1.15f, 41.3f, 54.8f, 2, false}); low = 40.6f; }
        else if (is(0, -318.1f) && cx < 157) P.col = {{151.55f, .63f}, {154.8f, .63f}};
        else if (is(3, 150.35f)) { P.head = {40.15f}; P.h = 2.2f; if (cy > -304) { P.bands.push_back({-293.38f, 8.53f, 41.55f, 51.2f, 13, true}); P.col = {{-286.3f, .95f}, {-289.7f, 1.15f}, {-293.5f, 1.2f}, {-297.3f, 1.2f}, {-300.8f, 1.05f}}; } else { P.bands.push_back({-328.9f, 8.1f, 41.5f, 50.9f, 12, true}); P.col = {{-321.5f, 1.05f}, {-325.f, 1.2f}, {-328.8f, 1.2f}, {-332.6f, 1.2f}, {-336.f, .95f}}; } P.win = "win_pair"; }
        else if (is(2, -282.4f) && cx < 158) { P.bands.push_back({154.87f, 1.85f, 41.8f, 51.2f, 3, false}); P.head = {}; }
        else if (is(0, -338.7f) && cx < 158) { P.bands.push_back({153.9f, 1.85f, 41.8f, 51.2f, 3, false}); P.head = {}; }
        else if (is(3, 157.3f)) P.col = {{-320.3f, .59f}, {-322.2f, .59f}, {-325.4f, .59f}, {-327.3f, .59f}, {-330.4f, .59f}, {-332.3f, .59f}, {-334.2f, .59f}, {-338.f, 1.05f}};
        else if (is(0, -341.4f) && cx < 172) { P.col = {{160.3f, hw}, {164.f, hw}, {167.7f, hw}}; P.head = heads(69.3f, 3.65f, 5); for (float x : {160.3f, 164.f, 167.7f}) P.bands.push_back({x, 1.2f, 41.7f, 51.05f, 3, false}); low = 40.2f; }
        else if (is(3, 162.4f)) { P.col = {{-287.4f, .4f}, {-291.2f, .4f}, {-292.8f, .4f}}; P.head = {73.9f}; P.h = 1.4f; }
        else if (is(2, -303.2f) && cx < 172) { P.extra = {{161.6f, .42f, 75.2f, 76.85f}, {161.9f, .55f, 72.6f, 74.3f}}; P.head = {}; }
        else if (is(3, 185.5f)) { P.col = {{-285.15f, .85f}, {-288.55f, .85f}, {-291.4f, .85f}, {-294.75f, .85f}, {-299.3f, .85f}}; for (float y : {-288.55f, -291.4f, -294.75f}) P.bands.push_back({y, .85f, 47.f, 76.75f, 1, false}); P.bands.push_back({-297.5f, 3.8f, 91.5f, 93.6f, 5, false}); P.extra = {{-299.35f, .6f, 86.6f, 88.1f}}; }
        else if (is(2, -280.f)) { P.col = {{213.2f, .93f}, {209.35f, .93f}, {206.15f, .93f}, {201.6f, .93f}, {199.05f, .93f}, {195.1f, .93f}, {192.05f, .93f}, {187.9f, .93f}}; for (float x : {209.35f, 206.15f, 201.6f, 199.05f, 195.1f, 192.05f}) P.bands.push_back({x, .93f, 46.5f, 76.8f, 1, false}); low = 43.5f; }
        else if (is(1, 217.5f) && q.z1 > 80) P.col = {{-283.f, .8f}, {-289.5f, .8f}, {-293.5f, .8f}};
        else if (is(0, -341.5f)) { P.col = even(190.4f, 217.3f, 3.8f, 1.1f); P.win = "win_pair"; P.head = heads(66.1f, 3.66f, 8); low = 42.3f; }      // Stuyvesant, 113th Street
        else if (q.f.len > 3.2f) { const float a = ns ? std::min(q.f.o.x, 2 * cx - q.f.o.x) : std::min(q.f.o.y, 2 * cy - q.f.o.y); P.col = even(a + .3f, a + q.f.len - .3f, 3.7f, hw); if (q.z1 > 86.6f || (q.z1 > 74 && q.z0 > 70)) P.head = {}; }
        else P.head = {};
        tan(w, f, P, low); }
    boxW(w, {205.55f, -317.45f, 44}, {210.9f, -301.85f, 70.2f}, BM, BRK, 32); w.st.tint = GRAV; w.st.quad({205.55f, -317.45f, 70.21f}, {210.9f, -317.45f, 70.21f}, {210.9f, -301.85f, 70.21f}, {205.55f, -301.85f, 70.21f}, M_CITYROOF); w.st.tint = {};      // the link to the pavilions
    lids(w, b, W, 45, 74);
    // roof of the Clark building: head house of pale metal at the corner, green and white plant on the core, railings, a thin flue
    boxW(w, {157.9f, -283.3f, 70.6f}, {160.6f, -281.2f, 73.6f}, M_PAINT, {178, 184, 184}, 16); boxW(w, {160.6f, -283.4f, 70.6f}, {166.3f, -280.5f, 73.5f}, M_PLASTIC, {}, 63); boxW(w, {160.6f, -283.4f, 70.6f}, {166.5f, -280.3f, 73.6f}, BM, BRK, 16 | 32); boxW(w, {160.4f, -283.5f, 73.6f}, {166.7f, -280.1f, 73.75f}, M_PALESTONE, {206, 200, 178}, 0);
    rail(w, {{160.7f, -283.2f, 73.7f}, {166.4f, -283.2f, 73.7f}, {166.4f, -280.4f, 73.7f}, {160.7f, -280.4f, 73.7f}}); rail(w, {{162.6f, -302.8f, 74.95f}, {162.6f, -285.5f, 74.95f}, {171.0f, -285.5f, 74.95f}, {171.0f, -302.8f, 74.95f}});
    boxW(w, {162.9f, -310.6f, 78.3f}, {165.9f, -305.3f, 80.0f}, M_PAINT, {108, 146, 122}, 16 | 32); boxW(w, {163.05f, -310.4f, 78.3f}, {165.75f, -305.5f, 79.75f}, M_PAINT, {74, 96, 84}, 16); boxW(w, {166.5f, -308.f, 78.3f}, {168.2f, -306.2f, 79.6f}, M_PAINT, {104, 132, 116}, 16); boxW(w, {159.2f, -315.7f, 78.3f}, {159.9f, -315.f, 82.8f}, M_ALU, DUCT, 16);
    duct(w, {{156.6f, -305.f, 71.2f}, {151.f, -305.4f, 71.2f}, {149.6f, -306.8f, 71.2f}, {150.2f, -308.6f, 71.2f}, {153.6f, -308.8f, 71.2f}, {155.2f, -310.4f, 71.2f}, {155.4f, -314.f, 71.2f}, {156.9f, -314.6f, 73.2f}}, .5f, .8f, DUCT); w.put("ac_unit_roof", {152.6f, -312.6f, 70.9f}, 0); w.put("ac_unit_roof", {152.6f, -314.8f, 70.9f}, 0);
    // big grey air handlers on the wing between the towers
    for (float y0 : {-309.f, -317.f}) { boxW(w, {173.5f, y0, 74.4f}, {190.2f, y0 + 6.3f, 79.4f}, M_PAINT, {150, 162, 168}, 16); for (int k = 0; k < 16; k++) boxW(w, {173.4f + k * 1.05f, y0 - .05f, 79.4f}, {173.75f + k * 1.05f, y0 + 6.35f, 79.52f}, M_PAINT, {190, 198, 200}, 16); }
    boxW(w, {174.f, -302.9f, 74.4f}, {181.f, -299.f, 77.6f}, M_PAINT, {150, 162, 168}, 16);
    // service building: steel deck with cooling plant, two white ducts running to the tall flue at the south
    const Tint G{128, 140, 150}; boxW(w, {186.6f, -299.6f, 93.0f}, {214.f, -287.2f, 93.2f}, M_PAINT, G, 0); for (float x = 187; x < 214; x += 4.4f) for (float y : {-299.f, -287.6f}) boxW(w, {x, y, 91.f}, {x + .22f, y + .22f, 93.0f}, M_PAINT, G, 48);
    boxW(w, {207.5f, -296.f, 93.2f}, {212.5f, -289.5f, 96.8f}, M_PAINT, DUCT, 16); boxW(w, {198.5f, -296.f, 93.2f}, {204.5f, -289.f, 97.0f}, M_PAINT, {168, 166, 160}, 16); boxW(w, {199.f, -289.02f, 93.6f}, {204.f, -288.9f, 96.6f}, M_DARK, {}, 0); boxW(w, {187.f, -291.8f, 91.f}, {194.f, -288.f, 94.2f}, M_DARK, {}, 16); rail(w, {{187.f, -288.f, 94.2f}, {194.f, -288.f, 94.2f}, {194.f, -291.8f, 94.2f}, {187.f, -291.8f, 94.2f}, {187.f, -288.f, 94.2f}});
    duct(w, {{211.f, -291.f, 96.9f}, {206.f, -290.4f, 97.7f}, {199.f, -291.f, 97.7f}, {195.5f, -294.f, 97.5f}, {188.5f, -295.8f, 97.5f}, {187.4f, -299.8f, 99.6f}, {187.2f, -302.4f, 96.0f}}, .95f, 1.6f, {212, 214, 214}); duct(w, {{210.f, -295.5f, 96.9f}, {201.f, -295.5f, 97.8f}, {198.f, -298.f, 97.6f}, {189.6f, -299.6f, 97.6f}}, .8f, 1.4f, {206, 208, 208});
    boxW(w, {187.9f, -284.8f, 86.f}, {192.8f, -282.f, 88.5f}, M_PAINT, {226, 228, 226}, 16); for (int k = 0; k < 3; k++) for (float y : {-284.f, -282.8f}) w.st.tint = {40, 40, 42}, w.st.cyl({189.1f + k * 1.25f, y, 88.5f}, {189.1f + k * 1.25f, y, 88.62f}, .46f, .46f, 12, M_PAINT); w.st.tint = {};
    // two covered bridges over 114th Street
    struct Br { float x0, x1, y1, z0, z1; }; for (Br r : {Br{162.4f, 165.9f, -259.6f, 55.9f, 59.9f}, Br{177.2f, 181.0f, -252.3f, 49.1f, 52.9f}}) { boxW(w, {r.x0, -280.3f, r.z0}, {r.x1, r.y1, r.z0 + 1.05f}, M_PALESTONE, {150, 144, 132}, 12); boxW(w, {r.x0 + .08f, -280.3f, r.z0 + 1.05f}, {r.x1 - .08f, r.y1, r.z1 - .7f}, M_DARK, {}, 60); boxW(w, {r.x0, -280.3f, r.z1 - .7f}, {r.x1, r.y1, r.z1}, M_PALESTONE, {150, 144, 132}, 12);
        for (int s = 0; s < 2; s++) { Front F(w, s ? vec2{r.x1, -280.1f} : vec2{r.x0, r.y1}, s ? vec2{r.x1, r.y1} : vec2{r.x0, -280.1f}, r.z1); int n = int(F.len() / 1.5f); for (int k = 0; k < n; k++) F.win("win_fixed", {F.len() * (k + .5f) / n, F.len() / n / 2, r.z0 + 1.05f, r.z1 - .7f}, .02f, {150, 160, 156}); } }
    // canopy over the doors on the avenue, blue banner
    boxW(w, {143.8f, -315.6f, 41.0f}, {148.f, -306.2f, 41.35f}, M_ALU, {190, 194, 196}, 2); for (float y : {-315.2f, -306.6f}) boxW(w, {144.1f, y - .08f, 37.1f}, {144.26f, y + .08f, 41.f}, M_ALU, {170, 174, 176}, 48);
}
void north(World& w) {
    Building* b = hero(w, 1056036); if (!b) return; b->hero = true; std::vector<WallFace> W = wallFaces(*b); const std::vector<float> H = heads(73.85f, 3.62f, 9); const float YS[15] = {-256.85f, -253.2f, -249.65f, -245.95f, -242.3f, -238.65f, -235.f, -231.35f, -227.6f, -224.f, -220.35f, -216.6f, -212.85f, -209.35f, -205.6f};
    for (auto& q : W) { const int s = sideOf(q.f); const bool ns = !(s & 1); const float p = ns ? q.f.o.y : q.f.o.x, cx = q.f.o.x + std::cos(q.f.yaw) * q.f.len / 2, cy = q.f.o.y + std::sin(q.f.yaw) * q.f.len / 2; Plan P; P.head = H; P.h = 1.85f; P.win = "sl_win"; P.sash = {214, 216, 212}; WallFace f = q; if (f.z0 > 43) f.z0 -= .8f; float low = 0; const float a = ns ? std::min(q.f.o.x, 2 * cx - q.f.o.x) : std::min(q.f.o.y, 2 * cy - q.f.o.y);
        if (s == 3 && std::fabs(p - 150.8f) < .5f) { for (float y : YS) P.col.push_back({y, 1.02f}); low = 42.4f; for (float y : YS) P.extra.push_back({y, 1.1f, 38.9f, 41.2f}); P.head.resize(8); }
        else if (q.z1 > 77 && q.z0 > 70) P.head = {}; else if (q.f.len > 3.4f) { P.col = even(a + .2f, a + q.f.len - .2f, 3.66f, 1.02f); if (s == 0 && q.z0 < 42) low = 42.4f; } else P.head = {};
        tan(w, f, P, low); (void)cy; }
    lids(w, *b, W, 41, 76); Front F(w, {156.8f, -222.3f}, {156.8f, -235.f}, 84); for (int k = 0; k < 11; k++) F.put("win_louvre", 12.7f * (k + .5f) / 11, -.03f, 82.25f, .52f, 1.25f, {150, 154, 156}); F.box(-.1f, 12.8f, -.08f, .02f, 80.85f, 81.0f, M_PAINT, {150, 154, 156}); F.box(-.1f, 12.8f, -.08f, .02f, 83.5f, 83.65f, M_PAINT, {150, 154, 156});
    const Tint cr{160, 158, 152}; w.put("sl_fan", {161.6f, -227.2f, 81.6f}, 0); w.put("sl_fan", {161.6f, -232.f, 81.6f}, 0); boxW(w, {158.7f, -235.2f, 77.8f}, {164.7f, -224.f, 81.6f}, M_PAINT, {92, 88, 84}, 16); for (int k = 0; k < 8; k++) boxW(w, {158.62f, -235.28f, 78.1f + k * .42f}, {164.78f, -223.92f, 78.22f + k * .42f}, M_PAINT, cr, 16);
    boxW(w, {192.3f, -227.4f, 74.6f}, {208.2f, -207.7f, 80.6f}, M_PAINT, {168, 186, 196}, 16); for (int k = 0; k < 4; k++) w.put("sl_fan", {194.6f + k * 3.8f, -233.f, 78.8f}, 0, 0, 0, {}, .85f); boxW(w, {192.6f, -235.4f, 74.6f}, {208.f, -230.6f, 78.8f}, M_PAINT, {150, 152, 150}, 16); boxW(w, {175.f, -243.f, 80.2f}, {190.4f, -230.6f, 83.4f}, M_PAINT, {176, 190, 198}, 16);
    for (int k = 0; k < 5; k++) duct(w, {{203.6f + k * .95f, -257.f, 75.2f}, {203.6f + k * .95f, -241.f, 75.2f}}, .3f, .6f, {214, 216, 214}); for (float y : {-251.2f, -250.2f, -249.f}) w.put("ac_unit_roof", {155.4f, y, 74.7f}, PI / 2);
    // the lower part towards the rectory, limestone below and tan brick above, light courts inside
    Building* c = hero(w, 1056037); if (!c) return; c->hero = true; W = wallFaces(*c); for (auto& q : W) { const int s = sideOf(q.f); const bool ns = !(s & 1); const float cx = q.f.o.x + std::cos(q.f.yaw) * q.f.len / 2, cy = q.f.o.y + std::sin(q.f.yaw) * q.f.len / 2, a = ns ? std::min(q.f.o.x, 2 * cx - q.f.o.x) : std::min(q.f.o.y, 2 * cy - q.f.o.y); Plan P; if (q.f.len > 3) P.col = even(a + .3f, a + q.f.len - .3f, 2.9f, .62f); P.head = heads(59.2f, 3.7f, 6); P.h = 2.f; WallFace f = q; if (f.z0 > 43) f.z0 -= .8f; tan(w, f, P, s == 0 && q.z0 < 42 ? 43.4f : 0); (void)cy; } lids(w, *c, W, 41, 50);
}
void build(World& w) { fk::Count cn(w, "St Luke's wings"); parts(w); south(w); north(w); }
Own reg({1084028, 1056036, 1056037}, build);
}
