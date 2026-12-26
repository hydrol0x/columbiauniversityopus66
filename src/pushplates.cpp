// Push plates that open the doors: on black posts beside the entrances of Butler, John Jay, Furnald, Hamilton and Pulitzer, on the wall at Hamilton's north door and at the Schapiro Center. Only what the films show:
// Butler tour 1766 and 1768, sept 262; John Jay sept 342 and 346, tour 1544; Furnald feb21 1780, kid 2680; Hamilton tour 1374 and 1380; its north door feb21 1252; Pulitzer tour 1904, feb21 1678.
// The plate is .115 m square, of blue enamelled metal with a bare rim, the wheelchair over PUSH TO OPERATE DOOR, its middle about 1 m above the ground; on the wall by Hamilton's north door it is bare steel.
#include "pushplates.h"
#include "campus.h"
#include "signkit.h"
const PushPlate kPushPlates[] = {
    {"push_butler", "butler_north", 0, {-1.92f, -209.70f, 41.18f}, PI, 3, -1, true}, {"push_johnjay", "johnjay_west", 0, {83.79f, -232.71f, 0}, PI, 0, -1, true}, {"push_furnald", "furnald_east", 1, {-98.62f, -167.25f, 40.05f}, PI / 2, 0, -1, true},
    {"push_hamilton_w", "hamilton_west", 2, {86.95f, -139.30f, 41.13f}, 0, 1, 0, false}, {"push_hamilton_e", "hamilton_middle", 2, {92.50f, -138.95f, 41.13f}, 0, 1, 0, false}, {"push_pulitzer_e", "pulitzer_middle", 1, {-79.895f, -139.10f, 41.27f}, 0, 1, 0, true}, {"push_pulitzer_w", "pulitzer_west", 3, {-84.015f, -139.81f, 41.18f}, 0, 3, 0, false},
    {"push_hamilton_n", "hamilton_north", 4, {53.60f, -122.90f, 42.675f}, PI, 0, -1, true},
    {"push_cepsr", "cepsr_plaza", 5, {1.6465f, 161.24f, 48.355f}, -PI / 2, 0, -1, false},
    {"push_pupin_w", "pupin_porch", 5, {-65.12f, 174.244f, 47.70f}, 0, 0, -1, false}, {"push_pupin_e", "pupin_porch", 5, {-60.72f, 174.244f, 47.70f}, 0, 0, -1, false}};      // on the ends of the rails before the glass porch (kid 956)
const int kPushPlateCount = int(sizeof kPushPlates / sizeof *kPushPlates);
namespace {
Type txt(float cap, Tint t, int f = T_GILLB) { Type y; y.face = f; y.cap = cap; y.ink = t; y.m = M_PAINT; return y; }
// a plate on the face at y = 0, its middle at x, z; it stands .012 off, with a dark gap behind it, so that it gives when it is pressed
void plate(MeshBuilder& b, int l, float x, float z, bool steel, int seed) {
    const float h = steel ? .062f : .0575f, y = -.014f; if (l > 1) { b.tint = steel ? Tint{150, 152, 152} : Tint{38, 92, 172}; b.quad({x - h, y, z - h}, {x + h, y, z - h}, {x + h, y, z + h}, {x - h, y, z + h}, M_PAINT); b.tint = {}; return; }
    b.tint = {20, 21, 23}; b.box({x - h + .008f, -.010f, z - h + .008f}, {x + h - .008f, .002f, z + h - .008f}, M_PAINT, 8); b.tint = steel ? Tint{176, 178, 178} : Tint{168, 170, 172}; rplate(b, x - h, x + h, z - h, z + h, y, -.0105f, .004f, M_PAINT, l); b.tint = {}; if (!l) for (float s : {-1.f, 1.f}) screw(b, x + s * (h - .010f), y - .0006f, z + (steel ? h - .010f : 0), .0030f, {150, 152, 154}, 0, .0012f);
    if (!b.ink) { if (l == 1 && !steel) { b.tint = {38, 92, 172}; const float q = h - .005f; b.quad({x - q, y - .0008f, z - q}, {x + q, y - .0008f, z - q}, {x + q, y - .0008f, z + q}, {x - q, y - .0008f, z + q}, M_PAINT); b.tint = {}; } return; }
    const int w0 = gInkWear; const float g0 = gInkGloss; gInkWear = 150; gInkGloss = .35f; const Tint BL{30, 90, 176}, W{220, 226, 232}; Coat c; c.seed = seed; c.wear = 170; c.far = 26;
    if (steel) { c.k = K_STEEL; c.t = {172, 174, 174}; c.gloss = .34f; c.r = .004f; coat(b, x - h, x + h, z - h, z + h, y - .0002f, c); mark(b, ahead(x, y - .0004f, z + .010f), S_WHEELCHAIR, .060f, {30, 70, 140}, 0, .4f); Type t = txt(.0068f, {44, 60, 96}); t.cut = INCISED; type(b, ahead(x, y - .0004f, z - .038f), "PRESS TO OPEN", t); }
    else { const float q = h - .0045f; c.k = K_STEEL; c.t = {168, 170, 172}; c.gloss = .36f; c.r = .004f; coat(b, x - h, x + h, z - h, z + h, y - .0002f, c); c.k = K_ENAMEL; c.t = BL; c.gloss = .30f; c.wear = 50; c.r = .003f; coat(b, x - q, x + q, z - q, z + q, y - .0004f, c); mark(b, ahead(x, y - .0006f, z + .017f), S_WHEELCHAIR, .058f, W, 0, .35f); type(b, ahead(x, y - .0006f, z - .0225f), "PUSH", txt(.0070f, W)); type(b, ahead(x, y - .0006f, z - .0335f), "TO OPERATE", txt(.0070f, W)); type(b, ahead(x, y - .0006f, z - .0445f), "DOOR", txt(.0070f, W)); 
        c.k = K_STAIN; c.t = {60, 62, 66}; c.a = .10f; c.r = .7f; c.w = .5f; c.far = 6; coat(b, x - .8f * h, x + .5f * h, z - .8f * h, z + .4f * h, y - .0007f, c); c.a = 1; }
    { Coat e; e.k = K_GRIME; e.t = {46, 42, 36}; e.a = .55f; e.r = .003f; e.w = .15f; e.far = 8; e.seed = seed; coat(b, x - h, x + h, z - h, z + h, y - .0008f, e); } gInkWear = w0; gInkGloss = g0;
}
void reader(MeshBuilder& b, int l, float z) {      // card reader let into a post: a black box with a red light
    b.tint = {15, 16, 18}; rbox(b, {-.022f, -.013f, z - .045f}, {.022f, .002f, z + .045f}, .003f, M_PAINT, l, 8); if (l < 2) { b.tint = {250, 44, 40}; b.quad({-.014f, -.0136f, z + .022f}, {.014f, -.0136f, z + .022f}, {.014f, -.0136f, z + .032f}, {-.014f, -.0136f, z + .032f}, M_SIGN); } b.tint = {};
}
void post(MeshBuilder& b, int l, const PushPlate& p) {
    const Tint K = p.kind == 2 ? Tint{84, 91, 96} : p.kind == 0 ? Tint{34, 33, 33} : Tint{42, 45, 50}; const float h = p.kind == 1 ? .076f : p.kind == 2 ? .070f : .080f, H = p.kind == 0 ? 1.075f : p.kind == 1 ? 1.07f : p.kind == 2 ? 1.05f : 1.0f; const bool cap = p.kind == 2 || (p.kind == 1 && p.reader >= 0); b.tint = K; const int S = 16;
    if (p.kind == 0) {      // cast: a plinth, a moulding, sunk panels, a flat pyramid on a thin collar
        rbox(b, {-h - .022f, -h - .022f, -.04f}, {h + .022f, h + .022f, .135f}, .004f, M_PAINT, l, S); if (l < 2) for (int k = 0; k < 4; k++) { const float a = h + .022f, c = h, z0 = .135f, z1 = .185f; const float s[4][2] = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}}; auto V = [&](float t, float r, float z) { return vec3{s[k][0] * r - s[k][1] * t, s[k][1] * r + s[k][0] * t, z}; }; b.quad(V(-a, a, z0), V(a, a, z0), V(c, c, z1), V(-c, c, z1), M_PAINT); }
        if (l) b.box({-h, -h, l > 1 ? .1f : .185f}, {h, h, H - .03f}, M_PAINT, 48); else { const float r = .009f, e = .020f, z0 = .185f, z1 = H - .03f, a = .24f, c = H - .205f; b.box({-h + r, -h + r, z0}, {h - r, h - r, z1}, M_PAINT, 48); for (int k = 0; k < 4; k++) { const float yw = b.yaw; b.frame(b.org, yw + k * PI / 2); for (float s : {-1.f, 1.f}) b.box({s > 0 ? h - e : -h, -h, z0}, {s > 0 ? h : -h + e, -h + r + .001f, z1}, M_PAINT, 8 | 48); b.box({-h + e, -h, z0}, {h - e, -h + r, a}, M_PAINT, 3 | 8 | 16); b.box({-h + e, -h, c}, {h - e, -h + r, z1}, M_PAINT, 3 | 8 | 32); b.frame(b.org, yw); } }
        rbox(b, {-h - .008f, -h - .008f, H - .03f}, {h + .008f, h + .008f, H - .012f}, .003f, M_PAINT, l); for (int k = 0; k < 4; k++) { const float yw = b.yaw, a = h + .004f; b.frame(b.org, yw + k * PI / 2); b.tri({-a, -a, H - .012f}, {a, -a, H - .012f}, {0, 0, H + .010f}, M_PAINT); b.frame(b.org, yw); }
    } else {
        const float top = p.kind == 3 ? H - .13f : H; rbox(b, {-h, -h, -.03f}, {h, h, top - (cap ? .055f : .016f)}, .006f, M_PAINT, l, S | 32);
        const float z0 = top - (cap ? .055f : .016f), in = cap ? .034f : .016f; if (cap && l < 2) rbox(b, {-h - .007f, -h - .007f, z0 - .012f}, {h + .007f, h + .007f, z0}, .003f, M_PAINT, l); for (int k = 0; k < 4; k++) { const float yw = b.yaw, a = cap ? h + .005f : h, c = h - in; b.frame(b.org, yw + k * PI / 2); b.quad({-a, -a, z0}, {a, -a, z0}, {c, -c, top}, {-c, -c, top}, M_PAINT); b.frame(b.org, yw); } b.quad({-h + in, -h + in, top}, {h - in, -h + in, top}, {h - in, h - in, top}, {-h + in, h - in, top}, M_PAINT);
        if (p.kind == 3) { rbox(b, {-.058f, -.058f, top - .01f}, {.058f, .058f, H - .035f}, .003f, M_PAINT, l, 48); rbox(b, {-.066f, -.066f, H - .035f}, {.066f, .066f, H}, .006f, M_PAINT, l); }
        if (!l) { for (float s : {-1.f, 1.f}) { b.tint = p.kind == 1 ? Tint{120, 118, 112} : K; b.box({s > 0 ? h : -h - .045f, -.03f, 0}, {s > 0 ? h + .045f : -h, .03f, .006f}, M_SASH, 16); b.cyl({s * (h + .028f), 0, .006f}, {s * (h + .028f), 0, .015f}, .009f, .009f, 6, M_ALU); } } }      // angles at the foot, bolted down
    b.tint = {}; const float zp = H - (p.kind == 3 ? .24f : cap ? .16f : .105f); const vec3 o = b.org; const float yw = b.yaw; const float r = p.kind == 0 ? .009f : 0; auto side = [&](int f, const std::function<void()>& draw) { const float a = yw + f * PI / 2; b.frame(o, a); const vec3 q = b.xf({0, -h + r - (p.kind == 0 ? .009f : 0), 0}); b.frame(q, a); draw(); b.frame(o, yw); };
    side(p.face, [&] { plate(b, l, 0, zp, false, 3 + p.kind * 7); }); if (p.reader >= 0) side(p.reader, [&] { reader(b, l, p.kind == 3 ? H - .085f : cap ? H - .15f : H - .13f); });
    if (b.ink) for (int f = 0; f < 4; f++) side(f, [&] { Coat c; c.k = K_GRIME; c.t = {92, 86, 76}; c.a = .16f; c.r = .012f; c.w = .5f; c.far = 12; c.seed = f; coat(b, -h, h, .11f, H - .05f, -.0004f, c); c.a = .36f; c.w = 0; c.r = .05f; coat(b, -h, h, 0, .34f, -.0005f - (p.kind == 0 ? .0225f : 0), c); if (f == (p.face + 1) % 4 || f == p.face) { c = {}; c.k = K_STAIN; c.t = {126, 106, 78}; c.a = .30f; c.r = .9f; c.w = .8f; c.far = 12; c.seed = f * 5; coat(b, -.6f * h, .5f * h, H - .20f, H - .05f, -.0006f, c); } });      // dust, splashes at the foot, paint thinned by hands
}
void build(World& w) {
    for (int k = 0; k < kPushPlateCount; k++) { const PushPlate& p = kPushPlates[k]; const bool wall = p.kind > 3; vec3 at = p.at; const float g = w.groundZ(at.x, at.y); if (at.z == 0) at.z = g;
        signProto(w, p.name, {7, 24, 130}, [&](MeshBuilder& b, int l) { if (!wall) { post(b, l, p); return; } const bool steel = p.kind == 4; b.tint = steel ? Tint{140, 141, 140} : Tint{24, 25, 28}; const float h = .069f; rbox(b, {-h, -.030f, -h}, {h, .004f, h}, .004f, M_PAINT, l, 8); const vec3 o = b.org; b.frame({0, -.030f, 0}); plate(b, l, 0, 0, steel, 11 + k); b.frame(o); if (b.ink) { Coat c; c.k = K_GRIME; c.t = {70, 64, 54}; c.a = .22f; c.r = .001f; c.w = 1; c.far = 10; coat(b, -h * .9f, h * .9f, -.34f, -h, -.0006f, c); } }, !wall, !wall);
        w.put(p.name, at, p.yaw); }
}
static Own reg({}, build, 1);
}
