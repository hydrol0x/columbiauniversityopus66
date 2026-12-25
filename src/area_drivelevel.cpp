// Morningside Drive from 110th Street to y = -270 at its true height. The terrain of the streets was fitted without the one lidar tile that covers this stretch, so the road leaned: its park side lay up
// to two metres too low. tools/cook_drivelevel.py writes the true heights (assets/world/drive_level.bin); here the difference to the terrain moves the streets, their kerbs and trees, once, at the end
// of loadWorld, before anything is set down on them. The file holds heights, not differences: with a terrain that is right by itself nothing would move.
#include "world.h"
#include <functional>
void morningsideShift(World& w, const std::function<float(float, float, float&)>& street);      // area_morningside.cpp: the park's own surfaces on the street side of its wall
namespace {
struct Level { float x0 = 0, y0 = 0, st = 1; int w = 0, h = 0; std::vector<int16_t> z; std::vector<uint8_t> k; } L;
bool read() { Reader r; if (!readFile(assetPath("assets/world/drive_level.bin"), r.d)) return false; L.x0 = r.get<float>(); L.y0 = r.get<float>(); L.st = r.get<float>(); L.w = r.get<int>(); L.h = r.get<int>(); const size_t n = size_t(L.w) * L.h; L.z.resize(n); L.k.resize(n); for (auto& z : L.z) z = r.get<int16_t>(); for (auto& k : L.k) k = r.get<uint8_t>(); return true; }
}
void driveLevel(World& w) {
    if (const char* s = getenv("LEVELDUMP")) { float x0, y0, st; int n, m; char f[400]; if (sscanf(s, "%f %f %f %d %d %399s", &x0, &y0, &st, &n, &m, f) == 6) if (FILE* o = fopen(f, "wb")) { for (int j = 0; j < m; j++) for (int i = 0; i < n; i++) { const float z = w.terrain.at(x0 + i * st, y0 + j * st); fwrite(&z, 4, 1, o); } fclose(o); } }      // the terrain as it was, for the cook tool
    if (getenv("NODRIVELEVEL") || !read()) return;
    const float X1 = L.x0 + L.st * (L.w - 1), Y1 = L.y0 + L.st * (L.h - 1); const Terrain::Grid old = w.terrain.nearG;      // the streets were draped on this grid: carriageways on it, pavements a kerb above
    // height of the carriageway and how much of it counts; grid points without a height count nothing
    auto street = [&](float x, float y, float& k) { k = 0; if (!(x > L.x0 && y > L.y0 && x < X1 && y < Y1)) return 0.f; const float u = (x - L.x0) / L.st, v = (y - L.y0) / L.st; const int i = std::min(int(u), L.w - 2), j = std::min(int(v), L.h - 2); float a = 0, z = 0;
        for (int q = 0; q < 4; q++) { const size_t n = size_t(j + q / 2) * L.w + i + q % 2; const float g = (q % 2 ? u - i : 1 - u + i) * (q / 2 ? v - j : 1 - v + j); k += g * L.k[n] / 255.f; if (L.k[n]) a += g, z += g * L.z[n] * .01f; } if (a < 1e-5f) k = 0; return k > 0 ? z / a : 0.f; };
    auto up = [&](float x, float y) { float k; const float z = street(x, y, k); return k > 0 ? (z - old.at(x, y)) * k : 0.f; };
    // What the Close and the look-outs brought along was measured with the right tile and is true already: only what lies on the old terrain moves.
    auto lift = [&](const vec3& p) { const float s = clampf((std::fabs(p.z - old.at(p.x, p.y)) - .18f) / .18f, 0, 1); return up(p.x, p.y) * (1 - s * s * (3 - 2 * s)); };
    // Long sides are split where the new surface between their ends is not a straight line. Each side is judged by its own ends alone, so neighbours split alike and stay joined.
    auto bent = [&](const vec3& a, const vec3& b, bool whole) { const vec2 d{b.x - a.x, b.y - a.y}; if (dot(d, d) < 2.f) return false; auto f = [&](float x, float y) { return whole ? old.at(x, y) + up(x, y) : up(x, y); }; const float e = f(a.x, a.y), g = f(b.x, b.y); for (float t : {.25f, .5f, .75f}) if (std::fabs(f(a.x + d.x * t, a.y + d.y * t) - mixf(e, g, t)) > (whole ? .005f : .012f)) return true; return false; };
    auto out = [&](const vec3& p) { return p.x < L.x0 || p.x > X1 || p.y < L.y0 || p.y > Y1; };
    std::vector<vec2> ramp; for (auto& t : w.ground["curb"]) for (const vec3& p : {t.a, t.b, t.c}) if (!out(p) && p.z - old.at(p.x, p.y) < .12f) ramp.push_back({p.x, p.y});      // lowered kerbs
    // Part of the pavement came with the park, part was bent towards it by levelWalk (area_morningside.cpp): all of it lies a kerb above the carriageway's sheet, except at the ramps of the crossings.
    auto pave = [&](vec3& p) { float k; const float z = street(p.x, p.y, k); if (k <= 0) return; float h = p.z - old.at(p.x, p.y); if (h < -.02f || h > .17f) h = .15f; else if (h < .13f) { bool r = false; for (auto& q : ramp) if (std::fabs(q.x - p.x) < 2 && std::fabs(q.y - p.y) < 2) { r = true; break; } if (!r) h = .15f; } p.z = mixf(p.z, z + h, k); };
    size_t n0 = 0, n1 = 0; std::vector<std::pair<SurfTri, int>> todo;
    for (auto& kv : w.ground) {
        if (kv.first.compare(0, 4, "rp_m") == 0) continue;      // the park's: below
        const bool walk = kv.first == "sidewalk", whole = walk || kv.first == "road" || kv.first == "curb"; std::vector<SurfTri> o; o.reserve(kv.second.size() + 1024);
        for (auto& s : kv.second) {
            if (out(s.a) && out(s.b) && out(s.c)) { o.push_back(s); continue; }
            n0++; todo.assign(1, {s, 0});
            while (!todo.empty()) { SurfTri t = todo.back().first; const int deep = todo.back().second; todo.pop_back(); const vec3 v[3] = {t.a, t.b, t.c}; bool b[3]; int n = 0, e = 0; for (int k = 0; k < 3; k++) { b[k] = deep < 7 && bent(v[k], v[(k + 1) % 3], whole); n += b[k]; }
                if (!n) { for (vec3* p : {&t.a, &t.b, &t.c}) if (walk) pave(*p); else p->z += whole ? up(p->x, p->y) : lift(*p); o.push_back(t); n1++; continue; }
                // all bent sides are halved at once: halving one after the other left ever thinner slivers
                while (n == 3 ? false : n == 1 ? !b[e] : b[e]) e++;      // one: the bent side, two: the straight one
                const vec3 A = v[e], B = v[(e + 1) % 3], C = v[(e + 2) % 3], ab = (A + B) * .5f, bc = (B + C) * .5f, ca = (C + A) * .5f; auto put = [&](vec3 x, vec3 y, vec3 z) { todo.push_back({{x, y, z}, deep + 1}); };
                if (n == 1) { put(A, ab, C); put(ab, B, C); } else if (n == 2) { put(A, B, bc); put(A, bc, ca); put(ca, bc, C); } else { put(A, ab, ca); put(ab, B, bc); put(ca, bc, C); put(ab, bc, ca); } } }
        kv.second.swap(o); }
    { std::vector<vec3> o; o.reserve(w.curbFaces.size()); for (size_t k = 0; k + 3 < w.curbFaces.size(); k += 4) { std::vector<std::array<vec3, 4>> q{{w.curbFaces[k], w.curbFaces[k + 1], w.curbFaces[k + 2], w.curbFaces[k + 3]}}; while (!q.empty()) { auto f = q.back(); q.pop_back(); if (bent(f[0], f[1], true)) { const vec3 m = (f[0] + f[1]) * .5f, n = (f[2] + f[3]) * .5f; q.push_back({f[0], m, n, f[3]}); q.push_back({m, f[1], f[2], n}); continue; } for (vec3& p : f) { p.z += up(p.x, p.y); o.push_back(p); } } } w.curbFaces.swap(o); }
    for (auto& t : w.trees) if (t.p.z != 0) t.p.z += lift(t.p);
    morningsideShift(w, street);
    for (auto* g : {&w.terrain.nearG, &w.terrain.parkM}) for (int j = 0; j < g->h; j++) for (int i = 0; i < g->w; i++) { float k; const float z = street(g->x0 + i * g->st, g->y0 + j * g->st, k); if (k > 0) { float& q = g->z[size_t(j) * g->w + i]; q = mixf(q, z, k); } }
    printf("Morningside Drive: %zu triangles of the ground brought to the lidar, %zu after splitting\n", n0, n1);
}
