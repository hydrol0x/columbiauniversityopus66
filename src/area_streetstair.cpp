// The granite stairs between 120th Street and the campus on either side of the Schapiro Center's street door: stepped piers, open landings with globe lamps, two tall urns
// at the foot, and the corner by Pupin with its bed, fence and lower roof terrace. Plan and heights from the 2017 lidar, forms from tour 626 to 632 and feb21 624.
// The treads and landings themselves are in tools/campus_layout.py.
#include "campus.h"
#include "railkit.h"
namespace {
const Tint BODY{186, 157, 146}, CAP{226, 220, 212}, JT{88, 76, 74};
// a pier of coursed granite with a broad pale cap; faces: 1 street side, 2 stair side, 4 west end, 8 east end carry joints
void pier(World& w, float x0, float x1, float y0, float y1, float zb, float zt, int faces) {
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); const float zc = zt - .17f; m.tint = BODY; m.box({x0, y0, zb}, {x1, y1, zc}, M_PINKGRANITE, 16 | 32); m.tint = CAP; m.box({x0 - .05f, y0 - .06f, zc}, {x1 + .05f, y1 + .06f, zt}, M_JURA, 0); m.tint = JT; const float e = .003f, h = .005f;
    for (float z = zc - .62f; z > zb + .3f; z -= .65f) {
        if (faces & 1) m.quad({x1, y1 + e, z - h}, {x0, y1 + e, z - h}, {x0, y1 + e, z + h}, {x1, y1 + e, z + h}, M_SASH); if (faces & 2) m.quad({x0, y0 - e, z - h}, {x1, y0 - e, z - h}, {x1, y0 - e, z + h}, {x0, y0 - e, z + h}, M_SASH);
        if (faces & 4) m.quad({x0 - e, y1, z - h}, {x0 - e, y0, z - h}, {x0 - e, y0, z + h}, {x0 - e, y1, z + h}, M_SASH); if (faces & 8) m.quad({x1 + e, y0, z - h}, {x1 + e, y1, z - h}, {x1 + e, y1, z + h}, {x1 + e, y0, z + h}, M_SASH); }
    const int n = std::max(1, int((x1 - x0) / 1.45f + .5f)); for (int k = 1; k < n; k++) { const float x = x0 + (x1 - x0) * float(k) / n; if (faces & 1) m.quad({x + h, y1 + e, zb}, {x - h, y1 + e, zb}, {x - h, y1 + e, zc}, {x + h, y1 + e, zc}, M_SASH); if (faces & 2) m.quad({x - h, y0 - e, zb}, {x + h, y0 - e, zb}, {x + h, y0 - e, zc}, {x - h, y0 - e, zc}, M_SASH); m.quad({x - h, y0 - .06f, zt + .002f}, {x + h, y0 - .06f, zt + .002f}, {x + h, y1 + .06f, zt + .002f}, {x - h, y1 + .06f, zt + .002f}, M_SASH); }
    m.tint = {};
}
void rail(World& w, vec3 a, vec3 b, float h = .92f) { w.st.frame({0, 0, 0}); rk::Rail r = rk::pipe(Tint{36, 37, 40}, .0235f, M_SASH); r.loop = .14f; r.ext = .12f; r.bend = .12f; r.h = h; r.pitch = 1.8f; r.ground = false; r.footR = .05f; rk::rail(w, {a, b}, r); w.st.tint = {}; w.st.frame({0, 0, 0}); }
// a short black post on a pier with an acorn of milk glass (tour 632): 2.33 m in all
void lampPost(World& w, vec3 p) {
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = {30, 31, 34}; m.lathe({{.17f, 0}, {.17f, .05f}, {.12f, .09f}, {.10f, .22f}, {.075f, .30f}, {.085f, .33f}, {.060f, .37f}, {.052f, .95f}, {.070f, .98f}, {.070f, 1.02f}, {.050f, 1.05f}, {.046f, 1.44f}, {.075f, 1.50f}, {.10f, 1.58f}, {.155f, 1.64f}, {.155f, 1.68f}, {.0f, 1.68f}}, 10, p, M_SASH);
    m.tint = {255, 220, 142}; m.lathe({{.115f, 1.68f}, {.155f, 1.78f}, {.195f, 1.91f}, {.208f, 2.00f}, {.198f, 2.08f}, {.150f, 2.14f}, {.105f, 2.17f}, {.098f, 2.21f}, {.060f, 2.24f}, {.045f, 2.29f}, {0, 2.33f}}, 12, p, M_GLOBE); m.tint = {}; light(w, p + vec3{0, 0, 2.0f}, WARM, 900, 11);
}
// two basins of pink stone one above the other on a square block, six metres high (the lidar has the rims at 42.07 and the block at 40.7)
void urn(World& w, float x, float y) {
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = {206, 186, 176}; const Mat S = M_GRANITE; m.box({x - .80f, y - .62f, 34.6f}, {x + .80f, y + .62f, 36.42f}, S, 32); m.box({x - .62f, y - .55f, 36.42f}, {x + .62f, y + .55f, 36.92f}, S, 32); m.box({x - .50f, y - .50f, 36.92f}, {x + .50f, y + .50f, 38.45f}, S, 16 | 32); m.box({x - .62f, y - .62f, 38.45f}, {x + .62f, y + .62f, 38.68f}, S, 0);
    m.lathe({{.40f, 38.68f}, {.44f, 38.74f}, {.40f, 38.82f}, {.27f, 38.90f}, {.23f, 39.06f}, {.31f, 39.18f}, {.34f, 39.24f}, {.28f, 39.32f}, {.36f, 39.55f}, {.43f, 39.86f}, {.44f, 40.10f}, {.52f, 40.18f}, {.52f, 40.26f}, {.40f, 40.32f}, {.38f, 40.46f}}, 14, {x, y, 0}, S);
    m.box({x - .44f, y - .44f, 40.44f}, {x + .44f, y + .44f, 40.62f}, S, 0); m.box({x - .64f, y - .64f, 40.62f}, {x + .64f, y + .64f, 40.76f}, S, 0);
    m.lathe({{.26f, 40.76f}, {.29f, 40.82f}, {.22f, 40.90f}, {.17f, 41.02f}, {.21f, 41.10f}, {.33f, 41.16f}, {.41f, 41.30f}, {.43f, 41.55f}, {.41f, 41.80f}, {.44f, 41.90f}, {.60f, 41.98f}, {.62f, 42.03f}, {.60f, 42.08f}, {.46f, 42.08f}, {.38f, 42.02f}, {0, 41.96f}}, 16, {x, y, 0}, S); m.tint = {};
}
}
void areaStreetStair(World& w) {
    const float YI = 198.08f, YO = 199.08f;      // the edge of the floor behind them is at 199.05
    MeshBuilder& m = w.st;
    // piers, falling with the stair to a kerb beside the door; the two sides are not quite alike
    struct Q { float a, b, z; int f; }; for (const Q& q : {Q{-26.05f, -18.38f, 44.24f, 7}, Q{-18.38f, -12.42f, 42.42f, 11}, Q{-12.42f, -7.08f, 39.98f, 11}, Q{-7.08f, -2.75f, 36.44f, 3}, Q{-35.0f, -30.80f, 44.24f, 11}, Q{19.05f, 24.12f, 44.24f, 11}, Q{13.25f, 19.05f, 42.42f, 7}, Q{8.05f, 13.25f, 39.98f, 7}, Q{3.65f, 8.05f, 36.44f, 3}, Q{29.55f, 30.40f, 44.24f, 7}}) pier(w, q.a, q.b, YI, YO, 34.6f, q.z, q.f);
    { const float YO = 199.14f; for (vec2 g : {vec2{-30.80f, -26.05f}, vec2{24.12f, 29.55f}}) {      // open landings: only a coping level with the floor, and a rail
        m.tint = BODY; m.box({g.x, 198.4f, 34.6f}, {g.y, YO, 42.94f}, M_PINKGRANITE, 16 | 32 | 1 | 2); m.tint = CAP; m.box({g.x, 198.35f, 42.94f}, {g.y, YO + .10f, 43.09f}, M_JURA, 32); m.tint = JT; for (float z = 42.32f; z > 35; z -= .65f) m.quad({g.y, YO + .003f, z - .005f}, {g.x, YO + .003f, z - .005f}, {g.x, YO + .003f, z + .005f}, {g.y, YO + .003f, z + .005f}, M_SASH); m.tint = {}; rail(w, {g.x + .12f, 198.80f, 43.09f}, {g.y - .12f, 198.80f, 43.09f}, 1.0f); } }
    for (float x : {-31.15f, -25.35f, 23.42f, 29.97f}) lampPost(w, {x, 198.62f, 44.24f}); urn(w, -1.85f, 198.6f); urn(w, 2.75f, 198.6f);
    // handrails on both sides of each flight; lamps of amber glass set in the wall of the hall, a man's height over the steps
    for (int s = 0; s < 2; s++) { auto X = [&](float x) { return s ? .6f - x : x; }; for (float y : {194.95f, 197.95f}) { rail(w, {X(8.45f), y, 35.78f}, {X(14.95f), y, 39.33f}); rail(w, {X(16.95f), y, 39.33f}, {X(23.35f), y, 43.02f}); } const float xs = s ? -29.0f + .13f : 30.12f; rail(w, {xs, 193.45f, 43.02f}, {xs, 189.7f, 44.94f}); rail(w, {xs, 187.75f, 44.94f}, {xs, 184.95f, s ? 46.72f : 46.28f});
        const float bx[5][2] = {{10.6f, 38.6f}, {13.0f, 39.9f}, {15.7f, 40.9f}, {18.4f, 41.9f}, {20.0f, 42.8f}}; for (auto& b : bx) { m.tint = {60, 52, 46}; m.cyl({X(b[0]), 194.60f, b[1]}, {X(b[0]), 194.74f, b[1]}, .10f, .10f, 8, M_SASH); m.tint = {255, 150, 62}; m.sphere({X(b[0]), 194.75f, b[1]}, {.08f, .06f, .08f}, 8, M_GLOBE); m.tint = {}; light(w, {X(b[0]), 194.98f, b[1] - .05f}, {1.f, .42f, .14f}, 170, 4.5f); } }
    // the corner by Pupin: kerb of brick with a stone edge round the bed, an iron fence behind it, parapets of the lower terrace, a low coping round the bed at the foot
    auto wall = [&](float x0, float y0, float x1, float y1, float zb, float zt, Mat b, Tint t, float cap) { m.frame({0, 0, 0}); m.tint = t; m.box({x0, y0, zb}, {x1, y1, zt - cap}, b, 16 | 32); m.tint = CAP; m.box({x0 - .04f, y0 - .04f, zt - cap}, {x1 + .04f, y1 + .04f, zt}, M_JURA, 0); m.tint = {}; };
    wall(-35.02f, 184.86f, -29.86f, 185.10f, 46.2f, 47.08f, M_BRICK_RED, {204, 168, 165}, .09f); wall(-30.02f, 185.14f, -29.86f, 187.46f, 46.2f, 47.08f, M_BRICK_RED, {204, 168, 165}, .09f); m.tint = CAP; m.box({-29.90f, 184.82f, 42.6f}, {-29.06f, 187.50f, 47.08f}, M_JURA, 16); m.tint = {}; /* one block, flush with the coping that ends against it: between planter and flight: a shaft ten metres deep stood open here (flag 60; feb21 624) */ wall(-30.12f, 187.5f, -29.10f, 193.95f, 42.6f, 48.03f, M_JURA, {214, 210, 204}, .16f); wall(-35.02f, 193.12f, -30.16f, 193.92f, 42.6f, 46.80f, M_JURA, {214, 210, 204}, .14f); wall(-32.42f, 193.98f, -32.20f, YI, 42.8f, 43.57f, M_PINKGRANITE, BODY, .09f);
    m.tint = {30, 30, 32}; { const float x0 = -35.0f, x1 = -30.16f, y = 187.42f, z = 47.02f, h = .96f; for (float r : {.10f, h - .04f}) m.box({x0, y - .018f, z + r}, {x1, y + .018f, z + r + .035f}, M_IRON); for (int k = 0; k <= 2; k++) { const float x = x0 + (x1 - x0) * k / 2.f; m.box({x - .03f, y - .03f, z}, {x + .03f, y + .03f, z + h + .05f}, M_IRON, 32); } const int n = 42; for (int k = 0; k < n; k++) { const float x = x0 + (x1 - x0) * (k + .5f) / n; m.box({x - .009f, y - .009f, z + .1f}, {x + .009f, y + .009f, z + h}, M_IRON, 16 | 32); } }
    for (float x : {-33.0f, -30.2f}) { m.tint = {28, 28, 31}; m.cyl({x, 184.55f, w.groundZ(x, 184.55f)}, {x, 184.55f, w.groundZ(x, 184.55f) + .92f}, .055f, .055f, 10, M_IRON, false); m.sphere({x, 184.55f, w.groundZ(x, 184.55f) + .92f}, {.06f, .06f, .05f}, 8, M_IRON); } m.tint = {};
    Rng g(120); for (int k = 0; k < 9; k++) plant(w, k % 3 ? "azalea" : "tan", -34.6f + .55f * k, 186.2f + g.range(-.6f, .6f), g.range(.30f, .45f), g.range(.40f, .70f), {190, 172, 150}, 47.0f);
    for (int k = 0; k < 5; k++) plant(w, k & 1 ? "azalea" : "tan", -33.9f + g.range(-.7f, .9f), 194.8f + .7f * k, g.range(.6f, .95f), g.range(1.3f, 2.3f), {214, 202, 188}, 43.52f);
}
