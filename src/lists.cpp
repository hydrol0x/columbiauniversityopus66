// Which pieces of the world a frame draws: the lists of all its passes (the picture and every part of the shadow maps) are made together before anything is drawn, shared out among the threads.
#include "render.h"
#include "lists.h"
#include "seasons.h"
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
        auto& G = pg[k]; auto& P = world->protos[k]; if ((sh && !P.shadow) || !live[k] || ((noTrees || !crowns) && (P.foliage || P.tree)) || (crowns > 1 && ((P.foliage || P.tree) && P.radius > 2.f) != (crowns == 2)) || (P.day && !showDay()) || (P.fair && showDay()) || (P.eve && !festoon())) continue; if (boxDist(eye, G.lo, G.hi) * bias > std::min(maxD, P.dist[P.nlod - 1] * instRange) || !seen(pl, G.lo, G.hi, skip)) continue;
        for (auto& r : G.r) { if (!r.on) continue; float d = boxDist(eye, r.lo, r.hi) * bias; if (d > maxD) continue; int l = sh ? P.shadowLod : 0; while (l < P.nlod && d > P.dist[l] * instRange) l++; if (l >= P.nlod) continue; while (l < P.nlod - 1 && d * lodPx > P.dist[l] * instRange) l++; if (!G.count[l] || !seen(pl, r.lo, r.hi, skip) || (!sh && occOn && occ.hidden(r.lo, r.hi))) continue; out.push_back({uint32_t(k), l, &r}); }
    }
}
// Those of them that one part shows (pl: its planes), ordered for drawing: by kind of thing, thing and version.
void Renderer::arrange(List& l, const std::vector<Pick>& from, const vec4* pl) const {
    if (pl) { l.pick.clear(); for (auto& p : from) if (seen(pl, p.r->lo, p.r->hi, 4)) l.pick.push_back(p); }
    static const int turn[4] = {0, 2, 3, 1}; auto key = [&](const Pick& p) { return uint64_t(turn[kindP[p.proto]]) << 40 | uint64_t(p.proto) << 8 | uint64_t(p.lod); }; std::stable_sort(l.pick.begin(), l.pick.end(), [&](const Pick& a, const Pick& b) { return key(a) < key(b); });
    l.draws.clear(); l.n = 0; for (auto& p : l.pick) { if (l.draws.empty() || l.draws.back().proto != int(p.proto) || l.draws.back().lod != p.lod) l.draws.push_back({int(p.proto), p.lod, l.n, 0}); l.draws.back().count += p.r->on; l.n += p.r->on; }
}
void Renderer::send(List** l, size_t n, GLuint& to) {      // the copies of all lists, one behind the other
    if (!to) glGenBuffers(1, &to); uint32_t at = 0; for (size_t k = 0; k < n; k++) { l[k]->buf = to; for (auto& d : l[k]->draws) d.first += at; at += l[k]->n; } if (!at) return; if (stream.size() < at) stream.resize(at + at / 4);
    parallelFor(int(n), [&](int k) { auto& L = *l[k]; if (L.draws.empty()) return; Inst* q = &stream[L.draws[0].first]; for (auto& p : L.pick) { memcpy(q, &world->inst[p.proto][p.r->first], p.r->on * sizeof(Inst)); q += p.r->on; } });
    glBindBuffer(GL_ARRAY_BUFFER, to); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(at) * 40, stream.data(), GL_STREAM_DRAW);
}
void Renderer::makeLists(const Camera& cam, const vec4 pl[6]) {
    const double t0 = gMeter.on ? nowSeconds() : 0, c0 = gMeter.on ? cpuSeconds() : 0; if (occOn) occ.look(cam.p); const bool things = !(gMeter.skip & SKIP_INST);
    parallelFor(5, [&](int c) {      // the picture, and what the square of each map holds
        if (c == 4) { seenList.pick.clear(); seenList.draws.clear(); seenList.n = 0; if (things) { choose(seenList.pick, pl, cam.p, cam.fov / 62.f, false, 1e9f); arrange(seenList, seenList.pick, nullptr); } return; }
        bool any = false; for (size_t k = 0; k < nCast; k++) any |= casts[k].map == c; if (!any) return; auto& W = wide[c]; W.pick.clear(); W.chunk.clear(); vec4 q[6]; frustum(F.shadow[c], q);
        for (auto& o : cells) if (seen(q, o.lo, o.hi, 4)) for (int i = o.first; i < o.last; i++) if (seen(q, chunks[size_t(i)].lo, chunks[size_t(i)].hi, 4)) W.chunk.push_back(i);
        choose(W.pick, q, cam.p, c == 0 ? 1.f : c == 1 ? 1.4f : 2.f, true, 400.f); });
    parallelFor(int(nCast), [&](int k) { auto& t = casts[size_t(k)]; vec4 q[6]; frustum(t.part, q); auto& W = wide[t.map]; t.list.runs.clear(); for (int i : W.chunk) if (seen(q, chunks[size_t(i)].lo, chunks[size_t(i)].hi, 4)) t.list.runs.add(chunks[size_t(i)]); arrange(t.list, W.pick, q); });
    std::vector<List*> all; for (size_t k = 0; k < nCast; k++) all.push_back(&casts[k].list); all.push_back(&seenList); send(all.data(), all.size(), dyn);
    if (gMeter.on) gMeter.cull += nowSeconds() - t0, gMeter.cullCpu += cpuSeconds() - c0;
}
void Renderer::drawInst(List& list, Prog* kinds, const std::function<void(Prog&)>& ready) {      // kinds: a program for each kind of thing
    auto& draws = list.draws; int now = -1;
    static bool dbg = getenv("DRAWSTATS"); static const bool all = dbg && !strcmp(getenv("DRAWSTATS"), "all"); if (dbg) { std::vector<std::pair<size_t, std::string>> q; for (auto& d : draws) q.push_back({size_t(pg[d.proto].count[d.lod] / 3) * d.count, world->protos[d.proto].name + " lod " + std::to_string(d.lod) + "/" + std::to_string(world->protos[d.proto].nlod) + " x " + std::to_string(d.count)}); std::sort(q.rbegin(), q.rend()); if (all) fprintf(stderr, "list: %s\n", kinds == pShI ? "shadow" : "view"); for (size_t k = 0; k < q.size() && (all || k < 14); k++) fprintf(stderr, "%9zu %s\n", q[k].first, q[k].second.c_str()); dbg = all; }      // DRAWSTATS=all: every list of every picture
    if (draws.empty()) return; glBindVertexArray(vaoP); glBindBuffer(GL_ARRAY_BUFFER, list.buf); GLint uc = -1; int cull = 1; glEnable(GL_CULL_FACE);
    for (auto& d : draws) { size_t o = size_t(d.first) * 40; auto& P = world->protos[d.proto]; const int kind = kindP[size_t(d.proto)]; if (kind != now) { now = kind; Prog& p = kinds[kind]; glUseProgram(p.id); ready(p); uc = kind == 3 ? p.u("uCar") : -1; if (kind == 2) { auto& t = leafTable(); glUniform4fv(p.u("uLeafT"), int(t.size()), &t[0].x); } } if (uc >= 0) glUniform1i(uc, P.vehicle); int wc = P.tree; if (wc != cull) { wc ? glEnable(GL_CULL_FACE) : glDisable(GL_CULL_FACE); cull = wc; } glVertexAttribPointer(5, 4, GL_FLOAT, 0, 40, (void*)o); glVertexAttribPointer(6, 4, GL_FLOAT, 0, 40, (void*)(o + 16)); glVertexAttribPointer(7, 4, GL_UNSIGNED_BYTE, 1, 40, (void*)(o + 32)); glVertexAttribPointer(8, 4, GL_UNSIGNED_BYTE, 1, 40, (void*)(o + 36)); glDrawElementsInstanced(GL_TRIANGLES, int(pg[d.proto].count[d.lod]), GL_UNSIGNED_INT, (void*)(size_t(pg[d.proto].first[d.lod]) * 4), int(d.count)); stats[1]++; stats[2] += int(pg[d.proto].count[d.lod] / 3 * d.count); gMeter.draws++; gMeter.tris += long(pg[d.proto].count[d.lod] / 3) * d.count; }
    if (!cull) glEnable(GL_CULL_FACE);
}
