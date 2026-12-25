// Door furniture of brass and bronze: pulls, push plates, kick plates, lock cylinders, butt hinges. The metal is bright where hands and shoes rub it every day and has kept a brown coat everywhere else
// (sept 532, feb21 1536, tour 220). All of it in the frame of the door as it stands: x across, z up, the street on the side of -y; y is the face the thing is screwed to.
#pragma once
#include "world.h"
#include <functional>
namespace dw {
// w: 0 brown coat .. 1 rubbed bright; red equal to green is the sign for metal.glsl, blue carries the wear
inline Tint tone(float w) { return {255, 255, uint8_t(120 * (1 - clampf(w, 0, 1)) + .5f)}; }
// grips modelled in Blender carry the same sign; green 254 asks for wear by place, which wear() paints on
inline float sq(float a) { return a * a; }
inline bool worn(const Vtx& v) { return v.mat == M_BRONZE && v.c[0] == 255 && v.c[1] >= 254; }
inline void wear(Vtx& v, float w) { if (v.c[1] == 254) v.c[2] = tone(w).b; }
template <class F> void paint(MeshBuilder& m, size_t v0, F f) { const float c = std::cos(-m.yaw), s = std::sin(-m.yaw); for (size_t k = v0; k < m.v.size(); k++) { vec3 d = m.v[k].p - m.org; const Tint t = tone(f(vec3{d.x * c - d.y * s, d.x * s + d.y * c, d.z})); m.v[k].c[0] = t.r; m.v[k].c[1] = t.g; m.v[k].c[2] = t.b; } }
inline void screws(MeshBuilder& m, std::initializer_list<vec2> at, float y, float r = .0042f) { m.tint = tone(.12f); for (vec2 q : at) { m.cyl({q.x, y, q.y}, {q.x, y - .0016f, q.y}, r, r * .62f, 8, M_BRONZE); m.box({q.x - r * .8f, y - .0019f, q.y - r * .13f}, {q.x + r * .8f, y - .0016f, q.y + r * .13f}, M_DARK, 8); } }
// a plate with a small bevel round its edge; f(x, z): how bright it is rubbed there
template <class F> void plate(MeshBuilder& m, float x0, float x1, float z0, float z1, float y, float th, int nx, int nz, F f) {
    const size_t v0 = m.v.size(); const float e = std::min(.004f, th * .9f); m.tint = {}; auto X = [&](int i) { return i == 0 ? x0 : i == nx + 2 ? x1 : mixf(x0 + e, x1 - e, float(i - 1) / nx); }; auto Z = [&](int j) { return j == 0 ? z0 : j == nz + 2 ? z1 : mixf(z0 + e, z1 - e, float(j - 1) / nz); };
    auto V = [&](int i, int j) { const bool rim = i == 0 || j == 0 || i == nx + 2 || j == nz + 2; return vec3{X(i), y - (rim ? th - e * .8f : th), Z(j)}; }; for (int i = 0; i < nx + 2; i++) for (int j = 0; j < nz + 2; j++) m.quad(V(i, j), V(i + 1, j), V(i + 1, j + 1), V(i, j + 1), M_BRONZE);
    m.box({x0, y - th + e * .8f, z0}, {x1, y, z1}, M_BRONZE, 4 | 8); paint(m, v0, [&](vec3 p) { return f(p.x, p.z); });
}
// plate behind a pull: rubbed where the knuckles go past, brown at both ends
inline void push(MeshBuilder& m, float x, float hw, float z0, float z1, float y, int l) {
    const float zc = mixf(z0, z1, .56f), h = (z1 - z0) * .30f; auto f = [&](float a, float z) { const float u = (a - x) / hw, v = (z - zc) / h; return .12f + .86f * std::exp(-u * u * .7f - v * v); };
    if (l) { m.tint = tone(.5f); m.box({x - hw, y - .003f, z0}, {x + hw, y, z1}, M_BRONZE, 8); return; } plate(m, x - hw, x + hw, z0, z1, y, .003f, 4, 9, f); const float i = std::min(.011f, hw * .35f); screws(m, {{x - hw + i, z0 + i}, {x + hw - i, z0 + i}, {x - hw + i, z1 - i}, {x + hw - i, z1 - i}}, y - .003f);
}
// pull: a bar held off the plate by two necks on small roses; the grip is bright, the necks are not
inline void pull(MeshBuilder& m, float x, float z0, float z1, float y, int l, float r = .0115f, float out = .058f) {
    const size_t v0 = m.v.size(); const float zc = mixf(z0, z1, .54f), h = (z1 - z0) * .5f; m.tint = tone(.6f); if (l) { m.box({x - r, y - out - r, z0}, {x + r, y - out + r, z1}, M_BRONZE); return; }
    std::vector<vec3> p{{x, y - .001f, z0 + .012f}, {x, y - out * .55f, z0 + .013f}, {x, y - out * .90f, z0 + .021f}, {x, y - out, z0 + .042f}}; for (int k = 1; k < 8; k++) p.push_back({x, y - out - .004f * std::sin(PI * k / 8.f), mixf(z0 + .042f, z1 - .042f, k / 8.f)}); for (int k = 3; k >= 0; k--) { vec3 q = p[size_t(k)]; q.z = z0 + z1 - q.z; p.push_back(q); }
    m.tube(p, r, 12, M_BRONZE); for (float z : {z0 + .012f, z1 - .012f}) { m.cyl({x, y, z}, {x, y - .004f, z}, r * 1.95f, r * 1.85f, 16, M_BRONZE); m.cyl({x, y - .004f, z}, {x, y - .010f, z}, r * 1.45f, r * 1.05f, 16, M_BRONZE); } for (float s : {-1.f, 1.f}) m.cyl({x, y - out - .003f, zc + s * h * .62f - .004f}, {x, y - out - .003f, zc + s * h * .62f + .004f}, r * 1.18f, r * 1.18f, 14, M_BRONZE);
    paint(m, v0, [&](vec3 q) { const float a = (q.z - zc) / (h * .74f), o = clampf((y - q.y) / out, 0, 1); return .08f + .92f * std::exp(-a * a * a * a) * o * o; });
}
inline void lock(MeshBuilder& m, float x, float z, float y, float r = .0165f) { m.tint = tone(.35f); m.cyl({x, y, z}, {x, y - .006f, z}, r, r * .94f, 20, M_BRONZE); m.tint = tone(.8f); m.cyl({x, y - .006f, z}, {x, y - .0095f, z}, r * .66f, r * .62f, 18, M_BRONZE); m.tint = {}; m.box({x - .0011f, y - .0100f, z - .0062f}, {x + .0011f, y - .0095f, z + .0044f}, M_DARK, 8); }
// kick plate: shoes have scrubbed it along the middle and towards the edge that opens (side: +1 opens at x1, -1 at x0), salt and the mop have browned its foot
inline void kick(MeshBuilder& m, float x0, float x1, float z0, float z1, float y, int l, float side) {
    if (l) { m.tint = tone(.45f); m.box({x0, y - .003f, z0}, {x1, y, z1}, M_BRONZE, 8); return; } auto n = [](float a) { a = std::sin(a) * 43758.5f; return a - std::floor(a); };
    plate(m, x0, x1, z0, z1, y, .003f, 12, 6, [&](float x, float z) { const float u = (x - x0) / (x1 - x0), v = (z - z0) / (z1 - z0), w = side > 0 ? u : 1 - u; return clampf(.16f + .62f * std::exp(-(v - .58f) * (v - .58f) * 9) * (.45f + .75f * w) + .08f * (n(std::floor(x * 37) * 12.9f + std::floor(z * 41) * 78.2f) - .5f) - .22f * std::exp(-v * 9), 0, .82f); });
    const float i = .014f; for (int k = 0; k <= 4; k++) { const float x = mixf(x0 + i, x1 - i, k / 4.f); screws(m, {{x, z0 + i}, {x, z1 - i}}, y - .003f, .0038f); }
}
// knuckles of a butt hinge at the edge x of a leaf, a ball at either end
inline void hinge(MeshBuilder& m, float x, float z, float y, float H = .115f) { const float r = .0085f; m.tint = tone(.10f); for (int k = 0; k < 5; k++) { const float a = z - H / 2 + H * k / 5, b = a + H / 5 - .0012f; m.cyl({x, y - r * .7f, a}, {x, y - r * .7f, b}, r, r, 12, M_BRONZE); } m.tint = tone(.22f); for (float s : {-1.f, 1.f}) m.sphere({x, y - r * .7f, z + s * (H / 2 + .005f)}, {.0075f, .0075f, .0085f}, 10, M_BRONZE); }
// the whole set of one door as an instanced part, plain beyond d0
inline int set(World& w, const std::string& name, float d0, float d1, float rad, const std::function<void(MeshBuilder&, int)>& f) { if (const int id = w.proto(name); id >= 0) return id; Proto P; P.name = name; P.nlod = 2; P.dist[0] = d0; P.dist[1] = d1; P.radius = rad; for (int l = 0; l < 2; l++) { MeshBuilder m; f(m, l); for (auto& v : m.v) v.u = v.v = 0; P.lod[l].v = std::move(m.v); P.lod[l].i = std::move(m.i); } return w.addProto(std::move(P)); }
}  // namespace dw
