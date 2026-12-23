import re
p='src/b_earl.cpp'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert s.count(a)>=1,('missing',a[:80]); s=s.replace(a,b,n)
def cut(a,b,new):   # replace from marker a up to marker b
    global s
    i=s.index(a); j=s.index(b,i+1); s=s[:i]+new+s[j:]
sub('#include "campus.h"\n','#include "campus.h"\n#include "masonry.h"\n')
sub('''const Mat L = M_LIMESTONE, K = M_BRICK_HALL, C = M_COPPER, RF = M_PAINT, PC = M_LIMESTONE;      // PC: the copper of dome and lantern has weathered nearly white, the stone layer tinted green comes closest''',
'''const Mat L = M_MARBLE, K = M_BRICK_HALL, RF = M_PAINT, PC = M_LIMESTONE;      // L: the trim is much paler than the limestone of the other halls (4K drone film, 290 s). PC: the copper of dome and lantern has weathered nearly white, the stone layer tinted green comes closest''')
sub('D = .15f;      // arms, their ends, the cut corners, the pavilions, the antae and how far they stand out','D = .15f, RD = .10f;      // arms, their ends, the cut corners, the pavilions, the antae and how far they stand out, depth of the recesses between the piers')
cut('const float Z_S0 =','const float SL','const float Z_S0 = 50.24f, Z_H0 = 53.38f, Z_S1 = 55.24f, Z_H1 = 58.04f, Z_RG = 63.20f;       // sills and heads of the two storeys, ridge of arms and gables\n')
sub('const float SL = .378f;                                                                        // pitch of the gables','const float SL = .44f, SW = .37f;                                                              // pitch of the gables, of the wider one towards Broadway')
i=s.index('const Tint ST{'); j=s.index('\n',i); s=s[:i]+'const Tint ST{242, 234, 214}, STB{226, 219, 204}, STD{176, 168, 152}, BK{206, 172, 178}, BKD{182, 150, 156}, COR{204, 196, 180}, FRZ{226, 206, 172}, SASHC{196, 196, 190}, SASHB{70, 72, 70}, ROOF{122, 150, 146}, CURB{70, 66, 64}, DOME{238, 250, 236}, RIB{222, 238, 226}, RIM{128, 136, 124}, RIMD{84, 92, 84}, LANT{206, 230, 196}, BLIND{150, 182, 168}, GS{214, 208, 196};      // stone, basement, joints of it, brick, brick in shade, weathered cornices, frieze, frames, green copper roofs, bronze curb, pale weathered copper of the dome, blinds, granite of the steps'+s[j:]
cut('struct Bay {','typedef std::vector<vec2> Line;','''struct Bay { vec2 p; float ra, rb, hw; bool up; float bas; int kind; };                       // middle of the window on the wall, from there to the two ends of the recess (towards the smaller and the larger x or y), half width of the window, glazed above, half width of the basement window, 1 campus door 2 Broadway door 3 lintels that end beside the window
std::vector<Bay> bays() {
    std::vector<Bay> r{{{E + D, 0}, 1.40f, 1.40f, .80f, true, 0, 1}, {{W - D, 0}, 1.22f, 1.22f, .82f, false, 0, 2}};
    for (float s : {-1.f, 1.f}) { r.push_back({{E + D, s * 3.20f}, 1.13f, 1.13f, .82f, true, 0, 0}); r.push_back({{W - D, s * 3.16f}, 1.0f, 1.0f, .56f, false, .47f, 0});
        r.push_back({{15.50f, s * A}, 1.62f, 1.56f, .69f, true, .50f, 3}); r.push_back({{11.42f, s * A}, 1.62f, 1.36f, .69f, true, .50f, 3}); r.push_back({{-10.8f, s * A}, .98f, .98f, .66f, true, .50f, 3});
        for (float x : {-1.f, 1.f}) r.push_back({{x * (X1 + X2) / 2, s * (A + B) / 2}, 9, 9, .68f, false, .55f, 3});
        for (float x : {-3.2f, 0.f, 3.2f}) r.push_back({{x, s * BP}, x ? .89f : 1.2f, x ? .89f : 1.2f, x ? .67f : .82f, true, .50f, 0}); }
    return r;
}
''')
# ---- body: brick
cut('    { Line f = O; std::rotate(f.begin()','    // --- capital mould that runs','''    // --- brick: piers stand out between recessed bays, two storeys of windows in each. The cut corners lie in the plane of the recesses. N: outline with the recesses, piers: the parts of it that carry a base and a capital
    std::vector<Line> piers(1); auto turn = [&](vec2 a, vec2 c, bool open) { if (open) { piers.back().push_back(a); piers.back().push_back(c); piers.emplace_back(); } else { piers.back().push_back(a); piers.back().push_back(c); } }; Line N;
    for (size_t e = 0; e < O.size(); e++) {
        vec2 pa = O[e], pc = O[(e + 1) % O.size()], d = normalize(pc - pa), in{-d.y, d.x}; Face f = k.edge(pa, pc); if (f.len < .01f) continue; const bool cut = std::fabs(d.x) > .1f && std::fabs(d.y) > .1f, west = f.o.x < XC + W + .5f, axis = std::fabs(d.x) > .5f ? d.x < 0 : d.y < 0; const char* wn = std::fabs(f.o.y - YC) > B - .2f && f.len > 1.9f ? "win_dh6" : "win_dh";
        std::vector<std::pair<float, const Bay*>> h; for (auto& q : bs) if (on(f, q.p, .1f)) h.push_back({along(f, q.p), &q}); std::sort(h.begin(), h.end()); const float y0 = cut ? RD : 0, zb = Z_FL + .02f;
        N.push_back(pa); if (cut) { N.push_back(pa + in * RD); N.push_back(pc + in * RD); turn(pa, pa + in * RD, true); piers.back().push_back(pc + in * RD); for (float u : {0.f, 1.f}) { Face g = u > 0 ? k.edge(pc + in * RD, pc) : k.edge(pa, pa + in * RD); k.in(g, BK); b.wall(0, g.len, Z_FL, Z_AR, {}, 0, K); } } else { piers.back().push_back(pa); for (auto& q : h) { float ra = axis ? q.second->rb : q.second->ra, rb = axis ? q.second->ra : q.second->rb; vec2 a = pa + d * (q.first - ra), c = pa + d * (q.first + rb); turn(a, a + in * RD, true); piers.back().push_back(c + in * RD); piers.back().push_back(c); for (vec2 v : {a, a + in * RD, c + in * RD, c}) N.push_back(v); } }
        k.in(f, BK); if (f.len < .4f) { b.wall(0, f.len, Z_FL, Z_AR, {}, 0, K); b.tint = {}; continue; }
        mas::Wall w(b, K, BK, 0, f.len, zb, Z_AR, y0); w.rainZ = Z_AR; const float RV = .34f, bd = cut ? 0 : RD; if (cut) w.cornerL = w.cornerR = false;
        for (auto& hq : h) { const Bay& q = *hq.second; const float x = hq.first, a = q.hw + .02f; if (!cut) w.panel(x - (axis ? q.rb : q.ra), x + (axis ? q.ra : q.rb), zb, Z_AR, RD); if (q.kind == 1) w.leave(x - 1.36f, x + 1.36f, zb, 55.02f); else { w.open(x, q.hw, Z_S0, Z_H0, RV); w.rowlocks(x - a, x + a, 54.66f); w.rowlocks(x - a, x + a, 53.90f); } if (q.up) w.open(x, q.hw, Z_S1, Z_H1, RV); else w.panel(x - q.hw, x + q.hw, Z_S1, Z_H1, bd + .035f); }
        w.build();
        for (auto& hq : h) { const Bay& q = *hq.second; const float x = hq.first, Y = RD, x0 = x - (axis ? q.rb : q.ra), x1 = x + (axis ? q.ra : q.rb), a = q.hw + .02f; const bool full = q.kind != 3; auto bx = [&](float u0, float u1, float o, float z0, float z1, int skip = 8) { k.in(f, mas::vary(ST, uint32_t(z0 * 100 + u0 * 31), .02f)); size_t v0 = b.v.size(); b.box({u0, Y - o, z0}, {u1, Y + .10f, z1}, L, skip); k.joints(v0, 2.4f, z0); };
            // stone lintels and sills, from pier to pier in the fronts and pavilions, short blocks elsewhere; the tablet between the storeys
            if (full) { bx(x0, x1, .085f, Z_S1 - .25f, Z_S1, 8 | 3); bx(x0, x1, .022f, Z_H1, Z_AR + .02f, 8 | 3 | 32); } else { bx(x - q.hw - .11f, x + q.hw + .11f, .06f, Z_S1 - .26f, Z_S1); bx(x - q.hw - .18f, x + q.hw + .18f, .018f, Z_H1, Z_H1 + .27f); }
            if (q.kind != 1) { if (full) { bx(x0, x1, .085f, Z_S0 - .25f, Z_S0, 8 | 3); bx(x0, x1, .022f, Z_H0, Z_H0 + .29f, 8 | 3); } else { bx(x - q.hw - .11f, x + q.hw + .11f, .06f, Z_S0 - .24f, Z_S0); bx(x - q.hw - .18f, x + q.hw + .18f, .018f, Z_H0, Z_H0 + .30f); }
                bx(x - a, x + a, .028f, 54.01f, 54.66f); { const float c = a - .075f, o = Y - .028f, z0 = 54.085f, z1 = 54.585f, m = .018f; k.in(f, ST); b.quad({x - c + m, o - .026f, z0 + m}, {x + c - m, o - .026f, z0 + m}, {x + c - m, o - .026f, z1 - m}, {x - c + m, o - .026f, z1 - m}, L); vec3 e0[4] = {{x - c, o, z0}, {x + c, o, z0}, {x + c, o, z1}, {x - c, o, z1}}, e1[4] = {{x - c + m, o - .026f, z0 + m}, {x + c - m, o - .026f, z0 + m}, {x + c - m, o - .026f, z1 - m}, {x - c + m, o - .026f, z1 - m}}; for (int j = 0; j < 4; j++) b.quad(e0[j], e0[(j + 1) % 4], e1[(j + 1) % 4], e1[j], L); }
                window(k, f, x, Y + .29f, Z_S0, Z_H0, q.hw, r, wn, west); }
            if (q.up) window(k, f, x, Y + .29f, Z_S1, Z_H1, q.hw, r, wn, west);
            // room coolers that hang in the tops of some windows
            for (auto& c : std::array<vec3, 8>{{{15.50f, -1, 1}, {11.42f, -1, 1}, {8.035f, -1, 0}, {-3.2f, -1, 0}, {-10.8f, -1, 0}, {15.50f, 1, 1}, {8.035f, 1, 0}, {-8.035f, 1, 0}}}) if (std::fabs(q.p.x - c.x) < .02f && q.p.y * c.y > 0) k.put(f, "earl_ac", x - .02f, Y + .25f, (c.z > 0 ? Z_H1 : Z_H0) - .34f, 0, 0, {214, 218, 222}); }
        b.tint = {};
    }
    { Line t = piers.back(); piers.pop_back(); piers[0].insert(piers[0].begin(), t.begin(), t.end()); }       // the last pier runs on into the first
    // --- low stone base that follows piers and recesses, left open at the campus door
    { size_t i = 0; while (i < N.size() && !(std::fabs(N[i].x - (E + D - RD)) < .01f && std::fabs(N[i].y - 1.40f) < .02f)) i++; if (i == N.size()) { fprintf(stderr, "earl: no door in the base\\n"); i = 0; } Line f = N; std::rotate(f.begin(), f.begin() + long(i), f.end()); f.pop_back(); for (auto& q : piers) (void)q; k.sweep(f, false, {{.055f, Z_FL}, {.055f, Z_FL + .19f}, {.045f, Z_FL + .205f}, {.045f, Z_FL + .235f}, {.030f, Z_FL + .25f}, {.012f, Z_FL + .29f}, {.0f, Z_FL + .35f}, {-.3f, Z_FL + .352f}}, L, {214, 206, 182}, 1.4f, Z_FL); }
''')
sub('''    // --- capital mould that runs round piers and recesses, then''','''    // --- capitals of the piers, then''')
i=s.index('    k.sweep(N, true, {{-.01f, Z_CAP}'); j=s.index('\n',i)
s=s[:i]+'''    for (auto& q : piers) k.sweep(q, false, {{-.01f, Z_CAP}, {.035f, Z_CAP + .005f}, {.035f, Z_CAP + .17f}, {.05f, Z_CAP + .19f}, {.05f, Z_CAP + .24f}, {.09f, Z_CAP + .32f}, {.125f, Z_CAP + .36f}, {.125f, Z_AR - .015f}, {.02f, Z_AR}}, L, ST);'''+s[j:]
sub('k.sweep(P, true, {{-.32f, Z_AR}','k.sweep(P, true, {{-.42f, Z_AR}')
sub('k.in(f, stone ? ST : BK); size_t v0 = b.v.size(); b.wall(0, f.len, Z_FR, Z_CO + .1f, {}, 0, stone ? L : K); if (stone) k.joints(v0, 1.2f, Z_FR);','k.in(f, stone ? FRZ : BK); if (stone || f.len < .4f) { size_t v0 = b.v.size(); b.wall(0, f.len, Z_FR, Z_CO + .1f, {}, 0, stone ? L : K); if (stone) k.joints(v0, 1.2f, Z_FR); } else { mas::Wall w(b, K, BK, 0, f.len, Z_FR, Z_CO + .1f); w.rainZ = Z_CO + .15f; w.build(); }')
s=s.replace('k.put(f, "earl_tri", m + s * x, 0, Z_FR)','k.put(f, "earl_tri", m + s * x, 0, Z_FR, 0, 0, {232, 218, 190})')
# cornice in stone
cut('    const std::vector<Prof> bed{','// ---- gables','''    const std::vector<Prof> bed{{0, Z_CO}, {.06f, Z_CO + .01f}, {.07f, Z_CO + .06f}, {.12f, Z_CO + .12f}, {.13f, Z_CO + .17f}, {.46f, Z_CO + .175f}, {.46f, Z_CR - .02f}, {.49f, Z_CR}, {-.3f, Z_CR + .03f}};
    k.sweep(Q, true, bed, L, COR, 1.6f, Z_CO);
    // the gutter is cut into the top stones of the cornice, whose broad upper side shows pale from the air
    const std::vector<Prof> sima{{.44f, Z_CR - .005f}, {.49f, Z_CR}, {.50f, Z_CR + .04f}, {.53f, Z_CR + .11f}, {.575f, Z_CR + .155f}, {.58f, Z_EV}, {.56f, Z_EV + .012f}, {-.24f, Z_EV + .06f}, {-.24f, Z_EV - .1f}}; const float O58 = .58f;
    for (float s : {-1.f, 1.f}) { Line a{{W - O58, -A}, {-X1, -A}, {-X2, -B}, {-PV, -B}, {-PV, -BP - O58}}, c{{PV, -BP - O58}, {PV, -B}, {X2, -B}, {X1, -A}, {E, -A}, {E, -PY}, {PX + O58, -PY}}; if (s > 0) for (Line* z : {&a, &c}) { std::reverse(z->begin(), z->end()); for (auto& q : *z) q.y = -q.y; } k.sweep(a, false, sima, L, COR, 1.45f, Z_CR - .01f); k.sweep(c, false, sima, L, COR, 1.45f, Z_CR - .01f); }
}
''')
# gables and roofs
cut('void gable(','// ---- drum, dome and lantern','''void gable(Kit& k, vec2 c, float yaw, float hw, float depth, float sl, Tint tb) {              // c: middle of the wall face, hw: half width of the wall under it, depth: how far the coping stones run back
    MeshBuilder& b = k.b; Face f{{XC + c.x, YC + c.y, 0}, yaw, 0}; const float H = hw + .58f, O = .58f; auto Z = [&](float x, float h) { return h + (H - std::fabs(x)) * sl; };
    const std::vector<vec2> pr{{0, Z_CO - .05f}, {.06f, Z_CO}, {.07f, Z_CO + .06f}, {.12f, Z_CO + .12f}, {.13f, Z_CO + .17f}, {.46f, Z_CO + .175f}, {.46f, Z_CR - .02f}, {.49f, Z_CR}, {.50f, Z_CR + .04f}, {.53f, Z_CR + .11f}, {.575f, Z_CR + .155f}, {.58f, Z_EV}, {.56f, Z_EV + .02f}, {-depth, Z_EV + .05f}, {-depth, Z_EV - .15f}};
    for (size_t q = 0; q + 1 < pr.size(); q++) { k.in(f, COR); size_t v0 = b.v.size(); vec2 u = pr[q], v = pr[q + 1]; float xu = hw + std::max(.46f, u.x), xv = hw + std::max(.46f, v.x); if (q > 11) xu = xv = H;
        b.quad({-xu, -u.x, Z(xu, u.y)}, {0, -u.x, Z(0, u.y)}, {0, -v.x, Z(0, v.y)}, {-xv, -v.x, Z(xv, v.y)}, L); b.quad({0, -u.x, Z(0, u.y)}, {xu, -u.x, Z(xu, u.y)}, {xv, -v.x, Z(xv, v.y)}, {0, -v.x, Z(0, v.y)}, L); (void)v0; }
    for (float s : {-1.f, 1.f}) { k.in(f, COR); std::vector<vec3> e{{s * H, -O, Z_EV}, {s * H, depth, Z_EV + .04f}, {s * (H - .04f), depth, Z_CR}, {s * (H - .04f), -O + .05f, Z_CR}}; if (s < 0) std::reverse(e.begin(), e.end()); b.poly(e, L);
        // joints between the coping stones, on top and down the face
        k.in(f, STD); const int n = int(H / 1.25f); for (int j = 1; j <= n; j++) { float x = s * j * H / (n + .5f), e2 = .004f; b.quad({x - e2, -.555f, Z(x, Z_EV + .024f)}, {x + e2, -.555f, Z(x, Z_EV + .024f)}, {x + e2, depth, Z(x, Z_EV + .054f)}, {x - e2, depth, Z(x, Z_EV + .054f)}, M_PAINT); b.quad({x - e2, -.464f, Z(x, Z_CO + .18f)}, {x + e2, -.464f, Z(x, Z_CO + .18f)}, {x + e2, -.464f, Z(x, Z_CR - .02f)}, {x - e2, -.464f, Z(x, Z_CR - .02f)}, M_PAINT); } }
    // brick field with a second one standing before it; its courses are level, only its edges follow the slope
    { float zt = Z(0, Z_CO), xe = H - (Z_CR + .03f - Z_CO) / sl, zb = Z_CR + .02f, d = .62f, x2 = xe - d * 1.75f, z2 = zb + d * .42f, zt2 = z2 + x2 * sl; k.in(f, tb); auto field = [&](float y, float hx, float z0, float z1) { mas::Wall w(b, K, tb, -hx, hx, z0, z1, y); w.cornerL = w.cornerR = false; w.leave(std::vector<vec2>{{-hx - .1f, z0 - .1f * sl}, {0, z1 + .001f}, {-hx - .1f, z1 + .1f}}); w.leave(std::vector<vec2>{{hx + .1f, z0 - .1f * sl}, {hx + .1f, z1 + .1f}, {0, z1 + .001f}}); w.build(); }; field(0, xe, zb, zt); field(-.055f, x2, z2, zt2);
      k.in(f, BKD); b.quad({-x2, 0, z2}, {x2, 0, z2}, {x2, -.055f, z2}, {-x2, -.055f, z2}, K); for (float s : {-1.f, 1.f}) { vec3 p{s * x2, -.055f, z2}, q{0, -.055f, zt2}, u{0, .055f, 0}; if (s > 0) b.quad(p, p + u, q + u, q, K); else b.quad(p, q, q + u, p + u, K); } }
    b.tint = {};
}
// standing seams from the ridge to the eaves, their lower ends folded up
void slope(Kit& k, float x0, float x1, float ye, float zr, float ze, float s, float pitch, float yl = 0) {      // s: side of the ridge; yl: the seams stop here
    MeshBuilder& b = k.b; k.at(ROOF); vec3 a{x0, s * ye, ze}, d{x1, s * ye, ze}, e{x1, 0, zr}, g{x0, 0, zr}; if (s < 0) b.quad(a, d, e, g, RF); else b.quad(d, a, g, e, RF); if (yl <= 0) yl = ye - .06f; const float t = (zr - ze) / ye; int n = std::max(1, int((x1 - x0) / pitch));
    for (int j = 0; j <= n; j++) { float x = x0 + .06f + j * (x1 - x0 - .12f) / n; vec3 p{x, s * yl, zr - t * yl}, q{x, s * .04f, zr - t * .04f}, u{0, 0, .055f}, w1{.015f, 0, 0}; if (s > 0) std::swap(p, q); k.at({104, 130, 126}); b.quad(p + w1, q + w1, q + w1 + u, p + w1 + u, RF); b.quad(q - w1, p - w1, p - w1 + u, q - w1 + u, RF); k.at(ROOF); b.quad(p - w1 + u, p + w1 + u, q + w1 + u, q - w1 + u, RF); float y = s * yl; k.at({96, 120, 116}); b.box({x - .017f, y - .012f, zr - t * yl - .02f}, {x + .017f, y + .012f, zr - t * yl + .12f}, RF, 16); }
}
void roofs(Kit& k) {
    MeshBuilder& b = k.b; gable(k, {W, 0}, -PI / 2, A, .22f, SW, BK); gable(k, {0, -BP}, 0, PV, BP - B + .02f, SL, BK); gable(k, {0, BP}, PI, PV, BP - B + .02f, SL, BK); gable(k, {PX, 0}, PI / 2, PY, .24f, SL, BK);
    // one ridge from the attic to each gable; behind the narrower gable of the porch the seams end higher
    const float zr = Z_RG - .06f, xa = X1 - .1f, xm = 18.05f, xb = PX - .22f, ye = 5.62f, ze = zr - ye * SL, yw = 6.10f, zw = zr - yw * SW;
    for (float s : {-1.f, 1.f}) { slope(k, xa, xm, ye, zr, ze, s, .40f); slope(k, xm, xb, ye - .25f, zr, zr - (ye - .25f) * SL, s, .40f, 5.02f); slope(k, W + .20f, -xa, yw, zr, zw, s, .40f);
        k.at(ROOF); b.box({xa, std::min(s * ye, s * 6.14f), ze - .06f}, {xm, std::max(s * ye, s * 6.14f), ze + .0f}, RF, 16); b.box({W + .2f, std::min(s * (yw - .02f), s * yw), Z_EV}, {-xa, std::max(s * (yw - .02f), s * yw), zw + .01f}, RF, 48); b.box({W + .2f, std::min(s * yw, s * 6.14f), Z_EV}, {-xa, std::max(s * yw, s * 6.14f), Z_EV + .09f}, RF, 16);
        // stepped flashing where the roof meets the attic, a hatch near the eaves
        k.at({78, 74, 70}); for (int q = 0; q < 19; q++) { float y0 = s * (.05f + q * .31f), y1 = s * (.05f + (q + 1) * .31f), z1 = zr - (.05f + q * .31f) * SL + .20f; b.box({X1 - .01f, std::min(y0, y1), z1 - .36f}, {X1 + .014f, std::max(y0, y1), z1}, RF, 8); }
        k.at({116, 144, 140}); { float y = 5.18f, z = zr - y * SL; b.box({16.58f, s * y - .26f, z - .16f}, {17.10f, s * y + .26f, z + .13f}, RF, 16); } }
    k.at({120, 148, 144}); b.cyl({xa, 0, zr + .03f}, {xb, 0, zr + .03f}, .045f, .045f, 8, RF, false);
    // ventilator astride the ridge: dark louvred body under a small copper roof, two short stacks behind it
    { const float x0 = 12.80f, x1 = 15.16f, zt = 64.0f, h = 1.10f, zl = 63.56f; k.at({52, 48, 46}); b.box({x0 + .30f, -.78f, 62.6f}, {x1 - .30f, .78f, 63.82f}, RF, 16 | 32); for (int j = 0; j < 4; j++) for (float s : {-1.f, 1.f}) b.box({x0 + .30f, std::min(s * .78f, s * .81f), 63.12f + j * .12f}, {x1 - .30f, std::max(s * .78f, s * .81f), 63.17f + j * .12f}, RF);
      for (float s : {-1.f, 1.f}) { Kit t(k.w); slope(t, x0, x1, h, zt, zl, s, .46f); k.at({60, 54, 52}); vec3 a{x0, s * h, zl - .03f}, d{x1, s * h, zl - .03f}, e{x1, 0, zt - .03f}, g{x0, 0, zt - .03f}; if (s < 0) b.quad(d, a, g, e, RF); else b.quad(a, d, e, g, RF); b.box({x0, s * h - .012f, zl - .10f}, {x1, s * h + .012f, zl + .005f}, RF); for (float x : {x0, x1}) { vec3 p{x, s * h, zl - .10f}, q{x, 0, zt - .10f}, u{0, 0, .11f}; if ((x == x0) == (s > 0)) b.quad(q, p, p + u, q + u, RF); else b.quad(p, q, q + u, p + u, RF); if ((x == x0) == (s > 0)) b.quad(p, q, q + u, p + u, RF); else b.quad(q, p, p + u, q + u, RF); } }
      k.at({96, 104, 100}); for (vec2 p : {vec2{12.32f, -.30f}, vec2{11.98f, .28f}}) { b.cyl({p.x, p.y, 62.8f}, {p.x, p.y, 63.42f}, .13f, .13f, 12, RF); b.lathe({{.20f, 63.42f}, {.21f, 63.45f}, {.02f, 63.58f}}, 12, {p.x, p.y, 0}, RF); } }
    // ladder from the roof to the attic
    { k.at({40, 38, 38}); for (float y : {-.17f, .17f}) b.cyl({X1 + .22f, y + .3f, 63.0f}, {X1 + .22f, y + .3f, 65.95f}, .018f, .018f, 6, M_IRON); for (int j = 0; j < 9; j++) b.cyl({X1 + .22f, .13f, 63.3f + j * .3f}, {X1 + .22f, .47f, 63.3f + j * .3f}, .010f, .010f, 5, M_IRON, false); }
    // eight-sided attic: brick, a string course, plain stone above it, cornice; inside its broad top stones a curb of bronze plates round the copper roof
    Line o = octagon(); for (int e = 0; e < 8; e++) { Face f = k.edge(o[e], o[(e + 1) % 8]); k.in(f, BK); mas::Wall w(b, K, BK, 0, f.len, Z_CR, 64.10f); w.rainZ = 64.02f; w.headers(0, f.len, w.course(63.55f), 1, .008f); w.build(); k.in(f, COR); size_t v0 = b.v.size(); b.wall(0, f.len, 64.05f, 64.70f, {}, 0, L); k.joints(v0, .9f, 64.33f); } k.sweep(o, true, {{.0f, 64.02f}, {.05f, 64.03f}, {.05f, 64.21f}, {.075f, 64.23f}, {.075f, 64.29f}, {.0f, 64.33f}}, L, ST);
    k.sweep(o, true, {{.0f, 64.60f}, {.05f, 64.61f}, {.06f, 64.70f}, {.12f, 64.78f}, {.13f, 64.90f}, {.15f, 64.93f}, {.42f, 64.94f}, {.42f, 65.13f}, {.44f, 65.15f}, {.46f, 65.18f}, {.50f, 65.26f}, {.53f, 65.31f}, {.53f, 65.35f}, {.51f, 65.365f}, {-.02f, 65.44f}}, L, COR, 1.7f, 64.9f);
    k.sweep(o, true, {{.03f, 65.42f}, {.03f, 65.80f}, {.045f, 65.81f}, {.045f, 65.85f}, {-.02f, 65.86f}, {-.02f, 65.70f}}, RF, CURB); for (int e = 0; e < 8; e++) { Face f = k.edge(o[e], o[(e + 1) % 8]); k.in(f, {120, 116, 110}); int n = std::max(2, int(f.len / .62f)); for (int j = 1; j < n; j++) { float x = j * f.len / n; b.quad({x - .006f, -.033f, 65.46f}, {x + .006f, -.033f, 65.46f}, {x + .006f, -.033f, 65.80f}, {x - .006f, -.033f, 65.80f}, RF); } }
    { std::vector<vec3> t; for (auto& q : octagon(-.01f)) t.push_back({q.x, q.y, 65.76f}); k.at({132, 150, 142}); b.poly(t, RF); k.at({96, 112, 106}); for (int j = 0; j < 8; j++) { float a = (j + .5f) * PI / 4, c = std::cos(a), s = std::sin(a); vec3 p{8.2f * c, 8.2f * s, 65.765f}, q{9.0f * c, 9.0f * s, 65.765f}, n{-s * .02f, c * .02f, 0}; b.quad(p - n, q - n, q + n, p + n, RF); } b.tint = {}; }
}
''')
open(p,'w').write(s)
