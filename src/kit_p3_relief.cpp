#include "kit_p3_relief.h"
#include <algorithm>
#include <cmath>
namespace p3 {
namespace {
float rnd(int a, int b) { return float(hash2(a * 11 + 5, b * 17 + 3) % 997) / 997; }
float leafAt(const Frond& L, float x, float z) {
    const float c = std::cos(L.a), s = std::sin(L.a), dx = x - L.at.x, dz = z - L.at.y, u = (dx * c + dz * s) / L.l; if (u <= 0 || u >= 1) return 0;
    const float v = (-dx * s + dz * c) / L.w - L.bend * u * u, q = std::fabs(v), W = std::pow(std::sin(PI * std::min(1.f, u * .86f + .10f)), .8f) * (.74f + .26f * std::cos(2 * PI * L.lobes * u - 1.2f)); if (q >= W) return 0;
    const float t = q / W, round = std::sqrt(1 - t * t), vein = std::exp(-(v * v) / .012f), rib = .5f + .5f * std::cos(2 * PI * L.lobes * (u - .32f * q)), tip = clampf((u - .62f) / .3f, 0, 1); return L.h * (.30f + .70f * round) * (.62f + .38f * std::sin(PI * u) + .30f * tip * tip) * (1 - .34f * vein) * (.80f + .20f * rib);
}
float stemAt(const Stem& S, float x, float z) {
    float best = 0; const size_t n = S.p.size(); for (size_t k = 0; k + 1 < n; k++) { const vec2 a = S.p[k], d = S.p[k + 1] - a; const float t = clampf(((x - a.x) * d.x + (z - a.y) * d.y) / std::max(1e-9f, d.x * d.x + d.y * d.y), 0, 1), e = length(vec2{x, z} - (a + d * t)), r = mixf(S.r0, S.r1, (k + t) / float(n - 1)); if (e < r) best = std::max(best, S.h * std::sqrt(1 - e * e / (r * r))); } return best;
}
}
float Carve::operator()(float x, float z) const { float h = 0; for (auto& l : leaf) h = std::max(h, leafAt(l, x, z)); for (auto& s : stem) h = std::max(h, stemAt(s, x, z)); if (body) h = std::max(h, body(x, z)); return h + (base ? base(x, z) : 0); }
void relief(MeshBuilder& b, const Sheet& s, const Carve& c, float cell, float deep, Mat m, Tint t, int part, bool bare) {
    const int nx = std::max(2, int(s.w / cell + .5f)), nz = std::max(2, int(s.h / cell + .5f)); const float dx = s.w / nx, dz = s.h / nz; std::vector<float> H(size_t(nx + 1) * (nz + 1)); auto at = [&](int i, int j) -> float& { return H[size_t(j) * (nx + 1) + i]; };
    // each corner stands for its surroundings, so that a coarse net keeps the swellings and loses the veins
    for (int j = 0; j <= nz; j++) for (int i = 0; i <= nx; i++) { float q = 0; for (int e = 0; e < 5; e++) { const float x = -s.w / 2 + dx * i + (e == 1 ? -.3f : e == 2 ? .3f : 0) * dx, z = -s.h / 2 + dz * j + (e == 3 ? -.3f : e == 4 ? .3f : 0) * dz; q += c(clampf(x, -s.w / 2, s.w / 2), clampf(z, -s.h / 2, s.h / 2)); } at(i, j) = q / 5; }
    auto base = [&](int i, int j) { return c.base ? c.base(-s.w / 2 + dx * i, -s.h / 2 + dz * j) : 0.f; }; const Tint keep = b.tint; std::vector<uint32_t> id(H.size(), ~0u); const size_t v0 = b.v.size();
    auto vert = [&](int i, int j) { uint32_t& k = id[size_t(j) * (nx + 1) + i]; if (k != ~0u) return k; const int i0 = std::max(0, i - 1), i1 = std::min(nx, i + 1), j0 = std::max(0, j - 1), j1 = std::min(nz, j + 1); const float gx = (at(i1, j) - at(i0, j)) / (dx * (i1 - i0)), gz = (at(i, j1) - at(i, j0)) / (dz * (j1 - j0)), up = at(i, j) - base(i, j);
        float round = 0; int n = 0; for (int q = std::max(0, j - 2); q <= std::min(nz, j + 2); q++) for (int p = std::max(0, i - 2); p <= std::min(nx, i + 2); p++) round += at(p, q) - base(p, q), n++; const float open = clampf(.80f + .34f * up / deep - .30f * std::max(0.f, round / n - up) / deep * 2, .46f, 1.08f); b.tint = {uint8_t(clampf(t.r * open, 0, 255)), uint8_t(clampf(t.g * open, 0, 255)), uint8_t(clampf(t.b * open, 0, 255))};
        return k = b.vert(s.o + s.x * (-s.w / 2 + dx * i) + s.z * (-s.h / 2 + dz * j) + s.n * at(i, j), normalize(s.n - s.x * gx - s.z * gz), 0, 0, m); };
    const bool way = dot(cross(s.x, s.z), s.n) > 0; for (int j = 0; j < nz; j++) for (int i = 0; i < nx; i++) { if (bare && std::max({at(i, j) - base(i, j), at(i + 1, j) - base(i + 1, j), at(i, j + 1) - base(i, j + 1), at(i + 1, j + 1) - base(i + 1, j + 1)}) < deep * .08f) continue; uint32_t q[4] = {vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)}; if (!way) std::swap(q[1], q[3]); const bool turn = std::fabs(at(i, j) - at(i + 1, j + 1)) > std::fabs(at(i + 1, j) - at(i, j + 1)); static const int T[2][6] = {{0, 1, 2, 0, 2, 3}, {0, 1, 3, 1, 2, 3}}; for (int k : T[turn]) b.i.push_back(q[k]); }
    // where it ends in the round it goes back to the ground
    if (!bare) { b.tint = {uint8_t(t.r * .72f), uint8_t(t.g * .72f), uint8_t(t.b * .72f)}; auto P = [&](int i, int j, bool back) { return s.o + s.x * (-s.w / 2 + dx * i) + s.z * (-s.h / 2 + dz * j) + s.n * (back ? -.01f : at(i, j)); }; auto wall = [&](int i0, int j0, int i1, int j1) { if (std::max(at(i0, j0), at(i1, j1)) < .004f) return; if (way) b.quad(P(i0, j0, true), P(i1, j1, true), P(i1, j1, false), P(i0, j0, false), m); else b.quad(P(i1, j1, true), P(i0, j0, true), P(i0, j0, false), P(i1, j1, false), m); }; for (int i = 0; i < nx; i++) { wall(i, 0, i + 1, 0); wall(i + 1, nz, i, nz); } for (int j = 0; j < nz; j++) { wall(nx, j, nx, j + 1); wall(0, j + 1, 0, j); } }
    if (part) for (size_t k = v0; k < b.v.size(); k++) b.v[k].ex[3] = uint8_t(part); b.tint = keep;
}
Carve capital(int seed, float w, float h) {
    Carve c; const int n = 7; for (int k = 0; k < n; k++) { const float u = (k + .5f) / n - .5f, j = rnd(seed, k) - .5f, a = PI / 2 - u * 1.9f + j * .5f; c.leaf.push_back({{u * w * .62f, -h * .50f}, a, h * (1.02f + .25f * std::fabs(u) + .2f * j), h * (.21f + .05f * rnd(seed, k + 20)), h * (.26f + .10f * rnd(seed, k + 9)), 3, j * 1.2f}); }
    for (int k = 0; k < 6; k++) { const float u = (k + .5f) / 6 - .5f, j = rnd(seed + 3, k) - .5f; c.leaf.push_back({{u * w * .95f, h * (.02f + .12f * j)}, PI / 2 - u * 3.4f + j * 1.6f, h * .52f, h * .17f, h * (.38f + .08f * j), 2, j * 2}); }
    for (float s : {-1.f, 1.f}) { Stem q; q.r0 = h * .07f; q.r1 = h * .03f; q.h = h * .36f; for (int k = 0; k <= 8; k++) { const float t = 4.4f * k / 8; q.p.push_back({s * (w * .36f + h * .17f * std::cos(t) * (1 - .06f * k)), -h * .12f + h * .20f * std::sin(t) * (1 - .06f * k)}); } c.stem.push_back(q); }
    c.base = [=](float x, float z) { const float e = std::max(0.f, std::fabs(x) - w * .42f) / (w * .08f), d = std::max(0.f, -z - h * .30f) / (h * .20f); return h * .26f * (1 - .5f * e * e) * (1 - .45f * d * d); }; return c; }
Carve boss(int seed, float r) {
    Carve c; const bool swirl = seed & 1; const int n = swirl ? 7 : 4; for (int k = 0; k < n; k++) { const float a = 2 * PI * (k + (swirl ? 0 : .5f)) / n + .1f * (rnd(seed, k) - .5f); c.leaf.push_back({{r * .06f * std::cos(a), r * .06f * std::sin(a)}, a, r * (swirl ? 1.04f : 1.28f), r * (swirl ? .26f : .40f), r * .62f, 2, swirl ? 1.5f : 0}); if (!swirl) c.leaf.push_back({{0, 0}, a + PI / 4, r * .78f, r * .20f, r * .42f, 1}); }
    c.leaf.push_back({{-r * .2f, 0}, 0, r * .4f, r * .2f, r * .70f, 1}); return c; }
Carve vine(int seed, float w, float h) {
    Carve c; Stem s; s.r0 = s.r1 = h * .075f; s.h = h * .24f; auto y = [=](float x) { return h * .24f * std::sin(2 * PI * x / w); }; for (int k = 0; k <= 24; k++) { const float x = w * (k / 24.f * 1.1f - .55f); s.p.push_back({x, y(x)}); } c.stem.push_back(s);
    for (int e = 0; e < 2; e++) for (int m = -1; m <= 1; m++) { const float x = w * (e ? .25f : -.25f) + w * m, g = e ? -1.f : 1.f, j = rnd(seed, e) - .5f; c.leaf.push_back({{x - w * .10f, y(x - w * .10f)}, g * (.95f + .2f * j), h * .78f, h * .24f, h * .34f, 3, -g * .7f}); c.leaf.push_back({{x + w * .06f, y(x + w * .06f)}, g * (2.0f + .2f * j), h * .60f, h * .19f, h * .30f, 2, g * .8f}); } return c; }
Carve tree(float w, float h) {
    Carve c; c.stem.push_back({{{0, -h * .5f}, {w * .02f, -h * .30f}, {-w * .02f, -h * .05f}, {w * .02f, h * .2f}, {0, h * .5f}}, w * .055f, w * .035f, w * .11f}); for (int k = -2; k <= 2; k++) c.stem.push_back({{{w * .02f * k, -h * .40f}, {w * .055f * k, -h * .47f}, {w * .11f * k, -h * .5f}}, w * .035f, w * .02f, w * .08f});
    for (int r = 0; r < 4; r++) for (float s : {-1.f, 1.f}) { const float z = -h * .37f + h * .225f * r, R = w * .155f; const vec2 m{s * w * .27f, z + h * .07f}; Stem q; q.r0 = w * .034f; q.r1 = w * .020f; q.h = w * .10f; q.p.push_back({0, z - h * .03f}); for (int k = 0; k <= 12; k++) { const float t = -PI / 2 - .5f + 5.1f * k / 12, f = 1 - .055f * k; q.p.push_back({m.x + s * R * f * std::cos(t), m.y + R * f * std::sin(t)}); } c.stem.push_back(q);
        const float up = r & 1 ? .25f : -.15f; c.leaf.push_back({{m.x - s * R * .3f, m.y}, s > 0 ? up : PI - up, w * .34f, w * .125f, w * .14f, 3, s * .5f}); c.leaf.push_back({{m.x, m.y + R * .75f}, PI / 2 - s * .9f, w * .28f, w * .105f, w * .12f, 2, 0}); c.leaf.push_back({{m.x, m.y - R * .8f}, -PI / 2 + s * .8f, w * .26f, w * .10f, w * .12f, 2, 0}); c.leaf.push_back({{s * w * .03f, z + h * .015f}, PI / 2 - s * .55f, w * .25f, w * .09f, w * .13f, 2, 0}); } return c; }
Carve arms(float w, float h) {
    Carve c = tree(w, h * 1.0f); c.stem.clear(); for (auto& l : c.leaf) l.at.x *= 1.02f; const float sw = w * .33f, zt = h * .10f, zb = -h * .27f; for (int k = 0; k < 7; k++) c.leaf.push_back({{w * .10f * (k - 3), h * .13f}, PI / 2 - .22f * (k - 3), h * .24f, w * .05f, w * .13f, 2, 0});
    c.body = [=](float x, float z) { if (z > zt || z < zb) return 0.f; const float u = (zt - z) / (zt - zb), half = sw * (u < .45f ? 1.f : std::sqrt(std::max(0.f, 1 - (u - .45f) * (u - .45f) / .3025f))); if (std::fabs(x) >= half) return 0.f; const float in = std::min(half - std::fabs(x), std::min(zt - z, w)); const bool cross = std::fabs(x) < w * .035f || std::fabs(z - zt + (zt - zb) * .36f) < w * .035f; return w * (in < w * .035f ? .185f : cross ? .18f : .155f); }; return c; }
}  // namespace p3
