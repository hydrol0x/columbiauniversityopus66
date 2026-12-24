// The strip of setts between the Law School and the court of Wien Hall: five square beds of dark granite blocks under spreading junipers, each with a small conifer in its middle,
// and the pale coping under the railing on the edge. Sizes and places: drone film 270 s (camera solved on Wien's windows and the wall of the raised lawn, a few pixels)
// against the leaf-off orthophoto, which shows all five beds; the film sees three of them.
#include "campus.h"
#include "masonry.h"
namespace {
const float D = 48.4f, CX = 200.2f, HS = 1.80f, H = .60f, T = .20f;      // middle of the beds, half their side, height, thickness of the blocks
const float CY[5] = {-31.3f, -37.4f, -43.5f, -49.6f, -55.7f};
void bed(World& w, Rng& g, float cy) {
    auto& m = w.st; const Tint K{120, 110, 108};
    for (int s = 0; s < 4; s++) {      // each side in three long blocks, the end of one side covering the next
        const float yaw = s * PI / 2; const vec2 o{CX + HS * std::sin(yaw) - HS * std::cos(yaw), cy - HS * std::cos(yaw) - HS * std::sin(yaw)}; m.frame({o.x, o.y, D}, yaw); float x = 0; const float L = 2 * HS - T, cut[3] = {g.range(1.05f, 1.25f), g.range(2.15f, 2.35f), L};
        for (int k = 0; k < 3; k++) { m.tint = mas::vary(K, uint32_t(g.i(1 << 20)), .09f); const float e = g.range(-.005f, .005f), b = .015f; const size_t v0 = m.v.size(); const float x0 = x + .003f, x1 = cut[k] - .003f; m.box({x0, e, -.05f}, {x1, T, H - b}, M_GRANITE, 16 | 32);
            // worn upper edge, paler than the face
            m.quad({x0, e, H - b}, {x1, e, H - b}, {x1, e + b, H}, {x0, e + b, H}, M_GRANITE); const Tint t = m.tint; m.tint = {uint8_t(std::min(255, t.r + 52)), uint8_t(std::min(255, t.g + 50)), uint8_t(std::min(255, t.b + 46))}; m.quad({x0, e + b, H}, {x1, e + b, H}, {x1, T, H}, {x0, T, H}, M_GRANITE); m.tint = t; mas::rain(m, v0, H + .25f); x = cut[k]; }
    }
    m.frame({0, 0, 0}); m.tint = {};
}
void build(World& w) {
    Rng g(270); for (float y : CY) bed(w, g, y);
    // coping under the railing: long flat stones, a hand proud of the setts
    auto& m = w.st; m.frame({0, 0, 0}); for (float y = -67.4f; y < -28.95f;) { const float L = std::min(g.range(1.45f, 1.55f), -28.92f - y); m.tint = mas::vary({226, 222, 212}, uint32_t(g.i(1 << 20)), .06f); m.box({208.06f, y + .003f, D - .32f}, {208.84f, y + L - .003f, D + .06f}, M_GRANITE); y += L; if (-28.92f - y < .3f) break; }
    // pillar with the emergency telephone before the brick wall of the lookout: two blue lamps, a notice in a pale frame with a red edge (914)
    { const vec2 o{214.82f, -22.08f}; const float z = w.groundZ(o.x, o.y); m.frame({o.x, o.y, z}, .42f); m.tint = {34, 35, 38}; m.box({-.135f, -.135f, 0}, {.135f, .135f, 2.74f}, M_SASH, 16); m.box({-.17f, -.17f, -.01f}, {.17f, .17f, .05f}, M_SASH, 16); m.box({-.15f, -.15f, 2.74f}, {.15f, .15f, 2.78f}, M_SASH); m.tint = {150, 154, 158}; m.box({-.10f, .135f, 1.66f}, {.10f, .150f, 1.98f}, M_ALU, 4); m.tint = {26, 27, 30}; m.box({-.07f, .150f, 1.74f}, {.07f, .153f, 1.94f}, M_SASH, 4);
      m.tint = {60, 150, 230}; m.lathe({{.05f, 2.78f}, {.055f, 2.81f}, {.045f, 2.87f}, {0, 2.89f}}, 14, {-.05f, 0, 0}, M_PAINT); m.sphere({-.08f, .145f, 2.52f}, {.04f, .03f, .05f}, 10, M_PAINT);
      m.tint = {206, 206, 202}; m.box({-.215f, .150f, 0.92f}, {.215f, .172f, 1.50f}, M_PAINT); m.box({-.07f, .150f, 1.50f}, {.07f, .166f, 1.56f}, M_PAINT); m.tint = {176, 74, 62}; m.box({-.185f, .160f, 0.95f}, {.185f, .1745f, 1.45f}, M_PAINT, 4); m.tint = {36, 66, 124}; m.box({-.170f, .160f, 0.98f}, {.170f, .1760f, 1.39f}, M_PAINT, 4); m.tint = {214, 214, 206}; m.box({-.075f, .160f, 1.05f}, {.080f, .1772f, 1.13f}, M_PAINT, 4); m.tint = {120, 140, 176}; for (float h : {1.20f, 1.24f, 1.28f, 1.32f}) m.box({-.13f, .160f, h}, {h > 1.30f ? .13f : .06f, .1772f, h + .012f}, M_PAINT, 4); m.frame({0, 0, 0}); m.tint = {}; }
}
void plants(World& w) {
    Rng g(27); int n = 0; for (float cy : CY) {
        const float z = D + H - .09f; for (int k = 0; k < 12; k++) { const float a = k * PI / 6 + g.range(-.15f, .15f), q = 1.32f / std::max(std::fabs(std::cos(a)), std::fabs(std::sin(a))) * .98f, r = std::min(q, 1.62f); plant(w, "juniper", CX + r * std::cos(a), cy + r * std::sin(a), g.range(.78f, .98f), g.range(.42f, .60f), {uint8_t(206 + g.i(30)), uint8_t(232 + g.i(24)), uint8_t(168 + g.i(28))}, z); }
        for (int k = 0; k < 6; k++) { const float a = k * PI / 3 + g.range(-.3f, .3f), r = .72f; plant(w, "juniper", CX + r * std::cos(a), cy + r * std::sin(a), g.range(.75f, .9f), g.range(.5f, .68f), {uint8_t(200 + g.i(30)), uint8_t(228 + g.i(28)), uint8_t(164 + g.i(28))}, z); }
        plant(w, "arbor", CX - .1f, cy, .36f, n ? 1.95f : 2.05f, n ? Tint{190, 206, 180} : Tint{255, 206, 128}, z); n++; }      // the first one is dying, yellow and brown
}
}  // namespace
void revsonTerraceGround(World& w) { auto& G = w.ground["mulch"]; const float r = HS - T + .02f, z = D + H - .10f; for (float y : CY) { const vec3 a{CX - r, y - r, z}, b{CX + r, y - r, z}, c{CX + r, y + r, z}, d{CX - r, y + r, z}; G.push_back({a, b, c}); G.push_back({a, c, d}); } }
static Own reg({}, build); static Own regP({}, plants, 2);
