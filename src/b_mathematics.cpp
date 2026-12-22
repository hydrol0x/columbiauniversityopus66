// Mathematics Hall (BIN 1084467), built in 1896 as Engineering Hall by McKim, Mead & White. Survey: a block of 17.2 x 45.5 m,
// cornice at 66.1-67.0 m, ridge at 72.0 m. The storeys, bays and mouldings come from the Library of Congress photographs of 1903
// (campus front) and 1907 (Broadway front), see hall1896.h; what has changed since, colours, blinds and lights from the walk-through.
#include "campus.h"
#include "hall1896.h"
static void build(World& w) {
    using namespace h96; hero(w, 1084467)->hero = true; Spec s; s.bin = 1084467; s.x0 = -117.36f; s.x1 = -100.20f; s.y0 = 17.81f; s.y1 = 63.35f; s.zf = 47.62f;
    walls(w, s); base(w, s); belts(w, s); cornice(w, s); roof(w, s, 72.00f);
    Face e = side(s, h96::E); vec3 g = fp(e, e.len / 2, -2.6f, 0); porchDoric(w, s, h96::E, w.groundZ(g.x, g.y));
    if (getenv("H96_DEBUG")) for (int k = 0; k < 4; k++) { Face f = side(s, k); for (float t : {.02f, .25f, .5f, .75f, .98f}) { vec3 q = fp(f, f.len * t, -1.5f, 0), r = fp(f, f.len * t, -5.f, 0); fprintf(stderr, "side %d at %.2f: ground %.2f, 5 m out %.2f\n", k, t, w.groundZ(q.x, q.y), w.groundZ(r.x, r.y)); } }
    // roof: two copper ventilators on the ridge, a hipped dormer over the Broadway centre and two cooling units beside it
    for (float y : {29.85f, 51.25f}) ventilator(w, -108.78f, y, 70.0f, 2.9f, 1.6f, 72.40f, 72.95f);
    MeshBuilder& b = w.st; const float xf = -115.35f, ya = 38.15f, yb = 43.0f, ze = 69.95f, zb = 68.0f, yc = (ya + yb) / 2; auto slope = [](float x) { return 66.94f + (x + 117.8f) * .5625f; };
    b.frame({0, 0, 0}); b.box({xf, ya, zb}, {-111.f, yb, ze}, M_COPPER, 2 | 16 | 32); hipRoof(w, rectPath(xf, ya, -108.6f, yb), ze, .28f, 2.40f, 1.40f, M_COPPER, M_COPPER, W0, W0); b.frame({0, 0, 0}); b.box({xf - .28f, ya - .28f, ze - .10f}, {-111.f, yb + .28f, ze}, M_COPPER, 32); b.box({xf - .22f, ya - .1f, zb + .22f}, {xf, yb + .1f, zb + .34f}, M_COPPER, 2);
    Face df{{xf, yb, 0}, -PI / 2, yb - ya}; for (int k = 0; k < 4; k++) { w.put("win_dh", fp(df, .62f + k * 1.203f, .02f, 69.12f), df.yaw, .47f, .62f, {96, 138, 120}, 1, .13f + .17f * k); }
    for (int k = 0; k < 2; k++) { float y0 = 31.05f + k * 2.05f, y1 = y0 + 1.75f, x0 = -113.35f, x1 = -111.65f, z = slope(x1) + .05f; b.tint = {150, 152, 150}; b.box({x0, y0, z}, {x1, y1, z + 1.25f}, M_PAINT, 16); b.tint = {60, 62, 62}; for (int q = 0; q < 9; q++) { float h = z + .12f + q * .12f; b.box({x0 - .02f, y0 + .08f, h}, {x0, y1 - .08f, h + .07f}, M_PAINT, 2); b.box({x0 + .08f, y0 - .02f, h}, {x1 - .08f, y0, h + .07f}, M_PAINT, 8); b.box({x0 + .08f, y1, h}, {x1 - .08f, y1 + .02f, h + .07f}, M_PAINT, 4); } b.tint = {}; b.cyl({(x0 + x1) / 2, (y0 + y1) / 2, z + 1.25f}, {(x0 + x1) / 2, (y0 + y1) / 2, z + 1.32f}, .62f, .62f, 20, M_IRON); for (float y : {y0 + .1f, y1 - .1f}) b.box({x0, y - .05f, slope(x0) - .1f}, {x1, y + .05f, z}, M_IRON, 32); }
    for (vec2 q : {vec2{-110.3f, 61.f}, vec2{-106.5f, 60.5f}, vec2{-106.2f, 56.3f}, vec2{-112.2f, 38.7f}}) { float z = std::min(slope(q.x < -108.8f ? q.x : -217.6f - q.x), 66.94f + (63.8f - q.y) * .5625f); b.cyl({q.x, q.y, z - .2f}, {q.x, q.y, z + .75f}, .09f, .09f, 8, M_COPPERDARK); }
}
static Own reg({1084467}, build);
