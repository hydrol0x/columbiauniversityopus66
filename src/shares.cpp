// Which shares (matclass.h) each run of the still world and each placed thing has something of. The blocks of a cooked world say nothing about it, so it is counted while the meshes go by on their way to the graphics card
// (nearby.cpp): a triangle has the material of its last corner, as in gbuffer.vert. Only where gCan.shares is set.
#include "matclass.h"
#include "render.h"
#include "slabs.h"
#include <algorithm>
#include <cmath>
#include <functional>
#include <unordered_map>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
bool groundMat(int m); bool softMat(int m);      // borders.cpp
static struct { std::vector<uint8_t> floor; /* of each run, 1: ground that something may creep over, 2: something that creeps */ bool stale = false; } gShare;
// The triangles of a square, run by run, on their way into a slab: what they are made of. They are sorted by the program that draws them (Renderer::parts), so that each program gets its own alone and not the whole run once more. Within a program
// they keep their order, for of two in one plane the later one shows. Where two runs meet lies what both have of one program, so that it is one drawing. LIE: some of these lie so flat that grass or earth may creep over them.
enum { LIE = 32 };
static int ownerOf(uint32_t bit) { int g = 0; while (g < NSTILL - 1 && !(bit >> g & 1)) g++; return g; }
void Renderer::shareSquare(size_t a, size_t b, const std::vector<Vtx>& v, std::vector<uint32_t>& i) {
    if (runShares.size() < chunks.size()) runShares.resize(chunks.size(), 0), gShare.floor.resize(chunks.size(), 0); if (partRoom.size() < chunks.size()) partRoom.resize(chunks.size(), 0); size_t at = 0; int link = -1; static std::vector<uint8_t> own; static std::vector<uint32_t> o; own.resize(i.size() / 3); o = i;
    for (size_t q = a; q < b && q < chunks.size(); q++) {
        auto& c = chunks[q]; const size_t end = std::min(i.size(), at + c.count); uint32_t bits = 0, next = 0, lies = 0; uint8_t low = 0; int was = -1, g = 0; size_t many[NSTILL] = {}, to[NSTILL];
        for (size_t k = at; k + 2 < end; k += 3) { const int m = v[i[k + 2]].mat; if (m != was) { const uint32_t s = shareOf(false, was = m); bits |= s; g = ownerOf(s); } own[k / 3] = uint8_t(g); many[g]++; const float up = std::max({std::fabs(unpackN(v[i[k]].n).z), std::fabs(unpackN(v[i[k + 1]].n).z), std::fabs(unpackN(v[i[k + 2]].n).z)}); if (up > .5f) lies |= 1u << g; if (softMat(m)) low |= 2; else if (groundMat(m) && up > .7f) low |= 1; }
        if (bits & ~runShares[q] || low & ~gShare.floor[q]) runShares[q] |= bits, gShare.floor[q] |= low, gShare.stale = true;
        if (q + 1 < b && q + 1 < chunks.size()) for (size_t k = end, e = std::min(i.size(), end + chunks[q + 1].count); k + 2 < e; k += 3) next |= shareOf(false, v[i[k + 2]].mat);
        int first = link >= 0 && many[link] ? link : -1, last = -1, kinds = 0; for (int k = 0; k < NSTILL; k++) { kinds += many[k] > 0; if (k != first && many[k] && next >> k & 1 && (last < 0 || many[k] < many[last])) last = k; } if (last < 0 && kinds == 1) last = first; link = last;
        if (partRoom[q] < kinds) { c.part = uint32_t(parts.size()); partRoom[q] = uint8_t(kinds); parts.resize(parts.size() + size_t(kinds)); } c.parts = 0; size_t n = at; auto lay = [&](int k) { to[k] = n; if (many[k]) parts[c.part + c.parts++] = {uint32_t(n), uint32_t(many[k] * 3), uint32_t(k) | (lies >> k & 1 ? uint32_t(LIE) : 0)}, n += many[k] * 3; };
        if (first >= 0) lay(first); for (int k = 0; k < NSTILL; k++) if (k != first && k != last) lay(k); if (last >= 0 && last != first) lay(last);
        for (size_t k = at; k + 2 < end; k += 3) { size_t& t = to[own[k / 3]]; for (size_t j = 0; j < 3; j++) o[t++] = i[k + j]; } at = end; }
    i.swap(o);
}
// The same for a piece of a far square, `n` of them from `first` on; told are the stretches of each program. Nothing creeps there.
void sharePiece(std::vector<uint32_t>& i, uint32_t first, uint32_t n, const std::function<int(uint32_t)>& mat, const std::function<void(uint32_t at, uint32_t n, int g)>& tell) {
    static std::vector<uint32_t> own[NSTILL]; for (auto& l : own) l.clear(); int was = -1, g = 0; const uint32_t end = std::min(first + n, uint32_t(i.size())); for (uint32_t k = first; k + 2 < end; k += 3) { if (const int m = mat(i[k + 2]); m != was) g = ownerOf(shareOf(false, was = m)); own[g].insert(own[g].end(), {i[k], i[k + 1], i[k + 2]}); }
    uint32_t at = first; for (g = 0; g < NSTILL; g++) if (!own[g].empty()) { std::copy(own[g].begin(), own[g].end(), i.begin() + std::ptrdiff_t(at)); tell(at, uint32_t(own[g].size()), g); at += uint32_t(own[g].size()); } }
void Renderer::shareThing(size_t k, const std::vector<Vtx>& v, const std::vector<uint32_t>& i) {
    if (kindP[k] & 3) return; if (thingShares.size() < pg.size()) thingShares.resize(pg.size(), 0); int was = -1; for (size_t j = 2; j < i.size(); j += 3) if (const int m = v[i[j]].mat; m != was) thingShares[k] |= shareOf(true, was = m); }
// Direct3D takes a value that is the same all over a triangle from its first corner, OpenGL from the last: to make up for that, ANGLE sends every triangle that has such a value through one more kind of program, a geometry shader.
// So the triangles are turned on their way in, the last corner to the front, and while they are drawn the first one counts (WEBGL_provoking_vertex; where a browser does not have it they stay as they are).
// Metal knows only the first as well, and there ANGLE writes a new list of corners for every single draw with such a value, by a small program of its own, for which the picture's targets are written out and read in again: on a Mac of 2024 that was 4 ms of 28.
// So a Mac goes the same way (gCan.first), and since changing over costs a call each time the first corner is the rule there.
static int gLasts = 0; LastCorner::LastCorner() { if (!gLasts++ && gCan.first) firstCorner(false); } LastCorner::~LastCorner() { if (!--gLasts && gCan.first) firstCorner(true); }
bool firstCorner(bool on) {
    if (gCan.first) on |= !gLasts; static int is = -1; if (gCan.first && is == int(on)) return true; is = on;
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
// Each program with its own triangles. Between two of its stretches in the same run, or in two that follow each other, it draws up to OWNGAP corners that are not its own as well, as long as all of it is shown: gbuffer.frag throws them away before
// anything is worked out for them, and one more drawing costs more. The program of what creeps gets the ground beside it too, up to 90 m, as far as borders are more than plain lines (UPTO in gbuffer.frag).
void Renderer::shareStill(const std::vector<int>& show, const std::function<float(const Chunk&)>& away, const Camera& cam) {
    const float nearer = std::min(1.f, 1.664f * std::tan(cam.fov * PI / 360)) /* frame.glsl: NEARER */; static Runs own[NSTILL]; int was[NSTILL], before = -2, line = 0 /* the first of the runs that lie in one piece up to here */; std::fill(was, was + NSTILL, -1); auto give = [&](uint32_t g, const Part& p, int q) { own[g].add(p, was[g] >= line ? OWNGAP : 0); was[g] = q; };
    for (int n = 0; n < int(show.size()); n++) {
        const int q = show[size_t(n)]; if (size_t(q) >= runShares.size()) continue; auto& c = chunks[size_t(q)]; stats[0] += int(c.count / 3); if (q != before + 1 || chunks[size_t(before)].first + chunks[size_t(before)].count != c.first) line = n; before = q;
        const bool creeps = runShares[size_t(q)] >> kCreepShare & 1 && away(c) * nearer < 90.5f; for (uint32_t k = c.part; k < c.part + c.parts; k++) { const uint32_t g = parts[k].cls & 31; give(g, parts[k], n); if (creeps && g != uint32_t(kCreepShare) && parts[k].cls & LIE) give(uint32_t(kCreepShare), parts[k], n); } }
    firstCorner(true); for (int g = 0; g < NSTILL; g++) { if (own[g].n.empty()) continue; Prog& p = pShare[0][g]; glUseProgram(p.id); surface(p, cam); glUniform1i(p.u("uFar"), 0); bound = true; drawRuns(own[g], squares.get()); }
    firstCorner(false); bound = false;
}
// The three pictures of the surfaces out of the one target of these programs (Renderer::make)
void Renderer::unpackSurfaces(GLuint from, GLuint to, int w, int h) { glUseProgram(pUnpack.id); bind(0, GL_TEXTURE_2D, from, pUnpack, "uP"); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDepthMask(GL_FALSE); pass(pUnpack, to, w, h); glDepthMask(GL_TRUE); glEnable(GL_DEPTH_TEST); glEnable(GL_CULL_FACE); }
