// What rain and dirt need to know about the shape. findCorners() (edges.cpp) tells every flat face where its outside edges run; here the same face learns where something
// stands out from it: a coping, sill or moulding above, a ledge or plinth below, another wall at its ends. shaders/weather.glsl turns the distances into soot, runs, splashes
// and the grime of inner corners. Explicit leaks (an open joint, bronze on stone, letters full of soot) are stains, drawn over the finished surfaces (stain() below).
#include "world.h"
#include "core.h"
#include "bvh.h"
#include "weather.h"
#include <algorithm>
#include <cmath>
uint16_t edgeCode(float d, bool inner) { return uint16_t((inner ? 32768 : 0) + (d < .0005f ? 1 : int(clampf(2 + std::log2(d / .001f) * 2000.f, 2, 32766)))); }       // see edgeOf() in gbuffer.vert
// Flat polygons (walls cut round windows, gables): triangles that share corners and one normal. They join the rectangles of findCorners() with their bounding box.
static void addPolygons(const Mesh& m, std::vector<DirtFace>& F, std::vector<uint32_t>& V, const std::vector<uint8_t>& took, const bool* of) {
    std::vector<uint32_t> tr; for (size_t t = 0; t < took.size(); t++) { if (took[t]) continue; const Vtx &a = m.v[m.i[t * 3]], &b = m.v[m.i[t * 3 + 1]], &c = m.v[m.i[t * 3 + 2]]; if (of[a.mat] && int(kMat[a.mat].flags) & 1 && a.n == b.n && a.n == c.n && std::fabs(a.p.x) < 340 && std::fabs(a.p.y) < 430) tr.push_back(uint32_t(t)); }
    std::vector<uint32_t> up(m.v.size()); for (uint32_t t : tr) for (int j = 0; j < 3; j++) up[m.i[t * 3 + j]] = m.i[t * 3 + j]; auto root = [&](uint32_t x) { while (up[x] != x) x = up[x] = up[up[x]]; return x; };
    for (uint32_t t : tr) { uint32_t a = root(m.i[t * 3]), b = root(m.i[t * 3 + 1]), c = root(m.i[t * 3 + 2]), l = std::min({a, b, c}); up[a] = up[b] = up[c] = l; }
    std::vector<std::pair<uint32_t, uint32_t>> R; R.reserve(tr.size() * 3); for (uint32_t t : tr) for (int j = 0; j < 3; j++) R.push_back({root(m.i[t * 3 + j]), m.i[t * 3 + j]});
    std::sort(R.begin(), R.end()); R.erase(std::unique(R.begin(), R.end()), R.end());
    for (size_t i = 0; i < R.size();) {
        size_t e = i; const Vtx& v0 = m.v[R[i].second]; DirtFace f; f.at = uint32_t(V.size()); f.n = normalize(unpackN(v0.n)); f.d = dot(v0.p, f.n);
        if (std::fabs(f.n.z) > .72f) { f.T = normalize(vec3{1, 0, 0} - f.n * f.n.x); f.B = cross(f.n, f.T); if (f.n.z < 0) f.B = f.B * -1.f; } else { f.T = normalize(vec3{-f.n.y, f.n.x, 0}); f.B = cross(f.n, f.T); }
        for (int a = 0; a < 2; a++) { f.lo[a] = 1e9f; f.hi[a] = -1e9f; } for (; e < R.size() && R[e].first == R[i].first; e++) { V.push_back(R[e].second); for (int a = 0; a < 2; a++) { float x = dot(m.v[R[e].second].p, a ? f.B : f.T); f.lo[a] = std::min(f.lo[a], x); f.hi[a] = std::max(f.hi[a], x); } }
        f.nv = int(e - i); f.weather = std::min(f.hi[0] - f.lo[0], f.hi[1] - f.lo[1]) > .05f; if (f.weather) F.push_back(f); else V.resize(f.at); i = e;
    }
}
// Water that a sill or a short ledge throws off leaves it at its two ends: below them stands a dark run on the wall (tour 334, 1400). Not every end has one, brick rarely.
static void sillRuns(World& w, const std::vector<DirtFace>& F, size_t nq, const std::vector<uint32_t>& V, const std::vector<uint64_t>& ed, const Bvh& bv) {
    const Mesh& m = w.st; size_t n = 0; auto outer = [&](uint64_t e, int s) { const uint32_t c = e >> (16 * s) & 0xffff; return c && c < 32768; };
    for (size_t i = 0; i < nq; i++) {
        const DirtFace& f = F[i]; const float h = f.hi[1] - f.lo[1], l = f.hi[0] - f.lo[0]; if (!f.weather || std::fabs(f.n.z) > .05f || h < .04f || h > .34f || l < .55f || l > 3.4f) continue;
        const uint64_t e = ed[V[f.at]]; if (!outer(e, 0) || !outer(e, 1) || !outer(e, 3)) continue;
        for (int s = 0; s < 2; s++) {
            const vec3 p = f.T * (s ? f.lo[0] + .05f : f.hi[0] - .05f) + f.B * (f.lo[1] - .02f) + f.n * f.d; Rng g(uint32_t(int(std::floor(p.x * 50)) * 73856093 ^ int(std::floor(p.y * 50)) * 19349663 ^ int(std::floor(p.z * 50)) * 83492791)); g.f(); const float lot = g.f();
            Bvh::Hit q; if (!bv.trace(p, f.n * -1.f, .45f, q) || q.t < .012f || dot(q.n, f.n) * (dot(q.n, f.n) < 0 ? -1.f : 1.f) < .98f) continue; const Vtx& on = m.v[m.i[q.id * 3]]; const int mat = on.mat; if (!(int(kMat[mat].flags) & 1)) continue;
            const bool brick = mat <= M_BRICK_MIXED || mat == M_BRICK_CHAPEL || mat == M_BRICK_WING || mat == M_BRICK_PRESSED || mat == M_ECBRICK || mat == M_STACKBRICK || mat == M_BRICK_PALE, clean = !brick && on.ex[3] > 0 && on.ex[3] < 6; if (lot > (brick ? .30f : clean ? .35f : .62f)) continue;
            const vec3 a = p - f.n * q.t; const float hw = g.range(.05f, .13f); float L = .30f + 1.1f * g.f() * g.f(), ok = 0; auto wall = [&](vec3 x) { Bvh::Hit k; return bv.trace(x + f.n * .03f, f.n * -1.f, .04f, k) && std::fabs(k.t - .03f) < .004f; };
            if (!wall(a + f.T * hw) || !wall(a - f.T * hw)) continue; for (float t = .06f; t <= L; t += .06f) { if (!wall(a - f.B * t)) break; ok = t; } if (ok < .22f) continue;
            static const Tint C[5] = {{140, 138, 112}, {122, 122, 114}, {132, 142, 112}, {150, 132, 104}, {158, 162, 100}};      // the last: the yellow-green one at Hartley (tour 1400)
            stain(w, a, std::atan2(f.n.x, -f.n.y), hw, L, g.f() < .35f ? STAIN_DRIPS : STAIN_RUN, (brick ? .38f : clean ? .35f : .72f) * g.range(.5f, 1.1f), C[int(g.f() * (brick ? 3.99f : 4.99f))], int(g.f() * 255), 0, ok); n++;
        }
    }
    fprintf(stderr, "weather: %zu runs under the ends of sills\n", n);
}
void findLedges(World& w, std::vector<DirtFace>& F, std::vector<uint32_t>& V, const std::vector<uint8_t>& took, const bool* of, std::vector<uint64_t>& ed) {
    const Mesh& m = w.st; size_t nq = F.size(); addPolygons(m, F, V, took, of); std::vector<vec3> tv; std::vector<uint32_t> ti; tv.reserve(took.size() * 3); ti.reserve(took.size());      // ledges: every piece of stone or brick longer than 4 cm, curved mouldings too
    for (size_t t = 0; t < took.size(); t++) { const vec3 &a = m.v[m.i[t * 3]].p, &b = m.v[m.i[t * 3 + 1]].p, &c = m.v[m.i[t * 3 + 2]].p; if (!of[m.v[m.i[t * 3]].mat] || std::fabs(a.x) >= 340 || std::fabs(a.y) >= 430) continue; vec3 u = b - a, w = c - a, x = c - b; if (std::max({dot(u, u), dot(w, w), dot(x, x)}) < .0016f) continue; tv.push_back(a); tv.push_back(b); tv.push_back(c); ti.push_back(uint32_t(t)); }
    if (F.empty()) return; Bvh bv; bv.build(tv, ti); std::atomic<size_t> cnt{0};
    parallelFor(int((F.size() + 1023) / 1024), [&](int b) { size_t c = 0; for (size_t i = size_t(b) * 1024; i < std::min(F.size(), size_t(b + 1) * 1024); i++) {
        auto& f = F[i]; if (!f.weather) continue; const bool wall = std::fabs(f.n.z) < .5f;
        for (int s = 0; s < 4; s++) {
            if (ed[V[f.at]] >> (16 * s) & 0xffff) continue;                                                                    // an outside edge
            const int a = s / 2; const float ex = s & 1 ? f.lo[a] : f.hi[a], l0 = f.lo[1 - a], l1 = f.hi[1 - a]; const vec3 ax = a ? f.B : f.T, al = a ? f.T : f.B, out = ax * (s & 1 ? -1.f : 1.f); const float in = std::min(.012f, (f.hi[a] - f.lo[a]) * .4f);
            auto probe = [&](float t, float off, float back, float reach) { vec3 o = al * mixf(l0, l1, t) + ax * ex + f.n * (f.d + off) - out * back; Bvh::Hit h; if (!bv.trace(o, out, back + reach, h) || std::fabs(dot(h.n, out)) < .35f) return -1.f; return std::max(0.f, h.t - back); };
            float d = -1; int n = 0; for (float t : {.2f, .5f, .8f}) { float q = probe(t, .004f, in, .006f); if (q >= 0) n++; } if (n >= 2) d = 0;
            else if (wall && a == 1) { float v[3]; int k = 0; for (float t : {.2f, .5f, .8f}) { float q = probe(t, .035f, in, s & 1 ? .6f : 4.f); if (q >= 0) v[k++] = q; } if (k >= 2) d = k == 3 ? std::max(std::min(v[0], v[1]), std::min(std::max(v[0], v[1]), v[2])) : std::max(v[0], v[1]); }      // further off: the ledge the water falls from, the one it splashes on
            if (d < 0) continue; c++; for (int j = 0; j < f.nv; j++) { const uint32_t q = V[f.at + size_t(j)]; float x = dot(m.v[q].p, ax); ed[q] |= uint64_t(edgeCode((s & 1 ? x - f.lo[a] : f.hi[a] - x) + d, true)) << (16 * s); }
        } } cnt += c; });
    fprintf(stderr, "weather: %zu rectangles, %zu polygons, %zu sides with something standing out\n", nq, F.size() - nq, cnt.load()); sillRuns(w, F, nq, V, ed, bv); airMarks(w, bv);
}
void stain(World& w, vec3 p, float yaw, float hw, float len, int kind, float k, Tint t, int seed, float v0, float v1) {
    if (v1 < 0) v1 = len; MeshBuilder& b = w.stains; b.frame(p, yaw); b.tint = t; const uint32_t i = uint32_t(b.v.size()); const float y = -.0008f;
    for (int c = 0; c < 4; c++) { const float x = c == 0 || c == 3 ? -hw : hw, v = c < 2 ? v1 : v0; uint32_t q = b.vert({x, y, -v}, {0, -1, 0}, x, v, Mat(kind)); auto& e = b.v[q].ex; e[0] = uint8_t(clampf(k, 0, 1) * 255); e[1] = uint8_t(seed & 255); e[2] = uint8_t(clampf(hw / 2, 0, 1) * 255 + .5f); e[3] = uint8_t(clampf(len / 4, 0, 1) * 255 + .5f); }
    b.i.insert(b.i.end(), {i, i + 1, i + 2, i, i + 2, i + 3}); b.frame({0, 0, 0});
}
