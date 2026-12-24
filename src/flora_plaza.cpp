// The plaza between the International Affairs building, East Campus and the Law School in the warm half of the year: what grows in the black tubs, where they and the long tables stood on the walk of early autumn.
// Places solved from cameras on the panels of the low East Campus wing (884, 890, 896, 902, 908); the winter keeps the places of the drone film.
#include "flora.h"
#include "campus.h"
void greenTub(World& w, vec3 p, uint64_t seed);      // area_revsoncourt.cpp
void clearBed(World& w, float x0, float y0, float x1, float y1);      // flora_beds.cpp
namespace {
constexpr float D = 48.4f;
void both(World& w, bool warm, vec2 q, float r, std::initializer_list<const char*> L) { for (auto* n : L) { const int k = w.proto(n); if (k < 0) continue; bool any = false; for (auto& i : w.inst[size_t(k)]) any |= length(vec2{i.p.x - q.x, i.p.y - q.y}) < r; if (any) onlyIn(w, n, warm, q.x, q.y, r); } }
const std::initializer_list<const char*> TUB{"rv_planter", "rv_run0", "rv_run1", "rv_run2", "rv_mat0", "rv_mat1"}, TABLE{"tb_plank", "tb_pbench"}, CAFE{"tb_cafe", "tb_chair"};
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
    int n = 0; for (const Tub& t : {Tub{"purplevase", 207.0f, 15.3f, 1.65f, .85f, true}, {"greenvase", 206.4f, 7.7f, 2.35f, 1.15f}, {"greenvase", 206.0f, .6f, 1.55f, .75f}, {"purplevase", 207.05f, -6.75f, 1.75f, .92f}, {"greenvase", 216.4f, .2f, 2.30f, 1.18f}, {"purplevase", 216.2f, -7.2f, 1.60f, .95f, true}, {"greenvase", 229.5f, 7.3f, 1.35f, .55f}, {"greenvase", 229.5f, 2.7f, 1.45f, .55f}, {"purplevase", 229.5f, -1.0f, 1.35f, .60f}, {"purplevase", 228.7f, -8.1f, 1.60f, .90f, true}}) {
        const float yaw = .06f * std::sin(n * 2.7f); w.put("rv_planter", {t.x, t.y, D}, yaw, 0, 0, {}, 1, .5f); if (t.ivy) greenTub(w, {t.x, t.y, D}, uint64_t(940 + n)); else sparse(w, {t.x, t.y}, g); n++; both(w, true, {t.x, t.y}, 1.0f, TUB); flora(w, t.sp, t.x, t.y, t.h, t.r, {}, D + .73f); }
    // the long tables (their length along y before turning): five in a column across the plaza, more towards East Campus
    for (float y : {16.7f, 11.3f, 6.7f, 1.5f}) both(w, false, {207.9f, y}, 2.9f, TABLE);
    for (vec3 q : {vec3{212.2f, 15.7f, 1}, vec3{212.0f, 10.6f, -2}, vec3{211.7f, 5.4f, 1.5f}, vec3{212.4f, .5f, -1}, vec3{212.1f, -4.2f, 2}, vec3{221.0f, 10.8f, 3}, vec3{221.6f, 4.6f, 0}, vec3{222.4f, -1.4f, -2}, vec3{225.3f, -6.4f, 88}}) {
        const float a = (q.z + 90) * PI / 180, c = std::cos(a), z = std::sin(a); w.put("tb_plank", {q.x, q.y, D}, a, 0, 0); for (int e : {-1, 1}) { const float u = .74f * e + .03f * std::sin(q.x * 3 + e), v = .05f * std::sin(q.y * 5 + e); w.put("tb_pbench", {q.x + c * u - z * v, q.y + z * u + c * v, D}, a + .02f * std::sin(q.y + e * 2), 0, 0); } both(w, true, {q.x, q.y}, 1.6f, TABLE); }
    both(w, false, {182.8f, -4.45f}, 1.4f, CAFE); both(w, false, {196.9f, -4.45f}, 1.4f, CAFE);
    // the two bowls: an open little tree with yellow-green leaves instead of the bare one
    for (vec2 q : {vec2{178.6f, 4.3f}, vec2{201.2f, 4.4f}}) { coldTrees().push_back({q.x, q.y, .6f}); flora(w, "fantree", q.x, q.y, 2.75f, 1.25f, {}, D + .60f); }
    // four round tables that only the aerial showed
    for (float y : {10.f, 3.6f, -2.6f, -10.f}) both(w, false, {218.6f, y}, .5f, {"tb_strap3"});
    // the clipped block at the head of the lane: taller and uneven, bronze in its green (854, 858)
    both(w, false, {171.9f, 13.5f}, 3.8f, {"shrub_yewblock_0"}); for (float x : {171.23f, 172.57f}) for (int k = 0; k < 3; k++) warmShrub(w, "thujablock", 0, 1, 1, {x, 11.17f + 2.33f * k, D + .55f}, 1.20f, 1.78f, PI / 2 + PI * ((k + int(x)) & 1), {}, 1.42f);
    // round the sunken court the ivy closes over the ground by May (868, 884)
    const float X0 = 181.1f, X1 = 199.0f, Y0 = -2.0f, Y1 = 11.6f, R = 1.24f, Z = 48.55f, A = .36f; for (float x = X0 - R + .1f; x < X1 + R; x += A) for (float y = Y0 - R + .1f; y < Y1 + R; y += A) { if (x > X0 - .05f && x < X1 + .05f && y > Y0 - .05f && y < Y1 + .05f) continue; ivy(w, {x + g.range(-.1f, .1f), y + g.range(-.1f, .1f), Z}, g.range(.85f, 1.15f), g); }
}
