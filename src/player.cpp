// The walker (see player.h): collision, steps, jumps, and what others need to know to show and to hear a person walk.
#include "stow.h"
#include "cook.h"
#include "kept.h"
#include "people.h"
#include "nav.h"
#include "player.h"
#include "prints.h"
#include "render.h"
#include "robot.h"
#include "shut.h"
#include "chapel_inside.h"
#include "inside.h"
#include <unordered_map>
#include "traffic.h"
static const Bvh* gCol = nullptr;      // for floorUnder
void floorOn(const Bvh& b) { gCol = &b; }
// what a walker bumps into: the finest shape of a thing that is still cheap (a parked car is a plain body), nothing for what stands on roofs
static int bodyLod(const Proto& P) { int l = P.nlod > 1 ? 1 : 0; if (P.tree) return l; while (l + 1 < P.nlod && P.lod[l].i.size() > 1500 && !P.lod[l + 1].i.empty()) l++; return l; }
// Columns, piers, lamps and two sculptures that one could walk into: found by looking for a place to stand within each thing that is drawn
static void solidToo(World& W) {
    for (auto& f : Nav::firm()) if (const int k = W.proto(f.name); k >= 0) W.protos[size_t(k)].collide = true; else fprintf(stderr, "collision: there is no %s\n", f.name);
}
void Player::build(World& world) {
    w = &world; World& W = world;
    solidToo(W); findRooms(); shut::make(W);
    // small pieces high up on the walls stop nobody: the highest ground within some metres, and what is tiny and well above it is left out
    const int HX = 336, HY = 396; std::vector<float> top(size_t(HX) * HY, -1e9f), high(top.size()); parallelFor(HY, [&](int j) { for (int i = 0; i < HX; i++) for (float u : {.5f, 2.f, 3.5f}) for (float v : {.5f, 2.f, 3.5f}) top[size_t(j) * HX + i] = std::max(top[size_t(j) * HX + i], W.groundZ(-672 + i * 4 + u, -792 + j * 4 + v)); });
    for (int j = 0; j < HY; j++) for (int i = 0; i < HX; i++) { float z = -1e9f; for (int y = std::max(0, j - 1); y <= std::min(HY - 1, j + 1); y++) for (int x = std::max(0, i - 1); x <= std::min(HX - 1, i + 1); x++) z = std::max(z, top[size_t(y) * HX + x]); high[size_t(j) * HX + i] = z + 10; }
    auto far = [&](vec3 p, vec3 q, vec3 r) { const float z = std::min({p.z, q.z, r.z}); const int i = int((p.x + 672) / 4), j = int((p.y + 792) / 4); return i >= 0 && j >= 0 && i < HX && j < HY && z > high[size_t(j) * HX + i] && dot(q - p, q - p) < 1 && dot(r - p, r - p) < 1; };
    auto aloft = [&](const Inst& in) { return in.p.z > W.groundZ(in.p.x, in.p.y) + 6; };
    auto inRoom = [](vec3 p, vec3 q, vec3 r) { const vec3 c = (p + q + r) * (1 / 3.f); if (inside::yard(c)) return false; if (inside::within(c)) return true; for (vec3 e : {p, q, r, (p + q) * .5f, (q + r) * .5f, (r + p) * .5f}) if (inside::within(e + (c - e) * .06f)) return true; return false; };      // any part of it: a wall of a set may reach from one room through the floor into another
    struct Some { std::vector<vec3> v; std::vector<uint32_t> id /* of each triangle: its material */; }; std::vector<std::function<void(Some&)>> work /* side by side, laid one after another in this order */; auto keep = [](vec3 p) { return std::fabs(p.x) < 640 && p.y > -760 && p.y < 1004; }; auto& m = W.st;
    const size_t part = 3 << 16; for (size_t from = 0; from < m.i.size(); from += part) work.push_back([&, from](Some& o) { auto &v = o.v; auto& id = o.id; for (size_t i = from; i < from + part && i + 2 < m.i.size(); i += 3) { const Vtx &p = m.v[m.i[i]], &q = m.v[m.i[i + 1]], &r = m.v[m.i[i + 2]]; if (p.mat == M_ROADPAINT || (p.ex[1] == 77 && (p.mat == M_IRON || p.mat == M_BRONZE || p.mat == M_VERDIGRIS || p.mat == M_ALU || p.mat == M_CHROME || p.mat == M_PAINT || p.mat == M_SASH)) /* railings: railkit.cpp gives them a plain strip instead */ || !keep(p.p) || p.p.z > 120 || far(p.p, q.p, r.p) || (p.ex[2] == 0 && p.mat != M_CITYWALL && inRoom(p.p, q.p, r.p) && q.ex[2] == 0 && r.ex[2] == 0) /* a lit set behind glass, in whose place the interior stands (gbuffer.vert) */) continue; v.push_back(p.p); v.push_back(q.p); v.push_back(r.p); id.push_back(p.mat); } });
    for (size_t k = 0; k < W.protos.size(); k++) if (W.protos[k].collide) work.push_back([&, k](Some& o) { auto &v = o.v; auto& id = o.id; auto& P = W.protos[k]; const stow::Open plain(W, k); const Mesh& g = P.lod[bodyLod(P)]; for (auto& in : W.inst[k]) if (keep(in.p) && !aloft(in) && !(P.vehicle && (in.ex[0] & 28))) for (size_t n = 0; n < g.i.size(); n++) { uint32_t i = g.i[n]; if (P.tree) { if (n % 3 == 0) { vec3 lo = g.v[g.i[n]].p, hi = lo; for (int e = 1; e < 3; e++) { vec3 q = g.v[g.i[n + e]].p; lo = {std::min(lo.x, q.x), std::min(lo.y, q.y), std::min(lo.z, q.z)}; hi = {std::max(hi.x, q.x), std::max(hi.y, q.y), std::max(hi.z, q.z)}; } vec3 m = (lo + hi) * (.5f * in.scale); if (lo.z * in.scale > 2.2f || m.x * m.x + m.y * m.y > 1.4f) { n += 2; continue; } } /* only the trunk stops a walker: one ducks under a limb and brushes twigs aside */ const Vtx& t = g.v[i]; vec3 q = t.p * in.scale; float c = std::cos(in.yaw), s = std::sin(in.yaw); v.push_back({in.p.x + q.x * c - q.y * s, in.p.y + q.x * s + q.y * c, in.p.z + q.z}); } else v.push_back(instXf(in, g.v[i])); if (n % 3 == 2) id.push_back(g.v[i].mat); } });
    std::vector<vec3> v; std::vector<uint32_t> id; { std::vector<Some> got(work.size()); parallelFor(int(work.size()), [&](int k) { Some& o = got[size_t(k)]; work[size_t(k)](o); o.v.shrink_to_fit(); o.id.shrink_to_fit(); }); giveBack(); std::vector<size_t> at(got.size() + 1, 0); for (size_t k = 0; k < got.size(); k++) at[k + 1] = at[k] + got[k].id.size(); v.reserve(at.back() * 3 + W.colTri.size()); id.reserve(at.back() + W.colTri.size() / 3);
        size_t gone = 0; for (Some& o : got) { v.insert(v.end(), o.v.begin(), o.v.end()); id.insert(id.end(), o.id.begin(), o.id.end()); gone += o.id.size(); o = {}; if (gone > at.back() / 4) giveBack(), gone = 0; } got.clear(); giveBack(); }      // one after the other, each let go of at once: side by side both lists stood there whole
    if (getenv("PASSTIME")) { std::vector<std::pair<size_t, std::string>> top; for (size_t k = 0; k < W.protos.size(); k++) if (W.protos[k].collide) { auto& P = W.protos[k]; const stow::Open plain(W, k); const Mesh& g = P.lod[bodyLod(P)]; size_t c = 0; for (auto& in : W.inst[k]) c += keep(in.p) && !aloft(in); top.push_back({c * g.i.size() / 3, P.name + (P.tree ? " (tree)" : "")}); } std::sort(top.rbegin(), top.rend()); fprintf(stderr, "collision: %zu triangles, %zu of them static\n", v.size() / 3, m.i.size() / 3); for (size_t i = 0; i < 25 && i < top.size(); i++) if (top[i].first) fprintf(stderr, "  %9zu %s\n", top[i].first, top[i].second.c_str()); }
    for (size_t k = 0; k + 2 < W.colTri.size(); k += 3) { const vec3 &p = W.colTri[k], &q = W.colTri[k + 1], &r = W.colTri[k + 2]; bool open = false; /* a wall that closed a shell now open, at any height of it */ vec3 c = (p + q + r) * (1 / 3.f); if (inside::yard(c)) { v.insert(v.end(), {p, q, r}); continue; } const float hi = std::min(std::max({p.z, q.z, r.z}), 120.f); for (c.z = std::min({p.z, q.z, r.z}) + .5f; c.z < hi && !open; c.z += 1) open = inside::within(c); if (!open) v.insert(v.end(), {p, q, r}); } id.resize(v.size() / 3, 255);
    std::vector<uint32_t> order; std::vector<std::pair<uint32_t, uint32_t>> tree; col.nodes.clear(); col.tris.clear(); col.slim = stow::on;      // kept are only the order and what hangs on what: the corners stand in the world already
    kept::part("walls", [&] { col.build(v, id, 6, &order); for (auto& n : col.nodes) tree.push_back({n.first, n.count}); }, order, tree);
    if (col.nodes.empty() && order.size() != id.size()) col.build(v, id, 6); else if (col.nodes.empty()) { col.nodes.resize(tree.size()); for (size_t k = 0; k < tree.size(); k++) col.nodes[k].first = tree[k].first, col.nodes[k].count = tree[k].second; col.fill(v, id, order); } if (col.slim) fprintf(stderr, "walls: %zu triangles, %zu boxes, %.0f MB\n", col.many(), col.nodes.size(), double(col.bytes()) * 1e-6); kept::hash("walls: boxes", col.nodes.data(), col.nodes.size() * sizeof(Bvh::Node)); kept::hash("walls: triangles", col.tris.data(), col.tris.size() * sizeof(Bvh::Tri));
    gCol = &col; if (const char* e = getenv("HITAT")) { vec3 q; sscanf(e, "%f,%f,%f", &q.x, &q.y, &q.z); col.query(q - vec3{.4f, .4f, .5f}, q + vec3{.4f, .4f, .8f}, [&](const Bvh::Tri& t) { const vec3 b = t.a + t.e1, c = t.a + t.e2; fprintf(stderr, "hit: material %u  %.2f %.2f %.2f  %.2f %.2f %.2f  %.2f %.2f %.2f\n", t.id, t.a.x, t.a.y, t.a.z, b.x, b.y, b.z, c.x, c.y, c.z); }); }      // HITAT=x,y,z: what a walker would touch there
}
void Player::start(World& world) { w = &world; gCol = &col; }
float Player::floorAt(vec3 p, float up, float down) const { Bvh::Hit h; float best = -1e9f; for (int k = 0; k < 5; k++) { vec3 o{p.x + (k == 1 ? .16f : k == 2 ? -.16f : 0), p.y + (k == 3 ? .16f : k == 4 ? -.16f : 0), p.z + up}; if (col.trace(o, {0, 0, -1}, up + down, h) && std::fabs(h.n.z) > .5f) best = std::max(best, o.z - h.t); } return best; }
float floorUnder(vec3 p, float up, float down) { Bvh::Hit h; return gCol && gCol->trace({p.x, p.y, p.z + up}, {0, 0, -1}, up + down, h) ? p.z + up - h.t : -1e9f; }
float Player::ceilingOver(vec3 p) const { Bvh::Hit h; return col.trace({p.x, p.y, p.z + 1.7f}, {0, 0, 1}, 200, h) ? h.t + 1.7f : 200; }
// The inside of a building behind a door or a pane, empty up to the roof. Porches, arcades and lobbies have a ceiling: the highest, Low's, is 11 m up; no ceiling at all is a yard.
bool Player::shellAt(vec3 p) const { if (const int h = inside::hollow(p)) return h < 0; if (!roomAt(p) || (p.x > 233 && p.x < 248 && p.y > -23 && p.y < -15) /* East Campus: an open stair in a tall shaft */ || length(vec2{p.x + 370.55f, p.y - 459.1f}) < 15 /* the hall of Grant's Tomb */) return false; const float c = ceilingOver(p); return c > 12.5f && c < 190; }
vec3 Player::slide(vec3 p, vec3 d, bool low) const {            // push a vertical capsule out of walls; low: crouching
    const float R = .30f; vec3 q = p + d; for (int it = 0; it < 4; it++) { bool hit = false; for (float hz : {.73f, 1.1f, 1.55f}) { if (low && hz > 1) break; vec3 c{q.x, q.y, q.z + hz}; vec3 push{0, 0, 0}; float deep = 0; col.query(c - vec3{R, R, R}, c + vec3{R, R, R}, [&](const Bvh::Tri& t) {
        vec3 ab = t.e1, ac = t.e2, ap = c - t.a; float d1 = dot(ab, ap), d2 = dot(ac, ap); vec3 cp; vec3 b = t.a + ab, e = t.a + ac; vec3 bp = c - b, ep = c - e; float d3 = dot(ab, bp), d4 = dot(ac, bp), d5 = dot(ab, ep), d6 = dot(ac, ep), vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4;
        if (d1 <= 0 && d2 <= 0) cp = t.a; else if (d3 >= 0 && d4 <= d3) cp = b; else if (vc <= 0 && d1 >= 0 && d3 <= 0) cp = t.a + ab * (d1 / (d1 - d3)); else if (d6 >= 0 && d5 <= d6) cp = e; else if (vb <= 0 && d2 >= 0 && d6 <= 0) cp = t.a + ac * (d2 / (d2 - d6)); else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) cp = b + (e - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6))); else { float dn = 1 / (va + vb + vc); cp = t.a + ab * (vb * dn) + ac * (vc * dn); }
        vec3 dv = c - cp; dv.z = 0; vec3 fv = c - cp; float L = length(fv), Lh = length(dv); if (L < R && Lh > 1e-4f) { float dp = R - L; if (dp > deep) { deep = dp; push = dv * (dp / Lh); } } }); if (deep > 0) { q += push; hit = true; } } if (!hit) break; } return inside::barred(p, q);
}
bool Player::freeAt(vec3 p) const {                    // can one walk off in at least three of eight directions?
    int n = 0; for (int k = 0; k < 8; k++) { vec3 d{std::cos(k * PI / 4) * .1f, std::sin(k * PI / 4) * .1f, 0}, q = p; for (int i = 0; i < 4; i++) { vec3 r = slide(q, d); float g = floorAt(r, .55f, 60); if (g > q.z + .42f) break; r.z = g; q = r; } n += length(vec3{q.x - p.x, q.y - p.y, 0}) > .3f; } return n >= 3;
}
// Free, and can one get 1.2 m away? Behind a panel along a wall one can shuffle to and fro and still not leave.
bool Player::openAt(vec3 p) const {
    if (!freeAt(p)) return false; for (int k = 0; k < 16; k++) { const vec3 d{std::cos(k * PI / 8) * .1f, std::sin(k * PI / 8) * .1f, 0}; vec3 q = p; for (int i = 0; i < 24; i++) { vec3 r = slide(q, d); const float g = floorAt(r, .55f, 60); if (g > q.z + .42f || g < q.z - LEDGE) break; r.z = g; q = r; if (length(vec3{q.x - p.x, q.y - p.y, 0}) > 1.2f) return true; } }
    return false;
}
// ---- one step of 1/120 s ------------------------------------------------------------------------------------------------------------------
static const float H = 1 / 120.f, G = 9.81f, LEAP = 2.971f /* m/s: 0.45 m high */, BEND = .07f /* s in the knees before it */, UP = .42f, DOWN = .45f /* what a foot reaches without a jump */, EYE = 1.63f, LOW = 1.02f /* the eye upright and crouching */;
static float turned(float a) { return std::remainder(a, 2 * PI); }
// tries to go by d; along the wall, the kerb or the rim of a ledge where the straight way is barred
bool Player::step(vec3 d) {
    vec3& p = now.p; const bool out = !shellAt(p), low = now.duck > .5f;
    for (int k = 0; k < 7; k++) { const float t = ((k + 1) / 2) * 25 * PI / 180 * (k % 2 ? side : -side), c = std::cos(t), s = std::sin(t); if (k && k % 2 == 0 && sinceTurn < .3f) continue; /* does not tremble in a corner */ const vec3 e = vec3{d.x * c - d.y * s, d.x * s + d.y * c, 0} * c; vec3 q = slide(p, e, low); const float g = floorAt(q, .55f, 60);
        if (g > -1e8f && (g < from - LEDGE || g > p.z + UP || (out && shellAt({q.x, q.y, g})))) continue;      // nobody walks or jumps off a ledge into a light well, nor through a door into an empty shell
        if (k && k % 2 == 0) { side = -side; sinceTurn = 0; } p.x = q.x; p.y = q.y; return true; }
    return false;
}
// Can one really walk off from here? By the same short steps as a walker who starts from rest, first back from where he pushes: beside a trunk and the rail round it a stride of ten centimetres found a way out (openAt), and none of the steps did
bool Player::leaves() {
    const Pose was = now; const float turn = sinceTurn, to = side, high = from; bool yes = false;
    for (int k = 0; k < 8 && !yes; k++) { now = was; sinceTurn = turn; from = was.p.z; const float a = tilt + PI + ((k + 1) / 2) * (k & 1 ? PI / 4 : -PI / 4); const vec3 d{std::cos(a), std::sin(a), 0}; float v1 = 0; for (int i = 0; i < 90 && !yes; i++) { v1 = std::min(1.4f, v1 + 8 * H); sinceTurn += H; if (!step(d * (v1 * H))) { v1 = 0; continue; } const float g = floorAt(now.p, .55f, 2); if (g > -1e8f && g > now.p.z - DOWN) now.p.z = from = g; yes = length(vec2{now.p.x - was.p.x, now.p.y - was.p.y}) > .35f; } }
    now = was; sinceTurn = turn; side = to; from = high; return yes;
}
// wedged between things that stop every step (a hedge and a trunk): after a second of trying without getting anywhere, back to the last free place
void Player::unwedge(float gone, bool trying) {
    vec3& p = now.p; const float far = length(p - good); if (!trying || !ground || length(p - mark) > .25f) { mark = p; tried = 0; } else tried += H; if (any && far > 6) any = false;
    if ((!any || far > 1.2f) && ground && gone > .06f * H && openAt(p)) { good = p; any = true; }
    if (tried <= 1) return; tried = 0; if ((openAt(p) && leaves()) || inside::shutBy(p, {std::cos(tilt), std::sin(tilt), 0}) /* he pushes against a door that waits for his hand */) return; vec3 to = any ? good : p; const vec3 stuck = p; const auto reach = [&](vec3 q) { for (float h : {.6f, .9f, 1.3f}) { const vec3 a = p + vec3{0, 0, h}, d = q + vec3{0, 0, h} - a; const float L = length(d); Bvh::Hit t; if (L > 1e-3f && (col.trace(a, d * (1 / L), L, t) || col.trace(a + d, d * (-1 / L), L, t))) return false; } return inside::within(q + vec3{0, 0, 1}) == inside::within(p + vec3{0, 0, 1}) && shellAt(q) == shellAt(p); }; /* never to the far side of a fence, a hedge or a wall, nor into a house */ const auto fine = [&](vec3 q) { p = q; const bool yes = openAt(q) && leaves(); p = stuck; return yes; }; if (any && !fine(good)) any = false; /* and a way out is looked for round about; where there is none that place is still better than this */
    for (int k = 0; !any && k < 96; k++) { const float r = .5f * (1 + k / 12), t = k * PI / 6; vec3 q{p.x + r * std::cos(t), p.y + r * std::sin(t), p.z}; const float g = floorAt(q, .55f, 2); if (g > p.z - 1 && g < p.z + UP) { q.z = g; if (reach(q) && fine(q)) { to = q; break; } } }
    p = to; v = {0, 0, 0}; now.lift = liftV = 0; last = now;
}
// The ground over a pace before and behind: its mean is what the eye follows, so that a flight of steps feels like a ramp, and its fall is what makes one slower.
void Player::ahead(vec3 dir, float reach) {
    const vec3 p = now.p; float sum = p.z, end[2] = {p.z, p.z}; const int N = 8;
    for (int b = 0; b < 2; b++) { float z = p.z; bool on = true; for (int k = 1; k <= N; k++) { if (on) { const float r = reach * k / N * (b ? -1 : 1), g = p.x + dir.x * r, h = p.y + dir.y * r; Bvh::Hit t; if (col.trace({g, h, z + UP}, {0, 0, -1}, 2 * UP, t)) z += UP - t.t; else on = false; } sum += z; } end[b] = z; }
    aim = clampf(sum / (2 * N + 1) - p.z, -.4f, .4f); if (reach > .3f) rise = clampf((end[0] - end[1]) / (2 * reach), -1.f, 1.f);
}
// Is there an edge ahead that one can pull oneself up to: higher than a step, no higher than what one may drop from, with room to stand on it? The same for the robot.
bool Player::edgeAhead(vec3 p, vec3 dir, float most, vec3& to) const {
    for (float r : {.36f, .5f, .64f}) { const vec3 q{p.x + dir.x * r, p.y + dir.y * r, p.z}; float g = 0; bool flat = true;
        for (int k = 0; k < 4 && flat; k++) { const float b = k == 1 ? .15f : k == 2 ? .32f : 0; Bvh::Hit h; flat = col.trace({q.x + dir.x * b, q.y + dir.y * b, p.z + most}, {0, 0, -1}, most - UP, h) && h.id != 255 && h.id != M_HEDGE && h.id != M_LEAF && std::fabs(h.n.z) > .8f; const float z = p.z + most - h.t; if (!k) g = z; else flat = flat && std::fabs(z - g) < .1f; }
        if (!flat) continue; Bvh::Hit h; if (col.trace({p.x, p.y, p.z + 1}, {0, 0, 1}, g - p.z + .75f, h) || col.trace({q.x, q.y, g + .1f}, {0, 0, 1}, 1.7f, h)) continue;
        const vec3 up{q.x, q.y, g}, o = slide(up, {0, 0, 0}) - up; if (dot(o, o) > .0025f || (shellAt(up) && !shellAt(p))) continue; const vec3 mid{p.x, p.y, g}, m = slide(mid, {0, 0, 0}) - mid; if (dot(m, m) > .04f) continue; to = up; return true; }
    return false;
}
// Or a fence, a chain or a low wall to climb over: no higher than 1.3 m from either side, so that there is always a way back.
bool Player::fenceAhead(vec3 p, vec3 dir, vec3& to) const {
    for (float L = .7f; L < 1.45f; L += .12f) { const vec3 q{p.x + dir.x * L, p.y + dir.y * L, p.z}; const float g = floorAt(q, UP, LEDGE); if (g < p.z - LEDGE) continue; const vec3 at{q.x, q.y, g}, o = slide(at, {0, 0, 0}) - at; if (dot(o, o) > .001f || (shellAt(at) && !shellAt(p))) continue; Bvh::Hit h; if (col.trace({q.x, q.y, g + .5f}, {0, 0, 1}, 2.1f, h)) continue;
        vec3 s{p.x, p.y, std::min(p.z, g) + .87f}; bool free = true; const int n = int(L / .1f) + 1; for (int k = 0; k < n && free; k++) { const vec3 e = s + dir * (L / n), m = slide(s, dir * (L / n)) - e; free = dot(m, m) < .0009f; s = e; } if (!free) continue;
        to = at; return true; }
    return false;
}
void Player::tick(const Intent& in, vec3 want, float along) {
    clock += H; sinceTurn += H; last = now; vec3& p = now.p; const float amount = length(want);
    if (s.climb > 0) {      // up over an edge: first the height, then the last half pace
        s.climb += H / climbFor; const float u = std::min(1.f, s.climb), a = smoothstep(0, .75f, u), b = smoothstep(.45f, 1, u); p = {mixf(edge0.x, edge1.x, b), mixf(edge0.y, edge1.y, b), mixf(edge0.z, edge1.z, hump > 0 ? smoothstep(.25f, .9f, u) : a) + hump * std::sin(PI * std::min(1.f, u * 1.1f))}; if (hump > 0) { const float c = smoothstep(.2f, .85f, u); p.x = mixf(edge0.x, edge1.x, c); p.y = mixf(edge0.y, edge1.y, c); if (u >= 1) p.z = edge1.z; } v = {0, 0, 0}; now.lift *= 1 - 10 * H; liftV = 0; now.dip *= 1 - 10 * H; dipV = 0; jumpHeld = in.jump; s.sinceLand += H; if (set.third) { const float d = turned(std::atan2(edge1.y - edge0.y, edge1.x - edge0.x) - tilt); tilt = turned(tilt + clampf(d, -8 * H, 8 * H)); }
        if (u >= 1) { s.climb = 0; ground = true; vz = air = 0; leapt = false; from = p.z; } return; }
    // the gears: stroll, walk, jog, sprint, and one to cross the map with
    if (in.fast && !fastHeld) { dash = clock - fastAt < .35f; fastAt = clock; } if (!in.fast) dash = false; fastHeld = in.fast;
    static const float GEAR[5] = {.9f, 1.4f, 3.f, 5.8f, 12.f}; const int gear = (set.hurry ? 2 : 1) + (in.sprint || dash ? 2 : in.fast ? 1 : 0) - (in.slow && !in.fast ? 1 : 0);
    brisk = gear == 1 && amount > .9f && along > .7f && length(v) > 1 ? brisk + H : 0; float pace = GEAR[gear] + (gear == 1 ? .3f * smoothstep(3, 7, brisk) : 0); if (gear <= 1 && set.third) pace *= 1 + .018f * std::sin(clock * .53f) + .012f * std::sin(clock * 1.31f + 1); if (set.even > 0) pace = set.even;      // who walks on for some seconds walks briskly
    if (amount > .01f && !set.third) { if (along < .4f) pace = std::min(pace, 3.f); pace *= along > 0 ? mixf(.9f, 1, along) : mixf(.9f, .7f, -along); }      // sideways and backwards
    const bool roof = now.duck > .1f && [&] { Bvh::Hit h; return col.trace({p.x, p.y, p.z + .9f}, {0, 0, 1}, .9f, h); }(); const float duckTo = (in.duck || set.crouch || roof) && !s.flying ? 1.f : 0.f; now.duck += clampf(duckTo - now.duck, -H / .28f, H / .28f); pace = mixf(pace, std::min(pace, .8f), now.duck);
    pace *= rise > 0 ? 1 / (1 + 1.6f * rise) : 1 / (1 + .8f * std::max(0.f, -rise - .06f)); if (gear <= 1 && rise < 0 && ground && treads > 0) pace = mixf(pace, std::min(pace, clampf(2.65f * tread, .80f, 1.08f)), smoothstep(.12f, .25f, -rise)); if (ground && s.sinceLand < .25f && s.landSpeed > 4) pace *= .5f;
    const vec3 to = want * pace, dv = to - v; const float L = length(dv), a = ground ? 5 + 3 * L : amount > .01f ? 2.f : 0; asked += amount * pace * H; if (L > 1e-6f) v = a * H >= L ? to : v + dv * (a * H / L);
    // jump: asked for a little too early it waits for the ground, a little too late it still counts
    buffer = in.jump && !jumpHeld ? .12f : buffer - H; jumpHeld = in.jump; if (buffer > 0 && !leapt && s.jumpIn == 0 && (ground || air < .1f)) { if (now.duck > .3f) { set.crouch = false; buffer = 0; } else { buffer = 0; if (!ground || amount < .3f || !climb(want * (1 / amount), .75f)) s.jumpIn = ground ? H : BEND; else return; } }
    if (s.jumpIn > 0) { s.jumpIn += H; if (s.jumpIn > BEND) { s.jumpIn = 0; if (ground || air < .1f + BEND) { vz = LEAP; ground = false; leapt = s.jumped = true; air = 0; } } }
    // over the ground
    bool down = false; const float z0 = p.z, x0 = p.x, y0 = p.y, sp = length(v); if (ground) from = p.z;
    if (sp > 1e-4f || !ground || amount > .01f) {
        if (!step(v * H)) v = {0, 0, 0}; { vec2 q{p.x, p.y}; trafficPush(q, .32f, p.z); gPeople.push(q, .22f, p.z); if (q.x != p.x || q.y != p.y) { const vec3 o = slide(p, {q.x - p.x, q.y - p.y, 0}, now.duck > .5f); p.x = o.x; p.y = o.y; } } if (!ground && amount > .3f && sp > .1f && length(vec3{p.x - x0, p.y - y0, 0}) < .7f * sp * H && climb(want * (1 / amount), UP)) return; float g = floorAt(p, .55f, 200); if (g < -1e8f) g = w->terrain.at(p.x, p.y);
        if (ground && g < p.z - DOWN) { ground = false; vz = 0; air = 0; }
        if (ground) p.z = g; else {
            air += H; p.z += vz * H - .5f * G * H * H; vz -= G * H; if (vz > 0) { Bvh::Hit h; if (col.trace({p.x, p.y, p.z + 1}, {0, 0, 1}, .8f, h)) vz = 0; }
            if (p.z <= g) { s.landed = down = true; s.landSpeed = std::max(0.f, -vz); s.sinceLand = 0; dipV -= .5f * std::min(8.f, s.landSpeed); stepped = {p.x, p.y, g}; snowV -= std::min(sinks, .1f) * 3.5f; now.lift += p.z - g; p.z = g; vz = 0; ground = true; leapt = false; air = 0; } }
        const vec3 d{p.x - x0, p.y - y0, 0}; const float gone = length(d); unwedge(gone, amount > .1f); if (gone < sp * H * .98f && gone < .5f) v = d * (1 / H);      // what a wall took is gone
        if (ground && !down) { const float dz = p.z - z0; if (std::fabs(dz) > .006f + .5f * gone && gone < .5f) now.lift -= dz; if (std::fabs(dz) > .045f && gone < .5f) { s.step += dz; if (dz > .24f) v = v * .5f; /* a high step is climbed */ if (run < .8f && run > .12f) { tread = treads ? mixf(tread, run, .5f) : run; treads++; } else treads = 0; run = 0; } }
        if (gone < .5f) run += gone; if (run > .8f) treads = 0;
    }
    const float vn = length(v); s.sinceLand += H;
    if (ground) { if (vn > .05f) ahead(v * (1 / vn), mixf(.42f, 1.41f * clampf(tread, .25f, .40f), now.steep) * std::min(1.f, vn / .7f)); /* over three whole treads the steps leave no ripple in the height of the eyes */ else { aim = 0; rise *= 1 - 3 * H; } } else aim = 0;
    { const float w0 = ground ? 18.f : 12.f; liftV += (w0 * w0 * (aim - now.lift) - 2 * w0 * liftV) * H; now.lift += liftV * H; if (aim == 0 && std::fabs(now.lift) < 1e-4f && std::fabs(liftV) < 1e-3f) now.lift = liftV = 0; }
    { const float w0 = 13; dipV += (w0 * w0 * ((s.jumpIn > 0 ? -.06f : 0.f) - now.dip) - 1.5f * w0 * dipV) * H; now.dip = clampf(now.dip + dipV * H, -.30f, .05f); if (s.jumpIn == 0 && std::fabs(now.dip) < 1e-4f && std::fabs(dipV) < 1e-3f) now.dip = dipV = 0; }
    { const float to2 = ground && treads > 0 && vn > .2f ? smoothstep(.18f, .36f, rise) : 0; now.steep += (to2 - now.steep) * (1 - std::exp(-3 * H)); }      // going up steps the head bobs more, as in the owner's film; it comes and goes softly
    // deep snow: one stands on what is pressed together, and it gives a little under every step
    if (snowAt > 0 || now.snow != 0) { const float w0 = 11; snowV += (w0 * w0 * (snowAt - now.snow) - 2 * w0 * snowV) * H; now.snow += snowV * H; if (snowAt == 0 && std::fabs(now.snow) < 1e-4f && std::fabs(snowV) < 1e-3f) now.snow = snowV = 0; }
    // who has stood sets off with one foot under the hips and the other on its way past it: the nearer of the two such points of the stride, unseen, for the head does not move yet
    if (vn < .05f || !ground) stood = ground ? stood + H : 0, begun = 0; else { if (stood > 0) { const float a = std::fabs(std::remainder(now.phase - .30f, 1.f)), b = std::fabs(std::remainder(now.phase - .80f, 1.f)); now.phase = last.phase = a < b ? .30f : .80f; } stood = 0; }
    // No two strides are the same: two or three parts in a hundred, and the first step is a short one. The speed stays, so nothing of it is in the camera's way
    const auto uneven = [&](uint32_t n, float vn) { const float w = in.fast || in.sprint ? 0.f : smoothstep(.5f, 1.f, vn) * (1 - smoothstep(2.f, 2.6f, vn)); const float a = .045f * (hashf(int(n), 77) - .5f) + .025f * std::sin(float(n) * .37f); return w * a - (begun < .55f ? .22f * w : 0.f); };
    // the walking cycle goes with the way covered; on steps a foot comes down on every tread, running on every second one
    if (ground) { const float len = treads > 1 ? tread * float(each(vn)) : (.36f + .26f * vn) * (1 - .3f * now.duck) * (1 + uneven(s.footfalls, vn)), covered = std::min(.5f, length(vec3{p.x - x0, p.y - y0, 0})); s.stride += (2 * len - s.stride) * std::min(1.f, covered * 6);
        if (vn > .05f) { const float ease = clampf(fix, -covered * .3f, covered * .3f); fix -= ease; begun += covered; const float q = now.phase + covered / s.stride + ease; const int f = q >= 1 ? 0 : now.phase < .5f && q >= .5f ? 1 : -1; if (f >= 0) { footfall(f, v * (1 / vn), vn); snowV -= std::min(sinks, .1f) * (vn > 2 ? 2.6f : 2.f); } now.phase = q - std::floor(q); } }
    { const float to2 = ground ? smoothstep(.2f, 1.2f, vn) * (.010f + .0035f * std::min(vn, 6.f)) : 0; now.amp += clampf(to2 - now.amp, -H * .12f, H * .12f); }
    // where the hips point: with the eyes; seen from outside, where one goes, and at rest they stay as they are: the camera goes round and sees the face
    if (!set.third) { const float d = turned(in.yaw - tilt); tilt = cam < .25f || std::fabs(d) < 12 * H ? in.yaw : turned(tilt + clampf(d, -12 * H, 12 * H)); /* while the camera still comes in from behind, the body turns under it */ } else if (vn > .25f && !in.keep) { const float d = turned(std::atan2(v.y, v.x) - tilt); tilt = turned(tilt + clampf(d * 10, -7.5f, 7.5f) * H); /* comes round softly at the end, not like a turntable that stops */ }
}
// How many treads a step takes. Down low deep ones a walker goes one by one: two at a time the hips fell by 26 centimetres and it was a lunge. Where treads are so short that the feet would patter, and for whoever runs, it is every second one
int Player::each(float sp) const { return sp > 1.8f ? 2 : rise < 0 ? sp > 2.95f * tread ? 2 : 1 : tread > .34f ? sp > 2.62f * tread ? 2 : 1 : sp > 1.3f ? 2 : 1; }
bool Player::climb(vec3 dir, float least) {
    vec3 to; const float most = std::min(1.4f, from + LEDGE + .05f - now.p.z); const vec3 q = slide(now.p, dir * .2f) - now.p; const bool shut = ground && dot(q, dir) < .1f; hump = 0;      // shut: something bars the way
    if (most > .5f && edgeAhead(now.p, dir, most, to) && to.z > now.p.z + (shut ? UP : least)) climbFor = .30f + .32f * (to.z - now.p.z); else if (shut && fenceAhead(now.p, dir, to)) { hump = std::max(0.f, .55f - std::max(0.f, to.z - now.p.z)); climbFor = .85f; } else return false;
    edge0 = now.p; edge1 = to; s.over = hump > 0; s.climb = H / climbFor; ground = false; vz = 0; s.jumpIn = 0; return true;
}
void Player::footfall(int f, vec3 dir, float sp) {
    const float on = s.stride * .25f; const vec3 base{now.p.x - dir.y * (f ? -.09f : .09f), now.p.y + dir.x * (f ? -.09f : .09f), now.p.z}; Bvh::Hit h; float u = on;
    // Where there are steps the foot comes down in the middle of a tread, on a flight one or two treads from the last; the cycle is then led after it.
    {   const float was = (stepped.x - base.x) * dir.x + (stepped.y - base.y) * dir.y; float wish = treads > 1 ? was + tread * float(each(sp)) : on; const float U0 = -.25f, dU = .025f; std::vector<float> edge; float z = -1e9f; bool steps = false;
        for (int k = 0; k <= 54; k++) { const float x = U0 + k * dU; if (!col.trace({base.x + dir.x * x, base.y + dir.y * x, base.z + .9f}, {0, 0, -1}, 1.9f, h)) continue; const float g = base.z + .9f - h.t; if (z > -1e8f && std::fabs(g - z) > .07f) { edge.push_back(x - dU / 2); steps = true; } z = g; }
        if (steps) { if (treads < 2) for (float e : edge) if (e > was) { wish = std::min(wish, e + (sp > 1.8f ? .45f : .15f)); break; } edge.insert(edge.begin(), -9.f); edge.push_back(9.f); float best = 1e9f; for (size_t k = 0; k + 1 < edge.size(); k++) { const float a = edge[k], b = edge[k + 1]; if (b - a < .15f) continue; const float c = b - a < .5f ? (a + b) / 2 : clampf(wish, a + .15f, b - .15f); if (std::fabs(c - wish) < best) { best = std::fabs(c - wish); u = c; } } u = clampf(u, -.2f, 1.05f); fix = clampf(-.6f * (u - on) / s.stride, -.25f, .25f); } }
    vec3 at{base.x + dir.x * u, base.y + dir.y * u, base.z}; int mat = s.mat; if (col.trace({at.x, at.y, at.z + UP}, {0, 0, -1}, 2 * UP, h)) { at.z += UP - h.t; if (h.id < M_COUNT) mat = int(h.id); }
    vec3 d = at - stepped; float up = d.z; d.z = 0; float far = length(d); if (far > 3 || std::fabs(up) > 1) far = up = 0; bool riser = false;
    if (std::fabs(up) > .07f) { const int n = int(far / .05f) + 1; float z = stepped.z; for (int k = 1; k <= n && !riser; k++) { const float u = float(k) / n, top = std::max(stepped.z, at.z) + .25f; if (!col.trace({stepped.x + d.x * u, stepped.y + d.y * u, top}, {0, 0, -1}, 1.5f, h)) continue; const float g = top - h.t; riser = std::fabs(g - z) > .07f; z = g; } }
    const float m = far > .1f ? up / far : 0; s.fell = {f == 0, riser ? up > 0 ? Walker::STAIR_UP : Walker::STAIR_DOWN : m > .04f ? Walker::SLOPE_UP : m < -.04f ? Walker::SLOPE_DOWN : Walker::FLAT, up, far, sp, mat, at}; stepped = at; s.foot = f; s.leftFoot = !f; s.footfalls++;
}
// ---- one frame ------------------------------------------------------------------------------------------------------------------------
void Player::teleport(float x, float y, float yawDeg, float at) {
#ifdef __EMSCRIPTEN__
    walkNear(col, {x, y, 0}, 40);      // the rest while he looks about
#else
    walkNear(col, {x, y, 0}, 1e9f);
#endif
    sat.on = false; s.sit = 0;
    const float z = at > -1e8f ? at : w->groundZ(x, y), yaw = yawDeg * PI / 180; now = {}; now.p = {x, y, z}; last = now; v = {0, 0, 0}; vz = left = air = tried = brisk = buffer = liftV = dipV = aim = rise = run = 0; treads = 0; from = z; stepped = now.p; fix = stood = 0; ground = true; leapt = dash = any = tilt = yaw;
    s.feet = now.p; s.vel = {0, 0, 0}; s.heading = s.view = yaw; s.pitch = s.speed = s.slope = s.jumpIn = s.air = 0; s.ground = z; s.stand = Walker::GROUND; s.phase = s.climb = 0; s.stride = 1.6f; begun = 0; /* nothing of the last walk */ eyeAt = {x, y, z + EYE * tall};
}
void Player::shift(vec3 d) { for (vec3* p : {&now.p, &last.p, &good, &mark, &edge0, &edge1, &stepped, &sat.from, &sat.p.p, &sat.p.front, &s.feet, &s.seat, &s.fell.at, &s.hold[0], &s.hold[1], &eyeAt}) *p = *p + d; for (float* z : {&from, &stay, &s.ground}) *z += d.z; }
void Player::fly(bool on) { sat.on = false; s.sit = 0; s.flying = on; s.climb = vz = 0; v = {0, 0, 0}; now.lift = liftV = now.dip = dipV = now.amp = 0; from = now.p.z; last = now; if (!on) { ground = false; air = 1; from = -1e9f; } }
vec3 Player::eye(const Pose& q) const {      // the head sits on the neck: looking down it goes forward and down, walking it rises over the standing leg and leans to it
    const float a = q.amp * set.sway, up = -a * (1 + .35f * q.steep) * std::cos(4 * PI * (q.phase - .04f)), si = .6f * a * (1 + .35f * q.steep) * std::sin(2 * PI * (q.phase - .04f)), cp = std::cos(s.pitch), sp = std::sin(s.pitch), f = .08f * cp - .10f * sp, h = .10f * (cp - 1) + .08f * sp;
    const float cy = std::cos(s.view), sy = std::sin(s.view); return {q.p.x + cy * f - sy * si, q.p.y + sy * f + cy * si, q.p.z + q.lift + q.snow + q.dip * .7f + tall * mixf(EYE, LOW, smoothstep(0, 1, q.duck)) + up + h};
}
void Player::update(const Intent& in, float dt) {
    walkNear(col, s.feet, 12);
    waits = !s.flying && (held || (!whole && floorAt(now.p, .6f, 40) < -1e8f)); if (waits) { s.view = in.yaw; s.pitch = in.pitch; last = now; left = 0; return; }      // the ground under him is still on its way, or a car beside him whose program is still being made: he waits
    s.jumped = s.landed = false; s.foot = -1; s.step = 0; s.view = in.yaw; s.pitch = in.pitch; s.first = !set.third && cam < .5f;
    const vec3 fw{std::cos(in.yaw), std::sin(in.yaw), 0}, rt{fw.y, -fw.x, 0}; vec3 want = fw * in.ahead + rt * in.aside; const float l = length(want); if (l > 1) want = want * (1 / l);
    if (s.flying) { const vec3 d = vec3{std::cos(in.pitch) * fw.x, std::cos(in.pitch) * fw.y, std::sin(in.pitch)} * in.ahead + rt * in.aside + vec3{0, 0, in.up}; s.vel = mix(s.vel, d * (in.fast ? 60.f : 14.f), 1 - std::exp(-dt * 6)); eyeAt += s.vel * dt; now.p = eyeAt - vec3{0, 0, EYE * tall}; last = now; s.feet = now.p; s.ground = now.p.z; s.speed = s.walk = s.jog = s.sprint = 0; jumpHeld = in.jump; return; }
    snowAt = snowUnder(now.p.x, now.p.y, now.p.z); sinks = snowAt > 0 ? snowSink(now.p.x, now.p.y, now.p.z) : 0;
    left += dt; const float along = l > .01f ? dot(want, fw) / length(want) : 1; while (left > H * .999f) { left -= H; tick(in, want, along); } const float t = clampf(left / H, 0, 1);
    Pose q = now; q.p = {mixf(last.p.x, now.p.x, t), mixf(last.p.y, now.p.y, t), mixf(last.p.z, now.p.z, t)}; q.lift = mixf(last.lift, now.lift, t); q.snow = mixf(last.snow, now.snow, t); s.snow = q.snow; q.dip = mixf(last.dip, now.dip, t); q.duck = mixf(last.duck, now.duck, t); q.amp = mixf(last.amp, now.amp, t); q.steep = mixf(last.steep, now.steep, t); { const float d = now.phase - last.phase; q.phase = last.phase + (d < -.5f ? d + 1 : d) * t; q.phase -= std::floor(q.phase); }
    eyeAt = eye(q); s.eye = eyeAt.z - q.p.z - q.lift - q.snow; s.ground = q.p.z + q.lift; s.feet = q.p; if (ground) s.feet.z = now.p.z; s.phase = q.phase; s.crouch = smoothstep(0, 1, q.duck); s.vel = {v.x, v.y, ground ? 0 : vz}; s.speed = length(v); s.slope = rise; s.air = ground ? 0 : air; s.stand = ground ? Walker::GROUND : vz > 0 || s.climb > 0 ? Walker::RISING : Walker::FALLING; s.heading = set.third || cam >= .25f ? tilt : in.yaw; s.jumps += s.jumped; s.landings += s.landed;
    const float n = s.speed; s.jog = smoothstep(1.9f, 2.6f, n); s.sprint = smoothstep(3.8f, 5.4f, n); s.walk = smoothstep(.05f, .5f, n) * (1 - s.jog); s.jog *= 1 - s.sprint;
    if (ground) { Bvh::Hit h; if (col.trace({s.feet.x, s.feet.y, s.feet.z + .3f}, {0, 0, -1}, .8f, h)) { if (h.id < M_COUNT) s.mat = int(h.id); s.normal = h.n.z < 0 ? h.n * -1.f : h.n; } }
}
void Player::carry(vec3 feet, vec3 vel, bool on, float duck, float yaw, float pitch, float dt) {
    s.jumped = s.landed = false; s.foot = -1; s.step = 0; s.view = yaw; s.pitch = pitch; s.first = !set.third; (void)dt; now = Pose(); now.p = feet; now.duck = duck; last = now; left = 0; v = {vel.x, vel.y, 0}; vz = vel.z; ground = on; good = feet;
    s.feet = feet; s.ground = feet.z; s.vel = vel; s.speed = 0; s.walk = s.jog = s.sprint = 0; s.crouch = duck; s.stand = on ? Walker::GROUND : vel.z > 0 ? Walker::RISING : Walker::FALLING; s.snow = 0; s.climb = 0; s.sit = 0; eyeAt = feet + vec3{0, 0, mixf(EYE, LOW, duck)}; s.eye = eyeAt.z - feet.z; s.heading = s.ride.face;
}
// ---- the camera -----------------------------------------------------------------------------------------------------------------------
// How far one sees along a ray. What nobody sees (fences for the walker under a handrail, curtains along a railing) hides nothing, unless it reaches well over one's head and there is a roof on one side of it:
// the panes of the shops, the shells of houses and the walls of the chapel stand only so among what one bumps into, and the camera went through them.
bool Player::housed(vec3 p, vec3 e, const Bvh::Hit& h) const { if (h.top < foot + 2.f) return false; for (float q : {.5f, -.5f}) { Bvh::Hit r; if (col.trace(p + e * q, {0, 0, 1}, 200, r)) return true; } return false; }
float Player::sight(vec3 a, vec3 e, float far) const { float t = 0; for (int n = 0; n < 8 && t < far; n++) { Bvh::Hit h; if (!col.trace(a + e * t, e, far - t, h)) return far; t += h.t; if (h.id != 255 || housed(a + e * t, e, h)) return t; t += .01f; } return std::min(t, far); }
// The same for a camera: three rays r apart, of which the middle one counts, so that a lamp post or a thin trunk passes through the picture and does not draw the camera in.
float Player::clear(vec3 a, vec3 d, float far, float r) const { if (far < 1e-4f) return far; const vec3 x = normalize(vec3{-d.y, d.x, 0} + vec3{1e-6f, 0, 0}) * r; float s[3]; for (int k = 0; k < 3; k++) { const vec3 to = d * far + x * float(k - 1); const float l = length(to); s[k] = shut::before(a, to * (1 / l), sight(a, to * (1 / l), l)); } return std::min(far, std::max(std::min(s[0], s[1]), std::min(std::max(s[0], s[1]), s[2]))); }
// would the near edge of the picture cut into something?
bool Player::cuts(const Camera& c) const { if (shut::in(c.p)) return true; const vec3 f = c.dir(), r{std::sin(c.yaw), -std::cos(c.yaw), 0}, u = cross(r, f); const float ty = std::tan(c.fov * PI / 360) * .16f, tx = ty * 1.8f; for (int q = 0; q < 4; q++) { const vec3 e = f * .16f + r * (q & 1 ? tx : -tx) + u * (q & 2 ? ty : -ty); const float l = length(e); if (shut::before(c.p, e * (1 / l), sight(c.p, e * (1 / l), l), true) < l) return true; } return false; }
void Player::look(Camera& c, float dt) {
    foot = s.onGround() ? s.feet.z : std::min(foot, s.feet.z);
    c.p = eyeAt; const float wish = set.third && !s.flying ? set.far : 0; if (wish == 0 && cam < .25f) { cam = 0; s.camera = 0; return; }
    // a jump is seen from where one stands: the camera hardly rises with it, and follows a fall sooner
    if (cam == 0 || std::fabs(s.ground - stay) > 1.5f) stay = s.ground; stay = mixf(stay, s.ground, 1 - std::exp(-dt * (s.climb > 0 ? 7.f : ground ? 14.f : s.ground > stay ? 1.2f : 9.f))); stay = clampf(stay, s.ground - .5f, s.ground + .3f);
    const vec3 d = c.dir() * -1.f, rt{std::sin(c.yaw), -std::cos(c.yaw), 0}, head{s.feet.x, s.feet.y, stay + tall * mixf(EYE, LOW, s.crouch) - .05f}; const float in = std::min(1.f, cam), R = .2f;
    shut::round(*w, s.feet, head); const float side = std::max(0.f, shut::before(head, rt, sight(head, rt, .36f + R)) - R); float so = side;
    // nobody walks through a leaf that is still shut, nor through the jamb he brushes: only as far ahead as there is room
    const float fast = std::hypot(s.vel.x, s.vel.y); const vec3 go = fast > .1f ? vec3{s.vel.x, s.vel.y, 0} * (1 / fast) : vec3{1, 0, 0}; const float room = wish > 0 && fast > .1f ? std::max(0.f, sight(head, go, fast * .28f + .3f) - .3f) / fast : 0;
    if (room > 0 && so > .1f) so = std::min(so, std::max(0.f, sight(head + go * (fast * std::min(.28f, room)), rt, .36f + R) - R));
    // beside a jamb the wall soon stands behind the shoulder while the way behind the head is free: the camera moves over in time
    if (wish > 0 && so > .1f) { float best = 0, at = so; for (float k : {1.f, .4f, 0.f}) { const vec3 p = head + rt * (so * k); const float f = std::min(clear(p, d, wish, .22f), clear(p + go * (fast * std::min(.28f, room)), d, wish, .22f)); if (f > best + .4f) best = f, at = so * k; if (best > wish - .4f) break; } if (at < so) aside = 0; else aside += dt; so = at < so ? at : aside < .3f ? std::min(so, shoulder) : so; }
    shoulder = mixf(shoulder, so, 1 - std::exp(-dt * (so < shoulder ? 12.f : 4.f))); shoulder = std::min(shoulder, side); const vec3 pivot = head + rt * (shoulder * in) + vec3{0, 0, .04f * in};
    const float hard = std::max(0.f, clear(pivot, d, wish + R, .22f) - R), soft = std::max(0.f, clear(pivot, d, wish + .4f, .55f) - .4f);
    // where the camera will be in a quarter of a second: it starts to come in before the wall is there
    if (dt > 0) { const float q = 1 - std::exp(-dt * 12); yawV = mixf(yawV, clampf(turned(c.yaw - yawWas) / dt, -4, 4), q); pitchV = mixf(pitchV, clampf((c.pitch - pitchWas) / dt, -3, 3), q); } yawWas = c.yaw; pitchWas = c.pitch; float soon = wish;
    const vec3 then = head + rt * (std::min(shoulder, so) * in) + vec3{0, 0, .04f * in}; const float way = room > 0 ? std::min(room, std::max(0.f, sight(then, go, fast * .28f + .3f) - .3f) / fast) : 0;      // and from over the shoulder it is another way than from the head: the jamb can stand in it
    if (wish > 0) for (float a : {.13f, .28f}) { Camera n = c; n.yaw += yawV * a; n.pitch = clampf(c.pitch + pitchV * a, -1.5f, 1.5f); soon = std::min(soon, std::max(0.f, clear(then + vec3{s.vel.x, s.vel.y, 0} * std::min(a, way), n.dir() * -1.f, wish + R, .3f) - R)); }
    const float to = std::min({wish, std::max(soft, std::min(hard, .8f)), std::max(soon, .5f)});
    // nearer at once; out again only when the way has been free for a while, and not in a leap: in a doorway leaf, jamb and wall take turns
    const float was = cam; if (cam == 0) ajar = 1; if (to < cam - .02f) ajar = 0; else ajar += dt; if (to < cam) cam = mixf(cam, to, 1 - std::exp(-dt * (to < wish ? 12.f : 7.f /* nothing is in the way: the wheel or the key wanted it nearer */))); else if (ajar > .3f || was == 0) cam += std::min((to - cam) * (1 - std::exp(-dt * 3)), dt * 3.5f);
    if (wish > 0) cam = std::min(cam, hard);
    for (int k = 0; k < 14; k++) { c.p = mix(eyeAt, pivot + d * cam, smoothstep(0, .5f, cam)); if (wish == 0 || !cuts(c)) break; ajar = 0; cam = k == 13 ? 0 : cam > was ? was /* here it stood well */ : cam * .88f; } if (cam == 0) c.p = eyeAt; s.camera = cam == 0 ? 0 : length(c.p - head);
}
void Player::zoom(float n) { if (set.fixed) return;
    if (!set.third) { pull = n < 0 ? pull - n : 0; if (pull < .5f) return; pull = 0; set.third = true; set.far = 1.3f; return; } if (n < 0) pull = 0;
    set.far = std::min(set.far * std::pow(.86f, n), 7.f); if (set.far < 1.1f) { set.third = false; set.far = back; pull = 0; } else if (set.far > 1.8f) back = set.far;
}
void Player::nearer() { if (set.fixed) return; if (!set.third) { set.third = true; set.far = back > 2.4f ? back : 3.2f; } else if (set.far > 2.4f) set.far = 1.7f; else behind(false); pull = 0; }
void Player::behind(bool on) { if (on && !set.third) set.far = back; set.third = on; pull = 0; }
// Every place that can be walked to from (x, y): "x y level" of the cells of a grid of 60 cm, one a line, into a text file. Climbing and jumping do not count.
int reachMap(Player& me, float x, float y, vec2 lo, vec2 hi, const char* file) {
    const float S = .6f; struct C { int x, y; float z; }; std::unordered_map<uint64_t, char> seen; std::vector<C> q; auto key = [](int a, int b, float z) { return uint64_t(uint32_t(a + 4096)) << 32 | uint64_t(uint32_t(b + 4096)) << 8 | uint64_t(uint8_t(int(z / 1.6f))); };
    q.push_back({int(std::round(x / S)), int(std::round(y / S)), me.floorAt({x, y, me.w->groundZ(x, y) + .3f}, .55f, 60)}); seen[key(q[0].x, q[0].y, q[0].z)] = 1;
    for (size_t k = 0; k < q.size(); k++) for (int d = 0; d < 4; d++) { const C c = q[k]; const int nx = c.x + (d == 0) - (d == 1), ny = c.y + (d == 2) - (d == 3); const float X = nx * S, Y = ny * S; if (X < lo.x || X > hi.x || Y < lo.y || Y > hi.y) continue; vec3 p{c.x * S, c.y * S, c.z}; const vec3 v = vec3{X - p.x, Y - p.y, 0} * .25f; bool ok = true;
        for (int i = 0; i < 6 && ok; i++) { const vec3 to{X, Y, p.z}, left = to - p; vec3 r = me.slide(p, length(left) < length(v) ? left : v); const float g = me.floorAt(r, .55f, 60); if (g > p.z + .55f || g < p.z - LEDGE || (me.shellAt({r.x, r.y, g}) && !me.shellAt(p))) ok = false; r.z = g; p = r; }
        if (!ok || std::fabs(p.x - X) > .25f || std::fabs(p.y - Y) > .25f) continue; const uint64_t id = key(nx, ny, p.z); if (seen.count(id)) continue; seen[id] = 1; q.push_back({nx, ny, p.z}); }
    FILE* f = fopen(file, "w"); if (!f) return 1; for (auto& c : q) fprintf(f, "%.1f %.1f %.2f\n", c.x * S, c.y * S, c.z); fclose(f); printf("%zu places of %.0f cm can be walked to\n", q.size(), S * 100); return 0;
}
