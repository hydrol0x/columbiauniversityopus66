// See plants.h. The file holds, for each model that is made of leaf cards, up to three lighter versions, for eyes to which a pixel is 5, 12 and 30 centimetres wide there. They consist of the same cards with the same numbers, so
// that the shaders do with them what they do near by: every leaf turns, falls and is snowed on as ever. A folded card becomes a flat one, the dark body inside is thinned, and of cards smaller than some pixels a part stands for all,
// taken evenly from all over the crown and larger by what the others covered.
#include "plants.h"
#include "cook.h"
#include "lists.h"
#include "quality.h"
#include "render.h"
#include "sight.h"
#include "switches.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <unordered_map>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
struct Plants::All {
    struct Model { std::string name; uint32_t first[3] = {0, 0, 0}, count[3] = {0, 0, 0}; int32_t from = 0 /* the first step that saves anything */; void ark(Ark& a) { a.one(name); a.raw(first, 12); a.raw(count, 12); a.one(from); } }; bool there = false; std::vector<int> of /* prototype: its model, or -1 */; std::vector<uint32_t> mine /* the prototypes that have one */; std::vector<Model> model; std::vector<Renderer::PG> pg; std::unique_ptr<Slabs> slabs; Renderer::Copies dyn; Renderer::List list; float from[3] = {1e9f, 1e9f, 1e9f}, bias = 1; std::string later; };
static Plants::All L; static const float PIXEL[3] = {.05f, .12f, .30f}; static const uint32_t MARK = 0x544E4C50, VERSION = 1;
static bool here([[maybe_unused]] const std::string& f) {      // in a browser the page brings a file when it is first asked for (web/loader.js)
#ifdef __EMSCRIPTEN__
    return EM_ASM_INT({ return Module.has(UTF8ToString($0)) ? 1 : 0; }, f.c_str());
#else
    return true;
#endif
}
bool Plants::load(Renderer& r, const std::string& file) {
    L.there = false; L.later.clear(); if (r.web && !here(file)) { L.later = file; return false; }      /* nobody waits for it at the start: look() asks again */ Ark a; a.out = false; if (!readFile(file, a.d)) return false; uint32_t mark = 0, version = 0, nv = 0; a(mark, version); if (mark != MARK || version != VERSION) { fprintf(stderr, "%s: not a file of lighter plants of this version\n", file.c_str()); return false; }
    a(L.model, nv); std::vector<Vtx> v(nv); std::vector<uint32_t> i; if (nv) a.corners(v.data(), nv, 1024, 4096, true); a.triangles(i); if (!a.good) { fprintf(stderr, "%s is damaged\n", file.c_str()); return false; }
    if (L.slabs) L.slabs->clear(); else L.slabs = std::make_unique<Slabs>(Slabs::THINGS, 65536, 131072, 0); std::vector<uint32_t> to(nv, ~0u), t; std::vector<Vtx> q; Slabs::Mesh mesh; L.of.assign(r.pg.size(), -1); L.mine.clear(); L.pg.assign(r.pg.size(), {}); size_t met = 0;
    for (size_t k = 0; k < L.model.size(); k++) if (auto it = r.world->protoId.find(L.model[k].name); it != r.world->protoId.end() && size_t(it->second) < r.pg.size()) {
        const size_t p = size_t(it->second); auto &M = L.model[k]; auto& G = L.pg[p]; L.of[p] = int(k); L.mine.push_back(uint32_t(p)); met++;
        for (int l = 0; l < 3; l++) { if (!M.count[l] || size_t(M.first[l]) + M.count[l] > i.size()) continue; q.clear(); t.clear(); for (uint32_t j = M.first[l]; j < M.first[l] + M.count[l]; j++) { const uint32_t c = i[j]; if (c >= nv) return false; if (to[c] == ~0u) to[c] = uint32_t(q.size()), q.push_back(v[c]); t.push_back(to[c]); } for (uint32_t j = M.first[l]; j < M.first[l] + M.count[l]; j++) to[i[j]] = ~0u;
            Slabs::things(q.data(), q.size(), mesh); Slabs::Spot at; if (!L.slabs->put(at, mesh, t.data(), uint32_t(t.size()))) return false; G.first[l] = at.at; G.count[l] = at.ni; G.seat[l] = mesh.seat; } }
    fprintf(stderr, "lighter plants: %zu of %zu models, %.1f MB on the card\n", met, L.model.size(), double(L.slabs->bytes) * 1e-6); return L.there = true;
}
bool Plants::on() { return L.there && sw(SW_PLANTS); }
void Plants::look(Renderer& r, const Camera& c) {      // how wide a pixel is a metre away: from there on each version looks like the model
    if (!L.later.empty() && r.frameNo % 30 == 7) { const std::string f = L.later; load(r, f); }
    L.bias = c.fov / 62; const float wide = 2 * std::tan(c.fov * PI / 360) / float(std::max(1, r.hh)); static const float asked = getenv("VRPLANTS") ? std::max(.1f, float(atof(getenv("VRPLANTS")))) : .8f;
    // In a headset a pixel is as wide at 24 m as on a screen at 40, and there every hedge is drawn twice: nothing holds the first step back there, and each comes a fifth sooner still. Within 15 m the plants stay as they are. VRPLANTS=1: just where a pixel is as wide as the step was made for
    const float least = gDirect ? 17.f : 40.f, by = gDirect ? asked : 1.f; for (int s = 0; s < 3; s++) L.from[s] = on() && !r.idPass ? std::max(least, PIXEL[s] / wide * by) : 1e9f;
}
float Plants::from(uint32_t k) { return on() && k < L.of.size() && L.of[k] >= 0 ? L.from[L.model[size_t(L.of[k])].from] * L.bias : 1e9f; }
// their finest twigs over the lit picture, from the list that draw() has made for this picture
void Plants::veil(Renderer& r, const Camera& c) { if (!r.veiled /* a ready campus has no haze of twigs and no list of them (hasTwigs) */ || r.idPass || !on() || L.from[0] > 1e8f || L.list.pick.empty()) return; r.pg.swap(L.pg); Slabs* const was = r.meshes; r.meshes = L.slabs.get(); r.sortTwigs(L.list, c); r.drawVeil(L.list, c); r.meshes = was; r.pg.swap(L.pg); }
void Plants::draw(Renderer& r, const vec4 pl[6], const Camera& c) {
    if (!on() || L.from[0] > 1e8f) return; const vec3 eye = r.pair.on ? r.pair.at : c.p; /* as choose() is asked: from one place, or a plant would be in neither list */ const bool ask = Sight::known(); auto& W = *r.world; auto& out = L.list.pick; static int at = -1; const bool same = r.twice(at); if (!same) out.clear();
    if (!same) for (uint32_t k : L.mine) {
        const auto& G = r.pg[k]; const auto& P = W.protos[k]; const float reach = P.dist[P.nlod - 1]; if (!r.live[k] || (P.day && !r.showDay()) || (P.fair && r.showDay()) || (P.eve && !r.festoon()) || !r.crowns || (r.crowns > 1 && (P.radius > 2.f) != (r.crowns == 2)) || boxDist(eye, G.lo, G.hi) > reach || !seen(pl, G.lo, G.hi)) continue; const int least = L.model[size_t(L.of[k])].from;
        for (size_t e = 0; e < G.r.size(); e++) {
            const auto& g = G.r[e]; if (!(e & 15) && e / 16 < G.rows.size()) { const auto& q = G.rows[e / 16]; if (boxDist(eye, q.lo, q.hi) > reach || !seen(pl, q.lo, q.hi) || (r.occOn && r.occ.hidden(q.lo, q.hi))) { e = q.end - 1; continue; } }
            const float near = boxDist(eye, g.lo, g.hi); if (!g.on || near <= L.from[least] || near > reach || (ask && !Sight::group(k, uint32_t(e))) || !seen(pl, g.lo, g.hi) || (r.occOn && r.occ.hidden(g.lo, g.hi))) continue;      // the group changes hands as a whole (Renderer::choose), and goes as far as the full world shows it
            for (uint32_t j = g.first; j < g.first + g.on; j++) {      // from then on each plant for itself, one a little sooner than another
                const Inst& i = W.inst[k][j]; const float e1 = length(i.p - eye) * (.88f + .12f * hashf(int(i.p.x * 16), int(i.p.y * 16))); const int l = std::max(least, e1 > L.from[2] ? 2 : e1 > L.from[1] ? 1 : 0); if (!L.pg[k].count[l]) continue; if (!out.empty() && out.back().r == &g && out.back().lod == l && out.back().first + out.back().n == j) out.back().n++; else out.push_back({k, l, &g, j, 1}); } } }
    const bool two = r.pair.two; if (two) { static std::vector<Renderer::Pick> both; if (!same) both = out; vec4 own[6]; frustum(r.F.curVP, own); r.forEye(both, own, out); }      // before the lighter versions take their place in pg: the boxes of the copies are known there only
    if (out.empty()) return; r.pg.swap(L.pg); Slabs* const was = r.meshes; r.meshes = L.slabs.get(); if (two || !same) { r.arrange(L.list, out, nullptr); Renderer::List* one = &L.list; r.send(&one, 1, L.dyn); } r.drawInst(L.list, r.pInst[0], [&](Renderer::Prog& p) { r.surface(p, c); }); r.meshes = was; r.pg.swap(L.pg);      // the same lists and programs, only other meshes
}
#ifndef __EMSCRIPTEN__
#include "lookalike.h"
#include "player.h"
#include "meshoptimizer/meshoptimizer.h"
int plantsMake(int argc, char** argv) { return Plants::make(argc, argv); }
int Plants::make(int argc, char** argv) {
    if (argc < 4) { fprintf(stderr, "--plants DIR3 OUT\n"); return 1; } World& w = *new World; Player& me = *new Player; Renderer& r = *new Renderer; Full f; if (!readFull(argv[2], w, me, r, "thing_", f, nullptr, [&](size_t k, int l) { return r.kindOf(k) == 2 && l == w.protos[k].nlod - 1; })) return 1;
    std::vector<All::Model> model; std::vector<Vtx> V; std::vector<uint32_t> I; double was = 0, is[3] = {}; size_t cards = 0;
    for (size_t k = 0; k < w.protos.size(); k++) {
        const Proto& P = w.protos[k]; const auto& G = r.pg[k]; if (r.kindOf(k) != 2 || w.inst[k].empty() || P.body > 0 || P.vehicle || P.dist[P.nlod - 1] < 60) continue; auto is1 = [&](const char* s) { return P.name.rfind(s, 0) == 0; }; if (is1("wind_") || is1("fall_") || is1("litter_") || is1("leaf_drift")) continue; const int last = P.nlod - 1; if (last < 0 || G.count[last] < 90) continue;
        std::unordered_map<uint32_t, uint32_t> id; std::vector<Vtx> v; std::vector<uint32_t> i; bool coded = false; for (uint32_t j = 0; j < G.count[last]; j++) { const uint32_t c = f.i[G.first[last] + j]; auto q = id.emplace(c, uint32_t(v.size())); if (q.second) v.push_back(f.v[c]), coded |= std::fabs(v.back().v) > 1e6f || std::fabs(v.back().u) > 1e6f; i.push_back(q.first->second); } if (coded) continue;      // sprays of trees turn towards the eye: their far crowns have versions of their own (trees.cpp)
        std::vector<uint32_t> up(v.size()); for (size_t j = 0; j < up.size(); j++) up[j] = uint32_t(j); auto root = [&](uint32_t x) { while (up[x] != x) x = up[x] = up[up[x]]; return x; }; for (size_t t = 0; t < i.size(); t += 3) { up[root(i[t])] = root(i[t + 1]); up[root(i[t])] = root(i[t + 2]); }
        struct Piece { std::vector<uint32_t> t; vec3 mid{0, 0, 0}; float size = 0; uint64_t key = 0; }; std::unordered_map<uint32_t, size_t> at; std::vector<Piece> pc; for (size_t t = 0; t < i.size(); t += 3) { auto q = at.emplace(root(i[t]), pc.size()); if (q.second) pc.emplace_back(); auto& o = pc[q.first->second].t; o.insert(o.end(), &i[t], &i[t] + 3); }
        std::vector<Piece> body, card; double wide = 0; vec3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f}; for (auto& q : v) lo = vmin(lo, q.p), hi = vmax(hi, q.p); auto spread = [](uint32_t x) { uint64_t y = x & 1023; y = (y | y << 16) & 0x30000ff; y = (y | y << 8) & 0x300f00f; y = (y | y << 4) & 0x30c30c3; return (y | y << 2) & 0x9249249; };
        for (auto& p : pc) { if (p.t.size() > 24) { body.push_back(p); continue; } vec3 a{1e9f, 1e9f, 1e9f}, b{-1e9f, -1e9f, -1e9f}; for (uint32_t q : p.t) a = vmin(a, v[q].p), b = vmax(b, v[q].p), p.mid += v[q].p * (1 / float(p.t.size())); p.size = length(b - a) * .75f; wide += p.size; const vec3 u = (p.mid - lo) * (1023 / std::max(.01f, std::max({hi.x - lo.x, hi.y - lo.y, hi.z - lo.z}))); const Vtx& c = v[p.t[0]]; p.key = uint64_t(c.mat == 41 && c.v > .5f) << 40 | uint64_t(c.mat) << 32 | (c.mat == 41 ? uint64_t(c.ex[0] >> 6) << 30 : 0) | spread(uint32_t(u.x)) | spread(uint32_t(u.y)) << 1 | spread(uint32_t(u.z)) << 2; card.push_back(p); }
        if (card.size() < 8) continue; wide /= double(card.size()); std::sort(card.begin(), card.end(), [](const Piece& a, const Piece& b) { return a.key != b.key ? a.key < b.key : a.t[0] < b.t[0]; }); All::Model M; M.name = P.name; uint32_t had = uint32_t(i.size());
        for (int s = 0; s < 3; s++) {
            const float px = PIXEL[s], grown = std::clamp(3.f * px / float(wide), 1.f, 2.2f), share = 1 / (grown * grown); std::vector<Vtx> ov; std::vector<uint32_t> oi; auto put = [&](const Vtx& q) { ov.push_back(q); return uint32_t(ov.size() - 1); };
            for (auto& b : body) { std::vector<uint32_t> t(b.t.size()); t.resize(meshopt_simplify(t.data(), b.t.data(), b.t.size(), &v[0].p.x, v.size(), sizeof(Vtx), 0, px * .45f, meshopt_SimplifyErrorAbsolute | meshopt_SimplifySparse, nullptr)); std::unordered_map<uint32_t, uint32_t> n; for (uint32_t q : t) { auto e = n.emplace(q, 0); if (e.second) e.first->second = put(v[q]); oi.push_back(e.first->second); } }
            float sum = hashf(int(k), s) * share; for (auto& c : card) {
                sum += share; if (sum < 1) continue; sum -= 1; std::vector<uint32_t> u = c.t; std::sort(u.begin(), u.end()); u.erase(std::unique(u.begin(), u.end()), u.end()); auto large = [&](Vtx q) { q.p = c.mid + (q.p - c.mid) * grown; return q; };
                uint32_t hub = ~0u; if (c.t.size() == 12 && u.size() == 5) for (uint32_t q : u) { int n = 0; for (uint32_t x : c.t) n += x == q; if (n == 4) hub = q; }
                if (hub != ~0u) {      // a low roof over four corners: flat, at the mean of its height, colour and light
                    const Vtx& h = v[hub]; vec3 rim{0, 0, 0}; for (uint32_t q : u) if (q != hub) rim += v[q].p * .25f; const vec3 lift = (h.p - rim) * (1 / 3.f); std::unordered_map<uint32_t, uint32_t> n; for (uint32_t q : u) if (q != hub) { Vtx x = v[q]; x.p += lift; auto mean = [](uint8_t a, uint8_t b) { return uint8_t((int(a) + 2 * int(b) + 1) / 3); }; for (int e = 0; e < 3; e++) x.c[e] = mean(h.c[e], x.c[e]); x.ex[2] = mean(h.ex[2], x.ex[2]); x.n = packN(normalize(unpackN(h.n) + unpackN(x.n) * 2)) & 0x3fffffffu; n[q] = put(large(x)); }
                    std::vector<uint32_t> ring; { std::unordered_map<uint32_t, uint32_t> next; for (size_t t = 0; t < 12; t += 3) { size_t e = 0; while (c.t[t + e] != hub) e++; next[c.t[t + (e + 1) % 3]] = c.t[t + (e + 2) % 3]; } uint32_t q = next.begin()->first; for (int e = 0; e < 4; e++) ring.push_back(q), q = next.count(q) ? next[q] : q; } for (uint32_t e : {0u, 1u, 2u, 0u, 2u, 3u}) oi.push_back(n[ring[e]]); continue; }
                std::vector<uint32_t> t = c.t; if (t.size() > 6) { t.resize(meshopt_simplify(t.data(), c.t.data(), c.t.size(), &v[0].p.x, v.size(), sizeof(Vtx), 0, px * .35f, meshopt_SimplifyErrorAbsolute | meshopt_SimplifySparse, nullptr)); if (t.empty()) t = c.t; }
                std::unordered_map<uint32_t, uint32_t> n; for (uint32_t q : t) { auto e = n.emplace(q, 0); if (e.second) e.first->second = put(large(v[q])); oi.push_back(e.first->second); } }
            if (s == M.from && double(oi.size()) > .8 * had) { M.from++; continue; } M.first[s] = uint32_t(I.size()); M.count[s] = uint32_t(oi.size()); for (uint32_t q : oi) I.push_back(q + uint32_t(V.size())); V.insert(V.end(), ov.begin(), ov.end()); is[s] += double(oi.size() / 3) * double(w.inst[k].size()); }
        if (M.from > 2) continue; was += double(had / 3) * double(w.inst[k].size()); cards += card.size(); if (getenv("PLANTTELL")) fprintf(stderr, "%-26s %5zu copies, %4u triangles -> %u %u %u, cards %.2f m\n", P.name.c_str(), w.inst[k].size(), had / 3, M.count[0] / 3, M.count[1] / 3, M.count[2] / 3, wide); model.push_back(M); }
    // only what is still asked for, in the order in which it is asked for
    { std::vector<uint32_t> li; for (auto& M : model) for (int s = 0; s < 3; s++) { const uint32_t f1 = uint32_t(li.size()); li.insert(li.end(), I.begin() + M.first[s], I.begin() + M.first[s] + M.count[s]); M.first[s] = f1; } std::vector<uint32_t> map(V.size()); const size_t n = meshopt_optimizeVertexFetchRemap(map.data(), li.data(), li.size(), V.size()); meshopt_remapIndexBuffer(li.data(), li.data(), li.size(), map.data()); std::vector<Vtx> o(n); meshopt_remapVertexBuffer(o.data(), V.data(), V.size(), sizeof(Vtx), map.data()); V.swap(o); I.swap(li); }
    Ark a; uint32_t mark = MARK, version = VERSION, nv = uint32_t(V.size()); a(mark, version, model, nv); if (nv) a.corners(V.data(), nv, 1024, 4096, true); a.triangles(I); const std::string to = std::string(argv[3]) + "/plants.blk"; FILE* o = fopen(to.c_str(), "wb"); if (!o || fwrite(a.d.data(), 1, a.d.size(), o) != a.d.size() || fclose(o)) { fprintf(stderr, "%s could not be written\n", to.c_str()); return 1; }
    fprintf(stderr, "plants: %zu models of %zu cards; all copies %.1f M triangles -> %.1f %.1f %.1f M; %zu corners, %zu triangles, %.1f MB\n", model.size(), cards, was * 1e-6, is[0] * 1e-6, is[1] * 1e-6, is[2] * 1e-6, V.size(), I.size() / 3, double(a.d.size()) * 1e-6); return 0;
}
#endif
