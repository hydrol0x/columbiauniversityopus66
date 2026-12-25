// Morningside Drive from 110th Street to y = -270 at its true height. The terrain of the streets was fitted without the one lidar tile that covers this stretch, so the road leaned: its park side lay up
// to two metres too low. tools/cook_drivelevel.py writes the true heights (assets/world/drive_level.bin); here the difference to the terrain moves the streets, their kerbs and trees, once, at the end
// of loadWorld, before anything is set down on them. The file holds heights, not differences: with a terrain that is right by itself nothing would move.
#include "world.h"
#include <functional>
void morningsideShift(World& w, const std::function<float(float, float)>& up);      // area_morningside.cpp: the park's own surfaces on the street side of its wall
namespace {
struct Level { float x0 = 0, y0 = 0, st = 1; int w = 0, h = 0; std::vector<int16_t> z; std::vector<uint8_t> k; } L;
bool read() { Reader r; if (!readFile(assetPath("assets/world/drive_level.bin"), r.d)) return false; L.x0 = r.get<float>(); L.y0 = r.get<float>(); L.st = r.get<float>(); L.w = r.get<int>(); L.h = r.get<int>(); const size_t n = size_t(L.w) * L.h; L.z.resize(n); L.k.resize(n); for (auto& z : L.z) z = r.get<int16_t>(); for (auto& k : L.k) k = r.get<uint8_t>(); return true; }
}
void driveLevel(World& w) {
    if (getenv("NODRIVELEVEL") || !read()) return;
    std::vector<float> D(L.z.size()); for (int j = 0; j < L.h; j++) for (int i = 0; i < L.w; i++) { const size_t q = size_t(j) * L.w + i; D[q] = L.k[q] ? (L.z[q] * .01f - w.terrain.at(L.x0 + i * L.st, L.y0 + j * L.st)) * (L.k[q] / 255.f) : 0; }
    const float X1 = L.x0 + L.st * (L.w - 1), Y1 = L.y0 + L.st * (L.h - 1);
    auto up = [&](float x, float y) { if (x <= L.x0 || y <= L.y0 || x >= X1 || y >= Y1) return 0.f; const float u = (x - L.x0) / L.st, v = (y - L.y0) / L.st; const int i = std::min(int(u), L.w - 2), j = std::min(int(v), L.h - 2); const float* p = &D[size_t(j) * L.w + i]; return mixf(mixf(p[0], p[1], u - i), mixf(p[L.w], p[L.w + 1], u - i), v - j); };
    // Long sides are split where the lift between their ends is not a straight line. Each side is judged by its own ends alone, so neighbours split alike and stay joined.
    auto bent = [&](const vec3& a, const vec3& b) { const vec2 d{b.x - a.x, b.y - a.y}; if (dot(d, d) < 1.f) return false; const float e = up(a.x, a.y), f = up(b.x, b.y); for (float t : {.25f, .5f, .75f}) if (std::fabs(up(a.x + d.x * t, a.y + d.y * t) - mixf(e, f, t)) > .012f) return true; return false; };
    auto out = [&](const vec3& p) { return p.x < L.x0 || p.x > X1 || p.y < L.y0 || p.y > Y1; };
    size_t n0 = 0, n1 = 0; std::vector<SurfTri> todo;
    for (auto& kv : w.ground) {
        if (kv.first.compare(0, 4, "rp_m") == 0) continue;      // the park's: below
        std::vector<SurfTri> o; o.reserve(kv.second.size() + 1024);
        for (auto& s : kv.second) {
            if (out(s.a) && out(s.b) && out(s.c)) { o.push_back(s); continue; }
            n0++; todo.assign(1, s);
            while (!todo.empty()) { SurfTri t = todo.back(); todo.pop_back(); const vec3 v[3] = {t.a, t.b, t.c}; int e = -1; float best = 0; for (int k = 0; k < 3; k++) { const vec3 d = v[(k + 1) % 3] - v[k]; const float l = d.x * d.x + d.y * d.y; if (l > best && bent(v[k], v[(k + 1) % 3])) best = l, e = k; }
                if (e >= 0) { const vec3 a = v[e], b = v[(e + 1) % 3], c = v[(e + 2) % 3], m = (a + b) * .5f; todo.push_back({a, m, c}); todo.push_back({m, b, c}); continue; }
                for (vec3* p : {&t.a, &t.b, &t.c}) p->z += up(p->x, p->y); o.push_back(t); n1++; } }
        kv.second.swap(o); }
    { std::vector<vec3> o; o.reserve(w.curbFaces.size()); for (size_t k = 0; k + 3 < w.curbFaces.size(); k += 4) { std::vector<std::array<vec3, 4>> q{{w.curbFaces[k], w.curbFaces[k + 1], w.curbFaces[k + 2], w.curbFaces[k + 3]}}; while (!q.empty()) { auto f = q.back(); q.pop_back(); if (bent(f[0], f[1])) { const vec3 m = (f[0] + f[1]) * .5f, n = (f[2] + f[3]) * .5f; q.push_back({f[0], m, n, f[3]}); q.push_back({m, f[1], f[2], n}); continue; } for (vec3& p : f) { p.z += up(p.x, p.y); o.push_back(p); } } } w.curbFaces.swap(o); }
    for (auto& t : w.trees) if (t.p.z != 0) t.p.z += up(t.p.x, t.p.y);
    morningsideShift(w, up);
    for (auto* g : {&w.terrain.nearG, &w.terrain.parkM}) for (int j = 0; j < g->h; j++) for (int i = 0; i < g->w; i++) { const float x = g->x0 + i * g->st, y = g->y0 + j * g->st; g->z[size_t(j) * g->w + i] += up(x, y); }
    printf("Morningside Drive: %zu triangles of the ground brought to the lidar, %zu after splitting\n", n0, n1);
}
