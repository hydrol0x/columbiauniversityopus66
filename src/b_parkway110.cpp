// The three tall blocks on 110th Street between Amsterdam and Manhattan Avenue, after the drone film of 2024 (drone1 150 to 154 s, drone2 240 and 242 s) and the survey's walls:
// the apartment house of 2008 at the corner of Morningside Drive (SLCE and Kliment Halsband): towards the close and the park a wall of greenish metal and glass whose windows shift from storey to storey, towards the streets
// pale brick in a frame of light bands and piers; and the two towers of 1974-75 south of the street: dark brown brick folded into many piers, with the windows in narrow upright strips. What the film does not show (the south fronts, the ground floors) follows the parts it shows.
// Below: the foot of the cathedral close along the street, which the plan of the close drew as beds of leaves standing on edge: bare schist.
#include "frontkit.h"
void rockFace(World& w, std::array<vec3, 3> p, std::array<vec3, 3> n, std::array<float, 3> f);      // area_morningside.cpp
namespace {
using namespace fk;
struct Wall { vec2 a, c; float z0, z1; };
std::vector<Wall> takeWalls(Building& b) {      // out of the survey's shell; the roofs stay and are dressed like those of the neighbours
    std::vector<Building::Surf> keep; std::vector<Wall> r; for (auto& s : b.surf) { if (s.t != 'W' || s.p.size() < 3) { keep.push_back(s); continue; } float lo = 1e9f, hi = -1e9f; vec3 n; vec2 o{s.p[0].x, s.p[0].y}, a = o, c = o;
        for (size_t i = 0; i < s.p.size(); i++) { lo = std::min(lo, s.p[i].z); hi = std::max(hi, s.p[i].z); n += cross(s.p[i], s.p[(i + 1) % s.p.size()]); const vec2 q{s.p[i].x, s.p[i].y}; if (length(q - o) > length(c - o)) c = q; } for (auto& p : s.p) if (const vec2 q{p.x, p.y}; length(q - c) > length(a - c)) a = q;
        if (n.x * (c.y - a.y) - n.y * (c.x - a.x) < 0) std::swap(a, c); if (length(c - a) > .05f) r.push_back({a, c, lo, hi}); }
    b.surf.swap(keep); return r;
}
void coping(Front& F, float z, Tint t) { F.box(-.06f, F.len() + .06f, -.06f, .28f, z, z + .16f, M_CONCRETE, t, 0); }
// ---- 1 Morningside Drive -----------------------------------------------------------------------------------------------
void morningside(World& w) {
    Building* b = hero(w, 1087754); if (!b) return; b->hero = false; const Count count(w, "house of 2008 at 110th Street"); const auto W = takeWalls(*b); const Tint PAN{98, 118, 115}, PALE{136, 152, 149}, SASH{70, 76, 78}, BR{228, 214, 190}, ST{226, 218, 200}, BRZ{74, 68, 60}; const float TOP = 83.4f, P = 3.05f;      /* measured by r4-luke in drone2:242: heads of the rows at 82.8, 79.6, 76.5, 73.6, top of the wall 84.7 */
    for (auto q : W) { Front F(w, q.a, q.c, TOP); const float L = F.len(); if (q.z0 < 40) { float g = 1e9f; for (int k = 0; k <= 8; k++) g = std::min(g, F.ground(L * k / 8, -.15f)); if (q.z0 > g - .4f && q.z0 < g + 4) q.z0 = g - .4f; }      /* the survey's wall ends above the lawn: one looked through under it */ const vec2 d = (q.c - q.a) * (1 / L), n{d.y, -d.x}; if (q.z0 > 80) { F.wall(0, L, q.z0, q.z1, {}, M_PAINT, PAN, 0); coping(F, q.z1, PAN); continue; }      // machine house on the roof
        const bool glass = n.y > .3f || n.x > .3f, low = q.z1 < 40; std::vector<Op> o; if (L < 1.2f) { F.wall(0, L, q.z0, q.z1, {}, glass ? M_PAINT : M_BRICK_PALE, glass ? PAN : BR, 0); coping(F, q.z1, glass ? PAN : ST); continue; }
        if (low) {      // the low front on the street: shops and the lobby between piers of stone
            const int c = std::max(1, int(L / 5.2f + .5f)); const float bay = L / c, g = std::max(F.ground(L * .1f), F.ground(L * .9f)); if (L > 4) for (int k = 0; k < c; k++) o.push_back({bay * (k + .5f), bay / 2 - .55f, g + .45f, g + 3.7f}); std::vector<Op> up; if (L > 4) for (int k = 0; k < c; k++) if (g + 6.9f < q.z1 - .5f) up.push_back({bay * (k + .5f), bay / 2 - 1.2f, g + 4.9f, g + 6.9f}); auto all = o; add(all, up);
            F.wall(0, L, q.z0, q.z1, all, M_BRICK_PALE, BR, .22f); for (auto& a : o) F.win("win_shop", a, .14f, BRZ); for (auto& a : up) F.win("win_pair", a, .12f, BRZ); F.band(g + 4.1f, .34f, .07f, M_LIMESTONE, ST); coping(F, q.z1, ST); continue; }
        const int N = int((TOP - .6f - std::max(q.z0, 27.f)) / P); const float z00 = TOP - .27f - N * P; auto parapet = [&](Mat m, Tint t, Tint c) { F.box(0, L, 0, .26f, q.z1, q.z1 + 1.1f, m, t, 0); coping(F, q.z1 + 1.1f, c); };
        if (glass) {      // bays of 7.4 m: a broad window and three slim lights, which change places from one storey to the next
            const int c = std::max(1, int(L / 7.4f + .5f)); const float bay = L / c; std::vector<char> kind; for (int s = 0; s < N; s++) for (int k = 0; k < c; k++) { const float x = bay * k, z = z00 + s * P + .42f, t = z + 2.3f; const bool turn = ((s / 2) + k) & 1; const float u = bay / 7.4f, wide = (turn ? 5.45f : 1.95f) * u, slim = (turn ? 1.75f : 5.35f) * u;
                if (bay < 5) { o.push_back({x + bay / 2, std::min(1.1f, bay / 2 - .3f), z, t}); kind.push_back(0); continue; } o.push_back({x + wide, 1.32f * u, z, t}); kind.push_back(0); o.push_back({x + slim, 1.12f * u, z, t}); kind.push_back(1); }
            const float base = std::max(q.z0, z00 - .06f), g = F.ground(L * .5f); if (base > q.z0 + .05f) { std::vector<Op> f; if (base - g > 3.3f) for (int k = 0; k < c; k++) f.push_back({bay * (k + .5f), std::max(.4f, bay / 2 - .7f), base - 2.9f, base - .5f}); F.wall(0, L, q.z0, base, f, M_LIMESTONE, ST, .2f); for (auto& a : f) F.win("win_shop", a, .14f, SASH); }      // a storey of stone below the glass
            F.wall(0, L, base, q.z1, o, M_PAINT, PAN, .05f); for (size_t k = 0; k < o.size(); k++) { F.win(kind[k] ? "win_tri" : "win_pair", o[k], .05f, SASH); }
            for (int s = 0; s <= N; s++) F.box(0, L, -.035f, .02f, z00 + s * P - .06f, z00 + s * P + .10f, M_PAINT, PALE); for (int k = 0; k <= c; k++) F.box(std::max(0.f, bay * k - .05f), std::min(L, bay * k + .05f), -.09f, .02f, z00, q.z1 + 1.1f, M_PAINT, PALE); parapet(M_PAINT, PAN, PALE);
        } else {      // pale brick: tall pairs of windows between piers, a light band at every second floor
            const int c = std::max(1, int(L / 3.7f + .5f)); const float bay = L / c, hw = std::min(1.3f, bay / 2 - .36f); if (hw > .3f) for (int s = 0; s < N; s++) for (int k = 0; k < c; k++) o.push_back({bay * (k + .5f), hw, z00 + s * P + .42f, z00 + s * P + 2.72f});
            std::vector<Op> v; { const float g = std::max(F.ground(L * .1f), F.ground(L * .9f)); if (q.z0 < 34 && z00 - g > 2.6f && L > 4) { v.push_back({L / 2, .30f, g + 1.75f, g + 2.05f}); } } auto oo = o; add(oo, v); F.wall(0, L, q.z0, q.z1, oo, M_BRICK_PALE, BR, .14f); for (auto& a : v) { F.box(a.x - a.hw, a.x + a.hw, .06f, .14f, a.z0, a.z1, M_PAINT, {30, 29, 28}, 8); for (float z = a.z0 + .02f; z < a.z1 - .02f; z += .045f) F.box(a.x - a.hw, a.x + a.hw, .02f, .06f, z, z + .014f, M_PAINT, BRZ, 8); } if (!v.empty()) { const float g = F.ground(L * .5f); F.box(0, L, -.05f, .02f, q.z0, g + .95f, M_LIMESTONE, ST, 0); F.box(0, L, -.07f, .02f, g + .95f, g + 1.05f, M_LIMESTONE, ST, 0); for (float x = 1.5f; x < L - .3f; x += 1.5f) F.box(x - .004f, x + .004f, -.052f, -.048f, q.z0, g + .95f, M_LIMESTONE, {120, 116, 108}, 48); }      /* base course and one grille: a guess, the blank wall was 5 m high */ for (auto& a : o) F.win(a.hw > .7f ? "win_pair" : "win_dh", a, .10f, BRZ); for (int s = 0; s <= N; s += 2) F.box(0, L, -.06f, .02f, z00 + s * P + .02f, z00 + s * P + .34f, M_LIMESTONE, ST); if (L > 6) for (int k = 0; k <= c; k += 2) F.box(std::max(0.f, bay * k - .16f), std::min(L, bay * k + .16f), -.05f, .02f, z00, q.z1 + 1.1f, M_LIMESTONE, ST); parapet(M_BRICK_PALE, BR, ST); }
    }
}
// ---- the towers of 1974 and 1975 ----------------------------------------------------------------------------------------
void parkway(World& w, int bin, float TOP) {
    Building* b = hero(w, bin); if (!b) return; b->hero = false; const Count count(w, "tower of 1974 south of 110th Street"); const auto W = takeWalls(*b); const Mat M = M_BRICK_BUFF; const Tint BR{176, 170, 178}, DK{66, 60, 58}, SASH{60, 56, 54}, CAP{150, 140, 132}; const float P = 2.84f;
    for (auto& q : W) { Front F(w, q.a, q.c, q.z1); const float L = F.len(); const bool house = q.z0 > TOP - 1, low = q.z1 < TOP - 20; std::vector<Op> strip; const float g = std::max(F.ground(L * .1f), F.ground(L * .9f)); if (house || L < 2.7f) { F.wall(0, L, q.z0, q.z1, {}, M, BR, 0); if (q.z1 > TOP - .5f || low) coping(F, q.z1, CAP); continue; }
        const int c = std::max(1, int(L / 4.3f + .35f)); const float bay = L / c, hw = std::min(.86f, bay / 2 - .45f), z0 = std::max(q.z0, g + (low ? .9f : 3.9f)), z1 = q.z1 - (low ? .9f : 1.1f);
        if (z1 - z0 > 2.2f) for (int k = 0; k < c; k++) strip.push_back({bay * (k + .5f), hw, z0, z1}); std::vector<Op> foot; if (!low && q.z0 < g + 1 && L > 4) for (int k = 0; k < c; k++) foot.push_back({bay * (k + .5f), bay / 2 - .6f, g + .5f, g + 3.0f}); auto all = strip; add(all, foot);
        F.wall(0, L, q.z0, q.z1, all, M, BR, .16f); for (auto& a : foot) F.win("win_shop", a, .14f, SASH);
        for (auto& a : strip) { std::vector<Op> o; for (float z = a.z1 - 1.75f; z > a.z0 + .05f; z -= P) o.push_back({a.x, a.hw - .04f, z, z + 1.62f}); F.wall(a.x - a.hw, a.x + a.hw, a.z0, a.z1, o, M_PAINT, DK, .04f, .15f); for (auto& e : o) { F.win("win_pair", e, .19f, SASH); if (F.g.f() < .22f) F.put("ac_window", e.x + (F.g.f() < .5f ? -.4f : .4f), .12f, e.z0 + .02f); } }      // spandrels of dark metal: the strip reads as one slot
        if (q.z1 > TOP - .5f || low) coping(F, q.z1, CAP); }
}
// ---- the electrical substation at Amsterdam Avenue ----------------------------------------------------------------------
void substation(World& w) {      // no picture found: brown brick after the drone film, and no house's windows: blind bays between piers, louvres in the walls towards the streets
    Building* b = hero(w, 1087871); if (!b) return; b->hero = false; const Count count(w, "substation at 110th Street"); const auto W = takeWalls(*b); const Mat M = M_BRICK_BUFF; const Tint BR{206, 197, 190}, IN{178, 168, 162}, ST{206, 198, 184}, LV{92, 90, 86};
    for (auto& q : W) { Front F(w, q.a, q.c, q.z1); const float L = F.len(); const vec2 d = (q.c - q.a) * (1 / L), n{d.y, -d.x}; const bool street = n.y > .3f || n.x < -.3f; const float lo = std::max(q.z0, std::max(F.ground(L * .1f), F.ground(L * .9f))) + .9f, hi = q.z1 - 1.1f; std::vector<Op> bays; if (L > 4 && hi - lo > 2.2f) { const int c = std::max(1, int(L / 5.2f + .5f)); const float bay = L / c; for (int k = 0; k < c; k++) bays.push_back({bay * (k + .5f), bay / 2 - .55f, lo, hi}); }
        F.wall(0, L, q.z0, q.z1, bays, M, BR, .16f); for (auto& a : bays) { std::vector<Op> v; if (street) v.push_back({a.x, a.hw - .55f, a.z1 - 1.9f, a.z1 - .5f}); F.wall(a.x - a.hw, a.x + a.hw, a.z0, a.z1, v, M, IN, .10f, .15f);
            for (auto& e : v) { F.wall(e.x - e.hw, e.x + e.hw, e.z0, e.z1, {}, M_PAINT, {40, 40, 39}, 0, .25f); for (float z = e.z0 + .06f; z < e.z1 - .05f; z += .14f) F.box(e.x - e.hw, e.x + e.hw, .16f, .24f, z, z + .05f, M_PAINT, LV); } F.box(a.x - a.hw - .05f, a.x + a.hw + .05f, -.03f, .15f, a.z0 - .12f, a.z0, M_LIMESTONE, ST); }
        coping(F, q.z1, ST); }
}
// ---- the telephone exchange east of Columbus Avenue at 108th Street ------------------------------------------------------
void exchange(World& w) {      // drone1:154, drone2:242: red brown brick, storeys of 5.3 m, the windows in groups of three, pale courses over and under the top row, under the third and under the sixth
    Building* b = hero(w, 1055718); if (!b) return; b->hero = false; const Count count(w, "telephone exchange"); const auto W = takeWalls(*b); const float TOP = 78.7f; const Mat M = M_BRICK_RED; const Tint BR{206, 190, 194}, ST{222, 214, 202}, SASH{84, 82, 80}; const float P = 5.3f;
    for (auto& q : W) { Front F(w, q.a, q.c, q.z1); const float L = F.len(); const vec2 d = (q.c - q.a) * (1 / L); const bool north = -d.x > .7f; std::vector<Op> o; const float g = std::max(F.ground(L * .1f), F.ground(L * .9f)); if (L > 5.5f && q.z0 < TOP - 1 && !(north && L < 10)) { const int c = north ? 1 : std::max(1, int(L / 7.6f + .4f)); for (float z = TOP - 3.9f; z > std::max(q.z0, g) + 1; z -= P) if (z + 2.6f < q.z1 - .3f) for (int k = 0; k < c; k++) o.push_back({L * (k + .5f) / c, 1.95f, z, z + 2.5f}); }
        F.wall(0, L, q.z0, q.z1, o, M, BR, .16f); for (auto& a : o) F.win("win_tri", a, .12f, SASH); for (float z : {TOP - .95f, TOP - 4.75f, TOP - 15.35f, TOP - 31.25f}) if (z > q.z0 + .2f && z + .4f < q.z1) F.box(0, L, -.08f, .02f, z, z + .42f, M_LIMESTONE, ST); coping(F, q.z1, ST); }
}
void build(World& w) { morningside(w); substation(w); exchange(w); parkway(w, 1079467, 86.7f); parkway(w, 1079468, 61.6f); }
Own reg({}, build);
// Along the street before this house the plan of the close carried the ground on under the building, up to 33 m, and stood as a bank against its low front: there it lies as high as the pavement.
float pave(float x) { static const float Z[][2] = {{288, 28.45f}, {292, 27.96f}, {300, 27.2f}, {304, 26.6f}, {308, 26.2f}, {312, 25.85f}, {316, 25.6f}, {320, 25.35f}, {324, 25.15f}, {328, 25.0f}, {336, 24.74f}, {344, 24.42f}, {352, 24.0f}}; for (size_t k = 1; k < std::size(Z); k++) if (x < Z[k][0]) return mixf(Z[k - 1][1], Z[k][1], clampf((x - Z[k - 1][0]) / (Z[k][0] - Z[k - 1][0]), 0, 1)); return 24.f; }
bool strip(vec3 p) { return p.x > 291.95f && p.x < 337.5f && p.y < -571.4f; }
// The garden at the tip of the block, between the street and Morningside Drive (outline from the aerial, as r4-luke read it): a walk in from the pavement and a round bed in the lawn. Its plants are guessed.
void garden(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); auto at = [&](vec2 p, float h) { return vec3{p.x, p.y, w.groundZ(p.x, p.y) + h}; }; const vec2 a{362.2f, -577.9f}, c{357.4f, -568.6f}; const float L = length(c - a); const vec2 d = (c - a) * (1 / L), o{d.y, -d.x}; const int n = 8;
    for (int k = 0; k < n; k++) { const vec2 p = a + d * (L * k / n), q = a + d * (L * (k + 1) / n), e = o * 1.1f; m.tint = {214, 208, 198}; m.quad(at(p + e, .015f), at(q + e, .015f), at(q - e, .015f), at(p - e, .015f), M_SLAB); for (float s : {1.f, -1.f}) { const vec2 u = p + e * s, v = q + e * s; if (s > 0) m.quad(at(u, -.1f), at(v, -.1f), at(v, .015f), at(u, .015f), M_SLAB); else m.quad(at(v, -.1f), at(u, -.1f), at(u, .015f), at(v, .015f), M_SLAB); } }
    const vec2 b{368.8f, -565.f}; const float z = w.groundZ(b.x, b.y); m.frame({b.x, b.y, 0}); m.tint = {}; m.lathe({{2.62f, z - .3f}, {2.62f, z + .24f}, {2.60f, z + .26f}, {2.38f, z + .26f}, {2.38f, z + .1f}}, 40, {0, 0, 0}, M_GRANITE_PALE, 0, 2 * PI, false); std::vector<vec3> r; for (int k = 0; k < 24; k++) r.push_back({2.4f * std::cos(k * PI / 12), 2.4f * std::sin(k * PI / 12), z + .16f}); m.poly(r, M_MULCH); m.frame({0, 0, 0}); m.tint = {};
    for (int k = 0; k < 9; k++) { const float t = k * 2.39996f, R = 2.05f * std::sqrt((k + .3f) / 9.f); plant(w, k % 3 ? "box" : "hydrangea", b.x + R * std::cos(t), b.y + R * std::sin(t), .42f, k % 3 ? .55f : .85f, {}, z + .16f); }
}
struct Rock { std::array<vec3, 3> p; }; std::vector<Rock> rocks; std::vector<vec3> soft; std::vector<vec3> above;
}
void parkwayGround(World& w) {      // called by closeGround()
    std::vector<SurfTri> flat; for (const char* s : {"lawn", "leafbed", "concrete", "closewall"}) { auto it = w.ground.find(s); if (it == w.ground.end()) continue; auto& g = it->second; std::vector<SurfTri> keep; keep.reserve(g.size());
        for (auto t : g) { for (vec3* p : {&t.a, &t.b, &t.c}) if (p->x > 291.95f && p->x < 349 && p->y < -570.3f) p->z = std::min(p->z, pave(p->x) + .15f); const vec3 c = (t.a + t.b + t.c) * (1 / 3.f); if (!strip(c)) { keep.push_back(t); continue; } if (s[0] == 'c' && s[1] == 'l') continue; for (vec3* p : {&t.a, &t.b, &t.c}) p->z = pave(p->x); flat.push_back(t); } g.swap(keep); }
    auto& c = w.ground["concrete"]; c.insert(c.end(), flat.begin(), flat.end()); fprintf(stderr, "110th Street: %zu pieces of ground laid level with the pavement\n", flat.size());
}
extern std::vector<std::pair<vec3, vec3>> gCloseRim; void schist(World& w, std::array<vec3, 3> p, std::array<vec3, 3> n, std::array<float, 3> f, int depth = 0);      // area_p4edges.cpp
bool closeRock(const SurfTri& t, bool take) {      // asked for the beds and lawns of the close while the ground is drawn: too steep for soil?
    const vec3 c = (t.a + t.b + t.c) * (1 / 3.f); if (c.x < 196 || c.x > 372 || c.y < -590 || c.y > -470) return false; vec3 n = cross(t.b - t.a, t.c - t.a); const float l = length(n); if (l < 1e-6f) return false; const bool steep = std::fabs(n.z) < .88f * l;
    if (take) { if (steep) rocks.push_back({{t.a, t.b, t.c}}); else for (vec3 p : {t.a, t.b, t.c}) soft.push_back(p); } return steep;
}
void closeRocks(World& w) {
    if (owned(1082706)) garden(w);
    for (auto& t : w.ground["concrete"]) if (t.a.x > 330 && t.a.y > -560 && t.a.y < -455) for (vec3 p : {t.a, t.b, t.c}) soft.push_back(p);      // a path is soft ground as well: ledges of the rock beside it came up through it
    // Beside the low wall towards the Drive the bed ends level with the top of the wall. Without this its rim ran down to the pavement in front, and rock came out through the foot of the wall.
    // Along the retaining wall on Morningside Drive the last row of points of the bed lies on the wall's own line at the height of the pavement: as rock it came out through the foot of the wall. It ends behind the wall, without ledges.
    auto drive = [](vec3 p) { return p.x > 355.5f && p.y < -474 && p.y > -512; }; std::map<std::array<int, 3>, bool> foot; auto place = [](vec3 p) { return std::array<int, 3>{int(std::lround(p.x * 100)), int(std::lround(p.y * 100)), int(std::lround(p.z * 25))}; };
    for (auto& r : rocks) { const float top = std::max({r.p[0].z, r.p[1].z, r.p[2].z}); for (auto& p : r.p) if (drive(p) && top - p.z > .5f) foot[place(p)] = true; }
    // Where the ground beside the rock is not rock it stays where it was: a strip closes the step between the old rim and the new one.
    { struct Rim { vec3 a, b; int n = 0; }; std::map<std::pair<std::array<int, 3>, std::array<int, 3>>, Rim> rim;
      for (auto& r : rocks) for (int k = 0; k < 3; k++) { vec3 p = r.p[k], q = r.p[(k + 1) % 3]; auto P = place(p), Q = place(q); if (Q < P) { std::swap(P, Q); std::swap(p, q); } Rim& e = rim[{P, Q}]; e.a = p; e.b = q; e.n++; }
      for (auto& [k, e] : rim) if (e.n == 1 && !foot.count(k.first) && !foot.count(k.second)) gCloseRim.push_back({e.a, e.b});
      auto back = [&](vec3 p) { if (foot.count(place(p))) p.x -= .5f; return p; }; w.st.frame({0, 0, 0});
      for (auto& [k, e] : rim) if (e.n == 1 && (foot.count(k.first) || foot.count(k.second))) { const vec3 a = back(e.a), b = back(e.b); for (std::array<vec3, 3> t : {std::array<vec3, 3>{e.a, e.b, b}, std::array<vec3, 3>{e.a, b, a}}) { vec3 n = cross(t[1] - t[0], t[2] - t[0]); if (dot(n, n) < 1e-7f) continue; if (n.z < 0) { std::swap(t[1], t[2]); n = -n; } n = normalize(n); rockFace(w, t, {n, n, n}, {0.f, 0.f, 0.f}); } } }
    std::vector<char> flat(rocks.size() * 3, 0); for (size_t i = 0; i < flat.size(); i++) { vec3& p = rocks[i / 3].p[i % 3]; flat[i] = drive(p); if (foot.count(place(p))) p.x -= .5f; }
    std::map<std::array<int, 3>, vec3> N; std::map<std::array<int, 3>, bool> S; auto key = [](vec3 p) { return std::array<int, 3>{int(std::lround(p.x * 100)), int(std::lround(p.y * 100)), p.y < -574 && p.x < 294 ? 0 : int(std::lround(p.z * 25))}; };      /* along 110th Street the heights of one point differ by a hair from tile to tile: it is one point */ for (auto& p : soft) S[key(p)] = true;
    for (auto& r : rocks) { vec3 n = cross(r.p[1] - r.p[0], r.p[2] - r.p[0]); if (n.z < 0) { std::swap(r.p[1], r.p[2]); n = -n; } for (auto& p : r.p) N[key(p)] += n; }
    std::map<std::pair<std::array<int, 3>, std::array<int, 3>>, int> sides; auto sideKey = [&](vec3 a, vec3 b) { auto A = key(a), B = key(b); return A < B ? std::make_pair(A, B) : std::make_pair(B, A); }; for (auto& r : rocks) for (size_t k = 0; k < 3; k++) sides[sideKey(r.p[k], r.p[(k + 1) % 3])]++;
    w.st.frame({0, 0, 0}); for (size_t i = 0; i < rocks.size(); i++) { auto& r = rocks[i]; std::array<vec3, 3> n; std::array<float, 3> f; for (size_t k = 0; k < 3; k++) { n[k] = normalize(N[key(r.p[k])]); f[k] = flat[i * 3 + k] ? .05f : S.count(key(r.p[k])) ? .15f : 1.f; }
        const vec3 mid = (r.p[0] + r.p[1] + r.p[2]) * (1 / 3.f); if (mid.y > -574.f || mid.x > 292) { rockFace(w, r.p, n, f); continue; }
        // Along 110th Street a face is one triangle high, has its three corners in soft ground and came out as a smooth plate: halved, with the middle of every side that lies inside the rock standing out in full
        std::array<vec3, 3> q, m; std::array<float, 3> h; for (size_t k = 0; k < 3; k++) { const size_t e = (k + 1) % 3; q[k] = (r.p[k] + r.p[e]) * .5f; m[k] = normalize(n[k] + n[e]); h[k] = sides[sideKey(r.p[k], r.p[e])] > 1 ? 1.f : .15f; }
        for (size_t k = 0; k < 3; k++) { const size_t e = (k + 2) % 3; schist(w, {r.p[k], q[k], q[e]}, {n[k], m[k], m[e]}, {f[k], h[k], h[e]}); } schist(w, q, m, h); } w.st.tint = {}; fprintf(stderr, "close: %zu steep pieces of ground as rock\n", rocks.size()); rocks.clear(); soft.clear();
}
