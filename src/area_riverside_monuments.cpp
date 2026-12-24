// The monuments of Riverside Drive between 112th and 116th Street. The figures come from tools/blender/river_statues.py; sizes from the lists of the Parks Department.
#include "campus.h"
static void block(World& w, vec3 c, float hx, float hy, float h) { vec3 q[4] = {{c.x - hx, c.y - hy, c.z}, {c.x + hx, c.y - hy, c.z}, {c.x + hx, c.y + hy, c.z}, {c.x - hx, c.y + hy, c.z}}; for (int k = 0; k < 4; k++) { vec3 a = q[k], b = q[(k + 1) % 4], u{0, 0, h}; for (vec3 p : {a, b, b + u, a, b + u, a + u}) w.colTri.push_back(p); } }
// Woman's Health Protective Association, 1910: a stele 3.43 m high with two women lifting a lamp, a drinking bowl before it, a bench with a back at either side; 6.3 m wide, of marble. Front along local +X.
void healthFountain(World& w, float x, float y, float z) {
    auto& m = w.st; m.frame({x, y, z}); m.tint = {236, 230, 220}; const Mat M = M_MARBLE;
    m.box({-.62f, -3.30f, -.4f}, {.95f, 3.30f, .12f}, M, 16); m.box({-.44f, -.98f, .12f}, {.46f, .98f, .34f}, M, 16 | 32); m.box({-.36f, -.88f, .34f}, {.36f, .88f, .92f}, M, 16 | 32); m.box({-.41f, -.94f, .92f}, {.41f, .94f, 1.00f}, M, 16);
    m.box({-.33f, -.86f, 1.00f}, {.16f, .86f, 3.02f}, M, 16 | 32); for (float s : {-1.f, 1.f}) { m.box({.16f, s * .80f - .08f, 1.00f}, {.33f, s * .80f + .08f, 2.96f}, M, 16 | 32); m.box({.14f, s * .80f - .11f, 2.90f}, {.36f, s * .80f + .11f, 3.02f}, M, 16); }
    m.box({-.36f, -.90f, 3.02f}, {.37f, .90f, 3.20f}, M, 16); m.box({-.42f, -.97f, 3.20f}, {.43f, .97f, 3.27f}, M, 16); { const float f = .40f, W = .92f, a = 3.27f, b = 3.44f; m.tri({f, -W, a}, {f, W, a}, {f, 0, b}, M); m.tri({-f, W, a}, {-f, -W, a}, {-f, 0, b}, M); m.quad({f, 0, b}, {f, W, a}, {-f, W, a}, {-f, 0, b}, M); m.quad({f, -W, a}, {f, 0, b}, {-f, 0, b}, {-f, -W, a}, M); }
    w.put("rp_stele", {x + .20f, y, z + 1.00f}, PI / 2, 0, 0, {}, 1, .5f);
    m.frame({x + .56f, y, z}); m.lathe({{.20f, .12f}, {.18f, .20f}, {.105f, .28f}, {.095f, .62f}, {.15f, .70f}, {.34f, .82f}, {.37f, .90f}, {.35f, .93f}, {.31f, .90f}, {.20f, .82f}, {0, .80f}}, 32, {0, 0, 0}, M); m.tint = {}; m.frame({x + .34f, y, z}); m.cyl({0, 0, 1.12f}, {.12f, 0, 1.13f}, .022f, .014f, 8, M_BRONZE); m.frame({x, y, z}); m.tint = {236, 230, 220};
    for (float s : {-1.f, 1.f}) { auto Y = [&](float a, float b) { return s > 0 ? vec2{a, b} : vec2{-b, -a}; }; auto bx = [&](float x0, float a, float z0, float x1, float b, float z1, int f) { vec2 q = Y(a, b); m.box({x0, q.x, z0}, {x1, q.y, z1}, M, f); };
        bx(-.24f, .90f, .46f, .34f, 3.02f, .55f, 16); for (float a : {.98f, 2.02f}) bx(-.12f, a, .12f, .24f, a + .14f, .46f, 16 | 32); bx(-.33f, .88f, .12f, -.20f, 3.02f, 1.16f, 16 | 32); bx(-.37f, .88f, 1.16f, -.16f, 3.06f, 1.25f, 16);      // seat, feet, back with its coping
        bx(-.35f, 3.00f, .12f, .36f, 3.16f, .74f, 16 | 32); vec2 q = Y(3.00f, 3.16f); m.cyl({.26f, q.x, .74f}, {.26f, q.y, .74f}, .10f, .10f, 18, M); m.cyl({-.27f, q.x, 1.10f}, {-.27f, q.y, 1.10f}, .16f, .16f, 18, M); }
    m.tint = {}; m.frame({0, 0, 0}); block(w, {x, y, z}, .46f, 1.0f, 3.4f); for (float s : {-1.f, 1.f}) { block(w, {x - .27f, y + s * 2.f, z}, .1f, 1.1f, 1.2f); block(w, {x + .05f, y + s * 1.98f, z + .1f}, .28f, 1.05f, .44f); } }
static void ring(MeshBuilder& m, float hx, float hy, float z0, float z1, Mat M, int f = 16) { m.box({-hx, -hy, z0}, {hx, hy, z1}, M, f); }
void driveStatue(World& w, float x, float y, float z, bool kossuth) {      // both look west over the Drive
    auto& m = w.st; m.frame({x, y, z}); const Mat M = M_PINKGRANITE; const float yaw = -PI / 2;
    if (kossuth) {      // Milford granite, 6.7 m each way; the pair at the foot stands on the lowest block
        m.tint = {236, 226, 220}; for (int k = 0; k < 3; k++) ring(m, 3.35f - .42f * k, 3.35f - .42f * k, k ? .17f * k : -.6f, .17f * (k + 1), M); m.box({-2.10f, -1.55f, .51f}, {1.55f, 1.55f, 1.02f}, M, 16 | 32); ring(m, 1.22f, 1.22f, 1.02f, 1.70f, M, 16 | 32); ring(m, 1.30f, 1.30f, 1.70f, 1.82f, M); ring(m, .98f, .98f, 1.82f, 4.02f, M, 16 | 32); ring(m, 1.06f, 1.06f, 4.02f, 4.16f, M); ring(m, 1.16f, 1.16f, 4.16f, 4.30f, M); ring(m, .86f, .86f, 4.30f, 4.46f, M);
        m.tint = {}; w.put("rp_kossuth", {x, y, z + 4.54f}, yaw, 0, 0, {}, .92f, .5f); w.put("rp_kpair", {x - 1.62f, y, z + 1.10f}, yaw, 0, 0, {}, .86f, .5f); m.box({-1.012f, -.62f, 2.7f}, {-.98f, .62f, 3.5f}, M_BRONZE, 8); block(w, {x, y, z}, 1.6f, 1.6f, 5); block(w, {x - 1.6f, y, z}, .5f, 1.5f, 1.02f);
        for (int k = 0; k < 3; k++) { const float h = 3.35f - .42f * k, t = z + .17f * float(k + 1); for (vec3 p : {vec3{x - h, y - h, t}, vec3{x + h, y - h, t}, vec3{x + h, y + h, t}, vec3{x - h, y - h, t}, vec3{x + h, y + h, t}, vec3{x - h, y + h, t}}) w.colTri.push_back(p); } }
    else {
        m.tint = {226, 222, 216}; const Mat G = M_GRANITE; ring(m, 1.75f, 1.75f, -.5f, .16f, G); ring(m, 1.40f, 1.40f, .16f, .34f, G); ring(m, 1.02f, 1.02f, .34f, .92f, G, 16 | 32); ring(m, 1.08f, 1.08f, .92f, 1.00f, G); ring(m, .84f, .84f, 1.00f, 2.24f, G, 16 | 32); ring(m, .92f, .92f, 2.24f, 2.38f, G);
        m.tint = {}; w.put("rp_tilden", {x, y, z + 2.48f}, yaw, 0, 0, {}, 1.05f, .5f); block(w, {x, y, z}, 1.05f, 1.05f, 4); block(w, {x, y, z}, 1.75f, 1.75f, .16f); }
    m.tint = {}; m.frame({0, 0, 0});
}
