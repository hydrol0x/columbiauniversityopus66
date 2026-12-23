// The close of the Cathedral of St John the Divine: its ground, taken from the city's lidar (assets/world/close_z.bin, bare earth every 2 m).
#include "cathedral.h"
namespace {
struct Grid { float x0 = 0, y0 = 0, s = 1; int W = 0, H = 0; std::vector<int16_t> z; };
const Grid& grid() { static Grid g; if (!g.W) { Reader r; if (readFile(assetPath("assets/world/close_z.bin"), r.d)) { g.x0 = r.get<float>(); g.y0 = r.get<float>(); g.s = r.get<float>(); g.W = r.get<int>(); g.H = r.get<int>(); g.z.resize(size_t(g.W * g.H)); memcpy(g.z.data(), &r.d[r.p], g.z.size() * 2); } } return g; }
bool inClose(float x, float y) { return x > 148.5f && y < -386 && y > -583 && x < 345.5f - (y + 386) * .25f; }
}
namespace cath {
float closeZ(float x, float y) { auto& g = grid(); if (!g.W) return 37; float u = clampf((x - g.x0) / g.s, 0, g.W - 1.001f), v = clampf((y - g.y0) / g.s, 0, g.H - 1.001f); int i = int(u), j = int(v); float a = u - i, b = v - j; auto Z = [&](int p, int q) { return g.z[size_t(q * g.W + p)] * .01f; }; return mixf(mixf(Z(i, j), Z(i + 1, j), a), mixf(Z(i, j + 1), Z(i + 1, j + 1), a), b); }
}
void closeGround(World& w) {                    // called by loadWorld: the yard of this block lies on the surveyed ground; the street data had it on a coarser one
    if (!owned(1082706)) return;
    for (auto& t : w.ground["yard"]) for (vec3* p : {&t.a, &t.b, &t.c}) if (inClose(p->x, p->y)) { p->z = cath::closeZ(p->x, p->y); if (p->x < 166 && p->y < -397 && p->y > -459) p->z -= .06f; }
}
