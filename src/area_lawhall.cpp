// What one sees through the clear panes on either side of the plaza doors of Jerome Greene Hall: the hall behind the entrance, the board wall under the library's name, the bare wall and the white rail of the stair to the right.
// After two photographs taken square on from the plaza (April 2017 by day, June 2013 at dusk): places along the front from them, how deep things stand is judged by eye. What is a guess: the floor, the back of the hall north of the
// ochre wall, the console under the lamp. The set carries its own light (gbuffer.frag, vE.z = 0) and is left out as long as the true rooms are shown.
#include "campus.h"
namespace {
const float XG = 162.85f, FL = 50.12f, CE = 53.20f, ENT = -64.9f, YN = -55.72f, YS = -73.10f, XB = 170.6f;      // the glass, floor, ceiling, middle of the doors, ends of the set, its back wall
struct Hall {
    MeshBuilder& m; std::vector<vec4> lamps;
    void lit(size_t v0, float k = 1) { for (size_t i = v0; i < m.v.size(); i++) { auto& v = m.v[i]; const vec3 n = unpackN(v.n); float e = .035f; for (auto& l : lamps) { const vec3 d = vec3{l.x, l.y, l.z} - v.p; const float r2 = dot(d, d); if (r2 < 40) e += l.w * std::max(.02f, dot(d, n) / std::sqrt(r2 + .01f)) / (r2 + .22f); }
        const float corner = 1 - .35f * std::exp(-(v.p.z - FL) * 5) - .25f * std::exp(-(CE - v.p.z) * 4), day = .55f * std::exp((XG - v.p.x) * .42f) * (n.x < -.5f ? 1.f : n.z > .5f ? .9f : .45f); v.ex[0] = uint8_t(255 * std::sqrt((stays ? .125f : 1.f) * clampf(.075f * k * corner * (1 - std::exp(-1.5f * e)), 0, 1))); v.ex[1] = uint8_t(255 * std::sqrt(clampf(day * corner, .003f, 1))); v.ex[2] = 0; v.ex[3] = stays ? 254 : plain ? 4 : 0; } }
    bool stays = false /* beside the true rooms, not in their place: mark 254 (gbuffer.vert), its lamps count eight times */, plain = false;      // painted walls: with vE.w over .014 the shader leaves out its clouds and grain (indoors() in palestone.glsl)
    void face(vec3 a, vec3 b, vec3 c, vec3 d, Tint t, float cell = .42f) { const size_t v0 = m.v.size(); m.tint = t; const int nu = std::max(1, int(length(b - a) / cell + .5f)), nv = std::max(1, int(length(d - a) / cell + .5f)); auto P = [&](int i, int j) { const float u = float(i) / nu, q = float(j) / nv; return mix(mix(a, b, u), mix(d, c, u), q); }; for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) m.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), M_SASH); plain = true; lit(v0); plain = false; }
    void wall(vec2 a, vec2 b, float z0, float z1, Tint t, float cell = .42f) { face({a.x, a.y, z0}, {b.x, b.y, z0}, {b.x, b.y, z1}, {a.x, a.y, z1}, t, cell); }      // seen with a at the left
    void box(vec3 a, vec3 b, Tint t, int skip = 0) { const size_t v0 = m.v.size(); m.tint = t; m.box(a, b, M_SASH, skip); lit(v0); }
    void tube(const std::vector<vec3>& p, float r, Tint t) { const size_t v0 = m.v.size(); m.tint = t; m.tube(p, r, 8, M_SASH); lit(v0); }
    void glow(size_t v0, float e) { for (size_t i = v0; i < m.v.size(); i++) { auto& x = m.v[i].ex; x[0] = uint8_t(255 * std::sqrt(e)); x[1] = x[2] = x[3] = 0; } }
};
void build(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); Hall h{m, {}};
    const Tint BEIGE{204, 180, 148}, OCHRE{204, 146, 74}, BOARD{150, 158, 148}, BARE{170, 160, 146}, CEIL{216, 204, 186}, FLOOR{168, 154, 134};
    // small lamps let into the ceiling in rows of 1.7 m
    std::vector<vec3> can; for (float x : {164.1f, 165.8f, 167.5f, 169.2f}) for (float y = -72.4f; y < YN; y += 1.7f) { if (y < -68.0f && x > 163.5f && x < 170) { if (x > 164.5f) continue; } if (y > -59.6f && x > 164) continue; can.push_back({x, y, CE}); }
    for (auto& c : can) h.lamps.push_back({c.x, c.y, CE - .25f, .52f}); h.lamps.push_back({170.1f, -66.35f, 51.95f, .85f}); h.lamps.push_back({168.2f, -61.5f, 52.2f, .9f});      // the lamp on the console; something bright round the corner on the ochre wall
    h.face({XG, YS, FL}, {XB, YS, FL}, {XB, YN, FL}, {XG, YN, FL}, FLOOR, .6f); h.face({XG, YN, CE}, {XB, YN, CE}, {XB, YS, CE}, {XG, YS, CE}, CEIL, .6f);
    for (auto& c : can) { size_t v0 = m.v.size(); m.tint = {120, 104, 86}; m.lathe({{.085f, -.004f}, {.105f, -.008f}, {.11f, 0}}, 14, c, M_SASH); h.lit(v0); v0 = m.v.size(); m.tint = {255, 238, 204}; std::vector<vec3> d; for (int q = 13; q >= 0; q--) d.push_back({c.x + .085f * std::cos(q * PI / 7), c.y + .085f * std::sin(q * PI / 7), CE - .003f}); m.poly(d, M_SASH); h.glow(v0, .40f); }
    // north: boards close behind the glass, three joints across, the library's name before them; then the hall opens
    const float XP = 163.65f, YP = -58.2f /* the true lobby begins there */; h.stays = true; h.wall({XP, YN + .4f}, {XP, YP}, FL, CE, BOARD); h.stays = false; h.wall({XP, YP}, {XB, YP}, FL, CE, BEIGE); h.stays = true; for (float z : {FL + .78f, FL + 1.55f, FL + 2.32f}) { const size_t v0 = m.v.size(); m.tint = {104, 110, 104}; m.quad({XP - .002f, YN + .4f, z - .004f}, {XP - .002f, YP, z - .004f}, {XP - .002f, YP, z + .004f}, {XP - .002f, YN + .4f, z + .004f}, M_SASH); h.lit(v0); } h.stays = false;
    // the ochre wall stands aslant behind the northern pier of the entrance, a passage beside it
    h.wall({165.3f, -60.35f}, {167.9f, -61.75f}, FL, CE, OCHRE, .3f); h.wall({165.45f, -60.15f}, {165.3f, -60.35f}, FL, CE, BEIGE); h.wall({167.9f, -61.75f}, {XB, -61.75f}, FL, CE, OCHRE, .5f);
    // a great round pillar, clad and lit from the side; two boards on easels, a low case
    { const size_t v0 = m.v.size(); m.tint = {212, 178, 124}; for (int j = 0; j < 8; j++) m.cyl({166.1f, -62.95f, mixf(FL, CE, j / 8.f)}, {166.1f, -62.95f, mixf(FL, CE, (j + 1) / 8.f)}, .56f, .56f, 28, M_SASH, false); h.lit(v0); }
    h.box({167.6f, -64.10f, FL + .55f}, {167.65f, -63.45f, FL + 1.65f}, {222, 218, 206}); h.box({167.56f, -64.14f, FL + .50f}, {167.60f, -63.41f, FL + 1.70f}, {120, 96, 68}, 0); h.box({167.62f, -64.05f, FL}, {167.66f, -64.00f, FL + .52f}, {80, 66, 52}); h.box({167.62f, -63.56f, FL}, {167.66f, -63.51f, FL + .52f}, {80, 66, 52});
    h.box({169.7f, -64.9f, FL}, {170.5f, -63.9f, FL + .92f}, {150, 118, 80}); 
    // the back of the hall: beige, a dark opening, the lamp under its shade on a console and the pool it throws on the wall
    h.wall({XB, -61.75f}, {XB, -68.0f}, FL, CE, BEIGE, .28f); h.box({XB - .03f, -65.75f, FL}, {XB - .005f, -64.95f, FL + 2.1f}, {54, 44, 36}); h.box({169.95f, -67.1f, FL + .74f}, {170.5f, -65.95f, FL + .80f}, {74, 48, 32}); for (float y : {-67.05f, -66.05f}) h.box({170.0f, y, FL}, {170.06f, y + .06f, FL + .74f}, {74, 48, 32});
    { const vec3 c{170.22f, -66.35f, FL + .80f}; size_t v0 = m.v.size(); m.tint = {90, 66, 46}; m.lathe({{.09f, 0}, {.09f, .02f}, {.03f, .05f}, {.045f, .20f}, {.02f, .36f}, {.012f, .46f}}, 16, c, M_SASH); h.lit(v0); v0 = m.v.size(); m.tint = {255, 214, 150}; m.lathe({{.21f, .42f}, {.12f, .70f}}, 20, c, M_SASH); h.glow(v0, .22f); }
    // a grey-green door that stands open into the hall, the wall it hangs on
    h.wall({XB, -68.0f}, {164.0f, -68.0f}, FL, CE, BEIGE); h.box({165.9f, -67.96f, FL + .01f}, {166.0f, -67.05f, FL + 2.15f}, {104, 108, 92}); h.box({165.86f, -67.20f, FL + 1.0f}, {165.9f, -67.12f, FL + 1.12f}, {150, 146, 136});
    // south: a bare wall close behind the glass; the white rail of a stair that goes down to the right, a fire extinguisher at the corner
    const float XS = 164.0f; h.wall({XS, -68.0f}, {XS, YS}, FL, CE, BARE, .34f); h.box({XS - .015f, YS, FL}, {XS, -68.0f, FL + .10f}, {120, 112, 100});
    { const Tint W{236, 234, 228}; const float x = 163.45f; for (float q : {0.f, .22f, .44f}) h.tube({{x, -69.75f + .0f, FL + .86f - q * .55f}, {x, -70.35f, FL + .86f - q * .55f}, {x, -72.2f, FL + .16f - q * .55f + .0f}}, .021f, W); for (float y : {-70.35f, -71.25f}) h.tube({{x, y, FL}, {x, y, FL + (y > -70.5f ? .86f : .52f)}}, .018f, W); }
    { const vec3 c{XS - .10f, -68.32f, FL + .62f}; const size_t v0 = m.v.size(); m.tint = {168, 30, 26}; m.lathe({{0, 0}, {.07f, .01f}, {.075f, .04f}, {.075f, .38f}, {.05f, .44f}, {.02f, .46f}}, 16, c, M_SASH); m.tint = {34, 32, 32}; m.lathe({{.024f, .46f}, {.03f, .50f}, {.012f, .54f}}, 10, c, M_SASH); h.lit(v0); }
    for (float x : {XG}) { h.wall({XB, YS}, {x, YS}, FL, CE, BARE, .8f); h.wall({x, YN}, {XB, YN}, FL, CE, BEIGE, .8f); }
    // further north the rooms of the library go on: shelves across, a table, lamps in the ceiling (guess: the photographs show only depth and lamps there)
    { const float A = -43.42f, B = YN, X = 169.6f; h.lamps.clear(); std::vector<vec3> c2; for (float x : {164.3f, 166.4f, 168.5f}) for (float y = B + 1.1f; y < A; y += 2.05f) { c2.push_back({x, y, CE}); h.lamps.push_back({x, y, CE - .25f, .62f}); }
      h.face({XG, B, FL}, {X, B, FL}, {X, A, FL}, {XG, A, FL}, {110, 104, 92}, .6f); h.face({XG, A, CE}, {X, A, CE}, {X, B, CE}, {XG, B, CE}, CEIL, .6f); h.wall({X, A}, {X, B}, FL, CE, BEIGE, .45f); h.wall({X, B}, {XG, B}, FL, CE, BARE, .5f); h.wall({XG, A}, {X, A}, FL, CE, BARE, .5f);
      for (auto& c : c2) { size_t v0 = m.v.size(); m.tint = {255, 240, 212}; std::vector<vec3> d; for (int q = 13; q >= 0; q--) d.push_back({c.x + .095f * std::cos(q * PI / 7), c.y + .095f * std::sin(q * PI / 7), CE - .003f}); m.poly(d, M_SASH); h.glow(v0, .40f); }
      Rng g(43); const Tint BK[6] = {{104, 62, 50}, {70, 72, 80}, {146, 130, 100}, {76, 80, 68}, {150, 142, 128}, {92, 72, 56}};
      for (float y : {-46.2f, -48.3f, -50.4f, -52.5f}) { h.box({165.7f, y - .24f, FL}, {169.0f, y + .24f, FL + .10f}, {92, 74, 54}); h.box({165.66f, y - .27f, FL}, {165.72f, y + .27f, FL + 2.12f}, {150, 116, 78}); h.box({165.7f, y - .25f, FL + 2.06f}, {169.0f, y + .25f, FL + 2.12f}, {118, 92, 64}); h.box({165.75f, y - .02f, FL + .1f}, {169.0f, y + .02f, FL + 2.06f}, {64, 54, 42});
          for (int k = 0; k < 6; k++) { const float z = FL + .12f + k * .325f; h.box({165.72f, y - .24f, z - .02f}, {169.0f, y + .24f, z}, {118, 92, 64}, 1 | 2); for (int e = 0; e < 2; e++) for (float x = 165.78f; x < 168.8f;) { const float l = g.range(.10f, .34f); if (g.f() < .86f) { const float b = y + (e ? .03f : -.21f); h.box({x, b, z}, {x + l, b + .18f, z + g.range(.20f, .27f)}, BK[g.i(6)], 16); } x += l + .004f; } } }
      h.box({163.9f, -54.9f, FL + .71f}, {165.0f, -53.3f, FL + .75f}, {150, 112, 74}); for (float x : {163.96f, 164.88f}) for (float y : {-54.84f, -53.42f}) h.box({x, y, FL}, {x + .06f, y + .06f, FL + .71f}, {120, 90, 60}); }
    m.tint = {}; m.frame({0, 0, 0});
    // the panes; the northern one of two sheets with an open joint
    auto& g = w.gl; g.frame({0, 0, 0}); g.tint = {226, 232, 228}; const float P = .30f; auto pane = [&](float a, float b) { g.quad({XG, a, FL}, {XG, b, FL}, {XG, b, CE + .02f}, {XG, a, CE + .02f}, M_GLASS); const vec3 A{XG, a, FL - .1f}, B{XG, b, FL - .1f}, C{XG, b, CE}, E{XG, a, CE}; for (vec3 v : {A, B, C, A, C, E}) w.colTri.push_back(v); }; pane(-43.42f, YN + P); pane(YN - P, YP + .004f); pane(YP - .004f, ENT + 3.08f + P); pane(ENT + 3.08f - P, ENT - 3.08f + P); pane(ENT - 3.08f - P, YS); g.tint = {};
}
}  // namespace
static Own reg({}, build);
