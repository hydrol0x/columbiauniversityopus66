// The world of a cooked campus (cook.cpp) as far as it is needed. Telephones have not the memory for all of it, and nobody wants to wait for the far end of the neighbourhood before he may walk. Where the full version of a square gives
// way to a lighter one the corners it shares with others are where they were: nothing opens between them.
#include "cook.h"
#include "lists.h"
#include "matclass.h"
#include "quality.h"
#include "render.h"
#include "sight.h"
#include "switches.h"
#include <algorithm>
#include <unordered_map>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
void pieceArk(Ark& a, int shelf, std::vector<Vtx>& v, std::vector<uint64_t>& e, std::vector<uint32_t>& i);
struct Rooms { size_t things, squares; };      // megabytes
static const Rooms ROOM[3] = {{140, 110}, {260, 260}, {460, 520}};      // beyond them goes what is not needed at once
void Near::ark(Ark& a) { a(square, reach, thing, pack, serves); }
// A cell shows its full version, or the light one, or nothing: then a far square stands there
template <class C> static void showCell(const Near& N, C& cells, size_t c) { const int f = N.full[c], l = N.light[c], s = f >= 0 && N.have[0][size_t(f)] ? f : l >= 0 && N.have[0][size_t(l)] ? l : -1; cells[c].first = s < 0 ? 0 : N.square[size_t(s)].from; cells[c].last = s < 0 ? 0 : N.square[size_t(s)].to; }
// At each distance the version that was made for it; until it has come the next coarser one, or else a finer one; and where nothing is there yet, a tree seen from afar
template <class G> static void showThing(const Near& N, G& pg, const std::vector<Slabs::Spot>& at, const std::vector<Slabs::Seat>& seat, size_t k) {
    static const int TURN[3][3] = {{0, 1, 2}, {1, 2, 0}, {2, 1, 0}}; for (size_t l = 0; l < 3; l++) {
        pg[k].count[l] = 0; if (N.serves[k * 3 + l] < 0) continue; int t = -1; for (int q : TURN[l]) if (const int s = N.serves[k * 3 + size_t(q)]; s >= 0 && N.have[1][size_t(s)]) { t = s; break; }
        if (const int f = N.stands[k]; t < 0 && f >= 0) for (size_t q = 0; q < 3 && t < 0; q++) if (const int s = N.serves[size_t(f) * 3 + q]; s >= 0 && N.have[1][size_t(s)]) t = s;
        if (t >= 0) pg[k].first[l] = at[size_t(t)].at, pg[k].count[l] = at[size_t(t)].ni, pg[k].seat[l] = seat[size_t(t)]; } }
void Renderer::arrive(bool shades) {      // shades: the maps of sun and lamps are drawn anew
    if (shades) { if (sw(SW_KEPT)) spoil(); else shKey = -1; std::fill(shade.stale.begin(), shade.stale.end(), uint8_t(1)); }
    auto& N = nearby; if (N.none()) return; if (N.have[0].size() != N.square.size() || N.have[1].size() != N.thing.size() || N.full.size() != cells.size()) {
        N.have[0].assign(N.square.size(), 0); N.have[1].assign(N.thing.size(), 0); nearAt[0].assign(N.square.size(), {}); nearAt[1].assign(N.thing.size(), {}); seats.assign(N.thing.size(), {}); N.full.assign(cells.size(), -1); N.light = N.full; for (size_t k = 0; k < N.square.size(); k++) (N.square[k].light ? N.light : N.full)[size_t(N.square[k].cell)] = int(k);
        N.stands.assign(pg.size(), -1); N.leads = N.stands; for (size_t k = 0; k < pg.size(); k++) for (auto& q : {std::pair<const char*, const char*>{"tree_", "trefar_"}, {"leaf_", "leaffar_"}, {"twig_", "twigfar_"}}) if (const std::string& n = world->protos[k].name; n.rfind(q.first, 0) == 0) if (auto it = world->protoId.find(q.second + n.substr(strlen(q.first))); it != world->protoId.end()) N.stands[k] = it->second, N.leads[size_t(it->second)] = int(k);
        N.heavy.clear(); for (size_t k = 0; k < pg.size(); k++) for (int l = 0; l < 3; l++) if (const int s = N.serves[k * 3 + size_t(l)]; s >= 0 && !N.thing[size_t(s)].always) { N.heavy.push_back(int(k)); break; } }
    for (size_t c = 0; c < cells.size(); c++) showCell(N, cells, c); for (size_t k = 0; k < pg.size(); k++) showThing(N, pg, nearAt[1], seats, k);
}
// Metres from the eye until each piece is needed; below zero: it is. A version of a thing is needed where its distance lies between those at which it takes over and at which it gives way (Renderer::choose), and for the shadow maps where the
// thing stands in the square of a map that asks for this version (Renderer::casters)
void Renderer::askNearby(vec3 eye) {
    auto& N = nearby; const float up = 1e9f; N.away[0].resize(N.square.size()); for (size_t k = 0; k < N.square.size(); k++) { const auto& s = N.square[k]; if (s.light) { N.away[0][k] = s.gate ? -100.f : 0.f; continue; } const auto& c = cells[size_t(s.cell)]; const float x = std::max(0.f, std::max(c.lo.x - eye.x, eye.x - c.hi.x)), y = std::max(0.f, std::max(c.lo.y - eye.y, eye.y - c.hi.y)); N.away[0][k] = std::sqrt(x * x + y * y) - N.reach; }
    auto& A = N.away[1]; A.resize(N.thing.size()); for (size_t t = 0; t < A.size(); t++) A[t] = N.thing[t].always ? N.thing[t].gate ? -100.f : 0.f : up; const bool sun = look.sun.x > 0 && sw(SW_KEPT); const mat4 v = lookDir(eye, sunDirOf(look) * -1.f, {0, 0, 1}); const float by = instRange * gQ.detail * Sight::reach();
    parallelFor(int(N.heavy.size()), [&](int h) {
        const size_t k = size_t(N.heavy[size_t(h)]); const PG& G = pg[k]; const Proto& P = world->protos[k]; if ((k < live.size() && !live[k]) || (P.day && !showDay()) || (P.fair && showDay()) || (P.eve && !festoon())) return; float need[3] = {up, up, up}, lo[3], hi[3]; int cast[KEPT]; const float fine = std::max(1.f, lodPx);
        for (int l = 0; l < 3; l++) { hi[l] = l >= P.nlod ? -1.f : P.dist[l] * by / (l < P.nlod - 1 ? fine : 1.f); lo[l] = l ? hi[l - 1] : 0; } const float last = P.dist[std::max(0, P.nlod - 1)] * by; for (int c = 0; c < KEPT; c++) cast[c] = sun ? castVersion(k, c) : -1;
        auto at = [&](float d) { for (int l = 0; l < P.nlod; l++) need[l] = std::min(need[l], std::max(lo[l] * .8f - d, d - hi[l])); };      // .8: a wide view counts every metre for more (Camera::fov)
        for (auto& r : G.r) { if (!r.on) continue; const float d = boxDist(eye, r.lo, r.hi); if (d < last + 60) { at(d); if (r.on > 1 || P.body > 0) for (uint32_t j = r.first; j < r.first + r.on; j++) { const Inst& i = world->inst[k][j]; at(std::max(0.f, length(i.p - eye) - (P.body > 0 ? P.body * i.scale : reach(k, i)))); } }
            if (sun) { const vec3 m = (r.lo + r.hi) * .5f; const vec4 q = v * vec4{m.x, m.y, m.z, 1}; const float R = length(r.hi - r.lo) * .5f, w = std::max(std::fabs(q.x), std::fabs(q.y)) - R; int as = 0; while (as < P.nlod - 1 && d > hi[as]) as++; for (int c = 0; c < KEPT; c++) if (cast[c] >= 0) { float& x = need[std::max(cast[c], as)]; x = std::min(x, w - mapSide(c) * 1.06f); } } }      // no finer than the eye would see it from here: a tree far off may throw its shadow to one's feet at sunset, softened by the way
        for (int l = 0; l < 3; l++) if (const int t = N.serves[k * 3 + size_t(l)]; t >= 0 && !N.thing[size_t(t)].always) A[size_t(t)] = std::min(A[size_t(t)], need[l]); }, 16);
    if (!N.lent.empty()) { const double now = nowSeconds(); bool any = false; for (size_t t = 0; t < A.size(); t++) if (N.lent[t] > now) A[t] = std::min(A[t], -1.f), any = true; if (!any) N.lent.clear(); }
}
// What glass fronts mirror is drawn from other places (pictures.cpp): asks for the things that stand there, in the version for their distance but not the finest, where there is another; true: they are there
bool Renderer::lend(const Camera& c, const vec4 pl[6], bool atOnce) {
    auto& N = nearby; if (N.none() || !stock) return true; if (N.have[1].size() != N.thing.size()) arrive(); auto& A = N.away[1]; if (A.size() != N.thing.size()) return true; if (N.lent.empty()) N.lent.assign(N.thing.size(), 0); const double until = nowSeconds() + 6; bool all = true; const float by = instRange * gQ.detail;
    for (int k1 : N.heavy) { const size_t k = size_t(k1); const auto& P = world->protos[k]; const auto& G = pg[k]; if (!live[k] || (P.day && !showDay()) || (P.fair && showDay()) || (P.eve && !festoon()) || !seen(pl, G.lo, G.hi)) continue;
        for (auto& r : G.r) { const float d = boxDist(c.p, r.lo, r.hi) * c.fov / 62; if (!r.on || d > P.dist[P.nlod - 1] * by || !seen(pl, r.lo, r.hi) || (occOn && occ.hidden(r.lo, r.hi))) continue; int l = 0; while (l < P.nlod - 1 && d * lodPx > P.dist[l] * by) l++; if (!l && P.nlod > 1 && N.serves[k * 3 + 1] >= 0) l = 1; const int t = N.serves[k * 3 + size_t(l)]; if (t < 0 || !N.thing[size_t(t)].ni) continue; N.lent[size_t(t)] = until; A[size_t(t)] = std::min(A[size_t(t)], -1.f); all &= N.have[1][size_t(t)] != 0; } }
    if (!all && atOnce) { bringThings(c.p, 1 << 20); return true; } return all;
}
// The triangles of a square, piece by piece in the order of their classes (matclass.cpp), so that near by each kind of surface has its own short program: a: the first of its pieces, b: the one after the last. Within a class they keep their
// order, for what is drawn later lies on top. The parts begin where they lie among the triangles of the square.
void Renderer::sortSquare(size_t a, size_t b, const std::vector<Vtx>& v, const std::vector<uint64_t>& e, std::vector<uint32_t>& i) {
    const std::vector<uint8_t> c = classLater(v, e, i, 0); std::vector<uint32_t> o; o.reserve(i.size()); size_t t = 0; if (parts.empty()) parts.push_back({0, 0, uint8_t(NCLASS - 1)});
    for (size_t k = a; k < b && k < chunks.size(); k++) {
        auto& q = chunks[k]; const size_t n = q.count / 3; size_t many[64] = {}; for (size_t j = t; j < t + n; j++) many[c[j] & 63]++; int kinds = 0; for (size_t m : many) kinds += m > 0; if (partRoom.size() < chunks.size()) partRoom.resize(chunks.size(), 0); if (partRoom[k] < kinds) { q.part = uint32_t(parts.size()); partRoom[k] = uint8_t(kinds); parts.resize(parts.size() + size_t(kinds)); }      // their places in the list stay for the next time
        q.parts = 0; for (int m = 0; m < 64; m++) if (many[m]) { parts[q.part + q.parts++] = {uint32_t(o.size()), uint32_t(many[m] * 3), uint8_t(m)}; for (size_t j = t; j < t + n; j++) if ((c[j] & 63) == m) o.insert(o.end(), &i[j * 3], &i[j * 3] + 3); } t += n; }
    i.swap(o);
}
static bool here([[maybe_unused]] const std::string& f) {      // in a browser the page brings a file when it is first asked for (web/loader.js)
#ifdef __EMSCRIPTEN__
    return EM_ASM_INT({ return Module.has(UTF8ToString($0)) ? 1 : 0; }, f.c_str());
#else
    return true;
#endif
}
// A version has come or gone: its model shows another one, and so does the one that this stands in for
void Renderer::shown(size_t k) { showThing(nearby, pg, nearAt[1], seats, k); if (const int q = nearby.leads[k]; q >= 0) showThing(nearby, pg, nearAt[1], seats, size_t(q)); }
void Renderer::letGo(int s, size_t k) {
    auto& N = nearby; if (!N.have[s][k]) return; N.have[s][k] = 0; (s ? stock : squares)->drop(nearAt[s][k]); if (!s) showCell(N, cells, size_t(N.square[k].cell)); else shown(size_t(N.thing[k].k)); }
// Brings at most so many files; true: all that is needed at once is there
bool Renderer::stepNearby(vec3 eye, int most) {
    auto& N = nearby; if (N.none() || !stock) return true; if (N.have[1].size() != N.thing.size()) arrive();
    static vec3 was{1e9f, 0, 0}; static bool lit = false; static long groupsWere = -1; static float dayWas = -9, rangeWas = 0; static double then = 0; static vec3 sunWas{0, 0, 0}; const vec3 sun = sunDirOf(look); if (length(eye - was) > 2 || groupsWere != grouped || dayWas != dayShown || lit != festoon() || rangeWas != gQ.detail || dot(sun, sunWas) < .9996f || nowSeconds() - then > 4) { was = eye; lit = festoon(); groupsWere = grouped; dayWas = dayShown; rangeWas = gQ.detail; sunWas = sun; then = nowSeconds(); askNearby(eye); }
    bool all = true; const std::string dir = N.dir.empty() ? std::string("cooked/") : N.dir; static std::vector<std::pair<float, int>> want; Slabs::Mesh mesh; std::vector<Vtx> v; std::vector<uint64_t> e; std::vector<uint32_t> i;
    // what has been left far behind goes at once, what may be wanted again soon when room is short, the farthest first
    for (int s = 0; s < 2; s++) { const auto& D = N.away[s]; auto& S = *(s ? stock : squares); const size_t room = (s ? ROOM[tierNow()].things : ROOM[tierNow()].squares) << 20; const float far = s ? 24.f : 60.f; int who = -1; float gone = Near::MORE[s] + 2; for (size_t k = 0; k < D.size(); k++) if (N.have[s][k]) { if (D[k] > far) letGo(s, k); else if (D[k] > gone) gone = D[k], who = int(k); } if (S.bytes > room && who >= 0) letGo(s, size_t(who)); }
    {   // squares
        const auto& D = N.away[0]; want.clear(); for (size_t k = 0; k < D.size(); k++) if (!N.have[0][k] && D[k] < Near::MORE[0] && N.square[k].ni) want.push_back({D[k], int(k)}); std::sort(want.begin(), want.end());
        for (auto& w : want) {
            const size_t k = size_t(w.second); auto& q = N.square[k]; const std::string f = dir + Near::name(0, k); const bool must = w.first < -12; if (!here(f)) { all &= !must; continue; } if (most-- <= 0) return all && !must;
            Ark a; a.out = false; a.tier = webTier; v.clear(); e.clear(); i.clear(); if (readFile(f, a.d)) pieceArk(a, 0, v, e, i); if (!a.good || v.size() != q.nv || i.size() != q.ni) { fprintf(stderr, "%s is missing or damaged\n", f.c_str()); q.ni = 0; continue; }
            sortSquare(size_t(q.from), size_t(q.to), v, e, i); Slabs::squares(v.data(), v.size(), mesh); mesh.sides = e.size() == v.size() ? e.data() : nullptr; auto& at = nearAt[0][k]; if (!squares->put(at, mesh, i.data(), uint32_t(i.size()))) { fprintf(stderr, "no room for a square\n"); return true; }
            uint32_t to = at.at; for (int c = q.from; c < q.to; c++) { auto& h = chunks[size_t(c)]; for (uint32_t p = h.part; p < h.part + h.parts; p++) parts[p].first += at.at; h.first = to; to += h.count; } N.have[0][k] = 1; showCell(N, cells, size_t(q.cell)); auto& C = cells[size_t(q.cell)]; spoil(C.lo, C.hi); lampsAnew(C.lo, C.hi); /* its shadows were those of the light version, or of the far one */ } }
    return bringThings(eye, most) && all;
}
// Things: a pack is opened once for all of it that is wanted now or in a while
bool Renderer::bringThings(vec3 eye, int most) {
    {
        auto& N = nearby; bool all = true; const std::string dir = N.dir.empty() ? std::string("cooked/") : N.dir; static std::vector<std::pair<float, int>> want; Slabs::Mesh mesh; std::vector<Vtx> v; std::vector<uint64_t> e; std::vector<uint32_t> i; const auto& D = N.away[1]; static std::vector<float> first; static std::vector<uint8_t> bare; first.assign(N.pack.size(), 1e9f); bare.assign(N.pack.size(), 0); for (size_t t = 0; t < D.size(); t++) if (const auto& T = N.thing[t]; !N.have[1][t] && T.ni) { float& x = first[size_t(T.pack)]; x = std::min(x, D[t]); if (D[t] < 0 && !(pg[size_t(T.k)].count[0] + pg[size_t(T.k)].count[1] + pg[size_t(T.k)].count[2])) bare[size_t(T.pack)] = 1 /* nothing stands in for it */; }
        want.clear(); for (size_t p = 0; p < first.size(); p++) if (first[p] < Near::MORE[1]) want.push_back({first[p], int(p)}); std::sort(want.begin(), want.end());
        for (auto& w : want) {
            const size_t p = size_t(w.second); const std::string f = dir + Near::name(1, p); const bool must = w.first < -12 || bare[p]; if (!here(f)) { all &= !must; continue; } if (most-- <= 0) return all && !must; std::vector<uint8_t> file; readFile(f, file);
            for (int t = N.pack[p].first; t < N.pack[p].second; t++) {
                auto& T = N.thing[size_t(t)]; if (N.have[1][size_t(t)] || !T.ni || D[size_t(t)] > Near::MORE[1] + 5) continue; Ark a; a.out = false; a.tier = webTier; v.clear(); e.clear(); i.clear(); if (size_t(T.at) + T.size <= file.size()) a.d.assign(file.begin() + std::ptrdiff_t(T.at), file.begin() + std::ptrdiff_t(T.at + T.size)), pieceArk(a, 1, v, e, i); else a.good = false; if (!a.good || v.size() != T.nv || i.size() != T.ni) { fprintf(stderr, "%s is missing or damaged\n", f.c_str()); T.ni = 0; continue; }
                const size_t k = size_t(T.k); const uint32_t had = pg[k].count[0] + pg[k].count[1] + pg[k].count[2]; Slabs::things(v.data(), v.size(), mesh); if (!stock->put(nearAt[1][size_t(t)], mesh, i.data(), uint32_t(i.size()), kindP[k])) { fprintf(stderr, "no room for a thing\n"); return true; } seats[size_t(t)] = mesh.seat; N.have[1][size_t(t)] = 1; shown(k);
                if (!had && world->protos[k].shadow) for (auto& r : pg[k].r) if (boxDist(eye, r.lo, r.hi) < 900) spoil(r.lo, r.hi); }      // nothing had cast a shadow there
        }
        // Meshes come and go in all sizes, and in time the slabs would be half empty: when there is nothing else to do what lies in the emptiest one is read once more into the others
        if (static int turn = 0; want.empty() && ++turn % 12 == 0) if (const int s = stock->sparse(); s >= 0) for (size_t t = 0; t < N.thing.size(); t++) if (N.have[1][t] && int(Slabs::slabOf(nearAt[1][t].at)) == s) {
            const std::string f = dir + Near::name(1, size_t(N.thing[t].pack)); if (!here(f)) break; std::vector<uint8_t> file; readFile(f, file); stock->avoid = s; for (int q = N.pack[size_t(N.thing[t].pack)].first; q < N.pack[size_t(N.thing[t].pack)].second; q++) {
                const auto& T = N.thing[size_t(q)]; auto& was = nearAt[1][size_t(q)]; if (!N.have[1][size_t(q)] || int(Slabs::slabOf(was.at)) != s || size_t(T.at) + T.size > file.size()) continue; Ark a; a.out = false; a.d.assign(file.begin() + std::ptrdiff_t(T.at), file.begin() + std::ptrdiff_t(T.at + T.size)); v.clear(); e.clear(); i.clear(); pieceArk(a, 1, v, e, i); if (!a.good || v.size() != T.nv || i.size() != T.ni) continue;
                Slabs::things(v.data(), v.size(), mesh); Slabs::Spot now; if (!stock->put(now, mesh, i.data(), uint32_t(i.size()), kindP[size_t(T.k)])) continue; stock->drop(was); was = now; seats[size_t(q)] = mesh.seat; shown(size_t(T.k)); } stock->avoid = -1; break; }
        return all; }
}
