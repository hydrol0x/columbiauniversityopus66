// The bronzes along the walk and what stands round them: the paved court of the Scholar's Lion with its stone benches, tubs and kerbs.
// Places were triangulated from the walking tour (seconds 426 to 446) against the campus model; the figures come from tools/blender/b_statues.py.
#include "campus.h"
namespace {
const Tint PALE{250, 248, 246}, KERBS{232, 226, 222};
void addProto(World& w, const char* name, MeshBuilder& m, float dist, bool collide) {
    Proto p; p.name = name; p.nlod = 1; p.dist[0] = dist; p.collide = collide; p.radius = 0; for (auto& v : m.v) { p.radius = std::max(p.radius, length(v.p)); v.ex[0] = 128; v.ex[2] = 255; v.ex[3] = 0; v.ex[1] = 0; } p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p));
}
void stretched(World& w, const char* from, const char* to, vec3 k) {       // a copy of a model with other proportions
    int id = w.proto(from); if (id < 0) return; Proto p = w.protos[size_t(id)]; p.name = to; p.radius *= std::max(k.x, std::max(k.y, k.z));
    for (auto& l : p.lod) for (auto& v : l.v) { v.p = {v.p.x * k.x, v.p.y * k.y, v.p.z * k.z}; vec3 n = unpackN(v.n); v.n = packN(normalize(vec3{n.x / k.x, n.y / k.y, n.z / k.z})); } w.addProto(std::move(p));
}
void put(World& w, const char* n, float x, float y, float yaw = 0, Tint t = {}, float s = 1) { w.put(n, {x, y, w.groundZ(x, y)}, yaw * PI / 180, 0, 0, t, s); }
void slab(World& w, vec3 a, vec3 b, Mat m, Tint t) { w.st.frame({0, 0, 0}); w.st.tint = t; w.st.box(a, b, m, 16); w.st.tint = {}; }
// round tub of cast stone with a rolled, slightly wavy rim, and the clipped box ball in it
void tub(World& w, float x, float y, uint32_t seed) {
    const float z = w.groundZ(x, y); put(w, "st_tub", x, y, float(seed % 360)); const int card = w.proto("hedge_card"); if (card < 0) return; Rng g(seed);
    for (int k = 0; k < 520; k++) { float a = g.f() * 6.283f, h = g.range(-.35f, 1.f), c = std::sqrt(1 - h * h); w.put(card, {x + .43f * c * std::cos(a), y + .43f * c * std::sin(a), z + .84f + .39f * h}, a + PI / 2 + g.gauss() * .4f, 0, 0, {uint8_t(126 + g.range(0, 40)), uint8_t(136 + g.range(0, 34)), 104}, g.range(.42f, .62f), g.f()); }
}
void lionCourt(World& w) {
    for (float x : {-46.70f, -51.45f}) put(w, "st_slabbench", x, 58.38f, 0, PALE); put(w, "st_slabbench", -54.10f, 60.75f, 90, PALE);
    tub(w, -53.75f, 58.30f, 11); tub(w, -53.80f, 63.05f, 23);
    const float z = w.groundZ(-50, 58.0f); slab(w, {-54.75f, 57.62f, z - .1f}, {-44.35f, 57.86f, z + .045f}, M_LIMESTONE, KERBS); slab(w, {-54.75f, 57.86f, z - .1f}, {-54.55f, 63.6f, z + .045f}, M_LIMESTONE, KERBS);
}
void build(World& w) {
    stretched(w, "stone_bench", "st_slabbench", {1.227f, 1.03f, 1.03f});
    { MeshBuilder m; m.tint = {236, 226, 208}; m.lathe({{.26f, 0}, {.27f, .03f}, {.265f, .05f}, {.345f, .47f}, {.36f, .475f}, {.365f, .50f}, {.352f, .515f}, {.372f, .60f}, {.40f, .605f}, {.42f, .625f}, {.42f, .655f}, {.40f, .672f}, {.365f, .67f}, {.34f, .60f}}, 28, {0, 0, 0}, M_LIMESTONE);
      for (auto& v : m.v) { float a = std::atan2(v.p.y, v.p.x); if (v.p.z > .59f) v.p.z += .008f * std::sin(a * 11); } m.tint = {60, 52, 44}; m.lathe({{.36f, .61f}, {.02f, .63f}}, 20, {0, 0, 0}, M_LITTER);
      size_t v0 = m.v.size(); m.tint = {86, 98, 70}; m.sphere({0, 0, .84f}, {.40f, .40f, .37f}, 20, M_HEDGE, -.6f); for (size_t i = v0; i < m.v.size(); i++) { auto& p = m.v[i].p; float n = 1 + .035f * std::sin(p.x * 23 + 1.3f) * std::sin(p.y * 19) * std::sin(p.z * 21); p.x *= n; p.y *= n; } addProto(w, "st_tub", m, 180, true); }
    lionCourt(w);
    if (w.proto("great_pan") >= 0) w.put("great_pan", {-55.0f, -30.35f, w.groundZ(-55.0f, -30.35f)}, -PI / 2);      // Barnard's Great God Pan west of Low, looking towards Lewisohn: base 2.9 x 1.15 m and knee 1.95 m high in the 2017 lidar
    { const float g = w.groundZ(-58.6f, -30.3f); slab(w, {-58.65f, -32.9f, g - .1f}, {-58.3f, -27.7f, g + .03f}, M_SETT, {200, 190, 176}); }      // rim of cobbles along the gravel
    if (w.proto("marteleur") >= 0) w.put("marteleur", {45.21f, 152.99f, 46.68f}, -PI / 2);      // Meunier's hammerman on the lawn before the computer science floor
}
}  // namespace
static Own reg({}, build, 2);
