// Barnard College's main gate, the fence along Broadway and the yard between them and Barnard Hall (the hall itself is in b_barnardhall.cpp).
// Everything here was measured from three frames of the reference walk solved together (seconds 2282, 2299, 2316) and checked against the city's lidar and aerial. Heights are true NAVD88:
//   yard 41.8 | portico floor 42.7 | ground floor arches to 47.7 | first floor 49.3-51.1 | second floor 52.75-55.9 | belt 57.4-58.5 | attic 58.6-61.15 | entablature 61.95, copper gutter to 64.2
// Front: 4 + 3 + 4 bays, the three in the middle behind four smooth Corinthian columns. Ends: 3 bays. Limestone piers on the four corners.
// The survey in assets/world has the ground here up to 1.7 m too low; barnardGround() lifts it to the lidar before the paving is laid.
#include <map>
#include "lettering.h"
#include "campus.h"
namespace {
const float X1 = -186.0f, X0 = -202.7f, Y0 = -22.75f, Y1 = 23.95f, YC = .60f, L = Y1 - Y0, D = X1 - X0;       // brick faces
const float ZG = 41.4f, ZW = 42.45f, ZBELT = 57.4f, ZATT = 58.5f, ZENT = 61.95f, ZROOF = 62.6f, ZP = 42.70f;
const Tint ST{226, 222, 214}, STD{208, 203, 194}, STX{146, 141, 134}, PS{236, 224, 200}, PSD{214, 202, 178}, BK{252, 208, 198}, DK{40, 44, 44}, TAN{178, 140, 98}, CU{240, 222, 216}, BLK{255, 255, 255};
const float BAY[11] = {-20.40f, -16.88f, -13.36f, -9.84f, -4.92f, 0, 4.92f, 9.84f, 13.36f, 16.88f, 20.40f}, COL[4] = {-7.38f, -2.46f, 2.46f, 7.38f};
enum { NOB = 8 };                                                       // boxes never show the side that is in the wall
// ---- parts, built at real size round the middle of their opening --------------------------
struct Part { MeshBuilder k[3]; int n = 3; };
void reg3(World& w, const char* name, Part& p, float d0, float d1, float d2, float rad, bool shadow = true, bool collide = false) {
    Proto q; q.name = name; q.nlod = p.n; q.dist[0] = d0; q.dist[1] = d1; q.dist[2] = d2; q.radius = rad; q.shadow = shadow; q.collide = collide;
    for (int l = 0; l < p.n; l++) { for (auto& v : p.k[l].v) { v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = 0; } q.lod[l].v = p.k[l].v; q.lod[l].i = p.k[l].i; } w.addProto(std::move(q));
}
const Mat LM = M_LIMESTONE;
// the glass shader picks blinds and lights from a hash of the seed; hardly a window of the hall was lit in the walk, so the seeds are searched: never lit, one in ten with a blind, the rest bare glass that mirrors the street
float dim(int k) { auto h11 = [](float p) { p = p * .1031f - std::floor(p * .1031f); p *= p + 33.33f; p *= p + p; return p - std::floor(p); }; float s = .137f + .0173f * float(k); bool blind = k * 7 % 10 == 3; for (int i = 0; i < 60000; i++, s += .01713f) { s -= std::floor(s); float b = h11((s * 911 + 1) * 2.17f), r = h11((s * 911 + 1) * 1.93f); if (r < .35f && (blind ? b < .55f : b > .62f && b < .84f)) break; } return s; }
void pane(World& w) {                                                    // sheet of glass sized by the instance, so that its seed can be chosen
    Proto q; q.name = "bn_pane"; q.nlod = 1; q.dist[0] = 1e9f; q.radius = 1.6f; q.shadow = false; MeshBuilder b; b.quad({-1, 0, -1}, {1, 0, -1}, {1, 0, 1}, {-1, 0, 1}, M_GLASS); const float U[4] = {-1, 1, 1, -1}, V[4] = {-1, -1, 1, 1}; for (int k = 0; k < 4; k++) { b.v[k].p = {0, 0, 0}; b.v[k].u = U[k]; b.v[k].v = V[k]; } q.lod[0].v = b.v; q.lod[0].i = b.i; w.addProto(std::move(q));
}
}
// ---- main gate, fence, booth ---------------------------------------------------------------
namespace {
const float FX = -164.5f, GY = .43f;                                     // fence line; middle of the gate
const Tint GS{198, 179, 173}, GSD{178, 159, 153}, JT{92, 88, 88};                        // pale pink-grey stone of the piers
void solid(World& w, float x0, float y0, float x1, float y1, float z0, float z1) {     // collision box without a drawn surface
    vec3 c[4] = {{x0, y0, z0}, {x1, y0, z0}, {x1, y1, z0}, {x0, y1, z0}}, U{0, 0, z1 - z0}; for (int k = 0; k < 4; k++) { vec3 a = c[k], b = c[(k + 1) & 3]; for (vec3 q : {a, b, b + U, a, b + U, a + U}) w.colTri.push_back(q); }
}
void fenceParts(World& w) {
    {   // .99 m of iron fence, six round pickets with collars and spear heads; z = 0 is the top of the stone kerb, y = 0 the middle
        Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; const float H = 2.71f, W = .99f; for (int k = 0; k < 6; k++) { float x = -W / 2 + W * (k + .5f) / 6; if (l == 2) { b.quad({x - .018f, 0, 0}, {x + .018f, 0, 0}, {x + .018f, 0, H + .3f}, {x - .018f, 0, H + .3f}, M_IRON); b.quad({x + .016f, 0, 0}, {x - .016f, 0, 0}, {x - .016f, 0, H + .3f}, {x + .016f, 0, H + .3f}, M_IRON); continue; }
                b.cyl({x, 0, 0}, {x, 0, H + .08f}, .0165f, .0165f, l ? 3 : 6, M_IRON, false); if (l == 0) { b.sphere({x, 0, H + .055f}, {.027f, .027f, .024f}, 7, M_IRON); b.sphere({x, 0, H - .06f}, {.025f, .025f, .022f}, 6, M_IRON); }
                b.lathe(l ? std::vector<vec2>{{.012f, H + .07f}, {.040f, H + .18f}, {0, H + .44f}} : std::vector<vec2>{{.012f, H + .07f}, {.024f, H + .11f}, {.042f, H + .175f}, {.036f, H + .25f}, {.012f, H + .37f}, {0, H + .44f}}, l ? 4 : 7, {x, 0, 0}, M_IRON); }
            for (float z : {.10f, H}) if (l < 2) b.box({-W / 2, -.022f, z - .02f}, {W / 2, .022f, z + .02f}, M_IRON, 1 | 2); else { b.quad({-W / 2, -.01f, z - .025f}, {W / 2, -.01f, z - .025f}, {W / 2, -.01f, z + .025f}, {-W / 2, -.01f, z + .025f}, M_IRON); b.quad({W / 2, .01f, z - .025f}, {-W / 2, .01f, z - .025f}, {-W / 2, .01f, z + .025f}, {W / 2, .01f, z + .025f}, M_IRON); } }
        reg3(w, "bn_fence", P, 14, 45, 400, 1.7f); }
}
float fz(World& w, float y) { return w.groundZ(-163.3f, y); }
void run(World& w, float a, float c, bool stone) {                       // kerb wall and pickets from a to c along the street
    MeshBuilder& b = w.st; int n = std::max(1, int((c - a) / .99f + .5f)); const float h = stone ? .50f : .10f; b.frame({0, 0, 0}); int m = std::max(1, int((c - a) / 4 + .5f)); Mat mt = stone ? LM : M_BRICK_RED;
    for (int k = 0; k < m; k++) { float y0 = mixf(a, c, float(k) / m), y1 = mixf(a, c, float(k + 1) / m), z = std::min(fz(w, y0), fz(w, y1)), zt = (fz(w, a) + (fz(w, c) - fz(w, a)) * (k + .5f) / m) + h; b.tint = stone ? GS : Tint{225, 215, 215}; b.box({FX - .20f, y0, z - .3f}, {FX + .20f, y1, zt}, mt, 16); if (stone) { b.box({FX - .26f, y0, zt}, {FX + .26f, y1, zt + .06f}, mt); b.quad({FX + .26f, y0, zt + .06f}, {FX + .26f, y1, zt + .06f}, {FX + .14f, y1, zt + .18f}, {FX + .14f, y0, zt + .18f}, mt); b.quad({FX - .26f, y1, zt + .06f}, {FX - .26f, y0, zt + .06f}, {FX - .14f, y0, zt + .18f}, {FX - .14f, y1, zt + .18f}, mt); b.quad({FX + .14f, y0, zt + .18f}, {FX + .14f, y1, zt + .18f}, {FX - .14f, y1, zt + .18f}, {FX - .14f, y0, zt + .18f}, mt); } } b.tint = {};
    for (int k = 0; k < n; k++) { float y = mixf(a, c, (k + .5f) / n), z = mixf(fz(w, a), fz(w, c), (k + .5f) / n) + h + (stone ? .18f : 0); w.put("bn_fence", {FX, y, z}, PI / 2, 0, 0, {}, stone ? 1 : .86f); } solid(w, FX - .1f, a, FX + .1f, c, fz(w, (a + c) / 2) - .3f, fz(w, (a + c) / 2) + 3.f);
}
void lamp(World& w, float x, float y, float z, float dir) {              // glass lantern on a scrolled bracket that springs along the fence, with the hanging B
    if (w.proto("bn_lantern") >= 0) w.put("bn_lantern", {x, y, z}, dir > 0 ? PI : 0); light(w, {x + .1f, y + dir * .74f, z + .72f}, WARM, 360, 8);
}
void fencePier(World& w, float y, int lampDir) {                         // square pier of seven courses, moulded cap, ball
    MeshBuilder& b = w.st; float z = fz(w, y); const float r = .38f; b.frame({FX, y, z}); b.tint = GS; b.box({-.52f, -.52f, -.3f}, {.52f, .52f, .52f}, LM, 16 | 32);
    b.sweep({{-r, -r}, {r, -r}, {r, r}, {-r, r}}, true, {{.14f, .52f}, {.14f, .56f}, {.09f, .62f}, {.02f, .70f}, {0, .72f}}, 0, LM); size_t v0 = b.v.size(); for (int k = 0; k < 7; k++) { float a = .72f + k * .433f; b.box({-r, -r, a + (k ? .008f : 0)}, {r, r, a + .425f}, LM, 16 | 32); if (k) { b.tint = STX; b.box({-r + .015f, -r + .015f, a - .01f}, {r - .015f, r - .015f, a + .01f}, LM, 16 | 32); b.tint = GS; } } (void)v0;
    b.sweep({{-r, -r}, {r, -r}, {r, r}, {-r, r}}, true, {{-.02f, 3.745f}, {.02f, 3.75f}, {.03f, 3.80f}, {.03f, 3.83f}, {.09f, 3.90f}, {.115f, 3.95f}, {.115f, 4.02f}, {-.16f, 4.10f}, {-r, 4.10f}}, 0, LM); b.lathe({{.20f, 4.08f}, {.17f, 4.12f}, {.13f, 4.15f}}, 20, {0, 0, 0}, LM); b.sphere({0, 0, 4.40f}, {.28f, .28f, .28f}, 28, LM); b.tint = {}; b.frame({0, 0, 0}); (void)r;
    if (lampDir) lamp(w, FX + .10f, y + lampDir * (r + .005f), z + 2.85f, float(lampDir));
}
void gatePier(World& w, float y, float out, bool plaque) {               // channelled pier with a raised panel to the street and a slimmer attached one on the fence side (out = +1 north)
    MeshBuilder& b = w.st; const float cx = -164.40f, z = 41.50f, r = .64f, ch = .434f; b.tint = GS; b.frame({cx, y, z}); auto sq = [&](float R, float zz, float z1, int sk = 16 | 32) { b.box({-R, -R, zz}, {R, R, z1}, LM, sk); };
    sq(r + .14f, -.3f, .44f); b.sweep({{-r, -r}, {r, -r}, {r, r}, {-r, r}}, true, {{.14f, .44f}, {.13f, .50f}, {.05f, .56f}, {.0f, .60f}}, 0, LM);
    b.tint = JT; sq(r - .035f, .58f, 4.66f); b.tint = GS; for (int k = 0; k < 9; k++) { float a = .60f + k * ch + .022f, c = .60f + (k + 1) * ch - .022f; sq(r, a, c, 0); }
    b.tint = JT; for (int k = 0; k < 9; k++) { float a = .60f + k * ch + .022f, c = .60f + (k + 1) * ch - .022f, u = k % 2 ? .20f : -.26f; for (float t : {u, k % 2 ? -.44f : .40f}) { if (k < 5) b.box({r - .01f, t - .009f, a}, {r + .0015f, t + .009f, c}, LM, 1); b.box({-r - .0015f, t - .009f, a}, {-r + .01f, t + .009f, c}, LM, 2); b.box({t - .009f, -r - .0015f, a}, {t + .009f, -r + .01f, c}, LM, 8); b.box({t - .009f, r - .01f, a}, {t + .009f, r + .0015f, c}, LM, 4); } } b.tint = GS;
    // street face: sunk frame with a smooth raised panel and a block under it
    b.box({r - .05f, -.40f, 3.42f}, {r + .035f, .40f, 4.48f}, LM, 1); b.tint = GSD; b.box({r + .03f, -.31f, 3.50f}, {r + .05f, .31f, 4.40f}, LM, 1); b.tint = GS; b.box({r + .04f, -.25f, 3.56f}, {r + .075f, .25f, 4.34f}, LM, 1); b.box({r - .05f, -.44f, 3.05f}, {r + .06f, .44f, 3.36f}, LM, 1);
    if (w.proto("bn_relief") >= 0) w.put("bn_relief", {cx + r + .072f, y, z + 3.95f}, PI / 2, 0, 0, GS);
    b.sweep({{-r, -r}, {r, -r}, {r, r}, {-r, r}}, true, {{-.03f, 4.50f}, {.03f, 4.50f}, {.03f, 4.58f}, {.05f, 4.62f}, {.05f, 4.86f}, {.08f, 4.88f}, {.10f, 4.95f}, {.17f, 5.02f}, {.17f, 5.12f}, {.21f, 5.18f}, {.21f, 5.25f}, {-.30f, 5.36f}, {-r, 5.36f}}, 0, LM);
    b.box({-.31f, -.31f, 5.33f}, {.31f, .31f, 5.42f}, LM, 16); b.box({-.25f, -.25f, 5.42f}, {.25f, .25f, 5.52f}, LM, 16); if (w.proto("bn_pine") >= 0) w.put("bn_pine", {cx, y, z + 5.50f}, 0, 0, 0, GS); else b.sphere({0, 0, 5.85f}, {.22f, .22f, .36f}, 16, LM);
    // attached pier
    const float o0 = out > 0 ? r - .02f : -r - .80f, o1 = out > 0 ? r + .80f : -r + .02f, s = .47f; b.box({-s - .10f, o0, -.3f}, {s + .10f, o1 + (out > 0 ? .10f : 0), .44f}, LM, 16); if (out < 0) b.box({-s - .10f, o0 - .10f, -.3f}, {s + .10f, o0, .44f}, LM, 16);
    b.tint = JT; b.box({-s + .03f, o0 + (out < 0 ? .03f : 0), .4f}, {s - .03f, o1 - (out > 0 ? .03f : 0), 4.0f}, LM, 16 | 32); b.tint = GS; for (int k = 0; k < 8; k++) b.box({-s, o0, .60f + k * ch - .16f * (k == 0) + .022f}, {s, o1, .60f + (k + 1) * ch - .022f}, LM);
    b.box({-s - .05f, o0 - (out < 0 ? .05f : 0), 4.05f}, {s + .05f, o1 + (out > 0 ? .05f : 0), 4.18f}, LM); b.box({-s - .12f, o0 - (out < 0 ? .12f : 0), 4.18f}, {s + .12f, o1 + (out > 0 ? .12f : 0), 4.32f}, LM); b.box({-s - .02f, o0, 4.32f}, {s + .02f, o1, 4.40f}, LM, 16);
    if (plaque) { b.tint = {200, 170, 120}; b.box({r - .02f, -.24f, 1.75f}, {r + .025f, .24f, 2.35f}, M_BRONZE, 1); } b.tint = {}; b.frame({0, 0, 0});
    lamp(w, -164.05f, y + out * (r + .79f), z + 2.88f, out);
}
void booth(World& w) {                                                   // guard booth on the pavement in front of the north side gate
    MeshBuilder& b = w.st; const float x0 = -163.98f, x1 = -162.66f, y0 = 2.62f, y1 = 4.97f, z = w.groundZ(-162.4f, 3.8f), e = z + 2.42f; const Tint N{26, 27, 28}, F{38, 39, 40}; b.frame({0, 0, 0});
    b.tint = {190, 188, 182}; b.box({x0 - .1f, y0 - .1f, z - .2f}, {x1 + .1f, y1 + .1f, z + .10f}, M_CONCRETE, 16); b.tint = N; b.box({x0 + .03f, y0 + .03f, z + .1f}, {x1 - .03f, y1 - .03f, e}, M_PAINT, 16 | 32);
    for (float x : {x0, x1 - .10f}) for (float y : {y0, y1 - .10f}) { b.tint = F; b.box({x, y, z + .1f}, {x + .10f, y + .10f, e}, M_PAINT, 16 | 32); } b.tint = F; for (float h : {.10f, 1.02f, 2.22f}) b.box({x0 + .01f, y0 + .01f, z + h}, {x1 - .01f, y1 - .01f, z + h + (h > 2 ? .20f : .10f)}, M_PAINT, 16 | 32);
    // glazing on the street and the two ends, door at the south end of the street side
    const float g0 = z + 1.20f, g1 = z + 2.12f, gm = (g0 + g1) / 2, gh = (g1 - g0) / 2; auto glass = [&](float x, float y, float yaw, float hw, float zc, float hh, int k) { w.put("bn_pane", {x, y, zc}, yaw, hw, hh, {}, 1, dim(k * 10 + 2)); };
    glass((x0 + x1) / 2, y0 + .012f, 0, .46f, gm, gh, 2); glass((x0 + x1) / 2, y1 - .012f, PI, .46f, gm, gh, 3); const float w0 = 3.50f, w1 = 4.02f;
    b.tint = F; b.box({x1 - .02f, 4.14f, z + .1f}, {x1 + .012f, 4.25f, e}, M_PAINT, 1 | 16 | 32); b.tint = N; b.box({x1 - .02f, 3.34f, z + .12f}, {x1 + .02f, 4.12f, z + 2.16f}, M_PAINT, 1); glass(x1 + .026f, (w0 + w1) / 2, PI / 2, .25f, gm - .02f, gh - .02f, 4); b.tint = {150, 146, 142}; for (float y : {w0, w1 - .024f}) b.box({x1 + .02f, y, g0}, {x1 + .044f, y + .024f, g1 - .02f}, M_PAINT, 1); for (float q : {g0, gm - .02f, g1 - .044f}) b.box({x1 + .02f, w0, q}, {x1 + .044f, w1, q + .026f}, M_PAINT, 1); for (float y : {4.09f, 4.12f}) b.box({x1 + .012f, y, z + .12f}, {x1 + .03f, y + .010f, z + 2.16f}, M_PAINT, 1); b.tint = {}; b.box({x1 + .02f, 3.38f, z + 1.02f}, {x1 + .06f, 3.43f, z + 1.12f}, M_CHROME, 1);
    w.put("note_booth", {x1 + .024f, 3.12f, z + 1.44f}, PI / 2); w.put("note_blue0", {x1 + .024f, 4.52f, z + 1.46f}, PI / 2, 0, 0, {}, .92f); w.put("notice_paper", {x1 + .024f, 3.135f, z + .74f}, PI / 2, 0, 0, {}, 1.06f); w.put("note_green", {x0 + .99f, y0 - .006f, z + 1.47f}, 0, 0, 0, {}, 1.1f);
    // hipped metal roof with standing seams
    const float a0 = x0 - .16f, a1 = x1 + .16f, c0 = y0 - .16f, c1 = y1 + .16f, xm = (a0 + a1) / 2, zr = e + .68f, r0 = c0 + .84f, r1 = c1 - .84f; b.tint = {58, 70, 90}; const Mat M = M_FABRIC; b.box({a0, c0, e - .02f}, {a1, c1, e + .08f}, M_PAINT); const float ze = e + .08f; vec3 A{a0, c0, ze}, B{a1, c0, ze}, C{a1, c1, ze}, Dd{a0, c1, ze}, R0{xm, r0, zr}, R1{xm, r1, zr}; b.quad(B, C, R1, R0, M); b.quad(Dd, A, R0, R1, M); b.tri(A, B, R0, M); b.tri(C, Dd, R1, M);
    auto seam = [&](vec3 p, vec3 q) { b.cyl(p, q, .016f, .016f, 4, M, false); }; seam(A, R0); seam(B, R0); seam(C, R1); seam(Dd, R1); seam(R0, R1); for (int k = 1; k < 7; k++) { float y = mixf(c0, c1, k / 7.f), u = y < r0 ? (y - c0) / (r0 - c0) : y > r1 ? (c1 - y) / (c1 - r1) : 1; for (int s = 0; s < 2; s++) seam({s ? a1 : a0, y, ze}, {mixf(s ? a1 : a0, xm, u), y, mixf(ze, zr, u)}); } for (int s = 0; s < 2; s++) seam({xm, s ? c1 : c0, ze}, {xm, s ? r1 : r0, zr}); b.tint = {};
}
void gate(World& w) {
    const float z = w.groundZ(-164.3f, GY); gatePier(w, 5.70f, 1, false); gatePier(w, -4.84f, -1, true); booth(w);
    if (const int g = w.proto("bn_gate"); g >= 0) for (auto& l : w.protos[size_t(g)].lod) for (auto& v : l.v) if (v.c[2] > 200 && v.c[0] < 180) { const bool disc = v.c[0] < 140; const float k[3] = {disc ? .74f : .72f, disc ? .58f : .72f, disc ? .62f : .72f}; for (int i = 0; i < 3; i++) v.c[i] = uint8_t(v.c[i] * k[i]); }      // the enamel of the shield and the medallions is dull against the sky (tour 2300)
    if (w.proto("bn_gate") >= 0) w.put("bn_gate", {-164.45f, GY, z}, PI / 2); if (w.proto("bn_leaf") >= 0) { w.put("bn_leaf", {-164.45f, GY - 2.13f, z}, PI / 2); w.put("bn_leaf", {-164.45f, GY + 2.13f, z}, PI / 2 + PI + .62f); } if (w.proto("bn_side") >= 0) for (float s : {-1.f, 1.f}) w.put("bn_side", {-164.45f, GY + s * 3.35f, z}, PI / 2);
    for (float s : {-1.f, 1.f}) solid(w, -164.5f, s < 0 ? GY - 4.5f : GY + 2.13f, -164.4f, s < 0 ? GY + .02f : GY + 4.5f, z, z + 3); { vec2 h{-164.45f, GY + 2.13f}, d{-std::sin(.62f), -std::cos(.62f)}, t = h + d * 2.1f; vec3 A{h.x, h.y, z}, B{t.x, t.y, z}, U{0, 0, 3}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q); }
    const float ps[3] = {14.4f, 21.9f, 29.4f}; for (int s = -1; s <= 1; s += 2) { auto Y = [&](float y) { return s > 0 ? y : 2 * GY - y; }; float last = s > 0 ? 7.16f : Y(7.10f); for (int k = 0; k < 3; k++) { float y = Y(ps[k]), a = std::min(last, y - s * .38f), c = std::max(last, y - s * .38f); run(w, a, c, true); fencePier(w, y, k == 0 ? s : k == 2 ? -s : 0); last = y + s * .38f; } }
    for (float y = 29.95f; y < 79; y += 9.8f) { float y1 = std::min(79.5f, y + 9.8f), g = fz(w, y); run(w, y, y1, false); MeshBuilder& b = w.st; b.frame({FX, y, g}); b.box({-.05f, -.05f, 0}, {.05f, .05f, 3.0f}, M_IRON, 16); b.frame({0, 0, 0}); }
}
// ---- ground --------------------------------------------------------------------------------
// what the lidar shows, on a coarse grid; rows from south to north, columns from the hall to the fence
const float TX[6] = {-203, -191, -185, -178, -172, -166}, TY[15] = {-34, -20, -8, 4, 10, 16, 22, 28, 34, 40, 46, 58, 70, 82, 94};
const float TZ[15][6] = {{42.0f, 41.9f, 41.9f, 41.9f, 41.9f, 41.5f}, {42.0f, 41.9f, 41.9f, 41.87f, 41.85f, 41.6f}, {42.0f, 42.0f, 41.95f, 41.78f, 41.72f, 41.6f}, {42.0f, 42.0f, 41.95f, 41.77f, 41.68f, 41.6f}, {42.0f, 42.0f, 41.95f, 41.79f, 41.72f, 41.62f}, {42.0f, 42.0f, 42.0f, 41.87f, 41.78f, 41.7f}, {41.9f, 41.95f, 42.0f, 41.85f, 41.73f, 41.72f}, {41.4f, 41.55f, 41.69f, 41.66f, 41.75f, 41.72f}, {41.1f, 41.2f, 41.3f, 41.5f, 41.58f, 41.65f}, {41.0f, 41.2f, 41.22f, 41.28f, 41.32f, 41.58f}, {40.85f, 41.18f, 41.18f, 41.17f, 41.16f, 41.5f}, {40.75f, 41.03f, 40.95f, 41.04f, 41.12f, 41.33f}, {40.65f, 41.0f, 40.9f, 41.08f, 41.10f, 41.12f}, {40.8f, 40.83f, 40.83f, 40.95f, 41.15f, 40.95f}, {40.8f, 40.8f, 40.83f, 40.8f, 40.8f, 40.5f}};
float yardZ(float x, float y) { x = clampf(x, TX[0], TX[5] - .001f); y = clampf(y, TY[0], TY[14] - .001f); int i = 0, j = 0; while (x >= TX[i + 1]) i++; while (y >= TY[j + 1]) j++; float u = (x - TX[i]) / (TX[i + 1] - TX[i]), v = (y - TY[j]) / (TY[j + 1] - TY[j]); return mixf(mixf(TZ[j][i], TZ[j][i + 1], u), mixf(TZ[j + 1][i], TZ[j + 1][i + 1], u), v); }
// Between Hewitt and Barnard Hall the lidar has a flat terrace at 42.75 that ends in a wall on Claremont Avenue, six metres above the pavement (area_barnardwest.cpp builds the wall)
const float TERX = -224.5f; bool terrace(vec2 c) { return c.x > TERX && c.x < -203 && c.y > -30.5f && c.y < -16.5f; }
float lift(const World& w, float x, float y, bool ter = false) {       // ter: the piece of ground belongs to the terrace; the street itself follows the lidar since cook_world.py fits it; only the yard behind the fence is set here
    if (ter) return mixf(42.75f, 42.f, smoothstep(-214.f, -203.f, x)) - w.groundZ(x, y);
    if (x < -226 || x >= -163.6f || y < -78 || y > 96) return 0; float in = smoothstep(-36.f, -29.f, y) * (1 - smoothstep(86.f, 95.f, y)) * smoothstep(-226.f, -203.f, x);
    return (yardZ(x, y) - w.groundZ(x, y)) * in * (1 - smoothstep(-165.6f, -163.6f, x));
}
void cutTris(std::vector<SurfTri>& v, vec2 nr, float c, bool keep = false) {      // split along a line; keep: drop what lies on the positive side
    std::vector<SurfTri> o; for (auto& t : v) { vec3 p[3] = {t.a, t.b, t.c}; float d[3]; int neg = 0, pos = 0; for (int k = 0; k < 3; k++) { d[k] = p[k].x * nr.x + p[k].y * nr.y - c; if (std::fabs(d[k]) < 1e-3f) d[k] = 0; neg += d[k] < 0; pos += d[k] > 0; } if (!pos || (!neg && !keep)) { o.push_back(t); continue; } if (!neg) continue; std::vector<vec3> A, B; for (int k = 0; k < 3; k++) { int q = (k + 1) % 3; if (d[k] <= 0) A.push_back(p[k]); if (d[k] >= 0) B.push_back(p[k]); if (d[k] * d[q] < 0) { vec3 x = mix(p[k], p[q], d[k] / (d[k] - d[q])); A.push_back(x); B.push_back(x); } } for (auto* P : {&A, &B}) { if (keep && P == &B) break; for (size_t k = 2; k < P->size(); k++) o.push_back({(*P)[0], (*P)[k - 1], (*P)[k]}); } } v.swap(o);
}
void lay(World& w, const char* s, const std::vector<vec2>& p, float dz) {      // convex outline, counter-clockwise, draped over the ground in 2 m pieces
    std::vector<SurfTri> q; float x0 = 1e9f, x1 = -1e9f, y0 = 1e9f, y1 = -1e9f; for (vec2 a : p) x0 = std::min(x0, a.x), x1 = std::max(x1, a.x), y0 = std::min(y0, a.y), y1 = std::max(y1, a.y); for (size_t k = 2; k < p.size(); k++) q.push_back({{p[0].x, p[0].y, 0}, {p[k - 1].x, p[k - 1].y, 0}, {p[k].x, p[k].y, 0}});
    for (float x = std::floor(x0 / 2) * 2 + 2; x < x1; x += 2) cutTris(q, {1, 0}, x); for (float y = std::floor(y0 / 2) * 2 + 2; y < y1; y += 2) cutTris(q, {0, 1}, y); for (auto& t : q) for (vec3* v : {&t.a, &t.b, &t.c}) v->z = w.groundZ(v->x, v->y) + dz;
    // where the ground breaks inside a piece its crest would come through: lift the corners of that piece
    std::map<std::pair<int, int>, float> up; auto key = [](vec3 v) { return std::pair<int, int>(int(std::lround(v.x * 100)), int(std::lround(v.y * 100))); };
    for (auto& t : q) { float d = 0; for (int i = 0; i <= 4; i++) for (int j = 0; i + j <= 4; j++) { const vec3 v = t.a * (i / 4.f) + t.b * (j / 4.f) + t.c * ((4 - i - j) / 4.f); d = std::max(d, w.groundZ(v.x, v.y) + dz * .5f - v.z); } if (d > 0 && d < .14f /* more is a step or a wall */) for (vec3 v : {t.a, t.b, t.c}) { float& u = up[key(v)]; u = std::max(u, d); } }
    if (!up.empty()) for (auto& t : q) for (vec3* v : {&t.a, &t.b, &t.c}) { auto f = up.find(key(*v)); if (f != up.end()) v->z += f->second; }
    auto& g = w.ground[s]; g.insert(g.end(), q.begin(), q.end());
}
// The survey cut the paving at outlines larger than the halls that stand here now, and nothing lay under the arcade of Altschul Hall: every half metre without
// ground outside the walls gets paving at the height of the nearest ground.
void paveGaps(World& w) {
    const float X0 = -227, Y0 = 28, C = .5f; const int NX = 130, NY = 350; std::vector<uint8_t> have(size_t(NX) * NY, 0); std::vector<float> z(have.size(), 0); auto at = [&](int i, int j) { return size_t(j) * NX + i; }; std::vector<int> q;
    for (auto& kv : w.ground) for (auto& t : kv.second) { const vec2 a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, c{t.c.x, t.c.y}; const float A = cross(b - a, c - a); if (std::fabs(A) < 1e-9f) continue; const int i0 = std::max(0, int((std::min({a.x, b.x, c.x}) - X0) / C)), i1 = std::min(NX - 1, int((std::max({a.x, b.x, c.x}) - X0) / C)), j0 = std::max(0, int((std::min({a.y, b.y, c.y}) - Y0) / C)), j1 = std::min(NY - 1, int((std::max({a.y, b.y, c.y}) - Y0) / C));
        for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) { const vec2 p{X0 + (i + .5f) * C, Y0 + (j + .5f) * C}; const float u = cross(b - p, c - p) / A, v = cross(c - p, a - p) / A, s = 1 - u - v; if (u < 0 || v < 0 || s < 0) continue; const float h = u * t.a.z + v * t.b.z + s * t.c.z; auto k = at(i, j); z[k] = have[k] ? std::max(z[k], h) : h; have[k] = 1; } }
    auto seen = have; for (int k = 0; k < NX * NY; k++) if (seen[size_t(k)]) q.push_back(k); for (size_t s = 0; s < q.size(); s++) { const int i = q[s] % NX, j = q[s] / NX; for (int e = 0; e < 4; e++) { const int a = i + (e == 0) - (e == 1), b = j + (e == 2) - (e == 3); if (a < 0 || b < 0 || a >= NX || b >= NY || seen[at(a, b)]) continue; seen[at(a, b)] = 1; z[at(a, b)] = z[size_t(q[s])]; q.push_back(int(at(a, b))); } }
    auto rect = [](vec2 p, float x0, float y0, float x1, float y1) { return p.x > x0 && p.x < x1 && p.y > y0 && p.y < y1; }; auto built = [&](vec2 p) { if (rect(p, -224, 31.5f, -215.5f, 102) || rect(p, -215.6f, 44.8f, -206.8f, 102) || rect(p, -207, 39.6f, -200, 102) || rect(p, -224, 101, -203.8f, 135.4f) || rect(p, -222, 103, -201.4f, 106.4f) || rect(p, -222, 132.2f, -201.4f, 135.4f)) return true; if (p.x > -223.6f && p.x < -164.1f && p.y > 151 && p.y < 198.6f && !rect(p, -211, 140, -176.6f, 179)) return true;
        const float t = (p.y - 82.2f) / 59, xw = p.y < 95.3f ? mix(-176.3f, -178.1f, (p.y - 81.7f) / 13.6f) : mix(-178.1f, -184.1f, (p.y - 95.3f) / 45.9f); return p.y > 82.2f && p.y < 140.7f && p.x > xw && p.x < mix(-165.3f, -164.3f, t); };
    auto& g = w.ground["sidewalk"]; int n = 0; for (int i = 0; i < NX; i++) for (int j = 0; j < NY;) { auto need = [&](int b) { return b < NY && !have[at(i, b)] && !built({X0 + (i + .5f) * C, Y0 + (b + .5f) * C}); }; if (!need(j)) { j++; continue; } int e = j; const float h = z[at(i, j)]; while (need(e) && e - j < 12 && std::fabs(z[at(i, e)] - h) < .04f) e++; const float x0 = X0 + i * C - .12f, x1 = X0 + (i + 1) * C + .12f, y0 = Y0 + j * C - .3f, y1 = Y0 + e * C + .3f, a = h - .03f, b = z[at(i, e - 1)] - .03f; g.push_back({{x0, y0, a}, {x1, y0, a}, {x1, y1, b}}); g.push_back({{x0, y0, a}, {x1, y1, b}, {x0, y1, b}}); n++; j = e; }
    fprintf(stderr, "Barnard: %d strips of paving where the survey left none\n", n);
}
Json num(float v) { Json j; j.t = Json::Num; j.n = v; return j; }
}
void barnardCourtGround(World& w);      // b_barnardcourt.cpp
void barnardGround(World& w) {                                           // called by loadWorld in place of the plain patches it used to lay here
    if (!owned(1082351)) return;
    for (auto& kv : w.ground) { if (kv.first.compare(0, 3, "rp_") == 0) continue; std::vector<SurfTri> o, q; o.reserve(kv.second.size()); for (auto& t : kv.second) { bool in = std::max({t.a.x, t.b.x, t.c.x}) > -226 && std::min({t.a.x, t.b.x, t.c.x}) < -134 && std::max({t.a.y, t.b.y, t.c.y}) > -78 && std::min({t.a.y, t.b.y, t.c.y}) < 96; (in ? q : o).push_back(t); } if (q.empty()) continue; cutTris(q, {1, 0}, TERX);
        while (!q.empty()) { SurfTri s = q.back(); q.pop_back(); vec3 p[3] = {s.a, s.b, s.c}; int m = 0; float L2 = 0; for (int k = 0; k < 3; k++) { vec3 e = p[(k + 1) % 3] - p[k]; float l = e.x * e.x + e.y * e.y; if (l > L2 + 1e-4f) L2 = l, m = k; } if (L2 > 3.2f * 3.2f) { vec3 a = p[m], b = p[(m + 1) % 3], d = p[(m + 2) % 3], h = (a + b) * .5f; q.push_back({a, h, d}); q.push_back({h, b, d}); continue; } const vec3 mid = (s.a + s.b + s.c) * (1 / 3.f); const bool ter = terrace({mid.x, mid.y}); for (vec3* v : {&s.a, &s.b, &s.c}) v->z += lift(w, v->x, v->y, ter); o.push_back(s); } kv.second.swap(o); }
    { std::vector<vec3> o; for (size_t k = 0; k + 3 < w.curbFaces.size(); k += 4) { vec3 q[4] = {w.curbFaces[k], w.curbFaces[k + 1], w.curbFaces[k + 2], w.curbFaces[k + 3]}; bool in = q[0].x > -230 && q[0].x < -130 && q[0].y > -110 && q[0].y < 130; int n = in ? std::max(1, int(length(q[1] - q[0]) / 3 + .99f)) : 1; for (int i = 0; i < n; i++) { vec3 e[4] = {mix(q[0], q[1], float(i) / n), mix(q[0], q[1], float(i + 1) / n), mix(q[3], q[2], float(i + 1) / n), mix(q[3], q[2], float(i) / n)}; if (in) for (vec3& v : e) v.z += lift(w, v.x, v.y); o.insert(o.end(), e, e + 4); } } w.curbFaces.swap(o); }
    w.buildGroundIndex();
    lay(w, "lawn", {{-191.2f, 31}, {-166.2f, 31}, {-166.2f, 74.3f}, {-191.2f, 74.3f}}, .05f); lay(w, "lawn", {{-191.2f, 74.3f}, {-178.6f, 74.3f}, {-178.6f, 92}, {-191.2f, 92}}, .05f); lay(w, "lawn", {{-178.6f, 81.8f}, {-176.8f, 81.8f}, {-178.1f, 92}, {-178.6f, 92}}, .05f);
    lay(w, "mulch", {{-168.2f, 30}, {-164.7f, 30}, {-164.7f, 74.3f}, {-168.2f, 74.3f}}, .06f);
    lay(w, "concrete", {{-224.3f, -28.95f}, {-206, -28.95f}, {-206, -17.2f}, {-224.3f, -17.2f}}, .05f);
    if (owned(1082348)) paveGaps(w);
    // the paved terrace before the Diana Center, the pavement north of the lawn, planted beds along the library with a way to its doors
    if (owned(1082348)) { lay(w, "sidewalk", {{-178.6f, 74.3f}, {-164.2f, 74.3f}, {-164.2f, 81.8f}, {-178.6f, 81.8f}}, .07f); lay(w, "sidewalk", {{-191.2f, 92}, {-178.0f, 92}, {-178.4f, 96}, {-191.2f, 96}}, .07f); lay(w, "mulch", {{-199.5f, 38}, {-196.5f, 38}, {-196.5f, 60.2f}, {-199.5f, 60.2f}}, .055f); lay(w, "mulch", {{-199.5f, 66.5f}, {-196.5f, 66.5f}, {-196.5f, 96}, {-199.5f, 96}}, .055f); lay(w, "brick", {{-199.5f, 60.2f}, {-196.5f, 60.2f}, {-196.5f, 66.5f}, {-199.5f, 66.5f}}, .06f); }
    // The garden before the hall as the drone shows it from straight above (film 1, 104 to 114 s, straightened): black mulch from wall to fence, in it a walk along the front, the court with its neck to the gate, a short stub
    // of brick to a garden seat, two small lawns, and ground cover on both sides of the walk. Everything lies on the mulch, each a finger higher than what is under it.
    { auto R = [&](const char* n, float x0, float y0, float x1, float y1, float dz) { lay(w, n, {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}, dz); };
      R("blackmulch", -186.2f, -20.5f, -164.7f, -9.2f, .050f); R("blackmulch", -186.2f, 10.4f, -164.7f, 28, .050f); R("blackmulch", -173.8f, -28.8f, -164.7f, -20.5f, .050f); R("blackmulch", -174.1f, -9.2f, -164.7f, -4.9f, .050f); R("blackmulch", -174.1f, 5.0f, -164.7f, 10.4f, .050f);
      lay(w, "lawn", {{-175.8f, 13.6f}, {-172.6f, 13.2f}, {-171.6f, 17.0f}, {-172.2f, 25.0f}, {-175.8f, 25.2f}}, .062f); lay(w, "lawn", {{-176.7f, -18.8f}, {-173.4f, -18.2f}, {-172.6f, -13.6f}, {-173.6f, -11.8f}, {-176.7f, -11.6f}}, .062f);
      R("ivy", -178.6f, 10.4f, -175.8f, 25.4f, .064f); R("ivy", -179.0f, -18.6f, -176.7f, -9.2f, .064f); R("ivy", -184.6f, -18.8f, -181.3f, -10.6f, .064f); lay(w, "ivy", {{-184.4f, 12.0f}, {-181.2f, 11.4f}, {-181.2f, 16.8f}, {-183.4f, 16.6f}}, .064f);
      R("hallbrick", -181.2f, 10.4f, -178.6f, 28, .080f); R("hallbrick", -181.3f, -20.5f, -179.0f, -9.2f, .080f); R("hallbrick", -178.6f, 17.9f, -175.7f, 18.9f, .080f); R("hallbrick", -203, -25.4f, -173.8f, -20.5f, .080f); R("hallbrick", -203, -28.8f, -181.8f, -25.4f, .080f); R("hallbrick", -181.8f, -27.3f, -173.8f, -25.4f, .080f); R("hallbrick", -186, -9.2f, -174.1f, 10.4f, .080f); R("hallbrick", -174.1f, -4.9f, -164.3f, 5.0f, .080f);
      R("rosebrick", -181.2f, -2.1f, -164.9f, 2.75f, .092f); int k = 0; for (float y : {-4.3f, .5f, 5.25f}) lay(w, k++ == 1 ? "bluestone" : "limestone", {{-180.5f, y}, {-180.1f, y - .32f}, {-179.7f, y}, {-180.1f, y + .32f}}, .104f);
      for (int i = 0; i < 2; i++) R("bluestone", -175.35f + .62f * i, 18.05f, -174.93f + .62f * i, 18.72f, .078f); }
    lay(w, "hallbrick", {{-196.5f, 30}, {-191.2f, 30}, {-191.2f, 97}, {-196.5f, 97}}, .06f); lay(w, "hallbrick", {{-191.2f, 28}, {-179.6f, 28}, {-179.6f, 31}, {-191.2f, 31}}, .07f); lay(w, "hallbrick", {{-182, 10.7f}, {-179.6f, 10.7f}, {-179.6f, 28}, {-182, 28}}, .07f);
    // trees and evergreens inside the fence, from the frames at 2282, 2316, 2320 and 2338 and the aerial
    auto tree = [&](float x, float y, float dbh, const char* sp) { Tree t; t.p = {x, y, w.groundZ(x, y)}; t.dbh = dbh; t.species = sp; w.trees.push_back(t); }; tree(-167.2f, 12.3f, .74f, "pin oak"); tree(-168.0f, 21.6f, .56f, "pin oak"); tree(-167.1f, -9.3f, .82f, "pin oak"); tree(-169.6f, -18.4f, .46f, "pin oak"); tree(-176.5f, 60, .40f, "northern red oak");
    for (auto& kv : w.feat.o) if (kv.first == "conifers") { auto ever = [&](float x, float y, float h, const char* id) { Json j; j.t = Json::Arr; j.a = {num(x), num(y), num(h)}; if (id) { Json s; s.t = Json::Str; s.s = id; j.a.push_back(s); } kv.second.a.push_back(j); };
        ever(-169.6f, 17.4f, 2.4f, "yew"); if (kv.second.a.size() % 2) ever(-170.8f, 25.4f, 2.2f, "yew"); ever(-177.6f, 32.4f, 10.6f, nullptr); ever(-171.8f, 9.6f, 1.9f, "yew"); ever(-171.4f, 47.4f, 15.0f, nullptr); }
    barnardCourtGround(w);
}
namespace {
// a ledge of stone three quarters of a metre wide runs round the hall's foot on three sides, broken by the steps of the portico (film 1, 112 s)
void ledge(World& w, int e) {
    MeshBuilder& b = w.st; const float o = .74f, z0 = 41.2f, z1 = 42.45f, l = .66f; auto part = [&](float x0, float y0, float x1, float y1, vec2 n) { const bool alongX = std::fabs(n.y) > .5f; const float L = alongX ? x1 - x0 : y1 - y0; const int c = std::max(1, int(L / 1.7f + .5f)); for (int k = 0; k < c; k++) { const float a = L * k / c + .003f, d = L * (k + 1) / c - .003f; const float v = .94f + .08f * float(hash2(k + int(x0 * 3), int(y0 * 5)) % 100) / 100; b.tint = {uint8_t(224 * v), uint8_t(216 * v), uint8_t(202 * v)};
        const vec2 p = alongX ? vec2{x0 + a, n.y > 0 ? y0 : y1 - o} : vec2{n.x > 0 ? x0 : x1 - o, y0 + a}, q = alongX ? vec2{x0 + d, n.y > 0 ? y0 + o : y1} : vec2{n.x > 0 ? x0 + o : x1, y0 + d}; const vec2 s0 = n * (o - l); b.box({std::min(p.x, p.x - s0.x), std::min(p.y, p.y - s0.y), z1 - .15f}, {q.x, q.y, z1}, M_LIMESTONE, 0); b.box({alongX ? p.x : n.x > 0 ? p.x : p.x + (o - l), alongX ? (n.y > 0 ? p.y : p.y + (o - l)) : p.y, z0}, {alongX ? q.x : n.x > 0 ? q.x - (o - l) : q.x, alongX ? (n.y > 0 ? q.y - (o - l) : q.y) : q.y, z1 - .15f}, M_LIMESTONE, 48); } b.tint = {}; };
    b.frame({0, 0, 0}); if (e == 0) part(X0, Y0 - o, X1 + o, Y0, {0, -1}); if (e == 2) part(X0, Y1, X1 + o, Y1 + o, {0, 1}); if (e == 1) { part(X1, Y0, X1 + o, .6f - 10.2f, {1, 0}); part(X1, .6f + 10.2f, X1 + o, Y1, {1, 0}); }
}
void apron(World& w) {                                                    // the survey leaves a slit of nothing between the paving and the walls: a narrow strip of paving closes it
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = {222, 219, 212}; const vec2 c[4] = {{X0, Y0}, {X1, Y0}, {X1, Y1}, {X0, Y1}}, n[4] = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}}; for (int e = 0; e < 4; e++) { vec2 p = c[e], q = c[(e + 1) % 4]; float len = std::hypot(q.x - p.x, q.y - p.y); int k = int(len / 2) + 1; if (e < 3) { ledge(w, e); continue; } for (int i = 0; i < k; i++) { vec2 u = p + (q - p) * (float(i) / k), v = p + (q - p) * (float(i + 1) / k); auto P = [&](vec2 a, float d, float z) { vec2 o = a + n[e] * d; return vec3{o.x, o.y, z}; }; float zu = w.groundZ(u.x + n[e].x * .9f, u.y + n[e].y * .9f) + .012f, zv = w.groundZ(v.x + n[e].x * .9f, v.y + n[e].y * .9f) + .012f; b.quad(P(u, -.2f, zu), P(u, .55f, zu), P(v, .55f, zv), P(v, -.2f, zv), M_CONCRETE); } } b.tint = {};
}
// a ring of letters let into the red brick just inside the gate, two shades darker than it (film 1, 108 s: the ring and its place are measured, the words cannot be read there and are ours)
void ringOfLetters(World& w) {
    const vec2 C{-170.1f, .33f}; MeshBuilder& b = w.st; const size_t v0 = b.v.size(); b.frame({0, 0, 0}); const Tint DK{150, 106, 96};
    auto hoop = [&](float r, float t) { const int n = 64; b.tint = DK; for (int k = 0; k < n; k++) { const float p = 2 * PI * k / n, q = 2 * PI * (k + 1) / n; auto P = [&](float a, float d) { return vec3{C.x + std::cos(a) * d, C.y + std::sin(a) * d, 0}; }; b.quad(P(p, r), P(p, r + t), P(q, r + t), P(q, r), M_GRANITE); } };
    hoop(1.07f, .035f); hoop(.72f, .028f); b.tint = {134, 96, 88}; b.quad({C.x - .27f, C.y - .14f, 0}, {C.x + .27f, C.y - .14f, 0}, {C.x + .27f, C.y + .14f, 0}, {C.x - .27f, C.y + .14f, 0}, M_GRANITE);
    Type t; t.cap = .19f; t.ink = DK; t.m = M_GRANITE; t.glows = false; t.cut = RAISED; t.depth = .001f; typeRing(b, lying(C.x, C.y, 0, PI / 2), "BARNARD COLLEGE", t, .80f, PI / 2); typeRing(b, lying(C.x, C.y, 0, PI / 2), "NEW YORK", t, .80f, -PI / 2);
    for (size_t k = v0; k < b.v.size(); k++) b.v[k].p.z += w.groundZ(b.v[k].p.x, b.v[k].p.y) + .004f;      // it lies on a slope
}
void build(World& w) { pane(w); apron(w); fenceParts(w); gate(w); ringOfLetters(w); }
}
static Own reg({1082351}, build);
namespace {
// the garden before the hall: mostly bare wood in winter, low evergreens between, all over black mulch (film 1, 104 to 114 s)
void garden(World& w) {
    auto free = [&](float x, float y, float r) { for (auto& t : w.trees) if (std::fabs(t.p.x - x) < r + .25f && std::fabs(t.p.y - y) < r + .25f) return false; return true; };
    auto P = [&](const char* n, float x, float y, float r, float h, Tint t = {}) { if (free(x, y, r * .5f)) plant(w, n, x, y, r, h, t); };
    // what the film shows as single plants
    P("rhodo", -172.7f, 6.7f, .75f, .95f); P("holly", -173.4f, 8.5f, .45f, .95f); P("holly", -173.3f, 9.6f, .50f, 1.0f); P("juniper", -169.6f, 15.6f, 1.25f, 1.35f, {214, 230, 236}); P("juniper", -167.5f, 13.9f, 1.05f, 1.15f, {214, 230, 236}); P("laurel", -170.2f, 19.9f, .95f, 1.25f, {255, 236, 150}); P("laurel", -172.0f, 12.0f, .85f, 1.10f, {255, 236, 150});
    P("rhodo", -173.1f, -6.1f, .70f, .90f); P("laurel", -169.2f, -7.9f, .85f, 1.05f, {255, 236, 150}); P("laurel", -171.0f, -9.9f, .75f, .95f, {255, 236, 150}); P("yew", -174.4f, -19.3f, .60f, .80f); P("yew", -169.4f, -25.8f, .95f, 1.15f); P("rhodo", -184.0f, -10.9f, .80f, 1.10f); P("rhodo", -183.9f, 11.7f, .85f, 1.15f); P("laurel", -184.9f, 14.6f, .80f, 1.10f); P("laurel", -184.9f, 17.0f, .75f, 1.0f); P("yew", -182.6f, 23.4f, .70f, .90f); P("laurel", -184.8f, -13.6f, .80f, 1.05f); P("yew", -182.4f, -19.2f, .60f, .75f);
    // the loose thickets of the beds: kinds in drifts, not one beside the other
    static const char* const K[6] = {"open", "haze", "rhodo", "haze", "canes", "open"}; const float B[6][4] = {{-171.6f, 6.2f, -166.8f, 13.0f}, {-171.2f, 16.6f, -166.8f, 27.4f}, {-172.2f, -18.4f, -166.8f, -9.6f}, {-173.0f, -28.0f, -166.8f, -19.0f}, {-185.4f, 11.6f, -182.2f, 27.0f}, {-185.4f, -20.0f, -182.2f, -10.8f}};
    for (int b = 0; b < 6; b++) { const float* q = B[b]; const float st = b < 4 ? .98f : 1.35f; int k = 0; for (float y = q[1]; y < q[3]; y += st) for (float x = q[0] + (int(y * 10) & 1) * .5f; x < q[2]; x += st, k++) { const uint32_t h = hash2(int(x * 53), int(y * 71) + b); if (h % 9 == 0) continue; const float u = float(h % 101) / 101, v = float(h / 101 % 97) / 97, kind = noise2(x * .31f + 9.f, y * .31f); P(K[int(clampf(kind, 0, .999f) * 6)], x + (u - .5f) * .9f, y + (v - .5f) * .9f, .60f + .38f * u, .95f + .75f * v, {uint8_t(168 + 40 * v), uint8_t(176 + 40 * u), uint8_t(164 + 40 * u)}); } }
    // two seats of pale stone, the slatted one by the plaza, the pierced lid of a drain in the lawn
    auto Z = [&](float x, float y) { return w.groundZ(x, y); }; if (w.proto("rv_stonebench") >= 0) { w.put("rv_stonebench", {-173.4f, 18.4f, Z(-173.4f, 18.4f)}, .06f, 0, 0, {226, 220, 210}, .72f, .2f); w.put("rv_stonebench", {-173.65f, -23.35f, Z(-173.65f, -23.35f)}, PI / 2, 0, 0, {226, 220, 210}, .72f, .4f); w.put("rv_stonebench", {-175.55f, -20.05f, Z(-175.55f, -20.05f)}, .03f, 0, 0, {226, 220, 210}, .72f, .6f); }
        if (w.proto("campus_lamp_b") >= 0) for (vec2 q : {vec2{-178.4f, -20.1f}, vec2{-174.9f, -20.2f}}) { const vec3 p{q.x, q.y, Z(q.x, q.y)}; w.put("campus_lamp_b", p); w.lights.push_back({p + vec3{0, 0, 3.98f}, 15, {1.f, .74f, .46f}, 2600}); }
}
void shrubs(World& w) {                                                  // dark clipped and loose evergreens behind the fence, along the walk and under the windows
    Rng g(1351); if (w.proto("bush") < 0) return; auto put = [&](float x, float y, float h, uint8_t b) { float sd = g.f(), yaw = g.f() * 6; vec3 p{x, y, w.groundZ(x, y) - .03f}; w.put("bush", p, yaw, 0, 0, {b, uint8_t(b + 6), b}, h / 1.25f, sd); w.put("bush_core", p, yaw, 0, 0, {b, b, b}, h / 1.25f, sd); };
    auto D = [&] { return uint8_t(120 + g.i(70)); }; auto row = [&](float x, float y0, float y1, float step, float h0, float h1, float bare) { for (float y = y0; y < y1; y += step * g.range(.8f, 1.2f)) { bool trunk = false; for (auto& t : w.trees) trunk |= std::fabs(t.p.x - x) < 1 && std::fabs(t.p.y - y) < .75f; if (!trunk && g.f() > bare) put(x + g.range(-.3f, .3f), y, g.range(h0, h1), D()); } };      // loose hedge of low evergreens, taller and thinner north of the last pier
    row(-166.2f, 9.6f, 30.5f, 2.3f, .60f, .95f, .25f); row(-166.2f, -28.5f, -9.2f, 2.3f, .60f, .95f, .25f); row(-166.8f, 32, 73.4f, 1.5f, .8f, 1.7f, .12f); row(-168.4f, 33, 60, 2.2f, 1.2f, 2.1f, .3f);
    garden(w); if (owned(1082350)) { row(-198.0f, 39, 59.6f, 1.5f, .45f, .85f, .15f); row(-198.0f, 67.2f, 95.5f, 1.5f, .45f, .85f, .15f); }
}
}
static Own reg2({}, shrubs, 2);
