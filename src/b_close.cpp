// The close of the Cathedral of St John the Divine: its ground, taken from the city's lidar (assets/world/close_z.bin, bare earth every 2 m).
#include "cathedral.h"
namespace {
struct Grid { float x0 = 0, y0 = 0, s = 1; int W = 0, H = 0; std::vector<int16_t> z; };
const Grid& grid() { static Grid g; if (!g.W) { Reader r; if (readFile(assetPath("assets/world/close_z.bin"), r.d)) { g.x0 = r.get<float>(); g.y0 = r.get<float>(); g.s = r.get<float>(); g.W = r.get<int>(); g.H = r.get<int>(); g.z.resize(size_t(g.W * g.H)); memcpy(g.z.data(), &r.d[r.p], g.z.size() * 2); } } return g; }
bool inClose(float x, float y) { return x > 146.45f && y < -386 && y > -583 && x < 345.5f - (y + 386) * .25f; }
bool closeTile(float x, float y) { float cx = std::floor(x / 4) * 4 + 2, cy = std::floor(y / 4) * 4 + 2; return cx > (cy > -552 && cy < -484 ? 144 : 148) && cy < -416 && cy > (cx < 290 ? -576 : -552) && cx < 338 - (cy + 386) * .25f; }      // the 4 m tiles of the city's ground that are laid anew, see tools/cook_close.py
}
namespace cath {
std::vector<SurfTri>& rimWalls() { static std::vector<SurfTri> v; return v; }
float closeZ(float x, float y) { auto& g = grid(); if (!g.W) return 37; float u = clampf((x - g.x0) / g.s, 0, g.W - 1.001f), v = clampf((y - g.y0) / g.s, 0, g.H - 1.001f); int i = int(u), j = int(v); float a = u - i, b = v - j; auto Z = [&](int p, int q) { return g.z[size_t(q * g.W + p)] * .01f; }; return mixf(mixf(Z(i, j), Z(i + 1, j), a), mixf(Z(i, j + 1), Z(i + 1, j + 1), a), b); }
}
using cath::rimWalls;
void estatesGround(World& w); void hospitalHoles(World& w);      // area_estates.cpp
void closeGround(World& w) {                    // called by loadWorld: the yard of this block gives way to the plan of tools/cook_close.py: drives, lawns, beds, paths and the plaza of the Peace Fountain
    estatesGround(w); if (!owned(1082706)) return;
    Reader r; if (!readFile(assetPath("assets/world/close_ground.bin"), r.d)) return;
    for (auto& kv : w.ground) { auto& g = kv.second; const bool yard = kv.first == "yard"; g.erase(std::remove_if(g.begin(), g.end(), [&](const SurfTri& t) { vec3 c = (t.a + t.b + t.c) * (1 / 3.f); return closeTile(c.x, c.y) || (yard && inClose(c.x, c.y)); }), g.end()); }
    { std::vector<vec3> f; auto& q = w.curbFaces; for (size_t k = 0; k + 3 < q.size(); k += 4) { vec3 c = (q[k] + q[k + 1] + q[k + 2] + q[k + 3]) * .25f; if (!closeTile(c.x, c.y)) f.insert(f.end(), {q[k], q[k + 1], q[k + 2], q[k + 3]}); } q.swap(f); }      // the kerbs of the old drives go with them
    int n = r.get<int>(); for (int k = 0; k < n; k++) { std::string name = r.str(); int t = r.get<int>(); auto& g = w.ground[name]; size_t v0 = g.size(); g.resize(v0 + size_t(t)); if (t) memcpy(&g[v0], &r.d[r.p], size_t(t) * sizeof(SurfTri)); r.p += size_t(t) * sizeof(SurfTri); }
    parkwayGround(w); { auto& q = w.ground["closewall"]; rimWalls().assign(q.begin(), q.end()); w.ground.erase("closewall"); }      // not a surface: the low walls where the close stands higher or lower than the ground next door
    // trees of the lawns: places and heights from the lidar, kinds guessed (the city's list only has those on the streets)
    struct T { float x, y, dbh; const char* sp; }; static const T TR[] = {{152.8f, -464.f, 0.47f, "London planetree"}, {156.f, -472.f, 0.42f, "American elm"}, {158.f, -488.f, 0.49f, "pin oak"}, {168.f, -474.f, 0.42f, "littleleaf linden"}, {180.f, -544.f, 0.59f, "London planetree"}, {186.f, -522.f, 0.56f, "northern red oak"}, {188.f, -510.f, 0.59f, "London planetree"}, {200.f, -552.f, 0.44f, "American elm"}, {212.f, -494.f, 0.59f, "London planetree"}, {214.f, -506.f, 0.59f, "littleleaf linden"}, {222.f, -564.f, 0.27f, "littleleaf linden"}, {220.f, -528.f, 0.59f, "northern red oak"}, {224.f, -574.f, 0.24f, "Cherry"}, {226.f, -502.f, 0.54f, "American elm"}, {228.f, -524.f, 0.59f, "pin oak"}, {230.f, -472.6f, 0.47f, "littleleaf linden"}, {240.8f, -520.f, 0.56f, "London planetree"}, {244.f, -512.f, 0.59f, "northern red oak"}, {258.f, -524.f, 0.39f, "London planetree"}, {261.5f, -538.6f, 0.51f, "American elm"}, {263.f, -510.f, 0.61f, "pin oak"}, {300.f, -536.f, 0.54f, "littleleaf linden"}, {304.f, -466.4f, 0.34f, "littleleaf linden"}, {306.f, -500.f, 0.24f, "Cherry"}, {318.f, -480.f, 0.24f, "Cherry"}, {320.4f, -503.f, 0.22f, "Cherry"}, {320.f, -466.4f, 0.39f, "pin oak"}, {332.f, -536.6f, 0.32f, "littleleaf linden"}, {352.f, -532.f, 0.32f, "littleleaf linden"}, {297.f, -519.f, 0.59f, "northern red oak"}, {196.f, -471.f, 0.29f, "littleleaf linden"}, {214.f, -471.f, 0.27f, "littleleaf linden"}, {186.f, -471.f, 0.29f, "littleleaf linden"}};
    for (auto& t : TR) w.trees.push_back({{t.x, t.y, cath::closeZ(t.x, t.y)}, t.dbh, t.sp});
    hospitalHoles(w);
}
