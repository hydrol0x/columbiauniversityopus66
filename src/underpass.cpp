// Patches of sun under and beside the bridge over Amsterdam Avenue, see underpass.h
#include "underpass.h"
#include <algorithm>
#include <cmath>
namespace underpass {
namespace {
struct Box { float x0, y0, z0, x1, y1, z1; };
// The bridge and its two arms to Philosophy Hall, then the houses that take the sun from it: walls from the survey, roofs from the lidar (assets/world/buildings.bin), the Law School from b_law.cpp
const Box SLAB[] = {{120.3f, -71.2f, 47.46f, 148.6f, -13.2f, 48.7f}, {117.6f, -69.25f, 47.46f, 120.4f, -65.05f, 48.7f}, {117.6f, -17.4f, 47.46f, 120.4f, -13.3f, 48.7f}};
const Box HOUSE[] = {{99.9f, -62.f, 38, 117.65f, -17.5f, 72.3f}, {55, -88.9f, 38, 117.7f, -72, 71.8f}, {55, -144.8f, 38, 117.7f, -120.5f, 71.8f}, {98.5f, -195, 38, 117.6f, -144.7f, 71.1f}, {100.6f, 17.4f, 38, 118.1f, 63, 72.4f}, {65.7f, -12.7f, 38, 109, 12.3f, 70}, {60, -340, 30, 118.6f, -62.9f, 47.3f}, {60, -17.4f, 30, 118.6f, 100, 47.3f} /* the campus stands higher than the avenue */,
                     {161.9f, -80.2f, 38, 191.4f, -24.6f, 75.9f}, {148.8f, -90, 36, 206, -74, 53.7f}, {148.6f, -77, 36, 216, -23, 48.4f}, {161, 21, 36, 218, 45, 90}, {148, -23, 36, 248, 51, 48.4f}, {148, -10, 36, 161.3f, 19.7f, 70.6f}, {148.5f, -149.5f, 34, 178.7f, -120.4f, 67}, {148.4f, -181.6f, 34, 178.3f, -151.3f, 86}};
bool hits(const Box& b, vec3 p, vec3 d) {      // does a ray from p along d meet the box
    float a = 0, e = 1e9f; const float lo[3] = {b.x0, b.y0, b.z0}, hi[3] = {b.x1, b.y1, b.z1};
    for (int k = 0; k < 3; k++) { if (std::fabs(d[k]) < 1e-6f) { if (p[k] < lo[k] || p[k] > hi[k]) return false; continue; } float s = (lo[k] - p[k]) / d[k], t = (hi[k] - p[k]) / d[k]; if (s > t) std::swap(s, t); a = std::max(a, s); e = std::min(e, t); }
    return a < e;
}
bool inSun(vec3 p, vec3 d) { for (auto& b : SLAB) if (hits(b, p, d)) return false; for (auto& b : HOUSE) if (hits(b, p, d)) return false; return true; }
struct Spot { vec3 p, n; float a; };      // piece of a surface that the sun may strike, its area by how much it counts
const std::vector<Spot>& spots() {
    static const std::vector<Spot> S = [] {
        std::vector<Spot> s; auto field = [&](vec3 o, vec3 u, vec3 v, int nu, int nv, vec3 n, float k) { const float a = length(u) * length(v) / float(nu * nv) * k; for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) s.push_back({o + u * ((i + .5f) / nu) + v * ((j + .5f) / nv), n, a}); };
        field({117.70f, -62, 40.2f}, {0, 44.6f, 0}, {0, 0, 13.6f}, 45, 12, {1, 0, 0}, .06f); field({118.63f, -72.6f, 40.2f}, {0, 9.7f, 0}, {0, 0, 7}, 10, 9, {1, 0, 0}, .06f);       // the wall behind the west piers
        field({117.75f, -62, 40.35f}, {0, 48, 0}, {3.7f, 0, 0}, 32, 12, {0, 0, 1}, .20f); field({118.65f, -74, 40.35f}, {0, 12, 0}, {2.8f, 0, 0}, 8, 9, {0, 0, 1}, .20f);          // the strip before it
        field({121.5f, -100, 40.35f}, {0, 60, 0}, {26.5f, 0, 0}, 20, 8, {0, 0, 1}, .06f);         // the road from the south
        field({121.5f, -40, 40.35f}, {0, 52, 0}, {26.5f, 0, 0}, 18, 8, {0, 0, 1}, .06f);          // and from the north
        field({148.0f, -71, 40.3f}, {0, 57.6f, 0}, {0, 0, 7.1f}, 15, 4, {-1, 0, 0}, .06f);         // the red wall behind the east piers
        return s; }();
    return S;
}
vec3 place(int i, int j, int k) { return {LO.x + (HI.x - LO.x) * (i + .5f) / NX, LO.y + (HI.y - LO.y) * (j + .5f) / NY, LO.z + (HI.z - LO.z) * (k + .5f) / NZ}; }
}  // namespace
std::vector<float> patches(vec3 d) {      // two milliseconds
    std::vector<float> r(size_t(NX) * NY * NZ, 0); if (d.z <= .01f) return r; std::vector<Spot> lit; for (auto& s : spots()) { const float c = dot(s.n, d); if (c > 0 && inSun(s.p + s.n * .02f, d)) lit.push_back({s.p, s.n, s.a * c * 10 / (4 * PI * PI)}); }
    size_t at = 0; for (int z = 0; z < NZ; z++) for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) { vec3 q = place(x, y, z); q.x = clampf(q.x, 118.6f, 147.4f); q.z = clampf(q.z, 40.9f, 47.2f); float e = 0; for (auto& s : lit) { const vec3 v = q - s.p; const float c = dot(v, s.n), d2 = dot(v, v); if (c > 0) e += s.a * c / (std::sqrt(d2) * (d2 + 2.25f)); } r[at++] = e; } return r;
}
std::vector<float> factor(const std::vector<float>& now, const std::vector<float> (&st)[4], const float (&w)[4]) {
    std::vector<float> f(now.size(), 1.f); const float EPS = .003f /* what comes from farther off and goes round more than once */; float sum = 0; for (float a : w) sum += a; if (sum <= 0) return f;
    for (int z = 0; z < NZ; z++) for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) { const size_t q = (size_t(z) * NY + y) * NX + x; float b = 0; for (int k = 0; k < 4; k++) if (w[k] > 0 && st[k].size() == now.size()) b += st[k][q] * w[k] / sum;
        const vec3 p = place(x, y, z); const float in = smoothstep(-74.5f, -69.5f, p.y) * smoothstep(-10.f, -15.f, p.y) * smoothstep(150.5f, 148.f, p.x); f[q] = 1 + in * (std::min((now[q] + EPS) / (b + EPS), 5.f) - 1); }
    return f;
}
}
