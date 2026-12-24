// Sample boards of every main material, drawn only when SURFACE_TEST=1 (on the lawn north of Butler, facing south): for judging stone, brick, metal and wood at arm's
// length. Board k hangs at x = -20 + 1.3 k, 1.2 m wide and 1.6 high; before it lies the same material flat. Below, on the right, a rounded arris.
#include "campus.h"
#include <algorithm>
#include <cstdlib>
// SURFACE_TEST=2: prints, for every material, some upright and flat faces a walker can come close to
static void spots(World& w) {
    struct F { float a; vec3 p, n; }; std::vector<F> f[M_COUNT][2]; auto& b = w.st; for (size_t k = 0; k + 2 < b.i.size(); k += 3) { const Vtx &q = b.v[b.i[k]], &r = b.v[b.i[k + 1]], &t = b.v[b.i[k + 2]]; const vec3 c = (q.p + r.p + t.p) * (1 / 3.f), n = unpackN(q.n); const float a = length(cross(r.p - q.p, t.p - q.p)) / 2; if (a < .25f || std::fabs(c.x) > 260 || std::fabs(c.y) > 320) continue; const bool up = n.z > .95f; if (!up && std::fabs(n.z) > .2f) continue;
        const float h = c.z - w.groundZ(c.x + n.x * .6f, c.y + n.y * .6f); if (up ? std::fabs(h) > 1.2f : h < .5f || h > 3) continue; f[q.mat][up].push_back({a, c, n}); }
    for (int m = 0; m < M_COUNT; m++) for (int u = 0; u < 2; u++) { auto& v = f[m][u]; std::sort(v.begin(), v.end(), [](const F& x, const F& y) { return x.a > y.a; }); std::vector<vec3> had; for (auto& x : v) { bool near = false; for (auto& y : had) near |= length(x.p - y) < 25; if (near) continue; had.push_back(x.p); printf("SPOT %d %d %.2f %.2f %.2f %.3f %.3f %.1f\n", m, u, x.p.x, x.p.y, x.p.z, x.n.x, x.n.y, x.a); if (had.size() > 7) break; } }
    for (size_t k = 0; k < w.protos.size(); k++) { auto& P = w.protos[k]; if (P.foliage || P.radius < .15f) continue; int n = 0; for (auto& q : w.inst[k]) if (std::fabs(q.p.x) < 130 && std::fabs(q.p.y) < 230 && std::fabs(q.p.z - w.groundZ(q.p.x, q.p.y)) < 1.5f && n++ < 2) printf("INST %s %.2f %.2f %.2f %.2f %.2f\n", P.name.c_str(), q.p.x, q.p.y, q.p.z, q.yaw, P.radius); }
}
static void build(World& w) {
    if (!getenv("SURFACE_TEST")) return; MeshBuilder& b = w.st; const float z = w.groundZ(0, -150) + .02f;
    struct B { Mat m; Tint t; int e1 = 0, e3 = 0; bool flat = false; };      // e1: phase, e3: height of a course (1 = 1 cm)
    const B L[] = {{M_LIMESTONE, {250, 244, 232}, 1, 60}, {M_PINKGRANITE, {255, 255, 255}, 0, 46}, {M_GRANITE_PALE, {190, 186, 180}, 0, 46}, {M_MARBLE, {250, 248, 242}, 0, 50}, {M_TERRACOTTA, {250, 244, 232}, 0, 40}, {M_BRICK_HALL, {238, 226, 226}}, {M_BRICK_RED, {255, 255, 255}}, {M_BRICK_BUFF, {255, 255, 255}}, {M_BRICK_CHAPEL, {255, 255, 255}},
        {M_SCHIST, {255, 255, 255}}, {M_CONCRETE, {255, 255, 255}}, {M_PRECAST, {255, 255, 255}}, {M_PALESTONE, {250, 244, 232}, 0, 40}, {M_BLUESTONE, {255, 255, 255}}, {M_BRONZE, {150, 146, 140}}, {M_VERDIGRIS, {255, 255, 255}}, {M_IRON, {255, 255, 255}}, {M_COPPER, {255, 255, 255}}, {M_SLATE, {255, 255, 255}}, {M_WOOD, {92, 62, 44}}, {M_SASH, {120, 126, 120}},
        {M_HERRINGBONE, {255, 255, 255}, 0, 0, true}, {M_HEX, {255, 255, 255}, 0, 0, true}, {M_ASPHALT, {255, 255, 255}, 0, 0, true}, {M_SIDEWALK, {255, 255, 255}, 0, 0, true}, {M_SLAB, {255, 255, 255}, 0, 0, true}, {M_KERB, {255, 255, 255}, 0, 0, true}, {M_SETT, {255, 255, 255}, 0, 0, true}, {M_SOIL, {255, 255, 255}, 0, 0, true}, {M_MULCH, {255, 255, 255}, 0, 0, true}, {M_GRAVEL, {255, 255, 255}, 0, 0, true}, {M_ALU, {255, 255, 255}}};
    float x = -20; for (auto& q : L) { const size_t v0 = b.v.size(); b.frame({x, -150, z}); b.tint = q.t; if (!q.flat) b.box({0, 0, .3f}, {1.2f, .3f, 1.9f}, q.m); b.box({0, -1.6f, 0}, {1.2f, -.2f, .3f}, q.m); for (size_t k = v0; k < b.v.size(); k++) { b.v[k].ex[0] = 255; b.v[k].ex[1] = uint8_t(q.e1); b.v[k].ex[3] = uint8_t(q.e3); } x += 1.3f; }
    b.frame({0, 0, 0}); b.tint = {}; fprintf(stderr, "surface test: z %.3f\n", z);
}
static Own reg({}, build);
static void find(World& w) { const char* e = getenv("SURFACE_TEST"); if (e && *e == '2') spots(w); }
static Own reg2({}, find, 2);
