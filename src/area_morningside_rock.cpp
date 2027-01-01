// The outcrops of Morningside Park weathered: they come from tools/cook_outcrops.py as blocks with straight arrises, cut off clean where the ground begins. Here, when the park is built, the arrises are broken and wander,
// the tops are worn round by ice and feet, and along the foot lies what falls and washes down: earth in small fans, broken blocks, leaves. Every shift depends on the place in the world alone, so that neighbouring pieces
// and the coarser versions still meet. How near a corner lies to the foot goes to shaders/schist.glsl in ex[1]: 0 nothing known, 1 to 250 centimetres up from the earth, 252 a loose block.
#include "world.h"
#include "core.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <functional>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>
float parkWalk(const World& w, vec3 p);      // area_morningside_plant.cpp: metres to the nearest walk
namespace {
std::atomic<int> fallen{0};
float n3(vec3 p, int s) { const float a = fbm2(p.x + 3.1f * s, p.y + .37f * p.z, 2), b = fbm2(p.y + 7.7f * s + 40, p.z - .41f * p.x, 2); return a + b - 1; }      // about -.5 to .5
const vec3 LEAF{.3023f, .0643f, .9511f};      // across the leaves of the schist here: tools/cook_outcrops.py, F
vec3 moved(vec3 p) {
    // the arrises wander by a hand, and each leaf of a bed has crept its own way along the bed below
    const vec3 q = p * (1 / .85f), r = p * (1 / .31f); vec3 o{.17f * n3(q, 1) + .075f * n3(r, 4), .17f * n3(q, 2) + .075f * n3(r, 5), .10f * n3(q, 3) + .045f * n3(r, 6)};
    const float h = dot(p, LEAF) + .10f * n3(p * .5f, 7), k = h / .29f; const int i = int(std::floor(k)); const float f = smoothstep(.70f, 1.f, k - i);
    const auto out = [](int b) { return vec2{hashf(b + 400, 17) - .5f, hashf(b + 400, 71) - .5f}; }; const vec2 a = out(i), c = out(i + 1); o += vec3{mixf(a.x, c.x, f), mixf(a.y, c.y, f), 0} * .20f;
    // a bed is no plate many metres long: joints across it, no two in one line, and every block between them stands a little before or behind the next, higher or lower
    const float u = .208f * p.x - .978f * p.y + .5f * n3(p * .45f, 9), v = .930f * p.x + .198f * p.y + .4f * n3(p * .5f, 10), b = h / .52f; const int B = int(std::floor(b)); const float e = 1.05f + 1.25f * hashf(B + 300, 3), x = u / e + 9 * hashf(B + 300, 5), y = v / (1.2f * e) + 9 * hashf(B + 300, 6); const int X = int(std::floor(x)), Y = int(std::floor(y));
    const auto block = [&](int q, int r) { return vec2{hashf(q * 7 + B * 131, r * 5 + 11) - .5f, hashf(q * 11 + B * 57, r * 3 + 29) - .5f}; }; const float fx = smoothstep(.76f, 1.f, x - X), fy = smoothstep(.76f, 1.f, y - Y), in = smoothstep(0, .16f, b - B) * smoothstep(1.f, .84f, b - B); const vec2 k0 = block(X, Y), k1 = block(X + 1, Y), k2 = block(X, Y + 1), k3 = block(X + 1, Y + 1), k4 = (k0 * (1 - fx) + k1 * fx) * (1 - fy) + (k2 * (1 - fx) + k3 * fx) * fy;
    return p + o + (vec3{.930f, .198f, -.309f} * (.36f * k4.x) + LEAF * (.17f * k4.y)) * in;
}
}
// ground: height of the earth there. at: where each piece of cliff stands; foot: takes the points at which the rock comes out of the earth
static size_t weatherRock(Mesh& m, vec3 at, bool cliff, const std::function<float(float, float)>& ground, std::vector<std::pair<vec3, vec2>>* foot) {
    const size_t N = m.v.size(); if (N == 0) return 0; std::unordered_map<uint64_t, uint32_t> seen; std::vector<uint32_t> of(N); std::vector<vec3> P; seen.reserve(N);
    for (size_t k = 0; k < N; k++) { const vec3 p = m.v[k].p; const uint64_t key = uint64_t(uint32_t(int(std::lround(p.x * 2000)) + (1 << 20))) << 42 | uint64_t(uint32_t(int(std::lround(p.y * 2000)) + (1 << 20)) & 0x1fffff) << 21 | (uint32_t(int(std::lround(p.z * 2000)) + (1 << 20)) & 0x1fffff); auto r = seen.emplace(key, uint32_t(P.size())); if (r.second) P.push_back(p); of[k] = r.first->second; }
    const size_t M = P.size(); std::vector<uint8_t> rim(M, 0), seam(M, 0); std::unordered_map<uint64_t, int> edge; edge.reserve(m.i.size()); auto ek = [](uint32_t a, uint32_t b) { return uint64_t(std::min(a, b)) << 32 | std::max(a, b); };
    for (size_t t = 0; t + 2 < m.i.size(); t += 3) for (int e = 0; e < 3; e++) edge[ek(of[m.i[t + size_t(e)]], of[m.i[t + size_t((e + 1) % 3)]])]++;
    if (cliff) for (size_t k = 0; k < M; k++) seam[k] = std::fabs(std::fabs(P[k].x) - 11) < .14f || std::fabs(std::fabs(P[k].y) - 11) < .14f;      // pieces of 22 metres
    for (auto& e : edge) if (e.second == 1) for (uint32_t k : {uint32_t(e.first >> 32), uint32_t(e.first)}) rim[k] = 1;
    auto normals = [&](std::vector<vec3>& n) { n.assign(M, {0, 0, 0}); for (size_t t = 0; t + 2 < m.i.size(); t += 3) { const uint32_t a = of[m.i[t]], b = of[m.i[t + 1]], c = of[m.i[t + 2]]; const vec3 q = cross(P[b] - P[a], P[c] - P[a]); n[a] += q; n[b] += q; n[c] += q; } for (auto& q : n) q = dot(q, q) > 1e-20f ? normalize(q) : vec3{0, 0, 1}; };
    if (cliff) {      // crumbs that the cook left hanging in the air come down to the earth
        std::vector<uint32_t> up(M); for (size_t k = 0; k < M; k++) up[k] = uint32_t(k); const auto top = [&](uint32_t k) { while (up[k] != k) k = up[k] = up[up[k]]; return k; }; for (auto& e : edge) up[top(uint32_t(e.first >> 32))] = top(uint32_t(e.first));
        std::vector<float> air(M, 1e9f); std::vector<int> size(M, 0); for (size_t k = 0; k < M; k++) { const uint32_t t = top(uint32_t(k)); size[t]++; air[t] = rim[k] || seam[k] ? -1 : std::min(air[t], P[k].z + at.z - ground(P[k].x + at.x, P[k].y + at.y)); }
        for (size_t k = 0; k < M; k++) if (const uint32_t t = top(uint32_t(k)); air[t] > .02f && size[t] < 400) { P[k].z -= air[t] + .10f; if (t == k) fallen++; }
    }
    const std::vector<vec3> P0 = P; if (cliff) for (auto& p : P) p = moved(p + at) - at;
    // worn: what stands out and looks up goes back towards its neighbours, twice; an arris on a wall keeps most of itself
    std::vector<vec3> n, sum(M); std::vector<float> many(M), worn(M, 0.f); for (int turn = 0; turn < 2; turn++) { normals(n); std::fill(sum.begin(), sum.end(), vec3{0, 0, 0}); std::fill(many.begin(), many.end(), 0.f); for (auto& e : edge) { const uint32_t a = uint32_t(e.first >> 32), b = uint32_t(e.first); sum[a] += P[b]; sum[b] += P[a]; many[a]++; many[b]++; }
        for (size_t k = 0; k < M; k++) { if (rim[k] || seam[k] || many[k] < 3) continue; const vec3 d = sum[k] * (1 / many[k]) - P[k]; const float out = -dot(d, n[k]) / (length(d) + .03f); if (out <= 0) continue; const float w = smoothstep(.05f, .5f, out) * mixf(.20f, .60f, smoothstep(-.1f, .65f, n[k].z)); P[k] += d * w; worn[k] = std::max(worn[k], w / .60f); } }
    for (int turn = 0; turn < 5; turn++) { size_t bad = 0; for (size_t t = 0; t + 2 < m.i.size(); t += 3) { const uint32_t a = of[m.i[t]], b = of[m.i[t + 1]], c = of[m.i[t + 2]]; const vec3 x = cross(P[b] - P[a], P[c] - P[a]), y = cross(P0[b] - P0[a], P0[c] - P0[a]); if (dot(x, y) > .25f * length(x) * length(y)) continue; bad++; for (uint32_t k : {a, b, c}) if (!seam[k]) P[k] = mix(P[k], P0[k], .45f); } if (!bad) break; }      // no face may fold over
    normals(n); std::vector<vec3> own(N, vec3{0, 0, 0}); for (size_t t = 0; t + 2 < m.i.size(); t += 3) { const vec3 q = cross(P[of[m.i[t + 1]]] - P[of[m.i[t]]], P[of[m.i[t + 2]]] - P[of[m.i[t]]]); for (int e = 0; e < 3; e++) own[m.i[t + size_t(e)]] += q; }
    std::vector<uint8_t> up(M, 252); if (cliff) { std::vector<vec2> R; for (size_t k = 0; k < M; k++) if (rim[k] && !seam[k]) R.push_back({P[k].x, P[k].y}); std::map<std::pair<int, int>, std::vector<vec2>> cell; for (vec2 r : R) cell[{int(std::floor(r.x / 2)), int(std::floor(r.y / 2))}].push_back(r);
        for (size_t k = 0; k < M; k++) { float d = 2.4f; const int i = int(std::floor(P[k].x / 2)), j = int(std::floor(P[k].y / 2)); for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) if (auto f = cell.find({i + a, j + b}); f != cell.end()) for (vec2 r : f->second) d = std::min(d, length(r - vec2{P[k].x, P[k].y})); if (d >= 2.4f) { up[k] = 250; continue; }
            const float h = P[k].z + at.z - ground(P[k].x + at.x, P[k].y + at.y); up[k] = uint8_t(clampf(1 + 100 * (std::max(h, 0.f) + std::max(0.f, d - 1.1f) * 1.4f), 1, 250));
            if (foot && std::fabs(h) < .16f && d < 1.7f && !seam[k]) { const vec2 o{n[k].x, n[k].y}; const float l = length(o); if (l > .15f) foot->push_back({P[k] + at, o * (1 / l)}); } } }
    for (size_t k = 0; k < N; k++) { Vtx& v = m.v[k]; const uint32_t q = of[k]; const vec3 was = unpackN(v.n), o = dot(own[k], own[k]) > 1e-20f ? normalize(own[k]) : was; v.p = P[q]; v.n = packN(normalize((o * .6f + was * .4f) * mixf(1, .35f, worn[q]) + n[q] * (.15f + worn[q]))); if (v.mat == M_ROCK) v.ex[0] = 240, v.ex[1] = up[q]; }
    return M;
}
// What lies along the foot: fans of earth, blocks that broke off, leaves blown against the rock. Fewer where no walk is near
static void earthFoot(World& w, const std::vector<std::pair<vec3, vec2>>& foot) {
    Rng g(1873); const int dr = w.proto("leaf_drift"); auto& m = w.st; m.frame({0, 0, 0}); std::map<std::pair<int, int>, int> had; int fans = 0, blocks = 0, drifts = 0;
    for (auto& f : foot) { const vec3 p = f.first; const float walk = parkWalk(w, p); if (walk > 26) continue; const std::pair<int, int> c{int(std::floor(p.x / .62f)), int(std::floor(p.y / .62f))}; if (had[c]++) continue; const float r = g.f(), many = fbm2(p.x * .23f + 5, p.y * .23f, 2);
        // earth: a low cone against the rock, open to one side by the way the ground lies; at a walk it only spills over the edge of the asphalt
        if (r < .35f + 1.1f * (many - .3f)) { const float R = std::min(g.range(.30f, .62f), .16f + walk * .9f), h = R * g.range(.20f, .34f); if (R > .15f) { const vec2 o{p.x + f.second.x * .10f, p.y + f.second.y * .10f}; const float s = g.range(.72f, .98f), z0 = w.groundZ(o.x, o.y); m.tint = {uint8_t(222 * s), uint8_t(212 * s), uint8_t(198 * s)}; const int K = 9; const uint32_t mid = m.vert({o.x, o.y, z0 + h}, {0, 0, 1}, o.x, o.y, M_BANK); uint32_t in[K], ring[K];
                for (int k = 0; k < K; k++) { const float a = 6.2831853f * k / K, q = R * (.72f + .5f * hashf(fans * 13 + k, 5)), cs = std::cos(a), sn = std::sin(a); const vec2 e{o.x + cs * q, o.y + sn * q}, i{o.x + cs * q * .52f, o.y + sn * q * .52f}; in[k] = m.vert({i.x, i.y, w.groundZ(i.x, i.y) + h * (.50f + .2f * hashf(fans * 7 + k, 9))}, normalize(vec3{cs * .35f, sn * .35f, 1}), i.x, i.y, M_BANK); ring[k] = m.vert({e.x, e.y, w.groundZ(e.x, e.y) - .015f}, normalize(vec3{cs * .25f, sn * .25f, 1}), e.x, e.y, M_BANK); }
                for (int k = 0; k < K; k++) { const int l = (k + 1) % K; m.i.insert(m.i.end(), {mid, in[k], in[l], in[k], ring[k], ring[l], in[k], ring[l], in[l]}); } fans++; } }
        if (g.f() < .10f + .55f * std::max(0.f, many - .42f)) for (int k = 0, e = 1 + g.i(3); k < e; k++) { const float sc = .10f + .42f * g.f() * g.f(), far = g.range(.05f, .75f); const vec2 o{p.x + f.second.x * far + g.range(-.4f, .4f), p.y + f.second.y * far + g.range(-.4f, .4f)}; if (parkWalk(w, {o.x, o.y, p.z}) < sc * 1.1f + .1f) continue; const uint8_t t = uint8_t(196 + g.i(50)); w.put("mp_rock_block" + std::to_string(g.i(6)), {o.x, o.y, w.groundZ(o.x, o.y) + sc * g.range(-.10f, .12f)}, g.f() * 6.283f, 0, 0, {t, uint8_t(t - 6), uint8_t(t - 16)}, sc, g.f()); blocks++; }
        if (dr >= 0 && g.f() < .34f) { const vec2 o{p.x + f.second.x * g.range(.05f, .3f), p.y + f.second.y * g.range(.05f, .3f)}; const uint8_t q = uint8_t(140 + g.i(80)); w.put(dr, {o.x, o.y, w.groundZ(o.x, o.y) + .012f}, g.f() * 6.283f, 0, 0, {q, uint8_t(q * .90f), uint8_t(q * .76f)}, g.range(.45f, .95f), g.f()); drifts++; } }
    m.tint = {}; fprintf(stderr, "foot of the outcrops: %zu points, %d fans of earth, %d blocks, %d drifts of leaves\n", foot.size(), fans, blocks, drifts);
}
void weatherRocks(World& w) {
    const double t = nowSeconds(); std::vector<size_t> K; for (size_t k = 0; k < w.protos.size(); k++) if (!w.protos[k].name.compare(0, 8, "mp_rock_")) K.push_back(k); std::vector<std::vector<std::pair<vec3, vec2>>> foot(K.size()); w.groundZ(330, -60); const std::function<float(float, float)> z = [&](float x, float y) { return w.groundZ(x, y); };
    parallelFor(int(K.size()), [&](int j) { Proto& P = w.protos[K[size_t(j)]]; const bool cliff = P.name.find("cliff") != std::string::npos; if (cliff && w.inst[K[size_t(j)]].empty()) return; const vec3 at = cliff ? w.inst[K[size_t(j)]][0].p : vec3{0, 0, 0}; for (int l = 0; l < P.nlod; l++) weatherRock(P.lod[l], at, cliff, z, l || !cliff ? nullptr : &foot[size_t(j)]); if (cliff) P.radius += .4f; }, 1);
    std::vector<std::pair<vec3, vec2>> all; for (auto& f : foot) all.insert(all.end(), f.begin(), f.end()); earthFoot(w, all); fprintf(stderr, "outcrops weathered: %zu pieces, %d crumbs let down, %.1f s\n", K.size(), fallen.load(), nowSeconds() - t);
}
