// Which shares (matclass.h) each run of the still world and each placed thing has something of. The blocks of a cooked world say nothing about it, so it is counted while the meshes go by on their way to the graphics card:
// of each corner its material is remembered, a byte, and a triangle has that of its last corner, as in gbuffer.vert. Only where gCan.shares is set.
#include "matclass.h"
#include "render.h"
#include <algorithm>
#include <cmath>
#include <unordered_map>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
bool groundMat(int m); bool softMat(int m);      // borders.cpp
static struct { std::vector<uint8_t> mat[2]; /* still world, things: of each corner; 128: it may lie flat */ uint64_t have[2] = {0, 0}; struct Late { int s; uint64_t from; std::vector<uint32_t> i; }; std::vector<Late> late; std::vector<std::pair<uint32_t, uint32_t>> at[2]; /* first index and whose it is */ std::vector<uint8_t> floor; /* 1: ground that something may creep over, 2: something that creeps */ bool stale = false; } gShare;
static uint8_t cornerOf(const Vtx& v) { return uint8_t(v.mat | (std::fabs(unpackN(v.n).z) > .7f ? 128 : 0)); }
void Renderer::shareCorners(int s, uint64_t from, const Vtx* v, size_t n) {
    auto& M = gShare.mat[s]; if (M.size() < from + n) M.resize(from + n, 0); for (size_t k = 0; k < n; k++) M[from + k] = cornerOf(v[k]); gShare.have[s] += n; auto L = std::move(gShare.late); gShare.late.clear(); for (auto& l : L) shareTriangles(l.s, l.from, l.i.data(), l.i.size());
}
void Renderer::count(int s, size_t whose, const uint8_t* mat, const uint32_t* i, size_t n) {      // the corners of n / 3 triangles, by their place in mat
    if (s) { if (kindP[whose]) return; uint32_t bits = 0; int was = -1; for (size_t k = 2; k < n; k += 3) if (const int m = mat[i[k]] & 127; m != was) bits |= shareOf(true, was = m); if (thingShares.size() < pg.size()) thingShares.resize(pg.size(), 0); thingShares[whose] |= bits; return; }
    uint32_t bits = 0; uint8_t low = 0; int was = -1; for (size_t k = 2; k < n; k += 3) { const int m = mat[i[k]] & 127; if (m != was) bits |= shareOf(false, was = m); if (softMat(m)) low |= 2; else if (groundMat(m) && ((mat[i[k]] | mat[i[k - 1]] | mat[i[k - 2]]) & 128)) low |= 1; }
    if (runShares.size() < chunks.size()) runShares.resize(chunks.size(), 0), gShare.floor.resize(chunks.size(), 0); runShares[whose] |= bits; gShare.floor[whose] |= low; gShare.stale = true;
}
void Renderer::shareTriangles(int s, uint64_t from, const uint32_t* i, size_t n) {      // indices from the from-th on; what has no corners yet waits for them
    uint32_t most = 0; for (size_t k = 0; k < n; k++) most = std::max(most, i[k]); if (most >= gShare.mat[s].size() || gShare.have[s] <= most) { gShare.late.push_back({s, from, {i, i + n}}); return; }
    auto& A = gShare.at[s]; if (A.empty()) { if (s) for (size_t k = 0; k < nearby.lod.size() && k < pg.size() * 3; k++) { if (nearby.lod[k].b && nearby.lod[k].v != Near::NEVER) A.push_back({nearby.lod[k].a, uint32_t(k / 3)}); } else for (auto& c : nearby.cell) for (uint32_t q = c.a; q < c.b && q < chunks.size(); q++) A.push_back({chunks[q].first, q}); std::sort(A.begin(), A.end()); }
    auto it = std::upper_bound(A.begin(), A.end(), std::pair<uint32_t, uint32_t>{uint32_t(from), ~0u}); if (it != A.begin()) --it; for (; it != A.end() && it->first < from + n; ++it) {
        for (auto j = it; j != A.end() && j->first == it->first; ++j) { uint64_t a = std::max<uint64_t>(from, j->first), b = std::min<uint64_t>(from + n, uint64_t(j->first) + (s ? 0 : chunks[j->second].count)); if (s) { uint32_t c = 0; for (int l = 0; l < 3; l++) if (const auto& w = nearby.lod[size_t(j->second) * 3 + size_t(l)]; w.v != Near::NEVER && w.a == j->first) c = std::max(c, w.b); b = std::min<uint64_t>(from + n, uint64_t(j->first) + c); } if (b > a) count(s, j->second, gShare.mat[s].data(), i + (a - from), size_t(b - a)); } while (std::next(it) != A.end() && std::next(it)->first == it->first) ++it; }
}
// Pieces in full (nearby.cpp): a square's runs lie one behind the other from fine0 on, the versions of things where they say
void Renderer::sharePiece(int s, const Near::Piece& q, const std::vector<Vtx>& v, const std::vector<uint32_t>& i) {
    std::vector<uint8_t> m(v.size()); for (size_t k = 0; k < v.size(); k++) m[k] = cornerOf(v[k]); size_t at = 0; if (!s) { for (int k = q.fine0; k < q.fine1; k++) { const size_t n = chunks[size_t(k)].count; if (at + n > i.size()) break; count(0, size_t(k), m.data(), &i[at], n); at += n; } settleShares(); return; }
    for (int t = q.a; t < q.b; t++) { const auto& T = nearby.thing[size_t(t)]; if (size_t(T.first) + T.count <= i.size()) count(1, size_t(T.k), m.data(), &i[T.first], T.count); }
}
// Direct3D takes a value that is the same all over a triangle from its first corner, OpenGL from the last: to make up for that, ANGLE sends every triangle that has such a value through one more kind of program, a geometry shader.
// So the triangles are turned on their way in, the last corner to the front, and while they are drawn the first one counts (WEBGL_provoking_vertex; where a browser does not have it they stay as they are).
bool Renderer::firstCorner(bool on) {
#ifdef __EMSCRIPTEN__
    static const int can = EM_ASM_INT({ Module.corner = GLctx.getExtension('WEBGL_provoking_vertex'); return Module.corner ? 1 : 0; }); if (can) EM_ASM({ Module.corner.provokingVertexWEBGL($0); }, on ? 0x8E4D : 0x8E4E); return can;
#else
    glProvokingVertex(on ? 0x8E4D : 0x8E4E); return true;
#endif
}
void Renderer::turnTriangles(uint32_t* i, size_t n) { static const bool can = firstCorner(false); if (can) for (size_t k = 0; k + 2 < n; k += 3) { const uint32_t c = i[k + 2]; i[k + 2] = i[k + 1]; i[k + 1] = i[k]; i[k] = c; } }
void Renderer::settleShares() {      // ground beside grass or earth is drawn by their share too: a border lies within the runs on both sides of it
    if (!gShare.stale) return; gShare.stale = false; auto& F = gShare.floor; const float S = 16; std::unordered_map<uint64_t, std::vector<uint32_t>> at; auto cell = [&](float x) { return int(std::floor(x / S)); }; auto key = [](int i, int j) { return uint64_t(uint32_t(i)) << 32 | uint32_t(j); };
    for (uint32_t k = 0; k < F.size(); k++) if (F[k] & 2) { auto& c = chunks[k]; for (int j = cell(c.lo.y - .25f); j <= cell(c.hi.y + .25f); j++) for (int i = cell(c.lo.x - .25f); i <= cell(c.hi.x + .25f); i++) at[key(i, j)].push_back(k); }
    const uint32_t creep = 1u << kCreepShare; for (uint32_t k = 0; k < F.size(); k++) if ((F[k] & 1) && !(runShares[k] & creep)) { auto& c = chunks[k]; bool by = false; for (int j = cell(c.lo.y); j <= cell(c.hi.y) && !by; j++) for (int i = cell(c.lo.x); i <= cell(c.hi.x) && !by; i++) if (auto it = at.find(key(i, j)); it != at.end()) for (uint32_t q : it->second) { auto& o = chunks[q]; if (o.lo.x < c.hi.x + .25f && o.hi.x > c.lo.x - .25f && o.lo.y < c.hi.y + .25f && o.hi.y > c.lo.y - .25f && o.lo.z < c.hi.z + .25f && o.hi.z > c.lo.z - .25f) { by = true; break; } } if (by) runShares[k] |= creep; }
}
// The list of the picture, its things of kind 0 share by share: whoever has something of three of them stands in it three times
void Renderer::shareList(List& l) const {
    std::vector<Draw> o; o.reserve(l.draws.size() * 2); for (int g = 0; g < NTHING; g++) for (auto& d : l.draws) if (!kindP[size_t(d.proto)] && size_t(d.proto) < thingShares.size() && thingShares[size_t(d.proto)] >> g & 1) { o.push_back(d); o.back().share = g; } for (auto& d : l.draws) if (kindP[size_t(d.proto)]) o.push_back(d); l.draws.swap(o);
}
void Renderer::shareStill(const std::vector<int>& show, const Camera& cam) {
    firstCorner(true); for (int g = 0; g < NSTILL; g++) { Prog* p = nullptr; for (int q : show) { if (size_t(q) >= runShares.size() || !(runShares[size_t(q)] >> g & 1)) continue; if (!p) { p = &pShare[0][g]; glUseProgram(p->id); surface(*p, cam); bound = true; } runs.add(chunks[size_t(q)]); } drawRuns(runs); }
    firstCorner(false); for (int q : show) stats[0] += int(chunks[size_t(q)].count / 3); bound = false;
}
// The three pictures of the surfaces out of the one target of these programs (Renderer::make)
void Renderer::unpackSurfaces(GLuint from, GLuint to, int w, int h) { glUseProgram(pUnpack.id); bind(0, GL_TEXTURE_2D, from, pUnpack, "uP"); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDepthMask(GL_FALSE); pass(pUnpack, to, w, h); glDepthMask(GL_TRUE); glEnable(GL_DEPTH_TEST); glEnable(GL_CULL_FACE); }
