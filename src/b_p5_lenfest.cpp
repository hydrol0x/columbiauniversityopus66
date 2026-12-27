// Lenfest Hall, 425 West 121st Street (2003): in the survey a part of the shell of the School of Social Work (BIN 1087901), all of it between x 179.7 and 210.5, y 309.6 and 330.6. A tower of salmon brick over a front of
// yellow brick with a glazed attic of zinc under a flat eave, two storeys of cast stone, the entrance in the corner between the two under a canopy of grey metal and glass.
// Source: the photograph LenfestHall_425W121_ENTRANCE (March 2010). Its camera was solved from the surveyed corners of the house (eleven points, 3 pixels), and every height, bay and joint of the south and west
// sides was read off the planes of the survey with it: cap of the stone 35.85, storeys of 2.905 m, heads of the first windows 38.33, attic 51.2 to 53.0. The attic and the eave seen from the east, and the second yellow part beyond the
// glazed bay: 121stSt_2014. Guesses: the east and north sides, the windows west and in the last bays, everything above the 12th storey, what stands on the roof.
#include "frontkit.h"
#include "metaldoor.h"
#include "wallfit.h"
#include "railkit.h"
#include "lettering.h"
void lenfestHall(World& w, const Building& b); bool lenfestFace(const WallFace& q); bool lenfestRoof(const Building::Surf& s);      // called by area_amsterdam.cpp, which builds the school
using namespace fk;
namespace {
const Tint LSAL{201, 165, 163}, LSALD{193, 135, 122}, LYEL{243, 244, 234}, LCRM{210, 196, 166}, LSTN{205, 196, 178}, LCAP{195, 187, 170}, LZN{138, 150, 162}, LZD{112, 124, 136}, LALU{170, 176, 180}, LGRL{104, 92, 84}, LGLZ{74, 78, 82}, LSEAM{74, 62, 56}, LPINK{216, 200, 192}, LSLAB{188, 184, 174}, LPANE{178, 184, 184};      // LPANE: slightly grey glass; the photograph shows it dark, with the street in it
// the cast stone is a shade lighter than the yellow brick beside it (photograph: 179, 180, 188 against 178, 171, 167), which the sheet of limestone cannot reach
const Mat LBR = M_BRICK_BUFF /* the pale brick is blended half way to its mean by the shader and reads as render from the street */; const float LP = 2.905f, LH1 = 38.33f, LWH = 1.77f, LDROP = .7f, LCAPZ = 35.85f, LB0 = 33.95f, LB1 = 35.53f;      // storey, head of the first windows in brick, their height, drop of the roofs, top of the stone, sill and head of the barred windows
float headOf(int k) { return LH1 + LP * float(k - 1); }
struct Col { float c; bool grille; };

void lfParts(World& w) {
    if (w.proto("lf_sill") >= 0) return;
    part(w, "lf_frame", 2, 40, 420, 0, [](Kit& k, int l) { k.useInst = 1; const float f = .045f; k.bx({-1, 0}, {-1, f}, {-1, 0}, {1, 0}, -.05f, .05f, M_SASH, 12); k.bx({1, -f}, {1, 0}, {-1, 0}, {1, 0}, -.05f, .05f, M_SASH, 12); for (float a : {-1.f, 1.f}) k.bx({-1, f}, {1, -f}, {a, a < 0 ? 0 : -f}, {a, a < 0 ? f : 0}, -.05f, .05f, M_SASH, 3);      // frame round a pane of the lobby, seen from both sides
        if (l < 2) { k.q4({{1, 0}, .05f, {-1, 0}}, {{1, -f}, .05f, {-1, 0}}, {{1, -f}, .05f, {1, 0}}, {{1, 0}, .05f, {1, 0}}, {0, 1, 0}, M_SASH); k.q4({{-1, f}, .05f, {-1, 0}}, {{-1, 0}, .05f, {-1, 0}}, {{-1, 0}, .05f, {1, 0}}, {{-1, f}, .05f, {1, 0}}, {0, 1, 0}, M_SASH); for (float a : {-1.f, 1.f}) k.q4({{1, -f}, .05f, {a, a < 0 ? 0 : -f}}, {{-1, f}, .05f, {a, a < 0 ? 0 : -f}}, {{-1, f}, .05f, {a, a < 0 ? f : 0}}, {{1, -f}, .05f, {a, a < 0 ? f : 0}}, {0, 1, 0}, M_SASH); } });
    // sill, and the rail that stands out before the window where its upper light ends
    part(w, "lf_sill", 2, 45, 420, 0, [](Kit& k, int l) { k.useInst = 1; k.bx({-1, -.04f}, {1, .04f}, {-1, -.065f}, {-1, 0}, -.055f, .14f, M_PAINT); k.bx({-1, -.045f}, {1, .045f}, {.45f, -.035f}, {.45f, .035f}, -.115f, .10f, M_PAINT); if (!l) k.bx({-1, -.045f}, {1, .045f}, {.45f, .035f}, {.45f, .055f}, -.135f, -.095f, M_PAINT); });
    part(w, "lf_grille", 3, 16, 60, 500, [](Kit& k, int l) {
        k.useInst = 0; k.tint = {40, 36, 34}; k.q4({{-1, 0}, -.004f, {-1, 0}}, {{1, 0}, -.004f, {-1, 0}}, {{1, 0}, -.004f, {1, 0}}, {{-1, 0}, -.004f, {1, 0}}, {0, -1, 0}, M_PAINT); k.useInst = 1; k.tint = {255, 255, 255}; const float f = .018f;
        if (l < 2) { k.bx({-1, 0}, {-1, f}, {-1, 0}, {1, 0}, -.016f, .01f, M_PAINT); k.bx({1, -f}, {1, 0}, {-1, 0}, {1, 0}, -.016f, .01f, M_PAINT); k.bx({-1, f}, {1, -f}, {1, -f}, {1, 0}, -.016f, .01f, M_PAINT); k.bx({-1, f}, {1, -f}, {-1, 0}, {-1, f}, -.016f, .01f, M_PAINT); }
        const int n = l == 0 ? 11 : l == 1 ? 6 : 3; for (int q = 0; q < n; q++) { const float a = -1 + 2 * (q + .5f) / n, h = .30f * 2 / n; if (!l) k.q4({{-1, f}, -.012f, {a - h, 0}}, {{1, -f}, -.012f, {a - h, 0}}, {{1, -f}, -.005f, {a + h, 0}}, {{-1, f}, -.005f, {a + h, 0}}, {0, -1, .4f}, M_PAINT); else k.q4({{-1, 0}, -.010f, {a - h, 0}}, {{1, 0}, -.010f, {a - h, 0}}, {{1, 0}, -.010f, {a + h, 0}}, {{-1, 0}, -.010f, {a + h, 0}}, {0, -1, 0}, M_PAINT); } });
    // guard before the windows of the stone storey: five uprights, three rails that run on past them and turn into the wall
    part(w, "lf_bars", 2, 40, 420, 0, [](Kit& k, int l) { k.useInst = 1; const float r = l ? .013f : .010f; for (int q = 0; q < 5; q++) { const float a = -.86f + .43f * q; k.bx({a, -r}, {a, r}, {-1, -.02f}, {1, .02f}, -.112f, -.092f, M_PAINT, l ? 15 : 0); } for (float a : {-.84f, .06f, .86f}) { k.bx({-1, -.11f}, {1, .11f}, {a, -r}, {a, r}, -.092f, -.072f, M_PAINT, l ? 15 : 0); if (!l) for (float s : {-1.f, 1.f}) k.bx({s, s * .11f - r}, {s, s * .11f + r}, {a, -r}, {a, r}, -.092f, .02f, M_PAINT); } });
    // railing of flat bars before a window that reaches to the floor
    part(w, "lf_rail", 2, 45, 420, 0, [](Kit& k, int l) { k.useInst = 1; for (float a : {-1.f, 0.f, 1.f}) k.bx({a, -.018f}, {a, .018f}, {-1, 0}, {1, 0}, -.215f, -.175f, M_PAINT); for (int q = 0; q < 8; q++) { const float a = -.86f + 1.86f * q / 7, r = q == 7 ? .020f : l ? .012f : .009f; k.bx({-1, 0}, {1, 0}, {a, -r}, {a, r}, -.205f, -.185f, M_PAINT, l ? 3 : 0); if (!l) for (float s : {-1.f, 1.f}) k.bx({s, -.008f}, {s, .008f}, {a, -r}, {a, r}, -.19f, .02f, M_PAINT); } });
}
// a strip on the wall at one height, cut where openings are
void strip(Front& F, float x0, float x1, float z0, float z1, float pr, Mat m, Tint t, const std::vector<Op>& o) {
    std::vector<Op> a; for (auto& q : o) if (q.z0 < z1 && q.z1 > z0) a.push_back(q); std::sort(a.begin(), a.end(), [](const Op& p, const Op& q) { return p.x < q.x; }); float x = x0; auto put = [&](float l, float r) { if (r - l > .02f) F.box(l, r, -pr, .01f, z0, z1, m, t, pr < .01f ? 8 | 48 | 3 : 8); };
    for (auto& q : a) { put(x, std::min(x1, q.x - q.hw)); x = std::max(x, q.x + q.hw); } put(x, x1);
}
void windows(Front& F, const std::vector<Op>& o) { for (auto& q : o) { F.win("win_transom", q, .12f, LALU); F.trim("lf_sill", q, {176, 180, 180}); } }
void grilles(Front& F, const std::vector<Col>& C, float hw, float z0, float z1) { for (auto& c : C) if (c.grille) F.put("lf_grille", c.c, 0, (z0 + z1) / 2, hw, (z1 - z0) / 2, LGRL); }
// window to the floor in two lights with a sheet of zinc between them, slab and railing before it
void french(Front& F, float c, float hw, float z0, float z1, bool guard, float y = 0) {
    const Tint fr{196, 202, 208}; if (hw > .8f) { const float p = .15f, h = (hw - p) / 2; F.box(c - p, c + p, y + .07f, y + .2f, z0, z1, M_PAINT, LZN, 8); for (float s : {-1.f, 1.f}) F.win("win_transom", {c + s * (p + h), h, z0, z1}, y + .12f, fr); } else F.win("win_transom", {c, hw, z0, z1}, y + .12f, fr);
    if (guard) { F.box(c - hw - .10f, c + hw + .10f, y - .27f, y + .12f, z0 - .24f, z0, M_PAINT, LZN, 8); F.box(c - hw - .10f, c + hw + .10f, y - .285f, y - .26f, z0 - .05f, z0 + .012f, M_PAINT, LZD, 8); F.put("lf_rail", c, y, z0 + .62f, hw - .02f, .62f, {206, 210, 214}); }
}
void parapetTop(Front& F, float z1, Mat back, Tint tb, float th = .32f, float down = LDROP + .1f, Tint cope = LZN) { const float L = F.len(); F.box(-.05f, L + .05f, -.05f, th, z1 - .10f, z1 + .03f, M_PAINT, cope, 0); F.in(); F.b.tint = tb; F.b.quad({L, th - .02f, z1 - down}, {0, th - .02f, z1 - down}, {0, th - .02f, z1}, {L, th - .02f, z1}, back); F.out(); }

// ---- the tower ----------------------------------------------------------------------------------------------------------------------
enum { SOUTHMAIN = 1, DASH = 2, STONE = 4, BAY = 8 };
void tower(World& w, Front& F, float z0, float z1, const std::vector<Col>& C, int f) {
    const float L = F.len(), hw = .48f; std::vector<Op> o, fb, all; const float zb = f & STONE ? LCAPZ : z0; const float bayL = f & BAY ? 4.30f : L;      // glazed bay and zinc from here on
    for (int k = 1; k < 15; k++) { const float h = headOf(k); if (h > z1 - .9f || h - LWH < zb + .35f) continue; if ((f & SOUTHMAIN) && k == 5) continue; for (auto& c : C) if (c.c + hw < bayL) o.push_back({c.c, hw, h - LWH, h}); }
    if (f & SOUTHMAIN) { const float a = 47.50f, h = 49.95f; fb = {{2.01f, 1.19f, a, h}, {5.685f, 1.205f, a, h}, {8.68f, hw, a, h}}; } all = o; add(all, fb);
    F.wall(0, bayL, zb, z1, all, LBR, LSAL, .18f); windows(F, o); for (auto& q : fb) french(F, q.x, q.hw, q.z0, q.z1, true);
    for (int k = 1; k < 15; k++) { const float s = headOf(k) - LWH; if (headOf(k) > z1 - .9f || s < zb + .5f || (f & SOUTHMAIN && k == 5)) continue; grilles(F, C, .50f, s - .56f, s - .17f); }
    for (int n = 0; n < 8; n++) for (float d : {0.f, .30f}) { const float z = 36.36f + 2 * LP * n - d; if (z > zb + .1f && z < z1 - .4f) strip(F, 0, bayL, z - .011f, z + .011f, .006f, M_PAINT, LSEAM, all); }      // two open joints under every second floor
    if (zb < 48 && z1 > 60) { strip(F, 0, L, 50.92f, 51.075f, .055f, M_PALESTONE, LCRM, all); const bool S = f & SOUTHMAIN; strip(F, 0, L, 49.0f, 49.24f, .007f, M_PALESTONE, LCRM, all);
        if (f & DASH) for (int k = 1; k < 5; k++) { const float z = headOf(k) - 1.13f; for (vec2 r : S ? std::vector<vec2>{{0, .75f}, {3.40f, 4.25f}, {7.05f, 7.98f}} : std::vector<vec2>{{L - .85f, L}}) strip(F, r.x, r.y, z, z + .25f, .007f, M_PALESTONE, LCRM, all); } }      // short dashes of cast stone between the windows
    if (f & BAY) {      // glass and zinc beside the salmon brick
        F.box(bayL - .02f, bayL + .05f, -.10f, .1f, z0, 78.4f, M_PAINT, LZN, 8); std::vector<Op> g, v; for (int k = 7; k < 15; k++) { g.push_back({bayL + .78f, .66f, headOf(k) - 2.25f, headOf(k) + .1f}); v.push_back({7.75f, .42f, headOf(k) - LWH, headOf(k)}); } std::vector<Op> a = g; add(a, v); F.wall(bayL, L, z0, z1, a, M_PAINT, LZN, .1f); for (auto& q : g) F.win("win_transom", q, .10f, {196, 202, 208}); for (auto& q : v) F.win("win_transom", q, .10f, LALU);
        for (float x : {bayL + 1.62f, 6.55f, 8.95f}) F.box(x - .012f, x + .012f, -.022f, .01f, z0, z1, M_PAINT, LZD, 8); for (int k = 7; k < 15; k++) strip(F, bayL, L, headOf(k) + .36f, headOf(k) + .39f, .012f, M_PAINT, LZD, {}); }
    if (f & STONE) {      // cast stone, two storeys high
        std::vector<Op> s; for (auto& c : C) s.push_back({c.c, .49f, LB0, LB1}); std::vector<Op> t = s; if (f & SOUTHMAIN) { t.push_back({3.775f, 2.775f, 30.2f, 32.72f}); t.push_back({8.125f, 1.575f, 30.10f, 32.72f}); } F.wall(0, L, z0, 35.58f, t, M_PALESTONE, LSTN, .2f); F.box(-.03f, L + .03f, -.05f, .02f, 35.58f, LCAPZ, M_PALESTONE, LCAP, 8);
        for (auto& q : s) { F.win("win_dh", q, .13f, LALU); F.put("lf_bars", q.x, 0, (q.z0 + q.z1) / 2, q.hw, (q.z1 - q.z0) / 2, {186, 190, 192}); F.box(q.x - .54f, q.x + .54f, -.05f, .12f, LB0 - .07f, LB0, M_PALESTONE, LCAP, 8); } grilles(F, C, .52f, 33.30f, 33.66f);
        for (float z : {34.75f, 34.52f, 33.78f}) strip(F, 0, L, z - .010f, z + .010f, .006f, M_PAINT, {120, 110, 98}, t); }
    parapetTop(F, z1, LBR, LSALD); if (z0 < 60) F.aged(o, z1, .32f, {150, 118, 104});
}

// ---- the yellow front ---------------------------------------------------------------------------------------------------------------
// flat eave of sheet metal that rises outwards from the parapet; the ends of its outer and its inner edge along the wall
void eave(Front& F, float ao, float ai, float co, float ci) {
    const float yo = -.55f, yi = .45f, zo = 54.74f, zi = 54.36f, t = .075f; MeshBuilder& b = F.b; F.in(); b.tint = {178, 186, 190}; b.quad({ai, yi, zi}, {ci, yi, zi}, {co, yo, zo}, {ao, yo, zo}, M_PAINT); b.tint = LZN; b.quad({ao, yo, zo + t}, {co, yo, zo + t}, {ci, yi, zi + t}, {ai, yi, zi + t}, M_PAINT); b.tint = LZD; b.quad({ao, yo, zo}, {co, yo, zo}, {co, yo, zo + t}, {ao, yo, zo + t}, M_PAINT); b.quad({ci, yi, zi}, {ai, yi, zi}, {ai, yi, zi + t}, {ci, yi, zi + t}, M_PAINT);
    b.quad({ai, yi, zi}, {ao, yo, zo}, {ao, yo, zo + t}, {ai, yi, zi + t}, M_PAINT); b.quad({co, yo, zo}, {ci, yi, zi}, {ci, yi, zi + t}, {co, yo, zo + t}, M_PAINT); F.out();
}
void yellow(World& w, Front& F, float z0, const std::vector<Col>& C, const std::vector<float>& attic, float bay0, float bay1, float zinc /* the joint of zinc against the tower, from the left end */, int side) {
    const float L = F.len(), hw = .46f, ZC = 51.02f, ZA = 51.2f; const bool bay = bay1 > bay0; std::vector<Op> br, st, hole; if (bay) hole.push_back({(bay0 + bay1) / 2, (bay1 - bay0) / 2, 33.15f, ZA}); if (zinc > 0) hole.push_back({zinc / 2, zinc / 2, 33.15f, ZA});
    for (auto& c : C) { for (int k = 1; k < 6; k++) br.push_back({c.c, side == 3 ? .53f : hw, headOf(k) - LWH, headOf(k)}); st.push_back({c.c, side == 3 ? .53f : hw, LB0, LB1}); } std::vector<Op> a = br, s = st; add(a, hole); add(s, hole);
    F.wall(0, L, LCAPZ, ZC, a, LBR, LYEL, .16f); windows(F, br); F.wall(0, L, 33.15f, 35.58f, s, M_PALESTONE, LSTN, .2f); strip(F, -.03f, L + .03f, 35.58f, LCAPZ, .05f, M_PALESTONE, LCAP, hole); strip(F, -.04f, L + .04f, ZC, ZA, .08f, M_PALESTONE, LCAP, hole);
    for (auto& q : st) { F.win("win_dh", q, .13f, LALU); F.put("lf_bars", q.x, 0, (q.z0 + q.z1) / 2, q.hw, (q.z1 - q.z0) / 2, {186, 190, 192}); F.box(q.x - q.hw - .05f, q.x + q.hw + .05f, -.05f, .12f, LB0 - .07f, LB0, M_PALESTONE, LCAP, 8); } grilles(F, C, .52f, 33.29f, 33.66f);
    for (float z : {34.75f, 34.52f, 33.78f, 33.70f}) strip(F, 0, L, z - .010f, z + .010f, .006f, M_PAINT, {120, 110, 98}, s);
    for (int k = 1; k < 6; k++) { const float h = headOf(k); strip(F, 0, L, h + .18f, h + .204f, .006f, M_PAINT, {92, 80, 62}, a); strip(F, 0, L, h - 1.05f, h - .85f, .005f, LBR, {251, 247, 226}, a); if (k > 1) grilles(F, C, .52f, h - LWH - .56f, h - LWH - .17f); } grilles(F, C, .52f, 35.99f, 36.40f); grilles(F, C, .52f, 50.38f, 50.80f);
    for (auto& c : C) { const float x = c.c - hw - .02f; if (!c.grille && x > .3f) for (int k = 1; k < 6; k++) strip(F, x - .16f - .008f, x - .16f + .008f, headOf(k) - LP + .22f, headOf(k) + .18f, .006f, M_PAINT, {150, 130, 98}, a); }      // upright joints between the pairs
    F.aged(br, ZC, .26f, {168, 146, 112});
    if (zinc > 0) { F.wall(0, zinc, 32.7f, ZA, {}, M_PAINT, LZN, 0, .12f); for (int k = 0; k < 7; k++) F.box(0, zinc, .095f, .13f, headOf(k) - .02f, headOf(k) + .015f, M_PAINT, LZD, 8 | 3); }
    if (bay) { std::vector<Op> v; const float c = (bay0 + bay1) / 2, h = (bay1 - bay0) / 2 - .06f, y = .15f; for (int k = 1; k < 6; k++) v.push_back({c, h, headOf(k) - (k & 1 ? 2.42f : 2.20f), headOf(k) - .10f}); v.push_back({c, h, 33.55f, 35.25f}); F.wall(bay0, bay1, 33.15f, ZA, v, M_PAINT, LZN, .08f, y); for (int k = 1; k < 6; k++) french(F, c, h, v[size_t(k - 1)].z0, v[size_t(k - 1)].z1, k & 1, y); french(F, c, h, 33.55f, 35.25f, false, y); for (float e : {-1.f, 1.f}) F.put("lf_bars", c + e * (h + .15f) / 2, y, 34.4f, (h - .15f) / 2, .85f, {186, 190, 192}); }
    // the attic: windows in sheets of zinc with standing seams, a double moulding, the parapet in panels and the eave
    std::vector<Op> t = row(attic, side == 3 ? .47f : .44f, 51.24f, 52.86f); F.wall(0, L, ZA, 53.0f, t, M_PAINT, LZN, .09f); for (auto& q : t) F.win("win_transom", q, .09f, {204, 210, 214}); for (float x = .28f; x < L; x += .46f) { bool ok = true; for (auto& q : t) if (std::fabs(q.x - x) < q.hw + .05f) ok = false; if (ok) F.box(x - .008f, x + .008f, -.026f, .01f, ZA, 53.0f, M_PAINT, LZD, 8 | 48); }
    F.box(-.17f, L + .17f, -.17f, .05f, 53.0f, 53.20f, M_PAINT, LZN, 8); F.box(-.09f, L + .09f, -.09f, .05f, 53.20f, 53.31f, M_PAINT, LZD, 8); F.box(-.20f, L + .20f, -.20f, .05f, 53.31f, 53.52f, M_PAINT, LZN, 8);
    std::vector<vec2> R; const float g0 = bay0 + .32f, g1 = bay1 - .41f; if (bay) R = {{0, g0}, {g1, L}}; else R = {{0, L}}; for (vec2 r : R) { F.wall(r.x, r.y, 53.52f, 54.50f, {}, M_PAINT, LZN, 0); F.in(); w.st.tint = LZD; w.st.quad({r.y, .30f, 52.2f}, {r.x, .30f, 52.2f}, {r.x, .30f, 54.42f}, {r.y, .30f, 54.42f}, M_PAINT); for (float x : {r.x, r.y}) if (x > .1f && x < L - .1f) { if (x == r.y) w.st.quad({x, 0, 52.2f}, {x, .30f, 52.2f}, {x, .30f, 54.45f}, {x, 0, 54.45f}, M_PAINT); else w.st.quad({x, .30f, 52.2f}, {x, 0, 52.2f}, {x, 0, 54.45f}, {x, .30f, 54.45f}, M_PAINT); } F.out(); const int n = std::max(1, int((r.y - r.x) / 1.16f + .5f)); for (int k = 1; k < n; k++) { const float x = r.x + (r.y - r.x) * k / n; F.box(x - .02f, x + .02f, -.045f, .01f, 53.52f, 54.44f, M_PAINT, {170, 180, 190}, 8 | 48); } }
    if (bay) { F.box(g0, g1, -.02f, .30f, 53.5f, 53.62f, M_PAINT, LZD, 0); F.in(); w.st.tint = LZD; w.st.quad({g1, .28f, 52.2f}, {g0, .28f, 52.2f}, {g0, .28f, 53.55f}, {g1, .28f, 53.55f}, M_PAINT); F.out(); F.put("lf_rail", (g0 + g1) / 2, .20f, 54.05f, (g1 - g0) / 2, .43f, {200, 204, 208}); }
    if (side == 0) { eave(F, -.55f, .45f, g0 + .1f, g0 + .1f); eave(F, g1 - .1f, g1 - .1f, L + .55f, L - .45f); } else if (side == 3) eave(F, 0, 0, L + .55f, L - .45f); else eave(F, -.55f, .45f, L, L);
    // foot: ledge, band of louvres, polished granite in slabs
    if (side != 3) F.box(0, L, -.16f, .02f, 32.92f, 33.15f, M_PALESTONE, LCAP, 8);      // not over the entrance: the canopy closes against the wall there
}
void plinth(World& w, Front& F, float x0, float x1, float z0, int seed) {      // slabs of about 1.25 m, three courses, 20 cm before the wall
    const int n = std::max(1, int((x1 - x0) / 1.25f + .5f)); for (int k = 0; k < n; k++) { const float a = x0 + (x1 - x0) * k / n, c = x0 + (x1 - x0) * (k + 1) / n, g = std::min(F.ground(a, -.4f), F.ground(c, -.4f)) - .45f; const Tint t = mas::vary(LPINK, uint32_t(seed + k * 7), .09f); struct Q { float a, c; }; for (Q q : {Q{std::max(z0, g), 31.465f}, Q{31.485f, 31.665f}, Q{31.685f, 32.27f}}) if (q.c > q.a) F.box(a + .003f, c - .003f, -.20f, .02f, q.a, q.c, M_GRANITE_PALE, t, 8); F.box(a + (k ? 0 : .012f), c - (k + 1 < n ? 0 : .012f), -.19f, .02f, std::max(z0, g), 32.26f, M_GRANITE_PALE, {96, 88, 84}, 8); }
}
// ---- the entrance -------------------------------------------------------------------------------------------------------------------
float rampZ(float x) { return 29.61f + .0935f * (x - 181.0f); }      // the way in climbs with the street behind its wall
// clear glass in a dark frame: the lobby behind it is really there
void pane(Front& F, float x0, float x1, float z0, float z1, float y) { F.trim("lf_frame", {(x0 + x1) / 2, (x1 - x0) / 2, z0, z1}, LGLZ, y); const float e = .042f; md::clearPane(F.w, F.at(0, 0, 0), F.f.yaw, x0 + e, x1 - e, z0 + e, z1 - e, y, LPANE, true); }
// The lobby: the glazed corner with the guard's desk opposite the door, and the hall behind it. Its surfaces carry their own light (as in b_fairchild.cpp). What stands in it is a guess, the photograph shows only dark glass
struct Lobby {
    MeshBuilder& m; std::vector<vec4> lamps;
    void lit(size_t v0) { for (size_t i = v0; i < m.v.size(); i++) { auto& v = m.v[i]; const vec3 n = unpackN(v.n); float e = .010f; for (vec4 l : lamps) { const vec3 d = vec3{l.x, l.y, l.z} - v.p; const float r2 = dot(d, d); e += l.w * std::max(.12f, dot(d, n) / std::sqrt(r2 + .01f)) / (r2 + .8f); } v.ex[0] = uint8_t(255 * std::sqrt(clampf(1 - std::exp(-e), 0, 1))); v.ex[1] = uint8_t(255 * std::sqrt(.03f)); v.ex[2] = v.ex[3] = 0; } }
    void quad(vec3 a, vec3 b, vec3 c, vec3 d, Tint t, float cell = .8f) { const size_t v0 = m.v.size(); m.frame({0, 0, 0}); m.tint = t; const int nu = std::max(1, int(length(b - a) / cell + .5f)), nv = std::max(1, int(length(d - a) / cell + .5f)); auto P = [&](int i, int j) { const float u = float(i) / nu, q = float(j) / nv; return mix(mix(a, b, u), mix(d, c, u), q); }; for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) m.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), M_SASH); m.tint = {}; lit(v0); roomSkin(m, v0); }
    void box(vec3 a, vec3 b, Tint t, int skip = 16) { const size_t v0 = m.v.size(); m.frame({0, 0, 0}); m.tint = t; m.box(a, b, M_SASH, skip); m.tint = {}; lit(v0); }
    void glow(vec3 a, vec3 b, Tint t = {255, 240, 214}) { const size_t v0 = m.v.size(); m.frame({0, 0, 0}); m.tint = t; m.box(a, b, M_SASH, 0); m.tint = {}; for (size_t i = v0; i < m.v.size(); i++) { auto& v = m.v[i]; v.ex[0] = 170; v.ex[1] = 0; v.ex[2] = 0; v.ex[3] = 255; } }
};
void lobby(World& w) {
    const float f = 30.20f, c = 32.70f, X0 = 181.10f, XC = 186.61f, X1 = 189.57f, Y0 = 310.52f, YH = 314.07f, Y1 = 319.0f; const Tint FLR{186, 180, 168}, CEI{214, 212, 204}, WAL{208, 200, 184}, OAK{150, 108, 70}, OAKD{104, 74, 48}, STL{150, 152, 152}, DRK{44, 44, 46};
    Lobby R{w.st, {}}; for (vec2 p : {vec2{187.4f, 311.2f}, vec2{187.4f, 312.9f}, vec2{188.9f, 312.0f}, vec2{182.8f, 316.0f}, vec2{185.2f, 316.0f}, vec2{187.6f, 316.0f}}) R.lamps.push_back({p.x, p.y, c - .25f, .30f});
    // floor, ceiling, walls; the hall lies behind the wall of the tower, the corner before it
    R.quad({XC, Y0, f}, {X1, Y0, f}, {X1, YH, f}, {XC, YH, f}, FLR); R.quad({XC, YH, c}, {X1, YH, c}, {X1, Y0, c}, {XC, Y0, c}, CEI); R.quad({X1, YH, f}, {X1, Y0, f}, {X1, Y0, c}, {X1, YH, c}, WAL);
    R.quad({X0, YH, f}, {X1, YH, f}, {X1, Y1, f}, {X0, Y1, f}, FLR); R.quad({X0, Y1, c}, {X1, Y1, c}, {X1, YH, c}, {X0, YH, c}, CEI); R.quad({X0, Y1, f}, {X1, Y1, f}, {X1, Y1, c}, {X0, Y1, c}, WAL); R.quad({X0, YH, f}, {X0, Y1, f}, {X0, Y1, c}, {X0, YH, c}, WAL); R.quad({X1, Y1, f}, {X1, YH, f}, {X1, YH, c}, {X1, Y1, c}, WAL);
    R.box({X0, YH - .10f, f}, {186.45f, YH + .02f, f + .07f}, DRK); R.box({186.47f, 313.80f, f}, {186.63f, YH + .03f, c}, STL, 48);      // sill under the glass of the hall, post between hall and corner
    R.box({X1 - .015f, Y0, f}, {X1, Y1, f + .11f}, DRK, 18); R.box({X0, Y1 - .015f, f}, {X1, Y1, f + .11f}, DRK, 24);      // skirting
    // panel of oak in upright boards behind the desk, with a strip of light over it and two framed sheets beside it
    for (int k = 0; k < 9; k++) { const float y = 311.05f + .235f * k; R.box({X1 - .035f, y + .004f, f + .11f}, {X1, y + .231f, f + 2.18f}, mas::vary(OAK, uint32_t(k + 3), .10f), 18); } R.box({X1 - .09f, 311.05f, f + 2.18f}, {X1, 313.165f, f + 2.23f}, STL, 2); R.glow({X1 - .075f, 311.10f, f + 2.232f}, {X1 - .035f, 313.12f, f + 2.250f});
    R.box({X1 - .03f, 313.36f, f + 1.15f}, {X1, 313.84f, f + 1.80f}, DRK, 2); R.box({X1 - .034f, 313.40f, f + 1.19f}, {X1 - .02f, 313.80f, f + 1.76f}, {204, 202, 192}, 2); R.box({X1 - .036f, 313.46f, f + 1.40f}, {X1 - .02f, 313.74f, f + 1.68f}, {92, 122, 140}, 2);
    // the desk: oak front, pale top, screen, lamp, a chair behind it
    R.box({187.98f, 311.15f, f + .08f}, {188.52f, 313.05f, f + 1.04f}, OAK); R.box({188.02f, 311.19f, f}, {188.50f, 313.01f, f + .08f}, DRK); for (int k = 1; k < 5; k++) R.box({187.974f, 311.15f + .38f * k - .004f, f + .08f}, {187.99f, 311.15f + .38f * k + .004f, f + 1.04f}, OAKD, 2); R.box({187.94f, 311.10f, f + 1.04f}, {188.58f, 313.10f, f + 1.08f}, {216, 212, 202}, 0);
    R.box({188.28f, 312.30f, f + 1.18f}, {188.31f, 312.80f, f + 1.50f}, DRK, 0); R.box({188.28f, 312.52f, f + 1.08f}, {188.31f, 312.58f, f + 1.18f}, DRK); R.box({188.22f, 312.42f, f + 1.08f}, {188.40f, 312.68f, f + 1.09f}, DRK); R.box({188.24f, 311.40f, f + 1.08f}, {188.36f, 311.52f, f + 1.10f}, DRK); R.box({188.29f, 311.45f, f + 1.10f}, {188.31f, 311.47f, f + 1.38f}, STL); R.glow({188.20f, 311.36f, f + 1.38f}, {188.40f, 311.56f, f + 1.52f}, {255, 226, 178});
    R.box({188.86f, 312.05f, f + .44f}, {189.30f, 312.50f, f + .52f}, DRK, 0); R.box({189.26f, 312.05f, f + .55f}, {189.32f, 312.50f, f + 1.22f}, DRK, 0); R.box({189.05f, 312.25f, f}, {189.10f, 312.30f, f + .44f}, STL);
    R.box({188.62f, Y0, f - .3f}, {X1, 311.02f, f + .46f}, STL); R.box({188.60f, Y0, f + .46f}, {X1, 311.04f, f + .49f}, {216, 212, 202}, 0); for (int k = 0; k < 9; k++) R.box({188.70f + .09f * k, 311.018f, f + .08f}, {188.74f + .09f * k, 311.026f, f + .40f}, DRK);      // casing of the heating in the corner, where the ground of the street stands highest
    R.box({186.75f, 311.15f, f}, {187.75f, 312.75f, f + .012f}, {52, 52, 54});      // mat inside the door
    // the hall: two lifts, a call plate, a bench, a plant, a notice board
    for (float x : {183.0f, 184.75f}) { R.box({x - .56f, Y1 - .05f, f}, {x + .56f, Y1, f + 2.16f}, STL, 24); R.box({x - .48f, Y1 - .056f, f}, {x + .48f, Y1 - .02f, f + 2.08f}, {118, 120, 121}, 24); R.box({x - .004f, Y1 - .060f, f}, {x + .004f, Y1 - .03f, f + 2.08f}, DRK, 24); R.glow({x - .10f, Y1 - .062f, f + 2.20f}, {x + .10f, Y1 - .02f, f + 2.27f}, {255, 196, 130}); } R.box({183.82f, Y1 - .02f, f + 1.0f}, {183.93f, Y1, f + 1.24f}, STL, 8);
    R.box({186.2f, Y1 - .03f, f + 1.0f}, {187.7f, Y1, f + 1.9f}, OAKD, 8); R.box({186.25f, Y1 - .034f, f + 1.05f}, {187.65f, Y1 - .02f, f + 1.85f}, {164, 132, 92}, 8); Rng g(425); for (int k = 0; k < 7; k++) { const float x = 186.34f + .185f * k, z = f + 1.12f + .32f * float(k % 2) + g.range(0, .06f); R.box({x, Y1 - .038f, z}, {x + .15f, Y1 - .03f, z + .21f}, k % 3 ? Tint{214, 212, 204} : Tint{196, 184, 140}, 8); }
    R.box({186.1f, Y1 - .50f, f + .40f}, {187.8f, Y1 - .08f, f + .46f}, OAK, 0); for (float x : {186.25f, 187.60f}) R.box({x, Y1 - .46f, f}, {x + .06f, Y1 - .12f, f + .40f}, DRK);
    // round lamps in the ceiling, each a ring and a disc
    { MeshBuilder& m = w.st; for (vec4 l : R.lamps) { const size_t v0 = m.v.size(); m.frame({0, 0, 0}); m.tint = {255, 244, 224}; m.lathe({{0, c - .012f}, {.11f, c - .012f}}, 14, {l.x, l.y, 0}, M_SASH); for (size_t i = v0; i < m.v.size(); i++) { auto& v = m.v[i]; v.ex[0] = 170; v.ex[1] = 0; v.ex[2] = 0; v.ex[3] = 255; } const size_t v1 = m.v.size(); m.tint = STL; m.lathe({{.11f, c - .014f}, {.14f, c - .012f}, {.14f, c}}, 14, {l.x, l.y, 0}, M_SASH); m.tint = {}; R.lit(v1); } }
    light(w, {187.6f, 311.8f, 32.3f}, WARM, 900, 7); w.lights.back().from = .30f; light(w, {185.0f, 316.0f, 32.3f}, WARM, 900, 7); w.lights.back().from = .30f;
}
void entrance(World& w) {
    MeshBuilder& m = w.st; const float X1 = 186.55f, YS = 310.46f, YT = 313.87f, XE = 189.59f, ZT = 32.21f, ZS = 32.74f, YF = 309.47f; auto at0 = [&] { m.frame({0, 0, 0}); };
    { Front T(w, {180.0f, YT}, {189.6f, YT}, 40); const float M[5] = {1.0f, 2.34f, 3.72f, 5.10f, 6.55f}; for (int k = 0; k < 4; k++) { pane(T, M[k], M[k + 1], 30.2f, ZT, .14f); pane(T, M[k], M[k + 1], ZT, ZS, .14f); } }
    { Front G(w, {X1, YT}, {X1, YS}, 40); const float zf = rampZ(X1), L = G.len(), a = .93f, c = 2.79f; pane(G, 0, a, zf + .08f, ZT, 0); pane(G, c, L, zf + .08f, ZT, 0); pane(G, 0, a, ZT, ZS, 0); pane(G, a, c, ZT, ZS, 0); pane(G, c, L, ZT, ZS, 0); for (vec2 r : {vec2{-.02f, a}, vec2{c, L + .05f}}) G.box(r.x, r.y, -.05f, .12f, 28.6f, zf + .08f, M_CONCRETE, {150, 146, 138}, 16); G.box(a, c, .0f, .12f, 28.6f, zf + .008f, M_CONCRETE, {150, 146, 138}, 16);
      for (float x : {a, c}) G.box(x - .035f, x + .035f, -.06f, .09f, zf + .08f, ZT, M_SASH, LGLZ, 48);
      md::Spec d; d.name = "lf_entrance"; d.w = c - a - .20f; d.h = ZT - zf - .015f - .07f; d.frame = .06f; d.stile = .10f; d.tint = {84, 88, 92}; d.ware = md::LONG; d.hz = 1.08f; d.glass = LPANE; d.rows = {{.24f, d.h - .11f, dk::HOLE}}; md::put(w, d, G.at((a + c) / 2, 0, zf + .010f), G.f.yaw); }
    { Front G(w, {X1, YS}, {XE, YS}, 40); const float L = G.len(), u = 1.62f; pane(G, 0, u, 30.36f, ZT, 0); pane(G, u, L, 30.42f, ZT, 0); pane(G, 0, u, ZT, ZS, 0); pane(G, u, L, ZT, ZS, 0); G.box(0, u, -.05f, .12f, 28.6f, 30.36f, M_CONCRETE, {150, 146, 138}, 16); G.box(u, L, -.05f, .12f, 28.6f, 30.42f, M_CONCRETE, {150, 146, 138}, 16); }
    boxW(w, {X1 - .075f, YS - .075f, 28.8f}, {X1 + .075f, YS + .075f, 32.76f}, M_PAINT, {96, 100, 104}, 48);
    lobby(w);
    // the sloping floor in slabs, its edge towards the lower yard
    at0(); for (int k = 0; k < 6; k++) { const float a = 181.0f + 8.55f * k / 6, c = 181.0f + 8.55f * (k + 1) / 6; const float y1 = a > X1 - .1f ? YS : YT, y0 = a < 182.6f ? 309.22f : YF; for (int j = 0; j < 4; j++) { const float p = mixf(y0, y1, j / 4.f), q = mixf(y0, y1, (j + 1) / 4.f); m.tint = mas::vary(LSLAB, uint32_t(k * 5 + j * 11), .05f); m.quad({a + .003f, p + .003f, rampZ(a)}, {c - .003f, p + .003f, rampZ(c)}, {c - .003f, q - .003f, rampZ(c)}, {a + .003f, q - .003f, rampZ(a)}, M_SLAB); } m.tint = {70, 68, 64}; m.quad({a, y0, rampZ(a) - .006f}, {c, y0, rampZ(c) - .006f}, {c, y1, rampZ(c) - .006f}, {a, y1, rampZ(a) - .006f}, M_CONCRETE); }
    m.tint = {170, 164, 152}; m.quad({181.0f, YT, 28.4f}, {181.0f, 309.22f, 28.4f}, {181.0f, 309.22f, rampZ(181.0f)}, {181.0f, YT, rampZ(181.0f)}, M_CONCRETE); m.quad({181.0f, 309.22f, 28.8f}, {182.84f, 309.22f, 28.8f}, {182.84f, 309.22f, rampZ(182.84f)}, {181.0f, 309.22f, rampZ(181.0f)}, M_CONCRETE);
    // the wall along the pavement
    for (int k = 0; k < 5; k++) { const float a = 182.83f + 6.56f * k / 5, c = 182.83f + 6.56f * (k + 1) / 5, g = w.groundZ(a, 309.1f) - .45f; const Tint t = mas::vary(LPINK, uint32_t(400 + k * 7), .09f); boxW(w, {a + (k ? .003f : 0), 309.22f, g}, {c - .003f, 309.47f, 30.66f}, M_GRANITE_PALE, t, 16); boxW(w, {a + (k ? .002f : -.015f), 309.205f, 30.663f}, {c - .002f, 309.485f, 30.72f}, M_GRANITE_PALE, mas::vary({222, 208, 200}, uint32_t(500 + k), .06f), 0); }
    // canopy: two bands of sheet metal round a frame of flat beams with glass between them, hung from the wall
    const float cx0 = 181.0f, cx1 = 189.58f, cy0 = 308.95f, z0 = 32.76f, zm = 33.09f, zt = 33.28f; const Tint A{140, 141, 140}, AC{160, 160, 157}, AD{108, 109, 109}, AJ{66, 66, 65};
    boxW(w, {cx0, cy0 + .03f, z0}, {cx1, cy0 + .13f, zm}, M_PAINT, A); boxW(w, {cx0 - .03f, cy0 - .03f, zm}, {cx1, cy0 + .16f, zt}, M_PAINT, AC); boxW(w, {cx0 + .03f, cy0 + .03f, z0}, {cx0 + .13f, YT, zm}, M_PAINT, A, 8); boxW(w, {cx0 - .03f, cy0 - .03f, zm}, {cx0 + .16f, YT, zt}, M_PAINT, AC, 8); boxW(w, {cx1 - .1f, cy0 + .03f, z0}, {cx1, YT, zm + .1f}, M_PAINT, A, 8); boxW(w, {cx0, YT - .14f, z0}, {cx1, YT, zt - .02f}, M_PAINT, AD, 8);
    for (float x : {182.10f, 183.55f, 185.0f, 186.45f, 187.95f}) boxW(w, {x - .075f, cy0 + .1f, z0 + .05f}, {x + .075f, YT, zm + .02f}, M_PAINT, A, 12); for (float y : {310.5f, 312.1f}) boxW(w, {cx0 + .1f, y - .03f, z0 + .16f}, {cx1 - .1f, y + .03f, zm + .02f}, M_PAINT, AD, 3); boxW(w, {cx0 + .12f, cy0 + .12f, zm + .02f}, {cx1 - .08f, YT - .1f, zm + .045f}, M_FROST, {196, 206, 210}, 15);
    // joints of the sheets: one under the cap, one below the letters, upright ones from bracket to bracket (their places are a guess)
    for (float z : {z0 + .038f, zm - .012f}) { boxW(w, {cx0 + .03f, cy0 + .026f, z - .004f}, {cx1, cy0 + .031f, z + .004f}, M_PAINT, AJ, 8); boxW(w, {cx0 + .026f, cy0 + .03f, z - .004f}, {cx0 + .031f, YT, z + .004f}, M_PAINT, AJ, 2); }
    for (float x : {183.14f, 185.29f, 187.43f}) { boxW(w, {x - .003f, cy0 + .026f, z0}, {x + .003f, cy0 + .031f, zm}, M_PAINT, AJ, 8); boxW(w, {x - .003f, cy0 - .034f, zm}, {x + .003f, cy0 - .029f, zt}, M_PAINT, AJ, 8); } for (float y : {310.6f, 312.2f}) { boxW(w, {cx0 + .026f, y - .003f, z0}, {cx0 + .031f, y + .003f, zm}, M_PAINT, AJ, 2); boxW(w, {cx0 - .034f, y - .003f, zm}, {cx0 - .029f, y + .003f, zt}, M_PAINT, AJ, 2); }
    at0(); for (float x : {182.25f, 185.09f, 187.90f}) { m.tint = {172, 173, 172}; m.cyl({x, YT - .10f, 35.40f}, {x, cy0 + .34f, zt + .04f}, .012f, .012f, 6, M_PAINT, false); m.box({x - .045f, YT - .02f, 35.28f}, {x + .045f, YT, 35.56f}, M_PAINT, 8); m.box({x - .008f, YT - .15f, 35.34f}, {x + .008f, YT, 35.50f}, M_PAINT, 8); m.box({x - .008f, cy0 + .26f, zt - .02f}, {x + .008f, cy0 + .44f, zt + .09f}, M_PAINT, 16); } m.tint = {};
    { Front C(w, {cx0, cy0 + .03f}, {cx1, cy0 + .03f}, 40); C.in(); Type t; t.face = T_ROMAN; t.cap = .205f; t.ink = {148, 149, 148}; t.m = M_PAINT; t.cut = RAISED; t.depth = .028f; t.fit = 5.33f; t.align = -1; type(m, ahead(.33f, -.001f, 32.815f), "LENFEST HALL", t); C.out(); }
    for (float x : {183.0f, 185.7f}) { light(w, {x, 311.4f, 32.55f}, WARM, 700, 8); w.lights.back().from = .30f; }
    // tub with an evergreen at the foot of the glass, and the iron fence that closes the yard to the west
    at0(); { const float x = 181.75f, y = 313.0f, z = rampZ(x); m.tint = {120, 112, 104}; m.lathe({{.20f, z - .02f}, {.24f, z}, {.31f, z + .40f}, {.33f, z + .42f}, {.33f, z + .46f}, {.28f, z + .46f}, {.27f, z + .40f}, {0, z + .40f}}, 16, {x, y, 0}, M_CONCRETE); plant(w, "yew", x, y, .42f, .62f, {}, z + .38f); }
    rk::Rail r = rk::iron(.13f, .018f); r.h = 1.72f; r.mids = {.12f, 1.42f}; r.barLo = .06f; r.barHi = 1.84f; std::vector<vec3> ln; for (float x = 176.85f; x < 180.95f; x += 1.02f) ln.push_back({x, 309.32f, w.groundZ(x, 309.32f)}); rk::rail(w, ln, r); rk::rail(w, {{180.93f, 309.32f, w.groundZ(180.93f, 309.32f)}, {180.93f, 312.9f, rampZ(181.0f) - .10f}}, r);
    for (vec2 p : {vec2{176.85f, 309.32f}, vec2{178.15f, 309.32f}, vec2{179.45f, 309.32f}, vec2{180.93f, 309.32f}}) { const float g = w.groundZ(p.x, p.y); boxW(w, {p.x - .035f, p.y - .035f, g - .1f}, {p.x + .035f, p.y + .035f, g + 2.12f}, M_SASH, {34, 35, 38}, 16); boxW(w, {p.x - .05f, p.y - .05f, g + 2.12f}, {p.x + .05f, p.y + .05f, g + 2.16f}, M_SASH, {34, 35, 38}); }
}
}
bool lenfestRoof(const Building::Surf& s) { if (s.t == 'G' || s.p.empty()) return false; for (auto& p : s.p) if (p.x < 179.7f || p.y > 330.75f || p.y < 309.4f) return false; return true; }      // true for its walls as well
bool lenfestFace(const WallFace& q) { for (float u : {0.f, q.f.len}) { const vec3 p = fp(q.f, u, 0, 0); if (p.x < 179.7f || p.y > 330.75f || p.y < 309.4f) return false; } return true; }
void lenfestHall(World& w, const Building& whole) {
    fk::Count cn(w, "Lenfest Hall"); lfParts(w); MeshBuilder& m = w.st; Building b = whole; b.surf.clear(); for (auto& s : whole.surf) if (lenfestRoof(s)) b.surf.push_back(s);
    for (auto& s : b.surf) if (s.t == 'R') { auto p = s.p; for (auto& q : p) q.z -= LDROP; m.frame({0, 0, 0}); m.tint = {150, 148, 142}; m.poly(p, M_CITYROOF); } m.tint = {}; roofKit(w, b, LDROP, 40);
    for (auto& q : facesDown(b, LDROP)) {
        Front F(w, q); const float L = F.len(); const int s = sideOf(q.f); const vec3 c = F.at(L / 2, 0, 0); if (L < .05f) continue; const float g = std::min({F.ground(0), F.ground(L), F.ground(L / 2)}) - .6f, z0 = q.z0 < 30 ? std::max(q.z0, g) : q.z0;
        if (q.z1 < 60) {      // the front of six storeys
            if (s == 0 && L > 15) { yellow(w, F, z0, {{1.68f, true}, {3.02f, false}, {5.15f, true}, {7.28f, true}, {12.0f, true}, {13.75f, true}, {15.75f, true}, {17.1f, false}, {19.4f, true}}, {1.26f, 2.65f, 4.94f, 7.09f, 8.61f, 10.28f, 11.68f, 13.6f, 15.5f, 17.3f, 19.45f}, 8.28f, 10.86f, 0, 0);
                F.wall(0, L, z0, 32.92f, {{L / 2, L / 2 - .06f, 32.30f, 32.88f}}, M_CONCRETE, {150, 144, 134}, .16f); wf::louvre(w, F.at(L / 2, 0, 32.30f), F.f.yaw, L - .12f, .58f, .10f, .13f, {150, 154, 156}, 16); plinth(w, F, -.2f, L + .2f, z0, 60);
                F.in(); Type t; t.face = T_GILL; t.cap = .15f; t.ink = {118, 74, 62}; t.m = M_PAINT; t.cut = RAISED; t.depth = .008f; type(m, ahead(1.05f, -.201f, 31.86f), "425", t); F.out(); wf::cover(w, F.at(1.95f, -.20f, 31.10f), F.f.yaw, .17f, .24f, {110, 108, 104}); }
            else if (s == 3 && L > 3) { yellow(w, F, z0, {{2.61f, false}}, {2.43f}, 0, 0, .54f, 3); F.wall(0, L, z0, 33.15f, {}, M_CONCRETE, {112, 111, 108}, 0); plinth(w, F, 3.46f, L + .012f, z0, 91); wf::louvre(w, F.at((3.46f + L) / 2, -.06f, 32.30f), F.f.yaw, L - 3.5f, .58f, .10f, .05f, {150, 154, 156}, 1); }
            else if (s == 1 && L > 3) { yellow(w, F, z0, {{1.9f, false}}, {1.9f}, 0, 0, 0, 1); F.wall(0, L, z0, 32.92f, {}, M_PALESTONE, LSTN, 0); plinth(w, F, 0, L, z0, 120); }
            else { F.wall(0, L, z0, q.z1, {}, LBR, LYEL, 0); parapetTop(F, q.z1, LBR, LYEL); }
            continue; }
        if (q.z0 > 77) { F.wall(0, L, q.z0, q.z1, {}, LBR, LSAL, 0); parapetTop(F, q.z1, LBR, LSALD, .28f, std::min(LDROP + .1f, q.z1 - q.z0)); if (s == 3 && L > 6 && c.x < 192.4f) wf::louvre(w, F.at(L / 2, -.06f, 80.2f), F.f.yaw, 3.2f, 2.0f, .14f, .05f, {140, 138, 134}, 2); continue; }
        if (s == 0 && c.y < 314.2f && c.x < 189.6f && L > 7) tower(w, F, z0, q.z1, {{1.30f, true}, {2.72f, false}, {4.96f, false}, {6.41f, true}, {8.68f, false}}, SOUTHMAIN | DASH | STONE);
        else if (s == 0 && c.x > 202) tower(w, F, z0, q.z1, {{1.07f, true}, {2.95f, false}, {4.30f, true}, {6.95f, true}}, 0);
        else if (s == 0 && L > 7) tower(w, F, z0, q.z1, {{2.55f, true}}, BAY);
        else if (s == 0 && L > 2) tower(w, F, z0, q.z1, {{.72f, true}, {2.08f, false}}, 0);
        else if (s == 1 && L > 12) tower(w, F, z0, q.z1, {{2.3f, true}, {3.75f, false}, {7.1f, true}, {10.4f, false}, {11.85f, true}, {15.0f, false}}, STONE);
        else if (s == 2 && L > 20) tower(w, F, z0, q.z1, {{2.1f, true}, {3.55f, false}, {6.6f, true}, {9.7f, false}, {11.15f, true}, {15.3f, true}, {19.4f, true}, {20.85f, false}, {23.9f, true}, {27.0f, false}, {28.45f, true}}, STONE);
        else if (s == 3 && L > 8 && c.y < 320) tower(w, F, z0, q.z1, {{2.2f, true}, {5.0f, false}}, STONE | DASH);
        else if (s == 3 && L > 5) tower(w, F, z0, q.z1, {{1.8f, true}, {3.25f, false}, {6.0f, true}}, 0);
        else tower(w, F, z0, q.z1, {}, z0 < 32 ? STONE : 0);
    }
    entrance(w);
}
