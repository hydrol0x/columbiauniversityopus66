// Ground at the foot of the houses in Claremont Avenue and Riverside Drive that the plan of the city gives as one bare sheet: the strip before Union Seminary south of its gate, the two alleys north of International House and
// beside 175 Claremont Avenue, and the edge of the terrace before International House.
// GUESS throughout: no picture shows these places. The strip has slabs like the pavement beside it, the alleys poured concrete in bays with their joints and a drain, the terrace a coping of limestone and a railing like that of the balcony.
#include "campus.h"
#include "kit_p2.h"
#include "railkit.h"
namespace p2 {
namespace {
// slabs of du by dv metres over a field, each a little different, dark joints between them; they follow the ground
void slabs(World& w, float x0, float y0, float x1, float y1, float du, float dv, Mat mt, Tint t, float vary) {
    auto& b = w.st; b.frame({0, 0, 0}); const int nx = std::max(1, int((x1 - x0) / du + .5f)), ny = std::max(1, int((y1 - y0) / dv + .5f)); const float j = .006f; auto at = [&](float x, float y, float up) { return vec3{x, y, w.groundZ(clampf(x, x0 + .04f, x1 - .04f), clampf(y, y0 + .04f, y1 - .04f)) + up}; };
    for (int k = 0; k < ny; k++) for (int i = 0; i < nx; i++) { const float a = mixf(x0, x1, float(i) / nx), c = mixf(x0, x1, float(i + 1) / nx), p = mixf(y0, y1, float(k) / ny), q = mixf(y0, y1, float(k + 1) / ny); const float h = 1 + vary * (hashf(int(a * 7) + 13, int(p * 9)) - .5f); b.tint = {uint8_t(clampf(t.r * h, 0, 255)), uint8_t(clampf(t.g * h, 0, 255)), uint8_t(clampf(t.b * h, 0, 255))};
        b.quad(at(a + j, p + j, .013f), at(c - j, p + j, .013f), at(c - j, q - j, .013f), at(a + j, q - j, .013f), mt);
        b.tint = {62, 59, 55}; if (i) b.quad(at(a - j, p, .006f), at(a + j, p, .006f), at(a + j, q, .006f), at(a - j, q, .006f), M_CONCRETE); if (k) b.quad(at(a, p - j, .006f), at(c, p - j, .006f), at(c, p + j, .006f), at(a, p + j, .006f), M_CONCRETE); }
    b.tint = {};
}
// a drain of cast iron, 40 cm square: a frame and its bars over the dark
void drain(World& w, float x, float y) {
    auto& b = w.st; b.frame({x, y, w.groundZ(x, y) + .014f}); const float h = .20f; b.tint = {16, 16, 16}; b.quad({-h, -h, .001f}, {h, -h, .001f}, {h, h, .001f}, {-h, h, .001f}, M_DARK); b.tint = {58, 55, 52}; for (float s : {-1.f, 1.f}) { b.box({s * h - .02f, -h - .02f, -.01f}, {s * h + .02f, h + .02f, .008f}, M_IRON, 16); b.box({-h, s * h - .02f, -.01f}, {h, s * h + .02f, .008f}, M_IRON, 16); } for (int k = 1; k < 8; k++) { const float u = -h + 2 * h * k / 8; b.box({u - .011f, -h, 0}, {u + .011f, h, .006f}, M_IRON, 16 | 8); } b.frame({0, 0, 0}); b.tint = {};
}
}  // namespace
void bareGround(World& w) {
    slabs(w, -226.85f, 231.9f, -222.72f, 246.1f, 1.38f, 1.42f, M_SIDEWALK, {238, 236, 231}, .13f);
    slabs(w, -222.95f, 550.94f, -208.75f, 555.07f, 2.05f, 2.35f, M_CONCRETE, {196, 192, 184}, .10f); drain(w, -215.8f, 552.9f);
    slabs(w, -265.6f, 572.24f, -249.15f, 575.88f, 1.82f, 2.05f, M_CONCRETE, {192, 189, 182}, .10f);
}
void ihouseTerrace(World& w) {
    auto& b = w.st; b.frame({0, 0, 0}); const float X = -306.90f, Y = 545.0f, ya = 537.0f, xb = -303.12f; const Tint ST{232, 222, 204}; const float top = w.groundZ(X + .5f, 541.f), zc = top + .10f;
    // face of the low wall in one course of long stones, a coping over it
    const int n = 5, m = 3; for (int k = 0; k < n; k++) { const float a = mixf(ya, Y + .03f, float(k) / n) + (k ? .003f : 0), c = mixf(ya, Y + .03f, float(k + 1) / n) - .003f; const float g = w.groundZ(X - .5f, c - .1f); b.tint = ST; b.box({X - .035f, a, g - .35f}, {X + .10f, c, zc - .11f}, M_LIMESTONE, 8 | 16); b.box({X - .08f, a, zc - .11f}, {X + .28f, k + 1 < n ? c : Y + .08f, zc}, M_LIMESTONE, 0); }
    for (int k = 0; k < m; k++) { const float a = mixf(X + .10f, xb, float(k) / m) + .003f, c = mixf(X + .10f, xb, float(k + 1) / m) - .003f; const float g = w.groundZ((a + c) / 2, Y + .4f); b.tint = ST; b.box({a, Y - .10f, g - .35f}, {c, Y + .035f, zc - .11f}, M_LIMESTONE, 8 | 16); b.box({k ? a : X + .283f, Y - .28f, zc - .11f}, {c, Y + .08f, zc}, M_LIMESTONE, 0); }
    b.tint = {}; rk::Rail r = rk::iron(.13f, .014f); r.h = .92f; r.t = {30, 31, 32}; r.bars = .13f; r.barLo = .10f; r.barHi = .88f; r.mids = {.10f}; r.e1 = rk::WALL; r.foot = 3; r.footR = .045f; rk::rail(w, {{X + .10f, ya + .12f, zc}, {X + .10f, Y - .10f, zc}, {xb, Y - .10f, zc}}, r);
}
}  // namespace p2
