// The strip of setts between the Law School and the court of Wien Hall: five square beds of dark granite blocks under spreading junipers, each with a small conifer in its middle,
// and the pale coping under the railing on the edge. Sizes and places: drone film 270 s (camera solved on Wien's windows and the wall of the raised lawn, a few pixels)
// against the leaf-off orthophoto, which shows all five beds; the film sees three of them.
#include "campus.h"
#include "masonry.h"
#include "lettering.h"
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
// Pillar with the emergency telephone before the brick wall of the lookout (914): height, breadth, the two blue lamps and the notice in a pale frame with a red edge are from the film; no photograph shows it nearer,
// so panel, wording, door and bolts are a guess at the common type. Front towards -y. Four cameras hang on it at 2.02 to 2.28 m (area_clutter.cpp).
void phoneModel(World& w) {
    signProto(w, "rt_phone", {14, 45, 320}, [](MeshBuilder& b, int l) {
        const float h = .135f; const Tint K{34, 35, 38}, ST{178, 182, 186}, W{232, 233, 230}, BL{34, 62, 120}, RED{172, 40, 38}, LENS{60, 140, 235};
        auto sq = [&](float a, float r) { std::vector<vec2> p; const int n = l == 0 ? 4 : l == 1 ? 1 : 0; for (int q = 0; q < 4; q++) { const vec2 c{(q == 0 || q == 3 ? 1.f : -1.f) * (a - r), (q < 2 ? 1.f : -1.f) * (a - r)}; if (!n) { p.push_back(c * (a / (a - r))); continue; } for (int k = 0; k <= n; k++) { const float g = (q + float(k) / n) * PI / 2; p.push_back({c.x + r * std::cos(g), c.y + r * std::sin(g)}); } } return p; };
        auto prism = [&](float a, float r, float z0, float z1, float e, Mat m) { const std::vector<vec2> p = sq(a, r), q = sq(a - e, r - e); b.sweep(p, true, {{0, z0}, {0, z1 - e}, {-e, z1}}, 0, m); std::vector<vec3> f; for (auto& c : q) f.push_back({c.x, c.y, z1}); b.poly(f, m); };
        auto glow = [&](size_t v0) { for (; v0 < b.v.size(); v0++) { auto& x = b.v[v0].ex; x[0] = 92; x[1] = x[2] = x[3] = 0; } };      // faint light in the colour of the lens
        b.tint = K; prism(h, .024f, .010f, 2.742f, .004f, M_SASH); prism(.150f, .028f, 2.742f, 2.776f, .006f, M_SASH); prism(.185f, .020f, -.02f, .014f, .003f, M_SASH);
        if (l < 2) { b.tint = {150, 152, 154}; for (float x : {-.160f, .160f}) for (float y : {-.160f, .160f}) { if (!l) b.cyl({x, y, .013f}, {x, y, .017f}, .016f, .016f, 12, M_ALU); b.cyl({x, y, .013f}, {x, y, .029f}, .010f, .010f, 6, M_ALU); } }
        // lamp on the top and a small one on the front, each in a ring of steel
        const int S = l == 0 ? 24 : l == 1 ? 12 : 8; b.tint = ST; b.lathe({{.072f, 2.775f}, {.072f, 2.792f}, {.066f, 2.797f}, {.056f, 2.797f}}, S, {0, 0, 0}, M_ALU); { const size_t v0 = b.v.size(); b.tint = LENS; b.lathe({{.057f, 2.792f}, {.057f, 2.845f}, {.053f, 2.868f}, {.040f, 2.885f}, {.020f, 2.893f}, {0, 2.895f}}, S, {0, 0, 0}, M_SASH); glow(v0); }
        b.tint = ST; b.cyl({0, -h + .002f, 2.52f}, {0, -h - .010f, 2.52f}, .048f, .046f, S, M_ALU); { const size_t v0 = b.v.size(); b.tint = LENS; b.sphere({0, -h - .008f, 2.52f}, {.038f, .024f, .038f}, l ? 6 : 12, M_SASH); glow(v0); }
        // call panel: steel sheet with the loudspeaker's holes, a red button in a collar, a signal lamp
        const float yp = -h - .006f; plate(b, -.100f, .100f, 1.62f, 1.97f, yp, -h + .001f, M_ALU, ST, l ? 0 : .010f);
        b.tint = {140, 143, 146}; b.cyl({0, yp + .001f, 1.725f}, {0, yp - .007f, 1.725f}, .036f, .034f, l ? 10 : 24, M_ALU); b.tint = {184, 26, 30}; b.cyl({0, yp - .006f, 1.725f}, {0, yp - .017f, 1.725f}, .026f, .024f, l ? 8 : 20, M_PAINT);
        if (l) { b.tint = {52, 53, 55}; b.quad({-.042f, yp - .0008f, 1.852f}, {.042f, yp - .0008f, 1.852f}, {.042f, yp - .0008f, 1.932f}, {-.042f, yp - .0008f, 1.932f}, M_SASH); }
        else { auto dot = [&](float x, float z, float r, int n, Mat m) { std::vector<vec3> p; for (int k = 0; k < n; k++) p.push_back({x + r * std::cos(2 * PI * k / n), yp - .0008f, z + r * std::sin(2 * PI * k / n)}); b.poly(p, m); }; b.tint = {20, 20, 21}; for (int j = 0; j < 7; j++) for (int i = 0; i < 7 + (j & 1); i++) dot(-.036f + .012f * i - (j & 1) * .006f, 1.856f + .012f * j, .0036f, 6, M_DARK); b.tint = {60, 160, 70}; dot(.070f, 1.725f, .005f, 10, M_PAINT);
            b.tint = {120, 122, 125}; for (float x : {-.088f, .088f}) for (float z : {1.632f, 1.958f}) b.cyl({x, yp + .001f, z}, {x, yp - .0025f, z}, .0055f, .0045f, 10, M_ALU); }
        if (l < 2) { Type t; t.face = T_HELV; t.cap = .0135f; t.ink = {30, 31, 34}; t.lod = l; type(b, ahead(0, yp - .0006f, 1.783f), "PUSH FOR HELP", t); t.cap = .0095f; type(b, ahead(0, yp - .0006f, 1.655f), "HOLD UNTIL ANSWERED", t); }
        // the notice, broader than the pillar, on two straps
        b.tint = K; for (float z : {1.03f, 1.39f}) b.box({-.14f, -h - .022f, z - .02f}, {.14f, -h + .001f, z + .02f}, M_SASH, 8); const float yn = -h - .028f; plate(b, -.215f, .215f, .92f, 1.50f, yn, yn + .007f, M_PAINT, {204, 204, 199}, l ? 0 : .018f); plate(b, -.192f, .192f, .943f, 1.477f, yn - .001f, yn - .001f, M_PAINT, RED, l ? 0 : .010f); plate(b, -.180f, .180f, .955f, 1.465f, yn - .002f, yn - .002f, M_PAINT, BL, l ? 0 : .006f);
        if (l < 2) { Type t; t.face = T_HELV; t.ink = W; t.lod = l; auto L = [&](const char* s, float x, float z, float cap, int al) { t.cap = cap; t.align = al; type(b, ahead(x, yn - .0026f, z), s, t); }; L("EMERGENCY", 0, 1.395f, .040f, 0); L("TELEPHONE", 0, 1.335f, .040f, 0); const char* T[4] = {"1  Push the red button", "2  Wait for the officer to answer", "3  Say where you are and what is wrong", "4  Stay by the telephone if it is safe"}; for (int k = 0; k < 4; k++) L(T[k], -.160f, 1.255f - .038f * k, .0115f, -1); L("Open at all hours", 0, 1.055f, .018f, 0); L("Used for emergencies only", 0, .995f, .0125f, 0); if (!l) { b.tint = ST; for (float x : {-.203f, .203f}) for (float z : {.932f, 1.488f}) b.cyl({x, yn + .001f, z}, {x, yn - .003f, z}, .0055f, .0045f, 8, M_ALU); } }
        // the word down either side
        if (l < 2) for (float s : {-1.f, 1.f}) for (int k = 0; k < 9; k++) { const char c[2] = {"EMERGENCY"[k], 0}; Type t; t.face = T_HELV; t.cap = .092f; t.ink = W; t.lod = l; Spot o; o.o = {s * (h + .0006f), 0, 1.82f - .128f * k}; o.r = {0, s, 0}; o.n = {s, 0, 0}; type(b, o, c, t); }
        else { b.tint = {120, 121, 122}; for (float s : {-1.f, 1.f}) b.box({s > 0 ? h : -h - .002f, -.022f, .80f}, {s > 0 ? h + .002f : -h, .022f, 1.91f}, M_PAINT, s > 0 ? 1 : 2); }
        if (!l) {      // door at the back: seam, two hinges, lock
            b.tint = {8, 8, 9}; const float y0 = h - .001f, y1 = h + .0006f, X = .103f, Z0 = .30f, Z1 = 1.42f, g = .0016f; for (float x : {-X, X}) b.box({x - g, y0, Z0}, {x + g, y1, Z1}, M_DARK, 4); for (float z : {Z0, Z1}) b.box({-X, y0, z - g}, {X, y1, z + g}, M_DARK, 4); b.tint = K; for (float z : {.46f, 1.26f}) b.cyl({X + .004f, h + .003f, z - .035f}, {X + .004f, h + .003f, z + .035f}, .007f, .007f, 10, M_SASH); b.tint = ST; b.cyl({-.078f, h - .001f, .88f}, {-.078f, h + .005f, .88f}, .013f, .012f, 16, M_ALU); b.tint = {12, 12, 13}; b.box({-.0794f, h + .004f, .873f}, {-.0766f, h + .0056f, .887f}, M_DARK, 4); }
        b.tint = {}; }, true, true);
}
void build(World& w) {
    Rng g(270); for (float y : CY) bed(w, g, y);
    // coping under the railing: long flat stones, a hand proud of the setts
    auto& m = w.st; m.frame({0, 0, 0}); for (float y = -67.4f; y < -28.95f;) { const float L = std::min(g.range(1.45f, 1.55f), -28.92f - y); m.tint = mas::vary({226, 222, 212}, uint32_t(g.i(1 << 20)), .06f); m.box({208.06f, y + .003f, D - .32f}, {208.84f, y + L - .003f, D + .06f}, M_GRANITE); y += L; if (-28.92f - y < .3f) break; }
    phoneModel(w); w.put("rt_phone", {214.82f, -22.08f, w.groundZ(214.82f, -22.08f)}, .42f + PI); m.tint = {};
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
