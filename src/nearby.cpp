// The world of a cooked campus (cook.cpp) as far as it is needed. Telephones have not the memory for all of it, and nobody wants to wait for the far end of the neighbourhood before he may walk. Where the full version of a square gives
// way to a lighter one the corners it shares with others are where they were: nothing opens between them.
#include "ahead.h"
#include "load.h"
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
static int shelfOf(uint8_t kind) { return kind >> 2 == 4 ? 0 : kind; }      // the few pieces cut out of shells lie with the parts that mix materials
void Near::ark(Ark& a) { a(square, reach, thing, pack, serves); }
// A cell shows its full version, or the light one, or nothing: then a far square stands there
template <class C> static void showCell(const Near& N, C& cells, size_t c) { const int f = N.full[c], l = N.light[c], s = f >= 0 && N.have[0][size_t(f)] ? f : l >= 0 && N.have[0][size_t(l)] ? l : -1; cells[c].first = s < 0 ? 0 : N.square[size_t(s)].from; cells[c].last = s < 0 ? 0 : N.square[size_t(s)].to; }
// Of a near tree the lower trunk is a model of its own. Whether it is needed here and none of it has come yet
static bool lacksBole(const Near& N, size_t k) { const int b = N.bole[k]; if (b < 0 || N.away[1].size() != N.thing.size()) return false; bool needed = false; for (size_t q = 0; q < 3; q++) if (const int s = N.serves[size_t(b) * 3 + q]; s >= 0 && N.thing[size_t(s)].ni) { if (N.have[1][size_t(s)]) return false; needed |= N.away[1][size_t(s)] <= 0; } return needed; }
// At each distance the version that was made for it; until it has come the next coarser one, or else a finer one; and where nothing is there yet, or the lower trunk is still missing, a tree seen from afar, which has its trunk.
// The other way round too: where the tree seen from afar has not come, the near one stands for it, lightest first. Two old planes beside Low were missing in a headset: the near ones had been brought, and from as far as they stand the far ones were wanted
template <class G> static void showThing(const Near& N, G& pg, const std::vector<Slabs::Spot>& at, const std::vector<Slabs::Seat>& seat, const std::vector<Thin>& thin, size_t k) {
    static const int TURN[3][3] = {{0, 1, 2}, {1, 2, 0}, {2, 1, 0}}; const bool waits = N.stands[k] >= 0 && lacksBole(N, k); for (size_t l = 0; l < 3; l++) {
        pg[k].count[l] = 0; if (N.serves[k * 3 + l] < 0) continue; int t = -1; for (int q : TURN[l]) if (const int s = N.serves[k * 3 + size_t(q)]; s >= 0 && N.have[1][size_t(s)]) { t = s; break; }
        if (const int f = N.stands[k]; (t < 0 || waits) && f >= 0) for (size_t q = 0; q < 3; q++) if (const int s = N.serves[size_t(f) * 3 + q]; s >= 0 && N.have[1][size_t(s)]) { t = s; break; }
        if (const int f = N.leads[k]; t < 0 && f >= 0) for (size_t q = 3; q-- > 0;) if (const int s = N.serves[size_t(f) * 3 + q]; s >= 0 && N.have[1][size_t(s)]) { t = s; break; }
        if (t >= 0) pg[k].first[l] = at[size_t(t)].at, pg[k].count[l] = at[size_t(t)].ni - thin[size_t(t)].all(), pg[k].seat[l] = seat[size_t(t)], pg[k].thin[l] = thin[size_t(t)]; } }
// Whether a thing gets lighter steps: kit parts, for a headset. Leaves have the lighter plants, vehicles stay as they were made, and the limbs of trees are thinner than a step is true: by the third one a tree had lost a third of its wood
static bool thins(const std::vector<uint8_t>& kindP, int k) { static const char* const e = getenv("VRTHIN"); static const bool off = e && atof(e) <= 0; return gDirect && !off && !gCan.shares && (kindP[size_t(k)] & 3) == 0; }
void Renderer::arrive(bool shades) {      // shades: the maps of sun and lamps are drawn anew
    if (shades) { if (sw(SW_KEPT)) spoil(); else shKey = -1; std::fill(shade.stale.begin(), shade.stale.end(), uint8_t(1)); }
    auto& N = nearby; if (N.none()) return; if (N.have[0].size() != N.square.size() || N.have[1].size() != N.thing.size() || N.full.size() != cells.size()) {
        N.have[0].assign(N.square.size(), 0); N.have[1].assign(N.thing.size(), 0); squareAt.assign(N.square.size(), {}); thingAt.assign(N.thing.size(), {}); seats.assign(N.thing.size(), {}); thinAt.assign(N.thing.size(), {}); N.full.assign(cells.size(), -1); N.light = N.full; for (size_t k = 0; k < N.square.size(); k++) (N.square[k].light ? N.light : N.full)[size_t(N.square[k].cell)] = int(k);
        N.stands.assign(pg.size(), -1); N.leads = N.stands; for (size_t k = 0; k < pg.size(); k++) for (auto& q : {std::pair<const char*, const char*>{"tree_", "trefar_"}, {"leaf_", "leaffar_"}, {"twig_", "twigfar_"}}) if (const std::string& n = world->protos[k].name; n.rfind(q.first, 0) == 0) if (auto it = world->protoId.find(q.second + n.substr(strlen(q.first))); it != world->protoId.end()) N.stands[k] = it->second, N.leads[size_t(it->second)] = int(k);
        N.bole.assign(pg.size(), -1); N.treeOf = N.bole; for (size_t k = 0; k < pg.size(); k++) if (const std::string& n = world->protos[k].name; n.rfind("tree_", 0) == 0) if (auto it = world->protoId.find("bole_" + n.substr(5)); it != world->protoId.end()) N.bole[k] = it->second, N.treeOf[size_t(it->second)] = int(k);
        N.heavy.clear(); for (size_t k = 0; k < pg.size(); k++) for (int l = 0; l < 3; l++) if (const int s = N.serves[k * 3 + size_t(l)]; s >= 0 && !N.thing[size_t(s)].always) { N.heavy.push_back(int(k)); break; } }
    for (size_t c = 0; c < cells.size(); c++) showCell(N, cells, c); for (size_t k = 0; k < pg.size(); k++) showThing(N, pg, thingAt, seats, thinAt, k);
}
// Metres from the eye until each piece is needed; below zero: it is. A version of a thing is needed where its distance lies between those at which it takes over and at which it gives way (Renderer::choose), and for the shadow maps where the
// thing stands in the square of a map that asks for this version (Renderer::casters). turn: only of every sixteenth model, or -1: of all
void Renderer::askNearby(const Camera& c, int turn) {
    const vec3 eye = c.p, ahead = c.dir(); const float zoom = c.fov / 62, wideBy = std::max(1.f, zoom), nearBy = 1 / std::min(1.f, zoom), cone = zoom < .75f ? std::cos(std::min(1.2f, c.fov * PI / 180 * 1.1f + .1f)) : -2.f;      // through a glass finer versions reach farther, but only where one looks
    auto& N = nearby; const float up = 1e9f; N.away[0].resize(N.square.size()); for (size_t k = 0; k < N.square.size(); k++) { const auto& s = N.square[k]; if (s.light) { N.away[0][k] = s.gate ? -100.f : 0.f; continue; } const auto& c = cells[size_t(s.cell)]; const float x = std::max(0.f, std::max(c.lo.x - eye.x, eye.x - c.hi.x)), y = std::max(0.f, std::max(c.lo.y - eye.y, eye.y - c.hi.y)); N.away[0][k] = std::sqrt(x * x + y * y) - N.reach; }
    auto& A = N.away[1]; if (turn < 0 || A.size() != N.thing.size()) { turn = -1; A.resize(N.thing.size()); for (size_t t = 0; t < A.size(); t++) A[t] = N.thing[t].always ? N.thing[t].gate ? -100.f : 0.f : up; } const bool sun = look.sun.x > 0 && sw(SW_KEPT); const mat4 v = lookDir(eye, sunDirOf(look) * -1.f, {0, 0, 1}); const float by = instRange * gQ.detail * Sight::reach();
    knowLimbs(); const float share = servesBy(false);      // a headset never looks closer: there versions are asked for exactly as they are chosen, and what is finer does not lie on the card in vain
    const int every = turn < 0 ? 1 : 16; parallelFor(turn < 0 ? int(N.heavy.size()) : (int(N.heavy.size()) + every - 1 - turn) / every, [&](int h) {
        const size_t k = size_t(N.heavy[size_t(h * every + std::max(0, turn))]); const PG& G = pg[k]; const Proto& P = world->protos[k]; if (turn >= 0) for (size_t l = 0; l < 3; l++) if (const int t = N.serves[k * 3 + l]; t >= 0 && !N.thing[size_t(t)].always) A[size_t(t)] = up; if ((k < live.size() && !live[k] && P.name.compare(0, 3, "in_")) || (P.day && !showDay()) || (P.fair && showDay()) || (P.eve && !festoon())) return; float need[3] = {up, up, up}, lo[3], hi[3]; int cast[KEPT]; const float fine = std::max(1.f, lodPx); float eyes[3] /* as far as the eye would see each version, for what only casts a shadow */;
        for (int l = 0; l < 3; l++) { eyes[l] = l >= P.nlod ? -1.f : P.dist[l] * by / (l < P.nlod - 1 ? fine : 1.f); hi[l] = !gDirect || l >= P.nlod ? eyes[l] : eyes[l] / wideBy * (l < P.nlod - 1 ? share * holds(k, l) : 1.f); lo[l] = l ? hi[l - 1] : 0; } const float last = P.dist[std::max(0, P.nlod - 1)] * by; for (int c = 0; c < KEPT; c++) cast[c] = sun ? castVersion(k, c) : -1;
        bool aimed = false; auto at = [&](float d) { const float by1 = aimed ? nearBy : 1.f; for (int l = 0; l < P.nlod; l++) need[l] = std::min(need[l], std::max(lo[l] / (gDirect ? 1.f : wideBy) - d, d - hi[l] * by1)); };
        for (auto& r : G.r) { if (!r.on) continue; const float d = boxDist(eye, r.lo, r.hi); { const vec3 to = (r.lo + r.hi) * .5f - eye; aimed = zoom < 1 && (d < 6 || dot(to, ahead) > cone * length(to)); } if (d < last * (aimed ? nearBy : 1.f) + 60) { at(d); if (r.on > 1 || P.body > 0) for (uint32_t j = r.first; j < r.first + r.on; j++) { const Inst& i = world->inst[k][j]; at(std::max(0.f, length(i.p - eye) - (P.body > 0 ? P.body * i.scale : reach(k, i)))); } }
            if (sun) { const vec3 m = (r.lo + r.hi) * .5f; const vec4 q = v * vec4{m.x, m.y, m.z, 1}; const float R = length(r.hi - r.lo) * .5f, w = std::max(std::fabs(q.x), std::fabs(q.y)) - R; int as = 0; while (as < P.nlod - 1 && d > eyes[as] && N.serves[k * 3 + size_t(as) + 1] >= 0) as++; for (int c = 0; c < KEPT; c++) if (cast[c] >= 0) { float& x = need[std::max(cast[c], as)]; x = std::min(x, w - mapSide(c) * 1.06f); } } }      // no finer than the eye would see it from here: a tree far off may throw its shadow to one's feet at sunset, softened by the way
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
static size_t came = 0; size_t piecesCome() { return came; }      // so many were brought since the start
size_t Renderer::piecesHeld() const { return (squares ? squares->held : 0) + (stock ? stock->held : 0); }      // bytes on the card
static Ahead ahead;
// What stands round the start, before one sees it: read, unpacked and packed for the card by several threads, while this one lays it onto the card and keeps the picture of the start alive. Until nothing is on its way any more and nothing new was wanted for a while
void nearLoads(Renderer& r, const Camera& c) {
#ifdef __EMSCRIPTEN__
    (void)r; (void)c;
#else
    static const bool off = getenv("ONEBYONE"); const size_t first = came; const auto tell = [&] { char s[60]; snprintf(s, sizeof s, "%zu brought", came - first); load::tell(s, .9f + .09f * (1 - 1 / (1 + float(came - first) / 150))); load::pump(); };
    if (off) for (int k = 0; k < 3000 && !r.stepNearby(c, 4); k++) tell(); else { Ahead::on = true; ahead.several(std::clamp(processors() - 1, 1, 3)); }      // each holds a file and its pieces for a moment: more than three are too much for 8 GB
    const double t0 = nowSeconds(); double last = t0; /* a piece for which there is no room would be asked for again and again */ size_t had = came; for (int k = 0, still = 0; k < 40000 && still < 18 && nowSeconds() - t0 < 90 && nowSeconds() - last < 8; k++) { r.stepNearby(c, 4); tell(); const bool waits = ahead.busy(Job::SQUARE) + ahead.busy(Job::PACK) > 0; still = came == had && !waits ? still + 1 : 0; if (came == had && waits) std::this_thread::sleep_for(std::chrono::milliseconds(1)); if (came != had) last = nowSeconds(); had = came; }
    Ahead::on = false; ahead.several(1); fprintf(stderr, "%zu pieces round the start\n", came - first);
#endif
}
// Where the parts of a square stand in the list, run by run: a: the first of its runs. Their places stay for the next time
template <class K1> void Renderer::placeKinds(size_t a, const std::vector<std::vector<K1>>& kinds) {
    if (parts.empty()) parts.push_back({0, 0, uint8_t(NCLASS - 1)}); if (partRoom.size() < chunks.size()) partRoom.resize(chunks.size(), 0);
    for (size_t j = 0; j < kinds.size() && a + j < chunks.size(); j++) { const size_t k = a + j; auto& q = chunks[k]; auto& K = kinds[j]; if (partRoom[k] < K.size()) q.part = uint32_t(parts.size()), partRoom[k] = uint8_t(K.size()), parts.resize(parts.size() + K.size()); q.parts = 0; for (auto& x : K) parts[q.part + q.parts++] = {x.first, x.count, x.cls}; }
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
static void needed(int s, size_t k) { static const char* to = getenv("NEARLIST"); static FILE* f = to ? fopen(to, "w") : nullptr; if (f) fprintf(f, "%s\n", Near::name(s, k).c_str()), fflush(f); }
// A version has come or gone: its model shows another one, and so does the one that this stands in for
void Renderer::shown(size_t k) { showThing(nearby, pg, thingAt, seats, thinAt, k); for (int q : {nearby.leads[k], nearby.stands[k], nearby.treeOf[k]}) if (q >= 0) showThing(nearby, pg, thingAt, seats, thinAt, size_t(q)); }
void Renderer::letGo(int s, size_t k) {
    auto& N = nearby; if (!N.have[s][k]) return; N.have[s][k] = 0; if (s) stock->drop(thingAt[k]); else { for (auto& q : squareAt[k]) squares->drop(q); squareAt[k].clear(); } if (!s) showCell(N, cells, size_t(N.square[k].cell)); else shown(size_t(N.thing[k].k)); }
// Brings at most so many files; true: all that is needed at once is there
// By the tier: metres before a version of a thing is needed that it is asked for, metres after which one goes that nobody needs, the same of a square. They are what a card holds in vain, 15 to 25 megabytes on a telephone with the numbers of a strong computer; along a walk through the whole campus no more is late with these
static const struct { float ask, keep, square; } MARGIN[3] = {{6, 14, 40}, {9, 18, 50}, {9, 24, 60}};
static double gPart[5]; static int gSync = 0; struct Part_ { int k; double t = nowSeconds(); void end() { if (k >= 0) gPart[k] += (nowSeconds() - t) * 1000; k = -1; } ~Part_() { end(); } };      // PIECES=1: where the time goes
bool Renderer::stepNearby(const Camera& c, int most) {
    const double begun = nowSeconds(); until = lacks && most == 1 && spare > 0 ? begun + spare * .001 : 0; struct Took { Renderer& r; double t; size_t had = came; ~Took() { r.tookPieces = float((nowSeconds() - t) * 1000); static const bool tell = getenv("PIECES"); if (tell && r.tookPieces > .3f) fprintf(stderr, "pieces: %.2f ms for %zu  ask %.2f squares %.2f lay %.2f rank %.2f rest %.2f  %d at once\n", double(r.tookPieces), came - had, gPart[0], gPart[1], gPart[2], gPart[3], gPart[4], gSync); for (double& x : gPart) x = 0; gSync = 0; } } took{*this, begun};      // while something that shows is missing, more than one as long as the page has time to spare (hold.cpp)
    const vec3 eye = c.p; static float fovWas = 0; static vec3 dirWas{0, 0, 0}; const bool turned = std::fabs(c.fov - fovWas) > 2 || (c.fov < 46 && dot(dirWas, c.dir()) < .9986f);
    auto& N = nearby; if (N.none() || !stock) return true; if (N.have[1].size() != N.thing.size()) arrive();
    Part_ p0{0}; static vec3 was{1e9f, 0, 0}; static bool lit = false; static long groupsWere = -1; static float dayWas = -9, rangeWas = 0; static vec3 sunWas{0, 0, 0}; const vec3 sun = sunDirOf(look); static int turn = 0; if (!(turned || length(eye - was) > 12 || groupsWere != grouped || dayWas != dayShown || lit != festoon() || rangeWas != gQ.detail || dot(sun, sunWas) < .9996f)) { turn = (turn + 1) % 16; if (!turn) was = eye; askNearby(c, turn); } else { was = eye; fovWas = c.fov; dirWas = c.dir(); lit = festoon(); groupsWere = grouped; dayWas = dayShown; rangeWas = gQ.detail; sunWas = sun; askNearby(c); }
    bool all = true; const std::string dir = N.dir.empty() ? std::string("cooked/") : N.dir; static std::vector<std::pair<float, int>> want; Slabs::Mesh mesh; std::vector<Vtx> v; std::vector<uint64_t> e; std::vector<uint32_t> i;
    // what has been left far behind goes at once, what may be wanted again soon when room is short, the farthest first
    auto comes = [&](size_t k) { for (int l = 0; l < 3; l++) if (const int q = N.serves[k * 3 + size_t(l)]; q >= 0 && !N.have[1][size_t(q)] && N.away[1][size_t(q)] <= 0 && N.thing[size_t(q)].ni) return true; return false; };
    auto stands = [&](size_t t) { const size_t k = size_t(N.thing[t].k); if (comes(k)) return true; if (const int f = N.stands[k]; f >= 0) { bool there = false; for (size_t l = 0; l < 3; l++) if (const int q = N.serves[size_t(f) * 3 + l]; q >= 0) there |= N.have[1][size_t(q)] != 0; if (!there && comes(size_t(f))) return true; } const int n = N.leads[k]; if (n < 0) return false; if (lacksBole(N, size_t(n))) return true; for (int l = 0; l < 3; l++) if (const int q = N.serves[size_t(n) * 3 + size_t(l)]; q >= 0 && N.have[1][size_t(q)]) return false; return comes(size_t(n)); };      // in for another version that is still on its way, a near tree for the one seen from afar, or that for the near one or its trunk
    for (int s = 0; s < 2; s++) { const auto& D = N.away[s]; auto& S = *(s ? stock : squares); const size_t room = (s ? ROOM[tierNow()].things : ROOM[tierNow()].squares) << 20; const float far = s ? MARGIN[tierNow()].keep : MARGIN[tierNow()].square; int who = -1; float gone = (s ? MARGIN[tierNow()].ask : Near::MORE) + 2; for (size_t k = 0; k < D.size(); k++) if (N.have[s][k] && D[k] > gone && !(s && stands(k))) { if (D[k] > far) letGo(s, k); else gone = D[k], who = int(k); } if (S.bytes > room && who >= 0) letGo(s, size_t(who)); }
    p0.end(); {   // squares
        Part_ p1{1};
        const bool aside = Ahead::on && most < 9 && !gCan.shares; if (aside) ahead.tidy(nowSeconds()); const auto& D = N.away[0]; want.clear(); for (size_t k = 0; k < D.size(); k++) if (!N.have[0][k] && D[k] < Near::MORE && N.square[k].ni) want.push_back({D[k], int(k)}); std::sort(want.begin(), want.end());
        for (auto& w : want) {
            const size_t k = size_t(w.second); auto& q = N.square[k]; const std::string f = dir + Near::name(0, k); const bool must = q.light ? q.gate != 0 : w.first < 22 - N.reach;      // the others may be late: a far square stands there until then
            if (!here(f)) { all &= !must; continue; } const bool later = aside && (!must || Ahead::helpers > 1); std::unique_ptr<Made> m; if (aside && most > 0) m = ahead.take(Job::SQUARE, k); if (later && !m && (ahead.asked(Job::SQUARE, k) || ahead.busy(Job::SQUARE) >= size_t(Ahead::helpers) + 2)) continue; if ((m || !later) && most-- <= 0 && nowSeconds() > until) { all &= !must; break; } if (must) needed(0, k);
            Job j; if (!m) { j.kind = Job::SQUARE; j.k = k; j.file = f; j.tier = webTier; j.sides = squares->sides; j.nv = q.nv; j.ni = q.ni; for (int c = q.from; c < q.to; c++) j.counts.push_back(chunks[size_t(c)].count); if (later) { ahead.ask(std::move(j)); continue; } gSync++; m.reset(new Made); makeSquare(j, *m); } if (!m->good) { fprintf(stderr, "%s is missing or damaged\n", f.c_str()); q.ni = 0; continue; }
            placeKinds(size_t(q.from), m->kinds); if (m->part.empty()) { if (gCan.shares) shareSquare(size_t(q.from), size_t(q.to), m->v, m->i), settleShares(), turnTriangles(m->i.data(), m->i.size()); cutSquare(j, *m); } auto& at = squareAt[k]; at.clear(); bool well = true;
            for (auto& p : m->part) { if (!well) break; at.push_back({}); well = squares->put(at.back(), p.mesh, p.i.data(), uint32_t(p.i.size())); const uint32_t by = at.back().at - uint32_t(p.from); uint32_t rel = uint32_t(p.from); for (size_t c = size_t(q.from) + p.c0; c < size_t(q.from) + p.c1 && well; c++) { auto& h = chunks[c]; for (uint32_t x = h.part; x < h.part + h.parts; x++) parts[x].first += by; h.first = rel + by; rel += h.count; } }
            if (!well) { fprintf(stderr, "no room for a square\n"); for (auto& x : at) squares->drop(x); at.clear(); return true; } N.have[0][k] = 1; came++; showCell(N, cells, size_t(q.cell)); auto& C = cells[size_t(q.cell)]; spoil(C.lo, C.hi); lampsAnew(C.lo, C.hi); /* its shadows were those of the light version, or of the far one */ } }
    return bringThings(eye, std::max(0, most)) && all;
}
// Things: a pack is opened once for all of it that is wanted now or in a while
bool Renderer::bringThings(vec3 eye, int most) {
    {
        auto& N = nearby; bool all = true; const std::string dir = N.dir.empty() ? std::string("cooked/") : N.dir; static std::vector<std::pair<float, int>> want; Slabs::Mesh mesh; std::vector<Vtx> v; std::vector<uint64_t> e; std::vector<uint32_t> i; const auto& D = N.away[1];
        const bool aside = Ahead::on && most < 9 && !gCan.shares; auto lay = [&](Made::One& o) {      // one thing onto the card; false: there is no room
            auto& T = N.thing[size_t(o.t)]; if (N.have[1][size_t(o.t)] || !T.ni) return true; if (!o.good) { fprintf(stderr, "a thing of %s is missing or damaged\n", Near::name(1, size_t(T.pack)).c_str()); T.ni = 0; return true; } const size_t k = size_t(T.k); const uint32_t had = pg[k].count[0] + pg[k].count[1] + pg[k].count[2];
            if (!stock->put(thingAt[size_t(o.t)], o.mesh, o.i.data(), uint32_t(o.i.size()), shelfOf(kindP[k]))) { fprintf(stderr, "no room for a thing\n"); return false; } seats[size_t(o.t)] = o.mesh.seat; thinAt[size_t(o.t)] = o.thin; N.have[1][size_t(o.t)] = 1; came++; shown(k); if (!had && world->protos[k].shadow) for (auto& r : pg[k].r) if (boxDist(eye, r.lo, r.hi) < 900) spoil(r.lo, r.hi); return true; };
        Part_ p2{2}; if (aside) { if (most > 0) if (size_t p = 0; auto m = ahead.next(Job::PACK, p)) { for (auto& o : m->thing) if (!lay(o)) break; return true; } if (ahead.busy(Job::PACK) > size_t(Ahead::helpers)) return true; }
        // A model of which nothing stands there yet gets its lightest version first, if that is much lighter than the one that is wanted, and what shows from here has to be there before the first picture
        p2.end(); Part_ p3{3}; bool any = false; for (size_t t = 0; t < D.size() && !any; t++) any = D[t] < MARGIN[tierNow()].ask && !N.have[1][t] && N.thing[t].ni; if (any) {      // mostly nothing is missing, and then no pack has to be looked at
        static std::vector<float> rank, first; static std::vector<uint8_t> must; first.assign(N.pack.size(), 1e9f); must.assign(N.pack.size(), 0); rank.assign(D.begin(), D.end()); static std::vector<uint8_t> asked; asked.assign(pg.size(), 0); for (size_t t = 0; t < D.size(); t++) if (const auto& T = N.thing[t]; D[t] <= 0 && !N.have[1][t] && T.ni) asked[size_t(T.k)] = 1;
        for (size_t k = 0; k < asked.size(); k++) if (const PG& G = pg[k]; asked[k] && !(G.count[0] | G.count[1] | G.count[2])) {
            int best = -1, light = -1; for (int l = 0; l < 3; l++) if (const int t = N.serves[k * 3 + size_t(l)]; t >= 0 && N.thing[size_t(t)].ni) { if (best < 0 || D[size_t(t)] < D[size_t(best)]) best = t; light = t; } if (best < 0) continue; const int t = N.thing[size_t(light)].ni * 2 < N.thing[size_t(best)].ni ? light : best; const Proto& P = world->protos[k]; if (k < live.size() && !live[k]) continue; const bool lent = !N.lent.empty() && D[size_t(best)] == -1.f && N.lent[size_t(best)] > 0;      // only what a glass front mirrors asks for it (lend), from another place: nobody misses it here
            bool shows = false; if (!lent) { const float last = P.dist[std::max(0, P.nlod - 1)] * instRange * gQ.detail; for (size_t j = 0; j < G.r.size() && !shows; j++) { const auto& r = G.r[j]; const float d1 = boxDist(eye, r.lo, r.hi); shows = r.on && d1 < last && reach(uint32_t(k), world->inst[k][r.first]) > .004f * d1 /* a few pixels and more, as the cook has it that lays these together */ && Sight::group(uint32_t(k), uint32_t(j)) && !(occOn && occ.hidden(r.lo, r.hi)); } } rank[size_t(t)] = shows ? -1e6f : std::min(rank[size_t(t)], -1.f); if (shows) must[size_t(N.thing[size_t(t)].pack)] = 1; }
        for (size_t t = 0; t < rank.size(); t++) if (!N.have[1][t] && N.thing[t].ni) { float& x = first[size_t(N.thing[t].pack)]; x = std::min(x, rank[t]); }
        want.clear(); for (size_t p = 0; p < first.size(); p++) if (first[p] < MARGIN[tierNow()].ask) want.push_back({first[p], int(p)}); std::sort(want.begin(), want.end());
        for (auto& w : want) {
            const size_t p = size_t(w.second); const std::string f = dir + Near::name(1, p); if (!here(f)) { all &= !must[p]; continue; } if (aside) {
                if (ahead.busy(Job::PACK) > size_t(Ahead::helpers) + 2) return true; Job j; j.kind = Job::PACK; j.k = p; j.file = f; j.tier = webTier; for (int t = N.pack[p].first; t < N.pack[p].second; t++) if (auto& T = N.thing[size_t(t)]; !N.have[1][size_t(t)] && T.ni && rank[size_t(t)] <= MARGIN[tierNow()].ask + 5) j.want.push_back({t, T.at, T.size, T.nv, T.ni, thins(kindP, T.k)}); if (!j.want.empty()) ahead.ask(std::move(j)); continue; }
            if (most-- <= 0 && nowSeconds() > until) { for (size_t q = size_t(&w - want.data()); q < want.size(); q++) all &= !must[size_t(want[q].second)]; return all; } if (must[p]) needed(1, p); std::vector<uint8_t> file; readFile(f, file);
            for (int t = N.pack[p].first; t < N.pack[p].second; t++) {
                auto& T = N.thing[size_t(t)]; if (N.have[1][size_t(t)] || !T.ni || rank[size_t(t)] > MARGIN[tierNow()].ask + 5) continue; Ark a; a.out = false; a.tier = webTier; v.clear(); e.clear(); i.clear(); if (size_t(T.at) + T.size <= file.size()) a.d.assign(file.begin() + std::ptrdiff_t(T.at), file.begin() + std::ptrdiff_t(T.at + T.size)), pieceArk(a, 1, v, e, i); else a.good = false; if (!a.good || v.size() != T.nv || i.size() != T.ni) { fprintf(stderr, "%s is missing or damaged\n", f.c_str()); T.ni = 0; continue; }
                const size_t k = size_t(T.k); const uint32_t had = pg[k].count[0] + pg[k].count[1] + pg[k].count[2]; if (gCan.shares) shareThing(k, v, i), turnTriangles(i.data(), i.size()); const Thin light = thins(kindP, T.k) ? thinned(v, i) : Thin{}; Slabs::things(v.data(), v.size(), mesh); if (!stock->put(thingAt[size_t(t)], mesh, i.data(), uint32_t(i.size()), shelfOf(kindP[k]))) { fprintf(stderr, "no room for a thing\n"); return true; } seats[size_t(t)] = mesh.seat; thinAt[size_t(t)] = light; N.have[1][size_t(t)] = 1; came++; shown(k);
                if (!had && world->protos[k].shadow) for (auto& r : pg[k].r) if (boxDist(eye, r.lo, r.hi) < 900) spoil(r.lo, r.hi); }      // nothing had cast a shadow there
        }
        }
        // Meshes come and go in all sizes, and in time the slabs would be half empty: when there is nothing else to do what lies in the emptiest one is read once more into the others
        p3.end(); Part_ p4{4}; if (static int turn = 0, slab = -1, moved = 0; ++turn % 12 == 0) { static size_t at = 0; static std::vector<int> leave;      // slab: the one that is being emptied, thing by thing from `at` on; leave: until which turn one is let be whose things fit nowhere else
            if (slab < 0 || !stock->thin(size_t(slab))) slab = stock->sparse([&](int k) { return size_t(k) < leave.size() && leave[size_t(k)] > turn; }), at = 0, moved = 0;
            if (slab >= 0) { while (at < N.thing.size() && !(N.have[1][at] && int(Slabs::slabOf(thingAt[at].at)) == slab)) at++; if (at == N.thing.size()) { if (!moved) leave.resize(std::max(leave.size(), size_t(slab) + 1), 0), leave[size_t(slab)] = turn + 1800, slab = -1; at = 0; moved = 0; return all; }
                const auto& P = N.pack[size_t(N.thing[at].pack)]; const size_t p1 = size_t(N.thing[at].pack); const std::string f = dir + Near::name(1, p1); if (!here(f)) return all;
                if (aside) {      // read by the helper as well; whatever has gone or moved meanwhile stays as it is
                    auto m = ahead.take(Job::MOVE, p1); if (!m) { Job j; j.kind = Job::MOVE; j.k = p1; j.file = f; j.tier = webTier; for (int q = P.first; q < P.second; q++) if (const auto& T = N.thing[size_t(q)]; N.have[1][size_t(q)] && int(Slabs::slabOf(thingAt[size_t(q)].at)) == slab) j.want.push_back({q, T.at, T.size, T.nv, T.ni, thins(kindP, T.k)}); ahead.ask(std::move(j)); return all; }
                    at = size_t(P.second); stock->avoid = slab; for (auto& o : m->thing) { auto& was = thingAt[size_t(o.t)]; if (!o.good || !N.have[1][size_t(o.t)] || int(Slabs::slabOf(was.at)) != slab) continue; Slabs::Spot now; if (!stock->put(now, o.mesh, o.i.data(), uint32_t(o.i.size()), shelfOf(kindP[size_t(N.thing[size_t(o.t)].k)]))) continue; stock->drop(was); was = now; seats[size_t(o.t)] = o.mesh.seat; thinAt[size_t(o.t)] = o.thin; shown(size_t(N.thing[size_t(o.t)].k)); moved++; } stock->avoid = -1; return all; }
                std::vector<uint8_t> file; readFile(f, file); at = size_t(P.second); stock->avoid = slab; for (int q = P.first; q < P.second; q++) {
                    const auto& T = N.thing[size_t(q)]; auto& was = thingAt[size_t(q)]; if (!N.have[1][size_t(q)] || int(Slabs::slabOf(was.at)) != slab || size_t(T.at) + T.size > file.size()) continue; Ark a; a.out = false; a.d.assign(file.begin() + std::ptrdiff_t(T.at), file.begin() + std::ptrdiff_t(T.at + T.size)); v.clear(); e.clear(); i.clear(); pieceArk(a, 1, v, e, i); if (!a.good || v.size() != T.nv || i.size() != T.ni) continue;
                    if (gCan.shares) turnTriangles(i.data(), i.size()); const Thin light = thins(kindP, T.k) ? thinned(v, i) : Thin{}; Slabs::things(v.data(), v.size(), mesh); Slabs::Spot now; if (!stock->put(now, mesh, i.data(), uint32_t(i.size()), shelfOf(kindP[size_t(T.k)]))) continue; stock->drop(was); was = now; seats[size_t(q)] = mesh.seat; thinAt[size_t(q)] = light; shown(size_t(T.k)); moved++; } stock->avoid = -1; } }
        return all; }
}
