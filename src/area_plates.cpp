// Lettered things that stand by themselves on the campus: the direction boards, the blue access signs, the plaque of the Scholars' Lion, Low's tablet,
// McKim's stone in Low Plaza, the back of Jefferson's pedestal and the names at Pulitzer's corner. The wording is what the 4K films show (the tour of
// December 2021 by its second, two other films by their frame); a line that cannot be read there is left out. The stands themselves are models of area_posts.cpp.
#include "campus.h"
#include "print.h"
#include "lettering.h"
namespace {
const Tint PALE{206, 204, 202}, WHITE{222, 230, 240};
struct Group { float turn; std::vector<const char*> s; };                                 // direction of the arrow in quarter turns from the right, anticlockwise; the names under it. A turn below 0: no arrow
struct Side { const char* head; float fit; std::vector<Group> g; };
Type face(int f, float cap, Tint t, int l, int align = -1) { Type y; y.face = f; y.cap = cap; y.ink = t; y.lod = l; y.align = align; y.m = M_PAINT; return y; }
Type paint(Type t) { t.m = M_PAINT; return t; }
void line(MeshBuilder& b, vec2 p, vec2 q, float w, float y, Tint t, Mat m = M_SIGN) { b.tint = t; vec2 d = normalize(q - p), n{-d.y * w / 2, d.x * w / 2}; b.quad({p.x - n.x, y, p.y - n.y}, {q.x - n.x, y, q.y - n.y}, {q.x + n.x, y, q.y + n.y}, {p.x + n.x, y, p.y + n.y}, m); }
void arrow(MeshBuilder& b, float x, float z, float s, float turn, float y) {
    const float c = std::cos(turn * PI / 2), q = std::sin(turn * PI / 2); auto P = [&](float u, float v) { return vec2{x + s * (u * c - v * q), z + s * (u * q + v * c)}; }; const float w = s * .13f;
    line(b, P(-.5f, 0), P(.44f, 0), w, y, PALE); line(b, P(.02f, .42f), P(.47f, -.03f), w, y - .0002f, PALE); line(b, P(.02f, -.42f), P(.47f, .03f), w, y - .0004f, PALE);
}
void board(World& w, const char* name, const Side& f, const Side& r) {                    // words on both faces of map_stand: panel .75 x .72 m, top 1.985 m; measured on the West Walk board (feb21 176)
    signProto(w, name, {16, 55, 300}, [=](MeshBuilder& b, int l) {
        for (int e = 0; e < 2; e++) { const Side& s = e ? r : f; if (!s.head) continue; b.frame({0, 0, 0}, e * PI); const float y = -.0136f; Type h = face(T_SERIF, .050f, PALE, l, 0); h.track = .34f; h.fit = s.fit; type(b, ahead(0, y, 1.873f), s.head, h); float z = 1.799f;
            for (auto& g : s.g) { if (g.turn >= 0) mark(b, ahead(-.299f, y, z + .015f), S_ARROW, .047f, PALE, (g.turn - 1) * PI / 2, .3f); for (auto* t : g.s) { if (*t) type(b, ahead(-.252f, y, z), t, face(T_SERIF, .030f, PALE, l)); z -= .0455f; } z -= .0205f; } }
        b.frame({0, 0, 0}); b.tint = {}; });
}
void bars(MeshBuilder& b, float x, float z, float cap, float len, float y, Tint t) { plate(b, x, x + len, z, z + cap * .62f, y, y, M_PAINT, t); }      // a line too blurred to read
void wheel(MeshBuilder& b, float x, float z, float h, float y, Tint t) {
    auto P = [&](float u, float v) { return vec2{x + u * h, z + v * h}; }; auto run = [&](std::vector<vec2> p, float t0) { for (size_t k = 0; k + 1 < p.size(); k++) line(b, p[k], p[k + 1], t0 * h, y - .0001f * (k & 1), t, M_PAINT); };
    std::vector<vec3> d; for (int k = 0; k < 14; k++) d.push_back({x + h * (-.10f + .082f * std::cos(PI * k / 7)), y, z + h * (.42f + .082f * std::sin(PI * k / 7))}); b.tint = t; b.poly(d, M_PAINT);
    run({P(-.09f, .31f), P(-.05f, -.02f)}, .12f); run({P(-.09f, .0f), P(.21f, .0f)}, .10f); run({P(.19f, .03f), P(.32f, -.37f)}, .10f); run({P(.29f, -.35f), P(.44f, -.29f)}, .09f); run({P(-.07f, .17f), P(.17f, .17f)}, .08f);
    std::vector<vec2> a; for (int k = 0; k <= 16; k++) { const float q = (125 + 215 * k / 16.f) * PI / 180; a.push_back(P(-.01f + .29f * std::cos(q), -.17f + .29f * std::sin(q))); } run(a, .085f);
}
void models(World& w) {
    // the stands keep their panels; the words that came with them were guesses
    for (const char* n : {"cone_sign"}) if (int id = w.proto(n); id >= 0) for (auto& m : w.protos[size_t(id)].lod) { std::vector<uint32_t> I; for (size_t k = 0; k + 2 < m.i.size(); k += 3) { const Vtx& v = m.v[m.i[k]]; if (!(v.mat == M_SIGN && v.c[0] > 200 && v.c[2] > 200)) I.insert(I.end(), {m.i[k], m.i[k + 1], m.i[k + 2]}); } m.i = I; for (auto& v : m.v) if (v.mat == M_SIGN && v.c[2] > 120) { v.mat = M_PAINT; v.c[0] = 20; v.c[1] = 72; v.c[2] = 146; } }      // lit by the day only
    const Side none{nullptr, 0, {}}, revson{"COLUMBIA", .50f, {{.5f, {"GREENE"}}, {1.5f, {"INTERNATIONAL AFFAIRS"}}, {1, {"EAST CAMPUS", "FACULTY HOUSE"}}}};
    board(w, "way_east", {"EAST WALK", .50f, {{0, {"FAIRCHILD"}}, {.5f, {"MUDD", "ENGINEERING TERRACE"}}, {1.5f, {"SCHAPIRO CENTER", "(CEPSR)"}}, {1, {"120TH STREET GATE", "TEACHERS COLLEGE"}}}},      // 686
        {"EAST WALK", .50f, {{1.5f, {"FAIRCHILD"}}, {.5f, {"URIS"}}, {1, {"SCHERMERHORN &", "   WALLACH GALLERY", "AVERY", "FAYERWEATHER", "ST. PAUL’S CHAPEL", "BUELL & ROSS GALLERY", "PHILOSOPHY & KENT", "LOW", "COLLEGE WALK"}}}});      // 680
    board(w, "way_east_s", {"EAST WALK", .50f, {{1.5f, {"LOW"}}, {0, {"PHILOSOPHY", "KENT"}}, {.5f, {"ST. PAUL’S CHAPEL"}}, {1, {"BUELL & ROSS GALLERY", "AVERY", "FAYERWEATHER", "SCHERMERHORN &", "   WALLACH GALLERY", "URIS", "MUDD"}}}}, none);
    board(w, "way_west", {"WEST WALK", .467f, {{.5f, {"LOW"}}, {2, {"DODGE", "LEWISOHN"}}, {1.5f, {"EARL"}}, {1, {"MATHEMATICS", "HAVEMEYER", "URIS", "FITNESS CENTER", "PUPIN", "SCHAPIRO CENTER (CEPSR)"}}}}, none);      // feb21 176
    board(w, "way_west_m", {"WEST WALK", .467f, {{0, {"LOW"}}, {2, {"117TH STREET GATE", "AT BROADWAY"}}, {1.5f, {"MATHEMATICS", "HAVEMEYER"}}, {1, {"URIS", "FITNESS CENTER", "PUPIN", "SCHAPIRO CENTER (CEPSR)"}}}}, none);      // feb21 384
    board(w, "way_west_n", {"WEST WALK", .467f, {{1.5f, {"LOW"}}, {0, {"MATHEMATICS"}}, {.5f, {"EARL"}}, {1, {"LEWISOHN", "DODGE", "COLLEGE WALK"}}, {2, {"EAST WALK"}}}}, none);      // tour 422
    board(w, "way_philosophy", {"COLUMBIA", .50f, {{1.5f, {"AMSTERDAM AVENUE"}}, {0, {"PHILOSOPHY", "KENT"}}, {1, {"GREENE", "INTERNATIONAL AFFAIRS", "EAST CAMPUS", "FACULTY HOUSE"}}}}, {"COLUMBIA", .50f, {{1.5f, {"COLLEGE WALK"}}, {.5f, {"ST. PAUL’S CHAPEL"}}, {1, {"BUELL & ROSS GALLERY", "LOW"}}, {2, {"PHILOSOPHY", "KENT"}}}});      // 940, its back oct23 1266
    board(w, "way_revson", revson, none); board(w, "way_pupin", {"WEST WALK", .467f, {}}, none);      // 984; of the board by Pupin only the heading can be read (516)
    board(w, "way_avery", {"EAST WALK", .50f, {{-1, {""}}, {-1, {""}}, {1, {"SCHERMERHORN &", "   WALLACH GALLERY", "FAYERWEATHER"}}, {-1, {"", "", "ST. PAUL’S CHAPEL", "BUELL & ROSS GALLERY"}}}}, none);      // 360: the other lines are too blurred
    signProto(w, "access_cone", {9, 30, 160}, [](MeshBuilder& b, int l) {                 // 1920: two plates, the upper with a round badge, the lower with the access symbol
        const float y = -.0335f; plate(b, -.19f, .19f, 1.292f, 1.300f, y, y, M_PAINT, {14, 40, 84}); if (l < 2) { std::vector<vec3> p; for (int k = 0; k < 24; k++) p.push_back({.052f * std::cos(PI * k / 12), y, 1.488f + .052f * std::sin(PI * k / 12)}); b.tint = {120, 164, 220}; b.poly(p, M_PAINT); for (auto& q : p) q = {q.x * .80f, y - .0004f, 1.488f + (q.z - 1.488f) * .80f}; b.tint = {34, 92, 176}; b.poly(p, M_PAINT); wheel(b, .118f, 1.232f, .075f, y, WHITE); for (int k = 0; k < 3; k++) { const float L[3] = {.17f, .13f, .20f}; bars(b, -L[k] / 2, 1.392f - .030f * k, .018f, L[k], y, WHITE); } for (int k = 0; k < 7; k++) { const float L[7] = {.30f, .31f, .29f, .24f, .29f, .30f, .18f}; bars(b, -L[k] / 2, 1.165f - .0165f * k - (k > 3 ? .012f : 0), .010f, L[k], y, {190, 208, 232}); } }
        type(b, ahead(-.150f, y, 1.238f), "ACCESSIBLE", paint(face(T_GILLB, .020f, WHITE, l))); type(b, ahead(-.150f, y, 1.208f), "ENTRANCE", paint(face(T_GILLB, .020f, WHITE, l))); b.tint = {}; });
    signProto(w, "mckim_stone", {24, 70, 400}, [](MeshBuilder& b, int l) {                // the architect's stone on the axis of Low Plaza (kid 85 to 88), read from the south; x 0 its middle, y 0 its far edge
        const Tint C{70, 62, 54}; struct Q { const char* s; float cap, y, fit; }; const float W = 2.2f, RISE = .0156f; for (const Q& q : {Q{"CHARLES·FOLLEN·McKIM", .118f, -.95f, .918f}, Q{"ARCHITECT", .108f, -1.115f, .456f}, Q{"MDCCCXLVII · MDCCCCIX", .066f, -1.250f, .60f}, Q{"DESVPER·ARTIFICIS", .098f, -1.505f, .60f}, Q{"SPECTANT·MONVMENTA", .104f, -1.635f, .763f}, Q{"PER·ANNOS", .104f, -1.770f, .375f}}) { Type t = face(T_ROMAN, q.cap, C, l, 0); t.m = M_GRANITE; t.fit = q.fit * W; Spot o = lying(0, q.y, .0020f + RISE * q.y); o.u = normalize(vec3{0, 1, RISE}); type(b, o, q.s, t); }
        if (l < 2) for (int k = -1; k <= 1; k++) for (int e = 0; e < 2; e++) { std::vector<vec3> p; for (int q = 0; q < 16; q++) p.push_back({k * .183f * W + (e ? .014f : .030f) * std::cos(PI * q / 8), -1.325f + (e ? .014f : .030f) * std::sin(PI * q / 8), .0024f + .0005f * e + RISE * -1.325f}); b.tint = e ? Tint{150, 140, 120} : Tint{62, 92, 84}; b.poly(p, M_BRONZE); } b.tint = {}; });
    signProto(w, "jefferson_back", {20, 70, 300}, [](MeshBuilder& b, int l) {             // back of the pedestal, dark raised letters (feb21 870); z 0 the foot of the die, y 0 its face
        struct Q { const char* s; float cap, z, fit; }; for (const Q& q : {Q{"ERECTED·WITH", .066f, .863f, .640f}, Q{"THE·BEQUEST·OF", .066f, .756f, .640f}, Q{"JOSEPH·PULITZER", .066f, .652f, .640f}, Q{"SUPPLEMENTED·BY", .050f, .564f, .615f}, Q{"PUBLIC·SUBSCRIPTIONS", .050f, .476f, .615f}, Q{"·1914·", .046f, .403f, .145f}}) { Type t = face(T_ROMAN, q.cap, {40, 38, 36}, l, 0); t.m = M_BRONZE; t.cut = RAISED; t.depth = .010f; t.fit = q.fit; type(b, ahead(0, -.0005f, q.z), q.s, t); } b.tint = {}; });
    for (int k = 0; k < 4; k++) signProto(w, ("dg_head" + std::to_string(k)).c_str(), {14, 45, 260}, [k](MeshBuilder& b, int l) {      // name strip along the top of Dodge's poster cases, some of them lit (46): 0 yellow light, 1 the gallery's, 2 white light, 3 plain
        static const Tint G[4] = {{226, 204, 74}, {190, 192, 192}, {222, 218, 196}, {186, 188, 188}}; const Mat m = k == 0 || k == 2 ? M_SIGN : M_PAINT; plate(b, -.465f, .465f, .625f, .775f, 0, 0, m, G[k]); const Tint D{uint8_t(G[k].r * .5f), uint8_t(G[k].g * .5f), uint8_t(G[k].b * .5f)};
        static const char* const L[4][2] = {{"COLUMBIA UNIVERSITY", "SCHOOL OF THE ARTS"}, {"MIRIAM and IRA D. WALLACH", "ART GALLERY"}, {"SCHOOL OF THE ARTS", ""}, {"COLUMBIA UNIVERSITY", "SCHOOL OF THE ARTS"}}; for (int e = 0; e < 2; e++) if (*L[k][e]) { Type t = face(T_ROMAN, .032f, D, l, 0); t.m = m; t.fit = e ? .44f : .72f; type(b, ahead(0, -.0014f, e ? .648f : *L[k][1] ? .712f : .684f), L[k][e], t); } b.tint = {}; });
    signProto(w, "txt_stabile", {14, 45, 260}, [](MeshBuilder& b, int l) { plate(b, -.70f, .62f, -.20f, 2.42f, .014f, .014f, M_PAINT, {24, 30, 42}); for (int e = 0; e < 2; e++) { Type t = face(T_SERIF, .085f, {150, 160, 172}, l, -1); t.fit = e ? 1.02f : .84f; type(b, ahead(-.52f, -.001f, e ? 0 : .125f), e ? "Student Center" : "Toni Stabile", t); } b.tint = {}; });      // on the south pane of the glass link beside Furnald (1920, feb21 864)
    signProto(w, "txt_pz_red", {10, 30, 160}, [](MeshBuilder& b, int) { static const float L[5] = {.26f, .32f, .27f, .28f, .20f}; for (int k = 0; k < 5; k++) for (int q = 0; q < 3; q++) { const float a = -L[k] / 2 + L[k] / 3 * q, e = a + L[k] / 3 - .014f - .012f * ((k + q) % 2); plate(b, a, e, .100f - .049f * k, .122f - .049f * k, -.0012f, -.0012f, M_PAINT, {196, 150, 158}); } b.tint = {}; });      // its words cannot be read
    signProto(w, "txt_fitness", {40, 110, 500}, [](MeshBuilder& b, int l) {      // over the door of the sunken way beside Uris, with a dark display under it (walk of summer 2021, 828 s)
        for (int e = 0; e < 2; e++) { Type t = face(T_ROMAN, .185f, {140, 116, 84}, l, 0); t.m = M_CONCRETE; t.cut = INCISED; t.fit = e ? 2.64f : 2.79f; type(b, ahead(0, -.002f, e ? -.49f : -.27f), e ? "PHYSICAL FITNESS CENTER" : "MARCELLUS HARTLEY DODGE", t); } b.tint = {24, 24, 26}; b.box({-1.58f, -.12f, -1.32f}, {1.58f, 0, -.63f}, M_PAINT, 8); plate(b, -1.52f, 1.52f, -1.27f, -.68f, -.121f, -.121f, M_PAINT, {40, 34, 38}); b.tint = {}; });
    signProto(w, "txt_fit_banner", {30, 90, 400}, [](MeshBuilder& b, int l) {      // printed cloth along the wall of that way, its wording only
        const Tint B{70, 124, 170}, L{206, 220, 232}, N{26, 44, 84}; plate(b, -4.0f, 4.0f, 0, 2.05f, 0, 0, M_FABRIC, B); plate(b, -4.0f, 4.0f, 0, .42f, -.001f, -.001f, M_FABRIC, {60, 110, 156}); auto T = [&](const char* s, float x, float z, float cap, float fit, Tint c) { Type t = face(T_GILLB, cap, c, l); t.m = M_FABRIC; t.fit = fit; type(b, ahead(x, -.003f, z), s, t); };
        T("WELCOME TO", -3.45f, 1.42f, .26f, 1.42f, L); T("DODGE FITNESS CENTER", -3.45f, .92f, .37f, 4.15f, L); T("HOME OF THE COLUMBIA LIONS IN THE CITY OF NEW YORK", -3.45f, .55f, .13f, 3.40f, L); T("COLUMBIA", 1.75f, 1.12f, .32f, 1.75f, L); T("ATHLETICS", 1.75f, .68f, .30f, 1.75f, N); b.tint = {}; });
    signProto(w, "txt_pulitzer", {40, 120, 500}, [](MeshBuilder& b, int l) { Type t = face(T_ROMAN, .122f, {92, 82, 74}, l, 0); t.m = M_BRONZE; t.cut = RAISED; t.depth = .012f; t.fit = .66f; type(b, ahead(0, -.001f, 0), "PULITZER", t); b.tint = {}; });      // on both sides of the corner by the Broadway gate (feb21 31)
}
void build(World& w) {
    auto on = [&](const char* n, float x, float y, float deg, float s = 1, float z = 0) { if (w.proto(n) >= 0) w.put(n, {x, y, z > 0 ? z : w.groundZ(x, y)}, deg * PI / 180, 0, 0, {}, s); };
    on("way_revson", 130.25f, -24.2f, -90, 1, 48.52f); on("way_pupin", -44.0f, 151.9f, 45, .78f); on("way_avery", 38.0f, 44.4f, 12); on("way_philosophy", 93.0f, -18.8f, -87, 1, 45.2f); on("access_revson", 97.7f, -17.4f, -89); on("access_cone", -96.2f, -143.65f, 37);      // on the stands that area_posts.cpp has set
    on("map_stand", 38.81f, 147.34f, 5, 1, 46.25f); on("way_east", 38.81f, 147.34f, 5, 1, 46.25f); on("map_stand", -36.45f, 13.2f, 0); on("way_west_m", -36.45f, 13.2f, 0); on("map_stand", -36.5f, 43.2f, 180); on("way_west_n", -36.5f, 43.2f, 180); on("map_stand", -36.7f, -41.3f, 0); on("way_west", -36.7f, -41.3f, 0); on("access_fayer", 43.75f, 16.3f, -60, .84f); on("access_earl", -54.3f, 9.9f, 90, .84f);
    if (w.proto("low_tablet") >= 0) w.put("low_tablet", {-.15f - 3.0f, -27.503f, 50.35f + 1.27f}, 0, 0, 0, {}, .85f);
    w.put("txt_pulitzer", {-117.55f, -119.855f, 41.57f}, PI); w.put("txt_pulitzer", {-118.315f, -120.67f, 41.57f}, -PI / 2);
    w.put("txt_fitness", {-51.55f, 118.195f, 48.05f}, 0); w.put("txt_fit_banner", {-48.91f, 112.9f, 44.70f}, -PI / 2, 0, 0, {}, 1.12f);
    w.put("txt_stabile", {-98.89f, -143.62f, 44.37f}, PI / 2);
    w.put("mckim_stone", {-.45f, -64.74f, w.groundZ(-.45f, -65.8f) + .0156f * 1.06f}, 0);      // in the middle square of the row nearer to Low (feb21 314 to 320)
    { const float x = -86.32f, y = -145.44f; w.put("jefferson_back", {x, y + .44f, w.groundZ(x, y)}, PI); }
}
static Own reg({}, build, 1);
}  // namespace
void plateModels(World& w) { models(w); }
