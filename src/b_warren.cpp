// Warren Hall on Amsterdam Avenue at 115th Street (BIN 1085710), 1999: a low front of purple brick with one great window under a flat arch, behind it a tower of brick in a pale grid
// with a storey of louvres under a barrel roof, a blank stair tower to the north and a glazed stair to the south. Measured on its walls: avenue in sept 740 s, north side in tour 1042 s,
// south-west corner in drone1 20 s, the avenue down to its foot in tour 1038 s. The foot on 115th Street and the east side below the roofs are guessed.
#include "frontkit.h"
#include "blocks.h"
using namespace fk;
namespace {
const Mat B = M_BRICK_HALL, S = M_LIMESTONE; const Tint BR{195, 206, 220}, GR{222, 206, 202}, ST{226, 218, 210}, MT{142, 162, 170}, RF{164, 184, 188}, LV{74, 80, 88}, SASH{214, 218, 216}, FRZ{84, 92, 92};
const float XW = 148.38f, XE = 178.3f, X0 = 154.3f, YS = -181.64f, Y0 = -174.04f, YN = -151.28f, ZR = 64.84f, ZP = 65.75f, ZL = 77.4f, ZE = 80.35f, ZT = 86.1f, TX0 = 158.42f, TX1 = 168.97f, TY = -160.59f;
void parts(World& w) {
    part(w, "wr_win", 3, 34, 110, 560, [](Kit& k, int l) { k.useInst = 1; const Kit::P L{-1, 0}, R{1, 0}, D{-1, 0}, T{1, 0}; const float y = -.045f; const int sk = l ? 15 : 12;      // two tall lights over two low hoppers, white frame
        k.bx(L, {-1, .07f}, D, T, y, .05f, M_SASH, l ? 15 : 13); k.bx({1, -.07f}, R, D, T, y, .05f, M_SASH, l ? 15 : 14); k.bx({-1, .07f}, {1, -.07f}, D, {-1, .08f}, y, .05f, M_SASH, l ? 15 : 11); k.bx({-1, .07f}, {1, -.07f}, {1, -.07f}, T, y, .05f, M_SASH, 15); k.bx({0, -.06f}, {0, .06f}, {-1, .08f}, {1, -.07f}, y, .02f, M_SASH, sk); if (l < 2) k.bx({-1, .07f}, {1, -.07f}, {-.44f, -.05f}, {-.44f, .05f}, y, .02f, M_SASH, l ? 15 : 3);
        k.useInst = 0; k.q4({L, .02f, D}, {R, .02f, D}, {R, .02f, T}, {L, .02f, T}, {0, -1, 0}, M_GLASS); });
}
void vert(Front& F, float x, float z0, float z1, float hw = .09f) { F.box(x - hw, x + hw, -.03f, .01f, z0, z1, S, GR, 8 | 48); }
void hori(Front& F, float x0, float x1, float z, float hh = .09f) { F.box(x0, x1, -.035f, .01f, z - hh, z + hh, S, GR, 8); }
void windows(Front& F, const std::vector<Op>& o) { for (auto& p : o) F.win("wr_win", p, .12f, SASH); }
// storey of louvres, posts at the grid lines, eave over it
void louvres(Front& F, const std::vector<float>& P) {
    const float L = F.len(); F.box(0, L, .10f, .14f, ZL, ZE, M_PAINT, LV, 8 | 48); for (float x : P) F.box(x - .33f, x + .33f, -.03f, .12f, ZL, ZE, M_PAINT, MT, 8 | 48); F.box(0, L, -.05f, .12f, ZL - .14f, ZL + .14f, M_PAINT, MT, 8); F.box(-.1f, L + .1f, -.18f, .12f, ZE, ZE + .32f, M_PAINT, MT, 8);
    for (int k = 0; k < 6; k++) F.box(.1f, L - .1f, .03f, .11f, ZL + .36f + k * .44f, ZL + .42f + k * .44f, M_PAINT, {58, 64, 72}, 3 | 8);
}
// the tower's west, south or east side above the low roofs: windows between the grid lines
void tower(Front& F, const std::vector<float>& grid, const std::vector<vec2>& cols, float z0) {
    const float L = F.len(); std::vector<Op> o; for (vec2 t : {vec2{64.98f, 67.3f}, vec2{69.0f, 71.6f}, vec2{72.9f, 75.5f}}) for (auto& c : cols) o.push_back({c.x, c.y, t.x, t.y});
    F.wall(0, L, z0, ZL, o, B, BR, .18f); windows(F, o); for (float x : grid) vert(F, x, ZR, ZL - .1f); for (float x : {.09f, L - .09f}) vert(F, x, ZR, ZL - .1f); for (float z : {68.4f, 72.3f, 76.2f}) hori(F, 0, L, z); F.aged(o, ZL, .35f, {126, 112, 108}); louvres(F, grid);
}
// top of the low wing: a pale edge over a dark frieze
void crown(World& w, const std::vector<vec2>& P) { MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = FRZ; m.sweep(P, false, {{.02f, ZR - .12f}, {.10f, ZR - .1f}, {.12f, ZR + .46f}}, 0, M_PAINT); m.tint = ST; m.sweep(P, false, {{.12f, ZR + .46f}, {.52f, ZR + .52f}, {.55f, ZP}, {-.35f, ZP + .04f}, {-.35f, ZR}}, 0, S); m.tint = {}; }
void avenue(World& w) {
    Front F(w, {XW, -154.15f}, {XW, YS}, ZP); const float L = F.len(), zg = std::min(F.ground(0), F.ground(L)) - .5f, a = 9.3f, c = 15.1f; std::vector<Op> top, mid, big, foot;      // a..c: the middle bay, brick down to the pavement
    for (vec2 q : {vec2{2.45f, 5.15f}, {7.15f, 9.95f}, {11.95f, 14.65f}, {16.65f, 19.25f}, {21.25f, 23.95f}, {25.8f, 26.3f}}) top.push_back({(q.x + q.y) / 2, std::max(.5f, (q.y - q.x) / 2), 60.6f, 63.1f}); for (float x : {4.05f, 18.6f, 22.f, 26.1f}) for (vec2 z : {vec2{46.45f, 48.7f}, vec2{51.2f, 53.35f}, vec2{56.f, 58.f}}) if (x > 5 || z.x > 50) mid.push_back({x, .55f, z.x, z.y});
    for (float x : {8.75f, 13.75f}) big.push_back({x, 1.75f, 50.35f, 58.05f}); for (float x : {2.9f, 4.8f, 17.9f, 19.8f, 23.2f, 25.1f}) foot.push_back({x, .72f, std::max(41.7f, F.ground(x) + .7f), 43.5f}); const float gd = F.ground(12.2f); const Op door{12.2f, 1.7f, gd + .02f, gd + 2.9f}; std::vector<Op> up = top; add(up, mid); add(up, big);
    F.wall(0, L, 45.5f, ZR + .1f, up, B, BR, .24f); F.wall(0, a, zg, 45.5f, foot, S, ST, .3f, 0, .62f); F.wall(c, L, zg, 45.5f, foot, S, ST, .3f, 0, .62f); F.wall(a, c, zg, 45.5f, {door}, B, BR, .5f); windows(F, top); for (auto& p : mid) F.win("win_dh", p, .14f, SASH); for (auto& p : foot) F.win("win_fixed", p, .22f, {70, 74, 76});
    for (auto& p : big) { for (vec2 z : {vec2{50.35f, 51.25f}, vec2{51.25f, 53.3f}, vec2{53.3f, 55.0f}, vec2{55.3f, 56.05f}, vec2{56.05f, 58.05f}}) for (int s = -1; s < 2; s += 2) F.win("win_fixed", {p.x + s * .875f, .875f, z.x, z.y}, .16f, SASH); F.box(p.x - p.hw, p.x + p.hw, .02f, .2f, 55.0f, 55.3f, S, ST, 11); }
    for (vec2 q : {vec2{6.78f, .22f}, vec2{11.25f, .6f}, vec2{15.72f, .22f}}) F.box(q.x - q.y, q.x + q.y, -.10f, .02f, 50.1f, 58.2f, S, GR, 8 | 48); F.box(3.8f, 18.4f, -.62f, -.50f, 52.95f, 53.1f, M_PAINT, {48, 50, 52}, 0); for (float x : {4.2f, 11.25f, 18.0f}) F.box(x - .05f, x + .05f, -.52f, .02f, 52.98f, 53.07f, M_PAINT, {48, 50, 52});      // frame of the great window, a steel rail before it
    F.in(); { MeshBuilder& b = F.b; const int n = 10; auto at = [&](int k) { const float t = 2.f * k / n - 1; return vec2{11.4f + 6.2f * t, 58.36f + .78f * (1 - t * t)}; }; b.tint = {196, 200, 208}; std::vector<vec3> q; for (int k = 0; k <= n; k++) { const vec2 v = at(n - k); q.push_back({v.x, -.03f, v.y}); } b.poly(q, S); b.tint = GR;      // low panel in the shape of an arch over it
        for (int k = 0; k < n; k++) { const vec2 u = at(k), v = at(k + 1); b.quad({u.x, -.12f, u.y}, {v.x, -.12f, v.y}, {v.x, -.12f, v.y + .15f}, {u.x, -.12f, u.y + .15f}, S); b.quad({u.x, -.12f, u.y + .15f}, {v.x, -.12f, v.y + .15f}, {v.x, 0, v.y + .15f}, {u.x, 0, u.y + .15f}, S); b.quad({u.x, 0, u.y}, {v.x, 0, v.y}, {v.x, -.12f, v.y}, {u.x, -.12f, u.y}, S); } } F.out();
    F.box(3.8f, 19.4f, -.16f, .02f, 58.18f, 58.38f, S, GR, 8); for (float x : {3.9f, 19.3f}) F.box(x - .38f, x + .38f, -.26f, .02f, 58.2f, 59.05f, S, GR, 8);
    for (float x : {2.25f, 20.95f, 25.45f}) vert(F, x, 45.6f, ZR - .1f, .13f); for (float x : {6.78f, 11.25f, 15.72f}) vert(F, x, 60, ZR - .1f, .13f); for (float z : {46.1f, 50.2f}) hori(F, 0, L, z); for (vec2 q : {vec2{0, 6.6f}, vec2{15.9f, L}}) hori(F, q.x, q.y, 55.1f); hori(F, 0, L, 60.0f, .12f); hori(F, 0, L, 63.45f, .1f);
    for (vec2 e : {vec2{0, .62f}, vec2{L - 1.0f, L}}) F.box(e.x, e.y, -.05f, .02f, 45.5f, ZR - .1f, S, ST, 8 | 48); for (vec2 e : {vec2{0, a}, vec2{c, L}}) { F.band(45.4f, .24f, .12f, S, ST, e.x, e.y); F.band(44.45f, .14f, .05f, S, ST, e.x, e.y); }
    F.box(7.6f, 15.6f, -.10f, .02f, 48.9f, 49.5f, S, ST, 8); F.box(4.4f, 17.2f, -.9f, .02f, 48.3f, 48.48f, M_PAINT, MT, 8);      // plate and thin canopy over the entrance
    for (int s = -1; s < 2; s++) F.win("win_fixed", {door.x + s * 1.13f, .555f, gd + .06f, gd + 2.9f}, .42f, {70, 74, 76}); F.box(door.x - 2.1f, door.x + 2.1f, -1.2f, .02f, gd + 3.0f, gd + 3.2f, M_PAINT, MT, 8); std::vector<Op> d = top; add(d, mid); F.aged(d, ZR, .4f, {118, 104, 102});
}
void build(World& w) {
    Count cn(w, "Warren Hall"); Building* b = hero(w, 1085710); if (!b) return; b->hero = true; parts(w); blockParts(w); MeshBuilder& m = w.st; m.frame({0, 0, 0});
    m.tint = {128, 126, 128}; for (auto& s : b->surf) if (s.t == 'R' && s.p[0].z < 70) m.poly(s.p, M_CITYROOF); m.tint = {}; avenue(w); crown(w, {{XE, YS}, {163.22f, YS}, {163.22f, -178.54f}, {159.44f, -178.54f}, {159.44f, YS}, {XW, YS}, {XW, -154.15f}, {150.42f, -154.15f}, {150.42f, YN}, {X0, YN}});
    // 115th Street: brick over a pale foot
    auto street = [&](float x0, float x1, const std::vector<float>& c) { Front F(w, {x0, YS}, {x1, YS}, ZP); const float L = F.len(), zg = std::min(F.ground(0), F.ground(L)) - .5f; std::vector<Op> o, f; for (float x : c) { for (vec2 z : {vec2{46.45f, 48.7f}, vec2{51.2f, 53.7f}, vec2{55.9f, 58.4f}, vec2{60.5f, 63.f}}) o.push_back({x, 1.3f, z.x, z.y}); if (F.ground(x) < 41.6f) f.push_back({x, 1.2f, F.ground(x) + 1.1f, 43.5f}); }
        F.wall(0, L, 45.5f, ZR + .1f, o, B, BR, .22f); F.wall(0, L, zg, 45.5f, f, S, ST, .26f, 0, .62f); windows(F, o); for (auto& p : f) F.win("win_pair", p, .2f, {70, 74, 76}); F.band(45.4f, .24f, .12f, S, ST); F.band(44.45f, .14f, .05f, S, ST); for (float z : {46.1f, 50.2f, 55.1f, 60.f, 63.45f}) hori(F, 0, L, z); for (size_t k = 0; k <= c.size(); k++) vert(F, k == 0 ? c[0] - 2.35f : k == c.size() ? c.back() + 2.35f : (c[k - 1] + c[k]) / 2, 45.6f, ZR - .1f); if (x0 < XW + 1) F.box(0, 1.1f, -.05f, .02f, 45.5f, ZR - .1f, S, ST, 8 | 48); F.aged(o, ZR, .4f, {118, 104, 102}); };
    street(XW, 159.44f, {3.65f, 8.3f}); street(163.22f, 178.29f, {2.6f, 7.5f, 12.4f});
    auto plain = [&](vec2 a, vec2 c, float z0, float z1) { Front F(w, a, c, z1); F.wall(0, F.len(), z0, z1, {}, B, BR, 0); return F; };
    plain({159.44f, YS}, {159.44f, -178.54f}, 36, ZR + .1f); plain({163.22f, -178.54f}, {163.22f, YS}, 36, ZR + .1f); { Front F(w, {159.44f, -178.54f}, {163.22f, -178.54f}, ZP); std::vector<Op> o; for (int k = 0; k < 4; k++) o.push_back({1.89f, 1.5f, 46.9f + 4.6f * k, 50.6f + 4.6f * k}); F.wall(0, F.len(), 36, ZR + .1f, o, B, BR, .2f); for (auto& p : o) F.win("win_fixed", p, .1f, MT); }
    // the tower: west to the avenue, south to 115th Street with the glazed stair, east
    { Front F(w, {X0, YN}, {X0, Y0}, ZL); std::vector<vec2> c{{.95f, .55f}}; std::vector<float> g; for (int k = 0; k < 6; k++) c.push_back({3.46f + 3.08f * k, .98f}); c.push_back({21.75f, .55f}); for (int k = 0; k < 7; k++) g.push_back(1.92f + 3.08f * k); tower(F, g, c, ZR - .1f); F.box(0, F.len() + .5f, -.5f, .02f, 67.5f, 67.72f, M_PAINT, ST, 8); }
    { Front F(w, {X0, Y0}, {XE, Y0}, ZL); tower(F, {1.0f, 3.7f, 9.85f, 12.95f, 16.0f, 19.05f, 22.1f}, {{2.3f, .85f}, {11.4f, .85f}, {14.5f, .85f}, {17.5f, .85f}, {20.6f, .85f}}, ZR - .1f); F.box(-.5f, 5.f, -.5f, .02f, 67.5f, 67.72f, M_PAINT, ST, 8);
        const float a = 5.16f, c = 8.94f, p = 1.6f; F.in(); MeshBuilder& q = F.b; q.tint = MT; q.box({a, -p, 76.7f}, {c, 0, 77.15f}, M_PAINT, 8); q.box({a, -p, ZR}, {c, 0, ZR + .3f}, M_PAINT, 8); for (float x : {a, c - .14f}) q.box({x, -p, ZR + .3f}, {x + .14f, -p + .14f, 76.7f}, M_PAINT, 8 | 48); F.out();
        const vec2 P[4] = {{X0 + a, Y0}, {X0 + a, Y0 - p}, {X0 + c, Y0 - p}, {X0 + c, Y0}}; for (int s = 0; s < 3; s++) { Front G(w, P[s], P[s + 1], 77); const int n = s == 1 ? 2 : 1; for (int k = 0; k < 6; k++) for (int j = 0; j < n; j++) G.win("win_fixed", {G.len() * (j + .5f) / n, G.len() / n / 2, ZR + .3f + 1.927f * k, ZR + .3f + 1.927f * (k + 1)}, .03f, MT); } }
    { Front F(w, {XE, Y0}, {XE, YN}, ZL); std::vector<vec2> c; std::vector<float> g; for (int k = 0; k < 7; k++) { c.push_back({2.15f + 3.08f * k, .95f}); g.push_back(3.69f + 3.08f * k); } g.pop_back(); tower(F, g, c, ZR - .1f); F.wall(0, F.len(), 38, ZR - .1f, {}, B, BR, 0); } { Front F = plain({XE, YS}, {XE, Y0}, 38, ZR + .1f); crown(w, {{XE, Y0}, {XE, YS}}); }
    // north: blank in its grid, the stair tower flush with it
    plain({150.42f, YN}, {150.42f, -154.15f}, 41, ZR + .1f); plain({150.42f, -154.15f}, {XW, -154.15f}, 41, ZR + .1f); { Front F = plain({XE, YN}, {150.42f, YN}, 38, ZR); (void)F; }
    for (vec2 e : {vec2{XE, TX1}, vec2{TX0, X0}}) { Front F = plain({e.x, YN}, {e.y, YN}, ZR, ZL); const float L = F.len(); for (float z : {68.4f, 72.3f, 76.2f}) hori(F, 0, L, z); std::vector<float> g{.09f}; if (L > 6) { g.push_back(3.1f); g.push_back(6.2f); } else g.push_back(2.05f); for (float x : g) vert(F, x, ZR, ZL - .1f); louvres(F, g); }
    { Front F = plain({TX1, YN}, {TX0, YN}, ZR, ZT); for (float x : {.22f, 3.55f, 6.95f, 10.3f}) vert(F, x, ZR, ZT, .11f); for (float z : {68.4f, 72.3f, 76.35f, 80.45f, 85.4f}) hori(F, 0, F.len(), z, .1f); }
    { const vec2 P[4] = {{TX0, YN}, {TX0, TY}, {TX1, TY}, {TX1, YN}}; for (int s = 0; s < 3; s++) { Front F = plain(P[s], P[s + 1], ZE - .2f, ZT); const float L = F.len(); for (float z : {82.6f, 85.4f}) hori(F, 0, L, z, .1f); for (int k = 0; k < 4; k++) vert(F, clampf(L * k / 3, .1f, L - .1f), ZE, ZT, .1f); } boxW(w, {TX0 - .06f, TY - .06f, ZT}, {TX1 + .06f, YN + .06f, ZT + .12f}, S, GR, 16); boxW(w, {TX0 + .3f, TY + .3f, ZT + .12f}, {TX1 - .3f, YN - .3f, ZT + .14f}, M_CITYROOF, {128, 126, 128}, 31); }
    // barrel roof of sheet metal, open where the stair tower stands
    const float xm = (X0 + XE) / 2, R = (XE - X0) / 2 + .3f, z1 = ZE + .32f; auto top = [&](float x) { const float t = (x - xm) / R; return z1 + 2.75f * (1 - t * t); }; const float xs[] = {X0 - .3f, 155.5f, 156.9f, TX0, 161, 163.7f, 166.4f, TX1, 171.4f, 173.9f, 176.3f, XE + .3f};
    m.frame({0, 0, 0}); m.tint = RF; for (int k = 0; k + 1 < 12; k++) { const float a = xs[k], c = xs[k + 1], za = top(a), zc = top(c), ys = Y0 - .25f; const bool in = a > TX0 - .1f && c < TX1 + .1f; const float ye = in ? TY + .05f : YN + .18f; m.quad({a, ys, za}, {c, ys, zc}, {c, ye, zc}, {a, ye, za}, M_PAINT); m.quad({a, ys + .05f, z1 - .05f}, {c, ys + .05f, z1 - .05f}, {c, ys + .05f, zc}, {a, ys + .05f, za}, M_PAINT); if (!in) m.quad({c, ye - .05f, z1 - .05f}, {a, ye - .05f, z1 - .05f}, {a, ye - .05f, za}, {c, ye - .05f, zc}, M_PAINT); }
    m.tint = {140, 158, 162}; for (int k = 1; k < 11; k++) { const float x = xs[k]; const bool in = x > TX0 - .1f && x < TX1 + .1f; m.box({x - .03f, Y0 - .25f, top(x) - .02f}, {x + .03f, in ? TY : YN + .18f, top(x) + .06f}, M_PAINT, 16); } m.tint = {};
    boxW(w, {160.8f, -172.6f, 82.6f}, {162.6f, -171.8f, 83.5f}, M_PAINT, ST, 16);      // hatch
    for (float y : {-157.f, -163.f, -168.5f}) w.put("roof_vent", {151.4f, y, ZR}, 0);
}
Own reg({1085710}, build);
}
