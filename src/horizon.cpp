// Everything past the surveyed blocks: open ground to the horizon, the Hudson, the New Jersey Palisades and the George Washington Bridge.
#include "world.h"
#include "skyline.h"
static float lerpTable(const std::vector<vec2>& t, float y) { if (y <= t.front().x) return t.front().y; for (size_t i = 1; i < t.size(); i++) if (y <= t[i].x) return mixf(t[i - 1].y, t[i].y, (y - t[i - 1].x) / (t[i].x - t[i - 1].x)); return t.back().y; }
static float shoreNY(float y) { static const std::vector<vec2> t{{-9000, -560}, {-2000, -585}, {400, -600}, {700, -575}, {1000, -540}, {1250, -518}, {1500, -488}, {1570, -495}, {1600, -655}, {2030, -674}, {2140, -645}, {2160, -527}, {2600, -520}, {3400, -700}, {4700, -1090}, {9000, -1500}}; return lerpTable(t, y); }
static float shoreNJ(float y) { static const std::vector<vec2> t{{-9000, -1850}, {-2500, -1960}, {0, -1985}, {2500, -2090}, {4550, -2230}, {9000, -2650}}; return lerpTable(t, y); }
static float n1(float x, uint32_t s) { int i = int(std::floor(x)); float f = x - i; f = f * f * (3 - 2 * f); auto h = [&](int k) { return float(hash2(uint32_t(k), s) & 0xffff) / 65535.f; }; return mixf(h(i), h(i + 1), f); }
static float palisade(float y) { return 62 + 16 * n1(y / 900, 5) + 7 * n1(y / 140, 6); }
static void cityBox(MeshBuilder& m, vec2 a, vec2 b, float z0, float z1, Tint t) {
    vec2 c[4] = {a, {b.x, a.y}, b, {a.x, b.y}}; const float fl = 3.1f; for (int k = 0; k < 4; k++) { vec2 p = c[k], q = c[(k + 1) % 4]; float L = length(q - p); int nb = std::max(1, int(L / 3.4f)); size_t i0 = m.v.size(); m.tint = t; m.poly({{p.x, p.y, z0}, {q.x, q.y, z0}, {q.x, q.y, z1}, {p.x, p.y, z1}}, M_CITYWALL); for (size_t i = i0; i < m.v.size(); i++) { auto& v = m.v[i]; v.u = length(vec2{v.p.x - p.x, v.p.y - p.y}) / L * nb; v.v = (v.p.z - z0) / fl; v.ex[0] = uint8_t(clampf(L / nb * 40, 1, 255)); v.ex[1] = uint8_t(fl * 40); v.ex[3] = uint8_t(k & 1); } }
    m.tint = {150, 150, 150}; m.poly({{c[0].x, c[0].y, z1}, {c[1].x, c[1].y, z1}, {c[2].x, c[2].y, z1}, {c[3].x, c[3].y, z1}}, M_CITYROOF);
}
void buildHorizon(World& w) {
    const bool sky = Skyline::ready();      // then all but the ground between the near blocks, and the bridge, comes from there
    auto& m = w.st; m.frame({0, 0, 0}); auto Z = [&](float x, float y) { return std::max(1.6f, w.terrain.at(clampf(x, -2990, 2990), clampf(y, -3290, 3690))) - .22f; };
    auto quad = [&](float x0, float y0, float x1, float y1, float z00, float z10, float z11, float z01, Mat mt) { m.quad({x0, y0, z00}, {x1, y0, z10}, {x1, y1, z11}, {x0, y1, z01}, mt); };
    // land outside the detailed blocks, finer where it meets them
    auto land = [&](float x0, float y0, float x1, float y1, float st) { if (sky) x0 = std::max(x0, -620.f), y0 = std::max(y0, -960.f), x1 = std::min(x1, 620.f), y1 = std::min(y1, 980.f); for (float y = y0; y < y1 - .1f; y += st) for (float x = x0; x < x1 - .1f; x += st) { float X = std::min(x1, x + st), Y = std::min(y1, y + st), cx = (x + X) / 2, cy = (y + Y) / 2; if (X < shoreNY(cy) || (cx < -300 && cy > -700 && cy < 700) || northBox(cx, cy) || southBox(cx, cy)) continue; float a = std::max(x, shoreNY(y)), b = std::max(x, shoreNY(Y)); bool park = cx < -415 - (cy > 500 ? 40 : 0) && cy < 940; m.tint = park ? Tint{} : Tint{150, 146, 140}; m.quad({a, y, Z(a, y)}, {X, y, Z(X, y)}, {X, Y, Z(X, Y)}, {b, Y, Z(b, Y)}, park ? M_LAWN : M_ASPHALT); } };
    land(-620, -700, -480, 640, 10); land(470, -700, 540, 640, 14); land(-1100, 640, 540, 700, 20); land(-620, -760, 540, -700, 20); land(-620, -3280, 3000, -760, 40); land(-1100, 700, 3000, 3680, 40); land(540, -760, 3000, 700, 40);
    if (!sky) { m.tint = {150, 146, 140}; for (float y = 3680; y < 9000; y += 380) quad(shoreNY(y), y, 3000, y + 380, 30, 18, 18, 30, M_ASPHALT); quad(-560, -9000, 9000, -3280, 8, 8, 8, 8, M_ASPHALT); quad(3000, -3280, 9000, 9000, 8, 8, 8, 8, M_ASPHALT); }
    // rip-rap edge, then the river
    if (!sky) for (float y = -9000; y < 9000; y += 100) { float a = shoreNY(y), b = shoreNY(y + 100), c = shoreNJ(y), d = shoreNJ(y + 100); if (y >= -700 && y < 1000) a = b = -537;      // Riverside Park has its own shore; the river runs in under its stones
        else { m.tint = {150, 145, 138}; m.quad({a - 4, y, .3f}, {a, y, Z(a, y)}, {b, y + 100, Z(b, y + 100)}, {b - 4, y + 100, .3f}, M_SCHIST); } m.tint = {}; const int n = 6; for (int k = 0; k < n; k++) { float s = float(k) / n, t = float(k + 1) / n; m.quad({mixf(c, a - 3, s), y, .6f}, {mixf(c, a - 3, t), y, .6f}, {mixf(d, b - 3, t), y + 100, .6f}, {mixf(d, b - 3, s), y + 100, .6f}, M_WATER); } }
    // New Jersey: flat shore road, wooded talus, basalt cliff, wooded plateau
    const float st = 45; if (!sky) for (float y = -8900; y < 8900; y += st) {
        auto prof = [&](float yy, vec3* o) { float x = shoreNJ(yy), h = palisade(yy), j = 24 * (n1(yy / 70, 9) - .5f); o[0] = {x + 5, yy, .2f}; o[1] = {x, yy, 3}; o[2] = {x - 150, yy, 5}; o[3] = {x - 235 + j, yy, h * .56f}; o[4] = {x - 252 + j, yy, h}; o[5] = {x - 330, yy, h + 7 * n1(yy / 60, 12)}; o[6] = {x - 1500, yy, h * .7f}; o[7] = {x - 6000, yy, 14}; };
        vec3 a[8], b[8]; prof(y, a); prof(y + st, b); const Mat mt[7] = {M_SCHIST, M_ASPHALT, M_IVY, M_SCHIST, M_IVY, M_IVY, M_IVY}; const Tint tt[7] = {{150, 145, 138}, {150, 146, 140}, {141, 152, 94}, {158, 142, 128}, {138, 151, 94}, {133, 150, 97}, {133, 150, 97}};
        for (int k = 0; k < 7; k++) { m.tint = tt[k]; m.quad(b[k], b[k + 1], a[k + 1], a[k], mt[k]); }
    }
    Rng g(4242); const Tint pal[6] = {{214, 200, 180}, {196, 160, 140}, {180, 120, 98}, {226, 220, 210}, {170, 150, 132}, {206, 206, 204}};
    if (!sky) for (float y = -5200; y < 4300; y += g.range(38, 110)) { float x = shoreNJ(y) - g.range(24, 110), sx = g.range(12, 28), sy = g.range(18, 48), h = g.f() < .10f ? g.range(38, 62) : g.range(9, 24); cityBox(m, {x - sx, y - sy}, {x + sx, y + sy}, 2.5f, 3 + h, pal[g.i(6)]); }                    // Edgewater
    if (!sky) for (float y = -5200; y < 6500; y += g.range(60, 230)) { float x = shoreNJ(y) - g.range(300, 620), sx = g.range(9, 17), sy = g.range(12, 34), h = g.f() < .30f ? g.range(45, 95) : g.range(10, 28), z = palisade(y) - 8; cityBox(m, {x - sx, y - sy}, {x + sx, y + sy}, z, z + 8 + h, pal[g.i(6)]); }   // Cliffside Park and Fort Lee
    // George Washington Bridge
    { const vec2 A{-1135, 4739}, B{-2203, 4528}, d = normalize(B - A), n{-d.y, d.x}; const float span = length(B - A), deck = 65, top = 184; m.tint = {168, 176, 184}; auto P = [&](float s, float o, float z) { return vec3{A.x + d.x * s + n.x * o, A.y + d.y * s + n.y * o, z}; };
      for (float s : {0.f, span}) for (float o : {-16.f, 16.f}) for (float e : {-7.f, 7.f}) { m.cyl(P(s + e, o, 0), P(s + e * .8f, o * .94f, top), 2.6f, 2.0f, 6, M_ALU); }
      for (float s : {0.f, span}) for (int k = 0; k < 9; k++) { float z0 = k * 20.4f, z1 = z0 + 20.4f; if (z0 > 50 && z0 < 80) continue; for (float e : {-7.f, 7.f}) { m.cyl(P(s + e, -16, z0), P(s + e, 16, z1), 1.0f, 1.0f, 4, M_ALU, false); m.cyl(P(s + e, 16, z0), P(s + e, -16, z1), 1.0f, 1.0f, 4, M_ALU, false); m.cyl(P(s + e, -16, z1), P(s + e, 16, z1), 1.3f, 1.3f, 4, M_ALU, false); } }
      auto cable = [&](float s) { float t = s / span; return s < 0 ? mixf(top, deck - 6, -s / 200) : s > span ? mixf(top, deck - 6, (s - span) / 190) : deck + 8 + (top - deck - 8) * 4 * (t - .5f) * (t - .5f); };
      for (float o : {-16.f, 16.f}) { for (float s = -200; s < span + 189; s += 24) m.cyl(P(s, o, cable(s)), P(std::min(span + 190, s + 24), o, cable(std::min(span + 190, s + 24))), .8f, .8f, 5, M_ALU, false); for (float s = 24; s < span; s += 24) m.cyl(P(s, o, deck), P(s, o, cable(s)), .22f, .22f, 3, M_ALU, false); }
      for (float s = -320; s < span + 260; s += 60) for (float z : {deck - 9.f, deck}) { vec3 a = P(s, -16, z), b = P(s + 60, -16, z), c = P(s + 60, 16, z), e = P(s, 16, z); m.poly({a, b, c, e}, M_ALU); m.poly({e, c, b, a}, M_ALU); for (float o : {-16.f, 16.f}) m.cyl(P(s, o, z), P(s + 60, o, z), 1.1f, 1.1f, 4, M_ALU, false); }
      for (float s = -320; s < span + 260; s += 20) for (float o : {-16.f, 16.f}) m.cyl(P(s, o, deck - 9), P(s + 20, o, deck), .5f, .5f, 3, M_ALU, false); }
    m.tint = {};
}
