// The court of Milbank Hall at Barnard College: sunk lawn between hedges, paths, planted beds behind low walls, and the raised terrace that runs round three sides
// at the height of the main floor. Plan and heights from the city's lidar of 2017 (35 000 points in the court): path 38.2 at the entry, 38.65 in the court, wall tops 39.3,
// terrace 42.2. Paving colours from the state orthophoto of 2022. Guessed: the two doors under the terrace (both paths end there), the railing, species of the trees.
#include "union_kit.h"
#include "barnard.h"
#include "railkit.h"
namespace {
const float C = -193.85f, ZT = 41.95f, YW = 149.6f, ZW = 39.28f;      // axis, terrace (the sills of the main floor begin at 42.0), south walls
float base(float y) { const float Y[6] = {150, 156, 158, 161, 164, 171}, Z[6] = {38.24f, 38.34f, 38.42f, 38.55f, 38.64f, 38.68f}; if (y <= Y[0]) return Z[0]; for (int k = 0; k < 5; k++) if (y < Y[k + 1]) return mixf(Z[k], Z[k + 1], (y - Y[k]) / (Y[k + 1] - Y[k])); return Z[5]; }
float bed(float x, float y) { return base(y) + .07f + (39.02f - base(y) - .07f) * (1 - smoothstep(154.6f, 156.2f, y)); }
std::vector<vec2> R(float u0, float y0, float u1, float y1) { return {{C + u0, y0}, {C + u1, y0}, {C + u1, y1}, {C + u0, y1}}; }
}
void barnardCourtGround(World& w) {      // called by barnardGround(); trees stand on it afterwards
    if (!owned(1059816)) return;
    auto G = [&](float d) { return [d](float, float y) { return base(y) + d; }; }; auto out = [&](float x, float y) { return mixf(w.groundZ(x, y) + .07f, base(y) + .02f, smoothstep(147.6f, 150.4f, y)); };
auto flat = [&](float x, float y) { return w.groundZ(x, y) + .07f; }; un::lay(w, "brick", {{-211, 142}, {-164.4f, 142}, {-164.4f, 147.6f}, {-211, 147.6f}}, flat); un::lay(w, "brick", {{-211, 147.6f}, {C - 2.05f, 147.6f}, {C - 2.05f, YW}, {-211, YW}}, flat); un::lay(w, "brick", {{C + 2.05f, 147.6f}, {-164.4f, 147.6f}, {-164.4f, YW}, {C + 2.05f, YW}}, flat); un::lay(w, "courtpav", R(-2.05f, 147.6f, 2.05f, 158.2f), out);
    const float e = 12.0f; un::lay(w, "courtpav", R(-e, 156, -2.05f, 158.2f), G(.02f)); un::lay(w, "courtpav", R(2.05f, 156, e, 158.2f), G(.02f)); un::lay(w, "courtpav", R(-e, 163.6f, -5, 166.3f), G(.02f)); un::lay(w, "courtpav", R(5, 163.6f, e, 166.3f), G(.02f)); un::lay(w, "courtpav", R(-5, 158.2f, -2.9f, 170.9f), G(.02f)); un::lay(w, "courtpav", R(2.9f, 158.2f, 5, 170.9f), G(.02f));
    un::lay(w, "lawn", {{C - 2.9f, 159.4f}, {C - 1.7f, 158.2f}, {C + 1.7f, 158.2f}, {C + 2.9f, 159.4f}, {C + 2.9f, 170.9f}, {C - 2.9f, 170.9f}}, G(.09f)); un::lay(w, "courtpav", {{C - 2.9f, 158.2f}, {C - 1.7f, 158.2f}, {C - 2.9f, 159.4f}}, G(.02f)); un::lay(w, "courtpav", {{C + 1.7f, 158.2f}, {C + 2.9f, 158.2f}, {C + 2.9f, 159.4f}}, G(.02f));
    for (float s : {-1.f, 1.f}) { auto q = [&](const char* n, float a, float y0, float b, float y1, const std::function<float(float, float)>& Z) { un::lay(w, n, s < 0 ? R(-b, y0, -a, y1) : R(a, y0, b, y1), Z); }; q("bedsoil", 5, 166.3f, e + .1f, 173.1f, G(.07f)); q("bedsoil", 5, 158.2f, 14.4f, 163.6f, G(.07f)); q("bedsoil", e, 156.2f, 14.4f, 158.2f, G(.07f)); q("bedsoil", 2.05f, YW, 14.4f, 156.2f, bed); }
    // terrace: a strip of red brick along the walls, tan slabs to the edge
    auto T = [](float d) { return [d](float, float) { return ZT + d; }; }; un::lay(w, "brick", {{-211.4f, 175.0f}, {-176.2f, 175.0f}, {-176.2f, 179.5f}, {-211.4f, 179.5f}}, T(0), 9); un::lay(w, "brick", {{-211.4f, 163.4f}, {-208.4f, 163.4f}, {-208.4f, 175}, {-211.4f, 175}}, T(0), 9); un::lay(w, "brick", {{-179.3f, 163.4f}, {-176.2f, 163.4f}, {-176.2f, 175}, {-179.3f, 175}}, T(0), 9);
    un::lay(w, "courtpav", {{-208.4f, 173}, {-179.3f, 173}, {-179.3f, 175}, {-208.4f, 175}}, T(0), 9); un::lay(w, "courtpav", {{-208.4f, 163.6f}, {C - e, 163.6f}, {C - e, 173}, {-208.4f, 173}}, T(0), 9); un::lay(w, "courtpav", {{C + e, 163.6f}, {-179.3f, 163.6f}, {-179.3f, 173}, {C + e, 173}}, T(0), 9); un::lay(w, "courtpav", R(-4.95f, 170.7f, 4.95f, 173), T(0), 9);
    w.buildGroundIndex(); auto tree = [&](float x, float y, float dbh, const char* sp) { Tree t; t.p = {x, y, w.groundZ(x, y)}; t.dbh = dbh; t.species = sp; w.trees.push_back(t); };
    tree(-203.4f, 169.6f, .42f, "honeylocust"); tree(-201.8f, 160.6f, .38f, "honeylocust"); tree(-201.2f, 152.6f, .40f, "honeylocust"); tree(-187.4f, 160.0f, .20f, "cherry"); tree(-185.0f, 169.8f, .24f, "cherry"); tree(-186.3f, 152.4f, .34f, "honeylocust");
}
namespace {
using namespace bc;
const Tint AS{204, 192, 178}, CP{206, 196, 184}, GRN{70, 92, 78};
void build(World& w) {
    // the terrace's walls with their coping and an iron railing
    const float e = 12.0f, z0 = 38.1f; const std::vector<vec2> P{{-208.05f, 163.6f}, {C - e, 163.6f}, {C - e, 173}, {C - 4.95f, 173}, {C - 4.95f, 170.7f}, {C + 4.95f, 170.7f}, {C + 4.95f, 173}, {C + e, 173}, {C + e, 163.6f}, {-179.65f, 163.6f}};
    for (size_t k = 0; k + 1 < P.size(); k++) { float L; Wall f = between(w, P[k], P[k + 1], &L); if (k == 4) { std::vector<Opening> op; for (float s : {-1.f, 1.f}) op.push_back({L / 2 + s * 3.9f, 38.68f, 40.95f, .62f}); f.on(AS); w.st.wall(0, L, z0, ZT - .2f, op, .3f, M_ASHLAR); f.off(); for (auto& o : op) { f.box(o.x - .62f, o.x + .62f, .26f, .32f, o.z0, o.z1, M_WOOD, GRN, 8); f.box(o.x - .02f, o.x + .02f, .245f, .27f, o.z0, o.z1, M_IRON, {}, 8); f.box(o.x - .86f, o.x + .86f, -.05f, .02f, o.z1, o.z1 + .34f, M_LIMESTONE, CP, 8); f.lampAt(o.x, -.35f, o.z1 + .5f, {1, .78f, .5f}, 70, 3); } } else f.quad(0, L, z0, ZT - .2f, 0, M_ASHLAR, AS);
        uris::coping(f, k % 9 ? -.08f : 0, L + .08f, -.09f, .36f, ZT - .2f, ZT + .02f, 1.6f, M_LIMESTONE, CP, uint32_t(900 + k), .07f); }
    { std::vector<vec3> q; for (size_t k = 0; k < P.size(); k++) { const vec2 a = P[k ? k - 1 : k], b = P[k], c = P[k + 1 < P.size() ? k + 1 : k]; auto n = [](vec2 d) { const float l = std::max(1e-4f, length(d)); return vec2{-d.y / l, d.x / l}; }; vec2 m = k == 0 ? n(c - b) : k + 1 == P.size() ? n(b - a) : n(b - a) + n(c - b); q.push_back({b.x + m.x * .16f, b.y + m.y * .16f, ZT + .02f}); }
      rk::Rail r; r.h = 1.0f; r.t = {}; r.top = rk::bar(.045f, .014f, .002f); r.post = rk::bar(.032f, .032f, .002f); r.mid = rk::bar(.03f, .01f, .002f); r.mids = {.12f}; r.bars = .125f; r.barLo = .12f; r.barHi = .98f; r.pitch = 2.3f; rk::rail(w, q, r); }
    // low walls at the entry: along the passage and up both sides of the path
    for (float s : {-1.f, 1.f}) { const vec2 a{C + s * 14.15f, YW}, b{C + s * 2.05f, YW}, c{C + s * 2.05f, 156.1f}; float L; Wall f = s < 0 ? between(w, a, b, &L) : between(w, b, a, &L); f.box(0, L, 0, .40f, 36.9f, ZW - .12f, M_ASHLAR, AS, 16 | 32); uris::coping(f, -.03f, L + .03f, -.05f, .46f, ZW - .12f, ZW, 1.5f, M_LIMESTONE, CP, 950 + uint32_t(s + 1), .07f);
        Wall g = s < 0 ? between(w, b, c, &L) : between(w, c, b, &L); g.box(0, L, 0, .32f, 37.9f, ZW - .24f, M_ASHLAR, AS, 16 | 32); uris::coping(g, s < 0 ? .46f : 0, s < 0 ? L : L - .46f, -.04f, .36f, ZW - .24f, ZW - .12f, 1.5f, M_LIMESTONE, CP, 960 + uint32_t(s + 1), .07f); }
}
void plants(World& w) {
    Rng g(1897); if (w.proto("bush") < 0) return; auto put = [&](float x, float y, float h) { for (auto& t : w.trees) if (std::fabs(t.p.x - x) < .8f && std::fabs(t.p.y - y) < .7f) return; const uint8_t b = uint8_t(118 + g.i(66)); const float sd = g.f(), yaw = g.f() * 6; const vec3 p{x, y, w.groundZ(x, y) - .03f}; w.put("bush", p, yaw, 0, 0, {b, uint8_t(b + 6), b}, h / 1.25f, sd); w.put("bush_core", p, yaw, 0, 0, {b, b, b}, h / 1.25f, sd); };
    for (float s : {-1.f, 1.f}) { for (float y = 159.8f; y < 170.6f; y += .72f) if (y < 161.4f || y > 166.2f) put(C + s * 2.45f, y, .52f);      // low hedge round the lawn, open where the cross path meets it
        for (float u = 9.9f; u < 14; u += .8f) put(C + s * u, 162.6f, g.range(1.45f, 1.6f)); for (float y = 150.8f; y < 161.8f; y += 1.15f) put(C + s * 13.4f, y, g.range(1.0f, 1.5f)); for (float u = 3.4f; u < 12.6f; u += 1.5f) { put(C + s * u, 151.2f + g.range(-.3f, .5f), g.range(.5f, .9f)); if (g.f() < .7f) put(C + s * (u + .4f), 154.0f + g.range(-.5f, .5f), g.range(.4f, .75f)); }
        for (float u = 6.0f; u < 11.6f; u += 1.4f) { put(C + s * u, 172.0f, g.range(.8f, 1.3f)); if (g.f() < .75f) put(C + s * u, 168.4f + g.range(-.7f, .7f), g.range(.45f, .8f)); if (g.f() < .6f) put(C + s * u, 160.0f + g.range(-.8f, .8f), g.range(.4f, .8f)); } }
}
}
static Own reg({}, [](World& w) { if (owned(1059816)) build(w); });
static Own reg2({}, [](World& w) { if (owned(1059816)) plants(w); }, 2);
