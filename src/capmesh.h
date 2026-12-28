#pragma once
// What the meshes of assets/person/cast.bin are given when they are read (personRead() in person.cpp), so that the 22 MB need not be made again.
#include "core.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <map>
#include <vector>

// Bare legs and tights end above the ankle, and the shoes begin two to four centimetres lower: whoever wore shorts had a slit there through which the paving showed. The lowest ring goes down into the shoe, a little narrower, and moves with the foot.
template <class C> void intoTheShoe(C* v, size_t n, int footL, int footR) {
    float low = 9; for (size_t k = 0; k < n; k++) low = std::min(low, v[k].p[2]); if (low > .30f) return;
    for (int s = 0; s < 2; s++) { float cx = 0, cy = 0, m = 0; for (size_t k = 0; k < n; k++) if (v[k].p[2] < low + .002f && (v[k].p[1] > 0) == !s) cx += v[k].p[0], cy += v[k].p[1], m += 1; if (m < 3) continue; cx /= m; cy /= m;
        for (size_t k = 0; k < n; k++) if (v[k].p[2] < low + .002f && (v[k].p[1] > 0) == !s) { v[k].p[0] = cx - .004f + (v[k].p[0] - cx) * .90f; v[k].p[1] = cy + (v[k].p[1] - cy) * .90f; v[k].p[2] = .082f; for (int e = 0; e < 4; e++) v[k].b[e] = 0, v[k].w[e] = 0; v[k].b[0] = uint8_t(s ? footR : footL); v[k].w[0] = 255; } }
}

// The skin of neck and shoulders lies just under a shirt, and came through it at the shoulder of a lifted arm: beside the neck it lies deeper.
template <class C> void underTheShirt(C* v, size_t n) {
    for (size_t k = 0; k < n; k++) { const float y = std::fabs(v[k].p[1]), z = v[k].p[2]; if (z < 1.20f || z > 1.50f) continue; const float w = .016f * smoothstep(.075f, .110f, y); const auto s = [&](int b) { return float(int(v[k].n >> b << 22) >> 22) / 511.f; }; v[k].p[0] -= s(0) * w; v[k].p[1] -= s(10) * w; v[k].p[2] -= s(20) * w; }
}

// A bare arm ends in a torn edge under a shirt without sleeves, and where that edge fell short of the armhole one looked into the hollow arm: black nicks at the back of the shoulder. Every open edge up there goes on for five centimetres under the shirt, towards the shoulder and a little inwards.
template <class C> void underTheArmhole(std::vector<C>& v, size_t base, std::vector<uint32_t>& idx, size_t first) {
    std::map<std::array<int, 3>, uint32_t> at; const auto one = [&](uint32_t k) { std::array<int, 3> q; for (int e = 0; e < 3; e++) q[size_t(e)] = int(std::lround(v[k].p[e] * 4000)); return at.emplace(q, k).first->second; };
    std::map<std::pair<uint32_t, uint32_t>, int> seen; struct Edge { uint32_t a, b, x, y; }; std::vector<Edge> all; float cx = 0, m = 0;
    for (size_t j = first; j + 2 < idx.size(); j += 3) { uint32_t w[3]; for (size_t e = 0; e < 3; e++) w[e] = one(idx[j + e]); if (w[0] == w[1] || w[1] == w[2] || w[0] == w[2]) continue; for (size_t e = 0; e < 3; e++) { const size_t f = (e + 1) % 3; seen[std::minmax(w[e], w[f])]++; all.push_back({idx[j + e], idx[j + f], w[e], w[f]}); } }
    for (size_t k = base; k < v.size(); k++) if (v[k].p[2] > 1.25f) cx += v[k].p[0], m += 1; if (m < 1) return; cx /= m;
    std::map<uint32_t, uint32_t> on; const auto go = [&](uint32_t k, uint32_t w) { if (const auto it = on.find(w); it != on.end()) return it->second; C c = v[k]; const auto s = [&](int b) { return float(int(c.n >> b << 22) >> 22) / 511.f; }; const vec3 n{s(0), s(10), s(20)}, p{c.p[0], c.p[1], c.p[2]}; vec3 d = vec3{cx, p.y > 0 ? .125f : -.125f, 1.405f} - p; d = d - n * dot(d, n); const float l = std::max(length(d), 1e-6f); const vec3 q = p + d * (std::min(.05f, l) / l) - n * .0175f; c.p[0] = q.x; c.p[1] = q.y; c.p[2] = q.z; const uint32_t r = uint32_t(v.size()); v.push_back(c); on[w] = r; return r; };
    for (const Edge& e : all) if (seen[std::minmax(e.x, e.y)] == 1 && v[e.a].p[2] > 1.16f && v[e.b].p[2] > 1.16f) { const uint32_t x = go(e.a, e.x), y = go(e.b, e.y); for (uint32_t k : {e.b, e.a, x, e.b, x, y}) idx.push_back(k); }
}

// The two coarser meshes of somebody were made thinner piece by piece, and what lies under a shirt came through it there: trousers at the waist as dark patches, skin at the nape. Nobody sees it, so it goes; what is left below the hem is narrower and ends there.
template <class C> void hiddenOff(C* v, size_t n, const C* all, std::vector<uint32_t>& idx, size_t first, int r, bool trousers) {
    size_t o = first; for (size_t j = first; j + 2 < idx.size(); j += 3) { const float *a = all[idx[j]].p, *b = all[idx[j + 1]].p, *c = all[idx[j + 2]].p; const float lo = std::min({a[2], b[2], c[2]}), hi = std::max({a[2], b[2], c[2]});
        const bool off = trousers ? lo > .885f && hi > .945f : a[0] + b[0] + c[0] < -.03f && lo > 1.20f && hi < 1.545f && a[2] + b[2] + c[2] < 3 * 1.48f && std::fabs(a[1] + b[1] + c[1]) < 3 * .17f; if (!off) { idx[o] = idx[j]; idx[o + 1] = idx[j + 1]; idx[o + 2] = idx[j + 2]; o += 3; } } idx.resize(o); if (!trousers) return;
    float x0 = 9, x1 = -9; for (size_t k = 0; k < n; k++) if (v[k].p[2] > .90f && v[k].p[2] < 1.02f) x0 = std::min(x0, v[k].p[0]), x1 = std::max(x1, v[k].p[0]); if (x1 < x0) return; const float cx = (x0 + x1) / 2, f = r == 1 ? .20f : .30f;
    for (size_t k = 0; k < n; k++) { const float w = f * smoothstep(.875f, .93f, v[k].p[2]); v[k].p[0] = cx + (v[k].p[0] - cx) * (1 - w); v[k].p[1] *= 1 - .7f * w; if (r > 1) v[k].p[2] = std::min(v[k].p[2], .93f); }
}

// The cap with a peak as it was measured round each skull is a smooth bowl, which reads as a helmet. Sewn again over the same rim: six panels that stand out a little between their seams, the two in front upright, a button on top, a peak with an edge that is bent down at its sides.
template <class C> bool sewCap(const C* old, size_t n, std::vector<C>& v, std::vector<uint32_t>& t) {
    if (n < 100) return false; const C* up = old; for (size_t k = 0; k < n; k++) if (old[k].p[2] > up->p[2]) up = &old[k];
    const float cx = up->p[0], top = up->p[2] - .005f; float z0 = 9; for (size_t k = 0; k < n; k++) if (old[k].p[0] < cx - .06f) z0 = std::min(z0, old[k].p[2]); z0 += .034f;
    float R[28]; for (int i = 0; i < 28; i++) { const float a = i * 2 * PI / 28, z = z0 - .010f - .012f * (1 - std::cos(a)); R[i] = 0; float off = .003f; for (size_t k = 0; k < n; k++) { const float x = old[k].p[0] - cx, y = old[k].p[1]; const float d = std::fabs(old[k].p[2] - z); if (d < off && std::cos(std::atan2(y, x) - a) > .9999f) off = d, R[i] = std::hypot(x, y); } if (R[i] < .05f) return false; }
    const auto round_ = [&](float a) { const float u = a / (2 * PI) * 28, f = u - std::floor(u); const int i = (int(std::floor(u)) % 28 + 28) % 28; return R[i] * (1 - f) + R[(i + 1) % 28] * f; }; const auto rim = [&](float a) { return .010f + .012f * (1 - std::cos(a)); };
    const auto put = [&](vec3 p, float open) { C c = *up; c.p[0] = p.x; c.p[1] = p.y; c.p[2] = p.z; c.x[2] = uint8_t(open * 255); v.push_back(c); return uint32_t(v.size() - 1); };
    std::vector<uint32_t> eye; const int N = 36, M = 12; const auto wall = [&](float a, float e) { const float front = std::max(0.f, std::cos(a)), g = std::pow(std::max(std::cos(e), 0.f), .80f - .33f * front * front), s3 = std::fabs(std::cos(3 * a)), r = (round_(a) + .0035f - .0085f * (.5f + .5f * std::cos(a))) * g + .0042f * (1 - s3 * s3 * s3) * std::sin(std::min(e * 1.6f, PI / 2)) * g + .0016f * std::sin(2 * a + 1.3f + 4 * e) * std::sin(2 * e); return vec3{cx + r * std::cos(a), r * std::sin(a), z0 - rim(a) * (1 - e * 2 / PI) + (top - z0) * std::sin(e)}; };
    for (int k = 0; k < M; k++) { const float e = std::pow(float(k) / M, .85f) * PI / 2; for (int i = 0; i < N; i++) { const int seam = (i + 1) / 6, at = (i + 1) % 6 - 1; const float d = std::min(.16f, .0030f / std::max(.02f, .095f * std::cos(e))), a = seam * PI / 3 + (at < 2 ? at * d : d + (PI / 3 - 2 * d) * (at - 1) / 4.f); vec3 p = wall(a, e); if (!at) { const vec3 in{cx - p.x, -p.y, -(p.z - z0) * .8f}; p = p + in * (.0026f / std::max(length(in), .01f)); } put(p, at ? .96f : .48f); } }
    for (int k = 0; k < 6; k++) { const float a = (k + .5f) * PI / 3, e = .92f; const vec3 c = wall(a, e), u = normalize(wall(a + .02f, e) - c), w = normalize(wall(a, e + .02f) - c), o = normalize(cross(u, w)); uint32_t ring[7]; for (int i = 0; i < 6; i++) ring[i] = put(c + o * .0010f + u * (.0032f * std::cos(i * PI / 3)) + w * (.0032f * std::sin(i * PI / 3)), .0f); ring[6] = put(c + o * .0010f, .0f); for (int i = 0; i < 6; i++) for (uint32_t q : {ring[6], ring[i], ring[(i + 1) % 6]}) eye.push_back(q); }      // eyelets
    for (int k = 0; k + 1 < M; k++) for (int i = 0; i < N; i++) { const uint32_t a = uint32_t(k * N + i), b = uint32_t(k * N + (i + 1) % N); for (uint32_t q : {a, b, b + N, a, b + N, a + N}) t.push_back(q); }
    t.insert(t.end(), eye.begin(), eye.end()); const uint32_t peak = put({cx, 0, top}, .96f); for (int i = 0; i < N; i++) for (uint32_t q : {uint32_t((M - 1) * N + i), uint32_t((M - 1) * N + (i + 1) % N), peak}) t.push_back(q);
    { uint32_t ring[3][10]; const float r[3] = {.0085f, .0075f, .0045f}, h[3] = {-.002f, .0022f, .0040f}; for (int k = 0; k < 3; k++) for (int i = 0; i < 10; i++) ring[k][i] = put({cx + r[k] * std::cos(i * PI / 5), r[k] * std::sin(i * PI / 5), top + h[k]}, .96f); const uint32_t m = put({cx, 0, top + .0046f}, .96f); for (int i = 0; i < 10; i++) { const int j = (i + 1) % 10; for (int k = 0; k < 2; k++) for (uint32_t q : {ring[k][i], ring[k][j], ring[k + 1][j], ring[k][i], ring[k + 1][j], ring[k + 1][i]}) t.push_back(q); for (uint32_t q : {ring[2][i], ring[2][j], m}) t.push_back(q); } }
    const int W = 21, D = 6; const auto shield = [&](int i, int j, float dz) { const float b = (float(i) / (W - 1) * 2 - 1) * 1.02f, x = float(j) / D, L = .076f * std::max(0.f, 1 - std::pow(std::fabs(b) / 1.02f, 3.2f)), r = round_(b) - .008f + L * x, c = b * (1 - .20f * x), l = L / .076f, s = std::sin(b); return vec3{cx + r * std::cos(c), r * std::sin(c), z0 - .0005f + dz - rim(b) - (.014f * x * x + .046f * s * s * x + .008f * x) * l}; };
    uint32_t side[2][W * (D + 1)]; for (int s = 0; s < 2; s++) for (int i = 0; i < W; i++) for (int j = 0; j <= D; j++) side[s][i * (D + 1) + j] = put(shield(i, j, s ? -.0018f : .0018f), s ? .55f : .96f);
    for (int s = 0; s < 2; s++) for (int i = 0; i + 1 < W; i++) for (int j = 0; j < D; j++) { const uint32_t a = side[s][i * (D + 1) + j], b = side[s][i * (D + 1) + j + 1], c = side[s][(i + 1) * (D + 1) + j + 1], d = side[s][(i + 1) * (D + 1) + j]; if (s) for (uint32_t q : {a, c, b, a, d, c}) t.push_back(q); else for (uint32_t q : {a, b, c, a, c, d}) t.push_back(q); }
    for (int i = 0; i + 1 < W; i++) { uint32_t e[4]; for (int k = 0; k < 4; k++) { const vec3 p = shield(i + (k & 1), D, k & 2 ? -.0018f : .0018f); e[k] = put(p, .85f); } for (uint32_t q : {e[2], e[3], e[1], e[2], e[1], e[0]}) t.push_back(q); }
    std::vector<vec3> nn(v.size(), vec3{0, 0, 0}); const auto P = [&](uint32_t k) { return vec3{v[k].p[0], v[k].p[1], v[k].p[2]}; }; for (size_t k = 0; k < t.size(); k += 3) { const vec3 a = P(t[k]), c = cross(P(t[k + 1]) - a, P(t[k + 2]) - a); for (int e = 0; e < 3; e++) nn[t[k + size_t(e)]] = nn[t[k + size_t(e)]] + c; }
    for (size_t k = 0; k < v.size(); k++) { const vec3 q = normalize(nn[k] + vec3{0, 0, 1e-12f}); const auto b = [](float x) { return uint32_t(int(std::lround(x * 511))) & 1023u; }; v[k].n = b(q.x) | b(q.y) << 10 | b(q.z) << 20; }
    return true;
}
