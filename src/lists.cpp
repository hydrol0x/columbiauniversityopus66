// Which pieces of the world a frame draws: the lists of all its passes (the picture and every part of the shadow maps) are made together before anything is drawn, shared out among the threads.
#include "load.h"
#include "render.h"
#include "lists.h"
#include "seasons.h"
#include "spray_quads.h"
#include "meter.h"
#include "switches.h"
#include <algorithm>
#include <cstring>
#include <string>
// All off until each is shown to save time, the processor's work included, and not only triangles. wedge: on since 24 December: 5 to 9 ms less a frame in three runs over the twelve places on a card shared with others, pictures equal to the bit.
#ifdef __EMSCRIPTEN__
static const int kFarWorld = 0;      // online squares come and go with the walker, and far ones have a plain form of their own
#else
static const int kFarWorld = 1;
#endif
Switch gSwitch[SW_COUNT] = {{"wedge", "nearest shadow map: only what can shade the view", 1}, {"farshade", "shadow maps: versions for the distance they serve", 0}, {"strips", "shadow maps: moved in steps of 16 texels", 0}, {"slim", "shadow maps: a corner once for all that share its place", 0}, {"blockers", "what near walls and ground hide is left out", 0}, {"twin", "two sets of pictures to draw into, by turns", 0}, {"skyline", "the city beyond the near blocks (put out: nothing stands there)", 1}, {"nearfirst", "trees and leaves: the near ones drawn first", 0}, {"order", "things: triangles in the order in which neighbours share corners", 0}, {"runs", "still world: each piece beyond 200 m is asked whether buildings hide it, not only its square of 64 m", 0}, {"coarse", "plainer versions of trees and things from two thirds of the usual distance on", 0}, {"farworld", "still world: coarser versions where nobody can tell them apart", kFarWorld}};
bool setSwitch(const char* name, int on) { for (auto& s : gSwitch) if (!strcmp(s.name, name)) { s.on = on; return true; } return false; }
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
static const bool whole = getenv("WHOLE") != nullptr;      // to compare: groups only
// near: a shadow map serves what is at least so far away, and gets the version made for that distance; more: further planes that a thing must reach across.
static bool across(const std::vector<vec4>& more, vec3 lo, vec3 hi) { for (auto& p : more) if (p.x * (p.x > 0 ? hi.x : lo.x) + p.y * (p.y > 0 ? hi.y : lo.y) + p.z * (p.z > 0 ? hi.z : lo.z) + p.w < 0) return false; return true; }
void Renderer::choose(std::vector<Pick>& out, const vec4 pl[6], vec3 eye, float bias, bool sh, float maxD, float near, const std::vector<vec4>& more, int map) const {
    static const bool noTrees = getenv("NOTREES") != nullptr;      // for measuring what stands behind the crowns
    static const float far_ = getenv("DETAIL") ? float(atof(getenv("DETAIL"))) : 1.f; const float instRange = this->instRange * far_;      // to compare: finer versions farther out
    const float soon = instRange * (sw(SW_COARSE) ? .65f : 1.f); auto until = [&](const Proto& P, int l) { return P.dist[l] * (l < P.nlod - 1 ? soon : instRange); };      // as far as a version serves; the last one, and with it the thing itself, is seen as far as ever
    auto version = [&](const Proto& P, float d, int l) { if (d < near * bias) { while (l < P.nlod && d > until(P, l)) l++; if (l >= P.nlod) return l; d = P.body > 0 ? near * bias : std::min(near * bias, P.dist[P.nlod - 1] * instRange); } while (l < P.nlod && d > until(P, l)) l++; while (l < P.nlod - 1 && d * lodPx > until(P, l)) l++; return l; };
    const float mapFrom = near; const int skip = sh ? 4 : -1; for (size_t k = 0; k < pg.size(); k++) {
        auto& G = pg[k]; auto& P = world->protos[k]; near = P.vehicle || sw(SW_FARSHADE) ? mapFrom : 0; auto mesh = [&](int l) { const int a = l < P.nlod - 1 ? -1 : sh && mapFrom > 100 ? P.shadeAs : P.farAs; return a < 0 ? ~0u : uint32_t(a); }; const int least = map ? std::max(P.shadowLod, P.wideLod) : P.shadowLod; if ((sh && (!P.shadow || least >= P.nlod)) || !live[k] || ((noTrees || !crowns) && (P.foliage || P.tree)) || (crowns > 1 && ((P.foliage || P.tree) && P.radius > 2.f) != (crowns == 2)) || (P.day && !showDay()) || (P.fair && showDay()) || (P.eve && !festoon()) || (P.snowy && !(weatherNow().depth > .045f))) continue; if (boxDist(eye, G.lo, G.hi) * bias > std::min(maxD, P.dist[P.nlod - 1] * instRange) || !seen(pl, G.lo, G.hi, skip) || !across(more, G.lo, G.hi)) continue;
        const auto& I = world->inst[k]; for (auto& r : G.r) { if (!r.on) continue; float d = boxDist(eye, r.lo, r.hi) * bias; if (d > maxD) continue; int l = sh ? least : 0; l = version(P, d, l); if (l >= P.nlod) continue; const bool own = P.body > 0; if ((!own && !G.count[l]) || !seen(pl, r.lo, r.hi, skip) || !across(more, r.lo, r.hi) || (!sh && ((occOn && occ.hidden(r.lo, r.hi)) || front.hidden(r.lo, r.hi)))) continue;
            // Some of a group may lie outside the picture, so each heavy one is asked for itself. Trees stand 16 m apart and choose their version alone too; all else keeps that of its group, so that neighbours look alike.
            if (!own && (whole || G.count[l] / 3 * r.on < 1500 || r.on > 4096)) { out.push_back({uint32_t(k), l, &r, r.first, r.on, mesh(l)}); continue; }
            { const vec3 far{std::max(std::fabs(r.lo.x - eye.x), std::fabs(r.hi.x - eye.x)), std::max(std::fabs(r.lo.y - eye.y), std::fabs(r.hi.y - eye.y)), std::max(std::fabs(r.lo.z - eye.z), std::fabs(r.hi.z - eye.z))}; bool in = true; for (int q = 0; q < 6 && in; q++) in = q == skip || pl[q].x * (pl[q].x > 0 ? r.lo.x : r.hi.x) + pl[q].y * (pl[q].y > 0 ? r.lo.y : r.hi.y) + pl[q].z * (pl[q].z > 0 ? r.lo.z : r.hi.z) + pl[q].w >= 0; if (in && more.empty() && (!own || version(P, length(far) * bias, l) == l)) { if (G.count[l]) out.push_back({uint32_t(k), l, &r, r.first, r.on, mesh(l)}); continue; } }
            for (uint32_t j = r.first; j < r.first + r.on; j++) {
                const Inst& i = I[j]; const float R = reach(k, i); int m = l; if (own) { const float e = std::max(0.f, length(i.p - eye) - P.body * i.scale) * bias; if (e > maxD) continue; m = version(P, e, sh ? least : 0); } if (m >= P.nlod || !G.count[m] || !seen(pl, i.p - vec3{R, R, R}, i.p + vec3{R, R, R}, skip) || !across(more, i.p - vec3{R, R, R}, i.p + vec3{R, R, R}) || (!sh && ((occOn && occ.hidden(i.p - vec3{R, R, R}, i.p + vec3{R, R, R})) || front.hidden(i.p - vec3{R, R, R}, i.p + vec3{R, R, R})))) continue;
                if (!out.empty() && out.back().r == &r && out.back().lod == m && out.back().first + out.back().n == j) out.back().n++; else out.push_back({uint32_t(k), m, &r, j, 1, mesh(m)}); } }
    }
}
// Those of them that one part shows (pl: its planes), ordered for drawing: by kind of thing, thing and version.
void Renderer::arrange(List& l, const std::vector<Pick>& from, const vec4* pl, const vec3* eye) const {
    if (pl) { l.pick.clear(); for (auto& p : from) { if (!seen(pl, p.r->lo, p.r->hi, 4)) continue; if (whole || pg[p.proto].count[p.lod] / 3 * p.n < 1500 || p.n > 4096) { l.pick.push_back(p); continue; }
        for (uint32_t j = p.first; j < p.first + p.n; j++) { const Inst& i = world->inst[p.proto][j]; const float R = reach(p.proto, i); if (!seen(pl, i.p - vec3{R, R, R}, i.p + vec3{R, R, R}, 4)) continue; auto& o = l.pick; if (!o.empty() && o.back().proto == p.proto && o.back().lod == p.lod && o.back().first + o.back().n == j) o.back().n++; else o.push_back({p.proto, p.lod, p.r, j, 1, p.mesh}); } } }
    static const int turn[4] = {0, 2, 3, 1}; auto key = [&](const Pick& p) { return uint64_t(turn[kindP[p.proto]]) << 40 | uint64_t(p.as()) << 8 | uint64_t(p.lod); }; std::stable_sort(l.pick.begin(), l.pick.end(), [&](const Pick& a, const Pick& b) { return key(a) < key(b); });
    if (eye && sw(SW_NEARFIRST)) {      // crowns hide crowns: of trees and leaves the near copies are drawn first, and the things whose nearest copy is nearer before the others
        struct Run { size_t a, b; int d, turn; }; static thread_local std::vector<Run> R; static thread_local std::vector<uint8_t> band; static thread_local std::vector<Pick> out; R.clear(); out.resize(l.pick.size()); band.resize(l.pick.size());      // kept from frame to frame: only this list comes here
        auto step = [&](const Pick& p) { vec3 d; if (p.n == 1) d = world->inst[p.proto][p.first].p - *eye; else for (int k = 0; k < 3; k++) (&d.x)[k] = std::max({(&p.r->lo.x)[k] - (&eye->x)[k], (&eye->x)[k] - (&p.r->hi.x)[k], 0.f}); return uint8_t(std::min(63.f, 2.9f * std::sqrt(std::sqrt(dot(d, d))))); };      // 64 steps, fine near by and coarse far off, so that counting does instead of sorting
        for (size_t a = 0; a < l.pick.size();) { size_t b = a + 1; while (b < l.pick.size() && l.pick[b].proto == l.pick[a].proto && l.pick[b].lod == l.pick[a].lod) b++; const int t = turn[kindP[l.pick[a].proto]]; int first = 0; if (t > 1) { first = 63; for (size_t k = a; k < b; k++) first = std::min(first, int(band[k] = step(l.pick[k]))); } R.push_back({a, b, first, t}); a = b; }
        std::stable_sort(R.begin(), R.end(), [](const Run& x, const Run& y) { return x.turn != y.turn ? x.turn < y.turn : x.d < y.d; }); size_t to = 0;
        for (auto& r : R) { if (r.turn < 2 || r.b - r.a < 2) { for (size_t k = r.a; k < r.b; k++) out[to++] = l.pick[k]; continue; } size_t at[65] = {}; for (size_t k = r.a; k < r.b; k++) at[band[k] + 1]++; for (int k = 0; k < 64; k++) at[k + 1] += at[k]; for (size_t k = r.a; k < r.b; k++) out[to + at[band[k]]++] = l.pick[k]; to += r.b - r.a; }
        l.pick.swap(out);
    }
    if (eye) for (size_t a = 0, b; a < l.pick.size(); a = b) {      // a thing that stands in view in two versions, the farther one a few times only: those are drawn in the finer one too, which spares a draw
        for (b = a + 1; b < l.pick.size() && l.pick[b].as() == l.pick[a].as() && l.pick[b].mesh == l.pick[a].mesh; b++) {} if (kindP[l.pick[a].proto] != 0 || world->protos[l.pick[a].proto].body > 0) continue; /* plants would be seen to change when one turns */ size_t left = 15000; int now = l.pick[a].lod;
        for (size_t c = a, e; c < b; c = e) { size_t n = 0; for (e = c; e < b && l.pick[e].lod == l.pick[c].lod; e++) n += l.pick[e].n; if (l.pick[c].lod == now) continue; const auto& G = pg[l.pick[a].as()]; const size_t more = n * (std::max(G.count[now], G.count[l.pick[c].lod]) - G.count[l.pick[c].lod]) / 3; if (more <= left) { left -= more; for (size_t q = c; q < e; q++) l.pick[q].lod = now; } else now = l.pick[c].lod; } }
    l.draws.clear(); l.n = 0; for (auto& p : l.pick) { if (l.draws.empty() || l.draws.back().proto != int(p.as()) || l.draws.back().lod != p.lod) l.draws.push_back({int(p.as()), p.lod, l.n, 0}); l.draws.back().count += p.n; l.n += p.n; }
}
void Renderer::send(List** l, size_t n, GLuint& to) {      // the copies of all lists, one behind the other
    if (!to) glGenBuffers(1, &to); uint32_t at = 0; for (size_t k = 0; k < n; k++) { l[k]->buf = to; for (auto& d : l[k]->draws) d.first += at; at += l[k]->n; } if (!at) return; if (stream.size() < at) stream.resize(at + at / 4);
    parallelFor(int(n), [&](int k) { auto& L = *l[k]; if (L.draws.empty()) return; Inst* q = &stream[L.draws[0].first]; for (auto& p : L.pick) { memcpy(q, &world->inst[p.proto][p.first], p.n * sizeof(Inst)); q += p.n; } });
    glBindBuffer(GL_ARRAY_BUFFER, to); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(at) * 40, stream.data(), GL_STREAM_DRAW);
}
// the groups of the vehicles that drive (area_traffic.cpp) go along with them
void Renderer::movers() {
    for (size_t k = 0; k < pg.size(); k++) if (world->protos[k].vehicle) for (size_t j = pg[k].r.size(); j-- > 0;) { auto& r = pg[k].r[j]; const Inst& i = world->inst[k][r.first]; if (!(i.ex[0] & 16)) break; const float R = pg[k].R * (1 + std::fabs(i.hw) + std::fabs(i.hh)); r.lo = i.p - vec3{R, R, R}; r.hi = i.p + vec3{R, R, R}; if (i.p.z > -300) { pg[k].lo = vmin(pg[k].lo, r.lo); pg[k].hi = vmax(pg[k].hi, r.hi); } }
}
void Renderer::standing(std::vector<Pick>& a) const { a.erase(std::remove_if(a.begin(), a.end(), [&](const Pick& p) { return world->protos[p.proto].vehicle && (world->inst[p.proto][p.first].ex[0] & 16); }), a.end()); }      // without the cars under way, for maps that are kept: their shadow, or the dry road below them, would stay behind
void Renderer::makeLists(const Camera& cam, const vec4 pl[6]) {
    movers();
    [[maybe_unused]] const double t1 = nowSeconds(); const double t0 = gMeter.on ? nowSeconds() : 0, c0 = gMeter.on ? cpuSeconds() : 0; if (occOn) occ.look(cam.p); front.look(F.curVP, cam.p, float(rw) / rh, cam.fov, cam.fov / 62.f * lodPx / instRange); const bool things = !(gMeter.skip & SKIP_INST);
    parallelFor(5, [&](int c) {      // the picture, and what the square of each map holds
        if (c == 4) { seenList.pick.clear(); seenList.draws.clear(); seenList.n = 0; if (things) { choose(seenList.pick, pl, cam.p, cam.fov / 62.f, false, 1e9f, 0, {}); arrange(seenList, seenList.pick, nullptr, &cam.p); } return; }
        bool any = false; for (size_t k = 0; k < nCast; k++) any |= casts[k].map == c && casts[k].lamp < 0; if (!any) return; auto& W = wide[c]; W.pick.clear(); W.chunk.clear(); vec4 q[6]; frustum(F.shadow[c], q); static const std::vector<vec4> none; const std::vector<vec4>& more = c ? none : wedge;
        for (auto& o : cells) if (seen(q, o.lo, o.hi, 4)) for (int i = o.first; i < o.last; i++) if (seen(q, chunks[size_t(i)].lo, chunks[size_t(i)].hi, 4) && across(more, chunks[size_t(i)].lo, chunks[size_t(i)].hi)) W.chunk.push_back(i);
        static const float from[4] = {0, 11, 37, 127} /* where the map before it ends */; choose(W.pick, q, cam.p, c == 0 ? 1.f : c == 1 ? 1.4f : 2.f, true, 400.f, from[c], more, c); });
    static std::vector<Wide> round; size_t nl = 0; if (nCast && casts[0].lamp >= 0) nl = nCast / 6; if (round.size() < nl) round.resize(nl);      // what stands round each lamp
    parallelFor(int(nl), [&](int c) { auto& l = world->lights[size_t(casts[size_t(c) * 6].lamp)]; const float R = l.radius * (l.lumens >= 1500 ? 1.5f : 1.f); const vec4 q[6] = {{1, 0, 0, R - l.p.x}, {-1, 0, 0, R + l.p.x}, {0, 1, 0, R - l.p.y}, {0, -1, 0, R + l.p.y}, {0, 0, 0, 1}, {0, 0, -1, R + l.p.z}}; auto& W = round[size_t(c)]; W.pick.clear(); W.chunk.clear(); for (auto& o : cells) if (boxDist(l.p, o.lo, o.hi) < R) for (int i = o.first; i < o.last; i++) if (boxDist(l.p, chunks[size_t(i)].lo, chunks[size_t(i)].hi) < R) W.chunk.push_back(i); choose(W.pick, q, l.p, 2.5f, true, R * 2.5f); standing(W.pick); });      // the maps are kept: the shadow of a car under way would stay behind on the road
    parallelFor(int(nCast), [&](int k) { auto& t = casts[size_t(k)]; vec4 q[6]; frustum(t.part, q); auto& W = t.lamp < 0 ? wide[t.map] : round[size_t(k) / 6]; t.list.runs.clear(); for (int i : W.chunk) if (seen(q, chunks[size_t(i)].lo, chunks[size_t(i)].hi, 4)) t.list.runs.add(chunks[size_t(i)]); arrange(t.list, W.pick, q); });
    std::vector<List*> all; for (size_t k = 0; k < nCast; k++) all.push_back(&casts[k].list); all.push_back(&seenList);
    if (gMeter.count) { for (auto* l : all) { size_t n = 0, cars = 0, m = 0; for (auto& d : l->draws) { const size_t q = size_t(pg[d.proto].count[d.lod] / 3) * d.count; n += q; if (world->protos[size_t(d.proto)].vehicle) cars += q, m++; } fprintf(stderr, "%s %zu k in %zu draws (vehicles %zu k in %zu)  ", l == &seenList ? "view" : "shadow", n / 1000, l->draws.size(), cars / 1000, m); } fprintf(stderr, "| %.2f ms\n", (nowSeconds() - t1) * 1000);
        std::vector<std::pair<size_t, std::string>> q; for (auto& d : seenList.draws) q.push_back({size_t(pg[d.proto].count[d.lod] / 3) * d.count, world->protos[d.proto].name + " " + std::to_string(d.lod) + "/" + std::to_string(world->protos[d.proto].nlod) + " x " + std::to_string(d.count)}); std::sort(q.rbegin(), q.rend()); for (size_t k = 0; k < q.size() && k < 24; k++) fprintf(stderr, "%9zu %s\n", q[k].first, q[k].second.c_str()); }
    send(all.data(), all.size(), dyn);
    if (gMeter.on) gMeter.cull += nowSeconds() - t0, gMeter.cullCpu += cpuSeconds() - c0;
}
void Renderer::drawInst(List& list, Prog* kinds, const std::function<void(Prog&)>& ready) {      // kinds: a program for each kind of thing
    auto& draws = list.draws; int now = -1;
    static bool dbg = getenv("DRAWSTATS"); static const bool all = dbg && !strcmp(getenv("DRAWSTATS"), "all"); if (dbg) { std::vector<std::pair<size_t, std::string>> q; for (auto& d : draws) q.push_back({size_t(pg[d.proto].count[d.lod] / 3) * d.count, world->protos[d.proto].name + " lod " + std::to_string(d.lod) + "/" + std::to_string(world->protos[d.proto].nlod) + " x " + std::to_string(d.count)}); std::sort(q.rbegin(), q.rend()); if (all) fprintf(stderr, "list: %s\n", kinds == pShI ? "shadow" : "view"); for (size_t k = 0; k < q.size() && (all || k < 14); k++) fprintf(stderr, "%9zu %s\n", q[k].first, q[k].second.c_str()); dbg = all; }      // DRAWSTATS=all: every list of every picture
    if (draws.empty()) return; glBindVertexArray(kinds == pShI && vaoQ && sw(SW_SLIM) ? vaoQ : vaoP); glBindBuffer(GL_ARRAY_BUFFER, list.buf); GLint uc = -1; int cull = 1; glEnable(GL_CULL_FACE);
    for (auto& d : draws) { size_t o = size_t(d.first) * 40; auto& P = world->protos[d.proto]; const int kind = kindP[size_t(d.proto)]; if (kind != now) { now = kind; load::pump(); Prog& p = kinds[kind]; glUseProgram(p.id); ready(p); uc = kind == 3 ? p.u("uCar") : -1; if (kind == 2) { auto& t = leafTable(); glUniform4fv(p.u("uLeafT"), int(t.size()), &t[0].x); glUniform4uiv(p.u("uSpray"), 14, kSprayQuads[0]); } } if (uc >= 0) glUniform1i(uc, P.vehicle); int wc = P.tree; if (wc != cull) { wc ? glEnable(GL_CULL_FACE) : glDisable(GL_CULL_FACE); cull = wc; } glVertexAttribPointer(5, 4, GL_FLOAT, 0, 40, (void*)o); glVertexAttribPointer(6, 4, GL_FLOAT, 0, 40, (void*)(o + 16)); glVertexAttribPointer(7, 4, GL_UNSIGNED_BYTE, 1, 40, (void*)(o + 32)); glVertexAttribPointer(8, 4, GL_UNSIGNED_BYTE, 1, 40, (void*)(o + 36)); glDrawElementsInstanced(GL_TRIANGLES, int(pg[d.proto].count[d.lod]), GL_UNSIGNED_INT, (void*)((size_t(pg[d.proto].first[d.lod]) + (sw(SW_ORDER) ? ordered : 0)) * 4), int(d.count)); stats[1]++; stats[2] += int(pg[d.proto].count[d.lod] / 3 * d.count); gMeter.draws++; gMeter.tris += long(pg[d.proto].count[d.lod] / 3) * d.count; }
    if (!cull) glEnable(GL_CULL_FACE);
}
