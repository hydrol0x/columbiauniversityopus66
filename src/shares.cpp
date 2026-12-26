// Which shares (matclass.h) each run of the still world and each placed thing has something of. The blocks of a cooked world say nothing about it, so it is counted while the meshes go by on their way to the graphics card
// (nearby.cpp): a triangle has the material of its last corner, as in gbuffer.vert. Only where gCan.shares is set.
#include "matclass.h"
#include "render.h"
#include <algorithm>
#include <cmath>
#include <unordered_map>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
bool groundMat(int m); bool softMat(int m);      // borders.cpp
static struct { std::vector<uint8_t> floor; /* of each run, 1: ground that something may creep over, 2: something that creeps */ bool stale = false; } gShare;
// The triangles of a square, run by run, or of one version of a thing, on their way into a slab: what they are made of
void Renderer::shareSquare(size_t a, size_t b, const std::vector<Vtx>& v, const std::vector<uint32_t>& i) {
    if (runShares.size() < chunks.size()) runShares.resize(chunks.size(), 0), gShare.floor.resize(chunks.size(), 0); size_t at = 0;
    for (size_t q = a; q < b && q < chunks.size(); q++) {
        const size_t end = std::min(i.size(), at + chunks[q].count); uint32_t bits = 0; uint8_t low = 0; int was = -1;
        for (size_t k = at; k + 2 < end; k += 3) { const int m = v[i[k + 2]].mat; if (m != was) bits |= shareOf(false, was = m); if (softMat(m)) low |= 2; else if (groundMat(m) && std::max({std::fabs(unpackN(v[i[k]].n).z), std::fabs(unpackN(v[i[k + 1]].n).z), std::fabs(unpackN(v[i[k + 2]].n).z)}) > .7f) low |= 1; }
        if (bits & ~runShares[q] || low & ~gShare.floor[q]) runShares[q] |= bits, gShare.floor[q] |= low, gShare.stale = true; at = end; }
}
void Renderer::shareThing(size_t k, const std::vector<Vtx>& v, const std::vector<uint32_t>& i) {
    if (kindP[k] & 3) return; if (thingShares.size() < pg.size()) thingShares.resize(pg.size(), 0); int was = -1; for (size_t j = 2; j < i.size(); j += 3) if (const int m = v[i[j]].mat; m != was) thingShares[k] |= shareOf(true, was = m); }
// Direct3D takes a value that is the same all over a triangle from its first corner, OpenGL from the last: to make up for that, ANGLE sends every triangle that has such a value through one more kind of program, a geometry shader.
// So the triangles are turned on their way in, the last corner to the front, and while they are drawn the first one counts (WEBGL_provoking_vertex; where a browser does not have it they stay as they are).
bool firstCorner(bool on) {
#ifdef __EMSCRIPTEN__
    static const int can = EM_ASM_INT({ Module.corner = GLctx.getExtension('WEBGL_provoking_vertex'); return Module.corner ? 1 : 0; }); if (can) EM_ASM({ Module.corner.provokingVertexWEBGL($0); }, on ? 0x8E4D : 0x8E4E); return can;
#else
    glProvokingVertex(on ? 0x8E4D : 0x8E4E); return true;
#endif
}
void turnTriangles(uint32_t* i, size_t n) { static const bool can = firstCorner(false); if (can) for (size_t k = 0; k + 2 < n; k += 3) { const uint32_t c = i[k + 2]; i[k + 2] = i[k + 1]; i[k + 1] = i[k]; i[k] = c; } }
void Renderer::settleShares() {      // ground beside grass or earth is drawn by their share too: a border lies within the runs on both sides of it
    if (!gShare.stale) return; gShare.stale = false; auto& F = gShare.floor; const float S = 16; std::unordered_map<uint64_t, std::vector<uint32_t>> at; auto cell = [&](float x) { return int(std::floor(x / S)); }; auto key = [](int i, int j) { return uint64_t(uint32_t(i)) << 32 | uint32_t(j); };
    for (uint32_t k = 0; k < F.size(); k++) if (F[k] & 2) { auto& c = chunks[k]; for (int j = cell(c.lo.y - .25f); j <= cell(c.hi.y + .25f); j++) for (int i = cell(c.lo.x - .25f); i <= cell(c.hi.x + .25f); i++) at[key(i, j)].push_back(k); }
    const uint32_t creep = 1u << kCreepShare; for (uint32_t k = 0; k < F.size(); k++) if ((F[k] & 1) && !(runShares[k] & creep)) { auto& c = chunks[k]; bool by = false; for (int j = cell(c.lo.y); j <= cell(c.hi.y) && !by; j++) for (int i = cell(c.lo.x); i <= cell(c.hi.x) && !by; i++) if (auto it = at.find(key(i, j)); it != at.end()) for (uint32_t q : it->second) { auto& o = chunks[q]; if (o.lo.x < c.hi.x + .25f && o.hi.x > c.lo.x - .25f && o.lo.y < c.hi.y + .25f && o.hi.y > c.lo.y - .25f && o.lo.z < c.hi.z + .25f && o.hi.z > c.lo.z - .25f) { by = true; break; } } if (by) runShares[k] |= creep; }
}
// The list of the picture, its things of kind 0 share by share: whoever has something of three of them stands in it three times
void Renderer::shareList(List& l) const {
    std::vector<Draw> o; o.reserve(l.draws.size() * 2); for (int g = 0; g < NTHING; g++) for (auto& d : l.draws) if (!(kindP[size_t(d.proto)] & 3) && size_t(d.proto) < thingShares.size() && thingShares[size_t(d.proto)] >> g & 1) { o.push_back(d); o.back().share = g; } for (auto& d : l.draws) if (kindP[size_t(d.proto)] & 3) o.push_back(d); l.draws.swap(o);
}
void Renderer::shareStill(const std::vector<int>& show, const Camera& cam) {
    firstCorner(true); for (int g = 0; g < NSTILL; g++) { Prog* p = nullptr; for (int q : show) { if (size_t(q) >= runShares.size() || !(runShares[size_t(q)] >> g & 1)) continue; if (!p) { p = &pShare[0][g]; glUseProgram(p->id); surface(*p, cam); glUniform1i(p->u("uFar"), 0); bound = true; } runs.add(chunks[size_t(q)]); } drawRuns(runs, squares.get()); }
    firstCorner(false); for (int q : show) stats[0] += int(chunks[size_t(q)].count / 3); bound = false;
}
// The three pictures of the surfaces out of the one target of these programs (Renderer::make)
void Renderer::unpackSurfaces(GLuint from, GLuint to, int w, int h) { glUseProgram(pUnpack.id); bind(0, GL_TEXTURE_2D, from, pUnpack, "uP"); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDepthMask(GL_FALSE); pass(pUnpack, to, w, h); glDepthMask(GL_TRUE); glEnable(GL_DEPTH_TEST); glEnable(GL_CULL_FACE); }
