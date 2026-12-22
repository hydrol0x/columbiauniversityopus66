// Mathematics Hall (BIN 1084467), built in 1896 as Engineering Hall by McKim, Mead & White. Survey: a block of 17.2 x 45.5 m,
// cornice at 66.1-67.0 m, ridge at 72.0 m. The storeys, bays and mouldings come from the Library of Congress photographs of 1903
// (campus front) and 1907 (Broadway front), see hall1896.h; what has changed since, colours, blinds and lights from the walk-through.
#include "campus.h"
#include "hall1896.h"
static void build(World& w) {
    using namespace h96; hero(w, 1084467)->hero = true; Spec s; s.bin = 1084467; s.x0 = -117.36f; s.x1 = -100.20f; s.y0 = 17.81f; s.y1 = 63.35f; s.zf = 47.62f;
    // rooms as the walk-through shows them: x along the side from its left end as seen from outside. Closed and half drawn pale blinds, one lit office
    s.rooms[h96::E] = {{0, 42.24f, .0244f}, {0, 37.92f, .0362f}, {0, 33.09f, .0004f}, {0, 30.41f, .0020f}, {0, 27.74f, .0001f}, {0, 17.80f, .0377f}, {0, 15.13f, .0108f}, {1, 42.24f, .0559f}, {1, 37.92f, .1646f}, {1, 33.09f, .0018f}, {1, 30.41f, .0553f}, {1, 27.74f, .0410f}, {1, 17.80f, .0041f}, {1, 15.13f, .1052f}, {2, 37.92f, .1143f}, {2, 27.74f, .0057f}};
    s.rooms[h96::WE] = {{0, 22.77f, .0223f}, {0, 27.74f, .0784f}, {0, 30.41f, .0334f}, {0, 33.09f, .3816f}, {0, 42.24f, .0039f}, {1, 22.77f, .0067f}, {1, 30.41f, .1577f}, {1, 42.24f, .2212f}, {1, 33.09f, .0516f}, {2, 30.41f, .1275f}};
    s.rooms[h96::S] = {{0, 3.30f, .1272f}, {0, 8.575f, .1646f}, {1, 8.575f, .0108f}, {1, 11.25f, .0018f}, {1, 13.85f, .0553f}};
    walls(w, s); base(w, s); belts(w, s); cornice(w, s); roof(w, s, 72.00f);
    Face e = side(s, h96::E); vec3 g = fp(e, e.len / 2, -2.6f, 0); porchDoric(w, s, h96::E, w.groundZ(g.x, g.y));
    // Broadway side: two air conditioners in the narrow windows, small round lamps over the base windows and the green exit light by the service door
    Face b0 = side(s, h96::WE); w.put("ac_window", fp(b0, 33.09f, s.rec + .10f, s.zf + s.sill[1] + 1.95f), b0.yaw); w.put("ac_window", fp(b0, 17.80f, s.rec + .10f, s.zf + s.sill[2] + 2.25f), b0.yaw);
    MeshBuilder& g0 = w.st; g0.frame(b0.o, b0.yaw); for (float x : {15.13f, 22.77f, 30.41f}) { float y = s.rec - .34f; g0.cyl({x, y, -2.42f}, {x, y - .07f, -2.42f}, .13f, .13f, 14, M_IRON); g0.sphere({x, y - .07f, -2.42f}, {.10f, .06f, .10f}, 10, M_GLOBE); } g0.tint = {70, 255, 150}; g0.box({20.15f, s.rec - .42f, -2.78f}, {20.75f, s.rec - .34f, -2.64f}, M_PAINT); g0.tint = {}; g0.frame({0, 0, 0}); w.lights.push_back({fp(b0, 20.45f, s.rec - .75f, s.zf - 2.75f), 4, {.15f, 1.f, .45f}, 260});
    // roof: two copper ventilators on the ridge, a hipped dormer over the Broadway centre and three cooling units beside it
    for (float y : {29.85f, 51.25f}) ventilator(w, -108.78f, y, 70.0f, 2.9f, 1.6f, 72.40f, 72.95f);
    MeshBuilder& b = w.st; const float xf = -115.35f, ya = 38.15f, yb = 43.0f, ze = 69.95f, zb = 68.0f, yc = (ya + yb) / 2; auto slope = [](float x) { return 66.94f + (x + 117.8f) * .5625f; };
    b.frame({0, 0, 0}); b.box({xf, ya, zb}, {-111.f, yb, ze}, M_COPPER, 2 | 16 | 32); hipRoof(w, rectPath(xf, ya, -108.6f, yb), ze, .28f, 2.0f, .95f, M_COPPER, M_COPPER, W0, W0); b.frame({0, 0, 0}); b.box({xf - .28f, ya - .28f, ze - .10f}, {-111.f, yb + .28f, ze}, M_COPPER, 32); b.box({xf - .22f, ya - .1f, zb + .22f}, {xf, yb + .1f, zb + .34f}, M_COPPER, 2);
    Face df{{xf, yb, 0}, -PI / 2, yb - ya}; for (int k = 0; k < 4; k++) { w.put("win_dh", fp(df, .62f + k * 1.203f, .02f, 69.12f), df.yaw, .47f, .62f, {96, 138, 120}, 1, .13f + .17f * k); }
    struct Unit { float y0, y1, top; }; for (Unit u : {Unit{33.15f, 34.90f, 70.75f}, Unit{31.25f, 33.0f, 70.70f}, Unit{29.2f, 30.75f, 70.45f}}) {      // dark louvred cooling units on the slope, seen over the cornice from Broadway
        float x0 = -113.35f, x1 = -111.40f, z = slope(x0) + .06f; b.tint = {128, 130, 128}; b.box({x0, u.y0, z}, {x1, u.y1, u.top}, M_PAINT, 16 | 32); b.tint = {34, 36, 37}; int n = int((u.top - z) / .115f); for (int q = 0; q < n; q++) { float h = z + .03f + q * .115f; b.box({x0 - .025f, u.y0 + .05f, h}, {x0, u.y1 - .05f, h + .085f}, M_PAINT, 2); b.box({x0 + .08f, u.y0 - .025f, h}, {x1 - .08f, u.y0, h + .085f}, M_PAINT, 8); b.box({x0 + .08f, u.y1, h}, {x1 - .08f, u.y1 + .025f, h + .085f}, M_PAINT, 4); } b.tint = {}; vec3 c{(x0 + x1) / 2, (u.y0 + u.y1) / 2, u.top}; b.cyl(c, c + vec3{0, 0, .07f}, .60f, .60f, 20, M_IRON);
    }
    for (vec2 q : {vec2{-110.3f, 61.f}, vec2{-106.5f, 60.5f}, vec2{-106.2f, 56.3f}, vec2{-112.2f, 38.7f}}) { float z = std::min(slope(q.x < -108.8f ? q.x : -217.6f - q.x), 66.94f + (63.8f - q.y) * .5625f); b.cyl({q.x, q.y, z - .2f}, {q.x, q.y, z + .75f}, .09f, .09f, 8, M_COPPERDARK); }
}
static Own reg({1084467}, build);
