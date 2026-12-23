// What stands on and round the terrace of Butler Library. Every position was triangulated between the drone films (drone1 at 14 s, drone2 at 20 and 22 s)
// and the walking tour (1734 to 1764 s), errors of 2 cm or less. The ground, the steps and the brick ramps are in tools/campus_layout.py.
#include "campus.h"
#include "railkit.h"
void butlerTerrace(World&);
namespace {
const Mat L = M_LIMESTONE, G = M_GRANITE; const Tint TW{228, 219, 210}, GR{250, 224, 209}, GRD{42, 35, 33};
const float ZT = 41.18f, XE = 39.5f, YF = -210.0f;
rk::Rail butlerRail() { rk::Rail r; r.m = M_SASH; r.t = {66, 68, 72}; r.tTop = {92, 95, 100}; r.h = .91f; r.top = rk::cap(.056f, .036f); r.post = rk::bar(.032f, .032f, .004f, 1); r.foot = 1; r.footR = .045f; r.bend = .06f; r.e0 = r.e1 = rk::LEVEL; r.ext = .30f; return r; }      // moulded grey rail on slender square posts (1692 to 1728)
// a wall of granite blocks n long: open joints of 9 mm with a dark core behind them, a coping course over a deeper joint
void wall(World& w, vec2 a, vec2 b, float z0, float z1, float cop, int n, Tint t = GR, float gap = .018f) {
    const bool lx = b.x - a.x > b.y - a.y; Rng g(int(a.x * 13 + b.y * 7) & 1023); boxW(w, {a.x + .014f, a.y + .014f, z0}, {b.x - .014f, b.y - .014f, z1 - .02f}, M_CONCRETE, GRD, 16);
    for (int c = 0; c < 2; c++) for (int k = 0; k < n; k++) { const float p = float(k) / n, q = float(k + 1) / n, e = .006f, f0 = k ? e : 0, f1 = k + 1 < n ? e : 0; const int d = g.i(13) - 6; auto lim = [&](int q) { return uint8_t(clampf(float(q + d), 0, 255)); }; const Tint u{lim(t.r), lim(t.g), lim(t.b)}; size_t v0 = w.st.v.size();
        vec3 lo{lx ? mixf(a.x, b.x, p) + f0 : a.x, lx ? a.y : mixf(a.y, b.y, p) + f0, c ? z1 - cop : z0}, hi{lx ? mixf(a.x, b.x, q) - f1 : b.x, lx ? b.y : mixf(a.y, b.y, q) - f1, c ? z1 : z1 - cop - gap}; boxW(w, lo, hi, G, u, c ? 0 : 16 | 32); for (; v0 < w.st.v.size(); v0++) w.st.v[v0].ex[1] = 255; }
}
void slab(World& w, float x0, float x1, float y0, float y1, float h, Tint t, Mat m = M_GRANITE) {      // one paving slab lying on the ground surface
    const float e = .0045f; w.st.tint = t; x0 += e; x1 -= e; y0 += e; y1 -= e; w.st.quad({x0, y0, w.groundZ(x0, y0) + h}, {x1, y0, w.groundZ(x1, y0) + h}, {x1, y1, w.groundZ(x1, y1) + h}, {x0, y1, w.groundZ(x0, y1) + h}, m); w.st.tint = {};
}
void walls(World& w) {
    for (int s = 0; s < 2; s++) {
        const float px0 = s ? 4.93f : -8.65f, px1 = s ? 7.87f : -5.67f, xo = s ? 23.65f : -24.36f, xi = s ? 22.96f : -23.76f, l = std::min(xo, xi), r = std::max(xo, xi);
        wall(w, {s ? px1 : xo, -202.07f}, {s ? xo : px0, -201.35f}, 39.9f, 42.38f, .13f, 8); wall(w, {px0, -202.75f}, {px1, -201.10f}, 39.9f, 42.50f, .18f, 1);      // terrace wall and the pier with the lion
        wall(w, {l, -204.35f}, {r, -202.07f}, 39.9f, 42.38f, .13f, 1); wall(w, {l, YF + .02f}, {r, -207.20f}, 39.9f, 42.38f, .13f, 2);                            // returns either side of the brick ramp
        boxW(w, {s ? px1 : xi, -202.108f, 41.0f}, {s ? xi : px0, -202.04f, 41.255f}, G, {232, 204, 188}, 8 | 16); boxW(w, {s ? xi - .036f : xi, -204.35f, 41.0f}, {s ? xi : xi + .036f, -202.105f, 41.255f}, G, {232, 204, 188}, 16);      // low foot moulding on the terrace side
        const float c0 = s ? 7.95f : -9.57f, c1 = s ? 8.80f : -8.72f; wall(w, {c0, -201.30f}, {c1, -196.10f}, 39.9f, 41.15f, .15f, 2, {246, 230, 222});             // cheek blocks beside the apron
        w.put("butler_lion", {s ? 6.39f : -7.13f, -201.10f, 41.10f}, PI, 0, 0);
    }
    MeshBuilder& m = w.st; const Tint V{116, 142, 128};                    // bronze tablet on the inner face of the east pier
    boxW(w, {4.895f, -202.60f, 41.62f}, {4.935f, -201.45f, 42.22f}, M_VERDIGRIS, V); for (float z : {41.62f, 42.19f}) boxW(w, {4.88f, -202.60f, z}, {4.90f, -201.45f, z + .03f}, M_VERDIGRIS, V); for (float y : {-202.60f, -201.48f}) boxW(w, {4.88f, y, 41.62f}, {4.90f, y + .03f, 42.22f}, M_VERDIGRIS, V);
    for (int k = 0; k < 6; k++) boxW(w, {4.888f, -202.45f + .06f * (k & 1), 42.09f - .072f * k}, {4.90f, -201.60f - .05f * (k % 3), 42.115f - .072f * k}, M_VERDIGRIS, {150, 170, 158});
    // step-free way up to the terrace beside the west pier: two kerbs, a smooth floor and black rails
    auto top = [&](float y) { return mixf(ZT, 40.71f, clampf((y + 202.0f) / 5.9f, 0, 1)); }; const float y0 = -202.0f, y1 = -196.1f; m.tint = {226, 212, 204}; for (int k = 0; k < 4; k++) { float a = mixf(y0, y1, k / 4.f), b = mixf(y0, y1, (k + 1) / 4.f) - .006f; m.quad({-5.68f, a, top(a) + .006f}, {-4.30f, a, top(a) + .006f}, {-4.30f, b, top(b) + .006f}, {-5.68f, b, top(b) + .006f}, M_GRANITE); }
    for (float a : {-5.95f, -4.30f}) { const float b = a + (a < -5 ? .27f : .29f); m.tint = {246, 230, 222}; for (int k = 0; k < 2; k++) { float c = mixf(-201.60f, y1, k / 2.f), d = mixf(-201.60f, y1, (k + 1) / 2.f) - (k ? 0 : .008f), zc = std::min(top(c) + .10f, 41.24f), zd = top(d) + .10f; if (a < -5) c = std::max(c, -201.09f); m.quad({a, c, zc}, {b, c, zc}, {b, d, zd}, {a, d, zd}, G); m.quad({b, c, 40}, {b, d, 40}, {b, d, zd}, {b, c, zc}, G); m.quad({a, d, 40}, {a, c, 40}, {a, c, zc}, {a, d, zd}, G); m.quad({b, d, 40}, {a, d, 40}, {a, d, zd}, {b, d, zd}, G); m.quad({a, c, 40}, {b, c, 40}, {b, c, zc}, {a, c, zc}, G); } }
    for (float x : {-5.54f, -4.42f}) { rk::Rail r = butlerRail(); r.h = .86f; r.mids = {.52f}; r.mid = rk::tube(.016f, 9); r.pitch = 1.3f; rk::rail(w, {{x, -201.55f, top(-201.55f)}, {x, -196.3f, top(-196.3f)}}, r); } m.tint = {};
}
void paving(World& w) {
    Rng g(23); auto tone = [&](int c, float r, float gg, float b, int d) { const int q = c + g.i(2 * d) - d; return Tint{uint8_t(std::min(255.f, q * r * 1.04f)), uint8_t(std::min(255.f, q * gg * 1.02f)), uint8_t(q * b * .93f)}; }; MeshBuilder& m = w.st;
    auto bed = [&](float x0, float x1, float y0, float y1) { m.tint = {92, 82, 78}; for (float x = x0; x < x1; x += 4) for (float y = y0; y < y1; y += 2.5f) { float a = std::min(x + 4, x1), b = std::min(y + 2.5f, y1); m.quad({x, y, w.groundZ(x, y) + .003f}, {a, y, w.groundZ(a, y) + .003f}, {a, b, w.groundZ(a, b) + .003f}, {x, b, w.groundZ(x, b) + .003f}, M_CONCRETE); } m.tint = {}; };
    // apron: bays of 2.2 m with a pale square in a dark frame, strips of .75 m between them (seen from above at drone1 14 s)
    { const float ya = -200.08f, yb = -199.48f, yc = -199.22f, yd = -197.42f, ye = -197.14f, yf = -196.36f, yg = -196.02f; bed(-9.55f, 8.80f, -200.06f, yg); bed(-9.55f, -4.02f, -200.98f, -200.06f); bed(5.47f, 8.80f, -200.98f, -200.06f); auto P = [&](int d = 9) { return tone(246, 1, .93f, .90f, d); }; auto D = [&] { return tone(214, 1, .925f, .905f, 7); };
      auto put = [&](float x0, float x1, float y0, float y1, Tint t) { x0 = std::max(x0, -8.71f); x1 = std::min(x1, 7.94f); if (x1 < -5.96f || x0 > -4.0f) { if (x1 - x0 > .06f) slab(w, x0, x1, y0, y1, .009f, t); return; } if (x0 < -5.98f) slab(w, x0, -5.955f, y0, y1, .009f, t); if (x1 > -3.98f) slab(w, -4.005f, x1, y0, y1, .009f, t); };
      for (int k = -3; k <= 3; k++) { const float c = -.40f + 2.95f * k, a = c - 1.10f, b = c + 1.10f; put(a, c, ya, yb, P()); put(c, b, ya, yb, P()); put(a, b, yb, yc, D()); put(a, c - .72f, yc, yd, D()); put(c + .72f, b, yc, yd, D()); put(c - .72f, c + .72f, yc, yd, P(6)); put(a, b, yd, ye, D()); put(a, c, ye, yf, k & 1 ? P() : D()); put(c, b, ye, yf, P()); put(b, b + .75f, ya, -198.2f, P()); put(b, b + .75f, -198.2f, yf, P()); }
      for (float x = -9.55f; x < 8.7f; x += 2.04f) put(x, std::min(x + 2.04f, 8.8f), yf, yg, P(5)); for (float x : {-8.70f, 5.46f}) for (int k = 0; k < 2; k++) put(x + k * 1.37f, x + 1.37f + k * 1.37f, -200.98f, ya, P()); }
    // terrace, read off the rectified frame at 1734 s: a light strip along either wall, narrow-wide-narrow courses, and between them panels of 2.95 m
    // (a square set on its corner, or a square in a frame) parted by cross courses. The drains lie in the narrow courses on the axes of the corner-set squares.
    { const float x0 = -23.76f, x1 = 22.96f, X = -.37f; bed(x0, x1, YF, -202.05f); bed(-5.67f, 4.93f, -202.05f, -201.04f); auto P = [&] { const int k = g.i(8); return k < 5 ? tone(236, 1, .945f, .93f, 8) : k < 7 ? tone(240, .985f, .96f, .955f, 6) : tone(226, 1, .94f, .922f, 6); };
      auto put = [&](float a, float b, float c, float d) { a = std::max(a, x0); b = std::min(b, x1); if (b - a > .05f) slab(w, a, b, c, d, .010f, P(), M_GRANITE); }; auto course = [&](float c, float d, float l) { for (float x = x0 - l * g.f(); x < x1;) { const float q = l * (.75f + .5f * g.f()); put(x, x + q, c, d); x += q; } };
      const float N = .38f, W = .78f, ya = YF + .88f, y1 = ya + N, y2 = y1 + W, y3 = y2 + N, y4 = y3 + 2.95f, y5 = y4 + N, y6 = y5 + W, y7 = y6 + N, ym = (y3 + y4) / 2;      // -209.12 -208.74 -207.96 -207.58 -204.63 -204.25 -203.47 -203.09
      for (float x = x0; x < x1; x += 2.6f) { slab(w, x, std::min(x + 2.6f, x1), YF, ya, .012f, tone(246, 1, .975f, .96f, 5), M_GRANITE); if (x > 4.9f || x + 2.6f < -5.6f) slab(w, x, std::min(x + 2.6f, x1), y7, -202.05f, .012f, tone(244, 1, .97f, .95f, 5), M_GRANITE); } slab(w, -6.86f, -5.67f, y7, -202.05f, .010f, P(), M_GRANITE); slab(w, 4.93f, 6.64f, y7, -202.05f, .010f, P(), M_GRANITE); for (int k = 0; k < 7; k++) slab(w, -5.67f + 1.514f * k, -5.67f + 1.514f * (k + 1), y7, -202.05f, .011f, P(), M_GRANITE);
      course(ya, y1, 1.45f); course(y1, y2, .95f); course(y2, y3, 1.45f); course(y4, y5, 1.45f); course(y5, y6, .95f); course(y6, y7, 1.45f);
      auto cross = [&](float a, float b) { const int n = b - a > .5f ? 4 : 3; float y = y3; for (int k = 0; k < n; k++) { const float d = n == 4 ? (k == 0 || k == 3 ? .52f : .955f) : (k == 1 ? .97f : .99f), e = k + 1 == n ? y4 : y + d; put(a, b, y, e); y = e; } };
      auto turned = [&](float c) { const float r = 1.08f, h = 1.475f, z = ZT + .010f, e = .005f; auto F = [&](std::vector<vec2> q) { vec2 m0{0, 0}; for (auto& p : q) m0 = m0 + p * (1.f / q.size()); for (auto& p : q) p = p + normalize(m0 - p) * (e * 1.4f); m.tint = P(); for (size_t k = 1; k + 1 < q.size(); k++) m.tri({q[0].x, q[0].y, z}, {q[k].x, q[k].y, z}, {q[k + 1].x, q[k + 1].y, z}, M_GRANITE); }; F({{c, ym - r}, {c + r, ym}, {c, ym + r}, {c - r, ym}});
          for (int s = 0; s < 4; s++) { const float a = s * PI / 2, k = std::cos(a), n = std::sin(a); auto R = [&](float u, float v) { return vec2{c + u * k - v * n, ym + u * n + v * k}; }; F({R(0, -h), R(h, -h), R(h, 0), R(r, 0), R(0, -r)}); } m.tint = {}; };
      auto framed = [&](float c) { const float q = .75f, h = 1.475f; put(c - q, c + q, ym - q, ym + q); for (int s = -1; s <= 1; s += 2) { const float a = s < 0 ? c - h : c + q, b = s < 0 ? c - q : c + h; put(a, b, y3, ym); put(a, b, ym, y4); } for (int s = 0; s < 2; s++) { put(c - q, c, s ? ym + q : y3, s ? y4 : ym - q); put(c, c + q, s ? ym + q : y3, s ? y4 : ym - q); } };
      for (int s = -1; s <= 1; s += 2) { auto C = [&](float a, float b) { s < 0 ? cross(X - b, X - a) : cross(X + a, X + b); }; C(1.475f, 1.855f); C(1.855f, 2.635f); C(2.635f, 3.195f); turned(X + s * 4.67f); C(6.145f, 6.525f); C(6.525f, 7.30f); C(7.30f, 8.07f); C(8.07f, 8.845f); C(8.845f, 9.225f); turned(X + s * 10.70f); C(12.175f, 12.555f); C(12.555f, 13.335f); C(13.335f, 13.715f); framed(X + s * 15.19f); C(16.665f, 17.045f); C(17.045f, 17.825f); C(17.825f, 18.205f); turned(X + s * 19.68f); C(21.155f, 21.535f); C(21.535f, 22.315f); C(22.315f, 23.4f); } framed(X);
      for (float x = -5.67f; x < 4.9f; x += 1.767f) slab(w, x, std::min(x + 1.767f, 4.93f), -202.05f, -201.05f, .012f, tone(246, 1, .94f, .92f, 6), M_GRANITE); }
    for (float x : {4.3f, 10.33f, 19.31f, -5.04f, -11.07f, -20.05f}) for (float y : {-209.09f, -203.44f}) { if (y > -206 && std::abs(x) < 6) continue; boxW(w, {x - .17f, y, ZT}, {x + .17f, y + .33f, ZT + .014f}, M_IRON, {70, 68, 66}, 16); for (int k = 0; k < 7; k++) boxW(w, {x - .145f, y + .03f + .041f * k, ZT + .012f}, {x + .145f, y + .048f + .041f * k, ZT + .016f}, M_DARK, {24, 24, 24}, 16); }      // drain gratings
}
void things(World& w) {
    MeshBuilder& m = w.st; plant(w, "yewegg", 31.9f, -209.5f, 1.25f, 4.2f); plant(w, "yewcone", -32.9f, -209.3f, 1.05f, 3.5f);
    for (float x : {5.85f, -6.72f}) w.put("butler_return", {x, -203.30f, ZT}, 0, 0, 0, {});      // book returns behind the piers
    for (int s = -1; s <= 1; s += 2) {                // before the east door; the iron gates there are in area_railings.cpp
        plant(w, "rhodo", 41.6f, -225.78f + s * 4.75f, .98f, s < 0 ? 1.65f : 1.15f, {208, 216, 204}); plant(w, "yew", 40.6f, -225.78f + s * 5.8f, .65f, s < 0 ? 1.45f : 1.0f, {215, 220, 212}); }
    for (float x : {44.2f, 49.4f}) {                                        // piers with urns where the walk meets 114th Street, low walls beside them; urns and caps black-green with soot and algae (1622)
        const float y = -260.0f, z = w.groundZ(x, y - .5f) - .1f; boxW(w, {x - .72f, y - .72f, z}, {x + .72f, y + .72f, z + .55f}, L, TW, 16); boxW(w, {x - .62f, y - .62f, z + .55f}, {x + .62f, y + .62f, z + 2.95f}, L, TW, 16); boxW(w, {x - .72f, y - .72f, z + 2.95f}, {x + .72f, y + .72f, z + 3.07f}, L, TW); boxW(w, {x - .80f, y - .80f, z + 3.07f}, {x + .80f, y + .80f, z + 3.25f}, L, {122, 125, 118}); boxW(w, {x - .45f, y - .45f, z + 3.25f}, {x + .45f, y + .45f, z + 3.5f}, L, {138, 141, 132}, 16);
        m.tint = {146, 152, 142}; m.lathe({{.34f, 0}, {.34f, .08f}, {.16f, .16f}, {.13f, .30f}, {.24f, .40f}, {.42f, .55f}, {.50f, .78f}, {.46f, .95f}, {.58f, 1.02f}, {.58f, 1.08f}, {.40f, 1.09f}, {0, 1.02f}}, 20, {x, y, z + 3.5f}, L); m.tint = {}; const float a = x < 46 ? XE + .1f : x + .6f, b = x < 46 ? x - .6f : 54.0f; boxW(w, {a, y - .22f, z}, {b, y + .22f, z + 1.35f}, L, TW, 16); boxW(w, {a, y - .30f, z + 1.35f}, {b, y + .30f, z + 1.5f}, L, TW); }
    m.tint = {58, 58, 62}; for (int s = -1; s <= 1; s += 2) for (float y : {-204.24f, -207.50f}) {      // handrails on the kerbs of the brick ramps
        const float a = s < 0 ? -25.2f : 24.4f, e = s < 0 ? -43.2f : 42.8f; std::vector<vec3> p; for (int k = 0; k <= 9; k++) { float x = mixf(a, e, k / 9.f), z = w.groundZ(x, y > -205 ? y - .35f : y + .35f); if (z < 39.5f || z > 41.5f) z = 40.2f; p.push_back({x, y, z}); }
        rk::Rail r = butlerRail(); std::vector<float> at; for (int k = 0; k <= 12; k++) at.push_back(std::fabs(e - a) * k / 12.f); rk::rail(w, p, r, at); }
    m.tint = {};
}
}  // namespace
void butlerTerrace(World& w) { walls(w); paving(w); things(w); }
