// What windows mirror. A 1 m map of the finished world, made when it loads: height of the highest surface, colour of the walls and of what lies on top, and the bare crowns of the trees.
// shaders/mirror.frag follows every reflected ray through it, so that a pane shows the true outline of the roofs and trees across the way against the sky.
#include "render.h"
#include <cstring>
#include <thread>
static const float OX = -470, OY = -780; static const int GW = 960, GH = 1420;
static vec3 colourOf(const Vtx& a, const std::vector<vec3>& mean) {
    static const vec3 cw[8] = {{.150f, .114f, .100f}, {.30f, .255f, .195f}, {.42f, .385f, .32f}, {.20f, .15f, .125f}, {.4f, .38f, .35f}, {.27f, .20f, .16f}, {.155f, .112f, .102f}, {.34f, .3f, .26f}};
    if (a.mat == M_CITYWALL) return cw[a.ex[3] & 7]; if (a.mat == M_CITYROOF) return vec3{a.c[0] / 255.f * (a.c[0] / 255.f), a.c[1] / 255.f * (a.c[1] / 255.f), a.c[2] / 255.f * (a.c[2] / 255.f)} * .88f; const MatDef& d = kMat[a.mat]; vec3 m = d.flags == 16 || d.metal > .5f ? vec3{1, 1, 1} : mean[d.layer]; auto t = [](uint8_t c) { return c / 255.f * (c / 255.f); }; return {std::min(.85f, m.x * d.r * t(a.c[0])), std::min(.85f, m.y * d.g * t(a.c[1])), std::min(.85f, m.z * d.b * t(a.c[2]))};
}
static bool masonry(int m) { for (int k : {M_ECBRICK, M_BRICK_CHAPEL, M_BRICK_WING, M_BRICK_PRESSED, M_STACKBRICK, M_PALESTONE, M_BRICK_HALL, M_BRICK_RED, M_BRICK_BUFF, M_BRICK_PALE, M_BRICK_MIXED, M_LIMESTONE, M_GRANITE, M_GRANITE_PALE, M_PINKGRANITE, M_SCHIST, M_ASHLAR, M_CONCRETE, M_TERRACOTTA, M_MARBLE, M_STONEWALL, M_CITYWALL}) if (m == k) return true; return false; }
void MirrorMap::build(const World& w, const std::vector<vec3>& mean) {
    const size_t N = size_t(GW) * GH; auto& m = w.st; size_t nt = m.i.size() / 3; std::vector<float> top(N, -1e9f); std::vector<vec3> tc(N, vec3{.2f, .19f, .18f}); std::vector<vec4> wc(N, vec4{0, 0, 0, 0});
    const int B = 4; parallelFor(B, [&](int b) {        // each thread keeps one band of the map
        int j0 = GH * b / B, j1 = GH * (b + 1) / B - 1;
        for (size_t t = 0; t < nt; t++) {
            const Vtx &A = m.v[m.i[t * 3]], &Bv = m.v[m.i[t * 3 + 1]], &C = m.v[m.i[t * 3 + 2]]; vec3 a = A.p, q = Bv.p, c = C.p; float y0 = std::min({a.y, q.y, c.y}) - OY, y1 = std::max({a.y, q.y, c.y}) - OY; if (y1 < j0 || y0 > j1 + 1) continue; float x0 = std::min({a.x, q.x, c.x}) - OX, x1 = std::max({a.x, q.x, c.x}) - OX; if (x1 < 0 || x0 >= GW) continue;
            vec3 n = cross(q - a, c - a); float det = n.z, ar = length(n); if (ar < 1e-6f) continue;
            if (std::fabs(det) > .05f * ar) {
                vec3 col = colourOf(A, mean); for (int j = std::max(j0, int(y0)); j <= std::min(j1, int(y1)); j++) for (int i = std::max(0, int(x0)); i <= std::min(GW - 1, int(x1)); i++) { float px = OX + i + .5f - a.x, py = OY + j + .5f - a.y, u = (px * (c.y - a.y) - (c.x - a.x) * py) / det, v = ((q.x - a.x) * py - px * (q.y - a.y)) / det; if (u < 0 || v < 0 || u + v > 1) continue; size_t k = size_t(j) * GW + i; float z = a.z + (q.z - a.z) * u + (c.z - a.z) * v; if (z > top[k]) { top[k] = z; tc[k] = col; } }
            } else if (ar > .4f && masonry(A.mat)) {
                vec3 col = colourOf(A, mean), e = std::fabs(q.x - a.x) + std::fabs(q.y - a.y) > std::fabs(c.x - a.x) + std::fabs(c.y - a.y) ? q : c; int s = 1 + int(length(vec2{e.x - a.x, e.y - a.y})); float g = ar / (s + 1);
                for (int h = 0; h <= s; h++) { int i = int(a.x + (e.x - a.x) * h / s - OX), j = int(a.y + (e.y - a.y) * h / s - OY); if (i < 0 || i >= GW || j < j0 || j > j1) continue; vec4& o = wc[size_t(j) * GW + i]; o.x += col.x * g; o.y += col.y * g; o.z += col.z * g; o.w += g; }
            }
        }
    });
    for (int pass = 0; pass < 2; pass++) { std::vector<vec4> o(N); parallelFor(GH, [&](int j) { for (int i = 0; i < GW; i++) { vec4 s{0, 0, 0, 0}; for (int d = -2; d <= 2; d++) { int x = pass ? i : i + d, y = pass ? j + d : j; if (x < 0 || y < 0 || x >= GW || y >= GH) continue; const vec4& q = wc[size_t(y) * GW + x]; s.x += q.x; s.y += q.y; s.z += q.z; s.w += q.w; } o[size_t(j) * GW + i] = s; } }, 32); wc.swap(o); }
    // crowns: an egg between the lowest twigs and the top of every tree, thin at its edge
    std::vector<vec4> cr(N, vec4{0, 0, 0, 0});
    for (size_t k = 0; k < w.protos.size(); k++) {
        auto& P = w.protos[k]; if (P.name.compare(0, 5, "tree_") || w.inst[k].empty()) continue; int l = P.nlod - 1; while (l > 0 && P.lod[l].v.empty()) l--; /* the far model of a tree is a thing of its own (trees.cpp) */ const Mesh& g = P.lod[l]; float R = 0, H = 0; for (auto& v : g.v) { H = std::max(H, v.p.z); if (v.p.z > 2) R = std::max(R, std::sqrt(v.p.x * v.p.x + v.p.y * v.p.y)); }
        for (auto& in : w.inst[k]) { float r = R * in.scale, h = H * in.scale, zc = in.p.z + h * .62f, hh = h * .40f; int ri = int(r) + 1, ci = int(in.p.x - OX), cj = int(in.p.y - OY); for (int j = std::max(0, cj - ri); j <= std::min(GH - 1, cj + ri); j++) for (int i = std::max(0, ci - ri); i <= std::min(GW - 1, ci + ri); i++) { float dx = OX + i + .5f - in.p.x, dy = OY + j + .5f - in.p.y, q = 1 - (dx * dx + dy * dy) / (r * r); if (q <= 0) continue; float s = std::sqrt(q) * hh, z1 = zc + s, z0 = zc - s; vec4& o = cr[size_t(j) * GW + i]; if (o.z <= 0) o = {z1, z0, .085f, 0}; else { o.x = std::max(o.x, z1); o.y = std::min(o.y, z0); o.z = std::min(.13f, o.z + .02f); } } }
    }
    hgt.resize(N * 4); wall.resize(N * 4); roof.resize(N * 4); auto q8 = [](float c) { return uint8_t(clampf(std::sqrt(std::max(c, 0.f)) * 255 + .5f, 0, 255)); };
    parallelFor(GH, [&](int j) { for (int i = 0; i < GW; i++) { size_t k = size_t(j) * GW + i; if (top[k] < -1e8f) top[k] = w.terrain.at(OX + i + .5f, OY + j + .5f); hgt[k * 4] = top[k]; hgt[k * 4 + 1] = cr[k].x; hgt[k * 4 + 2] = cr[k].y; hgt[k * 4 + 3] = cr[k].z; vec4 c = wc[k]; vec3 a = c.w > 0 ? vec3{c.x, c.y, c.z} * (1 / c.w) : vec3{.36f, .31f, .26f}; uint8_t* o = &wall[k * 4]; o[0] = q8(a.x); o[1] = q8(a.y); o[2] = q8(a.z); o[3] = 255; o = &roof[k * 4]; o[0] = q8(tc[k].x); o[1] = q8(tc[k].y); o[2] = q8(tc[k].z); o[3] = 255; } }, 32);
}
vec4 MirrorMap::rect() const { return {OX, OY, 1.f / GW, 1.f / GH}; } int MirrorMap::nx() const { return GW; } int MirrorMap::ny() const { return GH; }
