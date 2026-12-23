def rep(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:110]); return s.replace(a,b)
p='src/render.h'; s=open(p).read()
s=rep(s,'std::vector<GLsizei> runN; std::vector<const void*> runO; void addRun(const Chunk& c) { const size_t o = size_t(c.first) * 4; if (!runN.empty() && size_t(runO.back()) + size_t(runN.back()) * 4 == o) runN.back() += GLsizei(c.count); else { runO.push_back((const void*)o); runN.push_back(GLsizei(c.count)); } } void drawRuns();',
 '''struct Runs { std::vector<GLsizei> n; std::vector<const void*> at; void clear() { n.clear(); at.clear(); } void add(const Chunk& c) { const size_t o = size_t(c.first) * 4; if (!n.empty() && size_t(at.back()) + size_t(n.back()) * 4 == o) n.back() += GLsizei(c.count); else { at.push_back((const void*)o); n.push_back(GLsizei(c.count)); } } } runs; void drawRuns(Runs& r);''')
s=rep(s,'    struct Draw { int proto, lod; uint32_t first, count; }; std::vector<Inst> stream; std::vector<Draw> draws; std::vector<vec4> sunPlanes;',
 '''    // What a pass draws of the placed things. The lists of all passes of a frame are made together, on all threads, and their copies go to the graphics card in one piece (lists.cpp).
    struct Pick { uint32_t proto; int lod; const Range* r; }; struct Draw { int proto, lod; uint32_t first, count; };
    struct List { std::vector<Pick> pick; std::vector<Draw> draws; Runs runs; uint32_t n = 0; } seenList, picList; std::vector<Inst> stream; std::vector<uint8_t> kindP /* of each prototype: 0 kit part, 1 tree, 2 foliage, 3 vehicle */;
    struct Cast { int map; mat4 part; int vx, vy, x, y, w, h; List list; }; std::vector<Cast> casts; size_t nCast = 0; struct Wide { std::vector<Pick> pick; std::vector<int> chunk; } wide[4];      // the pieces of the shadow maps that are drawn in this frame; for each map what its whole square holds
    void choose(std::vector<Pick>& out, const vec4 pl[6], vec3 eye, float bias, bool shadow, float maxD) const; void arrange(List& l, const std::vector<Pick>& from, const vec4* pl) const; void send(List** l, size_t n); void makeLists(const Camera& cam, const vec4 pl[6]);''')
s=rep(s,'void select(const vec4 planes[6], vec3 eye, float lodBias, bool shadow, float maxDist); void drawInst(Prog* kinds, const std::function<void(Prog&)>& ready);','void drawInst(List& l, Prog* kinds, const std::function<void(Prog&)>& ready);')
s=rep(s,'void shadows(const Camera& c); void castStatic(const vec4 planes[6], float texel);','void placeShadows(const Camera& c); void shadows();')
open(p,'w').write(s)

p='src/render.cpp'; s=open(p).read()
i=s.index('static void frustum(const mat4& m, vec4 p[6])'); j=s.index('void Renderer::drawRuns() {'); s=s[:i]+s[j:]
i=s.index('void Renderer::drawRuns() {'); j=s.index('// Four maps, each a square of whole texels'); block=s[i:j]; s=s[:i]+s[j:]
# shadows
i=s.index('void Renderer::shadows(const Camera& cam) {'); j=s.index('// PASSTIME=1:'); sh=s[i:j]
sh=rep(sh,'void Renderer::shadows(const Camera& cam) {','void Renderer::placeShadows(const Camera& cam) {      // where the maps lie in this frame and which parts of them are drawn')
sh=rep(sh,'glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(1.5f, 2.f); auto down','nCast = 0; auto down')
sh=rep(sh,' auto& s = sm[c]; glBindFramebuffer(GL_FRAMEBUFFER, shadowFbo[c]);',' auto& s = sm[c];')
a=sh.index('        auto draw = [&](const mat4& part)'); b=sh.index('        const long X = std::max(ox, s.ox)')
sh=sh[:a]+'''        auto draw = [&](const mat4& part, int vx, int vy, int x, int y, int w, int h) { if (casts.size() == nCast) casts.emplace_back(); auto& k = casts[nCast++]; k.map = c; k.part = part; k.vx = vx; k.vy = vy; k.x = x; k.y = y; k.w = w; k.h = h; };
'''+sh[b:]
sh=rep(sh,'glViewport(0, 0, N, N); glClear(GL_DEPTH_BUFFER_BIT); draw(F.shadow[c]); }','draw(F.shadow[c], 0, 0, 0, 0, N, N); }')
sh=rep(sh,'glViewport(int(ox - bx), int(oy - by), N, N); glScissor(int(a0 - bx), int(b0 - by), int(a1 - a0), int(b1 - b0)); glClear(GL_DEPTH_BUFFER_BIT);\n                    draw(ortho((a0 - 1) * tx, (a1 + 1) * tx, (b0 - 1) * tx, (b1 + 1) * tx, -q.z - range * .6f, -q.z + range * .4f) * v); } };',
 '\n                    draw(ortho((a0 - 1) * tx, (a1 + 1) * tx, (b0 - 1) * tx, (b1 + 1) * tx, -q.z - range * .6f, -q.z + range * .4f) * v, int(ox - bx), int(oy - by), int(a0 - bx), int(b0 - by), int(a1 - a0), int(b1 - b0)); } };')
sh=sh.replace('std::min(y1, by + N); \n','std::min(y1, by + N);\n')
sh=rep(sh,'glEnable(GL_SCISSOR_TEST); fill(','fill('); sh=rep(sh,'            glDisable(GL_SCISSOR_TEST);\n','')
sh=rep(sh,'''    }
    glDisable(GL_POLYGON_OFFSET_FILL); glEnable(GL_CULL_FACE);
}''','''    }
}
void Renderer::shadows() {
    if (!nCast) return; const int N = shadowSize; glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(1.5f, 2.f); glEnable(GL_SCISSOR_TEST);
    for (size_t k = 0; k < nCast; k++) {
        auto& t = casts[k]; const float* m = F.shadow[t.map].m; if (!k || casts[k - 1].map != t.map) glBindFramebuffer(GL_FRAMEBUFFER, shadowFbo[t.map]); glViewport(t.vx, t.vy, N, N); glScissor(t.x, t.y, t.w, t.h); glClear(GL_DEPTH_BUFFER_BIT);
        if (!t.list.runs.n.empty()) { glUseProgram(pShS.id); glUniformMatrix4fv(pShS.u("uLVP"), 1, 0, m); glDisable(GL_CULL_FACE); glBindVertexArray(vaoS); drawRuns(t.list.runs); }
        drawInst(t.list, pShI, [&](Prog& p) { glUniformMatrix4fv(p.u("uLVP"), 1, 0, m); if (&p == &pShI[2]) bind(0, GL_TEXTURE_2D_ARRAY, texLeaf, p, "uLeaf"); });
    }
    glDisable(GL_SCISSOR_TEST); glDisable(GL_POLYGON_OFFSET_FILL); glEnable(GL_CULL_FACE);
}''')
s=s[:i]+sh+s[j:]
s=rep(s,'else if (accum <= 0) { shadows(cam); memcpy','else if (accum <= 0) { placeShadows(cam); memcpy')
s=rep(s,'glCullFace(GL_BACK); if (P.sun.x > 0) {','glCullFace(GL_BACK); nCast = 0; if (P.sun.x > 0) {')
s=rep(s,'    pictures();\n','    vec4 pl[6]; frustum(cur, pl); makeLists(cam, pl); shadows(); pictures();\n')
s=rep(s,' vec4 pl[6]; frustum(cur, pl);\n    const double tc','\n    const double tc')
s=rep(s,'if (occOn) occ.look(cam.p); for (size_t q = 0; q < cells.size()','for (size_t q = 0; q < cells.size()')
s=rep(s,'{ drawRuns(); now = k;','{ drawRuns(runs); now = k;'); s=rep(s,'addRun(c); stats[0] += int(c.count / 3); } drawRuns();','runs.add(c); stats[0] += int(c.count / 3); } drawRuns(runs);')
s=rep(s,'{ select(pl, cam.p, cam.fov / 62.f, false, 1e9f); drawInst(pInst[idPass],','{ drawInst(seenList, pInst[idPass],')
open(p,'w').write(s)

p='src/pictures.cpp'; s=open(p).read()
s=rep(s,'select(pl, c.p, c.fov / 62.f, false, 700.f); crowns = true; drawInst(pInst[0],','picList.pick.clear(); choose(picList.pick, pl, c.p, c.fov / 62.f, false, 700.f); crowns = true; arrange(picList, picList.pick, nullptr); List* one[1] = {&picList}; send(one, 1); drawInst(picList, pInst[0],')
s=s.replace('drawRuns()','drawRuns(runs)').replace('addRun(','runs.add(')
open(p,'w').write(s)

open('src/lists.h','w').write('''#pragma once
#include "core.h"
// boxes against planes and points
inline void frustum(const mat4& m, vec4 p[6]) { for (int k = 0; k < 6; k++) { int r = k / 2; float s = k & 1 ? -1.f : 1.f; p[k] = {m.at(3, 0) + s * m.at(r, 0), m.at(3, 1) + s * m.at(r, 1), m.at(3, 2) + s * m.at(r, 2), m.at(3, 3) + s * m.at(r, 3)}; } }
inline bool seen(const vec4 p[6], vec3 lo, vec3 hi, int skip = -1) { for (int k = 0; k < 6; k++) { if (k == skip) continue; float d = p[k].x * (p[k].x > 0 ? hi.x : lo.x) + p[k].y * (p[k].y > 0 ? hi.y : lo.y) + p[k].z * (p[k].z > 0 ? hi.z : lo.z) + p[k].w; if (d < 0) return false; } return true; }
inline float boxDist(vec3 e, vec3 lo, vec3 hi) { vec3 d{std::max(0.f, std::max(lo.x - e.x, e.x - hi.x)), std::max(0.f, std::max(lo.y - e.y, e.y - hi.y)), std::max(0.f, std::max(lo.z - e.z, e.z - hi.z))}; return length(d); }
''')
open('src/lists.cpp','w').write('''// Which pieces of the world a frame draws: the lists of all its passes (the picture and every part of the shadow maps) are made together before anything is drawn, shared out among the threads.
#include "render.h"
#include "lists.h"
#include "meter.h"
#include <algorithm>
#include <cstring>
#include <string>
void Renderer::drawRuns(Runs& r) {      // pieces of static geometry
    long n = 0; for (GLsizei c : r.n) n += c / 3; gMeter.draws += long(r.n.size()); gMeter.tris += n;
#ifdef __EMSCRIPTEN__
    for (size_t k = 0; k < r.n.size(); k++) glDrawElements(GL_TRIANGLES, r.n[k], GL_UNSIGNED_INT, r.at[k]);
#else
    if (!r.n.empty()) glMultiDrawElements(GL_TRIANGLES, r.n.data(), GL_UNSIGNED_INT, r.at.data(), GLsizei(r.n.size()));
#endif
    r.clear();
}
// The groups of copies that lie between the planes (the fifth, towards the light, does not count for shadows), each with the version for its distance.
void Renderer::choose(std::vector<Pick>& out, const vec4 pl[6], vec3 eye, float bias, bool sh, float maxD) const {
    static const bool noTrees = getenv("NOTREES") != nullptr;      // for measuring what stands behind the crowns
    const int skip = sh ? 4 : -1; for (size_t k = 0; k < pg.size(); k++) {
        auto& G = pg[k]; auto& P = world->protos[k]; if ((sh && !P.shadow) || !live[k] || ((noTrees || !crowns) && (P.foliage || P.tree)) || (P.day && !showDay()) || (P.fair && showDay()) || (P.eve && !festoon())) continue; if (boxDist(eye, G.lo, G.hi) * bias > std::min(maxD, P.dist[P.nlod - 1] * instRange) || !seen(pl, G.lo, G.hi, skip)) continue;
        for (auto& r : G.r) { if (!r.on) continue; float d = boxDist(eye, r.lo, r.hi) * bias; if (d > maxD) continue; int l = sh ? P.shadowLod : 0; while (l < P.nlod && d > P.dist[l] * instRange) l++; if (l >= P.nlod) continue; while (l < P.nlod - 1 && d * lodPx > P.dist[l] * instRange) l++; if (!G.count[l] || !seen(pl, r.lo, r.hi, skip) || (!sh && occOn && occ.hidden(r.lo, r.hi))) continue; out.push_back({uint32_t(k), l, &r}); }
    }
}
// Those of them that one part shows (pl: its planes), ordered for drawing: by kind of thing, thing and version.
void Renderer::arrange(List& l, const std::vector<Pick>& from, const vec4* pl) const {
    if (pl) { l.pick.clear(); for (auto& p : from) if (seen(pl, p.r->lo, p.r->hi, 4)) l.pick.push_back(p); }
    static const int turn[4] = {0, 3, 1, 2}; auto key = [&](const Pick& p) { return uint64_t(turn[kindP[p.proto]]) << 40 | uint64_t(p.proto) << 8 | uint64_t(p.lod); }; std::stable_sort(l.pick.begin(), l.pick.end(), [&](const Pick& a, const Pick& b) { return key(a) < key(b); });
    l.draws.clear(); l.n = 0; for (auto& p : l.pick) { if (l.draws.empty() || l.draws.back().proto != int(p.proto) || l.draws.back().lod != p.lod) l.draws.push_back({int(p.proto), p.lod, l.n, 0}); l.draws.back().count += p.r->on; l.n += p.r->on; }
}
void Renderer::send(List** l, size_t n) {      // the copies of all lists, one behind the other
    uint32_t at = 0; for (size_t k = 0; k < n; k++) { for (auto& d : l[k]->draws) d.first += at; at += l[k]->n; } if (!at) return; if (stream.size() < at) stream.resize(at + at / 4);
    parallelFor(int(n), [&](int k) { auto& L = *l[k]; if (L.draws.empty()) return; Inst* to = &stream[L.draws[0].first]; for (auto& p : L.pick) { memcpy(to, &world->inst[p.proto][p.r->first], p.r->on * sizeof(Inst)); to += p.r->on; } });
    glBindBuffer(GL_ARRAY_BUFFER, dyn); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(at) * 40, stream.data(), GL_STREAM_DRAW);
}
void Renderer::makeLists(const Camera& cam, const vec4 pl[6]) {
    const double t0 = gMeter.on ? nowSeconds() : 0; if (occOn) occ.look(cam.p); const bool things = !(gMeter.skip & SKIP_INST);
    parallelFor(5, [&](int c) {      // the picture, and what the square of each map holds
        if (c == 4) { seenList.pick.clear(); seenList.draws.clear(); seenList.n = 0; if (things) { choose(seenList.pick, pl, cam.p, cam.fov / 62.f, false, 1e9f); arrange(seenList, seenList.pick, nullptr); } return; }
        bool any = false; for (size_t k = 0; k < nCast; k++) any |= casts[k].map == c; if (!any) return; auto& W = wide[c]; W.pick.clear(); W.chunk.clear(); vec4 q[6]; frustum(F.shadow[c], q);
        for (auto& o : cells) if (seen(q, o.lo, o.hi, 4)) for (int i = o.first; i < o.last; i++) if (seen(q, chunks[size_t(i)].lo, chunks[size_t(i)].hi, 4)) W.chunk.push_back(i);
        choose(W.pick, q, cam.p, c == 0 ? 1.f : c == 1 ? 1.4f : 2.f, true, 400.f); });
    parallelFor(int(nCast), [&](int k) { auto& t = casts[size_t(k)]; vec4 q[6]; frustum(t.part, q); auto& W = wide[t.map]; t.list.runs.clear(); for (int i : W.chunk) if (seen(q, chunks[size_t(i)].lo, chunks[size_t(i)].hi, 4)) t.list.runs.add(chunks[size_t(i)]); arrange(t.list, W.pick, q); });
    std::vector<List*> all; for (size_t k = 0; k < nCast; k++) all.push_back(&casts[k].list); all.push_back(&seenList); send(all.data(), all.size());
    if (gMeter.on) gMeter.cull += nowSeconds() - t0;
}
''')
# drawInst from the old block
a=block.index('void Renderer::drawInst('); b=block.index('void Renderer::castStatic('); d=block[a:b]
d=rep(d,'void Renderer::drawInst(Prog* kinds, const std::function<void(Prog&)>& ready) {      // kinds: a program for each kind of thing','void Renderer::drawInst(List& list, Prog* kinds, const std::function<void(Prog&)>& ready) {      // kinds: a program for each kind of thing')
k0=d.index('    auto kindOf = '); k1=d.index('    static bool dbg')
d=d[:k0]+'    auto& draws = list.draws; int now = -1;\n'+d[k1:]
d=rep(d,'glBindBuffer(GL_ARRAY_BUFFER, dyn); glBufferData(GL_ARRAY_BUFFER, stream.size() * 40, stream.data(), GL_STREAM_DRAW);','glBindBuffer(GL_ARRAY_BUFFER, dyn);')
d=rep(d,'const int kind = kindOf(d);','const int kind = kindP[size_t(d.proto)];')
open('src/lists.cpp','a').write(d)
