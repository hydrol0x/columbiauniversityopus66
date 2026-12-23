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
    // post with the emergency telephone before the brick wall of the lookout
    { const vec2 o{214.9f, -22.15f}; const float z = w.groundZ(o.x, o.y); m.frame({o.x, o.y, z}); m.tint = {34, 35, 38}; m.cyl({0, 0, 0}, {0, 0, 2.75f}, .065f, .055f, 14, M_SASH); m.lathe({{.13f, 0}, {.13f, .03f}, {.075f, .06f}}, 14, {0, 0, 0}, M_SASH); m.lathe({{.055f, 2.75f}, {.075f, 2.78f}, {.045f, 2.86f}, {0, 2.88f}}, 12, {0, 0, 0}, M_SASH); m.tint = {212, 214, 214}; m.box({-.15f, -.20f, 1.05f}, {.15f, -.06f, 1.60f}, M_PAINT); m.box({-.30f, -.17f, 1.10f}, {-.15f, .02f, 1.55f}, M_PAINT); m.tint = {168, 34, 36}; m.box({-.151f, -.204f, 1.44f}, {.151f, -.19f, 1.56f}, M_PAINT, 8); m.tint = {38, 62, 128}; m.box({-.10f, -.204f, 1.14f}, {.10f, -.19f, 1.36f}, M_PAINT, 8); m.frame({0, 0, 0}); m.tint = {}; }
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
