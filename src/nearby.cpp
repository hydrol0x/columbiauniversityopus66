// The world of a cooked campus (cook.cpp) as far as it is needed. Telephones have not the memory for all of it, and nobody wants to wait for the far end of the neighbourhood before he may walk. Where the full version of a square gives
// way to a lighter one the corners it shares with others are where they were: nothing opens between them.
#include "cook.h"
#include "lists.h"
#include "matclass.h"
#include "quality.h"
#include "render.h"
#include "sight.h"
#include "switches.h"
#include "moment.h"
#include <set>
#include <map>
#include <algorithm>
#include <unordered_map>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
void pieceArk(Ark& a, int shelf, std::vector<Vtx>& v, std::vector<uint64_t>& e, std::vector<uint32_t>& i);
struct Rooms { size_t things, squares; };      // megabytes
static const Rooms ROOM[3] = {{140, 110}, {260, 260}, {460, 520}};      // beyond them goes what is not needed at once
static int shelfOf(uint8_t kind) { return kind >> 2 == 4 ? 0 : kind; }      // the few pieces cut out of shells lie with the parts that mix materials
void Near::ark(Ark& a) { a(square, reach, thing, pack, serves); }
// A cell shows its full version, or the light one, or nothing: then a far square stands there
template <class C> static void showCell(const Near& N, C& cells, size_t c) { const int f = N.full[c], l = N.light[c], s = f >= 0 && N.have[0][size_t(f)] ? f : l >= 0 && N.have[0][size_t(l)] ? l : -1; cells[c].first = s < 0 ? 0 : N.square[size_t(s)].from; cells[c].last = s < 0 ? 0 : N.square[size_t(s)].to; }
// Of a near tree the lower trunk is a model of its own. Whether it is needed here and none of it has come yet
static bool lacksBole(const Near& N, size_t k) { const int b = N.bole[k]; if (b < 0 || N.away[1].size() != N.thing.size()) return false; bool needed = false; for (size_t q = 0; q < 3; q++) if (const int s = N.serves[size_t(b) * 3 + q]; s >= 0 && N.thing[size_t(s)].ni) { if (N.have[1][size_t(s)]) return false; needed |= N.away[1][size_t(s)] <= 0; } return needed; }
// At each distance the version that was made for it; until it has come the next coarser one, or else a finer one; and where nothing is there yet, or the lower trunk is still missing, a tree seen from afar, which has its trunk
template <class G> static void showThing(const Near& N, G& pg, const std::vector<Slabs::Spot>& at, const std::vector<Slabs::Seat>& seat, size_t k) {
    static const int TURN[3][3] = {{0, 1, 2}, {1, 2, 0}, {2, 1, 0}}; const bool waits = N.stands[k] >= 0 && lacksBole(N, k); for (size_t l = 0; l < 3; l++) {
        pg[k].count[l] = 0; if (N.serves[k * 3 + l] < 0) continue; int t = -1; for (int q : TURN[l]) if (const int s = N.serves[k * 3 + size_t(q)]; s >= 0 && N.have[1][size_t(s)]) { t = s; break; }
        if (const int f = N.stands[k]; (t < 0 || waits) && f >= 0) for (size_t q = 0; q < 3; q++) if (const int s = N.serves[size_t(f) * 3 + q]; s >= 0 && N.have[1][size_t(s)]) { t = s; break; }
        if (t >= 0) pg[k].first[l] = at[size_t(t)].at, pg[k].count[l] = at[size_t(t)].ni, pg[k].seat[l] = seat[size_t(t)]; } }
void Renderer::arrive(bool shades) {      // shades: the maps of sun and lamps are drawn anew
    if (shades) { if (sw(SW_KEPT)) spoil(); else shKey = -1; std::fill(shade.stale.begin(), shade.stale.end(), uint8_t(1)); }
    auto& N = nearby; if (N.none()) return; if (N.have[0].size() != N.square.size() || N.have[1].size() != N.thing.size() || N.full.size() != cells.size()) {
        N.have[0].assign(N.square.size(), 0); N.have[1].assign(N.thing.size(), 0); squareAt.assign(N.square.size(), {}); thingAt.assign(N.thing.size(), {}); seats.assign(N.thing.size(), {}); N.full.assign(cells.size(), -1); N.light = N.full; for (size_t k = 0; k < N.square.size(); k++) (N.square[k].light ? N.light : N.full)[size_t(N.square[k].cell)] = int(k);
        N.stands.assign(pg.size(), -1); N.leads = N.stands; for (size_t k = 0; k < pg.size(); k++) for (auto& q : {std::pair<const char*, const char*>{"tree_", "trefar_"}, {"leaf_", "leaffar_"}, {"twig_", "twigfar_"}}) if (const std::string& n = world->protos[k].name; n.rfind(q.first, 0) == 0) if (auto it = world->protoId.find(q.second + n.substr(strlen(q.first))); it != world->protoId.end()) N.stands[k] = it->second, N.leads[size_t(it->second)] = int(k);
        N.bole.assign(pg.size(), -1); N.treeOf = N.bole; for (size_t k = 0; k < pg.size(); k++) if (const std::string& n = world->protos[k].name; n.rfind("tree_", 0) == 0) if (auto it = world->protoId.find("bole_" + n.substr(5)); it != world->protoId.end()) N.bole[k] = it->second, N.treeOf[size_t(it->second)] = int(k);
        N.heavy.clear(); for (size_t k = 0; k < pg.size(); k++) for (int l = 0; l < 3; l++) if (const int s = N.serves[k * 3 + size_t(l)]; s >= 0 && !N.thing[size_t(s)].always) { N.heavy.push_back(int(k)); break; } }
    for (size_t c = 0; c < cells.size(); c++) showCell(N, cells, c); for (size_t k = 0; k < pg.size(); k++) showThing(N, pg, thingAt, seats, k);
}
// Metres from the eye until each piece is needed; below zero: it is. A version of a thing is needed where its distance lies between those at which it takes over and at which it gives way (Renderer::choose), and for the shadow maps where the
// thing stands in the square of a map that asks for this version (Renderer::casters). turn: only of every sixteenth model, or -1: of all
void Renderer::askNearby(const Camera& c, int turn) {
    const vec3 eye = c.p, ahead = c.dir(); const float zoom = c.fov / 62, wideBy = std::max(1.f, zoom), nearBy = 1 / std::min(1.f, zoom), cone = zoom < .75f ? std::cos(std::min(1.2f, c.fov * PI / 180 * 1.1f + .1f)) : -2.f;      // through a glass finer versions reach farther, but only where one looks
    auto& N = nearby; const float up = 1e9f; N.away[0].resize(N.square.size()); for (size_t k = 0; k < N.square.size(); k++) { const auto& s = N.square[k]; if (s.light) { N.away[0][k] = s.gate ? -100.f : 0.f; continue; } const auto& c = cells[size_t(s.cell)]; const float x = std::max(0.f, std::max(c.lo.x - eye.x, eye.x - c.hi.x)), y = std::max(0.f, std::max(c.lo.y - eye.y, eye.y - c.hi.y)); N.away[0][k] = std::sqrt(x * x + y * y) - N.reach; }
    auto& A = N.away[1]; if (turn < 0 || A.size() != N.thing.size()) { turn = -1; A.resize(N.thing.size()); for (size_t t = 0; t < A.size(); t++) A[t] = N.thing[t].always ? N.thing[t].gate ? -100.f : 0.f : up; } const bool sun = look.sun.x > 0 && sw(SW_KEPT); const mat4 v = lookDir(eye, sunDirOf(look) * -1.f, {0, 0, 1}); const float by = instRange * gQ.detail * Sight::reach();
    const int every = turn < 0 ? 1 : 16; parallelFor(turn < 0 ? int(N.heavy.size()) : (int(N.heavy.size()) + every - 1 - turn) / every, [&](int h) {
        const size_t k = size_t(N.heavy[size_t(h * every + std::max(0, turn))]); const PG& G = pg[k]; const Proto& P = world->protos[k]; if (turn >= 0) for (size_t l = 0; l < 3; l++) if (const int t = N.serves[k * 3 + l]; t >= 0 && !N.thing[size_t(t)].always) A[size_t(t)] = up; if ((k < live.size() && !live[k] && P.name.compare(0, 3, "in_")) || (P.day && !showDay()) || (P.fair && showDay()) || (P.eve && !festoon())) return; float need[3] = {up, up, up}, lo[3], hi[3]; int cast[KEPT]; const float fine = std::max(1.f, lodPx);
        for (int l = 0; l < 3; l++) { hi[l] = l >= P.nlod ? -1.f : P.dist[l] * by / (l < P.nlod - 1 ? fine : 1.f); lo[l] = l ? hi[l - 1] : 0; } const float last = P.dist[std::max(0, P.nlod - 1)] * by; for (int c = 0; c < KEPT; c++) cast[c] = sun ? castVersion(k, c) : -1;
        bool aimed = false; auto at = [&](float d) { const float by1 = aimed ? nearBy : 1.f; for (int l = 0; l < P.nlod; l++) need[l] = std::min(need[l], std::max(lo[l] / wideBy - d, d - hi[l] * by1)); };
        for (auto& r : G.r) { if (!r.on) continue; const float d = boxDist(eye, r.lo, r.hi); { const vec3 to = (r.lo + r.hi) * .5f - eye; aimed = zoom < 1 && (d < 6 || dot(to, ahead) > cone * length(to)); } if (d < last * (aimed ? nearBy : 1.f) + 60) { at(d); if (r.on > 1 || P.body > 0) for (uint32_t j = r.first; j < r.first + r.on; j++) { Inst room; const Inst& i = copyOf(k, j, room); at(std::max(0.f, length(i.p - eye) - (P.body > 0 ? P.body * i.scale : reach(k, i)))); } }
            if (sun) { const vec3 m = (r.lo + r.hi) * .5f; const vec4 q = v * vec4{m.x, m.y, m.z, 1}; const float R = length(r.hi - r.lo) * .5f, w = std::max(std::fabs(q.x), std::fabs(q.y)) - R; int as = 0; while (as < P.nlod - 1 && d > hi[as] && N.serves[k * 3 + size_t(as) + 1] >= 0) as++; for (int c = 0; c < KEPT; c++) if (cast[c] >= 0) { float& x = need[std::max(cast[c], as)]; x = std::min(x, w - mapSide(c) * 1.06f); } } }      // no finer than the eye would see it from here: a tree far off may throw its shadow to one's feet at sunset, softened by the way
        for (int l = 0; l < 3; l++) if (const int t = N.serves[k * 3 + size_t(l)]; t >= 0 && !N.thing[size_t(t)].always) A[size_t(t)] = std::min(A[size_t(t)], need[l]); }, turn < 0 ? 16 : 1000);
    if (!N.lent.empty()) { const double now = nowSeconds(); bool any = false; for (size_t t = 0; t < A.size(); t++) if (N.lent[t] > now) A[t] = std::min(A[t], -1.f), any = true; if (!any) N.lent.clear(); }
}
// What glass fronts mirror is drawn from other places (pictures.cpp): asks for the things that stand there, in the version for their distance but not the finest, where there is another; true: they are there
bool Renderer::lend(const Camera& c, const vec4 pl[6], bool atOnce) {
    auto& N = nearby; if (N.none() || !stock) return true; if (N.have[1].size() != N.thing.size()) arrive(); auto& A = N.away[1]; if (A.size() != N.thing.size()) return true; if (N.lent.empty()) N.lent.assign(N.thing.size(), 0); const double until = nowSeconds() + 6; bool all = true; const float by = instRange * gQ.detail;
    for (int k1 : N.heavy) { const size_t k = size_t(k1); const auto& P = world->protos[k]; const auto& G = pg[k]; if (!live[k] || (P.day && !showDay()) || (P.fair && showDay()) || (P.eve && !festoon()) || !seen(pl, G.lo, G.hi)) continue;
        for (auto& r : G.r) { const float d = boxDist(c.p, r.lo, r.hi) * c.fov / 62; if (!r.on || d > P.dist[P.nlod - 1] * by || !seen(pl, r.lo, r.hi) || (occOn && occ.hidden(r.lo, r.hi))) continue; int l = 0; while (l < P.nlod - 1 && d * lodPx > P.dist[l] * by) l++; if (!l && P.nlod > 1 && N.serves[k * 3 + 1] >= 0) l = 1; const int t = N.serves[k * 3 + size_t(l)]; if (t < 0 || !N.thing[size_t(t)].ni) continue; N.lent[size_t(t)] = until; A[size_t(t)] = std::min(A[size_t(t)], -1.f); all &= N.have[1][size_t(t)] != 0; } }
    if (!all && atOnce) { bringThings(c.p, 1 << 20); return true; } return all;
}
size_t Renderer::piecesHeld() const { return (squares ? squares->held : 0) + (stock ? stock->held : 0); }      // bytes on the card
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
// NEARLIST=FILE: which files the first picture waits for, one name a line, in the order in which they are read. tools/web_build.sh asks at the gate and lays the list beside the world, and web/loader.js fetches them right after what
// everybody needs, instead of a few at a time as the engine comes to ask for them
static std::map<std::string, float> gLarge;      // of each file on that list: how large the largest is that it shows, breadth over distance
static std::map<std::pair<int, int>, std::pair<std::string, float>> gThings;      // the versions of things that it needs: model and version; on which dates, and how large the largest of them is (breadth over distance)
static size_t gDate = 0, gDates = 0; static std::vector<std::string>* gDry = nullptr;      // only what would be waited for is asked, and nothing brought (gateLists)
static void needed(int s, size_t k) { if (gDry) { gDry->push_back(Near::name(s, k)); return; } static const char* to = getenv("NEARLIST"); static FILE* f = to ? fopen(to, "w") : nullptr; if (f) fprintf(f, "%s\n", Near::name(s, k).c_str()), fflush(f); }
// NEEDLIST=FILE: of each pack that the first picture waits for, thing by thing, whether it needs it: "pack name thing version bytes 1|0". The packs hold far more than it needs, and what it needs could lie in packs of its own (docs/PHONES.md)
static void needs(const Near& N, size_t p, const std::vector<float>& rank, const World& w, const std::vector<uint8_t>& have) {
    static const char* to = getenv("NEEDLIST"); static FILE* f = to ? fopen(to, "w") : nullptr; if (!f) return; static double all = 0, use = 0; static int packs = 0, things = 0; packs++;
    for (int t = N.pack[p].first; t < N.pack[p].second; t++) { const auto& T = N.thing[size_t(t)]; if (!T.ni) continue; const bool yes = !have[size_t(t)] && rank[size_t(t)] < -1e5f; int l = 0; while (l < 2 && N.serves[size_t(T.k) * 3 + size_t(l)] != t) l++; all += double(T.size); if (yes) use += double(T.size), things++; fprintf(f, "%s %d %s %d %u %d\n", Near::name(1, p).c_str(), t, w.protos[size_t(T.k)].name.c_str(), l, unsigned(T.size), int(yes)); }
    fprintf(f, "# %d packs, %.2f MB; needed %d things, %.2f MB\n", packs, all * 1e-6, things, use * 1e-6); fflush(f); }
// A version has come or gone: its model shows another one, and so does the one that this stands in for
void Renderer::shown(size_t k) { showThing(nearby, pg, thingAt, seats, k); for (int q : {nearby.leads[k], nearby.treeOf[k]}) if (q >= 0) showThing(nearby, pg, thingAt, seats, size_t(q)); }
void Renderer::letGo(int s, size_t k) {
    auto& N = nearby; if (!N.have[s][k]) return; N.have[s][k] = 0; if (s) stock->drop(thingAt[k]); else { for (auto& q : squareAt[k]) squares->drop(q); squareAt[k].clear(); } if (!s) showCell(N, cells, size_t(N.square[k].cell)); else shown(size_t(N.thing[k].k)); }
// The first picture waits for what stands before the eye, and for what is so near that its shadow falls there; the rest comes in the seconds after it, before anybody has turned round
static float gAside = 1.31f;      // so far to either side of straight ahead, as an angle. A telephone held upright sees 16 degrees to each side, and somebody who turns round there has the rest by then
static vec2 gAhead{1, 0}; static bool faced(vec3 eye, vec3 lo, vec3 hi, float d) { if (d < 60) return true; const vec2 q{(lo.x + hi.x) * .5f - eye.x, (lo.y + hi.y) * .5f - eye.y}, half{(hi.x - lo.x) * .5f, (hi.y - lo.y) * .5f}; const float l = length(q), wide = std::min(1.f, length(half) / std::max(1.f, l)); return dot(q, gAhead) > l * std::cos(std::min(PI, gAside + std::asin(wide))); }
// Brings at most so many files; true: all that is needed at once is there
// By the tier: metres before a version of a thing is needed that it is asked for, metres after which one goes that nobody needs, the same of a square. They are what a card holds in vain, 15 to 25 megabytes on a telephone with the numbers of a strong computer; along a walk through the whole campus no more is late with these
static const struct Margin { float ask, keep, more, square; } MARGIN[4] = {{6, 14, Near::MORE, 40}, {9, 18, Near::MORE, 50}, {9, 24, Near::MORE, 60}, {5, 9, 12, 22}};      // more: Near::MORE; the last ones for telephones, whose card has least room: a square that comes late has its far one standing there until then
static const Margin& margin() { return MARGIN[gPhone && !tierNow() ? 3 : tierNow()]; }
// How long a piece will take is known from those before it, by its corners. A further one is only begun if it will be done in the time that is left: a large one at the end made one picture in some hundred 30 ms late
static float gPerCorner = 2e-6f; static double gPieceFrom = 0; static uint32_t gPieceSize = 0;
static void tellPiece(uint32_t corners) { const double t = nowSeconds(); if (gPieceSize > 500) { const float now = float((t - gPieceFrom) / double(gPieceSize)); gPerCorner = clampf(gPerCorner + (now - gPerCorner) * (now > gPerCorner ? .3f : .05f), 1e-7f, 2e-5f); } gPieceFrom = t; gPieceSize = corners; }
static bool tooLong(double until, uint32_t corners) { return nowSeconds() + double(corners) * gPerCorner > until; }
bool Renderer::stepNearby(const Camera& c, int most) {
    const double begun = nowSeconds(); until = lacks && most == 1 && spare > 0 ? begun + spare * .001 : 0; tellPiece(0); struct Took { Renderer& r; double t; ~Took() { tellPiece(0); r.tookPieces = float((nowSeconds() - t) * 1000); } } took{*this, begun};      // while something that shows is missing, more than one as long as the page has time to spare (hold.cpp)
    const vec3 eye = c.p; { const vec3 f = c.dir(); if (const float l = std::hypot(f.x, f.y); l > .05f) gAhead = {f.x / l, f.y / l}; gAside = std::min(1.31f, std::atan(std::tan(c.fov * PI / 360) * float(W) / float(std::max(1, H))) + .35f); } static float fovWas = 0; static vec3 dirWas{0, 0, 0}; const bool turned = std::fabs(c.fov - fovWas) > 2 || (c.fov < 46 && dot(dirWas, c.dir()) < .9986f);
    auto& N = nearby; if (N.none() || !stock) return true; if (N.have[1].size() != N.thing.size()) arrive();
    static vec3 was{1e9f, 0, 0}; static bool lit = false; static long groupsWere = -1; static float dayWas = -9, rangeWas = 0; static vec3 sunWas{0, 0, 0}; const vec3 sun = sunDirOf(look); static int turn = 0; if (!(turned || length(eye - was) > 12 || groupsWere != grouped || dayWas != dayShown || lit != festoon() || rangeWas != gQ.detail || dot(sun, sunWas) < .9996f)) { turn = (turn + 1) % 16; if (!turn) was = eye, sunWas = sun; /* a sun that runs is followed by turns, all at once only after a leap */ askNearby(c, turn); } else { was = eye; fovWas = c.fov; dirWas = c.dir(); lit = festoon(); groupsWere = grouped; dayWas = dayShown; rangeWas = gQ.detail; sunWas = sun; askNearby(c); }
    bool all = true; const std::string dir = N.dir.empty() ? std::string("cooked/") : N.dir; static std::vector<std::pair<float, int>> want; Slabs::Mesh mesh; std::vector<Vtx> v; std::vector<uint64_t> e; std::vector<uint32_t> i;
    // what has been left far behind goes at once, what may be wanted again soon when room is short, the farthest first
    auto comes = [&](size_t k) { for (int l = 0; l < 3; l++) if (const int q = N.serves[k * 3 + size_t(l)]; q >= 0 && !N.have[1][size_t(q)] && N.away[1][size_t(q)] <= 0 && N.thing[size_t(q)].ni) return true; return false; };
    auto stands = [&](size_t t) { const size_t k = size_t(N.thing[t].k); if (comes(k)) return true; const int n = N.leads[k]; if (n < 0) return false; if (lacksBole(N, size_t(n))) return true; for (int l = 0; l < 3; l++) if (const int q = N.serves[size_t(n) * 3 + size_t(l)]; q >= 0 && N.have[1][size_t(q)]) return false; return comes(size_t(n)); };      // in for another version that is still on its way, or a tree seen from afar for the near one or its trunk
    for (int s = 0; s < 2; s++) { const auto& D = N.away[s]; auto& S = *(s ? stock : squares); const size_t room = (s ? ROOM[tierNow()].things : ROOM[tierNow()].squares) << 20; const float far = s ? margin().keep : margin().square; int who = -1; float gone = (s ? margin().ask : margin().more) + 2; for (size_t k = 0; k < D.size(); k++) if (N.have[s][k] && D[k] > gone && !(s && stands(k))) { if (D[k] > far) letGo(s, k); else gone = D[k], who = int(k); } if (S.bytes > room && who >= 0) letGo(s, size_t(who)); }
    {   // squares
        const auto& D = N.away[0]; want.clear(); for (size_t k = 0; k < D.size(); k++) if (!N.have[0][k] && D[k] < margin().more && N.square[k].ni) want.push_back({D[k], int(k)}); std::sort(want.begin(), want.end());
        for (auto& w : want) {
            const size_t k = size_t(w.second); auto& q = N.square[k]; const std::string f = dir + Near::name(0, k); const bool must = q.light ? q.gate != 0 : w.first < 22 - N.reach;      // the others may be late: a far square stands there until then
            if (!here(f)) { all &= !must; continue; } if (most-- <= 0 && tooLong(until, q.nv)) { all &= !must; break; } tellPiece(q.nv); if (must) needed(0, k);
            Ark a; a.out = false; a.tier = webTier; v.clear(); e.clear(); i.clear(); if (readFile(f, a.d)) pieceArk(a, 0, v, e, i); if (!a.good || v.size() != q.nv || i.size() != q.ni) { fprintf(stderr, "%s is missing or damaged\n", f.c_str()); q.ni = 0; continue; }
            sortSquare(size_t(q.from), size_t(q.to), v, e, i); if (gCan.shares) shareSquare(size_t(q.from), size_t(q.to), v, i), settleShares(), turnTriangles(i.data(), i.size()); auto& at = squareAt[k]; at.clear(); bool well = true; size_t from = 0;
            for (int c0 = q.from, c1 = c0; c0 < q.to && well; c0 = c1) {      // of a square with very many corners a stretch of its runs at a time
                static std::vector<uint32_t> to; uint32_t n = 0; size_t end = from; const bool whole = v.size() < 65536; if (whole) c1 = q.to, end = i.size(); else for (to.assign(v.size(), ~0u); c1 < q.to; c1++) { const size_t next = end + chunks[size_t(c1)].count; const uint32_t was = n; for (size_t j = end; j < next; j++) if (to[i[j]] == ~0u) to[i[j]] = n++; if (n > 65535 && c1 > c0) { for (uint32_t& x : to) if (x != ~0u && x >= was) x = ~0u; n = was; break; } end = next; }
                std::vector<Vtx> v1; std::vector<uint64_t> e1; std::vector<uint32_t> i1; if (!whole) { v1.resize(n); e1.resize(e.empty() ? 0 : n); for (size_t j = 0; j < to.size(); j++) if (to[j] != ~0u) { v1[to[j]] = v[j]; if (!e.empty()) e1[to[j]] = e[j]; } for (size_t j = from; j < end; j++) i1.push_back(to[i[j]]); } const auto &V = whole ? v : v1; const auto& E = whole ? e : e1; const auto& I = whole ? i : i1;
                Slabs::squares(V.data(), squares->sides && E.size() == V.size() ? E.data() : nullptr, V.size(), mesh); at.push_back({}); well = squares->put(at.back(), mesh, I.data(), uint32_t(I.size())); const uint32_t by = at.back().at - uint32_t(from); uint32_t rel = uint32_t(from); for (int c = c0; c < c1 && well; c++) { auto& h = chunks[size_t(c)]; for (uint32_t p = h.part; p < h.part + h.parts; p++) parts[p].first += by; h.first = rel + by; rel += h.count; } from = end; }
            if (!well) { fprintf(stderr, "no room for a square\n"); for (auto& x : at) squares->drop(x); at.clear(); return true; } N.have[0][k] = 1; showCell(N, cells, size_t(q.cell)); auto& C = cells[size_t(q.cell)]; spoil(C.lo, C.hi); lampsAnew(C.lo, C.hi); /* its shadows were those of the light version, or of the far one */ } }
    return bringThings(eye, std::max(0, most)) && all;
}
// In a browser the door opens when what is wider than 25 pixels of 1080 lines is there (DOOR: half of its breadth to a metre of distance); the smaller things follow at once
static constexpr float DOOR = .0139f;
// Things: a pack is opened once for all of it that is wanted now or in a while
bool Renderer::bringThings(vec3 eye, int most) {
    {
        auto& N = nearby; bool all = true; const std::string dir = N.dir.empty() ? std::string("cooked/") : N.dir; static std::vector<std::pair<float, int>> want; Slabs::Mesh mesh; std::vector<Vtx> v; std::vector<uint64_t> e; std::vector<uint32_t> i; const auto& D = N.away[1];
        // A model of which nothing stands there yet gets its lightest version first, if that is much lighter than the one that is wanted, and what shows from here has to be there before the first picture
        bool any = false; for (size_t t = 0; t < D.size() && !any; t++) any = D[t] < margin().ask && !N.have[1][t] && N.thing[t].ni; if (any) {      // mostly nothing is missing, and then no pack has to be looked at
        static std::vector<float> rank, first; static std::vector<uint8_t> must; first.assign(N.pack.size(), 1e9f); must.assign(N.pack.size(), 0); rank.assign(D.begin(), D.end()); static std::vector<uint8_t> asked; asked.assign(pg.size(), 0); for (size_t t = 0; t < D.size(); t++) if (const auto& T = N.thing[t]; D[t] <= 0 && !N.have[1][t] && T.ni) asked[size_t(T.k)] = 1;
        for (size_t k = 0; k < asked.size(); k++) if (const PG& G = pg[k]; asked[k] && !(G.count[0] | G.count[1] | G.count[2])) {
            int best = -1, light = -1; for (int l = 0; l < 3; l++) if (const int t = N.serves[k * 3 + size_t(l)]; t >= 0 && N.thing[size_t(t)].ni) { if (best < 0 || D[size_t(t)] < D[size_t(best)]) best = t; light = t; } if (best < 0) continue; const int t = N.thing[size_t(light)].ni * 2 < N.thing[size_t(best)].ni ? light : best; const Proto& P = world->protos[k]; if (k < live.size() && !live[k]) continue; const bool lent = !N.lent.empty() && D[size_t(best)] == -1.f && N.lent[size_t(best)] > 0;      // only what a glass front mirrors asks for it (lend), from another place: nobody misses it here
            bool shows = false, large = false; float wide = 0; if (!lent) { const float last = P.dist[std::max(0, P.nlod - 1)] * instRange * gQ.detail; for (size_t j = 0; j < G.r.size() && (gDry || !large); j++) { const auto& r = G.r[j]; Inst room; const float d1 = boxDist(eye, r.lo, r.hi), w1 = r.on ? reach(uint32_t(k), copyOf(k, r.first, room)) / std::max(d1, 1.f) : 0; if (!(r.on && d1 < last && w1 > .004f /* a few pixels and more, as the cook has it that lays these together */ && faced(eye, r.lo, r.hi, d1) && Sight::group(uint32_t(k), uint32_t(j)) && !(occOn && occ.hidden(r.lo, r.hi)))) continue; shows = true; wide = std::max(wide, w1); large |= w1 > (web ? DOOR : .004f); } } rank[size_t(t)] = shows ? -1e6f : std::min(rank[size_t(t)], -1.f); if (gDry ? shows : large) must[size_t(N.thing[size_t(t)].pack)] = 1; if (gDry && shows) { float& q = gLarge[Near::name(1, size_t(N.thing[size_t(t)].pack))]; q = std::max(q, wide); const auto& T = N.thing[size_t(t)]; auto& g = gThings[{T.k, T.l}]; g.first.resize(gDates, '0'); g.first[gDate] = '1'; g.second = std::max(g.second, wide); } }
        if (gDry) { for (size_t p = 0; p < must.size(); p++) if (must[p]) needed(1, p); return true; }
        for (size_t t = 0; t < rank.size(); t++) if (!N.have[1][t] && N.thing[t].ni) { float& x = first[size_t(N.thing[t].pack)]; x = std::min(x, rank[t]); }
        want.clear(); for (size_t p = 0; p < first.size(); p++) if (first[p] < margin().ask) want.push_back({first[p], int(p)}); std::sort(want.begin(), want.end());
        for (auto& w : want) {
            const size_t p = size_t(w.second); const std::string f = dir + Near::name(1, p); if (!here(f)) { all &= !must[p]; continue; } if (most-- <= 0 && tooLong(until, N.thing[p].nv)) { for (size_t q = size_t(&w - want.data()); q < want.size(); q++) all &= !must[size_t(want[q].second)]; return all; } tellPiece(N.thing[p].nv); if (must[p]) needed(1, p), needs(N, p, rank, *world, N.have[1]); std::vector<uint8_t> file; readFile(f, file);
            for (int t = N.pack[p].first; t < N.pack[p].second; t++) {
                auto& T = N.thing[size_t(t)]; if (N.have[1][size_t(t)] || !T.ni || rank[size_t(t)] > margin().ask + 5) continue; Ark a; a.out = false; a.tier = webTier; v.clear(); e.clear(); i.clear(); if (size_t(T.at) + T.size <= file.size()) a.d.assign(file.begin() + std::ptrdiff_t(T.at), file.begin() + std::ptrdiff_t(T.at + T.size)), pieceArk(a, 1, v, e, i); else a.good = false; if (!a.good || v.size() != T.nv || i.size() != T.ni) { fprintf(stderr, "%s is missing or damaged\n", f.c_str()); T.ni = 0; continue; }
                const size_t k = size_t(T.k); const uint32_t had = pg[k].count[0] + pg[k].count[1] + pg[k].count[2]; if (gCan.shares) shareThing(k, v, i), turnTriangles(i.data(), i.size()); Slabs::things(v.data(), v.size(), mesh); if (!stock->put(thingAt[size_t(t)], mesh, i.data(), uint32_t(i.size()), shelfOf(kindP[k]))) { fprintf(stderr, "no room for a thing\n"); return true; } seats[size_t(t)] = mesh.seat; N.have[1][size_t(t)] = 1; shown(k);
                if (!had && world->protos[k].shadow) for (auto& r : pg[k].r) if (boxDist(eye, r.lo, r.hi) < 900) spoil(r.lo, r.hi); }      // nothing had cast a shadow there
        }
        }
        // Meshes come and go in all sizes, and in time the slabs would be half empty: when there is nothing else to do what lies in the emptiest one is read once more into the others
        if (static int turn = 0, slab = -1, moved = 0; ++turn % 12 == 0) { static size_t at = 0; static std::vector<int> leave;      // slab: the one that is being emptied, thing by thing from `at` on; leave: until which turn one is let be whose things fit nowhere else
            if (slab < 0 || !stock->thin(size_t(slab))) slab = stock->sparse([&](int k) { return size_t(k) < leave.size() && leave[size_t(k)] > turn; }), at = 0, moved = 0;
            if (slab >= 0) { while (at < N.thing.size() && !(N.have[1][at] && int(Slabs::slabOf(thingAt[at].at)) == slab)) at++; if (at == N.thing.size()) { if (!moved) leave.resize(std::max(leave.size(), size_t(slab) + 1), 0), leave[size_t(slab)] = turn + 1800, slab = -1; at = 0; moved = 0; return all; }
                const auto& P = N.pack[size_t(N.thing[at].pack)]; const std::string f = dir + Near::name(1, size_t(N.thing[at].pack)); if (!here(f)) return all; std::vector<uint8_t> file; readFile(f, file); at = size_t(P.second); stock->avoid = slab; for (int q = P.first; q < P.second; q++) {
                    const auto& T = N.thing[size_t(q)]; auto& was = thingAt[size_t(q)]; if (!N.have[1][size_t(q)] || int(Slabs::slabOf(was.at)) != slab || size_t(T.at) + T.size > file.size()) continue; Ark a; a.out = false; a.d.assign(file.begin() + std::ptrdiff_t(T.at), file.begin() + std::ptrdiff_t(T.at + T.size)); v.clear(); e.clear(); i.clear(); pieceArk(a, 1, v, e, i); if (!a.good || v.size() != T.nv || i.size() != T.ni) continue;
                    if (gCan.shares) turnTriangles(i.data(), i.size()); Slabs::things(v.data(), v.size(), mesh); Slabs::Spot now; if (!stock->put(now, mesh, i.data(), uint32_t(i.size()), shelfOf(kindP[size_t(T.k)]))) continue; stock->drop(was); was = now; seats[size_t(q)] = mesh.seat; shown(size_t(T.k)); moved++; } stock->avoid = -1; } }
        return all; }
}
// Which files the first picture waits for on each date of the year: one line "days 1 16 ...", then for each file its name, for each of these dates 1 or 0, and how many pixels of 1080 lines the largest is that it shows, the largest first. By day and in the evening, for some things stand there or burn only then. What a day
// between two dates needs is what either of them needs. web/loader.js fetches them right after what everybody needs, instead of a few at a time as the engine comes to ask for them. In a list of --shots: "gates FILE", after a view from where one comes in
bool Renderer::gateLists(const Camera& c, const std::string& file) {
    auto& N = nearby; if (N.none() || !stock) return false; if (N.have[1].size() != N.thing.size()) arrive(); std::vector<int> days; for (int d = 1; d < 366; d += 14) days.push_back(d); std::map<std::string, std::string> on; std::vector<std::string> first, now; size_t n = 0; gLarge.clear(); gThings.clear(); gDates = days.size();
    for (int d : days) { for (float hour : {12.f, 21.f}) { Moment m; m.day = float(d); m.hour = hour; m.weather = W_CLEAR; setMoment(m, true); dayForced = float(d); setDay(float(d)); for (size_t t = 0; t < N.thing.size(); t++) letGo(1, t); if (n == 0 && hour < 13) for (size_t k = 0; k < N.square.size(); k++) if (N.square[k].light && N.square[k].gate) first.push_back(Near::name(0, k)); occ.look(c.p); Sight::look(c.p);
            { const vec3 f = c.dir(); gAhead = {f.x, f.y}; gAside = std::min(1.31f, std::atan(std::tan(c.fov * PI / 360) * float(W) / float(std::max(1, H))) + .35f); } askNearby(c); now.clear(); gDry = &now; gDate = n; bringThings(c.p, 0); gDry = nullptr; for (auto& f : now) { auto& q = on[f]; q.resize(days.size(), '0'); q[n] = '1'; } } n++; }
    { std::string& q = on["crowns.blk"]; for (int d : days) q += canopy.wanted(float(d)) ? '1' : '0'; }      // the light under leaves, as long as there are any (Cook::wished)
    FILE* o = fopen(file.c_str(), "w"); if (!o) return false; fprintf(o, "days"); for (int d : days) fprintf(o, " %d", d); fprintf(o, "\n"); for (auto& f : first) fprintf(o, "%s %s 999\n", f.c_str(), std::string(days.size(), '1').c_str()); std::vector<std::pair<int, std::string>> all; for (auto& q : on) all.push_back({q.first == "crowns.blk" ? 999 : int(gLarge[q.first] * 1080 / std::tan(31 * PI / 180)), q.first}); std::stable_sort(all.begin(), all.end(), [](auto& a, auto& b) { return a.first > b.first; }); for (auto& q : all) fprintf(o, "%s %s %d\n", q.second.c_str(), on[q.second].c_str(), q.first); if (fclose(o)) return false;
    // The same thing by thing, FILE.things: name, version, dates, pixels. Kept as assets/world/gate0.txt to gate2.txt it tells the next cook what to lay into packs of their own (cook.cpp). A list that is a little old does no harm: what it lacks lies in the other packs as before
    if (!(o = fopen((file + ".things").c_str(), "w"))) return false; std::set<std::string> lines; for (auto& [k, q] : gThings) { uint32_t m = 0; for (size_t j = 0; j < q.first.size(); j++) m |= uint32_t(q.first[j] == '1') << j; char b[200]; snprintf(b, sizeof b, "%s %d %x %d", world->protos[size_t(k.first)].name.c_str(), k.second, m, int(q.second * 1080 / std::tan(31 * PI / 180))); lines.insert(b); } for (auto& l : lines) fprintf(o, "%s\n", l.c_str()); return !fclose(o);
}
