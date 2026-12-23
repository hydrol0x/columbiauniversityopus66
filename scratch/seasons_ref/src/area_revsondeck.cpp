// Underside and edges of Revson Plaza where it crosses Amsterdam Avenue. Measured with two cameras solved on Philosophy Hall and on the deck itself (walk of October, 728 and 748, 3 to 6 pixels):
// panels of the edges from 47.50 to 48.32 under a pale lip, joints 1.22 m apart; a plain dark soffit at 47.46; to the west a beam on eleven stout piers, 5.62 m apart, open to the pavement before
// Philosophy Hall; to the east a closed wall beside the kerb with a covered walk behind it. Amber lamps hang in the middle of every bay.
#include "campus.h"
#include "lettering.h"
#include "masonry.h"
namespace {
const float X0 = 120.3f, X1 = 148.6f, Y0 = -71.2f, Y1 = -13.2f, D = 48.4f, SOF = 47.46f, PIT = 5.62f, FIRST = -71.0f, PD = 1.10f, WB = 46.42f;      // edges, plaza, soffit; pitch of the piers, south face of the first, their depth; underside of the beam
const Tint PANEL{148, 136, 116}, LIPC{206, 196, 188}, DARK{98, 94, 92}, PIER{150, 146, 142}, CREAM{238, 226, 214}, OCHRE{226, 186, 122}, AMBER{255, 176, 48};
void shine(MeshBuilder& m, size_t v0, float e) { for (size_t k = v0; k < m.v.size(); k++) { auto& x = m.v[k].ex; x[0] = uint8_t(255 * std::sqrt(e)); x[1] = x[2] = x[3] = 0; } }      // light in the colour of the paint (gbuffer.frag)
void lampGlow(World& w, vec3 a, vec3 b, float e) { const size_t v0 = w.st.v.size(); w.st.tint = AMBER; w.st.box(a, b, M_SASH); shine(w.st, v0, e); }
void edge(World& w, float x0, float x1, float yaw, vec3 o, bool sign) {             // one long edge seen from outside, x to the right
    auto& m = w.st; m.frame(o, yaw); const float P = 1.22f; const int n = int((x1 - x0) / P + .5f);
    for (int k = 0; k < n; k++) { const float a = x0 + (x1 - x0) * k / n, b = x0 + (x1 - x0) * (k + 1) / n; m.tint = mas::vary(PANEL, uint32_t(k * 71 + int(yaw * 10)), .025f); const size_t v0 = m.v.size(); m.quad({a + .004f, 0, SOF + .03f}, {b - .004f, 0, SOF + .03f}, {b - .004f, 0, 48.31f}, {a + .004f, 0, 48.31f}, M_PAINT); mas::rain(m, v0, 49.4f); }
    m.tint = {70, 68, 64}; m.quad({x0, .012f, SOF + .03f}, {x1, .012f, SOF + .03f}, {x1, .012f, 48.31f}, {x0, .012f, 48.31f}, M_CONCRETE); m.tint = LIPC; m.box({x0, -.035f, 48.31f}, {x1, .05f, D + .012f}, M_PAINT, 8);
    m.tint = PANEL; m.quad({x0, .09f, SOF + .03f}, {x1, .09f, SOF + .03f}, {x1, 0, SOF + .03f}, {x0, 0, SOF + .03f}, M_PAINT); m.tint = {92, 90, 88}; m.quad({x0, .09f, SOF}, {x1, .09f, SOF}, {x1, .09f, SOF + .03f}, {x0, .09f, SOF + .03f}, M_CONCRETE);      // drip under the panels
    if (sign) { const float c = 12.9f; m.tint = {24, 24, 27}; m.box({c - 1.34f, -.06f, 47.72f}, {c + 1.34f, -.004f, 47.99f}, M_SIGN); type(m, {{c, -.063f, 47.768f}}, "CLEARANCE 14' - 8\"", {T_ROAD, .172f, {236, 236, 238}, M_SIGN, INK, 0, 1, 2.46f}); }
    m.frame({0, 0, 0}); m.tint = {};
}
// a wall seen from the front in panels small enough for the shading at their corners
void field(MeshBuilder& m, float a, float b, float z0, float z1, float y, Mat mt, float du = 1.4f, float dz = 1.2f, float wet = 0) {
    const int n = std::max(1, int((b - a) / du + .5f)), k = std::max(1, int((z1 - z0) / dz + .5f)); const size_t v0 = m.v.size(); for (int i = 0; i < n; i++) for (int j = 0; j < k; j++) { const float x0 = a + (b - a) * i / n, x1 = a + (b - a) * (i + 1) / n, h0 = z0 + (z1 - z0) * j / k, h1 = z0 + (z1 - z0) * (j + 1) / k; m.quad({x0, y, h0}, {x1, y, h0}, {x1, y, h1}, {x0, y, h1}, mt); } if (wet > 0) mas::rain(m, v0, wet);
}
void post(MeshBuilder& m, float x0, float y0, float x1, float y1, float z0, float z1, Mat mt, float wet, int skip = 0) { const float c[4][4] = {{x0, y0, x1, y0}, {x1, y0, x1, y1}, {x1, y1, x0, y1}, {x0, y1, x0, y0}}; const int bit[4] = {4, 2, 8, 1}; for (int e = 0; e < 4; e++) if (!(skip & bit[e])) { const vec2 a{c[e][0], c[e][1]}, d{c[e][2] - a.x, c[e][3] - a.y}; m.frame({a.x, a.y, 0}, std::atan2(d.y, d.x)); field(m, 0, length(d), z0, z1, 0, mt, 1.2f, .85f, wet); } m.frame({0, 0, 0}); }
// the campus ends above the avenue in walls of granite; under the two bridges to Philosophy Hall they run up to the slab. No film shows them: plain courses and a coping
void bankWall(World& w, float x, float ya, float yb, float top, bool coping) {
    auto& m = w.st; m.frame({x, ya, 0}, PI / 2); const float L = yb - ya, z0 = std::min(w.streetZ(122.0f, ya + .1f), w.streetZ(122.0f, yb - .1f)) - .3f; const int n = std::max(1, int(L / 1.7f + .5f)), c = std::max(1, int((top - z0) / .88f + .5f)); Rng g(uint64_t(ya * -100));
    for (int j = 0; j < c; j++) for (int i = 0; i < n + (j & 1); i++) { const float s = (j & 1) ? -.5f : 0, a = std::max(0.f, L * (i + s) / n), b = std::min(L, L * (i + 1 + s) / n), h0 = z0 + (top - z0) * j / c, h1 = z0 + (top - z0) * (j + 1) / c; m.tint = mas::vary({206, 202, 196}, uint32_t(g.i(1 << 20)), .06f); const size_t v0 = m.v.size(); m.quad({a + .004f, 0, h0 + .004f}, {b - .004f, 0, h0 + .004f}, {b - .004f, 0, h1 - .004f}, {a + .004f, 0, h1 - .004f}, M_GRANITE); mas::rain(m, v0, top + .3f); }
    m.tint = {116, 110, 104}; m.quad({0, .008f, z0}, {L, .008f, z0}, {L, .008f, top}, {0, .008f, top}, M_CONCRETE); if (coping) { m.tint = {222, 212, 206}; m.box({-.02f, -.05f, top}, {L + .02f, .42f, top + .14f}, M_GRANITE); m.tint = {206, 198, 192}; m.quad({L, .37f, z0}, {0, .37f, z0}, {0, .37f, top}, {L, .37f, top}, M_GRANITE); } m.tint = {190, 186, 180}; for (int e = 0; e < 2; e++) { const float x0 = e ? L : 0, s0 = e ? 0 : .95f, s1 = e ? .95f : 0; m.quad({x0, s0, z0}, {x0, s1, z0}, {x0, s1, top}, {x0, s0, top}, M_GRANITE); } m.frame({0, 0, 0}); m.tint = {};      // returns to the buildings
}
void build(World& w) {
    bankWall(w, 118.60f, -72.60f, -69.0f, 47.28f, true); bankWall(w, 118.60f, -69.0f, -65.3f, 47.90f, false); bankWall(w, 118.60f, -65.3f, -62.9f, 47.28f, true); bankWall(w, 118.60f, -17.4f, -13.3f, 47.90f, false);
    auto& m = w.st; Rng g(1408); m.frame({0, 0, 0});
    edge(w, 0, X1 - X0, 0, {X0, Y0, 0}, true); edge(w, 0, X1 - X0, PI, {X1, Y1, 0}, true);
    { m.frame({X0, Y1, 0}, -PI / 2); const float L = Y1 - Y0; for (int k = 0; k < 12; k++) { const float a = L * k / 12, b = L * (k + 1) / 12; m.tint = mas::vary(DARK, uint32_t(k + 40), .05f); m.quad({a, 0, SOF}, {b, 0, SOF}, {b, 0, D - .02f}, {a, 0, D - .02f}, M_CONCRETE); } m.frame({0, 0, 0}); }      // the west edge, in the gap before the building
    // soffit: strips of formwork, a little apart in tone, with narrow joints across the avenue
    for (int k = 0; k < 11; k++) { const float a = Y0 + .09f + (Y1 - Y0 - .18f) * k / 11, b = Y0 + .09f + (Y1 - Y0 - .18f) * (k + 1) / 11; for (int j = 0; j < 4; j++) { const float c = X0 + (X1 - X0) * j / 4, d = X0 + (X1 - X0) * (j + 1) / 4; m.tint = mas::vary(DARK, uint32_t(k * 9 + j), .06f); m.quad({c, b, SOF}, {d, b, SOF}, {d, a, SOF}, {c, a, SOF}, M_CONCRETE); } if (k) { m.tint = {54, 52, 52}; m.quad({X0, a + .012f, SOF - .002f}, {X1, a + .012f, SOF - .002f}, {X1, a - .012f, SOF - .002f}, {X0, a - .012f, SOF - .002f}, M_CONCRETE); } }
    // west: beam and piers
    const float W0 = 121.55f, W1 = 122.20f; m.tint = DARK; m.box({W0, Y0 + .12f, WB}, {W1, Y1 - .12f, SOF}, M_CONCRETE, 32);
    for (int k = 0; k < 11; k++) { const float y = FIRST + PIT * k, z = std::min(w.streetZ(W0, y + .5f), w.streetZ(W1, y + .5f)) - .12f; m.tint = mas::vary(PIER, uint32_t(k * 17 + 3), .06f); post(m, W0, y, W1, y + PD, z, WB, M_CONCRETE, WB + 1); m.tint = {92, 90, 88}; m.box({W0 - .012f, y - .012f, z}, {W1 + .012f, y + PD + .012f, z + .30f}, M_CONCRETE, 16); }      // scuffed foot
    // east: wall and piers by the kerb, the first with the end of its beam showing
    const float E0 = 142.72f, E1 = 144.10f; for (int k = 0; k < 11; k++) {
        const float y = FIRST + PIT * k, z = w.streetZ(E0, y + .5f) - .15f; const bool end = k == 0 || k == 10; m.tint = end ? CREAM : mas::vary(DARK, uint32_t(k * 13 + 8), .06f); post(m, E0, y, E1, y + PD, z, SOF, end ? M_PRECAST : M_CONCRETE, SOF + 1);
        if (k < 10) { m.tint = mas::vary(DARK, uint32_t(k * 29 + 5), .07f); post(m, E0 + .20f, y + PD, E1 - .20f, y + PIT, z, SOF, M_CONCRETE, SOF + 1, 12); }
        if (end) { const float s = k ? 1.f : -1.f, yo = k ? y + PD : y, a = E0 + .22f, b = E1 - .22f; m.tint = CREAM; auto P = [&](float x, float d, float zz) { return vec3{x, yo + s * d, zz}; }; vec3 q[8] = {P(a + .12f, 0, 46.52f), P(b - .12f, 0, 46.52f), P(b, 0, SOF), P(a, 0, SOF), P(a + .12f, .10f, 46.52f), P(b - .12f, .10f, 46.52f), P(b, .16f, SOF), P(a, .16f, SOF)};
            auto Q = [&](vec3 p0, vec3 p1, vec3 p2, vec3 p3) { if (k) m.quad(p3, p2, p1, p0, M_PRECAST); else m.quad(p0, p1, p2, p3, M_PRECAST); }; Q(q[4], q[5], q[6], q[7]); Q(q[0], q[4], q[7], q[3]); Q(q[5], q[1], q[2], q[6]); Q(q[0], q[1], q[5], q[4]); }
    }
    // lamps: a square amber one in every bay of both sides, one white by the southern end, small round ones let into the soffit
    for (int k = 0; k < 10; k++) { const float y = FIRST + PD + (PIT - PD) / 2 + PIT * k; const bool out = k == 4 || k == 6;
        m.tint = {44, 42, 40}; m.box({W1, y - .12f, 46.76f}, {W1 + .05f, y + .12f, 46.98f}, M_SASH, 1); if (!out) { lampGlow(w, {W1 + .05f, y - .095f, 46.78f}, {W1 + .17f, y + .095f, 46.96f}, .34f); w.lights.push_back({{W1 + .5f, y, 46.75f}, 7, {1.f, .60f, .20f}, 330}); } else { m.tint = {96, 88, 74}; m.box({W1 + .05f, y - .095f, 46.78f}, {W1 + .17f, y + .095f, 46.96f}, M_SASH, 1); }
        m.tint = {44, 42, 40}; m.box({E0 + .15f, y - .12f, 46.76f}, {E0 + .20f, y + .12f, 46.98f}, M_SASH, 2); lampGlow(w, {E0 + .03f, y - .095f, 46.78f}, {E0 + .15f, y + .095f, 46.96f}, .42f); w.lights.push_back({{E0 - .3f, y, 46.75f}, 7, {1.f, .64f, .24f}, 330});
    }
    m.tint = {60, 60, 60}; m.cyl({143.55f, FIRST, 45.55f}, {143.55f, FIRST - .05f, 45.55f}, .125f, .125f, 20, M_SASH); { const size_t v0 = m.v.size(); m.tint = {255, 206, 90}; m.cyl({143.55f, FIRST - .05f, 45.55f}, {143.55f, FIRST - .09f, 45.55f}, .095f, .08f, 20, M_SASH); shine(m, v0, .5f); } w.lights.push_back({{143.55f, FIRST - .4f, 45.5f}, 5, {1.f, .80f, .42f}, 420});
    for (int i = 0; i < 6; i++) for (int j = 0; j < 10; j++) { const float x = 125.4f + 2.66f * i, y = -69.3f + 5.9f * j; if (y > Y1 - .8f) continue; const bool on = hash2(i * 7 + 3, j * 5 + 1) % 10 < 7; m.tint = {30, 30, 32}; m.lathe({{.085f, SOF - .008f}, {.11f, SOF - .008f}, {.115f, SOF}}, 14, {x, y, 0}, M_SASH); m.tint = on ? Tint{255, 206, 130} : Tint{40, 38, 36}; const size_t v0 = m.v.size(); { vec3 c{x, y, SOF - .006f}; for (int k = 0; k < 12; k++) { const float a = k * PI / 6, b = (k + 1) * PI / 6; m.tri(c, c + vec3{.085f * std::cos(b), .085f * std::sin(b), 0}, c + vec3{.085f * std::cos(a), .085f * std::sin(a), 0}, on ? M_SASH : M_DARK); if (on) shine(m, v0, .30f); } } if (on && (i == 1 || i == 4) && !(j & 1)) w.lights.push_back({{x, y, SOF - .4f}, 9, {1.f, .78f, .50f}, 420}); }
    // the covered walk: ochre wall under a dark band, washed by a row of cones
    { m.frame({148.12f, Y1, 0}, -PI / 2); const float L = Y1 - Y0; for (int k = 0; k < 14; k++) { const float a = L * k / 14, b = L * (k + 1) / 14, z = w.streetZ(147.9f, Y1 - (a + b) / 2) - .2f; m.tint = mas::vary(OCHRE, uint32_t(k * 3 + 60), .04f); field(m, a, b, z, 46.05f, 0, M_PRECAST, 1.05f, 1.1f, 46.8f); m.tint = {104, 90, 70}; m.quad({a, -.012f, z}, {b, -.012f, z}, {b, -.012f, z + .42f}, {a, -.012f, z + .42f}, M_CONCRETE); m.tint = {34, 33, 34}; m.quad({a, -.02f, 46.05f}, {b, -.02f, 46.05f}, {b, -.02f, SOF}, {a, -.02f, SOF}, M_PAINT); if (k) { m.tint = {150, 122, 82}; m.quad({a - .006f, -.004f, z}, {a + .006f, -.004f, z}, {a + .006f, -.004f, 46.05f}, {a - .006f, -.004f, 46.05f}, M_CONCRETE); }
          m.tint = {30, 29, 28}; const vec3 c{(a + b) / 2, -.02f, 45.62f}; for (int e = 0; e < 8; e++) { const float p = PI + e * PI / 8, q = PI + (e + 1) * PI / 8; auto V = [&](float t, float r, float h) { return c + vec3{r * std::cos(t), r * std::sin(t), h}; }; m.quad(V(p, .15f, -.13f), V(q, .15f, -.13f), V(q, .05f, .13f), V(p, .05f, .13f), M_SASH); m.tri(c + vec3{0, 0, .13f}, V(p, .05f, .13f), V(q, .05f, .13f), M_SASH); { const size_t v0 = m.v.size(); m.tint = AMBER; m.tri(c + vec3{0, 0, -.11f}, V(q, .145f, -.11f), V(p, .145f, -.11f), M_SASH); shine(m, v0, .5f); } m.tint = {30, 29, 28}; } const vec3 l = m.xf({(a + b) / 2, -.30f, 45.35f}); w.lights.push_back({l, 5, {1.f, .64f, .26f}, 520}); }
      m.frame({0, 0, 0}); }
    // rain pipes down the first and seventh pier, a drain in the kerb side of either edge
    for (int k : {2, 7}) { const float y = FIRST + PIT * k + PD + .10f, z = w.streetZ(W1, y) - .05f; m.tint = {74, 72, 70}; m.tube({{W1 + .09f, y, SOF}, {W1 + .09f, y, WB - .1f}, {W1 - .10f, y, WB - .45f}, {W1 - .10f, y, z}}, .065f, 10, M_IRON); }
    m.tint = {};
}
}  // namespace
static Own reg({}, build);
