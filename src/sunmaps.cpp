// The sun's shadow maps, kept round the walker (switch "kept"). Five squares, each two to three times as wide as the one before, lie round the eye in the plane across the sunlight. They do not turn with the view, so looking about draws nothing anew.
// What stands is drawn once, where it comes into a square: a map is a torus of 16 x 16 tiles (light.frag wraps), a new row of them goes over the one that was left behind. Rows wait in a queue, for what one frame may draw is limited; the
// rim that is not read (USE) is there for the wait, and F.held ends the reading where a tile is missing all the same. With what is left over the tiles are drawn again in turn, for leaves in the wind and the sun on its way.
// What moves (cars, people, animals, near by the crowns that sway) lies in layers of its own beside them, drawn anew with the same rulers: light.frag takes the nearest of the depths, as if all were in one map.
#include "render.h"
#include "birds.h"
#include "distant.h"
#include "dogs.h"
#include "lists.h"
#include "meter.h"
#include "plants.h"
#include "switches.h"
#include <algorithm>
#include <cstring>
namespace {
constexpr int G = 16, MAPS = Renderer::KEPT; typedef long L;      // tiles along each side
// metres from the middle to the side. Each map is so wide that its texels are no wider than those of the four cascades that follow the view, wherever one looks: 2 cm to 25 m, 6 to 90, 22 to 300 on tier 2 (shadowsOf in quality.cpp: 3072 of them), and the same on the other tiers beside the cascades they had
constexpr float SIDES[3][MAPS] = {{13, 25, 82, 279, 750}, {14, 28, 90, 310, 750}, {14, 31, 100, 338, 750}}, USE = .875f, BLEND = .08f;      // USE: the share of it that is read round the eye; BLEND: the share over which one map passes into the next
float side(int c) { return SIDES[tierNow()][c]; }
float from(int c) { return c ? side(c - 1) * USE : 0; }      // everything in a map has the version made for this distance, where it begins to be read, wherever one stood when it was drawn
constexpr float TOWARDS = 1350, AWAY = 1050, SLACK = 450;      // metres along the light, and how far one may go along it before the map is laid anew
constexpr float TURN[MAPS] = {3.5e-4f, 6e-4f, 8e-4f, 1.2e-3f, 2e-3f}, JUMP = 8.7e-3f;      // the sun has moved so far (radians) that a map is due again, tile by tile: less than a texel at its rim, less than half of one below a roof; so far that it is laid anew at once
constexpr float SMALL[MAPS] = {0, 0, 3, 3, 4.5f}, FINE = 692;      // things that reach less than so many texels cast nothing there; a version will do that was made for a distance of so many texels, where a pixel of the picture is as wide as one of them (Renderer::lodPx: 720 lines at 55 degrees)
constexpr float SWAYS = 3;      // metres: what reaches less far from its foot (hedges, shrubs) moves in the wind by less than a texel (gbuffer.vert)
struct Work { float steady, most; }; const Work WORK[3] = {{20e3f, 60e3f}, {60e3f, 200e3f}, {150e3f, 500e3f}};      // triangles for what is drawn again: on the average of many frames, in one frame
constexpr int APART = 2, CROWNS = MAPS + 3; constexpr float EVERY = .5f;      // in so many maps the crowns that sway lie apart; seconds after which they are due again in the next one. Farther off they move by less than a pixel
// CROWNS: the layer of those of the second map; those of the first lie with what else moves there
L down(L a, L n) { return a >= 0 ? a / n : -((n - 1 - a) / n); } int slot(L i, L j) { return int(((j % G) + G) % G * G + ((i % G) + G) % G); }
mat4 about(vec3 p, vec3 from, vec3 to) {      // the shortest turn round p that takes one direction into the other
    const vec3 a = cross(from, to); const float c = dot(from, to), k = 1 / (1 + c); mat4 m; const float* v = &a.x; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) m.at(i, j) = v[i] * v[j] * k + (i == j ? c : 0); m.at(0, 1) -= a.z; m.at(1, 0) += a.z; m.at(0, 2) += a.y; m.at(2, 0) -= a.y; m.at(1, 2) -= a.x; m.at(2, 1) += a.x;
    const vec4 q = m * vec4{p.x, p.y, p.z, 0}; m.at(0, 3) = p.x - q.x; m.at(1, 3) = p.y - q.y; m.at(2, 3) = p.z - q.z; return m; }
bool over(const std::vector<vec4>& more, vec3 lo, vec3 hi) { for (auto& p : more) if (p.x * (p.x > 0 ? hi.x : lo.x) + p.y * (p.y > 0 ? hi.y : lo.y) + p.z * (p.z > 0 ? hi.z : lo.z) + p.w < 0) return false; return true; }
bool within(const vec4 pl[6], vec3 lo, vec3 hi) { for (int k = 0; k < 6; k++) if (pl[k].x * (pl[k].x > 0 ? lo.x : hi.x) + pl[k].y * (pl[k].y > 0 ? lo.y : hi.y) + pl[k].z * (pl[k].z > 0 ? lo.z : hi.z) + pl[k].w < 0) return false; return true; }
}
// Where the squares lie in this frame. What is drawn into them is chosen with the other lists (keptLists).
void Renderer::placeKept(const Camera& cam) {
    const vec3 now = sunDirOf(look); const bool all = accum >= 0; keptDue = true; F.misc2.z = TOWARDS + AWAY; F.cascade = {BLEND, 0, 0, 0};
    const float key = float(int(showDay()) + int(festoon()) * 2 + crowns * 4) * 1000 + dayShown; if (shKey == -1) for (auto& K : kept) K.ok = false; /* the lamps have used them (lampshade.cpp) */ if (key != shKey) for (auto& K : kept) K.old = true; shKey = key; const float evening = F.misc2.x; if (evening != keptEvening) { keptEvening = evening; spoil(); }      // other cars are about
    if (keptLive != live) { keptLive = live; spoil(); }      // parasols opened or folded, and the like
    // Another season, or a sun that runs: one map a frame is laid anew, the one that is most wrong; until then each goes on with the light it was drawn by.
    int first = -1; float worst = 0; for (int c = 0; c < MAPS; c++) { auto& K = kept[c]; if (!K.ok) continue; const float off = length(now - K.sun), z = (K.v * vec4{cam.p.x, cam.p.y, cam.p.z, 1}).z, w = K.old || std::fabs(z) > SLACK ? 100.f - c : off > JUMP ? off * (c < 1 ? 3.f : c < 2 ? 2.f : 1.f) : 0.f; if (w > worst) worst = w, first = c; }
    for (int c = 0; c < MAPS; c++) {
        auto& K = kept[c]; const float r = side(c), step = 2 * r / G;
        K.whole = K.ok && c == first; if (all || !K.ok || c == first) { K.v = lookDir(cam.p, now * -1.f, {0, 0, 1}); K.sun = now; K.ok = true; K.old = false; K.ox = K.oy = -G / 2; K.aim++; K.aimed = clock; for (auto& t : K.tile) t.ok = false; }
        else if (length(now - K.sun) > TURN[c]) { bool done = true; for (auto& t : K.tile) done &= !t.ok || t.aim == K.aim; if (done) { K.v = K.v * about(cam.p, now, K.sun); K.sun = now; K.aim++; K.aimed = clock; } }      // turned round the eye: nothing there moves, at the rim it is less than a texel until all tiles have been drawn again
        const vec4 q = K.v * vec4{cam.p.x, cam.p.y, cam.p.z, 1}; auto follow = [&](L& o, float x) { if (std::fabs(x / step - float(o + G / 2)) > .75f) o = L(std::floor(x / step + .5f)) - G / 2; }; follow(K.ox, q.x); follow(K.oy, q.y);
        F.shadow[c] = ortho(K.ox * step, (K.ox + G) * step, K.oy * step, (K.oy + G) * step, -TOWARDS, AWAY) * K.v; F.wrap[c] = {float(K.ox - down(K.ox, G) * G) / G, float(K.oy - down(K.oy, G) * G) / G, 2 * r / shadowSize, 0};
    }
}
void Renderer::spoil(vec3 lo, vec3 hi, int maps) {      // something else stands there now
    const bool everywhere = lo.x < -1e8f; for (int c = 0; c < maps; c++) { auto& K = kept[c]; const float step = 2 * side(c) / G; vec2 a{-1e9f, -1e9f}, b{1e9f, 1e9f}; if (!everywhere) { a = {1e9f, 1e9f}; b = {-1e9f, -1e9f}; for (int k = 0; k < 8; k++) { const vec4 q = K.v * vec4{k & 1 ? hi.x : lo.x, k & 2 ? hi.y : lo.y, k & 4 ? hi.z : lo.z, 1}; a = {std::min(a.x, q.x), std::min(a.y, q.y)}; b = {std::max(b.x, q.x), std::max(b.y, q.y)}; } }
        for (auto& t : K.tile) if (t.ok && float(t.i + 1) * step > a.x && float(t.i) * step < b.x && float(t.j + 1) * step > a.y && float(t.j) * step < b.y) t.spoilt = true; }
}
// Placed things by squares of 64 m, those that are seen from farthest first; without vehicles, which move
void Renderer::keptIndex() {
    auto& X = keptAt; X.made = grouped; X.square.clear(); X.of.clear(); struct At { uint64_t key; Placed o; }; std::vector<At> v; const auto& P = world->protos;
    for (size_t k = 0; k < pg.size(); k++) if (P[k].shadow && !P[k].vehicle) for (size_t j = 0; j < pg[k].r.size(); j++) if (auto& r = pg[k].r[j]; r.count) { const vec3 c = (r.lo + r.hi) * .5f; v.push_back({uint64_t(int(std::floor(c.x / 64)) + 4000) << 20 | uint64_t(int(std::floor(c.y / 64)) + 4000), {P[k].dist[P[k].nlod - 1], uint32_t(k), uint32_t(j)}}); }
    std::sort(v.begin(), v.end(), [](const At& a, const At& b) { return a.key != b.key ? a.key < b.key : a.o.reach != b.o.reach ? a.o.reach > b.o.reach : a.o.proto != b.o.proto ? a.o.proto < b.o.proto : a.o.range < b.o.range; });
    for (size_t k = 0; k < v.size(); k++) { const Range& r = pg[v[k].o.proto].r[v[k].o.range]; if (!k || v[k].key != v[k - 1].key) X.square.push_back({r.lo, r.hi, uint32_t(k), 0}); auto& s = X.square.back(); s.n++; s.lo = vmin(s.lo, r.lo); s.hi = vmax(s.hi, r.hi); X.of.push_back(v[k].o); }
}
float Renderer::mapSide(int c) { return side(c); }
// The version of a thing that map c gets: made for the distance where the map begins to be read, or for a pixel as wide as its texel; -1: it casts nothing there
int Renderer::castVersion(size_t k, int c) const {
    auto& P = world->protos[k]; const int least = c ? std::max(P.shadowLod, P.wideLod) : P.shadowLod; const float by = instRange * gQ.detail, d = from(c), tx = 2 * side(c) / shadowSize, fit = c || tierNow() < 1 ? tx * FINE : 0; if (!P.shadow || least >= P.nlod || pg[k].R < SMALL[c] * tx) return -1;
    int l = least; while (l < P.nlod && d > P.dist[l] * by) l++; if (l >= P.nlod) return -1; while (l < P.nlod - 1 && fit > P.dist[l]) l++; return l; }
// What throws a shadow into a part of map c (pl: its planes; more: further ones). what: 0 all that stands, without the crowns that lie apart; 1 cars under way; 2 those crowns; 3 both
void Renderer::casters(std::vector<Pick>& out, int c, const vec4 pl[6], const std::vector<vec4>& more, int what) const {
    const bool apart = c < APART, melted = !what && c > 2 && Distant::on(); const float by = instRange * gQ.detail, d = from(c); static thread_local std::vector<int8_t> of; of.assign(pg.size(), -2);
    auto version = [&](size_t k) { auto& P = world->protos[k]; const bool plant = P.foliage || P.tree; if (!live[k] || (plant && (!crowns || (crowns > 1 && (P.radius > 2.f) != (crowns == 2)))) || (P.day && !showDay()) || (P.fair && showDay()) || (P.eve && !festoon()) || (!P.vehicle && (apart && plant && pg[k].R > SWAYS) != (what > 1))) return -1;
        const int l = castVersion(k, c); return l >= 0 && pg[k].count[l] ? l : -1; };
    auto ask = [&](const Placed& o) {
        const size_t k = o.proto; auto& g = pg[k]; if (o.range >= g.r.size()) return; auto& r = g.r[o.range]; if (!r.on || !seen(pl, r.lo, r.hi) || !over(more, r.lo, r.hi) || (melted && Distant::has(o.proto, o.range))) return; int8_t& l = of[k]; if (l == -2) l = int8_t(version(k)); if (l < 0) return; auto& P = world->protos[k]; const int as = l < P.nlod - 1 ? -1 : c > 3 ? P.shadeAs : P.farAs; const uint32_t mesh = as < 0 ? ~0u : uint32_t(as);
        if (r.on < 2 || g.count[l] / 3 * r.on < 900 || (more.empty() && within(pl, r.lo, r.hi))) { out.push_back({uint32_t(k), l, &r, r.first, r.on, mesh}); return; }
        for (uint32_t j = r.first; j < r.first + r.on; j++) { const Inst& i = world->inst[k][j]; const float R = reach(k, i); const vec3 e{R, R, R}; if (!seen(pl, i.p - e, i.p + e) || !over(more, i.p - e, i.p + e)) continue; if (!out.empty() && out.back().r == &r && out.back().first + out.back().n == j) out.back().n++; else out.push_back({uint32_t(k), l, &r, j, 1, mesh}); } };
    if (what < 2 || what > 2) for (size_t k = 0; k < pg.size(); k++) if (world->protos[k].vehicle && !pg[k].r.empty() && seen(pl, pg[k].lo, pg[k].hi)) for (uint32_t j = 0; j < pg[k].r.size(); j++) if (((world->inst[k][pg[k].r[j].first].ex[0] & 16) != 0) == (what > 0)) ask({0, uint32_t(k), j});      // those that drive move, the parked ones stand
    if (what == 1 || (what && !apart)) return; for (auto& s : keptAt.square) if (seen(pl, s.lo, s.hi) && over(more, s.lo, s.hi)) for (uint32_t k = s.first; k < s.first + s.n && d <= keptAt.of[k].reach * by; k++) ask(keptAt.of[k]);
}
bool Renderer::needless(const vec4& q, float r) const {      // casting: the layer that is being drawn; q: a place in its square, r: how far something there reaches beside that. Its shadow lies at the same place, as the square is seen along the light
    if (!casting) return false; const auto& t = *casting; const float x = std::fabs(q.x - t.eye.x), y = std::fabs(q.y - t.eye.y); if (x > t.eye.z + r || y > t.eye.z + r || (x + r < t.eye.w && y + r < t.eye.w)) return true; for (auto& l : keptFan[t.map]) if (l.x * q.x + l.y * q.y + l.z < -r) return true; return false; }
// What the maps get in this frame. Runs while the lists are made, before anything is drawn.
void Renderer::keptLists(const Camera& cam) {
    if (keptAt.made != grouped || keptAt.square.empty()) keptIndex(); Work W = WORK[tierNow()]; if (static const bool off = getenv("NOVRSHADE") != nullptr; gDirect && !off) W.most *= .5f; /* a headset has no picture to spare: the same work on the average, in smaller pieces. NOVRSHADE=1: as on the screen */ const int N = shadowSize, S = N / G; const bool things = !(gMeter.skip & SKIP_INST), still = !(gMeter.skip & SKIP_STATIC); const float slower = float(tierOf(tierNow()).tileEvery) / float(std::max(1, gQ.tileEvery)); const double now = clock; nCast = 0;
    auto next = [&]() -> Cast& { if (casts.size() == nCast) casts.emplace_back(); auto& t = casts[nCast]; t.lamp = -1; t.ready = true; t.moves = t.squares = false; t.people = true; t.list.pick.clear(); t.list.runs.clear(); return t; };
    auto weigh = [&](const Cast& t) { double n = 0; for (auto& d : t.list.draws) n += double(pg[size_t(d.proto)].count[d.lod] / 3) * d.count; for (GLsizei c : t.list.runs.n) n += c / 3; return n; };
    // What moves, where it is seen: nearer than the map before begins to be read alone, farther than this one is, or beside the view its shadow is not wanted. On a telephone each layer is drawn in every
    // other frame, the nearest and the others by turns, as it always was there; the crowns of the second map in every fourth. All at once when a square has gone on or the view has turned out of what was drawn.
    double left = W.most, spent = 0; const bool jump = accum >= 0; const vec3 ahead = cam.dir();
    bool again[4]; for (int g = 0; g < 4; g++) { const int n = g < 3 ? gQ.nearEvery : 4 * std::max(1, gQ.tileEvery); again[g] = jump || n < 2 || (frameNo + (g > 0)) % n == 0; for (int c = g < 3 ? g : MAPS; c < (g < 2 ? g + 1 : g < 3 ? MAPS : MAPS + 1); c++) { auto& O = keptOn[c]; again[g] |= !O.ok || memcmp(&O.m, &F.shadow[g < 3 ? c : 1], sizeof(mat4)) || dot(O.dir, ahead) < .9945f || length(O.at - cam.p) > 1.2f; } }
    for (int c = 0; c < MAPS + 1; c++) {
        const bool wood = c == MAPS; const int m = wood ? 1 : c, group = wood ? 3 : std::min(c, 2); auto& O = keptOn[c]; if (!again[group]) { if (wood) F.wrap[1].w = O.mark; else F.move[c] = O.move; continue; }
        const vec4 e = F.shadow[m] * vec4{cam.p.x, cam.p.y, cam.p.z, 1}; const float r = side(m); const bool holds = wood || gQ.nearEvery > 1;
        const float in = m ? std::max(0.f, (side(m - 1) * USE * (1 - 2 * BLEND) - 1.7f) / r) : -1.f; auto& t = next(); t.map = m; t.moves = true; t.people = !wood; t.eye = {e.x, e.y, USE + (holds ? 2.9f : 1.7f) / r, wood ? -1.f : in}; const auto fan = viewFan(cam, F.shadow[m], r, holds ? 1.35f : 1.01f); if (!wood) F.move[c] = {0, 0, 0, 0}, keptFan[c] = fan;
        const mat4& M = F.shadow[m]; static std::vector<vec4> more; more.clear(); for (vec3 n : fan) more.push_back({n.x * M.at(0, 0) + n.y * M.at(1, 0), n.x * M.at(0, 1) + n.y * M.at(1, 1), n.x * M.at(0, 2) + n.y * M.at(1, 2), n.x * M.at(0, 3) + n.y * M.at(1, 3) + n.z});
        vec4 pl[6]; frustum(M, pl); for (int k = 0; k < 4; k++) { const float s = k & 1 ? -1.f : 1.f; pl[k].w = M.at(3, 3) * t.eye.z + s * (M.at(k / 2, 3) - (k < 2 ? e.x : e.y)); }      // round the eye, not the whole square
        if (things) { casters(t.list.pick, m, pl, more, wood ? 2 : c ? 1 : 3); if (c && !wood) t.list.pick.erase(std::remove_if(t.list.pick.begin(), t.list.pick.end(), [&](const Pick& p) { const vec3 q = (p.r->lo + p.r->hi) * .5f; const vec4 u = M * vec4{q.x, q.y, q.z, 1}; const float R = length(p.r->hi - p.r->lo) * .5f / r; return std::fabs(u.x - e.x) + R < t.eye.w && std::fabs(u.y - e.y) + R < t.eye.w; }), t.list.pick.end()); }
        arrange(t.list, t.list.pick, nullptr); bool any = !t.list.draws.empty(); casting = &t; auto here = [&](vec3 p, float R) { if (!any) any = !needless(M * vec4{p.x, p.y, p.z, 1}, R / r); };
        if (c < 4) { for (auto& d : people) here(d.at + vec3{0, 0, .9f}, 1.6f); if (gQ.animals && c < 3) { for (auto& d : gDogDraws) here(d.at, 1.2f); for (auto& d : gBirdDraws) here(d.at, 1.2f); } } casting = nullptr;
        const int k = wood ? 0 : std::max(0, c - 2), H = c < 2 || wood ? N : N / 2; t.layer = wood ? CROWNS : MAPS + std::min(c, 2); t.x = t.vx = (k & 1) * H; t.y = t.vy = (k >> 1) * H; t.w = t.h = H; if (any) nCast++;
        if (wood) F.wrap[1].w = any ? float(CROWNS) : 0.f; else if (any) F.move[c] = {float(t.x) / N, float(t.y) / N, float(H) / N, float(t.layer)}; O = {true, M, ahead, cam.p, wood ? vec4{0, 0, 0, 0} : F.move[c], F.wrap[1].w};
    }
    // tiles from i0, j0 up to before i1, j1, all within one turn of the torus; -1: they would have been too much
    auto draw = [&](int c, L i0, L j0, L i1, L j1, double room) {
        auto& K = kept[c]; const float step = 2 * side(c) / G, tx = step / S; const L a = down(i0, G) * G, b = down(j0, G) * G; auto& t = next(); t.map = t.layer = c; t.vx = int(K.ox - a) * S; t.vy = int(K.oy - b) * S; t.x = int(i0 - a) * S; t.y = int(j0 - b) * S; t.w = int(i1 - i0) * S; t.h = int(j1 - j0) * S; t.part = ortho(i0 * step - tx, i1 * step + tx, j0 * step - tx, j1 * step + tx, -TOWARDS, AWAY) * K.v; vec4 pl[6]; frustum(t.part, pl); static const std::vector<vec4> none;
        if (things) casters(t.list.pick, c, pl, none, 0); arrange(t.list, t.list.pick, nullptr); t.squares = still && Distant::on(); /* into the first three maps only those whose full version is not there */ if (still && !(t.squares && c > 2)) for (auto& o : cells) if (seen(pl, o.lo, o.hi)) for (int k = o.first; k < o.last; k++) if (seen(pl, chunks[size_t(k)].lo, chunks[size_t(k)].hi)) t.list.runs.add(chunks[size_t(k)]);
        bool leafy = false; for (auto& p : t.list.pick) leafy |= (world->protos[p.proto].foliage || world->protos[p.proto].tree) && pg[p.proto].R > SWAYS; const double n = weigh(t); if (n > room) return -1.; nCast++; left -= n; spent += n; for (L j = j0; j < j1; j++) for (L i = i0; i < i1; i++) K.tile[slot(i, j)] = {i, j, true, false, leafy, K.aim, now}; return n; };
    auto missing = [&](const KeptMap& K, L i, L j) { auto& t = K.tile[slot(i, j)]; return !t.ok || t.i != i || t.j != j; }; int made = 0;
    // What has come into the squares: first the tile that the eye will soonest come to see in its map; at the start, or after a leap to another place, whole maps, the nearest first, the outermost in the next frames
    for (bool stop = false; !stop;) {
        int c = -1; L bi = 0, bj = 0; float soon = 1e9f; bool must = false;
        for (int m = 0; m < MAPS; m++) {
            auto& K = kept[m]; const float step = 2 * side(m) / G; const vec4 q = K.v * vec4{cam.p.x, cam.p.y, cam.p.z, 1}; float best = 1e9f; L x = 0, y = 0;
            for (L j = K.oy; j < K.oy + G; j++) for (L i = K.ox; i < K.ox + G; i++) if (missing(K, i, j)) if (const float d = std::max(std::fabs(i + .5f - q.x / step), std::fabs(j + .5f - q.y / step)) - .5f; d < best) best = d, x = i, y = j;
            if (best > 1e8f) continue; const bool now_ = jump || best < USE * .5f * (G / 2); if (const float metres = now_ ? -1e6f + m : best * step - USE * side(m); metres < soon) soon = metres, c = m, bi = x, bj = y, must = now_; }
        if (c < 0 || (must && !jump && !kept[c].whole && spent > 3e6)) break; auto& K = kept[c]; const L i0 = std::max(K.ox, down(bi, G) * G), i1 = std::min(K.ox + G, (down(bi, G) + 1) * G), j0 = std::max(K.oy, down(bj, G) * G), j1 = std::min(K.oy + G, (down(bj, G) + 1) * G), most = must ? G : K.run; L a0 = bi, a1 = bi + 1, b0 = bj, b1 = bj + 1;
        auto free = [&](L x0, L x1, L y0, L y1) { for (L j = y0; j < y1; j++) for (L i = x0; i < x1; i++) if (!missing(K, i, j)) return false; return true; }; auto wide = [&] { while (a1 - a0 < most) { if (a1 < i1 && free(a1, a1 + 1, b0, b1)) a1++; else if (a0 > i0 && free(a0 - 1, a0, b0, b1)) a0--; else break; } }; auto tall = [&] { while (b1 - b0 < most) { if (b1 < j1 && free(a0, a1, b1, b1 + 1)) b1++; else if (b0 > j0 && free(a0, a1, b0 - 1, b0)) b0--; else break; } };
        if ((bi + 1 < i1 && missing(K, bi + 1, bj)) || (bi > i0 && missing(K, bi - 1, bj))) wide(), tall(); else tall(), wide();
        const double n = draw(c, a0, b0, a1, b1, must || (!made && K.run < 2) ? 1e18 : left); if (n < 0) { K.run = std::max<L>(1, K.run / 2); stop = made > 0; continue; } made++;      // too much for this frame: a shorter piece, one at least
        if (!must) { if (n > W.most / 2) K.run = std::max<L>(1, K.run / 2); else if (n < W.most / 8) K.run = std::min<L>(G, K.run * 2); }
    }
    // Tiles whose turn it is again: those that are spoilt, those that the leaves in the wind have left behind (where they are seen), those drawn with the sun of a while ago
    keptRoom = std::clamp(keptRoom + W.steady * slower - spent, -2. * W.most, double(W.most)); const bool blows = accum < 0 && !this->still && F.wind.z > .02f;
    for (int n = 0; n < 8 && accum < 0 && keptRoom > 0; n++) {
        int bc = -1; L bi = 0, bj = 0; float late = 1; for (int c = 0; c < MAPS; c++) { auto& K = kept[c]; const vec4 e = F.shadow[c] * vec4{cam.p.x, cam.p.y, cam.p.z, 1}; const float in = c ? side(c - 1) * USE * (1 - 2 * BLEND) / side(c) : 0; const bool sways = blows && c == APART;
            for (L j = K.oy; j < K.oy + G; j++) for (L i = K.ox; i < K.ox + G; i++) { auto& t = K.tile[slot(i, j)]; if (missing(K, i, j)) continue; float l = t.spoilt ? 20.f : t.aim != K.aim ? 1.01f + 4 * float(now - K.aimed) : 0; if (sways && t.leafy) { const float x = (float(i - K.ox) + .5f) * 2 / G - 1, y = (float(j - K.oy) + .5f) * 2 / G - 1, w = 1.f / G; if (std::max(std::fabs(x - e.x), std::fabs(y - e.y)) + w > in) { bool on = true; for (auto& f : keptFan[c]) on &= f.x * x + f.y * y + f.z > -1.5f * w; if (on) l = std::max(l, float(now - t.born) / EVERY); } } if (l > late) late = l, bc = c, bi = i, bj = j; } }
        if (bc < 0) break; auto& K = kept[bc]; const L u = K.unit, i0 = std::max(K.ox, down(bi, u) * u), j0 = std::max(K.oy, down(bj, u) * u), i1 = std::min(K.ox + G, (down(bi, u) + 1) * u), j1 = std::min(K.oy + G, (down(bj, u) + 1) * u); bool whole = true; for (L j = j0; j < j1; j++) for (L i = i0; i < i1; i++) whole &= !missing(K, i, j);
        const double was = spent, room = made || (whole && K.unit > 2) ? left : 1e18, k = whole ? draw(bc, i0, j0, i1, j1, room) : draw(bc, bi, bj, bi + 1, bj + 1, room); if (k < 0) { K.unit = 2;      /* not less: a tree that reaches into a piece is drawn whole for it, however small it is */ if (made) break; continue; } if (whole && k < W.most * .12) K.unit = 4; made++; keptRoom -= spent - was;
    }
    for (int c = 0; c < MAPS; c++) {      // how far they may be read
        auto& K = kept[c]; const vec4 e = F.shadow[c] * vec4{cam.p.x, cam.p.y, cam.p.z, 1}; const float m = 6.f / N, x = e.x * .5f + .5f, y = e.y * .5f + .5f, h = USE * .5f; float b[4] = {std::max(m, x - h), std::max(m, y - h), std::min(1 - m, x + h), std::min(1 - m, y + h)};
        for (L j = 0; j < G; j++) for (L i = 0; i < G; i++) { if (!missing(K, K.ox + i, K.oy + j)) continue; const float t[4] = {float(i) / G - 2.f / N, float(j) / G - 2.f / N, float(i + 1) / G + 2.f / N, float(j + 1) / G + 2.f / N}; if (t[0] >= b[2] || t[2] <= b[0] || t[1] >= b[3] || t[3] <= b[1]) continue; const float cut[4] = {t[2] - b[0], t[3] - b[1], b[2] - t[0], b[3] - t[1]}; int k = 0; for (int q = 1; q < 4; q++) if (cut[q] < cut[k]) k = q; b[k] = t[(k + 2) % 4]; }
        F.held[c] = b[0] < b[2] && b[1] < b[3] ? vec4{b[0], b[1], b[2], b[3]} : vec4{2, 2, -1, -1}; }
    static const bool tell = getenv("KEPTSTAT") != nullptr; if (tell && accum < 0) { static double sum = 0, top = 0, mv = 0; static int f = 0, p = 0; double a = 0; for (size_t k = 0; k < nCast; k++) if (casts[k].moves) a += weigh(casts[k]); mv += a; sum += spent; top = std::max(top, spent); p += made; if (++f % 60 == 0) { fprintf(stderr, "kept maps: %.1f k a frame, most %.1f k, %.2f pieces; what moves %.1f k\n", sum / 60e3, top / 1e3, p / 60., mv / 60e3); sum = top = mv = 0; p = 0; } }
}
