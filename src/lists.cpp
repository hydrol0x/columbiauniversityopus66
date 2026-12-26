// Which pieces of the world a frame draws: the lists of all its passes (the picture and every part of the shadow maps) are made together before anything is drawn, shared out among the threads.
#include "load.h"
#include "quality.h"
#include "render.h"
#include "lists.h"
#include "seasons.h"
#include "spray_quads.h"
#include "meter.h"
#include "switches.h"
#include "sight.h"
#include "distant.h"
#include "plants.h"
#include <algorithm>
#include <cstring>
#include <string>
#ifdef __EMSCRIPTEN__
#define GL_GLEXT_PROTOTYPES
#define WEBGL_GLEXT_PROTOTYPES
#include <webgl/webgl1_ext.h>
#endif
// All off until each is shown to save time, the processor's work included, and not only triangles. wedge: on since 24 December: 5 to 9 ms less a frame in three runs over the twelve places on a card shared with others, pictures equal to the bit.
Switch gSwitch[SW_COUNT] = {{"wedge", "nearest shadow map: only what can shade the view", 1}, {"farshade", "shadow maps: versions for the distance they serve", 0}, {"strips", "shadow maps: moved in steps of 16 texels", 0}, {"slim", "shadow maps: a corner once for all that share its place", 0}, {"blockers", "what near walls and ground hide is left out", 0}, {"twin", "two sets of pictures to draw into, by turns", 0}, {"skyline", "the city beyond the near blocks (put out: nothing stands there)", 1}, {"nearfirst", "trees and leaves: the near ones drawn first", 0}, {"order", "things: triangles in the order in which neighbours share corners", 0}, {"runs", "still world: each piece beyond 200 m is asked whether buildings hide it, not only its square of 64 m", 0}, {"coarse", "plainer versions of trees and things from two thirds of the usual distance on", 0},
    {"seen", "what no eye can see from this square of 16 m is left out (sight.cpp)", 1}, {"distant", "far squares of the still world, with the parts on them, as one coarse mesh (distant.cpp)", 1}, {"plants", "far trees and shrubs as pictures (plants.cpp)", 1}, {"kept", "shadow maps kept round the walker, what moves in a map of its own", 1}, {"slimtaa", "tiers 0 and 1: the picture is put together from fewer neighbours", 1}};
bool setSwitch(const char* name, int on) { for (auto& s : gSwitch) if (!strcmp(s.name, name)) { s.on = on; return true; } return false; }
void Renderer::drawRuns(Runs& r, Slabs* of) {      // pieces of static geometry
    long n = 0; for (GLsizei c : r.n) n += c / 3; gMeter.draws += long(r.n.size()); gMeter.tris += n; if (of) { of->draw(r.at, r.n); r.clear(); return; }
    static std::vector<const void*> at; at.resize(r.at.size()); for (size_t k = 0; k < at.size(); k++) at[k] = (const void*)(size_t(r.at[k]) * 4);
#ifdef __EMSCRIPTEN__
    if (gCan.multi && r.n.size() > 1) glMultiDrawElementsWEBGL(GL_TRIANGLES, r.n.data(), GL_UNSIGNED_INT, at.data(), GLsizei(r.n.size())); else for (size_t k = 0; k < r.n.size(); k++) glDrawElements(GL_TRIANGLES, r.n[k], GL_UNSIGNED_INT, at[k]);
#else
    if (!r.n.empty()) glMultiDrawElements(GL_TRIANGLES, r.n.data(), GL_UNSIGNED_INT, at.data(), GLsizei(r.n.size()));
#endif
    r.clear();
}
// The groups of copies that lie between the planes (the fifth, towards the light, does not count for shadows), each with the version for its distance.
static const bool whole = getenv("WHOLE") != nullptr;      // to compare: groups only
// near: a shadow map serves what is at least so far away, and gets the version made for that distance; more: further planes that a thing must reach across.
static bool across(const std::vector<vec4>& more, vec3 lo, vec3 hi) { for (auto& p : more) if (p.x * (p.x > 0 ? hi.x : lo.x) + p.y * (p.y > 0 ? hi.y : lo.y) + p.z * (p.z > 0 ? hi.z : lo.z) + p.w < 0) return false; return true; }
void Renderer::choose(std::vector<Pick>& out, const vec4 pl[6], vec3 eye, float bias, bool sh, float until, float near, const std::vector<vec4>& more, int map) const {
    static const bool noTrees = getenv("NOTREES") != nullptr;      // for measuring what stands behind the crowns
    static const float far_ = getenv("DETAIL") ? float(atof(getenv("DETAIL"))) : 1.f; const bool own1 = !sh && until > 1e8f /* the picture itself, not what a glass front mirrors, which another eye sees */, asks = own1 && Sight::known(), away = own1 && Distant::on(); const float instRange1 = this->instRange * gQ.detail * far_ * (own1 ? Sight::reach() : 1.f);      // far_: to compare, finer versions farther out
    const float early = sw(SW_COARSE) ? .65f : 1.f;      // as far as a version serves; the last one, and with it the thing itself, is seen as far as ever
    // Cars change by what can be seen in the picture that is shown, on every tier: sixty metres long rows of them stand along the avenues, and the last version has wheels with six corners
    const float cars = this->instRange * far_ * gQ.detail / tierOf(tierNow()).detail * (own1 ? Sight::reach() : 1.f), shown = std::max(1.f, lodPx * gQ.lines);
    auto version = [&](const Proto& P, float d, int l) { const bool car = P.vehicle && own1; const float instRange = car ? cars : instRange1, lodPx = car ? shown : this->lodPx; auto serves = [&](const Proto& P, int l) { return P.dist[l] * (l < P.nlod - 1 ? instRange * early : instRange); }; if (d < near * bias) { while (l < P.nlod && d > serves(P, l)) l++; if (l >= P.nlod) return l; d = P.body > 0 ? near * bias : std::min(near * bias, P.dist[P.nlod - 1] * instRange); } while (l < P.nlod && d > serves(P, l)) l++; while (l < P.nlod - 1 && d * lodPx > serves(P, l)) l++; return l; };
    const float mapFrom = near; const int skip = sh ? 4 : -1; for (size_t k = 0; k < pg.size(); k++) {
        auto& G = pg[k]; auto& P = world->protos[k]; near = P.vehicle || sw(SW_FARSHADE) ? mapFrom : 0; const float instRange = P.vehicle && own1 ? cars : instRange1; auto mesh = [&](int l) { const int a = l < P.nlod - 1 ? -1 : sh && mapFrom > 100 ? P.shadeAs : P.farAs; return a < 0 ? ~0u : uint32_t(a); }; const int least = map ? std::max(P.shadowLod, P.wideLod) : P.shadowLod; if ((sh && (!P.shadow || least >= P.nlod)) || !live[k] || ((noTrees || !crowns) && (P.foliage || P.tree)) || (crowns > 1 && ((P.foliage || P.tree) && P.radius > 2.f) != (crowns == 2)) || (P.day && !showDay()) || (P.fair && showDay()) || (P.eve && !festoon())) continue; size_t many = G.r.size(); const uint32_t* some = asks ? Sight::groups(uint32_t(k), many) : nullptr; if (some && !many) continue; if (!some) many = G.r.size(); if (boxDist(eye, G.lo, G.hi) * bias > std::min(until, P.dist[P.nlod - 1] * instRange) || !seen(pl, G.lo, G.hi, skip) || !across(more, G.lo, G.hi)) continue;
        const auto& I = world->inst[k]; const float maxD = own1 ? std::min(until, Plants::from(uint32_t(k))) : until, most = std::min(maxD, P.dist[P.nlod - 1] * instRange); for (size_t nth = 0; nth < many; nth++) { const size_t at = some ? some[nth] : nth; auto& r = G.r[at]; if (!some && !(at & 15) && at / 16 < G.rows.size()) { auto& q = G.rows[at / 16]; if (boxDist(eye, q.lo, q.hi) * bias > most || !seen(pl, q.lo, q.hi, skip) || !across(more, q.lo, q.hi) || (!sh && occOn && occ.hidden(q.lo, q.hi))) { nth = q.end - 1; continue; } } if (!r.on || (away && Distant::has(uint32_t(k), uint32_t(at))) || (asks && P.vehicle && !(I[r.first].ex[0] & 16) && !Sight::box(r.lo, r.hi))) continue; float d = boxDist(eye, r.lo, r.hi) * bias; if (d > maxD) continue; int l = sh ? least : 0; l = version(P, d, l); if (l >= P.nlod) continue; const bool own = P.body > 0; vec3 lo = r.lo, hi = r.hi; if (asks) Sight::tight(uint32_t(k), uint32_t(at), lo, hi); /* what is asked is asked of the narrow box; distances and versions go by the old one, so the picture stays the same */ if ((!own && !G.count[l]) || !seen(pl, lo, hi, skip) || !across(more, lo, hi) || (!sh && ((occOn && occ.hidden(lo, hi)) || front.hidden(lo, hi)))) continue;
            // Some of a group may lie outside the picture, so each heavy one is asked for itself. Trees stand 16 m apart and choose their version alone too, and so do heavy things in the picture (chains, hedges, columns): by the distance at which one that
            // stands by itself changes, or a whole square of 16 m would be drawn as finely as the one before the walker's feet. What is light keeps the version of its group.
            const bool each = own1 && !own && r.on > 1 && l < P.nlod - 1 && G.count[l] / 3 * r.on >= 3000;
            if (!own && (whole || G.count[l] / 3 * r.on < (asks ? 400u : 1500u) || r.on > 4096)) { out.push_back({uint32_t(k), l, &r, r.first, r.on, mesh(l)}); continue; }
            { const vec3 far{std::max(std::fabs(r.lo.x - eye.x), std::fabs(r.hi.x - eye.x)), std::max(std::fabs(r.lo.y - eye.y), std::fabs(r.hi.y - eye.y)), std::max(std::fabs(r.lo.z - eye.z), std::fabs(r.hi.z - eye.z))}; bool in = true; for (int q = 0; q < 6 && in; q++) in = q == skip || pl[q].x * (pl[q].x > 0 ? r.lo.x : r.hi.x) + pl[q].y * (pl[q].y > 0 ? r.lo.y : r.hi.y) + pl[q].z * (pl[q].z > 0 ? r.lo.z : r.hi.z) + pl[q].w >= 0; if (in && !asks && more.empty() && ((!own && !each) || version(P, length(far) * bias, l) == l)) { if (G.count[l]) out.push_back({uint32_t(k), l, &r, r.first, r.on, mesh(l)}); continue; } }
            for (uint32_t j = r.first; j < r.first + r.on; j++) {
                const Inst& i = I[j]; const float R = reach(k, i); vec3 lo = i.p - vec3{R, R, R}, hi = i.p + vec3{R, R, R}; int m = l; if (own) { const float e = std::max(0.f, length(i.p - eye) - P.body * i.scale) * bias; if (e > maxD) continue; m = version(P, e, sh ? least : 0); } else if (each) m = std::min(version(P, boxDist(eye, lo, hi) * bias, l), P.nlod - 1); if (m >= P.nlod || !G.count[m]) continue; if (asks) Sight::tight(uint32_t(k), i, lo, hi); if (!seen(pl, lo, hi, skip) || !across(more, lo, hi) || (!sh && ((occOn && occ.hidden(lo, hi)) || front.hidden(lo, hi))) || (asks && !Sight::box(lo, hi))) continue;
                if (!out.empty() && out.back().r == &r && out.back().lod == m && out.back().first + out.back().n == j) out.back().n++; else out.push_back({uint32_t(k), m, &r, j, 1, mesh(m)}); } }
    }
}
// Those of them that one part shows (pl: its planes), ordered for drawing: by kind of thing, thing and version.
void Renderer::arrange(List& l, const std::vector<Pick>& from, const vec4* pl, const vec3* eye) const {
    if (pl) { l.pick.clear(); for (auto& p : from) { if (!seen(pl, p.r->lo, p.r->hi, 4)) continue; if (whole || pg[p.proto].count[p.lod] / 3 * p.n < 1500 || p.n > 4096) { l.pick.push_back(p); continue; }
        for (uint32_t j = p.first; j < p.first + p.n; j++) { const Inst& i = world->inst[p.proto][j]; const float R = reach(p.proto, i); if (!seen(pl, i.p - vec3{R, R, R}, i.p + vec3{R, R, R}, 4)) continue; auto& o = l.pick; if (!o.empty() && o.back().proto == p.proto && o.back().lod == p.lod && o.back().first + o.back().n == j) o.back().n++; else o.push_back({p.proto, p.lod, p.r, j, 1, p.mesh}); } } }
    static const int turn[4] = {0, 2, 3, 1}; auto key = [&](const Pick& p) { return uint64_t(turn[kindP[p.proto] & 3]) << 46 | uint64_t(kindP[p.proto] >> 2) << 42 | (meshes ? uint64_t(Slabs::slabOf(pg[p.as()].first[p.lod])) << 30 : 0) /* what lies in one slab is drawn in one call */ | uint64_t(p.as()) << 8 | uint64_t(p.lod); }; std::stable_sort(l.pick.begin(), l.pick.end(), [&](const Pick& a, const Pick& b) { return key(a) < key(b); });
    if (eye && sw(SW_NEARFIRST)) {      // crowns hide crowns: of trees and leaves the near copies are drawn first, and the things whose nearest copy is nearer before the others
        struct Run { size_t a, b; int d, turn; }; static thread_local std::vector<Run> R; static thread_local std::vector<uint8_t> band; static thread_local std::vector<Pick> out; R.clear(); out.resize(l.pick.size()); band.resize(l.pick.size());      // kept from frame to frame: only this list comes here
        auto step = [&](const Pick& p) { vec3 d; if (p.n == 1) d = world->inst[p.proto][p.first].p - *eye; else for (int k = 0; k < 3; k++) (&d.x)[k] = std::max({(&p.r->lo.x)[k] - (&eye->x)[k], (&eye->x)[k] - (&p.r->hi.x)[k], 0.f}); return uint8_t(std::min(63.f, 2.9f * std::sqrt(std::sqrt(dot(d, d))))); };      // 64 steps, fine near by and coarse far off, so that counting does instead of sorting
        for (size_t a = 0; a < l.pick.size();) { size_t b = a + 1; while (b < l.pick.size() && l.pick[b].proto == l.pick[a].proto && l.pick[b].lod == l.pick[a].lod) b++; const int t = turn[kindP[l.pick[a].proto] & 3]; int first = 0; if (t > 1) { first = 63; for (size_t k = a; k < b; k++) first = std::min(first, int(band[k] = step(l.pick[k]))); } R.push_back({a, b, first, t}); a = b; }
        std::stable_sort(R.begin(), R.end(), [](const Run& x, const Run& y) { return x.turn != y.turn ? x.turn < y.turn : x.d < y.d; }); size_t to = 0;
        for (auto& r : R) { if (r.turn < 2 || r.b - r.a < 2) { for (size_t k = r.a; k < r.b; k++) out[to++] = l.pick[k]; continue; } size_t at[65] = {}; for (size_t k = r.a; k < r.b; k++) at[band[k] + 1]++; for (int k = 0; k < 64; k++) at[k + 1] += at[k]; for (size_t k = r.a; k < r.b; k++) out[to + at[band[k]]++] = l.pick[k]; to += r.b - r.a; }
        l.pick.swap(out);
    }
    l.draws.clear(); l.n = 0; for (auto& p : l.pick) { if (l.draws.empty() || l.draws.back().proto != int(p.as()) || l.draws.back().lod != p.lod) l.draws.push_back({int(p.as()), p.lod, l.n, 0}); l.draws.back().count += p.n; l.n += p.n; }
}
// The copies in a picture instead of a buffer (gbuffer.vert, INSTMAP): in browsers; natively with INSTMAP=1, for trying. Three pictures by turns, so that none is filled while the frame before still reads it.
bool instMap() {
    if (gPacked) return true;      // what a cooked world has packed is only read this way
#ifdef __EMSCRIPTEN__
    return true;
#else
    static const bool on = getenv("INSTMAP") != nullptr; return on || gCan.shares;
#endif
}
static const uint32_t WIDE = 2046, IN_ROW = WIDE / 3;      // the same numbers stand in gbuffer.vert
static struct InstMap { GLuint tex[3] = {0, 0, 0}; uint32_t high[3] = {0, 0, 0}; int turn = 0; } gInst[2]; static std::vector<uint32_t> gTexels;
void Renderer::send(List** l, size_t n, GLuint& to) {      // the copies of all lists, one behind the other
    if (instMap()) {
        uint32_t at = 0, nd = 0; for (size_t k = 0; k < n; k++) { l[k]->at = at; for (auto& d : l[k]->draws) d.first += at; at += l[k]->n; nd += uint32_t(l[k]->draws.size()); } if (!at) return; InstMap& M = gInst[&to == &dynPic]; M.turn = (M.turn + 1) % 3; const uint32_t rows = (at + IN_ROW - 1) / IN_ROW, all = rows + (nd + WIDE - 1) / WIDE; gTexels.resize(size_t(all) * WIDE * 4);
        for (size_t k = 0; k < n; k++) { auto& L = *l[k]; L.buf = M.tex[M.turn]; if (L.draws.empty()) continue; uint32_t i = L.at; for (auto& p : L.pick) { const Inst* s = &world->inst[p.proto][p.first]; for (uint32_t q = 0; q < p.n; q++, i++) memcpy(&gTexels[(size_t(i / IN_ROW) * WIDE + i % IN_ROW * 3) * 4], s + q, sizeof(Inst)); } }
        uint32_t t = rows * WIDE; for (size_t k = 0; k < n; k++) { l[k]->table = t; for (auto& d : l[k]->draws) { uint32_t* q = &gTexels[size_t(t++) * 4]; q[0] = d.first; if (meshes) { const auto& S = pg[size_t(d.proto)].seat[d.lod]; q[0] |= S.s << 28; memcpy(q + 1, S.o, 12); } } }
        GLuint& tex = M.tex[M.turn]; uint32_t& high = M.high[M.turn]; glActiveTexture(GL_TEXTURE0 + 11); if (!tex) { glGenTextures(1, &tex); glBindTexture(GL_TEXTURE_2D, tex); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); } else glBindTexture(GL_TEXTURE_2D, tex);
        if (all > high) { high = all + all / 4 + 8; glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32UI, WIDE, GLsizei(high), 0, GL_RGBA_INTEGER, GL_UNSIGNED_INT, nullptr); } glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, WIDE, GLsizei(all), GL_RGBA_INTEGER, GL_UNSIGNED_INT, gTexels.data()); for (size_t k = 0; k < n; k++) l[k]->buf = tex; return;
    }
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
    movers(); for (size_t k = 0; k < pg.size(); k++) if (auto& G = pg[k]; G.rows.empty() && G.r.size() > 24 && !world->protos[k].vehicle) for (size_t j = 0; j < G.r.size(); j++) { auto& r = G.r[j]; if (j % 16 == 0) G.rows.push_back({0, r.lo, r.hi}); auto& q = G.rows.back(); q.end = uint32_t(j) + 1; q.lo = vmin(q.lo, r.lo); q.hi = vmax(q.hi, r.hi); }
    [[maybe_unused]] const double t1 = nowSeconds(); static double part[4] = {}; static double was = 0; was = t1; auto took = [&](int k) { const double t = nowSeconds(); part[k] += t - was; was = t; }; const double t0 = gMeter.on ? nowSeconds() : 0, c0 = gMeter.on ? cpuSeconds() : 0; if (occOn) occ.look(cam.p); front.look(F.curVP, cam.p, float(rw) / rh, cam.fov, cam.fov / 62.f * lodPx / (instRange * gQ.detail)); const bool things = !(gMeter.skip & SKIP_INST);
    if (keptDue) keptLists(cam); took(0);
    parallelFor(5, [&](int c) {      // the picture, and what the square of each map holds
        if (c == 4) { seenList.pick.clear(); seenList.draws.clear(); seenList.n = 0; if (things) { choose(seenList.pick, pl, cam.p, cam.fov / 62.f, false, 1e9f, 0, {}); arrange(seenList, seenList.pick, nullptr, &cam.p); } return; }
        bool any = false; for (size_t k = 0; k < nCast; k++) any |= casts[k].map == c && casts[k].lamp < 0 && !casts[k].ready; if (!any) return; auto& W = wide[c]; W.pick.clear(); W.chunk.clear(); vec4 q[6]; frustum(F.shadow[c], q); static const std::vector<vec4> none; const std::vector<vec4>& more = c ? none : wedge;
        for (auto& o : cells) if (seen(q, o.lo, o.hi, 4)) for (int i = o.first; i < o.last; i++) if (seen(q, chunks[size_t(i)].lo, chunks[size_t(i)].hi, 4) && across(more, chunks[size_t(i)].lo, chunks[size_t(i)].hi)) W.chunk.push_back(i);
        static const float from[4] = {0, 11, 37, 127} /* where the map before it ends */; choose(W.pick, q, cam.p, c == 0 ? 1.f : c == 1 ? 1.4f : 2.f, true, 400.f, from[c], more, c); });
    static std::vector<Wide> round; size_t nl = 0; if (nCast && casts[0].lamp >= 0) nl = nCast / 6; if (round.size() < nl) round.resize(nl);      // what stands round each lamp
    parallelFor(int(nl), [&](int c) { auto& l = world->lights[size_t(casts[size_t(c) * 6].lamp)]; const float R = l.radius * (l.lumens >= 1500 ? 1.5f : 1.f); const vec4 q[6] = {{1, 0, 0, R - l.p.x}, {-1, 0, 0, R + l.p.x}, {0, 1, 0, R - l.p.y}, {0, -1, 0, R + l.p.y}, {0, 0, 0, 1}, {0, 0, -1, R + l.p.z}}; auto& W = round[size_t(c)]; W.pick.clear(); W.chunk.clear(); for (auto& o : cells) if (boxDist(l.p, o.lo, o.hi) < R) for (int i = o.first; i < o.last; i++) if (boxDist(l.p, chunks[size_t(i)].lo, chunks[size_t(i)].hi) < R) W.chunk.push_back(i); choose(W.pick, q, l.p, 2.5f, true, R * 2.5f); standing(W.pick); });      // the maps are kept: the shadow of a car under way would stay behind on the road
    took(1);
    parallelFor(int(nCast), [&](int k) { auto& t = casts[size_t(k)]; if (t.ready) return; vec4 q[6]; frustum(t.part, q); auto& W = t.lamp < 0 ? wide[t.map] : round[size_t(k) / 6]; t.list.runs.clear(); for (int i : W.chunk) if (seen(q, chunks[size_t(i)].lo, chunks[size_t(i)].hi, 4)) t.list.runs.add(chunks[size_t(i)]); t.squares = Distant::on(); arrange(t.list, W.pick, q); });
    took(2);
    std::vector<List*> all; for (size_t k = 0; k < nCast; k++) all.push_back(&casts[k].list); all.push_back(&seenList);
    if (gMeter.count) { for (auto* l : all) { size_t n = 0, cars = 0, m = 0; for (auto& d : l->draws) { const size_t q = size_t(pg[d.proto].count[d.lod] / 3) * d.count; n += q; if (world->protos[size_t(d.proto)].vehicle) cars += q, m++; } fprintf(stderr, "%s %zu k in %zu draws (vehicles %zu k in %zu)  ", l == &seenList ? "view" : "shadow", n / 1000, l->draws.size(), cars / 1000, m); } fprintf(stderr, "| %.2f ms\n", (nowSeconds() - t1) * 1000);
        std::vector<std::pair<size_t, std::string>> q; for (auto& d : seenList.draws) q.push_back({size_t(pg[d.proto].count[d.lod] / 3) * d.count, world->protos[d.proto].name + " " + std::to_string(d.lod) + "/" + std::to_string(world->protos[d.proto].nlod) + " x " + std::to_string(d.count)}); std::sort(q.rbegin(), q.rend()); for (size_t k = 0; k < q.size() && k < 24; k++) fprintf(stderr, "%9zu %s\n", q[k].first, q[k].second.c_str()); }
    if (gCan.shares) shareList(seenList); send(all.data(), all.size(), dyn);
    if (static const bool tell = getenv("LISTTIME"); tell) { static double sum = 0; static int n = 0; took(3); sum += nowSeconds() - t1; if (++n % 8 == 0) { size_t d = 0; for (auto* l : all) d += l->draws.size(); fprintf(stderr, "lists: %.2f ms a frame (horizon %.2f, choosing %.2f, shadows %.2f, sending %.2f), %zu passes, %zu draws, %zu picks for the picture\n", sum / 8 * 1000, part[0] / 8 * 1000, part[1] / 8 * 1000, part[2] / 8 * 1000, part[3] / 8 * 1000, all.size(), d, seenList.pick.size()); for (double& p : part) p = 0; sum = 0; } }      // what choosing costs the processor
    if (gMeter.on) gMeter.cull += nowSeconds() - t0, gMeter.cullCpu += cpuSeconds() - c0;
}
int Renderer::sortOf(const Prog* kinds, size_t proto) const { const int k = kindP[proto] & 3, s = kindP[proto] >> 2; return !k && s && kinds == pInst[0] && kinds[3 + s].id ? 3 + s : k; }      // kit parts of one sort have shorter programs than those that mix (matclass.cpp)
void Renderer::drawInst(List& list, Prog* kinds, const std::function<void(Prog&)>& ready) {      // kinds: a program for each kind of thing
    auto& draws = list.draws; int now = -1;
    static bool dbg = getenv("DRAWSTATS"); static const bool all = dbg && !strcmp(getenv("DRAWSTATS"), "all"); if (dbg) { std::vector<std::pair<size_t, std::string>> q; for (auto& d : draws) q.push_back({size_t(pg[d.proto].count[d.lod] / 3) * d.count, world->protos[d.proto].name + " lod " + std::to_string(d.lod) + "/" + std::to_string(world->protos[d.proto].nlod) + " x " + std::to_string(d.count)}); std::sort(q.rbegin(), q.rend()); if (all) fprintf(stderr, "list: %s\n", kinds == pShI ? "shadow" : "view"); for (size_t k = 0; k < q.size() && (all || k < 14); k++) fprintf(stderr, "%9zu %s\n", q[k].first, q[k].second.c_str()); dbg = all; }      // DRAWSTATS=all: every list of every picture
    if (instMap() && !draws.empty()) {
        static bool shut = false; if (!shut) { shut = true; for (GLuint v : {vaoP, vaoQ}) if (v) { glBindVertexArray(v); for (GLuint k = 5; k < 9; k++) glDisableVertexAttribArray(k); } }      // the copies come from the picture
        if (!meshes) glBindVertexArray(kinds == pShI && vaoQ && sw(SW_SLIM) ? vaoQ : vaoP); const uint32_t table = list.table; static std::vector<GLsizei> cnt, many; static std::vector<const void*> from; GLint uf = -1, us = -1; size_t in = ~size_t(0); GLenum type = GL_UNSIGNED_INT; auto slab = [&](const Draw& d) { return meshes ? size_t(Slabs::slabOf(pg[size_t(d.proto)].first[d.lod])) : 0; }; if (gCan.shares) firstCorner(true);
        for (size_t a = 0, b; a < draws.size(); a = b) {
            const int kind = sortOf(kinds, size_t(draws[a].proto)), share = draws[a].share; Prog& p = share < 0 ? kinds[kind] : pShare[1][share]; if (kind + 8 * (share + 1) != now) { now = kind + 8 * (share + 1); glUseProgram(p.id); ready(p); bind(11, GL_TEXTURE_2D, list.buf, p, "uInst"); uf = p.u("uFirst"); us = meshes ? p.u("uSeat") : -1; if (kind == 2) { auto& t = leafTable(); glUniform4fv(p.u("uLeafT"), int(t.size()), &t[0].x); glUniform4uiv(p.u("uSpray"), 14, kSprayQuads[0]); } }
            const size_t s = slab(draws[a]); if (meshes && s != in) { in = s; meshes->bind(s); type = meshes->type(s); }
            const bool tree = world->protos[size_t(draws[a].proto)].tree; tree ? glEnable(GL_CULL_FACE) : glDisable(GL_CULL_FACE); cnt.clear(); many.clear(); from.clear();
            for (b = a; b < draws.size() && sortOf(kinds, size_t(draws[b].proto)) == kind && draws[b].share == share && world->protos[size_t(draws[b].proto)].tree == tree && slab(draws[b]) == s; b++) { auto& d = draws[b]; const GLsizei c = GLsizei(pg[d.proto].count[d.lod]); cnt.push_back(c); many.push_back(GLsizei(d.count)); from.push_back(meshes ? (const void*)(size_t(Slabs::placeOf(pg[d.proto].first[d.lod])) * meshes->size(s)) : (const void*)((size_t(pg[d.proto].first[d.lod]) + (sw(SW_ORDER) ? ordered : 0)) * 4)); stats[1]++; stats[2] += c / 3 * int(d.count); gMeter.draws++; gMeter.tris += long(c / 3) * d.count; }
#ifdef __EMSCRIPTEN__
            if (gCan.multi && kind != 3) { glUniform1i(uf, int(table + a)); glMultiDrawElementsInstancedWEBGL(GL_TRIANGLES, cnt.data(), type, from.data(), many.data(), GLsizei(cnt.size())); continue; }
#endif
            const GLint uc = kind == 3 ? p.u("uCar") : -1; for (size_t k = 0; k < cnt.size(); k++) { auto& d = draws[a + k]; if (uc >= 0) glUniform1i(uc, world->protos[size_t(d.proto)].vehicle); if (us >= 0) { const auto& S = pg[size_t(d.proto)].seat[d.lod]; glUniform4i(us, int(S.s << 28), S.o[0], S.o[1], S.o[2]); } glUniform1i(uf, int(d.first)); glDrawElementsInstanced(GL_TRIANGLES, cnt[k], type, from[k], many[k]); } }
        if (gCan.shares) firstCorner(false); glEnable(GL_CULL_FACE); (void)table; return;
    }
    if (draws.empty()) return; glBindVertexArray(kinds == pShI && vaoQ && sw(SW_SLIM) ? vaoQ : vaoP); glBindBuffer(GL_ARRAY_BUFFER, list.buf); GLint uc = -1; int cull = 1; glEnable(GL_CULL_FACE);
    for (auto& d : draws) { size_t o = size_t(d.first) * 40; auto& P = world->protos[d.proto]; const int kind = sortOf(kinds, size_t(d.proto)); if (kind != now) { now = kind; load::pump(); Prog& p = kinds[kind]; glUseProgram(p.id); ready(p); uc = kind == 3 ? p.u("uCar") : -1; if (kind == 2) { auto& t = leafTable(); glUniform4fv(p.u("uLeafT"), int(t.size()), &t[0].x); glUniform4uiv(p.u("uSpray"), 14, kSprayQuads[0]); } } if (uc >= 0) glUniform1i(uc, P.vehicle); int wc = P.tree; if (wc != cull) { wc ? glEnable(GL_CULL_FACE) : glDisable(GL_CULL_FACE); cull = wc; } glVertexAttribPointer(5, 4, GL_FLOAT, 0, 40, (void*)o); glVertexAttribPointer(6, 4, GL_FLOAT, 0, 40, (void*)(o + 16)); glVertexAttribPointer(7, 4, GL_UNSIGNED_BYTE, 1, 40, (void*)(o + 32)); glVertexAttribPointer(8, 4, GL_UNSIGNED_BYTE, 1, 40, (void*)(o + 36)); glDrawElementsInstanced(GL_TRIANGLES, int(pg[d.proto].count[d.lod]), GL_UNSIGNED_INT, (void*)((size_t(pg[d.proto].first[d.lod]) + (sw(SW_ORDER) ? ordered : 0)) * 4), int(d.count)); stats[1]++; stats[2] += int(pg[d.proto].count[d.lod] / 3 * d.count); gMeter.draws++; gMeter.tris += long(pg[d.proto].count[d.lod] / 3) * d.count; }
    if (!cull) glEnable(GL_CULL_FACE);
}
