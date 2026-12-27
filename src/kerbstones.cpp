// The kerbs of the streets, stone by stone. Unrolled from the walking tour (16 and 18 s, Broadway at 116th Street): 20 cm wide, stones of 1.3 to 2.2 m, tan-brown and hardly paler
// than the worn asphalt (1.5 times as light), arrises rubbed round, corners knocked off where two stones meet, now and then a joint that has broken out a hand wide and filled with dirt.
#include "world.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <unordered_map>
bool parkKerb(float x, float y); bool groundAt(const World& w, float x, float y, float& z); const std::vector<std::array<float, 4>>& kerbRamps();      // area_ramps.cpp
namespace {
struct Pt { vec2 p, in; float lo, hi, s; };      // on the top edge: place, direction towards the pavement (stretched at a bend), the road, the top of the kerb, metres from the start
uint64_t key(vec3 p) { return uint64_t(int(std::lround(p.x * 40)) + 100000) << 32 | uint32_t(int(std::lround(p.y * 40)) + 100000); }
Tint tone(vec2 p, Rng& g) {
    Tint t = parkKerb(p.x, p.y) ? Tint{142, 134, 122} : Tint{206, 200, 180}; float k = 1 + .10f * clampf(g.gauss(), -1.6f, 1.6f), h = .04f * clampf(g.gauss(), -1.5f, 1.5f); if (g.f() < .06f) k *= 1.24f;      // a stone that was put in later
    auto q = [](float v) { return uint8_t(clampf(v, 0, 255)); }; return {q(t.r * k * (1 + h)), q(t.g * k), q(t.b * k * (1 - h))};
}
}
void streetKerbs(World& w, MeshBuilder& b) {
    const auto& F = w.curbFaces; const size_t N = F.size() / 4; std::unordered_map<uint64_t, std::vector<int>> from, to; std::vector<uint8_t> near(N), done(N); std::vector<std::array<vec3, 2>> A(N), B(N);      // [0] foot, [1] top, the pavement on the left on the way from A to B
    for (size_t k = 0; k < N; k++) {
        vec3 a0 = F[k * 4], b0 = F[k * 4 + 1], b1 = F[k * 4 + 2], a1 = F[k * 4 + 3]; if (a0.z > a1.z) std::swap(a0, a1); if (b0.z > b1.z) std::swap(b0, b1); const vec3 n = cross(F[k * 4 + 1] - F[k * 4], F[k * 4 + 3] - F[k * 4]); const vec2 d{b0.x - a0.x, b0.y - a0.y}; if (n.x * -d.y + n.y * d.x > 0) { std::swap(a0, b0); std::swap(a1, b1); }      // the face looks at the road
        A[k] = {a0, a1}; B[k] = {b0, b1}; const vec2 m{(a0.x + b0.x) / 2, (a0.y + b0.y) / 2}; near[k] = m.x > -345 && m.x < 330 && m.y > -470 && m.y < 480 && length(d) > .004f && std::max(a1.z - a0.z, b1.z - b0.z) < .34f;
        if (near[k]) { from[key(a0)].push_back(int(k)); to[key(b0)].push_back(int(k)); } else { b.tint = parkKerb(a0.x, a0.y) ? Tint{126, 112, 102} : Tint{182, 176, 159}; b.quad(F[k * 4], F[k * 4 + 1], F[k * 4 + 2], F[k * 4 + 3], M_GRANITE); }
    }
    const auto& K = kerbRamps(); std::unordered_map<int, std::vector<int>> R; auto cell = [](float x, float y) { return (int(std::floor(x / 4)) + 2000) * 5000 + int(std::floor(y / 4)) + 2000; }; for (size_t k = 0; k < K.size(); k++) for (float x : {-4.f, 0.f, 4.f}) for (float y : {-4.f, 0.f, 4.f}) R[cell(K[k][0] + x, K[k][1] + y)].push_back(int(k));
    auto ramped = [&](vec2 p) { auto f = R.find(cell(p.x, p.y)); if (f != R.end()) for (int k : f->second) if (length(p - vec2{K[size_t(k)][0], K[size_t(k)][1]}) < 3.8f) return true; return false; };
    Rng g(9177); int stones = 0; float total = 0; const size_t v00 = b.i.size();
    auto chain = [&](int k0) {
        std::vector<int> C; for (int k = k0; k >= 0 && !done[size_t(k)];) { done[size_t(k)] = 1; C.push_back(k); auto it = from.find(key(B[size_t(k)][0])); int nx = -1; if (it != from.end()) for (int q : it->second) if (!done[size_t(q)] && std::fabs(A[size_t(q)][1].z - B[size_t(k)][1].z) < .06f) { nx = q; break; } k = nx; }
        std::vector<Pt> P; float s = 0; for (size_t i = 0; i <= C.size(); i++) { const size_t k = size_t(C[std::min(i, C.size() - 1)]); const auto& q = i < C.size() ? A[k] : B[k]; vec2 p{q[1].x, q[1].y}; if (i) s += length(p - P.back().p); auto dir = [&](int c) { return normalize(vec2{B[size_t(c)][0].x - A[size_t(c)][0].x, B[size_t(c)][0].y - A[size_t(c)][0].y}); }; vec2 u = dir(C[i ? i - 1 : 0]), v = dir(C[std::min(i, C.size() - 1)]), n = normalize(vec2{-u.y - v.y, u.x + v.x}); const float c = std::max(.6f, n.x * -u.y + n.y * u.x); P.push_back({p, n * (1 / c), q[0].z, q[1].z, s}); }
        total += s; auto at = [&](float q) { size_t i = 1; while (i + 1 < P.size() && P[i].s < q) i++; const Pt &a = P[i - 1], &c = P[i]; const float f = clampf((q - a.s) / std::max(1e-4f, c.s - a.s), 0, 1); return Pt{a.p + (c.p - a.p) * f, a.in + (c.in - a.in) * f, mixf(a.lo, c.lo, f), mixf(a.hi, c.hi, f), q}; };
        std::vector<float> J{0}; while (s - J.back() > 2.3f) J.push_back(J.back() + g.range(1.3f, std::min(2.2f, s - J.back() - .6f))); J.push_back(s); std::vector<float> gap(J.size()); for (size_t i = 0; i < J.size(); i++) gap[i] = i == 0 || i + 1 == J.size() ? 0 : g.f() < .07f ? g.range(.014f, .034f) : g.range(.0035f, .008f);      // half the width of the joint
        // under the open joints: earth and old mortar, a little below the arris
        for (size_t i = 1; i + 1 < J.size(); i++) { const Pt a = at(J[i] - gap[i] - .02f), c = at(J[i] + gap[i] + .02f); auto P3 = [](const Pt& q, float o, float z) { return vec3{q.p.x + q.in.x * o, q.p.y + q.in.y * o, z}; }; b.tint = {128, 117, 103}; const float h = -.005f; b.quad(P3(a, -.004f, a.lo - .02f), P3(c, -.004f, c.lo - .02f), P3(c, -.004f, c.hi + h), P3(a, -.004f, a.hi + h), M_CONCRETE); b.quad(P3(a, -.004f, a.hi + h), P3(c, -.004f, c.hi + h), P3(c, .19f, c.hi + h), P3(a, .19f, a.hi + h), M_CONCRETE); }
        for (size_t i = 0; i + 1 < J.size(); i++) {
            const float a = J[i] + gap[i], e = J[i + 1] - gap[i + 1], L = e - a; if (L < .03f) continue; const float lift = .0055f + .0022f * clampf(g.gauss(), -1.3f, 1.3f), tilt = .0016f * g.range(-1, 1), out = .004f * g.range(-1, 1), turn = .004f * g.range(-1, 1), of = g.f() * 7; const float ka = g.f() < .4f ? g.range(.012f, .035f) : .005f, ke = g.f() < .4f ? g.range(.012f, .035f) : .005f; const Tint t = tone(at(a).p, g);
            std::vector<float> x{a, a + std::min(.045f, L * .2f)}; for (auto& q : P) if (q.s > x[1] + .03f && q.s < e - .075f) x.push_back(q.s); const float far = e - std::min(.045f, L * .2f); { std::vector<float> y; for (size_t j = 0; j < x.size(); j++) { y.push_back(x[j]); const float nx = j + 1 < x.size() ? x[j + 1] : far; const int m = int((nx - x[j]) / (ramped(at((x[j] + nx) / 2).p) ? .25f : .8f) + .5f); if (j) for (int c = 1; c < m; c++) y.push_back(x[j] + (nx - x[j]) * (c + .25f * g.range(-1, 1)) / m); } x = y; } x.push_back(far); x.push_back(e);
            const uint32_t v0 = uint32_t(b.v.size()); b.tint = t; const int NP = 6;
            for (size_t j = 0; j < x.size(); j++) {
                const Pt q = at(x[j]); const float u = (x[j] - a) / L - .5f, knock = j == 0 ? ka : j + 1 == x.size() ? ke : 0, H = std::max(0.f, q.hi - q.lo), r = std::min(.026f, H * .5f + .004f), wv = .0035f * std::sin(x[j] * 5.3f + of) + .002f * std::sin(x[j] * 13.7f + of * 3), top = q.hi + lift + tilt * u * 2;
                // in the ramp of a crossing the ground climbs across the width of the stone already, and the stone with it
                float mid = 0, back = 0; if (ramped(q.p)) { auto climb = [&](float in) { float z; const vec2 i = q.p + q.in * in; return groundAt(w, i.x, i.y, z) ? clampf(z - q.hi, 0, .07f) : 0.f; }; mid = climb(.11f); back = std::max(climb(.185f), mid); mid = std::max(mid, back * .55f); }
                // foot, upper face, middle of the arris, its inner end, the back
                const float o0 = -.009f + out + turn * u * 2, O[NP] = {o0, o0 + wv, o0 + r * .3f + wv + knock * .55f, o0 + r * 1.1f + knock, .11f, .196f}, Z[NP] = {q.lo - .03f, top - r - knock * .3f, top - r * .3f - knock * .28f, top - knock * .10f, top + mid, q.hi + .0032f + back}; const vec2 NN[NP] = {{-1, 0}, {-.97f, .24f}, {-.7071f, .7071f}, {-.22f, .975f}, {0, 1}, {0, 1}};
                const vec2 along{q.in.y, -q.in.x}; const float el = j == 0 ? -.45f : j + 1 == x.size() ? .45f : 0;
                float c = 0; for (int k = 0; k < NP; k++) { if (k) c += std::hypot(O[k] - O[k - 1], Z[k] - Z[k - 1]); const vec2 in = normalize(q.in); const vec3 n = normalize(vec3{in.x * NN[k].x + along.x * el, in.y * NN[k].x + along.y * el, NN[k].y}); const uint32_t id = b.vert({q.p.x + q.in.x * O[k], q.p.y + q.in.y * O[k], Z[k]}, n, x[j] + of, c + of, M_KERB); b.v[id].ex[0] = uint8_t(clampf((std::max(Z[k] - q.lo, k > 2 ? .11f : -1.f) + .16f) * 510 + .5f, 0, 253)); b.v[id].ex[1] = 255; }
                if (j) for (int k = 0; k + 1 < NP; k++) { const uint32_t p = v0 + uint32_t((j - 1) * NP + size_t(k)), r2 = p + NP; b.i.insert(b.i.end(), {p, r2, r2 + 1, p, r2 + 1, p + 1}); }
            }
            stones++;
        }
    };
    for (int pass = 0; pass < 2; pass++) for (size_t k = 0; k < N; k++) if (near[k] && !done[k] && (pass || to.find(key(A[k][0])) == to.end())) chain(int(k));
    b.tint = {}; printf("street kerbs: %d stones over %.0f m, %zu triangles\n", stones, total, (b.i.size() - v00) / 3);
}
