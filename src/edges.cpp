// Outside corners. Displacement in the shader moves the picture inside a flat face, but the outline of the face stays a ruler-straight line. Here every flat
// rectangular face of brick, stone or paving learns how far its points lie from its own convex edges (where another face turns away backwards). The shader
// (cornerCut in gbuffer.frag) then carves the joints, a small round and chips through the edge, so that the outline itself is notched course by course.
#include "world.h"
#include "core.h"
#include "weather.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <unordered_map>
namespace {
struct Side { vec3 a, b, out, n; };         // one straight side of a face: its ends, the way out of the face, the face's normal
struct FaceQ { uint32_t v[4]; int nv; vec3 n, T, B; float lo[2], hi[2]; int side[4]; };       // side: +T, -T, +B, -B
bool wanted(int m) {
    const MatDef& d = kMat[m]; if (d.metal > .5f || int(d.flags) & (4 | 16)) return false; if (m == M_STEP || m == M_STEPPINK) return true;
    switch (d.layer) { case M_BRICK_HALL: case M_BRICK_RED: case M_BRICK_BUFF: case M_BRICK_MIXED: case M_LIMESTONE: case M_GRANITE: case M_PINKGRANITE: case M_SCHIST: case M_ASHLAR: case M_CONCRETE: case M_TERRACOTTA: case M_HERRINGBONE: case M_HEX: case M_SIDEWALK: return m != M_CITYWALL && m != M_CITYROOF && m != M_PAINT; }
    return d.layer > L_HEDGE;             // walls' layers added later (chapel brick)
}
uint64_t cellOf(vec3 p) { return uint64_t(int(std::floor(p.x)) + 4096) << 40 | uint64_t(int(std::floor(p.y)) + 4096) << 20 | uint64_t(int(std::floor(p.z)) + 512); }
float segDist(vec3 p, const Side& s) { vec3 d = s.b - s.a; float t = clampf(dot(p - s.a, d) / std::max(dot(d, d), 1e-9f), 0, 1); return length(p - (s.a + d * t)); }
uint16_t code(float d) { return edgeCode(d, false); }
}
std::vector<uint64_t> findCorners(World& w) {
    auto& m = w.st; size_t nt = m.i.size() / 3; std::vector<uint64_t> ed(m.v.size(), 0); std::vector<FaceQ> F; F.reserve(nt / 3); std::vector<DirtFace> D; D.reserve(nt / 3); std::vector<uint32_t> DV; DV.reserve(nt * 2); std::vector<uint8_t> took(nt, 0);
    // faces: a pair of triangles on four corners of their own, or one triangle strip shares nothing with others. Anything else is left alone.
    std::vector<uint8_t> cnt(m.v.size(), 0); for (uint32_t i : m.i) if (cnt[i] < 255) cnt[i]++;
    for (size_t t = 0; t + 1 < nt; t++) {
        const uint32_t* q = &m.i[t * 3]; const Vtx& v0 = m.v[q[0]]; if (!wanted(v0.mat) || std::fabs(v0.p.x) > 900 || std::fabs(v0.p.y) > 1100) continue;
        uint32_t id[4] = {q[0], q[1], q[2], 0}; int k = 3; for (int j = 3; j < 6; j++) if (q[j] != q[0] && q[j] != q[1] && q[j] != q[2]) { if (k == 4) { k = 5; break; } id[k++] = q[j]; } if (k != 4) continue; int c = 0; for (int j = 0; j < 4; j++) c += cnt[id[j]]; if (c != 6) continue;
        bool flat = true; for (int j = 1; j < 4; j++) flat &= m.v[id[j]].n == v0.n && m.v[id[j]].mat == v0.mat; if (!flat) continue; t++;
        FaceQ f; f.nv = 4; memcpy(f.v, id, sizeof id); f.n = normalize(unpackN(v0.n)); 
        if (v0.mat == M_STEP || v0.mat == M_STEPPINK) { const Vtx &a = m.v[q[0]], &b = m.v[q[1]], &e = m.v[q[2]]; vec3 p1 = b.p - a.p, p2 = e.p - a.p; float u1 = b.u - a.u, u2 = e.u - a.u, w1 = b.v - a.v, w2 = e.v - a.v, D = u1 * w2 - u2 * w1; if (std::fabs(D) < 1e-9f) continue; f.T = normalize((p1 * w2 - p2 * w1) * (1 / D)); f.B = normalize((p2 * u1 - p1 * u2) * (1 / D)); if (std::fabs(dot(f.T, f.B)) > .05f) continue; }
        else if (std::fabs(f.n.z) > .72f) { f.T = normalize(vec3{1, 0, 0} - f.n * f.n.x); f.B = cross(f.n, f.T); if (f.n.z < 0) f.B = f.B * -1.f; } else { f.T = normalize(vec3{-f.n.y, f.n.x, 0}); f.B = cross(f.n, f.T); }
        for (int a = 0; a < 2; a++) { f.lo[a] = 1e9f; f.hi[a] = -1e9f; for (int j = 0; j < 4; j++) { float s = dot(m.v[id[j]].p, a ? f.B : f.T); f.lo[a] = std::min(f.lo[a], s); f.hi[a] = std::max(f.hi[a], s); } }
        const float thin = std::min(f.hi[0] - f.lo[0], f.hi[1] - f.lo[1]); if (thin < .004f) continue;
        if (std::fabs(v0.p.x) < 340 && std::fabs(v0.p.y) < 430) { DirtFace g; g.at = uint32_t(DV.size()); g.nv = 4; DV.insert(DV.end(), id, id + 4); took[t] = took[t - 1] = 1; g.n = f.n; g.T = f.T; g.B = f.B; for (int a = 0; a < 2; a++) { g.lo[a] = f.lo[a]; g.hi[a] = f.hi[a]; } g.d = dot(v0.p, f.n); g.weather = thin > .012f && int(kMat[v0.mat].flags) & 1; D.push_back(g); }
        if (thin < .03f) continue; F.push_back(f);
    }
    std::vector<Side> S; S.reserve(F.size() * 4);
    for (auto& f : F) for (int s = 0; s < 4; s++) {
        f.side[s] = -1; int a = s / 2; float ex = s & 1 ? f.lo[a] : f.hi[a]; vec3 ax = a ? f.B : f.T, al = a ? f.T : f.B; uint32_t on[4]; int k = 0; for (int j = 0; j < 4; j++) if (std::fabs(dot(m.v[f.v[j]].p, ax) - ex) < .002f) on[k++] = f.v[j]; if (k != 2) continue;
        Side q{m.v[on[0]].p, m.v[on[1]].p, ax * (s & 1 ? -1.f : 1.f), f.n}; if (std::fabs(dot(q.b - q.a, al)) < .9f * (f.hi[1 - a] - f.lo[1 - a]) || length(q.b - q.a) < .03f) continue; f.side[s] = int(S.size()); S.push_back(q);
    }
    std::vector<std::pair<uint64_t, uint32_t>> C; C.reserve(S.size() * 3);
    for (size_t i = 0; i < S.size(); i++) { auto& s = S[i]; vec3 d = s.b - s.a; float L = length(d); int n = std::max(1, int(L / .45f)); uint64_t last = ~0ull; for (int k = 0; k <= n; k++) { uint64_t c = cellOf(s.a + d * (float(k) / n)); if (c != last) C.push_back({c, uint32_t(i)}); last = c; } }
    std::sort(C.begin(), C.end()); std::unordered_map<uint64_t, uint32_t> H; H.reserve(C.size() / 2); for (size_t i = 0; i < C.size(); i++) if (!i || C[i].first != C[i - 1].first) H[C[i].first] = uint32_t(i);
    auto convexAt = [&](vec3 p, int self) -> int {        // 1: turns away backwards squarely (the shader carves both sides as if they met at a right angle: on the flat bends of a moulding that drew slits), -1: goes on in the same plane, 0: neither
        const Side& me = S[self]; int r = 0; uint64_t seen[8]; int ns = 0; for (int c = 0; c < 8; c++) { uint64_t k = cellOf(p + vec3{c & 1 ? .006f : -.006f, c & 2 ? .006f : -.006f, c & 4 ? .006f : -.006f}); bool dup = false; for (int j = 0; j < ns; j++) dup |= seen[j] == k; if (dup) continue; seen[ns++] = k; auto it = H.find(k); if (it == H.end()) continue;
            for (size_t i = it->second; i < C.size() && C[i].first == k; i++) { int o = int(C[i].second); if (o == self) continue; const Side& s = S[o]; if (segDist(p, s) > .004f) continue; float nn = dot(me.n, s.n); if (nn > .97f && dot(me.out, s.out) < -.9f) return -1; if (dot(s.n, me.out) > .93f && dot(s.out, me.n) > .93f) r = 1; } }
        return r; };
    std::vector<uint8_t> ok(S.size(), 0); parallelFor(int((S.size() + 4095) / 4096), [&](int b) { for (size_t i = size_t(b) * 4096; i < std::min(S.size(), size_t(b + 1) * 4096); i++) { int g = 0; for (float t : {.12f, .5f, .88f}) { int r = convexAt(S[i].a + (S[i].b - S[i].a) * t, int(i)); if (r < 0) { g = -9; break; } g += r; } ok[i] = g >= 2; } });
    size_t n = 0; for (auto& f : F) for (int s = 0; s < 4; s++) if (f.side[s] >= 0 && ok[size_t(f.side[s])]) { n++; int a = s / 2; for (int j = 0; j < 4; j++) { float x = dot(m.v[f.v[j]].p, a ? f.B : f.T); ed[f.v[j]] |= uint64_t(code(s & 1 ? x - f.lo[a] : f.hi[a] - x)) << (16 * s); } }
    fprintf(stderr, "corners: %zu faces, %zu sides, %zu outside edges\n", F.size(), S.size(), n); double t1 = nowSeconds(); { bool of[256]; for (int k = 0; k < 256; k++) of[k] = k < M_COUNT && wanted(k); findLedges(w, D, DV, took, of, ed); } fprintf(stderr, "ledges %.2fs\n", nowSeconds() - t1); return ed;
}
