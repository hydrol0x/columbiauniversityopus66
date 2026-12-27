// The low granite walls people sit on between Lerner Hall, the south-west corner of South Lawn and Butler Library's west side: faces of blocks 1.2 m long under coping
// slabs half a metre deep, louvred step lights let into the faces, the three steps to the lawn's gate. Read off seconds 196 to 226 of the owner's film (the wall stands
// 40 to 46 cm over the bricks, its top level) and the 2017 lidar.
#include "campus.h"
#include "railkit.h"
#include <functional>
Tint stoneTint(vec3 albedo); void paleStone(MeshBuilder& b, size_t v0, float top);      // stonework.cpp
float lernerWallTop(float x) {      // top of the wall before Lerner's glass, read off seconds 188 to 196 and the lidar; its short last piece past x -54.9 lies lower
    static const float X[] = {-78.25f, -77.8f, -75.f, -72.6f, -70.8f, -66.f, -60.f, -54.9f, -54.85f}, Z[] = {40.13f, 40.13f, 40.18f, 40.50f, 40.72f, 40.80f, 40.77f, 40.68f, 40.60f}; for (int k = 0; k < 8; k++) if (x < X[k + 1]) return mixf(Z[k], Z[k + 1], clampf((x - X[k]) / (X[k + 1] - X[k]), 0, 1)); return Z[8]; }
namespace {
using Height = std::function<float(vec2)>;
const Mat G = M_GRANITE_PALE;
// p runs with the open side on its right; top and foot give the heights; w the depth of the coping. The last block of a run is as long as is left.
void sitWall(World& w, const std::vector<vec2>& p, float wd, const Height& top, const Height& foot, const std::vector<float>& lights = {}, float shade = 1) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); const size_t v0 = b.v.size(); const float TH = .115f, OV = .012f; float run = 0;
    for (size_t s = 0; s + 1 < p.size(); s++) {
        const vec2 a = p[s], c = p[s + 1], d = normalize(c - a), n{d.y, -d.x}; const float L = length(c - a);      // n points to the open side
        auto turn = [&](size_t k) -> float { if (k == 0 || k + 1 >= p.size()) return 0; const vec2 e = normalize(p[k] - p[k - 1]), f = normalize(p[k + 1] - p[k]); return e.x * f.y - e.y * f.x; };      // > 0: an outer corner (the open side lies outside)
        const float t0 = turn(s), t1 = turn(s + 1);
        auto at = [&](float x, float y, float z) { const vec2 q = a + d * x + n * y; return vec3{q.x, q.y, z}; }; auto zt = [&](float x) { return top(a + d * x); }; auto zf = [&](float x) { return foot(a + d * x + n * .1f) - .25f; };
        const float S = 1.22f; const int N = std::max(1, int(L / S + .5f));
        for (int k = 0; k < N; k++) {      // the face
            const float x0 = L * k / N + .003f, x1 = L * (k + 1) / N - .003f, h = hashf(int(std::floor(run * 3)) + k, int(s) + 7); const uint8_t t = uint8_t(118 + 16 * h); b.tint = stoneTint(vec3{.290f, .272f, .252f} * (shade * t / 126.f));
            const float g0 = foot(a + d * x0 + n * .1f), g1 = foot(a + d * x1 + n * .1f), up0 = zt(x0) - TH, up1 = zt(x1) - TH, run0 = hashf(int(std::floor(run * 7)) + k, 31); const float R[5][2] = {{0, .62f}, {.10f + .06f * run0, .86f}, {.45f, 1.f}, {.82f, .97f}, {1, .80f}};      // splashed at the foot, a dirty line under the coping
            const Tint T0 = b.tint; b.quad(at(x0, 0, zf(x0)), at(x1, 0, zf(x1)), at(x1, 0, g1), at(x0, 0, g0), G); for (int r = 0; r < 4; r++) { const size_t q0 = b.v.size(); b.quad(at(x0, 0, mixf(g0, up0, R[r][0])), at(x1, 0, mixf(g1, up1, R[r][0])), at(x1, 0, mixf(g1, up1, R[r + 1][0])), at(x0, 0, mixf(g0, up0, R[r + 1][0])), G); for (size_t i = q0; i < b.v.size(); i++) { const float m = i - q0 < 2 ? R[r][1] : R[r + 1][1]; b.v[i].c[0] = uint8_t(T0.r * m); b.v[i].c[1] = uint8_t(T0.g * m * .995f); b.v[i].c[2] = uint8_t(T0.b * m * .98f); } } b.tint = {58, 54, 50}; if (k + 1 < N) b.quad(at(x1, -.006f, zf(x1)), at(x1 + .006f, -.006f, zf(x1)), at(x1 + .006f, -.006f, zt(x1) - TH), at(x1, -.006f, zt(x1) - TH), G);
        }
        const float c0 = t0 > .5f ? wd : t0 < -.5f ? -std::max(0.f, wd - L) : 0, c1 = t1 > .5f ? L + OV : L; const int M = std::max(1, int((c1 - c0) / 1.38f + .5f));
        for (int k = 0; k < M; k++) {      // the coping: rounded front edge, open joints
            const float x0 = c0 + (c1 - c0) * k / M + .003f, x1 = c0 + (c1 - c0) * (k + 1) / M - .003f, h = hashf(int(std::floor(run * 5)) + k * 3, int(s) + 19); b.tint = stoneTint(vec3{.335f, .320f, .300f} * (shade * (.92f + .16f * h)));
            const float q[5][2] = {{OV, -TH}, {OV, -.018f}, {OV - .005f, -.005f}, {OV - .018f, 0}, {-wd, 0}}; for (int e = 0; e < 4; e++) b.quad(at(x0, q[e][0], zt(x0) + q[e][1]), at(x1, q[e][0], zt(x1) + q[e][1]), at(x1, q[e + 1][0], zt(x1) + q[e + 1][1]), at(x0, q[e + 1][0], zt(x0) + q[e + 1][1]), G);
            b.quad(at(x0, 0, zt(x0) - TH), at(x1, 0, zt(x1) - TH), at(x1, OV, zt(x1) - TH), at(x0, OV, zt(x0) - TH), G); b.quad(at(x1, -wd, zt(x1) - TH), at(x0, -wd, zt(x0) - TH), at(x0, -wd, zt(x0)), at(x1, -wd, zt(x1)), G);
            for (int e = 0; e < 2; e++) { const float x = e ? x1 : x0; const bool end = (e && k + 1 == M) || (!e && !k); if (end || length(at(x, 0, 0) - at(c0, 0, 0)) < 6) { vec3 A = at(x, OV, zt(x) - TH), B = at(x, -wd, zt(x) - TH), C = at(x, -wd, zt(x)), D = at(x, OV, zt(x)); if (e) b.quad(A, B, C, D, G); else b.quad(B, A, D, C, G); } }
        }
        b.tint = stoneTint(vec3{.262f, .246f, .228f} * shade); { const float e0 = std::max(c0, .003f), e1 = L - .003f; for (int k = 0; k < M; k++) { const float x0 = e0 + (e1 - e0) * k / M, x1 = e0 + (e1 - e0) * (k + 1) / M; b.quad(at(x1, -wd, zf(x1)), at(x0, -wd, zf(x0)), at(x0, -wd, zt(x0) - TH), at(x1, -wd, zt(x1) - TH), G); } }      // in pieces like the coping: it bends with the ground      // its back, seen where no bed lies behind it
        if (!s || s + 2 == p.size()) for (int e = 0; e < 2; e++) { if (e ? s + 2 != p.size() : s != 0) continue; const float x = e ? L - .003f : .003f; b.tint = stoneTint({.275f, .258f, .240f}); vec3 A = at(x, 0, zf(x)), B = at(x, -wd, zf(x)), C = at(x, -wd, zt(x) - TH), D = at(x, 0, zt(x) - TH); if (e) b.quad(A, B, C, D, G); else b.quad(B, A, D, C, G); }      // the open ends
        const vec3 lo = at(0, 0, zf(0)), hi = at(L, 0, zf(L)), lb = at(0, -wd, zf(0)), hb = at(L, -wd, zf(L)); auto up = [&](vec3 q, float x) { return vec3{q.x, q.y, zt(x)}; }; const vec3 A = up(lo, 0), B = up(hi, L), C = up(hb, L), D = up(lb, 0);
        for (vec3 q : {lo, hi, B, lo, B, A, hb, lb, D, hb, D, C, A, B, C, A, C, D, lb, lo, A, lb, A, D, hi, hb, C, hi, C, B}) w.colTri.push_back(q);
        for (float x : lights) if (x >= run && x < run + L) { const float u = x - run, z = zt(u) - TH - .075f; w.put("step_louvre", at(u, .002f, z), std::atan2(d.y, d.x)); }
        run += L;
    }
    for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[1] = 255;      // the joints are modelled
    paleStone(b, v0, 60.f); b.tint = {}; b.frame({0, 0, 0});
}
void soil(World& w, float x0, float x1, float y0, float y1, const Height& z) { auto& v = w.ground["mulch"]; const int n = std::max(1, int((y1 - y0) / 3.f)), m = std::max(1, int((x1 - x0) / 3.f)); for (int i = 0; i < m; i++) for (int j = 0; j < n; j++) { auto q = [&](int a, int c) { const vec2 r{mixf(x0, x1, float(a) / m), mixf(y0, y1, float(c) / n)}; return vec3{r.x, r.y, z(r)}; }; v.push_back({q(i, j), q(i + 1, j), q(i + 1, j + 1)}); v.push_back({q(i, j), q(i + 1, j + 1), q(i, j + 1)}); } }
void build(World& w) {
    {   MeshBuilder m; m.tint = {150, 146, 138}; const float X = .155f, Z = .062f;      // frame of cast metal round four slanting blades
        m.box({-X, -.010f, -Z}, {X, .02f, -Z + .012f}, M_IRON, 8); m.box({-X, -.010f, Z - .012f}, {X, .02f, Z}, M_IRON, 8); for (float s : {-1.f, 1.f}) m.box({s > 0 ? X - .012f : -X, -.010f, -Z + .012f}, {s > 0 ? X : -X + .012f, .02f, Z - .012f}, M_IRON, 8 | 16 | 32);
        m.tint = {52, 50, 48}; m.quad({-X, -.0005f, -Z}, {X, -.0005f, -Z}, {X, -.0005f, Z}, {-X, -.0005f, Z}, M_IRON); m.tint = {168, 164, 156}; for (int k = 0; k < 5; k++) { const float x = -X + .034f + k * (2 * X - .068f) / 4; m.box({x - .009f, -.009f, -Z + .010f}, {x + .009f, .0f, Z - .010f}, M_IRON, 8 | 16 | 32); }
        Proto p; p.name = "step_louvre"; p.radius = .2f; p.dist[0] = 45; p.shadow = false; p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p)); }
    auto g = [&w](vec2 q) { return w.groundZ(q.x, q.y); };
    // South Lawn's corner: from its south end by the ramp up to the steps, and on the other side of them
    const float zs = 40.53f, XF = -45.60f; const Height lawn = [&](vec2 q) { return zs - .045f * clampf((-q.y - 192.f) / 11.f, 0, 1); };
    sitWall(w, {{XF, -191.0f}, {XF, -203.42f}}, .50f, lawn, g, {3.05f, 6.6f, 10.2f}); sitWall(w, {{XF, -186.9f}, {XF, -189.30f}}, .50f, [&](vec2) { return zs; }, g);
    soil(w, -45.12f, -44.30f, -203.4f, -191.0f, [&](vec2 q) { return std::max(lawn(q) - .03f, g(vec2{-44.35f, q.y}) + .012f); });
    {   MeshBuilder& b = w.st; const size_t v0 = b.v.size(); const float y0 = -191.0f, y1 = -189.30f, zb = g({XF - .2f, -190.1f}), R = (zs + .02f - zb) / 3, T = .335f; b.tint = stoneTint({.352f, .340f, .322f});      // three risers, the last tread runs to the gate
        for (int k = 0; k < 3; k++) { const float x = XF + .02f + k * T, z = zb + (k + 1) * R, xe = k == 2 ? -44.10f : x + T + .02f; b.quad({x, y1, z - R - .1f}, {x, y0, z - R - .1f}, {x, y0, z - .014f}, {x, y1, z - .014f}, G); b.quad({x, y1, z - .014f}, {x, y0, z - .014f}, {x + .014f, y0, z}, {x + .014f, y1, z}, G); b.quad({x + .014f, y0, z}, {xe, y0, z}, {xe, y1, z}, {x + .014f, y1, z}, G); for (vec3 q : {vec3{x, y1, z - R}, vec3{x, y0, z - R}, vec3{x, y0, z}, vec3{x, y1, z - R}, vec3{x, y0, z}, vec3{x, y1, z}, vec3{x, y0, z}, vec3{xe, y0, z}, vec3{xe, y1, z}, vec3{x, y0, z}, vec3{xe, y1, z}, vec3{x, y1, z}}) w.colTri.push_back(q); }
        paleStone(b, v0, 60.f); b.tint = {}; }
    // Butler's west bed: along the foot of the ramp and down the lane in one straight line (sept 220, kid 2602; the step of a brick's length it had here cut a light in two)
    {   // before Lerner: wall, a strip of bark, a row of low box balls grown together, the wire fence of the lawn (sept 186 to 196)
        const Height top = [](vec2 q) { return lernerWallTop(q.x); };
        sitWall(w, {{-77.82f, -189.02f}, {-54.9f, -189.02f}}, .50f, top, g, {10.92f, 14.52f, 18.12f, 21.72f}, .82f); sitWall(w, {{-54.89f, -188.88f}, {-50.62f, -188.88f}}, .46f, [](vec2) { return 40.60f; }, g, {}, .82f);
        int k = 0; for (float x = -70.6f; x < -51.2f; x += .77f, k++) { const float u = hashf(k, 188), v = hashf(k, 187); if (std::fabs(x + 68.1f) < .55f) continue; plant(w, "box", x + (u - .5f) * .14f, -187.32f + (v - .5f) * .16f, .37f + .08f * u, .60f + .14f * v, {206, 220, 178}); }
        rk::meshFence(w, {{-73.3f, -186.50f}, {-52.3f, -186.50f}}, .95f, 2.43f);
        // the raised earth ends upright behind the hedge at the walk; below the hedge one looked under it
        { auto& m = w.st; m.frame({0, 0, 0}); m.tint = {122, 108, 92}; m.box({-50.66f, -188.80f, 39.9f}, {-50.595f, -187.86f, lernerWallTop(-50.6f) - .055f}, M_SOIL, 16); m.tint = {}; } }
    const Height bed = [&](vec2 q) { return q.y > -208.2f ? 40.545f : 40.545f - (40.08f - w.groundZ(-46.2f, q.y)); };
    sitWall(w, {{-38.4f, -207.37f}, {-43.0f, -207.37f}}, .30f, [&](vec2 q) { return std::max(40.545f, w.groundZ(q.x, -207.0f) + .13f); }, [&](vec2 q) { return w.groundZ(q.x, -207.0f); });
    sitWall(w, {{-43.0f, -207.37f}, {-45.67f, -207.37f}, {-45.67f, -256.f}}, .48f, bed, g, {3.05f, 4.93f, 11.5f, 18.1f, 24.7f, 31.3f, 37.9f, 44.5f});
    soil(w, -45.22f, -40.72f, -256.f, -207.80f, [&](vec2 q) { return bed(q) - .06f; });
    rk::hoops(w, {{-91.14f, -179.55f}, {-89.33f, -181.42f}, {-83.27f, -181.42f}, {-81.78f, -179.93f}, {-81.78f, -155.27f}, {-83.17f, -153.78f}, {-89.53f, -153.78f}, {-91.14f, -155.47f}, {-91.14f, -179.55f}}, .40f, .20f);      // round the lawn before Furnald, 20 cm inside its kerb (sept 158 to 172)
    rk::hoops(w, {{-44.72f, -207.95f}, {-44.72f, -227.5f}}, .40f, .20f, .44f);
}
}  // namespace
static Own reg({}, build, 1);
