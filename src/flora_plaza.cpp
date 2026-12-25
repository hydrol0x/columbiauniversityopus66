// The plaza between the International Affairs building, East Campus and the Law School in the warm half of the year: what grows in the black tubs, where they and the long tables stood on the walk of early autumn.
// Places solved from cameras on the panels of the low East Campus wing (884, 890, 896, 902, 908); the winter keeps the places of the drone film.
#include "flora.h"
#include "campus.h"
void greenTub(World& w, vec3 p, uint64_t seed, float s);      // area_revsoncourt.cpp
void clearBed(World& w, float x0, float y0, float x1, float y1);      // flora_beds.cpp
namespace {
constexpr float D = 48.4f;
void both(World& w, bool warm, vec2 q, float r, std::initializer_list<const char*> L) { for (auto* n : L) { const int k = w.proto(n); if (k < 0) continue; bool any = false; for (auto& i : w.inst[size_t(k)]) any |= length(vec2{i.p.x - q.x, i.p.y - q.y}) < r; if (any) onlyIn(w, n, warm, q.x, q.y, r); } }
const std::initializer_list<const char*> TUB{"rv_planter", "rv_planter_s", "rv_run0", "rv_run1", "rv_run2", "rv_mat0", "rv_mat1"}, TABLE{"tb_plank", "tb_pbench"}, CAFE{"tb_cafe", "tb_chair"};
}
void ivy(World& w, vec3 p, float s, Rng& g) { const uint8_t v = uint8_t(205 + g.i(50)); w.put(g.i(2) ? "rv_mat0_warm" : "rv_mat1_warm", p, g.f() * 6.283f, 0, 0, {uint8_t(v * .96f), v, uint8_t(v * .86f)}, s, g.f()); }
void sparse(World& w, vec2 p, Rng& g) { for (int k = 0; k < 2; k++) ivy(w, {p.x + g.range(-.28f, .28f), p.y + g.range(-.28f, .28f), D + .74f}, g.range(.45f, .65f), g); }
void floraPlaza(World& w) {
    struct Tub { const char* sp; float x, y, h, r; bool ivy = false; }; Rng g(850); for (const char* n : {"rv_mat0", "rv_mat1"}) if (const int k = w.proto(n); k >= 0 && w.proto(std::string(n) + "_warm") < 0) { Proto q = w.protos[size_t(k)]; q.name = std::string(n) + "_warm"; w.addProto(std::move(q)); }
    // tubs that stand where the drone saw them, with what grows in them in summer
    for (const Tub& t : {Tub{"purplevase", 178.7f, -1.0f, 1.85f, .95f}, {"greenvase", 179.0f, 10.8f, 2.0f, .62f}, {"greenvase", 201.3f, 10.6f, 2.0f, .85f}, {"purplevase", 201.3f, -2.0f, 1.75f, .80f}, {"greenvase", 184.95f, -19.15f, 1.6f, .7f}, {"purplevase", 191.8f, -19.15f, 1.6f, .7f}, {"greenvase", 197.65f, -19.2f, 1.6f, .7f}}) { clearBed(w, t.x - .7f, t.y - .7f, t.x + .7f, t.y + .7f); flora(w, t.sp, t.x, t.y, t.h, t.r, {}, D + .73f); }
    // the row on the south side of Pulitzer's walk: loose green shrubs in the tubs under ivy, dark purple ones in the others (sept 108 to 118)
    { int k = 0; for (float x : {-58.12f, -61.75f, -65.42f, -68.85f, -72.45f}) { both(w, false, {x, -145.82f}, .5f, {"sw_magnolia0", "sw_magnolia1"}); const float z = w.groundZ(x, -145.82f) + .84f; flora(w, k & 1 ? "purplevase" : "greenvase", x, -145.82f, k == 1 ? 1.95f : 1.6f + .1f * float(k % 3), k == 1 ? 1.05f : .80f + .06f * float(k % 3), {}, z); k++; } }
    // tubs that had gone from their winter places
    for (vec2 q : {vec2{183.0f, 14.5f}, vec2{195.2f, 14.5f}, vec2{193.5f, -4.25f}, vec2{185.1f, -4.25f}, vec2{171.6f, -1.6f}}) { both(w, false, q, 1.0f, TUB); clearBed(w, q.x - .7f, q.y - .7f, q.x + .7f, q.y + .7f); }
    // and stood out on the open plaza
    // these are narrower than the ones on the court: .70 m across at a height of .84 (896 to 908)
    if (const int k = w.proto("rv_planter"); k >= 0 && w.proto("rv_planter_s") < 0) { Proto q = w.protos[size_t(k)]; q.name = "rv_planter_s"; for (auto& l : q.lod) for (auto& v : l.v) { v.p.x *= .76f; v.p.y *= .76f; } w.addProto(std::move(q)); }
    int n = 0; for (const Tub& t : {Tub{"purplevase", 207.0f, 15.3f, 1.65f, .85f, true}, {"greenvase", 206.4f, 7.7f, 2.35f, 1.15f}, {"greenvase", 206.0f, .6f, 1.55f, .75f}, {"purplevase", 207.05f, -6.75f, 1.75f, .92f}, {"greenvase", 216.4f, .2f, 2.30f, 1.18f}, {"purplevase", 216.2f, -7.2f, 1.60f, .95f, true}, {"greenvase", 229.5f, 7.3f, 1.35f, .55f}, {"greenvase", 229.5f, 2.7f, 1.45f, .55f}, {"purplevase", 229.5f, -1.0f, 1.35f, .60f}, {"purplevase", 228.7f, -8.1f, 1.60f, .90f, true}}) {
        const float yaw = .06f * std::sin(n * 2.7f); w.put("rv_planter_s", {t.x, t.y, D}, yaw, 0, 0, {}, 1, .5f); if (t.ivy) greenTub(w, {t.x, t.y, D}, uint64_t(940 + n), .76f); else sparse(w, {t.x, t.y}, g); n++; both(w, true, {t.x, t.y}, 1.0f, TUB); flora(w, t.sp, t.x, t.y, t.h, t.r, {}, D + .73f); }
    // the long tables (their length along y before turning): five in a column across the plaza, more towards East Campus
    for (float y : {16.7f, 11.3f, 6.7f, 1.5f}) both(w, false, {207.9f, y}, 2.9f, TABLE);
    for (vec3 q : {vec3{212.2f, 15.7f, 1}, vec3{212.0f, 10.6f, -2}, vec3{211.7f, 5.4f, 1.5f}, vec3{212.4f, .5f, -1}, vec3{212.1f, -4.2f, 2}, vec3{221.0f, 10.8f, 3}, vec3{221.6f, 4.6f, 0}, vec3{222.4f, -1.4f, -2}, vec3{225.3f, -6.4f, 88}}) {
        const float a = (q.z + 90) * PI / 180, c = std::cos(a), z = std::sin(a); w.put("tb_plank", {q.x, q.y, D}, a, 0, 0, {214, 212, 212}); for (int e : {-1, 1}) { const float u = .74f * e + .03f * std::sin(q.x * 3 + e), v = .05f * std::sin(q.y * 5 + e); w.put("tb_pbench", {q.x + c * u - z * v, q.y + z * u + c * v, D}, a + .02f * std::sin(q.y + e * 2), 0, 0, {206, 205, 206}); } both(w, true, {q.x, q.y}, 1.6f, TABLE); }
    both(w, false, {182.8f, -4.45f}, 1.4f, CAFE); both(w, false, {196.9f, -4.45f}, 1.4f, CAFE);
    // the two bowls: an open little tree with yellow-green leaves instead of the bare one
    for (vec2 q : {vec2{178.6f, 4.3f}, vec2{201.2f, 4.4f}}) { coldTrees().push_back({q.x, q.y, .6f}); flora(w, "fantree", q.x, q.y, 2.75f, 1.25f, {}, D + .60f); }
    // four round tables that only the aerial showed
    for (float y : {10.f, 3.6f, -2.6f, -10.f}) both(w, false, {218.6f, y}, .5f, {"tb_strap3"});
    // the clipped block at the head of the lane: taller and uneven, bronze in its green (854, 858)
    both(w, false, {171.9f, 13.5f}, 3.8f, {"shrub_yewblock_0"}); for (float x : {171.23f, 172.57f}) for (int k = 0; k < 3; k++) warmShrub(w, "thujablock", 0, 1, 1, {x, 11.17f + 2.33f * k, D + .55f}, 1.20f, 1.78f, PI / 2 + PI * ((k + int(x)) & 1), {}, 1.42f);
    // round the sunken court the ivy closes over the ground by May (868, 884)
    const float X0 = 181.1f, X1 = 199.0f, Y0 = -2.0f, Y1 = 11.6f, R = 1.24f, Z = 48.59f, A = .26f; for (float x = X0 - R + .1f; x < X1 + R; x += A) for (float y = Y0 - R + .1f; y < Y1 + R; y += A) { if (x > X0 - .05f && x < X1 + .05f && y > Y0 - .05f && y < Y1 + .05f) continue; { const uint8_t v = uint8_t(196 + g.i(59)); w.put(g.i(2) ? "rv_mat0_warm" : "rv_mat1_warm", {x + g.range(-.1f, .1f), y + g.range(-.1f, .1f), Z + g.range(-.02f, .03f)}, g.f() * 6.283f, 0, 0, {uint8_t(v * .55f), uint8_t(v * .67f), uint8_t(v * .43f)}, g.range(.85f, 1.15f), g.f()); } }
    // and hangs over its rim in loose runners where the narrow leaves of the cold half stand (872, 884)
    for (const char* n : {"rv_fringe0", "rv_fringe1"}) if (const int k = w.proto(n); k >= 0) {
        const std::string c = std::string(n) + "_cold"; if (w.proto(c) < 0) { Proto q = w.protos[size_t(k)]; q.name = c; w.addProto(std::move(q)); } auto& I = w.inst[size_t(k)]; auto& J = w.inst[size_t(w.proto(c))];
        auto rim = [&](const Inst& i) { return i.p.z > 47.5f && i.p.x > X0 - 1 && i.p.x < X1 + 1 && i.p.y > Y0 - 1 && i.p.y < Y1 + 1; }; for (auto& i : I) if (rim(i)) J.push_back(i); I.erase(std::remove_if(I.begin(), I.end(), rim), I.end()); }
    for (const char* n : {"rv_run0", "rv_run1", "rv_run2"}) if (const int k = w.proto(n); k >= 0 && w.proto(std::string(n) + "_warm") < 0) { Proto q = w.protos[size_t(k)]; q.name = std::string(n) + "_warm"; w.addProto(std::move(q)); }
    const vec3 q[4] = {{X0 + .02f, Y0 + .02f, Z}, {X0 + .02f, Y1 - .02f, Z}, {X1 - .02f, Y1 - .02f, Z}, {X1 - .02f, Y0 + .02f, Z}}; if (w.proto("rv_run0_warm") >= 0) for (int e = 0; e < 4; e++) { const vec3 a = q[e], d = q[(e + 1) & 3] - a; const float L = length(d), yaw = std::atan2(d.y, d.x);
        for (int k = 0; k < int(L * 7); k++) { const float t = g.f(), s = .5f + .5f * std::sin(t * L * 1.7f + e) * std::sin(t * L * .63f); const uint8_t v = uint8_t(190 + g.i(60)); const std::string n = "rv_run" + std::to_string(g.i(3)) + "_warm"; w.put(n.c_str(), a + d * t + vec3{0, 0, g.range(-.03f, .02f)}, yaw + g.gauss() * .12f, 0, 0, {uint8_t(v * .84f), uint8_t(v * .90f), uint8_t(v * .60f)}, g.range(.5f, .8f) + .6f * s * s, g.f()); } }
    if (w.proto("rv_run0_warm") >= 0) for (vec3 q : {vec3{193.75f, 196.7f, 50.57f}, vec3{181.9f, 185.45f, 50.61f}}) for (int k = 0; k < 46; k++) { const float t = g.f(), s = .5f + .5f * std::sin(t * 9.f + q.x), v = g.range(.78f, 1.f); const std::string n = "rv_run" + std::to_string(g.i(3)) + "_warm"; w.put(n.c_str(), {mixf(q.x, q.y, t), 21.53f, q.z + g.range(-.02f, .04f)}, g.gauss() * .16f, 0, 0, {uint8_t(200 * v), uint8_t(226 * v), uint8_t(122 * v)}, g.range(.5f, .9f) + .8f * s * s, g.f()); }      // thin shoots that hang down over the concrete by the steps of International Affairs (874 to 882)
}
