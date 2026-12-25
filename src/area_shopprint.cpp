// What is printed at the doors of shops and houses: house numbers (the city's register of address points, assets/type/housenumbers.txt, tools/cook_numbers.py), the address on the cloth of
// a canopy, hours and stickers on the door, the city's grade card, a menu, chalk on the boards before cafes. All wording is our own; no telephone numbers, no names of persons, no emblems.
#include "shops.h"
#include "campus.h"
#include "signkit.h"
#include <set>
#include <sstream>
namespace {
struct At { vec2 p; std::string n, st; bool ave, used = false; };
std::vector<At>& points() {
    static std::vector<At> P; static bool done = false; if (done) return P; done = true; std::vector<uint8_t> d; if (!readFile(assetPath("assets/type/housenumbers.txt"), d)) { fprintf(stderr, "assets/type/housenumbers.txt missing: no house numbers\n"); return P; }
    std::istringstream f(std::string(d.begin(), d.end())); std::string l; while (std::getline(f, l)) { std::istringstream q(l); At a; if (!(q >> a.p.x >> a.p.y >> a.n)) continue; std::getline(q >> std::ws, a.st); a.ave = a.st.compare(0, 5, "WEST ") != 0 && a.st.compare(0, 9, "CATHEDRAL") != 0 && a.st.compare(0, 8, "LA SALLE") != 0; P.push_back(a); } return P;
}
const Tint WHITE{226, 226, 220}, INKK{34, 36, 40}, CARD{206, 206, 200};
Type txt(int f, float cap, Tint t, int al = 0, float fit = 0) { Type y; y.face = f; y.cap = cap; y.ink = t; y.m = M_PAINT; y.align = al; y.fit = fit; return y; }
void paper(MeshBuilder& b, float hw, float hh, Tint t, int l) { b.tint = t; b.quad({-hw, -.001f, -hh}, {hw, -.001f, -hh}, {hw, -.001f, hh}, {-hw, -.001f, hh}, M_PAINT); b.tint = {}; if (l) return; Coat c; c.k = K_BOARD; c.t = t; c.gloss = .3f; c.wear = 50; coat(b, -hw, hw, -hh, hh, -.0014f, c); }
void bar(MeshBuilder& b, float x0, float x1, float z0, float z1, Tint t) { Coat c; c.t = t; c.gloss = .3f; c.wear = 20; coat(b, x0, x1, z0, z1, -.0016f, c); }
void hours(MeshBuilder& b, int l, int v) {      // 0 white film cut out and stuck on the glass, 1 a printed card, 2 a black plate with the days in a column
    const Tint t = v == 1 ? INKK : WHITE; if (v == 1) paper(b, .11f, .14f, CARD, l); if (v == 2) { b.tint = {24, 26, 30}; rplate(b, -.12f, .12f, -.16f, .16f, -.003f, 0, .008f, M_PAINT, l); b.tint = {}; } const float y = v == 2 ? -.0034f : v == 1 ? -.0022f : -.0010f;
    auto L = [&](const char* s, float x, float z, float cap, int al, int f = T_HELV, float fit = 0) { type(b, ahead(x, y, z), s, txt(f, cap, t, al, fit)); };
    if (v == 0) { L("HOURS", 0, .090f, .026f, 0, T_GILLB); L("MONDAY TO FRIDAY", 0, .050f, .0125f, 0, T_GILL); L("8 AM - 9 PM", 0, .022f, .0165f, 0, T_GILLB); L("SATURDAY", 0, -.012f, .0125f, 0, T_GILL); L("9 AM - 9 PM", 0, -.040f, .0165f, 0, T_GILLB); L("SUNDAY", 0, -.074f, .0125f, 0, T_GILL); L("10 AM - 7 PM", 0, -.102f, .0165f, 0, T_GILLB); return; }
    const char* D[7] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"}; const char* H1[7] = {"7:30 - 8", "7:30 - 8", "7:30 - 8", "7:30 - 8", "7:30 - 7", "9 - 6", "closed"}; const char* H2[7] = {"11 - 10", "11 - 10", "11 - 10", "11 - 11", "11 - 12", "10 - 12", "10 - 10"};
    L(v == 1 ? "STORE HOURS" : "WE ARE OPEN", 0, .092f, .0165f, 0, T_HELV); if (v == 1) bar(b, -.085f, .085f, .078f, .0800f, {150, 40, 40}); for (int k = 0; k < 7; k++) { const float z = .054f - .026f * k; L(D[k], -.085f, z, .0108f, -1, T_GILLB); L(v == 1 ? H1[k] : H2[k], .085f, z, .0108f, 1, T_GILL); }
}
void grade(MeshBuilder& b, int l) {      // the card of the city's inspectors in the window of every eating place: a letter as high as a hand
    const Tint BL{26, 66, 142}; paper(b, .108f, .14f, CARD, l); if (l) { b.tint = BL; b.quad({-.03f, -.0016f, -.06f}, {.03f, -.0016f, -.06f}, {.012f, -.0016f, .06f}, {-.012f, -.0016f, .06f}, M_PAINT); b.tint = {}; return; }
    Coat c; c.k = K_FRAME; c.t = BL; c.w = .0045f; c.r = .003f; c.gloss = .3f; coat(b, -.099f, .099f, -.131f, .131f, -.0016f, c); auto L = [&](const char* s, float z, float cap, Tint t, int f, float fit = 0) { type(b, ahead(0, -.0022f, z), s, txt(f, cap, t, 0, fit)); };
    L("SANITARY INSPECTION", .104f, .0100f, BL, T_HELV, .172f); L("GRADE", .081f, .0140f, BL, T_HELV); { Type t = txt(T_HELV, .118f, BL); t.sx = 1.05f; for (float o : {-.0022f, 0.f, .0022f}) type(b, ahead(o, -.0022f, -.054f), "A", t); }
    L("CARD NUMBER 0116-A", -.080f, .0052f, INKK, T_HELV); L("Ask inside for the last report", -.094f, .0058f, INKK, T_HELV); L("CITY OF NEW YORK", -.114f, .0062f, BL, T_HELV);
}
void menu(MeshBuilder& b, int l, int v) {      // two sheets behind the glass, the dishes of one kitchen each
    const Tint c = v ? Tint{198, 190, 168} : CARD, H = v ? Tint{120, 36, 34} : INKK; paper(b, .108f, .178f, c, l); if (l) return; auto L = [&](const char* s, float x, float z, float cap, int al, int f, Tint t = INKK) { type(b, ahead(x, -.0022f, z), s, txt(f, cap, t, al)); };
    static const char* M[2][3][7][2] = {{{{"Two eggs any style", "8.50"}, {"Omelette, two fillings", "11.50"}, {"Pancakes, short stack", "9.75"}, {"French toast", "10.25"}, {"Oatmeal with fruit", "7.95"}, {"Bagel, cream cheese", "4.50"}, {"Yogurt and granola", "7.25"}},
        {{"Chicken soup", "6.50"}, {"Turkey club", "13.75"}, {"Tuna melt", "12.50"}, {"Grilled cheese", "9.95"}, {"Cheeseburger deluxe", "14.50"}, {"Greek salad", "12.95"}, {"Lentil soup", "6.50"}}, {{"Coffee", "2.75"}, {"Tea", "2.50"}, {"Orange juice", "5.25"}, {"Egg cream", "4.75"}, {"Seltzer", "2.25"}, {"Milk shake", "7.95"}, {"Lemonade", "4.25"}}},
        {{{"Seasonal soup", "9"}, {"Little gem lettuce", "15"}, {"Roasted beets", "14"}, {"Marinated olives", "8"}, {"Bread and butter", "6"}, {"Steamed mussels", "18"}, {"Charred carrots", "13"}}, {{"Half chicken, lemon", "28"}, {"Mushroom risotto", "25"}, {"Whole trout", "31"}, {"House pasta", "24"}, {"Short rib", "34"}, {"Farro and squash", "23"}, {"Burger, fries", "22"}}, {{"Olive oil cake", "11"}, {"Chocolate tart", "12"}, {"Affogato", "9"}, {"Sorbet", "8"}, {"Cheese, three kinds", "19"}, {"Bread pudding", "11"}, {"Espresso", "4"}}}};
    const char* T[2][4] = {{"MENU", "BREAKFAST ALL DAY", "LUNCH", "DRINKS"}, {"DINNER", "TO START", "PLATES", "AFTER"}}; L(T[v][0], 0, .146f, .0150f, 0, v ? T_ROMAN : T_GILLB, H); bar(b, -.088f, .088f, .1385f, .1393f, H);
    float z = .124f; for (int s = 0; s < 3; s++) { L(T[v][s + 1], v ? 0 : -.088f, z, .0066f, v ? 0 : -1, T_GILLB, H); z -= .0125f; for (int k = 0; k < 7; k++) { L(M[v][s][k][0], -.088f, z, .0056f, -1, v ? T_SERIF : T_GILL); L(M[v][s][k][1], .088f, z, .0056f, 1, v ? T_SERIF : T_GILL); z -= .0107f; } z -= .0070f; }
}
void decals(MeshBuilder& b, int l, int v) {      // stickers beside the handle
    if (l) return; auto L = [&](const char* s, float x, float z, float cap, Tint t, float fit = 0) { type(b, ahead(x, -.0022f, z), s, txt(T_HELV, cap, t, 0, fit)); }; Coat c; c.gloss = .3f; c.wear = 120; c.r = .005f;
    if (v == 0) { L("PULL", 0, .055f, .022f, WHITE); c.t = {34, 78, 140}; coat(b, -.045f, .045f, -.030f, .030f, -.0008f, c); L("CARDS", 0, .004f, .0125f, WHITE); L("WELCOME", 0, -.016f, .0095f, WHITE); c.t = {206, 206, 200}; coat(b, -.045f, .045f, -.102f, -.042f, -.0008f, c); c.k = K_FRAME; c.t = {180, 34, 34}; c.w = .004f; coat(b, -.043f, .043f, -.100f, -.044f, -.0012f, c); L("NO", 0, -.067f, .0125f, {180, 34, 34}); L("SMOKING", 0, -.087f, .0105f, {180, 34, 34}, .072f); }
    else { L("PUSH", 0, .055f, .022f, WHITE); c.t = {212, 178, 48}; coat(b, -.055f, .055f, -.052f, .036f, -.0008f, c); mark(b, ahead(0, -.0014f, .010f), S_CAMERA, .040f, INKK, 0, .3f); L("CAMERAS IN USE", 0, -.038f, .0080f, INKK, .098f); c.t = {40, 98, 60}; coat(b, -.055f, .055f, -.120f, -.066f, -.0008f, c); L("SERVICE", 0, -.088f, .0105f, WHITE); L("ANIMALS WELCOME", 0, -.107f, .0072f, WHITE, .096f); }
}
void sheet(MeshBuilder& b, int l, int v) {      // papers taped behind the glass by the people of the shop
    const Tint PC[4] = {{198, 196, 188}, {204, 196, 142}, {200, 200, 198}, {186, 200, 206}}; paper(b, .11f, .14f, PC[v], l); if (l) return; auto L = [&](const char* s, float x, float z, float cap, int al, int f, Tint t = INKK, float fit = 0) { type(b, ahead(x, -.0022f, z), s, txt(f, cap, t, al, fit)); };
    auto rows = [&](std::initializer_list<const char*> q, float x, float z, float cap, float step, int al, int f) { for (const char* s : q) { if (*s) L(s, x, z, cap, al, f); z -= *s ? step : step * .5f; } }; const Tint R{168, 36, 32};
    if (v == 0) { L("HELP WANTED", 0, .084f, .0200f, 0, T_HELV, R, .188f); rows({"counter and kitchen", "evenings and weekends", "", "no experience needed,", "we will teach you", "", "ask for the manager", "before eleven"}, 0, .050f, .0100f, .0205f, 0, T_GILL); }
    if (v == 1) { L("WE DELIVER", 0, .086f, .0200f, 0, T_GILLB, INKK, .186f); L("110th to 125th Street", 0, .062f, .0098f, 0, T_GILL); bar(b, -.085f, .085f, .048f, .0492f, INKK); rows({"Order at the counter", "or by telephone.", "", "Minimum 15 dollars", "Noon to ten at night", "", "Students: ask about", "the Tuesday special"}, -.085f, .028f, .0098f, .0205f, -1, T_GILL); }
    if (v == 2) { L("CASH OR CARD", 0, .088f, .0155f, 0, T_HELV); L("card from 5 dollars", 0, .066f, .0095f, 0, T_GILL); bar(b, -.085f, .085f, .052f, .0528f, INKK); L("REST ROOM", 0, .024f, .0150f, 0, T_HELV); L("for customers only", 0, .003f, .0095f, 0, T_GILL); bar(b, -.085f, .085f, -.012f, -.0112f, INKK); L("NO BICYCLES", 0, -.042f, .0150f, 0, T_HELV, R); rows({"inside, please. There is", "a rack at the corner."}, 0, -.065f, .0095f, .019f, 0, T_GILL); }
    if (v == 3) { L("Closed on the holiday", 0, .086f, .0125f, 0, T_ROMAN, INKK, .188f); rows({"Dear neighbors,", "", "we are taking the day off", "and open again the next", "morning at the usual hour.", "", "Orders can be left in the", "box beside the door.", "", "Thank you!"}, -.085f, .058f, .0088f, .0185f, -1, T_SERIF); }
}
void lease(MeshBuilder& b, int l, int v) {      // boards in the window of a shop that has moved out (tour 12): 0 the agent's board, 1 the green one of the neighbours
    if (v == 0) { b.tint = {186, 188, 190}; rplate(b, -.65f, .65f, -.75f, .75f, -.004f, 0, .012f, M_PAINT, l); b.tint = {}; if (l > 1) return; auto L = [&](const char* s, float z, float cap, Tint t, float fit = 0) { type(b, ahead(0, -.0055f, z), s, txt(T_HELV, cap, t, 0, fit)); }; const Tint K{34, 36, 40}, R{164, 34, 38}; L("RETAIL SPACE", .42f, .120f, K, 1.12f); L("FOR LEASE", .16f, .190f, R, 1.12f); L("CORNER OF 115TH STREET", -.06f, .050f, K); L("1,150 SQUARE FEET", -.24f, .062f, K); L("AND A DRY CELLAR", -.35f, .062f, K); L("ASK AT THE OFFICE ON THE SECOND FLOOR", -.60f, .036f, K, 1.12f); return; }
    b.tint = {84, 128, 116}; rplate(b, -.35f, .35f, -.475f, .475f, -.004f, 0, .008f, M_PAINT, l); b.tint = {}; if (l > 1) return; auto L = [&](const char* s, float z, float cap, float fit = 0) { type(b, ahead(0, -.0055f, z), s, txt(T_GILLB, cap, {214, 222, 212}, 0, fit)); }; L("WE HAVE MOVED", .27f, .056f, .60f); L("three doors down", .17f, .040f); L("to a bigger shop", .10f, .040f); L("Same people,", -.10f, .040f); L("same hours.", -.17f, .040f); L("COME AND SEE US", -.36f, .034f);
}
std::string key(const std::string& a) { std::string s; for (char c : a) s += isalnum(static_cast<unsigned char>(c)) ? c : '_'; return s; }
}
bool houseNumber(const Face& F, float u, float lo, float hi, std::string& n, std::string& st) {      // the free number of this front nearest to u, between lo and hi along the wall
    const int s = sideOf(F); const bool ave = s == 1 || s == 3; const float c = std::cos(F.yaw), q = std::sin(F.yaw); At* best = nullptr; float bd = 1e9f; for (At& a : points()) { if (a.used || a.ave != ave) continue; const vec2 d = a.p - vec2{F.o.x, F.o.y}; const float x = d.x * c + d.y * q, v = d.x * q - d.y * c; if (x < lo || x > hi || std::fabs(v) > 7 || std::fabs(x - u) >= bd) continue; bd = std::fabs(x - u); best = &a; }
    if (!best) return false; best->used = true; n = best->n; st = best->st; return true;
}
void canopyPrint(World& w, vec3 p, float yaw, float hw, const std::string& n, const std::string& st) {      // the number on the front of the canopy, the whole address along both its sides (sh_canopy, shops.cpp)
    char k[96]; snprintf(k, sizeof k, "sh_cp_%s_%s_%d", key(n).c_str(), key(st).c_str(), int(hw * 100)); signProto(w, k, {60, 140}, [&](MeshBuilder& b, int l) { const Tint C{226, 216, 190}; Type t = txt(T_SERIF, .20f, C); t.lod = l; t.cut = INK; type(b, ahead(0, -3.608f, -.06f), n.c_str(), t); t.cap = .075f; t.track = .08f; if (typeWidth(st.c_str(), t) > 2 * hw - .25f) t.fit = 2 * hw - .25f; type(b, ahead(0, -3.608f, -.225f), st.c_str(), t);
        t.cap = .125f; t.fit = 0; const std::string a = n + " " + st; for (float s : {-1.f, 1.f}) { Spot o; o.o = {s * (hw + .008f), -1.8f, -.212f}; o.r = {0, s, 0}; o.n = {s, 0, 0}; type(b, o, a.c_str(), t); } }); w.put(k, p, yaw);
}
void chalk(MeshBuilder& b, float s, int v) {      // chalk on one side of the leaning board (sh_aframe): s -1 the front, 1 the back
    static const char* T[3][7] = {{"COFFEE", "drip  3", "cortado  4.50", "flat white  5", "cold brew  5.25", "oat milk + 1", "come in!"}, {"SOUP TODAY", "tomato and basil", "red lentil", "chicken noodle", "half sandwich", "and a cup  11.50", "until 3 pm"}, {"HAPPY HOUR", "4 to 7", "draft beer  6", "house wine  8", "fries  5", "wings  9", "every weekday"}}; const Tint W{206, 204, 190}, Y{216, 184, 92}, B{146, 186, 196};
    const float L = std::sqrt(1 + .2255f * .2255f); Spot o; o.r = {-s, 0, 0}; o.u = {0, -s * .2255f / L, 1 / L}; o.n = {0, s / L, .2255f / L}; float z = .82f; for (int k = 0; k < 7; k++) { o.o = {0, s * (.03f + (1.02f - z) * .2255f + .0085f), z}; Type t = txt(k ? T_ROAD : T_GEO, k ? .038f : .062f, k == 0 ? Y : k == 6 ? B : W); if (const float f = typeWidth(T[v][k], t); f > .44f) t.fit = .44f; type(b, o, T[v][k], t); z -= k ? .098f : .120f; }
    Coat c; c.k = K_GHOST; c.t = {120, 122, 118}; c.a = .20f; c.far = 12; o.o = {0, s * (.03f + .50f * .2255f + .0072f), .52f}; coat(b, o, .50f, .84f, c);
}
void shopPrint(World& w) {
    for (int k = 0; k < 4; k++) signProto(w, "sh_paper" + std::to_string(k), {10, 50}, [k](MeshBuilder& b, int l) { sheet(b, l, k); }); for (int k = 0; k < 2; k++) signProto(w, "sh_lease" + std::to_string(k), {30, 90, 260}, [k](MeshBuilder& b, int l) { lease(b, l, k); });
    signProto(w, "sh_grade", {12, 60}, grade); for (int k = 0; k < 3; k++) signProto(w, "sh_hours" + std::to_string(k), {9, 45}, [k](MeshBuilder& b, int l) { hours(b, l, k); });
    for (int k = 0; k < 2; k++) { signProto(w, "sh_menu" + std::to_string(k), {9, 45}, [k](MeshBuilder& b, int l) { menu(b, l, k); }); signProto(w, "sh_decal" + std::to_string(k), {14}, [k](MeshBuilder& b, int l) { decals(b, l, k); }); }
}
// ---- cloths on the fronts of Broadway south of 114th Street (feb21 1896 to 1912): two dark blue ones at the door of Hogan Hall, a red one at the branch library. Pictures on them are our own.
// The cloth reaches from the wall (x = 0) to the west, z from its lower rod; of real polygons, since it stirs (area_cloth.cpp)
void wallCloth(MeshBuilder& b, int l, bool red) {
    std::vector<Ink>* ink = b.ink; b.ink = nullptr; const float x0 = -.14f, x1 = red ? -1.24f : -1.31f, H = red ? 1.66f : 2.2f; const Tint BASE = red ? Tint{178, 38, 30} : Tint{26, 36, 70};
    b.tint = {92, 92, 94}; for (float z : {0.f, H}) { b.cyl({.03f, 0, z}, {x1 - .09f, 0, z}, .017f, .015f, l ? 4 : 8, M_PAINT); if (l < 2) { b.sphere({x1 - .11f, 0, z}, {.032f, .032f, .032f}, l ? 5 : 8, M_PAINT); b.box({-.012f, -.05f, z - .07f}, {.03f, .05f, z + .07f}, M_PAINT); } }
    for (int f = 0; f < 2; f++) { const float e = f ? 1.f : -1.f; auto P = [&](std::initializer_list<vec2> q, Tint t, float d) { b.tint = t; std::vector<vec3> v; for (vec2 a : q) v.push_back({x0 + (x1 - x0) * a.x, e * (.003f + d), H * a.y}); const vec3 g = cross(v[1] - v[0], v[2] - v[0]); if (g.y * e < 0) std::reverse(v.begin(), v.end()); if (v.size() == 4) b.quad(v[0], v[1], v[2], v[3], M_FABRIC); else b.poly(v, M_FABRIC); };
        P({{0, .02f}, {1, .02f}, {1, .98f}, {0, .98f}}, BASE, 0); if (l > 1) continue; Type t; t.m = M_FABRIC; t.lod = l; t.cut = INK; Spot o; o.n = {0, e, 0};
        if (red) { const Tint D{128, 22, 20}; for (int k = 0; k < 7; k++) { const float z = .46f + .07f * k; for (float q : {0.f, 1.f}) { const float a = q > 0 ? .54f : .46f, c = q > 0 ? .92f : .08f; P({{a, z}, {c, z + .05f}, {c, z + .062f}, {a, z + .012f}}, D, .0010f); } } P({{.492f, .44f}, {.508f, .44f}, {.508f, .94f}, {.492f, .94f}}, D, .0010f); t.face = T_GILLB; t.cap = .098f; t.ink = {232, 226, 216}; t.align = -1; o.r = {-e, 0, 0}; const char* T[3] = {"New York", "Public", "Library"}; for (int k = 0; k < 3; k++) { o.o = {e > 0 ? x0 - .10f : x1 + .10f, e * .0050f, .46f - .15f * k}; type(b, o, T[k], t); } }
        else { for (int k = 0; k < 9; k++) { const float z = .06f + .105f * k, a = hashf(k, 3), c = hashf(k, 5); P({{.05f + .3f * a, z}, {.55f + .4f * c, z + .10f + .05f * a}, {.60f + .38f * c, z + .13f + .04f * a}, {.08f + .3f * a, z + .012f}}, k % 3 ? Tint{36, 50, 90} : Tint{52, 70, 112}, .0006f + .0001f * k); } t.face = T_ROMAN; t.ink = {206, 212, 224}; t.cap = .150f; o.r = {0, 0, -1}; o.u = {-e, 0, 0}; const float m = (x0 + x1) / 2; t.fit = 1.92f; for (int k = 0; k < 2; k++) { o.o = {m - e * (k ? -.24f : .06f) + e * .02f, e * .0055f, H / 2}; type(b, o, k ? "COLUMBIA UNIVERSITY" : "THE EARTH INSTITUTE", t); } } }
    b.tint = {}; b.ink = ink;
}
// the tall black cloth of the college at the corner of Broadway and 116th Street (tour 12): name upward, a white field with a letter above, a white hem below. From the wall (x = 0) to -x
void collegeCloth(MeshBuilder& b, int l) {
    std::vector<Ink>* ink = b.ink; b.ink = nullptr; const float x0 = -.12f, x1 = -.96f, H = 4.1f;
    b.tint = {70, 70, 72}; for (float z : {0.f, H}) { b.cyl({.03f, 0, z}, {x1 - .08f, 0, z}, .018f, .016f, l ? 4 : 8, M_PAINT); if (l < 2) b.box({-.012f, -.05f, z - .08f}, {.03f, .05f, z + .08f}, M_PAINT); }
    for (int f = 0; f < 2; f++) { const float e = f ? 1.f : -1.f; auto P = [&](float z0, float z1, Tint t) { const int n = l > 1 ? 1 : std::max(1, int((z1 - z0) / .3f)); b.tint = t; for (int k = 0; k < n; k++) { const float a = mixf(z0, z1, float(k) / n), c = mixf(z0, z1, float(k + 1) / n); if (f) b.quad({x0, .003f, a}, {x1, .003f, a}, {x1, .003f, c}, {x0, .003f, c}, M_FABRIC); else b.quad({x1, -.003f, a}, {x0, -.003f, a}, {x0, -.003f, c}, {x1, -.003f, c}, M_FABRIC); } };
        P(.02f, .40f, {206, 206, 204}); P(.40f, 3.42f, {20, 20, 23}); P(3.42f, H - .02f, {206, 206, 204}); if (l > 1) continue;
        Type t; t.m = M_FABRIC; t.lod = l; t.cut = INK; t.face = T_GILL; t.cap = .40f; t.ink = {216, 216, 214}; t.fit = 2.44f; Spot o; o.n = {0, e, 0}; o.r = {0, 0, 1}; o.u = {e, 0, 0}; const float m = (x0 + x1) / 2; o.o = {m - e * .20f, e * .0055f, 1.91f}; type(b, o, "BARNARD", t);
        t.face = T_ROMAN; t.cap = .26f; t.fit = 0; t.ink = {96, 98, 104}; o.r = {-e, 0, 0}; o.u = {0, 0, 1}; o.o = {m, e * .0055f, 3.62f}; type(b, o, "B", t); }
    b.tint = {}; b.ink = ink;
}
// the cloth over the middle door of Barnard Hall (oct23 2400 and 2404): blue between two white fields, a letter in a ring, the name; hung by its bar from two lines a little before the wall. The college's own mark is not drawn
void doorCloth(MeshBuilder& b, int l) {
    std::vector<Ink>* ink = b.ink; b.ink = nullptr; const float W = 1.07f, H = 3.0f; auto P = [&](float z0, float z1, Tint t) { b.tint = t; const int n = l > 1 ? 1 : 4, m = l > 1 ? 1 : std::max(1, int((z1 - z0) / .35f)); for (int k = 0; k < m; k++) for (int j = 0; j < n; j++) { const float a = mixf(z0, z1, float(k) / m), c = mixf(z0, z1, float(k + 1) / m), x = mixf(-W, W, float(j) / n), q = mixf(-W, W, float(j + 1) / n); b.quad({x, -.003f, a}, {q, -.003f, a}, {q, -.003f, c}, {x, -.003f, c}, M_FABRIC); b.quad({q, .003f, a}, {x, .003f, a}, {x, .003f, c}, {q, .003f, c}, M_FABRIC); } };
    P(.02f, .92f, {214, 214, 212}); P(.92f, 2.46f, {52, 76, 116}); P(2.46f, H - .02f, {214, 214, 212});
    b.tint = {150, 152, 152}; for (float z : {0.f, H}) b.cyl({-W - .05f, 0, z}, {W + .05f, 0, z}, .014f, .014f, l ? 4 : 6, M_ALU); if (l < 2) { b.tint = {176, 172, 162}; for (float e : {-1.f, 1.f}) { b.cyl({e * (W + .03f), 0, H}, {e * 1.22f, .68f, H + 2.05f}, .005f, .005f, 3, M_FABRIC); b.cyl({e * (W + .03f), 0, 0}, {e * 1.30f, .62f, -.35f}, .004f, .004f, 3, M_FABRIC); } }
    if (l < 2) { const Tint C{218, 220, 222}; Type t; t.m = M_FABRIC; t.lod = l; t.cut = INK; t.face = T_ROMAN; t.ink = C; t.cap = .25f; Spot o; o.o = {0, -.0055f, 1.81f}; type(b, o, "B", t); t.cap = .175f; t.fit = 1.56f; o.o = {0, -.0055f, 1.12f}; type(b, o, "BARNARD", t);
        b.tint = C; const int n = l ? 20 : 40; for (int k = 0; k < n; k++) { const float a = 2 * PI * k / n, c = 2 * PI * (k + 1) / n; auto at = [&](float r, float u) { return vec3{r * std::sin(u), -.0055f, 1.935f + r * std::cos(u)}; }; b.quad(at(.330f, a), at(.330f, c), at(.345f, c), at(.345f, a), M_FABRIC); } }
    b.tint = {}; b.ink = ink;
}
static void wallCloths(World& w) {
    signProto(w, "bw_clothbar", {30, 90, 500}, collegeCloth);
    signProto(w, "bn_doorcloth", {30, 90, 500}, doorCloth); w.put("bn_doorcloth", {-185.28f, .60f, 46.12f}, PI / 2);
    w.put("bw_clothbar", {-163.50f, 199.02f, 47.9f}, PI); w.put("bw_clothbar", {-224.06f, 199.0f, 42.35f}, 0);      // Milbank Hall, at Broadway and at Claremont Avenue (oct23 2788 to 2804)
    w.put("bw_clothbar", {-164.98f, -88.52f, 43.85f}, PI / 2);
    signProto(w, "bw_cloth", {30, 90, 500}, [](MeshBuilder& b, int l) { wallCloth(b, l, false); }); signProto(w, "bw_clothred", {30, 90, 500}, [](MeshBuilder& b, int l) { wallCloth(b, l, true); });
    for (float y : {-281.2f, -289.0f}) w.put("bw_cloth", {-118.92f, y, w.groundZ(-121, y) + 5.0f}, 0); w.put("bw_clothred", {-119.12f, -318.6f, w.groundZ(-121, -318.6f) + 3.1f}, 0);
}
static Own reg({}, wallCloths);
