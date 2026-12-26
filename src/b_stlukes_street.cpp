// The street side of St Luke's Hospital (Mount Sinai Morningside): the entrance on Amsterdam Avenue with its canopy, the planted strip behind a slotted concrete wall, the two pylons at the corners of
// 113th and 114th Street, the arms for banners and the emergency entrance in the bay on 113th Street. Places, heights and colours measured in the drone film (drone2, 238 and 240 s); the wall and the
// make of the pylon also after a photograph of the corner on Commons ("St John the Divine NYC - north"). The entrance on 113th Street stands where the hospital's address puts it; its look is a guess.
#include "frontkit.h"
#include "lettering.h"
using namespace fk;
void p4SinaiPlates(World& w);      // area_p4streets.cpp
namespace {
const Tint CONC{168, 163, 153}, CRIMSON{98, 14, 34}, WHITE{226, 226, 224}, ALU{150, 153, 156}, GRN{120, 119, 116};
Tint scaled(Tint t, float k) { return {uint8_t(t.r * k), uint8_t(t.g * k), uint8_t(t.b * k)}; }
const float WX = 147.72f;      // the wall along the avenue
void parts(World& w) {
    solid(w, "sl_parapet", 2, 45, 0, [](MeshBuilder& b, int l) {      // two metres of it: coping, foot, slots between
        b.tint = CONC; b.box({-1, -.15f, .70f}, {1, .15f, .88f}, M_CONCRETE, 3); if (l) { b.tint = scaled(CONC, .62f); b.box({-1, -.09f, -.5f}, {1, .09f, .70f}, M_CONCRETE, 3 | 16 | 32); return; }
        b.box({-1, -.12f, -.5f}, {1, .12f, .16f}, M_CONCRETE, 3 | 16); for (int k = 0; k < 7; k++) { const float x = -1 + 2 * (k + .5f) / 7; b.box({x - .075f, -.10f, .16f}, {x + .075f, .10f, .70f}, M_CONCRETE, 48); } });
    solid(w, "sl_arm", 2, 60, 0, [](MeshBuilder& b, int l) { b.tint = {52, 50, 50}; b.cyl({0, .02f, 0}, {0, -3.9f, .04f}, .045f, .035f, l ? 4 : 8, M_IRON); if (!l) { b.box({-.12f, -.03f, -.16f}, {.12f, .02f, .16f}, M_IRON, 8); b.cyl({0, -3.9f, .04f}, {0, -3.96f, .04f}, .055f, .055f, 8, M_IRON); } }, true, 4);
    solid(w, "sl_downlight", 2, 40, 0, [](MeshBuilder& b, int l) { b.tint = {58, 56, 54}; b.lathe({{.02f, .14f}, {.13f, .10f}, {.17f, 0}, {.15f, -.03f}}, l ? 6 : 14, {0, -.20f, 0}, M_IRON); if (!l) { b.box({-.03f, -.20f, .04f}, {.03f, .02f, .10f}, M_IRON, 8); b.tint = {214, 210, 196}; b.lathe({{.14f, -.02f}, {.08f, -.08f}, {0, -.10f}}, 14, {0, -.20f, 0}, M_FROST); } });
}
// a run of the slotted wall with the solid it is
void parapet(World& w, vec2 a, vec2 c) {
    const float L = length(c - a); const int n = std::max(1, int(L / 2 + .5f)); const vec2 d = (c - a) * (1 / L); const float yaw = std::atan2(d.y, d.x);
    for (int k = 0; k < n; k++) { const vec2 q = a + d * (L * (k + .5f) / n); w.put("sl_parapet", {q.x, q.y, w.groundZ(q.x, q.y)}, yaw, 0, 0, {}, 1, .5f); }
    const vec3 p{a.x, a.y, w.groundZ(a.x, a.y)}, q{c.x, c.y, w.groundZ(c.x, c.y)}, h{0, 0, .9f}; for (vec3 v : {p, q, q + h, p, q + h, p + h}) w.colTri.push_back(v);
}
// the ground behind it: dark mulch in slices that follow the pavement, low shrubs in two broken rows
void bed(World& w, float x0, float y0, float x1, float y1, uint64_t seed) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); const bool lie = x1 - x0 > y1 - y0; const float L = lie ? x1 - x0 : y1 - y0; const int n = std::max(1, int(L / 1.6f)); auto P = [&](float x, float y) { return vec3{x, y, w.groundZ(x, y) + .05f}; }; b.tint = {150, 138, 126};
    for (int k = 0; k < n; k++) { const float s = L * k / n, t = L * (k + 1) / n; if (lie) b.quad(P(x0 + s, y0), P(x0 + t, y0), P(x0 + t, y1), P(x0 + s, y1), M_MULCH); else b.quad(P(x0, y0 + s), P(x1, y0 + s), P(x1, y0 + t), P(x0, y0 + t), M_MULCH); } b.tint = {};
    Rng g(seed); for (float s = .8f; s < L - .6f; s += g.range(1.1f, 2.0f)) { const float o = g.range(.35f, .65f), x = lie ? x0 + s : mixf(x0, x1, o), y = lie ? mixf(y0, y1, o) : y0 + s; const int c = g.i(5); plant(w, c < 4 ? "yew" : "azalea", x, y, g.range(.5f, .78f), g.range(.7f, 1.15f)); }
}
// letters on a face that looks towards n (level), running up the face; at: the start of the line
void upright(MeshBuilder& b, vec3 at, vec2 n, const char* s, float cap, Tint ink) { Type t; t.face = T_HELV; t.cap = cap; t.ink = ink; t.align = -1; t.m = M_PAINT; type(b, {at, {0, 0, 1}, {n.y, -n.x, 0}, {n.x, n.y, 0}}, s, t); }
void level(MeshBuilder& b, vec3 at, vec2 n, const char* s, float cap, Tint ink, int face = T_HELV) { Type t; t.face = face; t.cap = cap; t.ink = ink; t.m = M_PAINT; type(b, {at, {-n.y, n.x, 0}, {0, 0, 1}, {n.x, n.y, 0}}, s, t); }
void pylons(World& w) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0});
    // 113th Street: crimson, EMERGENCY up its sides, an arrow over the word
    { const vec2 c{149.35f, -340.35f}; const float g = w.groundZ(c.x, c.y), h = .55f, top = 44.0f; b.tint = GRN; b.box({c.x - .7f, c.y - .7f, g - .3f}, {c.x + .7f, c.y + .7f, g + .28f}, M_CONCRETE, 16); b.tint = CRIMSON; b.box({c.x - h, c.y - h, g + .28f}, {c.x + h, c.y + h, top}, M_PAINT, 16); b.tint = scaled(CRIMSON, .7f); for (float z : {g + 1.3f, top - .02f}) b.box({c.x - h - .012f, c.y - h - .012f, z}, {c.x + h + .012f, c.y + h + .012f, z + .03f}, M_PAINT, 0); b.tint = {};
      for (vec2 n : {vec2{-1, 0}, vec2{0, 1}, vec2{1, 0}, vec2{0, -1}}) { const vec2 r{-n.y, n.x}, f = c + n * (h + .014f); const bool es = n.x == 0; auto P = [&](float a, float z) { return vec3{f.x + r.x * a, f.y + r.y * a, z}; }; const float s0 = g + 1.55f; const vec2 at = f + r * .17f; upright(b, {at.x, at.y, s0}, n, es ? "EMERGENCIA" : "EMERGENCY", .34f, WHITE);
          b.tint = WHITE; const float z = top - .72f; b.quad(P(-.05f, z), P(.05f, z), P(.05f, z + .28f), P(-.05f, z + .28f), M_PAINT); b.tri(P(-.2f, z + .24f), P(.2f, z + .24f), P(0, z + .5f), M_PAINT); b.tint = {}; } }
    // 114th Street: navy below, slate blue above, a white slant between
    { const vec2 c{149.25f, -280.95f}; const float g = w.groundZ(c.x, c.y), h = .6f, top = 43.3f, m = g + 2.35f; b.tint = GRN; b.box({c.x - .72f, c.y - .72f, g - .3f}, {c.x + .72f, c.y + .72f, g + .25f}, M_CONCRETE, 16); b.tint = {24, 28, 74}; b.box({c.x - h, c.y - h, g + .25f}, {c.x + h, c.y + h, m}, M_PAINT, 16 | 32); b.tint = {90, 94, 116}; b.box({c.x - h, c.y - h, m}, {c.x + h, c.y + h, top}, M_PAINT, 16); b.tint = {};
      for (vec2 n : {vec2{-1, 0}, vec2{0, 1}, vec2{1, 0}, vec2{0, -1}}) { const vec2 r{-n.y, n.x}, f = c + n * (h + .012f); auto P = [&](float a, float z) { return vec3{f.x + r.x * a, f.y + r.y * a, z}; }; b.tint = {24, 28, 74}; b.tri(P(-h, m), P(h, m), P(h, m + 1.0f), M_PAINT); b.tint = WHITE; b.quad(P(-h, m), P(-h, m - .05f), P(h, m + .95f), P(h, m + 1.02f), M_PAINT); b.tint = {}; const vec2 e = f + n * .003f; auto T = [&](float z, const char* s, float cap) { level(b, {e.x, e.y, z}, n, s, cap, WHITE); };
          T(top - .55f, "Mount", .19f); T(top - .85f, "Sinai", .19f); T(top - 1.12f, "Morningside", .105f); T(m - .55f, "Main Entrance", .088f); T(m - .75f, "Emergency", .088f); T(m - .95f, "Parking", .088f); } }
}
// doors of glass and aluminium before a wall: n leaves between two fixed lights, transom above
void storefront(Front& F, float x0, float x1, float z, float h, int leaves, int side = 1, Tint ALU = ::ALU, const char* pane = "win_fixed") {
    const float dh = 2.25f; F.box(x0, x1, -.05f, .02f, z, z + h, M_DARK, {}, 8); auto bar = [&](float a, float c, float z0, float z1) { F.box(a, c, -.13f, -.05f, z0, z1, M_ALU, ALU, 8); }; bar(x0, x1, z + h - .07f, z + h); bar(x0, x1, z + dh, z + dh + .08f); bar(x0, x0 + .07f, z, z + h); bar(x1 - .07f, x1, z, z + h);
    const float s = (x1 - x0) / (leaves + 2 * side); for (int k = 1; k < leaves + 2 * side; k++) bar(x0 + s * k - .035f, x0 + s * k + .035f, z, z + h); for (int k = 0; k < leaves + 2 * side; k++) { F.win(pane, {x0 + s * (k + .5f), s / 2 - .05f, z + .06f, z + dh}, -.09f, ALU); F.win(pane, {x0 + s * (k + .5f), s / 2 - .05f, z + dh + .08f, z + h - .07f}, -.09f, ALU); if (k >= side && k < side + leaves) { bar(x0 + s * k + .035f, x0 + s * (k + 1) - .035f, z, z + .16f); const float hx = (k - side) % 2 == 0 ? x0 + s * (k + 1) - .16f : x0 + s * k + .12f; F.box(hx, hx + .04f, -.20f, -.15f, z + .85f, z + 1.35f, M_ALU, ALU, 0); } }
}
void avenue(World& w) { ::p4SinaiPlates(w);
    // canopy: a thin flat roof the whole width of the tower with a dark metal edge, two rows of small lamps in its dark underside that burn by day too (Commons, Mount_Sinai_Morningside_(52009652259), April 2022),
    // three round skylights in it (drone film). Neither shows letters on the edge.
    MeshBuilder& b = w.st; const float cx0 = 144.95f, cx1 = 148.f, cy0 = -318.1f, cy1 = -303.6f; boxW(w, {cx0 + .06f, cy0 + .06f, 41.24f}, {cx1, cy1 - .06f, 41.27f}, M_CITYROOF, {176, 173, 168}, 0);
    { const Tint ED{112, 108, 102}, UN{70, 68, 66}; boxW(w, {cx0, cy0, 41.06f}, {cx0 + .06f, cy1, 41.33f}, M_PAINT, ED, 0); for (float y : {cy0, cy1 - .06f}) boxW(w, {cx0 + .06f, y, 41.06f}, {cx1, y + .06f, 41.33f}, M_PAINT, ED, 0);      // the edge, a drip under it, the seams of the sheet
      boxW(w, {cx0 - .015f, cy0 - .015f, 41.31f}, {cx0 + .08f, cy1 + .015f, 41.345f}, M_PAINT, scaled(ED, .86f), 0); boxW(w, {cx0 + .05f, cy0 + .05f, 41.00f}, {cx1, cy1 - .05f, 41.06f}, M_PAINT, UN, 0); for (int q = 1; q < 6; q++) { const float y = mixf(cy0, cy1, q / 6.f); boxW(w, {cx0 - .003f, y - .004f, 41.065f}, {cx0, y + .004f, 41.305f}, M_PAINT, scaled(ED, .55f), 0); boxW(w, {cx0 + .06f, y - .006f, 40.994f}, {cx1, y + .006f, 41.f}, M_PAINT, scaled(UN, .6f), 0); }
      b.frame({0, 0, 0}); for (int r = 0; r < 2; r++) for (int q = 0; q < 10; q++) { const float x = r ? 147.05f : 145.65f, y = mixf(cy0 + .8f, cy1 - .8f, q / 9.f); b.tint = {168, 166, 160}; b.lathe({{.115f, 41.0f}, {.115f, 40.985f}, {.085f, 40.985f}, {.080f, 41.0f}}, 14, {x, y, 0}, M_ALU); b.tint = {255, 236, 206}; b.lathe({{.082f, 40.993f}, {0, 40.989f}}, 12, {x, y, 0}, M_LAMPGLOW); if (q % 3 == 1) w.lights.push_back({{x, y, 40.45f}, 6, {1.f, .86f, .68f}, 420, 0, 2}); } }
    b.frame({0, 0, 0}); for (float y : {-315.9f, -311.f, -306.1f}) { b.tint = {112, 101, 98}; b.lathe({{.68f, 0}, {.68f, .10f}, {.62f, .12f}, {.45f, .24f}, {.22f, .30f}, {0, .32f}}, 18, {146.95f, y, 41.25f}, M_PLASTIC); }
    // under it a wall of glass in narrow bays between dark frames, set back behind jambs of stone; four of the bays are the doors
    { Front F(w, {148.f, -303.2f}, {148.f, -318.1f}, 41); const float z = std::max(F.ground(5.2f, -.5f), F.ground(9.8f, -.5f)) + .02f, h = 40.98f - z - .30f, x0 = 2.05f, x1 = 12.85f; storefront(F, x0, x1, z, h, 4, 3, {66, 64, 62}, w.proto("butler_dark") >= 0 ? "butler_dark" : "win_fixed" /* dark glass: every pane had a sitting room of its own behind it */);
      for (float e : {x0 - .34f, x1}) F.box(e, e + .34f, -.42f, .02f, z - .3f, z + h + .30f, M_LIMESTONE, {182, 176, 164}, 8); F.box(x0, x1, -.42f, .02f, z + h, z + h + .30f, M_LIMESTONE, {168, 162, 151}, 8); F.box(x0, x1, -.42f, -.05f, z - .3f, z + .005f, M_GRANITE_PALE, {150, 148, 144}, 8); F.put("p4_sinai0", x0 - .95f, 0, z + 1.55f); F.put("p4_sinai1", x1 + .95f, 0, z + 1.55f); }
    parapet(w, {WX, -303.1f}, {WX, -279.7f}); parapet(w, {WX, -279.7f}, {157.2f, -279.7f}); parapet(w, {WX, -341.55f}, {WX, -318.2f}); parapet(w, {157.0f, -341.55f}, {WX, -341.55f});
    bed(w, WX + .15f, -303.f, 150.3f, -283.2f, 11); bed(w, 150.5f, -282.3f, 157.f, -279.9f, 12); bed(w, WX + .15f, -338.9f, 150.3f, -318.3f, 13); bed(w, 150.5f, -341.4f, 157.f, -338.8f, 14);
    pylons(w); for (float y : {-283.05f, -302.6f, -318.8f, -337.15f}) for (float z : {45.6f, 48.9f}) w.put("sl_arm", {150.35f, y, z}, -PI / 2); for (float y : {-286.1f, -290.4f, -294.7f, -299.4f, -322.f, -326.4f, -330.8f, -335.2f}) w.put("sl_downlight", {150.35f, y, 41.45f}, -PI / 2);
}
// the emergency entrance in the bay on 113th Street: canopy with red fascia, sliding doors, one ambulance at the kerb
void emergency(World& w) {
    MeshBuilder& b = w.st; const float X0 = 177.9f, X1 = 190.2f, Y = -335.9f; Front F(w, {X0, Y}, {X1, Y}, 45); const float g = std::max(F.ground(3, -.6f), F.ground(9, -.6f)) + .02f, zc = std::min(41.2f, g + 3.35f);
    boxW(w, {X0 + .15f, -341.2f, zc}, {X1 - .15f, Y, zc + .62f}, M_PAINT, {202, 202, 198}, 8); boxW(w, {X0 + .1f, -341.26f, zc + .03f}, {X1 - .1f, -341.2f, zc + .59f}, M_PAINT, {168, 18, 26}, 8); level(b, {(X0 + X1) / 2, -341.275f, zc + .17f}, {0, -1}, "EMERGENCY", .30f, WHITE); level(b, {X0 + 2.f, -341.275f, zc + .22f}, {0, -1}, "WALK-IN", .17f, WHITE); level(b, {X1 - 2.1f, -341.275f, zc + .22f}, {0, -1}, "AMBULANCE", .17f, WHITE);
    for (float x : {X0 + .5f, X1 - .5f}) { b.tint = ALU; b.cyl({x, -340.7f, w.groundZ(x, -340.7f)}, {x, -340.7f, zc}, .09f, .09f, 12, M_ALU); } b.tint = {}; for (float x : {180.8f, 184.05f, 187.3f}) for (float y : {-339.6f, -337.4f}) { boxW(w, {x - .6f, y - .15f, zc - .03f}, {x + .6f, y + .15f, zc}, M_FROST, {236, 236, 226}, 32); w.lights.push_back({{x, y, zc - .3f}, 5.f, {1.f, .97f, .9f}, 150, 0.f}); }
    storefront(F, .9f, 5.3f, g, 2.9f, 2); storefront(F, 7.0f, 11.4f, g, 2.9f, 2); for (int k = 0; k < 4; k++) { const float x = 6.15f + (k - 1.5f) * 3.6f, y = -341.6f; const vec3 p = F.at(x, 0, 0); const float z = w.groundZ(p.x, y); b.tint = {206, 170, 30}; b.cyl({p.x, y, z}, {p.x, y, z + .95f}, .08f, .08f, 10, M_PAINT); } b.tint = {};
    // the ambulance: the box truck of the streets with a white body over its own, bands, lamps, lettering
    const vec2 p{184.6f, -347.55f}; if (w.proto("truck_box") < 0) return; const float a = 2.2f, zf = w.streetZ(p.x - a, p.y), zb = w.streetZ(p.x + a, p.y), zl = w.streetZ(p.x, p.y - .72f), zr = w.streetZ(p.x, p.y + .72f), sy = clampf((zb - zf) / (2 * a), -.14f, .14f), sx = clampf((zl - zr) / 1.44f, -.08f, .08f), z0 = (zf + zb) / 2, k = .9f;
    w.put("truck_box", {p.x, p.y, z0}, PI + PI / 2, sx, sy, {226, 227, 227}, k, .5f, 0); const size_t v0 = b.v.size(); b.frame({p.x, p.y, z0}, PI + PI / 2); const float W = 1.165f * k, y0 = -.50f * k, y1 = 3.66f * k, zu = .84f * k, zt = 3.22f * k; auto box = [&](vec3 l, vec3 h, Tint t, Mat m = M_PAINT, int skip = 0) { b.tint = t; b.box(l, h, m, skip); };
    box({-W, y0, zu}, {W, y1, zt}, {224, 226, 227}); for (int s = -1; s < 2; s += 2) { const float x = s * (W + .006f); auto side = [&](float a, float c, float e, float f, Tint t, Mat m = M_PAINT) { box({std::min(x, x - s * .02f), a, e}, {std::max(x, x - s * .02f), c, f}, t, m, 0); }; side(y0, y1, 1.30f, 1.52f, {26, 34, 104}); side(y0, y1, 1.545f, 1.60f, {186, 22, 110}); side(y0 + .75f, y0 + .77f, zu, zt - .3f, {120, 122, 124}); side(y0 + 1.5f, y0 + 1.52f, zu, zt - .3f, {120, 122, 124}); side(y0 + .95f, y0 + 1.35f, 1.95f, 2.45f, {24, 26, 30}, M_DARK); for (float y : {y0 + .22f, (y0 + y1) / 2, y1 - .22f}) side(y - .12f, y + .12f, zt - .26f, zt - .12f, {170, 16, 18}, M_TAIL); }
    box({-.40f, y1 - .01f, 1.f}, {-.02f, y1 + .015f, 2.6f}, {214, 216, 216}); box({.02f, y1 - .01f, 1.f}, {.40f, y1 + .015f, 2.6f}, {214, 216, 216}); for (int s = -1; s < 2; s += 2) { box({s * .21f - .13f, y1 + .012f, 1.9f}, {s * .21f + .13f, y1 + .022f, 2.4f}, {24, 26, 30}, M_DARK); box({s * .85f - .14f, y1, zt - .28f}, {s * .85f + .14f, y1 + .03f, zt - .14f}, {170, 16, 18}, M_TAIL); box({s * .8f - .2f, y0 - .03f, zt - .24f}, {s * .8f + .2f, y0, zt - .12f}, {170, 16, 18}, M_TAIL); }
    { Type t; t.face = T_HELV; t.cap = .24f; t.ink = {26, 34, 104}; t.m = M_PAINT; t.fit = 2.1f; for (int s = -1; s < 2; s += 2) type(b, {{s * (W + .008f), (y0 + y1) / 2 + .35f, 1.72f}, {0, float(s), 0}, {0, 0, 1}, {float(s), 0, 0}}, "AMBULANCE", t); t.cap = .13f; t.fit = 0; type(b, {{0, y1 + .024f, 2.68f}, {-1, 0, 0}, {0, 0, 1}, {0, 1, 0}}, "AMBULANCE", t); }
    b.frame({0, 0, 0}); b.tint = {}; for (size_t v = v0; v < b.v.size(); v++) { const vec2 q{b.v[v].p.x - p.x, b.v[v].p.y - p.y}; b.v[v].p.z += sx * q.y * -1 + sy * q.x; }      // lies on the slope of the street like the truck under it
}
void build(World& w) { fk::Count cn(w, "St Luke's street side"); parts(w); avenue(w); emergency(w); w.st.frame({0, 0, 0}); w.st.tint = {}; }
Own reg({}, build);
}
