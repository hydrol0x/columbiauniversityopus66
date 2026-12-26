// The court between the townhouses of East Campus: large pale slabs, four planters of upright brown tiles under a pale coping, wooden benches with their backs to them, low lights with a white dome, post lamps, bins; and before the west wing,
// on Ancel Plaza, the four posts for bicycles and the white bench beside the round stair.
// Sources: photographs of the court of March 2014, April 2017 and March 2018 (night), of the plaza of February 2024 and April 2025. Seen there: kinds of things, their forms, the bond of the slabs. Guess: places and numbers in the court,
// where no camera could be solved. Walls, doors and ground under the slabs: b_eastcampus.cpp.
#include "campus.h"
#include "lettering.h"
#include "masonry.h"
#include "signkit.h"
#include "kit_p5_plaza.h"
std::vector<vec2> ecBed(float c, float in) {      // outline of the planter round the tree at y = c, counter-clockwise, drawn in by `in`: broad in the middle, with an S-curve towards narrower round ends
    const float H = 3.6f, R = .55f, W = 1.0f; auto hw = [&](float y) { const float t = clampf((std::fabs(y) - .7f) / 1.7f, 0, 1); return W + .60f * (1 - t * t * (3 - 2 * t)); }; std::vector<vec2> o;
    for (int k = 0; k <= 18; k++) { const float y = -(H - R) + 2 * (H - R) * k / 18; o.push_back({hw(y), y}); } for (int k = 1; k <= 6; k++) { const float a = k * PI / 12; o.push_back({W - R + R * std::cos(a), H - R + R * std::sin(a)}); } const size_t n = o.size(); for (size_t k = 0; k < n; k++) o.push_back({-o[k].x, -o[k].y});
    std::vector<vec2> p; for (size_t k = 0; k < o.size(); k++) { const vec2 d = normalize(o[(k + 1) % o.size()] - o[(k + o.size() - 1) % o.size()]); p.push_back({256.5f + o[k].x - d.y * in, c + o[k].y + d.x * in}); } return p;
}
namespace {
const float F = 49.55f, D = 48.4f, HP = PI / 2, X0 = 245.40f, X1 = 265.9f, LE = 248.f, YA = -13.2f, YB = 36.2f, BED[4] = {-7.f, 3.f, 14.6f, 25.f}, BAY[4][2] = {{-6.f, 1.6f}, {5.6f, 13.f}, {17.f, 24.7f}, {28.7f, 36.2f}} /* as in b_eastcampus.cpp */;
const Tint BLK{30, 31, 33}, CAP{160, 155, 147};
bool inside(const std::vector<vec2>& p, vec2 q) { bool in = false; for (size_t i = 0, j = p.size() - 1; i < p.size(); j = i++) if ((p[i].y > q.y) != (p[j].y > q.y) && q.x < (p[j].x - p[i].x) * (q.y - p[i].y) / (p[j].y - p[i].y) + p[i].x) in = !in; return in; }
// slabs of some .62 by .92 m in rows along the court, every other row shifted by half a slab, open joints of a centimetre
void slabs(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); std::vector<std::vector<vec2>> B; for (float c : BED) B.push_back(ecBed(c, .10f)); const int nx = 33; const float dx = (X1 - X0) / nx, dy = .915f, g = .005f;
    auto hidden = [&](float a, float b, float c, float d) { const vec2 q[4] = {{a, c}, {b, c}, {b, d}, {a, d}}; for (auto& p : B) { bool all = true; for (vec2 e : q) all = all && inside(p, e); if (all) return true; } for (float y : {-8.f, 3.6f, 15.f, 26.7f}) if (c > y - 1.98f && d < y + 1.98f && (b < 251.68f || a > 262.32f)) return true; return false; };
    for (int i = 0; i < nx; i++) { const float a = X0 + dx * i, b = a + dx; for (int j = 0; j < 57; j++) { float c = YA + dy * (j - .5f * (i & 1)), d = c + dy; c = std::max(c, YA); d = std::min(d, YB); if (d - c < .06f) continue;
        if (a < LE - .3f) { bool in = false; for (auto& q : BAY) if (d > q[0] + .02f && c < q[1] - .02f) { c = std::max(c, q[0]); d = std::min(d, q[1]); in = true; break; } if (!in || d - c < .03f) continue; }
        if (hidden(a, b, c, d)) continue; const int h = i * 71 + j; m.tint = mas::vary({198, 190, 174}, uint32_t(h * 13 + 7), .10f); const float z = F + .0015f * (hashf(h, 5) - .5f); m.quad({a + g, c + g, z}, {b - g, c + g, z}, {b - g, d - g, z}, {a + g, d - g, z}, M_SLAB); } }
    m.tint = {};
}
Tint tile(Tint t) { auto f = [](uint8_t c, float a) { return uint8_t(clampf(255 * std::pow(std::pow(c / 255.f, 2.2f) / a, 1 / 2.2f), 0, 255)); }; return {f(t.r, .1236f), f(t.g, .0519f), f(t.b, .0438f)}; }      // as tileTint in b_eastcampus.cpp
void planter(World& w, float c) {
    auto& m = w.st; m.frame({0, 0, 0}); const auto o = ecBed(c, 0); const size_t n = o.size(); const float zt = F + .36f, zb = F - .05f; float s = 0; const int up = 7 + p5::clearRows(0, 24, 4, 8); m.tint = tile({96, 60, 48}); auto N = [&](size_t k) { const vec2 d = normalize(o[(k + 1) % n] - o[(k + n - 1) % n]); return vec3{d.y, -d.x, 0}; };
    for (size_t k = 0; k < n; k++) { const vec2 a = o[k], b = o[(k + 1) % n]; const float e = s + length(b - a); const vec3 na = N(k), nb = N((k + 1) % n); auto V = [&](vec2 p, float z, vec3 q, float u) { return m.vert({p.x, p.y, z}, q, u * 1.25f, .254f * (up + (z - zt) / .2032f), M_QUARRY); }; const uint32_t i0 = V(a, zb, na, s); V(b, zb, nb, e); V(b, zt, nb, e); V(a, zt, na, s); m.i.insert(m.i.end(), {i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3}); s = e; }
    m.tint = CAP; m.sweep(o, true, {{-.27f, zt - .02f}, {.03f, zt}, {.035f, zt + .085f}, {.020f, zt + .105f}, {-.255f, zt + .11f}, {-.27f, zt + .095f}, {-.27f, zt - .02f}}, 0, M_GRANITE_PALE); m.tint = {76, 72, 64}; for (size_t k = 0; k < n; k += 5) { const vec3 q = N(k); const vec2 d{-q.y, q.x}, p = o[k]; auto P = [&](float out, float t) { return vec3{p.x + q.x * out + d.x * t, p.y + q.y * out + d.y * t, zt + .1115f}; }; m.quad(P(.018f, -.003f), P(.018f, .003f), P(-.255f, .003f), P(-.255f, -.003f), M_CONCRETE); }      // joints between its stones
    m.tint = {};
}
void models(World& w) {
    signProto(w, "ec_bench", {10, 32, 200}, [](MeshBuilder& b, int l) {      // garden bench of grey teak with a back of upright laths and flat arms; sits facing -y
        const float X = .76f; b.tint = {118, 108, 96}; auto B = [&](vec3 a, vec3 c, int skip = 0) { b.box(a, c, M_WOOD, skip); }; for (float s : {-1.f, 1.f}) { const float x = s * (X - .035f); B({x - .03f, -.27f, 0}, {x + .03f, -.21f, .62f}, 16); B({x - .03f, .22f, 0}, {x + .03f, .28f, .90f}, 16); if (l < 2) { B({x - .035f, -.30f, .62f}, {x + .035f, .24f, .648f}); B({x - .02f, -.21f, .33f}, {x + .02f, .22f, .40f}); } }
        if (l == 2) { B({-X + .06f, -.27f, .41f}, {X - .06f, .24f, .44f}); B({-X + .06f, .235f, .52f}, {X - .06f, .26f, .90f}); return; } for (int k = 0; k < 6; k++) { const float y = -.275f + .087f * k; B({-X + .005f, y, .415f}, {X - .005f, y + .068f, .438f}); } B({-X + .06f, -.262f, .35f}, {X - .06f, -.236f, .415f}); B({-X + .06f, .23f, .84f}, {X - .06f, .275f, .90f}); B({-X + .06f, .235f, .52f}, {X - .06f, .27f, .565f}); const int n = l ? 9 : 18; for (int k = 0; k < n; k++) { const float x = -X + .06f + (2 * X - .12f) * (k + .5f) / n; B({x - (l ? .036f : .018f), .243f, .565f}, {x + (l ? .036f : .018f), .260f, .84f}, 48); } b.tint = {}; }, true, true);
    signProto(w, "ec_dome", {10, 36, 260}, [](MeshBuilder& b, int l) {      // drum of concrete with a white dome in a cage of ribs
        const int s = l == 0 ? 28 : l == 1 ? 14 : 8; b.tint = {196, 190, 178}; b.lathe({{.165f, -.02f}, {.165f, .555f}, {.157f, .565f}, {0, .565f}}, s, {0, 0, 0}, M_CONCRETE); b.tint = {120, 122, 122}; b.lathe({{.150f, .565f}, {.150f, .592f}, {.140f, .592f}}, s, {0, 0, 0}, M_SASH); b.tint = {190, 0, 200}; b.lathe({{.138f, .590f}, {.134f, .625f}, {.118f, .665f}, {.090f, .700f}, {.050f, .722f}, {0, .730f}}, s, {0, 0, 0}, M_LAMPGLOW);
        if (l < 2) { b.tint = {206, 206, 200}; for (int k = 0; k < 4; k++) { const float a = k * PI / 4; std::vector<vec3> p; for (int q = 0; q <= 8; q++) { const float e = PI * q / 8; p.push_back({.143f * std::cos(e) * std::cos(a), .143f * std::cos(e) * std::sin(a), .590f + .146f * std::sin(e)}); } b.tube(p, .005f, l ? 3 : 5, M_PAINT); } } b.tint = {}; }, true, true);
    signProto(w, "ec_post", {14, 50, 420}, [](MeshBuilder& b, int l) {      // slender black post, a round globe in a cup
        const int s = l == 0 ? 18 : l == 1 ? 10 : 6; b.tint = BLK; b.lathe({{.13f, 0}, {.13f, .02f}, {.062f, .035f}, {.058f, .50f}, {.050f, .52f}, {.045f, 3.30f}, {.060f, 3.33f}, {.100f, 3.44f}, {.100f, 3.46f}, {0, 3.46f}}, s, {0, 0, 0}, M_SASH); b.tint = {150, 0, 200}; b.sphere({0, 0, 3.60f}, {.185f, .185f, .185f}, s, M_LAMPGLOW); b.tint = BLK; b.lathe({{.075f, 3.765f}, {.060f, 3.80f}, {0, 3.815f}}, s, {0, 0, 0}, M_SASH); b.tint = {}; }, true, true);
    signProto(w, "ec_chest", {12, 40, 260}, [](MeshBuilder& b, int l) {      // black chest for waste and recycling, two sloping lids, a coloured label on either half; its front to -y
        const float X = .68f; b.tint = {27, 28, 31}; auto prism = [&](float a, float c, float y0, float y1, float z0, float zf, float zr) { b.quad({a, y0, z0}, {c, y0, z0}, {c, y0, zf}, {a, y0, zf}, M_PAINT); b.quad({c, y1, z0}, {a, y1, z0}, {a, y1, zr}, {c, y1, zr}, M_PAINT); b.quad({a, y0, zf}, {c, y0, zf}, {c, y1, zr}, {a, y1, zr}, M_PAINT); b.quad({c, y0, z0}, {c, y1, z0}, {c, y1, zr}, {c, y0, zf}, M_PAINT); b.quad({a, y1, z0}, {a, y0, z0}, {a, y0, zf}, {a, y1, zr}, M_PAINT); };
        prism(-X, X, -.38f, .36f, .06f, .92f, 1.08f); if (l > 1) return; b.box({-X + .05f, -.33f, 0}, {X - .05f, .32f, .06f}, M_DARK, 16 | 32); for (float s : {-1.f, 1.f}) prism(s < 0 ? -X - .015f : .008f, s < 0 ? -.008f : X + .015f, -.41f, .37f, .925f, .955f, 1.115f); b.tint = {14, 14, 15}; b.box({-.004f, -.382f, .08f}, {.004f, -.379f, .92f}, M_DARK, 8); for (float s : {-1.f, 1.f}) { b.tint = {44, 46, 50}; b.box({s * .34f - .07f, -.425f, .930f}, {s * .34f + .07f, -.408f, .948f}, M_PAINT, 8); b.tint = s < 0 ? Tint{58, 112, 168} : Tint{66, 134, 92}; b.quad({s * .20f - .055f, -.3815f, .60f}, {s * .20f + .055f, -.3815f, .60f}, {s * .20f + .055f, -.3815f, .76f}, {s * .20f - .055f, -.3815f, .76f}, M_PAINT); b.tint = {222, 224, 220}; b.quad({s * .20f - .030f, -.3820f, .665f}, {s * .20f + .030f, -.3820f, .665f}, {s * .20f + .030f, -.3820f, .725f}, {s * .20f - .030f, -.3820f, .725f}, M_PAINT); } b.tint = {}; }, true, true);
    signProto(w, "ec_whitebench", {14, 50, 420}, [](MeshBuilder& b, int l) {      // one casting of white concrete, both ends round in plan, open below (April 2025: 3.1 m long, .50 high)
        const float X = 1.55f, R = .30f, H = .50f, t = .20f; const int n = l == 0 ? 14 : l == 1 ? 7 : 4; b.tint = {242, 240, 234}; std::vector<vec2> o; for (int e = 0; e < 2; e++) for (int k = 0; k <= n; k++) { const float a = -HP + PI * k / n + e * PI; o.push_back({(e ? -1.f : 1.f) * (X - R) + R * std::cos(a), R * std::sin(a)}); }
        b.sweep(o, true, {{0, H - t}, {0, H - .015f}, {-.015f, H}}, 0, M_CONCRETE); std::vector<vec3> top; for (vec2 p : o) top.push_back({p.x * (1 - .015f / X), p.y * (1 - .015f / R), H}); b.poly(top, M_CONCRETE); b.quad({-X + .35f, R, H - t}, {X - .35f, R, H - t}, {X - .35f, -R, H - t}, {-X + .35f, -R, H - t}, M_CONCRETE);
        for (float s : {-1.f, 1.f}) { std::vector<vec2> q; for (int k = 0; k <= n; k++) { const float a = -HP + PI * k / n + (s < 0 ? PI : 0); q.push_back({s * (X - R) + R * std::cos(a), R * std::sin(a)}); } const float xi = s * (X - .50f); q.push_back({xi, s > 0 ? R : -R}); q.push_back({xi, s > 0 ? -R : R}); b.sweep(q, true, {{0, 0}, {0, H - t}}, 0, M_CONCRETE); } b.tint = {}; }, true, true);
}
void lampAt(World& w, vec3 p, float lm, float r) { light(w, p, WARM, lm, r); w.lights.back().from = .30f; }
void build(World& w) {
    slabs(w); for (float c : BED) planter(w, c); models(w);
    // benches with their backs to the round ends of the planters, a low light on either side of each
    for (int k = 0; k < 4; k++) for (int e = 0; e < 2; e++) { const float s = e ? 1.f : -1.f, y = BED[k] + s * 4.02f; if ((k == 1 && !e) || (k == 3 && !e)) continue; w.put("ec_bench", {256.5f, y, F}, e ? PI + .012f * k : .015f * k); for (float q : {-1.f, 1.f}) { const vec3 p{256.5f + q * 1.08f, BED[k] + s * 3.86f, F}; w.put("ec_dome", p, .4f * k); lampAt(w, p + vec3{0, 0, .95f}, 130, 4.f); } }
    for (vec2 q : {vec2{254.65f, 8.8f}, vec2{258.35f, 8.8f}, vec2{254.65f, 30.6f}, vec2{258.35f, 30.6f}}) { w.put("ec_post", {q.x, q.y, F}, 0); lampAt(w, {q.x, q.y, F + 3.60f}, 900, 11); }
    // black chests along the flanks of the townhouses, clear of their doors
    int n = 0; for (float y : {-8.f, 3.6f, 15.f, 26.7f}) { const float t = .02f * std::sin(y); w.put("ec_chest", {250.90f, y - 2.42f, F}, t); if (n & 1) { w.put("ec_chest", {263.05f, y + 2.42f, F}, PI - t); w.put("ec_chest", {264.55f, y + 2.45f, F}, PI + t); } else { w.put("ec_chest", {249.60f, y + 2.42f, F}, PI + t); w.put("ec_chest", {251.10f, y + 2.44f, F}, PI - t); } n++; }
    if (w.proto("trash_campus") >= 0) for (vec2 q : {vec2{254.1f, -11.9f}, vec2{261.6f, 34.9f}, vec2{259.4f, 19.9f}}) w.put("trash_campus", {q.x, q.y, F}, q.y);
    if (w.proto("tb_strap3") >= 0) { w.put("tb_strap3", {252.6f, 9.4f, F}, .5f); w.put("tb_strap3", {261.4f, 21.2f, F}, 1.4f); }
    // Ancel Plaza: posts for bicycles on pale pads along the foot of the wing, the white bench beside the round stair (places by the bays of the wing, 5.885 m, and the stones of the plinth)
    auto& m = w.st; m.frame({0, 0, 0}); if (w.proto("bike_post") >= 0) for (int k = 0; k < 4; k++) { const float x = 232.05f, y = -9.15f + 1.45f * k; m.tint = {212, 206, 192}; m.box({x - .30f, y - .30f, D - .04f}, {x + .30f, y + .30f, D + .006f}, M_CONCRETE, 16); m.tint = {}; w.put("bike_post", {x, y, D}, HP); }
    w.put("ec_whitebench", {232.28f, -11.50f, D}, -HP);
}
}  // namespace
static Own reg({}, build);
