// Which pieces of the world a frame draws: the lists of all its passes (the picture and every part of the shadow maps) are made together before anything is drawn, shared out among the threads.
#include <bitset>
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
#include <unordered_map>
#include <cstring>
#include <string>
#ifdef __EMSCRIPTEN__
#define GL_GLEXT_PROTOTYPES
#define WEBGL_GLEXT_PROTOTYPES
#include <webgl/webgl1_ext.h>
#endif
// All off until each is shown to save time, the processor's work included, and not only triangles. wedge: on since 24 December: 5 to 9 ms less a frame in three runs over the twelve places on a card shared with others, pictures equal to the bit.
#ifdef __EMSCRIPTEN__
static const int kFarWorld = 0;      // online squares come and go with the walker, and far ones have a plain form of their own
#else
static const int kFarWorld = 1;
#endif
Switch gSwitch[SW_COUNT] = {{"wedge", "nearest shadow map: only what can shade the view", 1}, {"farshade", "shadow maps: versions for the distance they serve", 0}, {"strips", "shadow maps: moved in steps of 16 texels", 0}, {"slim", "shadow maps: a corner once for all that share its place", 0}, {"blockers", "what near walls and ground hide is left out", 0}, {"twin", "two sets of pictures to draw into, by turns", 0}, {"skyline", "the city beyond the near blocks (put out: nothing stands there)", 1}, {"nearfirst", "trees and leaves: the near ones drawn first", 0}, {"order", "things: triangles in the order in which neighbours share corners", 0}, {"runs", "still world: each piece beyond 200 m is asked whether buildings hide it, not only its square of 64 m", 0}, {"coarse", "plainer versions of trees and things from two thirds of the usual distance on", 0},
    {"seen", "what no eye can see from this square of 16 m is left out (sight.cpp)", !kFarWorld /* a browser; natively the world changes daily and the table of what can be seen would be a day behind, and what it saves went into finer trees far off: another picture */}, {"distant", "far squares of the still world, with the parts on them, as one coarse mesh (distant.cpp)", 1}, {"plants", "far trees and shrubs as pictures (plants.cpp)", 1}, {"kept", "shadow maps kept round the walker, what moves in a map of its own", 1}, {"slimtaa", "tiers 0 and 1: the picture is put together from fewer neighbours", 1},
    {"step", "tier 2: the horizon that hides what stands behind houses is worked out anew after a step of 15 cm and not in every picture, as the lower tiers do after 30 cm; a few points at the edges of houses can be missing (occlude.cpp)", 0}, {"farworld", "still world: coarser versions where nobody can tell them apart", kFarWorld}, {"nearby", "lists: only what stands near enough is asked, on all processors", 1}, {"faces", "exposure: faces close before the lens count more than what is behind them (facelight.cpp)", 1}, {"sits", "people in rooms, a sum: 1 whom no sun reaches throws no shadow, 2 what lies about is drawn kind by kind at once, 4 heads outside the picture are left out, 8 so is who sits outside it, 16 small things far off too, 32 legs under a table and shadows coarser sooner, 64 their hair too", 127}, {"worn", "people: all that somebody has on in one draw (person.cpp: Worn); off until it was measured on real chips", 0}, {"veil", "bare crowns: twigs thinner than a pixel are a haze over the picture (veil.frag); off until the haze knows the shade: on College Walk at noon in December, behind the houses, it shone as in the sun", 0}, {"openshade", "camera: when nothing near stands in the sun, under a clear sky, shaded walls are a middle grey and the sky does not burn (camera.glsl); waits for side A's word", 0}};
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
static const float ROAM = 8;      // metres the eye may go before the near squares are looked for anew
static const float far_ = getenv("DETAIL") ? float(atof(getenv("DETAIL"))) : 1.f;      // to compare: finer versions farther out
static float farthest(float range) { return range * far_ * gQ.detail * std::max(1.f, 1 / tierOf(tierNow()).detail); }      // the most that choose() takes for any thing
bool Renderer::hoodServes(vec3 eye, float bias) const { return hood.ok && sw(SW_NEARBY) && bias >= hood.bias && hood.range == farthest(instRange) && length(eye - hood.eye) <= ROAM; }
// All squares, one behind the other, and the pieces of the city they lie in: squares that lie together are asked together whether buildings hide them, near by in pieces of 24 m, farther off of 64 m.
void Renderer::layHood() {
    auto& N = hood; auto& A = N.all; std::vector<size_t> from(pg.size() + 1); for (size_t k = 0; k < pg.size(); k++) from[k + 1] = from[k] + pg[k].r.size(); const size_t n = from.back(); A.size(n); N.wide.resize(n);
    parallelFor(int(pg.size()), [&](int q) { const size_t k = size_t(q); auto& P = world->protos[k]; auto& R = pg[k].r; float most = 0; for (int l = 0; l < P.nlod; l++) most = std::max(most, P.dist[l]);
        for (size_t j = 0, i = from[k]; j < R.size(); j++, i++) { const bool drives = P.vehicle && (world->inst[k][R[j].first].ex[0] & 16); A.thing[i] = uint32_t(k); A.at[i] = uint32_t(j); A.far[i] = most; A.cell[i] = drives ? ~0u : 0; for (int c = 0; c < 3; c++) { A.box[c][i] = drives ? -1e6f /* anywhere */ : (&R[j].lo.x)[c]; A.box[c + 3][i] = drives ? 1e6f : (&R[j].hi.x)[c]; } } }, 32);
    static const int G = 512; N.cells.clear(); size_t small = 0; std::vector<uint32_t> have; for (int far = 0; far < 2; far++) { auto& to = far ? N.wide : A.cell; have.assign(size_t(G) * G, ~0u); auto in = [&](float lo, float hi) { return size_t(std::max(0, std::min(G - 1, int(std::floor((lo + hi) / 2 / (far ? 64.f : 24.f))) + G / 2))); };
        for (size_t i = 0; i < n; i++) { if (A.box[3][i] > 9e5f) { to[i] = ~0u; continue; } auto& q = have[in(A.box[1][i], A.box[4][i]) * G + in(A.box[0][i], A.box[3][i])]; if (q == ~0u) q = uint32_t(N.cells.size()), N.cells.push_back({{1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}}); to[i] = q; auto& c = N.cells[q]; c.lo = vmin(c.lo, {A.box[0][i], A.box[1][i], A.box[2][i]}); c.hi = vmax(c.hi, {A.box[3][i], A.box[4][i], A.box[5][i]}); } if (!far) small = N.cells.size(); }
    N.from.assign(small + 1, 0); for (uint32_t c : A.cell) if (c != ~0u) N.from[c + 1]++; for (size_t k = 0; k < small; k++) N.from[k + 1] += N.from[k]; N.in.resize(N.from[small]); std::vector<uint32_t> to(N.from.begin(), N.from.end() - 1); for (size_t i = 0; i < n; i++) if (A.cell[i] != ~0u) N.in[to[A.cell[i]]++] = uint32_t(i);
    std::vector<std::atomic<uint64_t>>(N.cells.size()).swap(N.band); N.bandEye = {1e9f, 0, 0};
}
void Renderer::lookHood(vec3 eye, float bias) {      // bias: the least that will be asked for
    if (!sw(SW_NEARBY) || (hoodServes(eye, bias) && hood.bias > bias * .6f)) return;
    auto& N = hood; if (!N.ok) layHood(); N.eye = eye; N.bias = bias * .9f; N.range = farthest(instRange); const auto& A = N.all; auto& B = N.near; const int parts = 32; const size_t all = A.at.size(); static std::vector<std::vector<uint32_t>> bit(parts); static std::vector<size_t> from(parts + 1); const float reach = N.range / N.bias + 1e-4f;
    parallelFor(parts, [&](int q) { auto& t = bit[size_t(q)]; const size_t a = all * size_t(q) / parts, b = all * size_t(q + 1) / parts; t.resize(b - a + 1); size_t n = 0; auto most = [](float p, float q) { return p > q ? p : q; }; const float *x0 = &A.box[0][0], *y0 = &A.box[1][0], *z0 = &A.box[2][0], *x1 = &A.box[3][0], *y1 = &A.box[4][0], *z1 = &A.box[5][0], *f = &A.far[0]; uint8_t in[256];
        for (size_t i = a; i < b; i += 256) { const size_t m = std::min<size_t>(256, b - i); for (size_t j = 0; j < m; j++) { const size_t k = i + j; const float x = most(most(x0[k] - eye.x, eye.x - x1[k]), 0.f), y = most(most(y0[k] - eye.y, eye.y - y1[k]), 0.f), z = most(most(z0[k] - eye.z, eye.z - z1[k]), 0.f), r = f[k] * reach + ROAM + .5f; in[j] = x * x + y * y + z * z <= r * r; } /* beyond it choose() finds no version for the distance, wherever within ROAM the eye is */ for (size_t j = 0; j < m; j++) { t[n] = uint32_t(i + j); n += in[j]; } } t.resize(n); });
    size_t n = 0; for (int q = 0; q < parts; q++) { from[size_t(q)] = n; n += bit[size_t(q)].size(); } B.size(n);
    parallelFor(parts, [&](int q) { auto& t = bit[size_t(q)]; const size_t o = from[size_t(q)], m = t.size(); auto copy = [&](auto& to, auto& of) { for (size_t i = 0; i < m; i++) to[o + i] = of[t[i]]; }; copy(B.thing, A.thing); copy(B.at, A.at); for (int c = 0; c < 6; c++) copy(B.box[c], A.box[c]);
        for (size_t i = 0; i < m; i++) { const size_t k = t[i]; B.far[o + i] = A.far[k] * N.range; B.cell[o + i] = std::max(std::fabs((A.box[0][k] + A.box[3][k]) / 2 - eye.x), std::fabs((A.box[1][k] + A.box[4][k]) / 2 - eye.y)) < 280 ? A.cell[k] : N.wide[k]; } });
    N.ok = true;
}
static const float SPENT = Sight::MOST;
// Which copies of a group show: each asks whether a house hides it and whether an eye here can see it at all. Both answers stay until the horizon is a new one (after 30 cm of walking on the lower tiers), so they are kept, a bit for each copy,
// and a group that stands wholly in the picture is then put on the list without a look at its copies. no: the number of the horizon and of what can be seen from here, 0: this model's copies stand elsewhere since (askAnew); left: how many have not been asked yet; shown: how many of the others show; bit: a word for every 64 copies, those that have been asked, and after them as many for those that show
// then: the horizon ahead for which those that are known have been asked too (lookAhead), later: what came of it
struct Sift { uint32_t no = 0, left = 0, shown = 0; std::vector<uint64_t> bit; uint32_t then = 0, with = 0; std::vector<uint64_t> later; }; static std::vector<std::vector<Sift>> gSift; static uint32_t gSiftNo = 0; static uint32_t gChanged = 0 /* goes up with every change of a model's copies or versions */;
void Renderer::askAnew(size_t k) { gChanged++; if (coming.k == k) coming = {}; /* half a row of them is worth nothing now */ if (k < gSift.size()) for (auto& s : gSift[k]) s.no = s.then = 0; }
bool Renderer::sightServes(vec3 eye, float bias) const { auto& N = inSight; return N.ok && sw(SW_NEARBY) && N.grouped == grouped && N.turn == Sight::turn() && bias >= N.bias && N.range == farthest(instRange) * SPENT && length(eye - N.eye) <= ROAM; }
void Renderer::lookSight(vec3 eye, float bias) {
    { static uint32_t was[2] = {~0u, 0}; const uint32_t now[2] = {occ.turn, Sight::turn()}; if (memcmp(was, now, sizeof now)) { memcpy(was, now, sizeof now); gSiftNo++; } }
    if (!sw(SW_NEARBY) || !Sight::known() || (sightServes(eye, bias) && inSight.bias > bias * .6f)) return;
    auto& N = inSight; auto& Q = N.of; N.eye = eye; N.bias = bias * .9f; N.range = farthest(instRange) * SPENT; N.turn = Sight::turn(); N.grouped = grouped; N.first.assign(pg.size() + 1, 0); Q.at.clear(); Q.thing.clear(); Q.far.clear(); for (auto& b : Q.box) b.clear();
    for (size_t k = 0; k < pg.size(); k++) { N.first[k] = uint32_t(Q.at.size()); auto& P = world->protos[k]; auto& R = pg[k].r; size_t many = R.size(); const uint32_t* some = Sight::groups(uint32_t(k), many); if (!some || R.empty()) many = R.size(); /* none: set aside */ if (!many) continue; float far = 0; for (int l = 0; l < P.nlod; l++) far = std::max(far, P.dist[l]); far *= N.range; const float reach = far / N.bias + ROAM + .5f;
        for (size_t nth = 0; nth < many; nth++) { const uint32_t at = some ? some[nth] : uint32_t(nth); const Range& r = R[at]; const bool drives = P.vehicle && (world->inst[k][r.first].ex[0] & 16); if (!drives && boxDist(eye, r.lo, r.hi) > reach) continue; Q.at.push_back(at); Q.thing.push_back(uint32_t(k)); Q.far.push_back(far); for (int c = 0; c < 3; c++) Q.box[c].push_back(drives ? -1e6f : (&r.lo.x)[c]), Q.box[c + 3].push_back(drives ? 1e6f : (&r.hi.x)[c]); } }
    N.first[pg.size()] = uint32_t(Q.at.size()); N.ok = true; gChanged++; gSift.resize(pg.size()); for (size_t k = 0; k < pg.size(); k++) if (N.first[k + 1] > N.first[k] && gSift[k].size() != pg[k].r.size()) gSift[k].assign(pg[k].r.size(), {});
}
vec2 Renderer::bandOf(uint32_t c) const { auto& a = hood.band[c]; uint64_t v = a.load(std::memory_order_relaxed); vec2 b; if (!v) { b = occ.band(hood.cells[c].lo, hood.cells[c].hi); memcpy(&v, &b, 8); a.store(v, std::memory_order_relaxed); } else memcpy(&b, &v, 8); return b; }      // two threads at the same one find the same
static bool gVehicles = false;      // choose: for a picture like the one before only vehicles are asked (asBefore)
static bool gOneByOne = getenv("ONEBYONE") != nullptr;      // to compare: the picture's things asked for one by one, as before 28 December. LISTSAME=1 does both and says whether they find the same
static std::vector<std::vector<Occluder::Told>> told;      // of each thing and square whether buildings hide it: only the lists of pictures ask, one picture after the other
// Which of the near squares a to b reach between the planes and are not too far, a hair's breadth more than seen(), across() and version() say, which are asked after it. The loops are such that four or eight squares are worked out at once.
static void between(const std::vector<float> box[6], const std::vector<float>& far, vec3 eye, float bias, float maxD, size_t a, size_t b, const vec4* pl, int skip, const std::vector<vec4>& more, std::vector<uint32_t>& out) {
    static const size_t W = 256; float low[W]; out.resize(b - a + W); size_t n = 0;
    for (; a < b; a += W) { const size_t m = std::min(W, b - a); { const float *x0 = &box[0][a], *y0 = &box[1][a], *z0 = &box[2][a], *x1 = &box[3][a], *y1 = &box[4][a], *z1 = &box[5][a], *f = &far[a], b1 = 1.0001f / bias; auto most = [](float p, float q) { return p > q ? p : q; };
            for (size_t i = 0; i < m; i++) { const float x = most(most(x0[i] - eye.x, eye.x - x1[i]), 0.f), y = most(most(y0[i] - eye.y, eye.y - y1[i]), 0.f), z = most(most(z0[i] - eye.z, eye.z - z1[i]), 0.f), r = (f[i] < maxD ? f[i] : maxD) * b1 + .01f; low[i] = r * r - (x * x + y * y + z * z); } }
        for (size_t k = 0; k < 6 + more.size(); k++) { if (int(k) == skip) continue; const vec4 p = k < 6 ? pl[k] : more[k - 6]; const float *x = &box[p.x > 0 ? 3 : 0][a], *y = &box[p.y > 0 ? 4 : 1][a], *z = &box[p.z > 0 ? 5 : 2][a], w = p.w + 1e-5f * (std::fabs(p.w) + 3000 * (std::fabs(p.x) + std::fabs(p.y) + std::fabs(p.z)));
            for (size_t i = 0; i < m; i++) { const float d = p.x * x[i] + p.y * y[i] + p.z * z[i] + w; low[i] = d < low[i] ? d : low[i]; } }
        for (size_t i = 0; i < m; i++) { out[n] = uint32_t(a + i); n += low[i] >= 0; } }
    out.resize(n);
}
void Renderer::choose(std::vector<Pick>& out, const vec4 pl[6], vec3 eye, float bias, bool sh, float until, float near, const std::vector<vec4>& more, int map, int part, int parts, bool lamp) const {
    if (!sh && parts < 2 && told.size() != pg.size()) told.resize(pg.size());
    static const bool noTrees = getenv("NOTREES") != nullptr;      // for measuring what stands behind the crowns
    const bool own1 = !sh && until > 1e8f /* the picture itself, not what a glass front mirrors, which another eye sees */, asks = own1 && Sight::known(), away = own1 && Distant::on(); const float instRange1 = this->instRange * gQ.detail * far_ * (own1 ? Sight::reach() : 1.f);      // far_: to compare, finer versions farther out
    const float early = sw(SW_COARSE) ? .65f : 1.f;      // as far as a version serves; the last one, and with it the thing itself, is seen as far as ever
    // Cars change by what can be seen in the picture that is shown, on every tier: sixty metres long rows of them stand along the avenues, and the last version has wheels with six corners
    const float cars = this->instRange * far_ * gQ.detail / tierOf(tierNow()).detail * (own1 ? Sight::reach() : 1.f), shown = std::max(1.f, lodPx * gQ.lines);
    auto version = [&](const Proto& P, float d, int l) { const bool car = P.vehicle && own1; const float instRange = car ? cars : instRange1, lodPx = car ? shown : this->lodPx; auto serves = [&](const Proto& P, int l) { return P.dist[l] * (l < P.nlod - 1 ? instRange * early : instRange); }; if (d < near * bias) { while (l < P.nlod && d > serves(P, l)) l++; if (l >= P.nlod) return l; d = P.body > 0 ? near * bias : std::min(near * bias, P.dist[P.nlod - 1] * instRange); } while (l < P.nlod && d > serves(P, l)) l++; while (l < P.nlod - 1 && d * lodPx > serves(P, l)) l++; return l; };
    auto tell = [&](size_t k, size_t at) -> Occluder::Told& { auto& v = told[k]; if (v.size() < pg[k].r.size()) v.resize(pg[k].r.size()); return v[at]; };
    const float mapFrom = near; const int skip = sh ? 4 : -1; const bool bands = !sh && occOn && hood.bandEye.x == occ.eye.x && hood.bandEye.y == occ.eye.y && hood.bandEye.z == occ.eye.z;
    // told: the answers for whole squares, kept from picture to picture where the horizon stays (each thing is asked by one thread only on that way)
    auto behind = [&](vec3 lo, vec3 hi, uint32_t cell, Occluder::Told* t = nullptr) { if (!occOn) return false; if (gOneByOne) return occ.hidden(lo, hi); /* LISTSAME: it answers for itself, from nothing that is kept */ if (t) return occ.hidden(lo, hi, *t); if (!bands || cell == ~0u) return occ.hidden(lo, hi); auto& c = hood.cells[cell]; if (lo.x < c.lo.x || lo.y < c.lo.y || lo.z < c.lo.z || hi.x > c.hi.x || hi.y > c.hi.y || hi.z > c.hi.z) return occ.hidden(lo, hi); return occ.hidden(lo, hi, bandOf(cell)); };
    bool sifts = false; auto thing = [&](size_t k, bool alone, auto&& squares) {
        auto& G = pg[k]; auto& P = world->protos[k]; near = P.vehicle || sw(SW_FARSHADE) ? mapFrom : 0; const float instRange = P.vehicle && own1 ? cars : instRange1; auto mesh = [&](int l) { const int a = l < P.nlod - 1 ? -1 : sh && mapFrom > 100 ? P.shadeAs : P.farAs; return a < 0 ? ~0u : uint32_t(a); }; const int least = map ? std::max(P.shadowLod, P.wideLod) : P.shadowLod; if ((sh && (!P.shadow || least >= P.nlod)) || !live[k] || ((noTrees || !crowns) && (P.foliage || P.tree)) || (crowns > 1 && ((P.foliage || P.tree) && P.radius > 2.f) != (crowns == 2)) || (P.day && !showDay()) || (P.fair && showDay()) || (P.eve && !festoon()) || (P.snowy && !(weatherNow().depth > .045f))) return; const float maxD = own1 ? std::min(until, Plants::from(uint32_t(k))) : until, most = std::min(maxD, P.dist[P.nlod - 1] * instRange); if (boxDist(eye, G.lo, G.hi) * bias > std::min(until, P.dist[P.nlod - 1] * instRange) || !seen(pl, G.lo, G.hi, skip) || !across(more, G.lo, G.hi)) return;
        const auto& I = world->inst[k]; squares(most, [&](const Range& r, uint32_t cell) { const size_t at = size_t(&r - G.r.data()); if (!r.on || (own1 && eye.z < r.under) || (away && Distant::has(uint32_t(k), uint32_t(at))) || (asks && P.vehicle && !(I[r.first].ex[0] & 16) && !Sight::box(r.lo, r.hi))) return; const float d = boxDist(eye, r.lo, r.hi) * bias; if (d > maxD) return; int l = sh ? least : 0; l = version(P, d, l); if (l >= P.nlod) return; const bool own = P.body > 0; vec3 lo = r.lo, hi = r.hi; if (asks) Sight::tight(uint32_t(k), uint32_t(at), lo, hi); /* what is asked is asked of the narrow box; distances and versions go by the old one, so the picture stays the same */ if ((!own && !G.count[l]) || !seen(pl, lo, hi, skip) || !across(more, lo, hi) || (!sh && (behind(lo, hi, cell, alone && occOn ? &tell(k, at) : nullptr) || front.hidden(lo, hi)))) return;
            // Some of a group may lie outside the picture, so each heavy one is asked for itself. Trees stand 16 m apart and choose their version alone too, and so do heavy things in the picture (chains, hedges, columns): by the distance at which one that
            // stands by itself changes, or a whole square of 16 m would be drawn as finely as the one before the walker's feet. What is light keeps the version of its group.
            static const char* ask = getenv("EACH"); const bool each = (ask ? *ask == 49 : tierNow() < 2) /* at High near hedges keep their fine leaves; below, 1 to 17 per cent fewer triangles */ && own1 && !own && r.on > 1 && l < P.nlod - 1 && G.count[l] / 3 * r.on >= 3000;
            if (!own && (whole || G.count[l] / 3 * r.on < (asks ? 400u : 1500u) || r.on > 4096)) { out.push_back({uint32_t(k), l, &r, r.first, r.on, mesh(l)}); return; }
            bool in = true; { const vec3 far{std::max(std::fabs(r.lo.x - eye.x), std::fabs(r.hi.x - eye.x)), std::max(std::fabs(r.lo.y - eye.y), std::fabs(r.hi.y - eye.y)), std::max(std::fabs(r.lo.z - eye.z), std::fabs(r.hi.z - eye.z))}; for (int q = 0; q < 6 && in; q++) in = q == skip || pl[q].x * (pl[q].x > 0 ? r.lo.x : r.hi.x) + pl[q].y * (pl[q].y > 0 ? r.lo.y : r.hi.y) + pl[q].z * (pl[q].z > 0 ? r.lo.z : r.hi.z) + pl[q].w >= 0; if (in && !asks && more.empty() && ((!own && !each) || version(P, length(far) * bias, l) == l)) { if (G.count[l]) out.push_back({uint32_t(k), l, &r, r.first, r.on, mesh(l)}); return; } }
            Sift* const S = sifts && occOn && !P.vehicle ? &gSift[k][at] : nullptr; const uint32_t words = (r.on + 63) / 64; if (S && (S->no != gSiftNo || S->bit.size() != size_t(words) * 2)) { S->no = gSiftNo; S->left = r.on; S->shown = 0; if (S->then == occ.turn && S->with == Sight::turn() && S->later.size() == size_t(words) * 2) { S->bit.swap(S->later); for (uint32_t w = 0; w < words; w++) S->left -= uint32_t(std::bitset<64>(S->bit[w]).count()), S->shown += uint32_t(std::bitset<64>(S->bit[words + w]).count()); } else S->bit.assign(size_t(words) * 2, 0); S->then = 0; }
            auto add = [&](uint32_t j, int m) { if (!out.empty() && out.back().r == &r && out.back().lod == m && out.back().first + out.back().n == j) out.back().n++; else out.push_back({uint32_t(k), m, &r, j, 1, mesh(m)}); };
            if (S && !S->left && (!S->shown || (in && !own && !each && more.empty() && !front.on))) { if (S->shown == r.on) { out.push_back({uint32_t(k), l, &r, r.first, r.on, mesh(l)}); return; } const uint64_t* show = &S->bit[words]; for (uint32_t j = 0, e; S->shown && j < r.on; j = e) { if (!(show[j / 64] >> (j % 64))) { e = (j / 64 + 1) * 64; continue; } if (!(show[j / 64] >> (j % 64) & 1)) { e = j + 1; continue; } for (e = j + 1; e < r.on && show[e / 64] >> (e % 64) & 1; e++) {} out.push_back({uint32_t(k), l, &r, r.first + j, e - j, mesh(l)}); } return; }
            for (uint32_t j = r.first; j < r.first + r.on; j++) {
                const uint32_t w = (j - r.first) / 64; const uint64_t bit = 1ull << (j - r.first) % 64; const bool known = S && (S->bit[w] & bit); if (known && !(S->bit[words + w] & bit)) continue; const Inst& i = I[j]; const float R = reach(k, i); vec3 lo = i.p - vec3{R, R, R}, hi = i.p + vec3{R, R, R}; int m = l; if (own) { const float e = std::max(0.f, length(i.p - eye) - P.body * i.scale) * bias; if (e > maxD) continue; m = version(P, e, sh ? least : 0); } else if (each) m = std::min(version(P, boxDist(eye, lo, hi) * bias, l), P.nlod - 1); if (m >= P.nlod || !G.count[m]) continue; bounds(k, i, lo, hi, sh ? 2.f : .6f); if (asks) Sight::tight(uint32_t(k), i, lo, hi); if (!seen(pl, lo, hi, skip) || !across(more, lo, hi)) continue;
                if (S && !known) { S->bit[w] |= bit; S->left--; if (occ.hidden(lo, hi) || !Sight::box(lo, hi)) continue; S->bit[words + w] |= bit; S->shown++; } else if (!S && ((!sh && behind(lo, hi, cell)) || (asks && !Sight::box(lo, hi)))) continue; if (!sh && front.hidden(lo, hi)) continue; add(j, m); } });
    };
    auto share = [&](size_t n, int q) { return n * size_t(q) / size_t(parts); };
    static thread_local std::vector<uint32_t> in; auto ask = [&](const Hood::Squares& Q) { for (size_t i = 0, e; i < in.size(); i = e) { const uint32_t k = Q.thing[in[i]]; for (e = i + 1; e < in.size() && Q.thing[in[e]] == k; e++) {} auto& R = pg[k].r; thing(k, false, [&](float, auto&& one) { for (size_t j = i; j < e; j++) one(R[Q.at[in[j]]], Q.cell[in[j]]); }); } };
    if (lamp && hood.ok && sw(SW_NEARBY)) {      // a few metres round a lamp: what lies in the pieces of the city there, without what drives
        const auto& N = hood; const auto& b = N.all.box; const float r = until / bias + .01f; in.clear(); for (size_t c = 0; c + 1 < N.from.size(); c++) if (boxDist(eye, N.cells[c].lo, N.cells[c].hi) <= r) for (uint32_t q = N.from[c]; q < N.from[c + 1]; q++) { const uint32_t i = N.in[q]; if (boxDist(eye, {b[0][i], b[1][i], b[2][i]}, {b[3][i], b[4][i], b[5][i]}) <= r) in.push_back(i); }
        std::sort(in.begin(), in.end()); ask(N.all); }
    else if (!asks && hoodServes(eye, bias)) { auto& Q = hood.near; between(Q.box, Q.far, eye, bias, until, share(Q.at.size(), part), share(Q.at.size(), part + 1), pl, skip, more, in); ask(Q); }
    else if (asks && !gOneByOne && sightServes(eye, bias)) {      // the picture itself: what can be seen from here, many squares at a time, and only what is left the long way
        sifts = true; auto& Q = inSight.of; const size_t k0 = share(pg.size(), part), k1 = share(pg.size(), part + 1); if (gVehicles) { static thread_local std::vector<uint32_t> some; in.clear(); for (size_t k = k0; k < k1; k++) if (world->protos[k].vehicle && inSight.first[k + 1] > inSight.first[k]) between(Q.box, Q.far, eye, bias, until, inSight.first[k], inSight.first[k + 1], pl, skip, more, some), in.insert(in.end(), some.begin(), some.end()); }
        else between(Q.box, Q.far, eye, bias, until, inSight.first[k0], inSight.first[k1], pl, skip, more, in);
        for (size_t i = 0, e; i < in.size(); i = e) { const uint32_t k = Q.thing[in[i]]; for (e = i + 1; e < in.size() && Q.thing[in[e]] == k; e++) {} auto& R = pg[k].r; thing(k, true, [&](float, auto&& one) { for (size_t j = i; j < e; j++) one(R[Q.at[in[j]]], ~0u); }); } }
    else for (size_t k = share(pg.size(), part); k < share(pg.size(), part + 1); k++) thing(k, true, [&](float most, auto&& one) {      // rows: sixteen squares that follow each other are left out by one question
        const auto& G = pg[k]; size_t many = G.r.size(); const uint32_t* some = asks ? Sight::groups(uint32_t(k), many) : nullptr; if (!some || G.r.empty()) many = G.r.size(); /* none: set aside */
        for (size_t nth = 0; nth < many; nth++) { const size_t at = some ? some[nth] : nth; if (!some && !(at & 15) && at / 16 < G.rows.size()) { auto& q = G.rows[at / 16]; if (boxDist(eye, q.lo, q.hi) * bias > most || !seen(pl, q.lo, q.hi, skip) || !across(more, q.lo, q.hi) || (!sh && occOn && occ.hidden(q.lo, q.hi))) { nth = q.end - 1; continue; } } one(G.r[at], ~0u); } });
}
// Those of them that one part shows (pl: its planes), ordered for drawing: by kind of thing, thing and version.
void Renderer::arrange(List& l, const std::vector<Pick>& from, const vec4* pl, const vec3* eye) const {
    if (pl) { l.pick.clear(); for (auto& p : from) { if (!seen(pl, p.r->lo, p.r->hi, 4)) continue; if (whole || pg[p.proto].count[p.lod] / 3 * p.n < 1500 || p.n > 4096) { l.pick.push_back(p); continue; }
        for (uint32_t j = p.first; j < p.first + p.n; j++) { const Inst& i = world->inst[p.proto][j]; vec3 lo, hi; bounds(p.proto, i, lo, hi, 2); if (!seen(pl, lo, hi, 4)) continue; auto& o = l.pick; if (!o.empty() && o.back().proto == p.proto && o.back().lod == p.lod && o.back().first + o.back().n == j) o.back().n++; else o.push_back({p.proto, p.lod, p.r, j, 1, p.mesh}); } } }
    static const int turn[4] = {0, 2, 3, 1}; auto key = [&](const Pick& p) { return uint64_t(turn[kindP[p.proto] & 3]) << 46 | uint64_t(kindP[p.proto] >> 2) << 42 | (meshes ? uint64_t(Slabs::slabOf(pg[p.as()].first[p.lod])) << 30 : 0) /* what lies in one slab is drawn in one call */ | uint64_t(p.as()) << 8 | uint64_t(p.lod); }; 
    // each key is worked out once and sorted as one number with its place behind it: of two alike the earlier comes first
    if (const size_t n = l.pick.size(); n < 65536) { static thread_local std::vector<uint64_t> by; static thread_local std::vector<Pick> to; by.resize(n); bool in = true; for (size_t k = 0; k < n; k++) { by[k] = key(l.pick[k]) << 16 | k; in &= !k || by[k - 1] < by[k]; }      // a key has 48 bits
        if (!in) { std::sort(by.begin(), by.end()); to.resize(n); for (size_t k = 0; k < n; k++) to[k] = l.pick[by[k] & 65535]; l.pick.swap(to); } }
    else std::stable_sort(l.pick.begin(), l.pick.end(), [&](const Pick& a, const Pick& b) { return key(a) < key(b); });
    if (eye && sw(SW_NEARFIRST)) {      // crowns hide crowns: of trees and leaves the near copies are drawn first, and the things whose nearest copy is nearer before the others
        struct Run { size_t a, b; int d, turn; }; static thread_local std::vector<Run> R; static thread_local std::vector<uint8_t> band; static thread_local std::vector<Pick> out; R.clear(); out.resize(l.pick.size()); band.resize(l.pick.size());      // kept from frame to frame: only this list comes here
        auto step = [&](const Pick& p) { vec3 d; if (p.n == 1) d = world->inst[p.proto][p.first].p - *eye; else for (int k = 0; k < 3; k++) (&d.x)[k] = std::max({(&p.r->lo.x)[k] - (&eye->x)[k], (&eye->x)[k] - (&p.r->hi.x)[k], 0.f}); return uint8_t(std::min(63.f, 2.9f * std::sqrt(std::sqrt(dot(d, d))))); };      // 64 steps, fine near by and coarse far off, so that counting does instead of sorting
        for (size_t a = 0; a < l.pick.size();) { size_t b = a + 1; while (b < l.pick.size() && l.pick[b].proto == l.pick[a].proto && l.pick[b].lod == l.pick[a].lod) b++; const int t = turn[kindP[l.pick[a].proto] & 3]; int first = 0; if (t > 1) { first = 63; for (size_t k = a; k < b; k++) first = std::min(first, int(band[k] = step(l.pick[k]))); } R.push_back({a, b, first, t}); a = b; }
        std::stable_sort(R.begin(), R.end(), [](const Run& x, const Run& y) { return x.turn != y.turn ? x.turn < y.turn : x.d < y.d; }); size_t to = 0;
        for (auto& r : R) { if (r.turn < 2 || r.b - r.a < 2) { for (size_t k = r.a; k < r.b; k++) out[to++] = l.pick[k]; continue; } size_t at[65] = {}; for (size_t k = r.a; k < r.b; k++) at[band[k] + 1]++; for (int k = 0; k < 64; k++) at[k + 1] += at[k]; for (size_t k = r.a; k < r.b; k++) out[to + at[band[k]]++] = l.pick[k]; to += r.b - r.a; }
        l.pick.swap(out);
    }
    if (eye) for (size_t a = 0, b; a < l.pick.size(); a = b) {      // a thing that stands in view in two versions, the farther one a few times only: those are drawn in the finer one too, which spares a draw
        for (b = a + 1; b < l.pick.size() && l.pick[b].as() == l.pick[a].as() && l.pick[b].mesh == l.pick[a].mesh; b++) {} if (kindP[l.pick[a].proto] != 0 || world->protos[l.pick[a].proto].body > 0) continue; /* plants would be seen to change when one turns */ size_t left = 15000; int now = l.pick[a].lod;
        for (size_t c = a, e; c < b; c = e) { size_t n = 0; for (e = c; e < b && l.pick[e].lod == l.pick[c].lod; e++) n += l.pick[e].n; if (l.pick[c].lod == now) continue; const auto& G = pg[l.pick[a].as()]; const size_t more = n * (std::max(G.count[now], G.count[l.pick[c].lod]) - G.count[l.pick[c].lod]) / 3; if (more <= left) { left -= more; for (size_t q = c; q < e; q++) l.pick[q].lod = now; } else now = l.pick[c].lod; } }
    l.draws.clear(); l.n = 0; for (auto& p : l.pick) { if (l.draws.empty() || l.draws.back().proto != int(p.as()) || l.draws.back().lod != p.lod) l.draws.push_back({int(p.as()), p.lod, l.n, 0}); l.draws.back().count += p.n; l.n += p.n; }
}
// The copies in a picture instead of a buffer (gbuffer.vert, INSTMAP): in browsers; natively with INSTMAP=1, for trying. Three pictures by turns, so that none is filled while the frame before still reads it.
int laterLeft();      // render.cpp
// Only while laterLeft(): is there a vehicle so near that one could bump into it, though it is not drawn yet? At the gate there is none for a hundred metres; but one may have oneself set down in a street in the first seconds.
bool Renderer::vehicleNear(vec3 p, float r) const { for (size_t k = 0; k < world->protos.size() && k < world->inst.size(); k++) if (world->protos[k].vehicle) for (auto& i : world->inst[k]) if (std::fabs(i.p.x - p.x) < r && std::fabs(i.p.y - p.y) < r) return true; return false; }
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
void Renderer::send(List** l, size_t n, Copies& c) {      // the copies of all lists, one behind the other
    if (instMap()) {
        uint32_t at = 0, nd = 0; for (size_t k = 0; k < n; k++) { l[k]->at = at; for (auto& d : l[k]->draws) d.first += at; at += l[k]->n; nd += uint32_t(l[k]->draws.size()); } if (!at) return; InstMap& M = gInst[&c == &dynPic]; M.turn = (M.turn + 1) % 3; const uint32_t rows = (at + IN_ROW - 1) / IN_ROW, all = rows + (nd + WIDE - 1) / WIDE; gTexels.resize(size_t(all) * WIDE * 4);
        for (size_t k = 0; k < n; k++) { auto& L = *l[k]; L.buf = M.tex[M.turn]; if (L.draws.empty()) continue; uint32_t i = L.at; for (auto& p : L.pick) { const Inst* s = &world->inst[p.proto][p.first]; for (uint32_t q = 0; q < p.n; q++, i++) memcpy(&gTexels[(size_t(i / IN_ROW) * WIDE + i % IN_ROW * 3) * 4], s + q, sizeof(Inst)); } }
        uint32_t t = rows * WIDE; for (size_t k = 0; k < n; k++) { l[k]->table = t; for (auto& d : l[k]->draws) { uint32_t* q = &gTexels[size_t(t++) * 4]; q[0] = d.first; if (meshes) { const auto& S = pg[size_t(d.proto)].seat[d.lod]; q[0] |= S.s << 28; memcpy(q + 1, S.o, 12); } } }
        GLuint& tex = M.tex[M.turn]; uint32_t& high = M.high[M.turn]; glActiveTexture(GL_TEXTURE0 + 11); if (!tex) { glGenTextures(1, &tex); glBindTexture(GL_TEXTURE_2D, tex); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); } else glBindTexture(GL_TEXTURE_2D, tex);
        if (all > high) { high = all + all / 4 + 8; glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32UI, WIDE, GLsizei(high), 0, GL_RGBA_INTEGER, GL_UNSIGNED_INT, nullptr); } glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, WIDE, GLsizei(all), GL_RGBA_INTEGER, GL_UNSIGNED_INT, gTexels.data()); for (size_t k = 0; k < n; k++) l[k]->buf = tex; return;
    }
    if (!c.buf[0]) glGenBuffers(8, c.buf); c.now = (c.now + 1) % 8; const GLuint to = c.buf[c.now]; size_t& room = c.room[c.now]; uint32_t at = 0; for (size_t k = 0; k < n; k++) { l[k]->buf = to; for (auto& d : l[k]->draws) d.first += at; at += l[k]->n; } if (!at) return; if (stream.size() < at) stream.resize(at + at / 4);
    parallelFor(int(n), [&](int k) { auto& L = *l[k]; if (L.draws.empty()) return; Inst* q = &stream[L.draws[0].first]; for (auto& p : L.pick) { memcpy(q, &world->inst[p.proto][p.first], p.n * sizeof(Inst)); q += p.n; } });
    glBindBuffer(GL_ARRAY_BUFFER, to); if (room < at) { room = at + at / 2; glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(room) * 40, nullptr, GL_DYNAMIC_DRAW); } glBufferSubData(GL_ARRAY_BUFFER, 0, GLsizeiptr(at) * 40, stream.data());
}
// the groups of the vehicles that drive (area_traffic.cpp) go along with them
void Renderer::movers() {
    for (size_t k = 0; k < pg.size(); k++) if (world->protos[k].vehicle) for (size_t j = pg[k].r.size(); j-- > 0;) { auto& r = pg[k].r[j]; const Inst& i = world->inst[k][r.first]; if (!(i.ex[0] & 16)) break; const float R = pg[k].R * (1 + std::fabs(i.hw) + std::fabs(i.hh)); r.lo = i.p - vec3{R, R, R}; r.hi = i.p + vec3{R, R, R}; if (i.p.z > -300) { pg[k].lo = vmin(pg[k].lo, r.lo); pg[k].hi = vmax(pg[k].hi, r.hi); } }
}
void Renderer::standing(std::vector<Pick>& a) const { a.erase(std::remove_if(a.begin(), a.end(), [&](const Pick& p) { return world->protos[p.proto].vehicle && (world->inst[p.proto][p.first].ex[0] & 16); }), a.end()); }      // without the cars under way, for maps that are kept: their shadow, or the dry road below them, would stay behind
void Renderer::versionsCame() { gChanged++; }
// Is everything that the picture's list hangs on, but for the vehicles, as it was in the picture before? So it is nearly always while somebody stands: the camera then stays where it is to the last bit
bool Renderer::asBefore(const Camera& cam, const vec4 pl[6]) {
    struct Key { vec4 pl[6]; vec3 p, at; float fov, lod, range, detail, lines, reach; uint32_t turn, sight, grouped, changed; int tier, hh, crowns, flags; }; static Key was; static bool first = true; static std::vector<uint8_t> lived; static std::vector<int> set; Key k; memset(&k, 0, sizeof k);
    memcpy(k.pl, pl, sizeof k.pl); k.p = cam.p; k.at = occ.eye; k.fov = cam.fov; k.lod = lodPx; k.range = instRange; k.detail = gQ.detail; k.lines = gQ.lines; k.reach = Sight::reach(); k.turn = occ.turn; k.sight = Sight::turn(); k.grouped = uint32_t(grouped); k.changed = gChanged; k.tier = tierNow(); k.hh = hh; k.crowns = int(crowns);
    int bit = 0; for (bool b : {occOn, occ.on, Sight::known(), Distant::on(), Plants::on(), idPass, showDay(), festoon(), weatherNow().depth > .045f}) k.flags |= int(b) << bit++; std::vector<int> now; for (auto& s : gSwitch) now.push_back(s.on);
    const bool same = !first && !memcmp(&k, &was, sizeof k) && now == set && lived.size() == live.size() && std::equal(live.begin(), live.end(), lived.begin()); if (!same) { was = k; first = false; set.swap(now); lived.assign(live.begin(), live.end()); } return same; }
// While somebody walks: a share of the horizon that will be needed next, and then of the questions to it, those that this one has answered. So no picture has to do all of it
void Renderer::lookAhead(vec3 eye) {
    const float share = occOn ? occ.ahead(eye) : -1.f; if (share < 0) return; static const float RAYS = .55f; occ.ready(share / RAYS); if (!occ.whole() || !Sight::known() || !inSight.ok || inSight.grouped != uint32_t(grouped)) return;
    static uint32_t turn = 0; static size_t at = 0; if (turn != occ.next.turn) turn = occ.next.turn, at = 0; const auto& Q = inSight.of; const size_t to = std::min(Q.at.size(), size_t(float(Q.at.size()) * std::min(1.f, (share - RAYS) / (1 - RAYS)))); if (at >= to) return; const size_t from = at; at = to;
    parallelFor(int((to - from + 255) / 256), [&](int b) { for (size_t q = from + size_t(b) * 256; q < std::min(to, from + size_t(b + 1) * 256); q++) { const uint32_t k = Q.thing[q], g = Q.at[q];
        if (k < told.size() && g < told[k].size()) if (auto& t = told[k][g]; t.turn == occ.turn && t.then != occ.next.turn) t.later = occ.hiddenAhead(t.lo, t.hi), t.then = occ.next.turn;
        if (world->protos[k].vehicle || g >= gSift[k].size()) continue; auto& S = gSift[k][g]; if (S.no != gSiftNo || S.then == occ.next.turn) continue; const Range& r = pg[k].r[g]; const uint32_t words = (r.on + 63) / 64; if (S.bit.size() != size_t(words) * 2) continue; S.later.assign(S.bit.size(), 0);
        for (uint32_t w = 0; w < words; w++) { S.later[w] = S.bit[w]; for (uint64_t m = S.bit[w]; m; m &= m - 1) { const uint32_t n = uint32_t(std::bitset<64>((m & (~m + 1)) - 1).count()); const Inst& i = world->inst[k][r.first + w * 64 + n]; vec3 lo, hi; bounds(k, i, lo, hi, .6f); Sight::tight(k, i, lo, hi); if (!occ.hiddenAhead(lo, hi) && Sight::box(lo, hi)) S.later[words + w] |= 1ull << n; } }
        S.then = occ.next.turn; S.with = Sight::turn(); } });
}
void Renderer::makeLists(const Camera& cam, const vec4 pl[6]) {
    movers(); for (size_t k = 0; k < pg.size(); k++) if (auto& G = pg[k]; G.rows.empty() && G.r.size() > 24 && !world->protos[k].vehicle) for (size_t j = 0; j < G.r.size(); j++) { auto& r = G.r[j]; if (j % 16 == 0) G.rows.push_back({0, r.lo, r.hi}); auto& q = G.rows.back(); q.end = uint32_t(j) + 1; q.lo = vmin(q.lo, r.lo); q.hi = vmax(q.hi, r.hi); }
    [[maybe_unused]] const double t1 = nowSeconds(); static double part[4] = {}; static double was = 0; was = t1; auto took = [&](int k) { const double t = nowSeconds(); part[k] += t - was; was = t; }; const double t0 = gMeter.on ? nowSeconds() : 0, c0 = gMeter.on ? cpuSeconds() : 0; if (occOn) occ.look(cam.p); front.look(F.curVP, cam.p, float(rw) / rh, cam.fov, cam.fov / 62.f * lodPx / (instRange * gQ.detail)); const bool things = !(gMeter.skip & SKIP_INST);
    if (keptDue) keptLists(cam); took(0);
    // The picture, and what the square of each map holds: each asked in shares, so that the picture's long list does not keep one processor busy while the others wait.
    if (told.size() != pg.size()) told.resize(pg.size());
    lookSight(cam.p, std::min(1.f, cam.fov / 62.f));
    // The near squares: a picture that knows what can be seen from here has no need of them, only the lists for a lamp and for maps that are chosen whole
    bool near = !Sight::known() || !sightServes(cam.p, cam.fov / 62.f); static std::vector<Pick> rest; static bool kept = false; const bool still = !near && things && !front.on && asBefore(cam, pl); if (!still) kept = false; gVehicles = still && kept;      // rest: what the picture shows but for the vehicles, kept from its second one on that is like the one before
    for (size_t c = 0; c < nCast; c++) near |= !casts[c].ready;
    if (near) { lookHood(cam.p, std::min(1.f, cam.fov / 62.f)); if (auto& e = hood.bandEye; hood.ok && (e.x != occ.eye.x || e.y != occ.eye.y || e.z != occ.eye.z)) { e = occ.eye; for (size_t k = 0; k < hood.cells.size(); k++) hood.band[k].store(0, std::memory_order_relaxed); } }
    struct Share { int c, part, parts; }; static std::vector<Share> share; static std::vector<std::vector<Pick>> found; share.clear(); int first[6] = {}; vec4 square[4][6]; static const std::vector<vec4> none; static const float from[4] = {0, 11, 37, 127} /* where the map before it ends */;
#ifdef __EMSCRIPTEN__
    const int inView = 1, inMap = 1;
#else
    const int inView = sw(SW_NEARBY) ? 16 : 1, inMap = sw(SW_NEARBY) ? 3 : 1;
#endif
    for (int c = 0; c < 5; c++) { first[c] = int(share.size()); if (c == 4) { seenList.pick.clear(); seenList.draws.clear(); seenList.n = 0; if (things) for (int k = 0; k < inView; k++) share.push_back({c, k, inView}); break; }
        bool any = false; for (size_t k = 0; k < nCast; k++) any |= casts[k].map == c && casts[k].lamp < 0 && !casts[k].ready; if (!any) continue; wide[c].pick.clear(); wide[c].chunk.clear(); frustum(F.shadow[c], square[c]); for (int k = 0; k < inMap; k++) share.push_back({c, k, inMap}); share.push_back({c, -1, 0}); }
    first[5] = int(share.size()); if (found.size() < share.size()) found.resize(share.size());
    parallelFor(int(share.size()), [&](int k) { const Share& s = share[size_t(k)]; auto& out = found[size_t(k)]; out.clear(); const int c = s.c; if (c == 4) { choose(out, pl, cam.p, cam.fov / 62.f, false, 1e9f, 0, {}, 0, s.part, s.parts); return; } const vec4* q = square[c]; const std::vector<vec4>& more = c ? none : wedge;
        if (s.part >= 0) { choose(out, q, cam.p, c == 0 ? 1.f : c == 1 ? 1.4f : 2.f, true, 400.f, from[c], more, c, s.part, s.parts); return; }
        auto& W = wide[c]; for (auto& o : cells) if (seen(q, o.lo, o.hi, 4)) for (int i = o.first; i < o.last; i++) if (seen(q, chunks[size_t(i)].lo, chunks[size_t(i)].hi, 4) && across(more, chunks[size_t(i)].lo, chunks[size_t(i)].hi)) W.chunk.push_back(i); });
    for (int c = 0; c < 5; c++) { auto& to = c == 4 ? seenList.pick : wide[c].pick; for (int k = first[c]; k < first[c + 1]; k++) to.insert(to.end(), found[size_t(k)].begin(), found[size_t(k)].end()); }
    if (gVehicles) { static std::vector<Pick> cars; cars.swap(seenList.pick); seenList.pick.resize(rest.size() + cars.size()); std::merge(rest.begin(), rest.end(), cars.begin(), cars.end(), seenList.pick.begin(), [](const Pick& a, const Pick& b) { return a.proto < b.proto; }); gVehicles = false; }
    else if (still) { rest.clear(); for (auto& p : seenList.pick) if (!world->protos[p.proto].vehicle) rest.push_back(p); kept = true; }
    if (static const bool both = getenv("LISTSAME") != nullptr; both && things) { static long n = 0, quick = 0, differ = 0; std::vector<Pick> old; gOneByOne = true; choose(old, pl, cam.p, cam.fov / 62.f, false, 1e9f); gOneByOne = false; n++; quick += Sight::known() && sightServes(cam.p, cam.fov / 62.f); const auto& now = seenList.pick; bool same = old.size() == now.size(); for (size_t k = 0; k < now.size() && same; k++) same = old[k].proto == now[k].proto && old[k].lod == now[k].lod && old[k].r == now[k].r && old[k].first == now[k].first && old[k].n == now[k].n && old[k].mesh == now[k].mesh;
        if (!same && differ++ < 5) { size_t k = 0; while (k < now.size() && k < old.size() && old[k].proto == now[k].proto && old[k].lod == now[k].lod && old[k].first == now[k].first && old[k].n == now[k].n) k++; fprintf(stderr, "LISTS DIFFER at %.1f %.1f: %zu picks, one by one %zu; first %s\n", cam.p.x, cam.p.y, now.size(), old.size(), k < old.size() ? world->protos[old[k].proto].name.c_str() : "at the end"); } if (n % 200 == 0) fprintf(stderr, "lists: %ld pictures, %ld of them the quick way, %ld differ; %zu squares in sight, %zu picks\n", n, quick, differ, inSight.of.at.size(), now.size()); }
    static std::vector<Wide> round; size_t nl = 0; if (nCast && casts[0].lamp >= 0) nl = nCast / 6; if (round.size() < nl) round.resize(nl);      // what stands round each lamp
    parallelFor(int(nl), [&](int c) { auto& l = world->lights[size_t(casts[size_t(c) * 6].lamp)]; const float R = l.radius * (l.lumens >= 1500 ? 1.5f : 1.f); const vec4 q[6] = {{1, 0, 0, R - l.p.x}, {-1, 0, 0, R + l.p.x}, {0, 1, 0, R - l.p.y}, {0, -1, 0, R + l.p.y}, {0, 0, 0, 1}, {0, 0, -1, R + l.p.z}}; auto& W = round[size_t(c)]; W.pick.clear(); W.chunk.clear(); for (auto& o : cells) if (boxDist(l.p, o.lo, o.hi) < R) for (int i = o.first; i < o.last; i++) if (boxDist(l.p, chunks[size_t(i)].lo, chunks[size_t(i)].hi) < R) W.chunk.push_back(i); choose(W.pick, q, l.p, 2.5f, true, R * 2.5f, 0, none, 0, 0, 1, true); standing(W.pick); });      // the maps are kept: the shadow of a car under way would stay behind on the road
    lookAhead(cam.p); took(1);
    parallelFor(int(nCast) + 1, [&](int k) { if (k == int(nCast)) { if (things) arrange(seenList, seenList.pick, nullptr, &cam.p); return; } auto& t = casts[size_t(k)]; if (t.ready) return; vec4 q[6]; frustum(t.part, q); auto& W = t.lamp < 0 ? wide[t.map] : round[size_t(k) / 6]; t.list.runs.clear(); for (int i : W.chunk) if (seen(q, chunks[size_t(i)].lo, chunks[size_t(i)].hi, 4)) t.list.runs.add(chunks[size_t(i)]); t.squares = Distant::on(); arrange(t.list, W.pick, q); });
    took(2);
    std::vector<List*> all; for (size_t k = 0; k < nCast; k++) all.push_back(&casts[k].list); all.push_back(&seenList);
    if (gMeter.count) { for (auto* l : all) { size_t n = 0, cars = 0, m = 0; for (auto& d : l->draws) { const size_t q = size_t(pg[d.proto].count[d.lod] / 3) * d.count; n += q; if (world->protos[size_t(d.proto)].vehicle) cars += q, m++; } fprintf(stderr, "%s %zu k in %zu draws (vehicles %zu k in %zu)  ", l == &seenList ? "view" : "shadow", n / 1000, l->draws.size(), cars / 1000, m); } fprintf(stderr, "| %.2f ms\n", (nowSeconds() - t1) * 1000);
        std::vector<std::pair<size_t, std::string>> q; for (auto& d : seenList.draws) q.push_back({size_t(pg[d.proto].count[d.lod] / 3) * d.count, world->protos[d.proto].name + " " + std::to_string(d.lod) + "/" + std::to_string(world->protos[d.proto].nlod) + " x " + std::to_string(d.count)}); std::sort(q.rbegin(), q.rend()); for (size_t k = 0; k < q.size() && k < 24; k++) fprintf(stderr, "%9zu %s\n", q[k].first, q[k].second.c_str()); }
    if (gCan.shares) shareList(seenList); send(all.data(), all.size(), dyn);
    if (static const bool tell = getenv("LISTTIME"); tell) { static double sum = 0; static int n = 0; took(3); sum += nowSeconds() - t1; if (++n % 8 == 0) { size_t d = 0; for (auto* l : all) d += l->draws.size(); fprintf(stderr, "lists: %.2f ms a frame (horizon %.2f, choosing %.2f, shadows %.2f, sending %.2f), %zu passes, %zu draws, %zu picks for the picture\n", sum / 8 * 1000, part[0] / 8 * 1000, part[1] / 8 * 1000, part[2] / 8 * 1000, part[3] / 8 * 1000, all.size(), d, seenList.pick.size()); for (double& p : part) p = 0; sum = 0; } }      // what choosing costs the processor
    if (gMeter.on) gMeter.cull += nowSeconds() - t0, gMeter.cullCpu += cpuSeconds() - c0;
}
int Renderer::sortOf(const Prog* kinds, size_t proto) const { const int k = kindP[proto] & 3, s = kindP[proto] >> 2; return !k && s && kinds == pInst[0] && kinds[3 + s].id ? 3 + s : k; }      // kit parts of one sort have shorter programs than those that mix (matclass.cpp)
// SEENQ=1: the placed things are drawn once more over the finished depth, and for each draw it is told how many pixels are its own ("SEEN pixels model version triangles"). What says 0 was drawn for nothing
namespace Unseen {
bool on = false; struct Told { int proto, lod, tris; GLuint q; }; static std::vector<Told> told;
#ifdef __EMSCRIPTEN__
struct Asked { Asked(int, int, int) {} };
void tell(const World&) {}
#else
struct Asked { Asked(int proto, int lod, int tris) { if (on) { GLuint q = 0; glGenQueries(1, &q); told.push_back({proto, lod, tris, q}); glBeginQuery(GL_SAMPLES_PASSED, q); } } ~Asked() { if (on) glEndQuery(GL_SAMPLES_PASSED); } };
void tell(const World& w) { for (auto& a : told) { GLint n = 0; glGetQueryObjectiv(a.q, GL_QUERY_RESULT, &n); printf("SEEN %d %s %d %d\n", n, w.protos[size_t(a.proto)].name.c_str(), a.lod, a.tris); } printf("SEENEND\n"); fflush(stdout); told.clear(); }
#endif
}
void Renderer::Half::drop() { if (f) { glDeleteFramebuffers(1, &f); glDeleteTextures(2, t); f = 0; } w = h = 0; }
// which draws have a tree in which pass of the twigs: distances as in gbuffer.vert
void Renderer::sortTwigs(List& list, const Camera& c) {
    static std::unordered_map<uint64_t, uint8_t> in; in.clear(); const float wide = 2 * std::tan(c.fov * PI / 360) / float(rh);
    for (auto& q : list.pick) if (hasTwigs[q.proto]) { uint8_t& b = in[uint64_t(q.as()) << 8 | uint64_t(q.lod)]; if (hasTwigs[q.proto] == 1) b |= 1; for (uint32_t j = q.first; j < q.first + q.n && b != 7; j++) { const Inst& i = world->inst[q.proto][j]; const float e = (length(i.p - c.p) - 10 * i.scale) * wide / i.scale; b |= uint8_t((e > .0152f ? 0 : 1) | (e > .302f ? 0 : 2) | (e > .298f ? 4 : 0)); } }
    for (auto& d : list.draws) if (hasTwigs[size_t(d.proto)]) { auto it = in.find(uint64_t(d.proto) << 8 | uint64_t(d.lod)); d.twigs = it == in.end() ? 7 : it->second; }
}
// the finest twigs over the lit picture (veil.frag); of the list only what has any
void Renderer::drawVeil(List& list, const Camera& c) {
    if (!veiled || idPass || list.draws.empty()) return; bool any = false; for (auto& d : list.draws) any |= hasTwigs[size_t(d.proto)] && live[size_t(d.proto)]; if (!any) return;
    static const bool whole = getenv("VEILWHOLE"); Prog kinds[9]; kinds[2] = pVeil; List part; part.buf = list.buf; glEnable(GL_DEPTH_TEST); glDepthMask(GL_FALSE); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    auto all = [&](float which, float fine) { twigPass = which < -1.5f ? 4 : 2; for (size_t a = 0, b; a < list.draws.size(); a = b) { for (b = a; b < list.draws.size() && hasTwigs[size_t(list.draws[b].proto)]; b++) {} if (b == a) { b++; continue; } part.draws.assign(list.draws.begin() + long(a), list.draws.begin() + long(b)); part.table = list.table + uint32_t(a);
        drawInst(part, kinds, [&](Prog& p) { surface(p, c); glUniform1f(p.u("uVeilV"), which); glUniform1f(p.u("uFine"), fine); static const char* e = getenv("VEILH"); float h[2] = {.36f, 2.4f}; if (e) sscanf(e, "%f,%f", h, h + 1); glUniform2f(p.u("uSoft"), h[0], h[1]); }); } };
    bool away = false; for (auto& d : list.draws) away |= hasTwigs[size_t(d.proto)] && (d.twigs & 4);
    if (!whole && away) {      // far crowns with half the lines: a haze has no edges. Nearer than that one saw the loss
        const int w = (rw + 1) / 2, h = (rh + 1) / 2; auto& T = half; if (T.w != w || T.h != h) { T.drop(); T.w = w; T.h = h; glGenTextures(2, T.t); for (int k = 0; k < 2; k++) { glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, T.t[k]); k ? glTexImage2D(GL_TEXTURE_2D, 0, GL_DEPTH_COMPONENT32F, w, h, 0, GL_DEPTH_COMPONENT, GL_FLOAT, nullptr) : glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA16F, w, h, 0, GL_RGBA, GL_HALF_FLOAT, nullptr); for (GLenum f : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, f, k ? GL_NEAREST : GL_LINEAR); for (GLenum f : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, f, GL_CLAMP_TO_EDGE); }
            glGenFramebuffers(1, &T.f); glBindFramebuffer(GL_FRAMEBUFFER, T.f); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, T.t[0], 0); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, T.t[1], 0); }
        glBindFramebuffer(GL_READ_FRAMEBUFFER, fGlass); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, T.f); glDepthMask(GL_TRUE); glBlitFramebuffer(0, 0, rw, rh, 0, 0, w, h, GL_DEPTH_BUFFER_BIT, GL_NEAREST); glDepthMask(GL_FALSE); glBindFramebuffer(GL_FRAMEBUFFER, T.f); glViewport(0, 0, w, h); glClearColor(0, 0, 0, 0); glClear(GL_COLOR_BUFFER_BIT);
        all(-2, .5f); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glUseProgram(pVeilUp.id); bind(0, GL_TEXTURE_2D, T.t[0], pVeilUp, "uTex"); pass(pVeilUp, fGlass, rw, rh, false); glEnable(GL_DEPTH_TEST); }
    glBindFramebuffer(GL_FRAMEBUFFER, fGlass); glViewport(0, 0, rw, rh); all(-1, 1); if (whole) all(-2, 1);
    glDisable(GL_BLEND); glDepthMask(GL_TRUE); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); pVeil = kinds[2]; twigPass = 0;
}
void Renderer::drawInst(List& list, Prog* kinds, const std::function<void(Prog&)>& ready) {      // kinds: a program for each kind of thing
    auto& draws = list.draws; int now = -1;
    static bool dbg = getenv("DRAWSTATS"); static const bool all = dbg && !strcmp(getenv("DRAWSTATS"), "all"); if (dbg) { std::vector<std::pair<size_t, std::string>> q; for (auto& d : draws) q.push_back({size_t(pg[d.proto].count[d.lod] / 3) * d.count, world->protos[d.proto].name + " lod " + std::to_string(d.lod) + "/" + std::to_string(world->protos[d.proto].nlod) + " x " + std::to_string(d.count)}); std::sort(q.rbegin(), q.rend()); if (all) fprintf(stderr, "list: %s\n", kinds == pShI ? "shadow" : "view"); for (size_t k = 0; k < q.size() && (all || k < 14); k++) fprintf(stderr, "%9zu %s\n", q[k].first, q[k].second.c_str()); dbg = all; }      // DRAWSTATS=all: every list of every picture
    const bool front = !draws.empty() && (gCan.shares || (meshes ? Slabs::turned() : Slabs::large)); if (front) firstCorner(true);
    if (instMap() && !draws.empty()) {
        static bool shut = false; if (!shut) { shut = true; for (GLuint v : {vaoP, vaoQ}) if (v) { glBindVertexArray(v); for (GLuint k = 5; k < 9; k++) glDisableVertexAttribArray(k); } }      // the copies come from the picture
        if (!meshes) glBindVertexArray(kinds == pShI && vaoQ && sw(SW_SLIM) ? vaoQ : vaoP); const uint32_t table = list.table; static std::vector<GLsizei> cnt, many; static std::vector<const void*> from; GLint uf = -1, us = -1; size_t in = ~size_t(0); GLenum type = GL_UNSIGNED_INT; auto slab = [&](const Draw& d) { return meshes ? size_t(Slabs::slabOf(pg[size_t(d.proto)].first[d.lod])) : 0; }; 
        for (size_t a = 0, b; a < draws.size(); a = b) {
            const int kind = sortOf(kinds, size_t(draws[a].proto)), share = draws[a].share; Prog& p = share < 0 ? kinds[kind] : pShare[1][share]; if (kind == 3 && share < 0 && laterLeft()) { for (b = a + 1; b < draws.size() && draws[b].share < 0 && sortOf(kinds, size_t(draws[b].proto)) == 3; b++) {} continue; } /* to draw with a program before it is made would halt everything; and paint, panes, shadow, lamps and sound of the first car come together */ if (kind + 8 * (share + 1) != now) { now = kind + 8 * (share + 1); glUseProgram(p.id); ready(p); bind(11, GL_TEXTURE_2D, list.buf, p, "uInst"); uf = p.u("uFirst"); us = meshes ? p.u("uSeat") : -1; if (kind == 2) { auto& t = leafTable(); glUniform4fv(p.u("uLeafT"), int(t.size()), &t[0].x); glUniform4uiv(p.u("uSpray"), 14, kSprayQuads[0]); } }
            const size_t s = slab(draws[a]); if (meshes && s != in) { in = s; meshes->bind(s); type = meshes->type(s); }
            const bool tree = world->protos[size_t(draws[a].proto)].tree; tree ? glEnable(GL_CULL_FACE) : glDisable(GL_CULL_FACE); cnt.clear(); many.clear(); from.clear();
            for (b = a; b < draws.size() && sortOf(kinds, size_t(draws[b].proto)) == kind && draws[b].share == share && world->protos[size_t(draws[b].proto)].tree == tree && slab(draws[b]) == s; b++) { auto& d = draws[b]; const GLsizei c = GLsizei(pg[d.proto].count[d.lod]); cnt.push_back(c); many.push_back(GLsizei(twigPass && !(d.twigs & twigPass) ? 0 : d.count)); from.push_back(meshes ? (const void*)(size_t(Slabs::placeOf(pg[d.proto].first[d.lod])) * meshes->size(s)) : (const void*)((size_t(pg[d.proto].first[d.lod]) + (sw(SW_ORDER) ? ordered : 0)) * 4)); stats[1]++; stats[2] += c / 3 * int(d.count); gMeter.draws++; gMeter.tris += long(c / 3) * d.count; }
#ifdef __EMSCRIPTEN__
            if (gCan.multi && kind != 3) { glUniform1i(uf, int(table + a)); glMultiDrawElementsInstancedWEBGL(GL_TRIANGLES, cnt.data(), type, from.data(), many.data(), GLsizei(cnt.size())); continue; }
#endif
            const GLint uc = kind == 3 ? p.u("uCar") : -1; for (size_t k = 0; k < cnt.size(); k++) { auto& d = draws[a + k]; if (!many[k]) continue; if (uc >= 0) glUniform1i(uc, world->protos[size_t(d.proto)].vehicle); if (us >= 0) { const auto& S = pg[size_t(d.proto)].seat[d.lod]; glUniform4i(us, int(S.s << 28), S.o[0], S.o[1], S.o[2]); } glUniform1i(uf, int(d.first)); const Unseen::Asked ask(d.proto, d.lod, cnt[k] / 3 * many[k]); glDrawElementsInstanced(GL_TRIANGLES, cnt[k], type, from[k], many[k]); } }
        if (front) firstCorner(false); glEnable(GL_CULL_FACE); (void)table; return;
    }
    if (draws.empty()) return; glBindVertexArray(kinds == pShI && vaoQ && sw(SW_SLIM) ? vaoQ : vaoP); glBindBuffer(GL_ARRAY_BUFFER, list.buf); GLint uc = -1; int cull = 1; glEnable(GL_CULL_FACE);
    for (auto& d : draws) { if (twigPass && !(d.twigs & twigPass)) continue; size_t o = size_t(d.first) * 40; auto& P = world->protos[d.proto]; const int kind = sortOf(kinds, size_t(d.proto)); if (kind != now) { now = kind; load::pump(); Prog& p = kinds[kind]; glUseProgram(p.id); ready(p); uc = kind == 3 ? p.u("uCar") : -1; if (kind == 2) { auto& t = leafTable(); glUniform4fv(p.u("uLeafT"), int(t.size()), &t[0].x); glUniform4uiv(p.u("uSpray"), 14, kSprayQuads[0]); } } if (uc >= 0) glUniform1i(uc, P.vehicle); int wc = P.tree; if (wc != cull) { wc ? glEnable(GL_CULL_FACE) : glDisable(GL_CULL_FACE); cull = wc; } glVertexAttribPointer(5, 4, GL_FLOAT, 0, 40, (void*)o); glVertexAttribPointer(6, 4, GL_FLOAT, 0, 40, (void*)(o + 16)); glVertexAttribPointer(7, 4, GL_UNSIGNED_BYTE, 1, 40, (void*)(o + 32)); glVertexAttribPointer(8, 4, GL_UNSIGNED_BYTE, 1, 40, (void*)(o + 36)); const Unseen::Asked ask(d.proto, d.lod, int(pg[d.proto].count[d.lod] / 3 * d.count)); glDrawElementsInstanced(GL_TRIANGLES, int(pg[d.proto].count[d.lod]), GL_UNSIGNED_INT, (void*)((size_t(pg[d.proto].first[d.lod]) + (sw(SW_ORDER) ? ordered : 0)) * 4), int(d.count)); stats[1]++; stats[2] += int(pg[d.proto].count[d.lod] / 3 * d.count); gMeter.draws++; gMeter.tris += long(pg[d.proto].count[d.lod] / 3) * d.count; }
    if (!cull) glEnable(GL_CULL_FACE); if (front) firstCorner(false);
}
