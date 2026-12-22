import re
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae980815f71cc2e63/'
g=open(W+'src/gate.cpp').read()
a=g.index('// Granite edgings of College Walk, laid in stones'); b=g.index('// brass handrails on Low',a)
blk=g[a:b]; g=g[:a]+g[b:]; open(W+'src/gate.cpp','w').write(g)
i=blk.index('void walkKerbs'); walkk=blk[i:]
out='''// Edgings, brick borders, drains and beds of the walks south of Low: College Walk, the walks east and west of South Lawn, the south-east quadrangle.
// Places and sizes from the film of 27 December 2021 (cameras solved again on the lidar ground), the 2018 aerials and the 2017 lidar.
#include "campus.h"
#include <functional>
namespace {
using Height = std::function<float(vec2)>;
// Granite edging laid in stones of `len` metres with their own tones. P: the edge on the side of the walk, the stone lying to its left; h: height above the paving there,
// 0 for a band level with it. The paving's height is read just outside the edge.
void stones(World& w, const std::vector<vec2>& P, float t, const Height& hf, float len, Tint c, bool ends = false) {
    auto& m = w.st; m.frame({0, 0, 0}); const Tint keep = m.tint; std::vector<float> S{0}; for (size_t k = 1; k < P.size(); k++) S.push_back(S.back() + length(P[k] - P[k - 1])); const float L = S.back(); if (L < .05f) return;
    auto at = [&](float s, vec2& n) { size_t k = 1; while (k + 1 < P.size() && s > S[k]) k++; vec2 d = normalize(P[k] - P[k - 1]); n = {-d.y, d.x}; return P[k - 1] + d * clampf(s - S[k - 1], 0, S[k] - S[k - 1]); };
    int n = std::max(1, int(L / len + .5f)); Rng g(uint32_t(std::fabs(P[0].x * 91 + P[0].y * 17)) + 7); const float e = .004f, lip = .012f;
    for (int i = 0; i < n; i++) {
        float s0 = L * i / n + e, s1 = L * (i + 1) / n - e, v = .90f + .16f * g.f(); m.tint = {uint8_t(clampf(c.r * v, 0, 255)), uint8_t(clampf(c.g * v * (.985f + .03f * g.f()), 0, 255)), uint8_t(clampf(c.b * v * (.97f + .05f * g.f()), 0, 255))};
        std::vector<float> cut{s0}; for (float s : S) if (s > s0 + .02f && s < s1 - .02f) cut.push_back(s); cut.push_back(s1); size_t v0 = m.v.size();
        for (size_t k = 0; k + 1 < cut.size(); k++) {
            vec2 na, nb, nm, p = at(cut[k], na), q = at(cut[k + 1], nb); at((cut[k] + cut[k + 1]) / 2, nm); na = nb = nm; float zp = w.groundZ(p.x - na.x * .05f, p.y - na.y * .05f), zq = w.groundZ(q.x - nb.x * .05f, q.y - nb.y * .05f), hp = std::max(hf(p), .007f), hq = std::max(hf(q), .007f); const bool up = std::max(hp, hq) > .02f; const float l = up ? lip : 0;
            auto V = [&](vec2 o, vec2 nn, float f, float z) { return vec3{o.x + nn.x * f, o.y + nn.y * f, z}; };
            if (up) { m.quad(V(p, na, 0, zp - .2f), V(q, nb, 0, zq - .2f), V(q, nb, 0, zq + hq - l), V(p, na, 0, zp + hp - l), M_GRANITE); m.quad(V(p, na, 0, zp + hp - l), V(q, nb, 0, zq + hq - l), V(q, nb, l, zq + hq), V(p, na, l, zp + hp), M_GRANITE); m.quad(V(q, nb, t, zq - .2f), V(p, na, t, zp - .2f), V(p, na, t, zp + hp), V(q, nb, t, zq + hq), M_GRANITE); }
            m.quad(V(p, na, l, zp + hp), V(q, nb, l, zq + hq), V(q, nb, t, zq + hq), V(p, na, t, zp + hp), M_GRANITE);
            if (ends && up && k == 0 && i == 0) m.quad(V(p, na, t, zp - .2f), V(p, na, 0, zp - .2f), V(p, na, 0, zp + hp - l), V(p, na, t, zp + hp), M_GRANITE);
            if (ends && up && i == n - 1 && k + 2 == cut.size()) m.quad(V(q, nb, 0, zq - .2f), V(q, nb, t, zq - .2f), V(q, nb, t, zq + hq), V(q, nb, 0, zq + hq - l), M_GRANITE);
        }
        for (size_t k = v0; k < m.v.size(); k++) m.v[k].ex[1] = 255;      // the model draws its joints itself
    }
    m.tint = keep;
}
void stones(World& w, const std::vector<vec2>& P, float t, float h, float len, Tint c, bool ends = false) { stones(w, P, t, [h](vec2) { return h; }, len, c, ends); }
// Brick border along a kerb, lying to the left of a-b: a course of bricks set across it (soldiers), then one laid along it, before the herringbone begins (tour 1696, 1720, 1848).
// along > 0: that many courses laid along the kerb and nothing else, as on the walks of the quadrangle (tour 1520).
void courses(World& w, vec2 a, vec2 b, int along = 0) {
    auto& m = w.st; m.frame({0, 0, 0}); const vec2 d = normalize(b - a), n{-d.y, d.x}; const float L = length(b - a), B = .203f, T = .0695f; const int seg = std::max(1, int(L / 1.6f + .5f));
    auto strip = [&](float o0, float o1, bool across, float shift) { for (int i = 0; i < seg; i++) { const float s0 = L * i / seg, s1 = L * (i + 1) / seg; uint32_t id[4]; int k = 0; for (vec2 q : {vec2{s0, o1}, vec2{s0, o0}, vec2{s1, o0}, vec2{s1, o1}}) { const vec2 p = a + d * q.x + n * q.y; const float u = (q.y - o0) / (o1 - o0); id[k] = m.vert({p.x, p.y, w.groundZ(p.x, p.y) + .004f}, {0, 0, 1}, across ? u * B : q.x + shift, across ? q.x : u * T, M_DECKBRICK); m.v[id[k]].ex[1] = 128; k++; }
        m.i.insert(m.i.end(), {id[1], id[2], id[3], id[1], id[3], id[0]}); } };
    if (along) for (int k = 0; k < along; k++) strip(k * T, (k + 1) * T, false, .1f * float(k % 2) + .03f * k); else { strip(0, B, true, 0); strip(B, B + T, false, 0); }
}
// flat stone or iron plate let into the brick
void slab(World& w, float x0, float y0, float x1, float y1, Mat m, Tint t, float up = .008f) { auto& b = w.st; b.frame({0, 0, 0}); const Tint k = b.tint; b.tint = t; auto Z = [&](float x, float y) { return vec3{x, y, w.groundZ(x, y) + up}; }; size_t v0 = b.v.size(); b.quad(Z(x0, y0), Z(x1, y0), Z(x1, y1), Z(x0, y1), m); if (m == M_GRANITE) for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[1] = 255; b.tint = k; }
'''
walkk=walkk.replace('void walkKerbs(World& w) {','// College Walk (tour 78, 102, 120 and 1290): a raised kerb round the four planted beds, bands level with the paving round the four lawns below Low Plaza and across\n// both mouths of each cross walk.\nvoid collegeWalk(World& w) {')
out+=walkk
open(W+'src/area_walks.cpp','w').write(out)
g=open(W+'src/gate.cpp').read(); print([l[:200] for l in g.splitlines() if 'walkKerbs' in l])
