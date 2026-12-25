// What stands beside the doors and along the houses in the warm half of the year: clipped balls of box in barrels of strap steel at Journalism and Hamilton (124 to 140, 400 to 420 of the walk of early autumn)
#include "flora.h"
#include "campus.h"
#include <cstring>
void clearBed(World& w, float x0, float y0, float x1, float y1);      // flora_beds.cpp
void warmShrub(World& w, const char* sp, int id, float R, float H, vec3 p, float r, float h, float yaw, Tint t, float r2) {
    const std::string a = std::string("shrub_") + sp + "_" + std::to_string(id), n = a + "_warm"; const int k = w.proto(a); if (k < 0) { fprintf(stderr, "flora: no shrub %s\n", a.c_str()); return; }
    if (w.proto(n) < 0) { Proto q = w.protos[size_t(k)]; q.name = n; w.addProto(std::move(q)); } const float kr = (r2 > 0 ? std::sqrt(r * r2) : r) / R, kh = h / H, s = std::cbrt(kr * kr * kh); w.put(n, p, yaw, kr / s - 1, kh / s - 1, t, s, hashf(int(p.x * 91), int(p.y * 73)));
}
namespace {
void barrelProto(World& w) {      // flat bars standing round a pail, flared outwards under a round rim, on a ring with feet
    if (w.proto("fl_barrel_warm") >= 0) return; Proto P; P.name = "fl_barrel_warm"; P.nlod = 3; P.dist[0] = 12; P.dist[1] = 45; P.dist[2] = 220; P.radius = .55f; P.collide = true;
    for (int l = 0; l < 3; l++) { MeshBuilder m; const Tint B{34, 35, 37}; m.tint = {20, 20, 21}; const int S = l == 0 ? 28 : l == 1 ? 14 : 8; m.lathe({{0, .05f}, {.235f, .05f}, {.262f, .30f}, {.268f, .52f}}, S, {0, 0, 0}, M_PAINT); m.tint = {70, 56, 44}; m.lathe({{.27f, .50f}, {.14f, .515f}, {0, .52f}}, l ? 8 : 18, {0, 0, 0}, M_MULCH);
        m.tint = B; const std::vector<vec2> pr = l == 0 ? std::vector<vec2>{{.255f, .045f}, {.276f, .18f}, {.288f, .34f}, {.292f, .46f}, {.310f, .53f}, {.352f, .585f}} : std::vector<vec2>{{.258f, .045f}, {.290f, .40f}, {.350f, .585f}}; const int N = l == 0 ? 32 : l == 1 ? 24 : 0; for (int k = 0; k < N; k++) { const float a = 6.28318f * k / N; const vec3 o{std::cos(a), std::sin(a), 0}, s{-o.y, o.x, 0}; const float hw = l ? .021f : .019f; for (size_t j = 0; j + 1 < pr.size(); j++) { const vec3 p = o * pr[j].x + vec3{0, 0, pr[j].y}, q = o * pr[j + 1].x + vec3{0, 0, pr[j + 1].y}; m.quad(p - s * hw, p + s * hw, q + s * hw, q - s * hw, M_PAINT); if (!l) { const vec3 t = o * -.006f; m.quad(p + s * hw, p + s * hw + t, q + s * hw + t, q + s * hw, M_PAINT); m.quad(p - s * hw + t, p - s * hw, q - s * hw, q - s * hw + t, M_PAINT); m.quad(p + s * hw + t, p - s * hw + t, q - s * hw + t, q + s * hw + t, M_PAINT); } } }
        if (l == 2) m.lathe({{.258f, .045f}, {.290f, .40f}, {.350f, .585f}}, S, {0, 0, 0}, M_PAINT);
        std::vector<vec3> rim, low; for (int k = 0; k <= S; k++) { const float a = 6.28318f * k / S; rim.push_back({.354f * std::cos(a), .354f * std::sin(a), .590f}); low.push_back({.262f * std::cos(a), .262f * std::sin(a), .045f}); } m.tube(rim, .0125f, l == 0 ? 8 : 4, M_PAINT); if (l < 2) { m.tube(low, .012f, l == 0 ? 6 : 3, M_PAINT); for (int k = 0; k < 4; k++) { const float a = .785f + 1.5708f * k; m.cyl({.20f * std::cos(a), .20f * std::sin(a), 0}, {.20f * std::cos(a), .20f * std::sin(a), .05f}, .022f, .018f, 8, M_RUBBER); } }
        P.lod[l].v = m.v; P.lod[l].i = m.i; }
    w.addProto(std::move(P));
}
void ballTub(World& w, vec3 p, float r, float h) { barrelProto(w); const float u = hashf(int(p.x * 31), int(p.y * 47)); w.put("fl_barrel_warm", p, u * 6, 0, 0, {}, 1, u); warmShrub(w, "box", u < .5f ? 0 : 1, u < .5f ? .45f : .75f, u < .5f ? .70f : 1.f, {p.x, p.y, p.z + .47f}, r, h, u * 9, {214, 232, 176}); }
void cold(World& w, vec2 q, float r, std::initializer_list<const char*> L) { for (auto* n : L) { const int k = w.proto(n); if (k < 0) continue; bool any = false; for (auto& i : w.inst[size_t(k)]) any |= length(vec2{i.p.x - q.x, i.p.y - q.y}) < r; if (any) onlyIn(w, n, false, q.x, q.y, r); } }
// the black boxes before the gate on Broadway from spring to autumn: a small rounded cone of yew in each, white flowers and frilled green at its foot, cream-leaved ivy hanging down the front in bundles at both ends (oct23 2306 to 2326)
struct Trail {
    MeshBuilder& b; Rng& g; int l;
    void leaf(vec3 p, vec3 n, float s, Tint mid, Tint rim, bool drawn) {      // heart-shaped: rim pale, middle green
        vec3 d = normalize(vec3{g.gauss() * .45f, 0, -1}); if (!drawn) return; d = normalize(d - n * dot(d, n)); const vec3 u = cross(n, d); b.tint = rim; const size_t v0 = b.v.size();
        if (l) { b.quad(p - d * (s * .5f), p - u * (s * .5f), p + d * (s * .55f), p + u * (s * .5f), M_PAINT); for (size_t i = v0; i < b.v.size(); i++) if (length(b.v[i].p - (p - d * (s * .5f))) < .001f) { b.v[i].c[0] = mid.r; b.v[i].c[1] = mid.g; b.v[i].c[2] = mid.b; } return; }
        const vec3 c = p - d * (s * .22f) + n * (s * .10f), q[6] = {p + d * (s * .60f), p + u * (s * .46f) + d * (s * .02f), p + u * (s * .34f) - d * (s * .42f), p - d * (s * .30f) + n * (s * .05f), p - u * (s * .34f) - d * (s * .42f), p - u * (s * .46f) + d * (s * .02f)};
        for (int k = 0; k < 6; k++) b.tri(c, q[k], q[(k + 1) % 6], M_PAINT); for (size_t i = v0; i < b.v.size(); i++) if (length(b.v[i].p - c) < .0005f) { b.v[i].c[0] = mid.r; b.v[i].c[1] = mid.g; b.v[i].c[2] = mid.b; }
    }
    vec3 facing(vec3 out) { return normalize(out + vec3{g.gauss() * .35f, g.gauss() * .35f, .40f + g.gauss() * .3f}); }
    void vine(vec3 p, vec3 out, float len) {
        const vec3 side = cross({0, 0, 1}, out); const float step = .040f; const int n = std::max(3, int(len / step)); std::vector<vec3> t{p - out * .10f - vec3{0, 0, .04f}, p}; vec3 q = p + out * g.range(.02f, .07f); const float pale = g.f();
        for (int i = 0; i < n; i++) { t.push_back(q); const float u = float(i) / n; const int c = g.i(30); auto dim = [](Tint t, float k) { return Tint{uint8_t(std::min(255.f, t.r * k)), uint8_t(std::min(255.f, t.g * k)), uint8_t(std::min(255.f, t.b * k))}; }; const Tint rim = pale < .30f ? Tint{uint8_t(84 + c), uint8_t(96 + c), uint8_t(56 + c / 2)} : dim(Tint{uint8_t(158 + c - 8 * u), uint8_t(154 + c - 8 * u), uint8_t(118 + c - 40 * u)}, g.range(.74f, 1.06f)), mid{uint8_t(100 + c), uint8_t(106 + c), uint8_t(72 + c)}; const float s = g.range(.052f, .078f) * (1 - .25f * u);
            for (int e = 0; e < 2; e++) { const vec3 at = q + side * ((e ? .5f : -.5f) * s + g.gauss() * .012f) + out * g.range(.004f, .030f); const vec3 nn = facing(out); leaf(at, nn, s * (l == 0 ? 1.f : l == 1 ? 1.45f : 2.3f), mid, rim, l == 0 || (l == 1 && (i + e) % 2 == 0) || (l == 2 && i % 3 == 0 && !e)); }
            q += side * (g.gauss() * .012f) + out * (g.gauss() * .005f - .002f) + vec3{0, 0, -step}; }
        if (!l) { b.tint = {120, 116, 82}; std::vector<vec3> few; for (size_t i = 0; i < t.size(); i += 2) few.push_back(t[i]); if (few.size() > 1) b.tube(few, .0022f, 3, M_PAINT); }
    }
    void flower(vec3 p, vec3 n, float r) {
        vec3 u = normalize(cross(n, {.3f, .1f, 1})), v = cross(n, u); const int k0 = 232 + g.i(16); b.tint = {uint8_t(k0), uint8_t(k0), uint8_t(k0 - 8)}; if (l) { r *= l == 1 ? 1.1f : 1.7f; b.quad(p - u * r, p - v * r, p + u * r, p + v * r, M_PAINT); return; }
        for (int k = 0; k < 5; k++) { const float a = 1.2566f * k; const vec3 e = u * std::cos(a) + v * std::sin(a), f = cross(n, e); b.quad(p, p + e * (r * .62f) - f * (r * .50f), p + e * r + n * (r * .12f), p + e * (r * .62f) + f * (r * .50f), M_PAINT); } b.tint = {214, 196, 84}; b.quad(p + n * .003f - u * (r * .16f), p + n * .003f - v * (r * .16f), p + n * .003f + u * (r * .16f), p + n * .003f + v * (r * .16f), M_PAINT);
    }
};
void trailProto(World& w, const char* name, float hx, uint64_t seed) {
    if (w.proto(name) >= 0) return; Proto P; P.name = name; P.nlod = 3; P.dist[0] = 13; P.dist[1] = 42; P.dist[2] = 170; P.radius = 1.0f; P.collide = false; const float hy = .40f;
    for (int l = 0; l < 3; l++) { MeshBuilder b; Rng g(seed); Trail T{b, g, l};      // the same throws in every version, so that nothing jumps
        for (float s : {-1.f, 1.f}) { for (int k = 0; k < 10; k++) T.vine({s * (hx - .13f) + g.gauss() * .095f, -hy - .02f, .015f}, {0, -1, 0}, g.range(.26f, .66f)); for (int k = 0; k < 5; k++) T.vine({s * (hx + .02f), -hy + .10f + .14f * k + g.gauss() * .03f, .015f}, {s, 0, 0}, g.range(.12f, .42f)); }
        for (int k = 0; k < 3; k++) T.vine({g.range(-.22f, .22f), -hy - .02f, .015f}, {0, -1, 0}, g.range(.07f, .16f));
        for (int k = 0; k < 420; k++) { const float x = g.range(-hx, hx), y = g.range(-hy, hy), e = std::fabs(x) / hx, h = .07f + .17f * e; const vec3 p{x * 1.03f, y * 1.03f, g.range(.01f, h)}, n = T.facing(normalize(vec3{x * 1.6f, y * 1.8f, .35f})); const float sz = g.range(.045f, .075f); const int c = g.i(44); const Tint t{uint8_t(62 + c), uint8_t(78 + c), uint8_t(40 + c / 2)}; T.leaf(p, n, sz * (l == 0 ? 1.f : l == 1 ? 1.7f : 2.8f), t, t, l == 0 || k % (l == 1 ? 3 : 9) == 0); }
        for (int k = 0; k < 104; k++) { const float s = k & 1 ? 1.f : -1.f, x = s * std::min(hx + .05f, hx - .16f + std::fabs(g.gauss()) * .11f * (g.f() < .5f ? -1.4f : 1.f)), y = g.range(-hy - .05f, hy - .1f), z = .08f + g.f() * .21f; const vec3 n = normalize(vec3{g.gauss() * .5f + s * .2f, -.8f + g.gauss() * .4f, .75f}); const float r = g.range(.020f, .029f); if (!l && k % 3 == 0) { b.tint = {92, 124, 60}; b.tube({{x * .96f, y * .96f, .0f}, {x, y, z - .004f}}, .0018f, 3, M_PAINT); } if (l < 2 || k % 3 == 0) T.flower({x, y, z}, n, r); }
        b.tint = {}; P.lod[l].v = b.v; P.lod[l].i = b.i; if (getenv("SHRUBSTATS")) fprintf(stderr, "%s %d: %zu triangles\n", name, l, b.i.size() / 3); }
    w.addProto(std::move(P));
}
void gateBoxes(World& w) {
    trailProto(w, "fl_gatetrail0_warm", .56f, 71); trailProto(w, "fl_gatetrail1_warm", .42f, 72); int k = 0;
    auto box = [&](float x, float y, bool narrow) {
        const float z = w.groundZ(x, y) + .92f; for (int i = 0; i < 4; i++) cold(w, {x, y}, .30f, {("shrub_yew_" + std::to_string(i)).c_str()}); cold(w, {x, y}, .30f, {narrow ? "gate_core1" : "gate_core0"}); cold(w, {x - .43f, y}, .25f, {"gate_ivy"});
        const float u = hashf(int(y * 113), 7); w.put(narrow ? "fl_gatetrail1_warm" : "fl_gatetrail0_warm", {x, y, z}, -PI / 2, 0, 0, {}, 1, u); warmShrub(w, "yewcone", 0, 1, 3.1f, {x, y, z - .03f}, .325f + .02f * u, .80f + .06f * u, 2.1f * float(k++), {236, 250, 196}, 0); };
    for (int i = 0; i < 3; i++) box(-117.83f, -109.44f - 1.31f * i, false); const float Y[4] = {-94.92f, -93.98f, -90.62f, -89.66f}; for (int i = 0; i < 4; i++) box(-117.62f - .10f * (i & 1), Y[i], true);      // as in gate.cpp
}
}
void floraDoors(World& w) {
    gateBoxes(w);
    // Journalism: one at either side of the middle door, one farther along the wall
    for (vec2 q : {vec2{-93.39f, -139.23f}, vec2{-89.50f, -139.25f}, vec2{-84.1f, -139.15f}}) cold(w, q, .75f, {"pz_pot", "pz_tub", "shrub_box_0", "shrub_box_1"});
    ballTub(w, {-88.86f, -139.42f, 41.18f}, .39f, .92f); ballTub(w, {-92.46f, -139.55f, 41.18f}, .37f, .84f); ballTub(w, {-84.50f, -139.30f, 41.20f}, .39f, .84f);      // placed from two seconds of the owner's film each (128 to 132)
    // Hamilton: between the doors
    for (float x : {83.82f, 88.23f}) { float z = 0; if (const int k = w.proto("hm_box"); k >= 0) for (auto& i : w.inst[size_t(k)]) if (std::fabs(i.p.x - x) < .3f) z = i.p.z; if (z == 0) continue; cold(w, {x, -139.78f}, .6f, {"hm_box", "shrub_box_0", "shrub_box_1"}); ballTub(w, {x, -139.80f, z}, .36f, .76f); }
    auto at = [&](const char* sp, std::initializer_list<vec4> L) { for (const vec4& q : L) flora(w, sp, q.x, q.y, q.z, q.w); };
    auto drift = [&](const char* sp, float x0, float y0, float x1, float y1, float step) { int k = 0; for (float y = y0 + step * .5f; y < y1; y += step * .87f, k++) for (float x = x0 + step * (k & 1 ? .25f : .75f); x < x1; x += step) { const float u = hashf(int(x * 113), int(y * 127)), v = hashf(int(x * 71), int(y * 59)); flora(w, sp, x + (u - .5f) * step * .6f, y + (v - .5f) * step * .6f); } };
    // Buell, south: hydrangeas with cream heads before the bay window, a cone of yew in the corner, lilyturf along the kerb (652 to 660); the strip is as wide as the bay stands out
    if (w.proto("fl_buell_warm") < 0) { Proto P; P.name = "fl_buell_warm"; P.nlod = 1; P.dist[0] = 260; P.radius = 5; P.collide = false; MeshBuilder m; const float z = w.groundZ(50.f, -43.6f), xa = 46.6f, xb = 54.36f; const vec3 o{50.5f, -42.7f, z}; m.tint = {214, 208, 196}; m.box({xa - o.x, -43.30f - o.y, -.10f}, {xb - o.x, -43.14f - o.y, .10f}, M_LIMESTONE, 16); m.box({xa - o.x, -43.30f - o.y, -.10f}, {xa + .16f - o.x, -42.2f - o.y, .10f}, M_LIMESTONE, 16); m.tint = {}; m.quad({xa + .1f - o.x, -43.15f - o.y, .112f}, {xb - o.x, -43.15f - o.y, .112f}, {xb - o.x, -42.1f - o.y, .125f}, {xa + .1f - o.x, -42.1f - o.y, .125f}, M_MULCH); P.lod[0].v = m.v; P.lod[0].i = m.i; w.addProto(std::move(P)); w.put("fl_buell_warm", o, 0); }
    clearBed(w, 46.6f, -43.4f, 54.4f, -42.1f); at("paniculata", {{47.3f, -42.65f, 1.35f, .70f}, {48.4f, -42.55f, 1.40f, .72f}, {49.5f, -42.7f, 1.25f, .66f}, {50.6f, -42.6f, 1.22f, .68f}, {51.6f, -42.65f, 1.05f, .60f}, {52.5f, -42.7f, .95f, .55f}}); drift("liriope", 46.8f, -43.28f, 54.2f, -42.95f, .24f);
    warmShrub(w, "yewcone", 0, 1, 3.1f, {53.65f, -42.6f, w.groundZ(53.65f, -42.6f)}, .50f, 2.35f, 1, {150, 164, 150}); at("paniculata", {{66.4f, -42.9f, 1.0f, .55f}, {67.4f, -42.85f, 1.1f, .60f}, {68.4f, -42.8f, 1.0f, .55f}});
    // Buell, north: a cone at either side of the ramp, lilyturf below the rails (1066, 1070)
    clearBed(w, 59.0f, -23.2f, 61.6f, -17.3f); clearBed(w, 54.0f, -23.2f, 56.6f, -17.3f); for (float x : {60.75f, 55.45f}) warmShrub(w, "yewcone", 0, 1, 3.1f, {x, -22.75f, w.groundZ(x, -22.75f)}, .34f, 1.22f, x, {170, 184, 170}); drift("liriope", 59.1f, -23.1f, 61.4f, -17.4f, .28f); drift("liriope", 54.2f, -23.1f, 56.5f, -17.4f, .28f);
    // the corner before Pulitzer Hall: clipped balls round the flagpole where the hedge stands in the older films, white anemones at the kerb (106)
    for (int k = 0; k < 9; k++) { const std::string n = "shrub_hedge_" + std::to_string(k); for (vec2 q : {vec2{-51.2f, -144.0f}, vec2{-52.6f, -144.0f}, vec2{-53.7f, -144.2f}, vec2{-54.35f, -145.3f}, vec2{-54.35f, -146.4f}}) cold(w, q, .95f, {n.c_str()}); }
    for (vec4 q : {vec4{-50.98f, -144.07f, .50f, .76f}, vec4{-51.85f, -144.02f, .47f, .72f}, vec4{-53.05f, -144.15f, .43f, .66f}, vec4{-53.80f, -144.15f, .45f, .68f}}) warmShrub(w, "yew", 1, .85f, 1.05f, {q.x, q.y, w.groundZ(q.x, q.y)}, q.z, q.w, q.x * 3);
    // the bed before Journalism's east windows (owner's film, 94 to 98): lilyturf hanging over the kerb, white hydrangeas, a mound of lime spirea, one barberry, low dark box, laurel by the ramp and a tall dark green column of beech behind the lamp-post
    clearBed(w, -55.0f, -136.6f, -49.5f, -127.2f); drift("liriope_pale", -50.45f, -137.2f, -49.62f, -128.6f, .30f); drift("liriope_pale", -51.0f, -129.1f, -50.3f, -128.3f, .30f);
    at("columnbeech", {{-52.6f, -131.7f, 5.6f, .95f}}); at("hydrangea_white", {{-51.6f, -133.75f, 1.05f, .675f}, {-51.0f, -134.55f, .85f, .5f}, {-52.7f, -136.2f, 1.2f, .65f}, {-53.8f, -135.9f, 1.15f, .6f}}); at("spirea", {{-51.45f, -135.75f, .88f, .625f}, {-52.4f, -134.9f, .85f, .525f}, {-50.95f, -130.35f, .55f, .425f}}); at("barberry", {{-51.35f, -132.55f, .6f, .475f}, {-51.0f, -133.2f, .45f, .35f}});
    at("boxleaf", {{-50.95f, -136.85f, .58f, .475f}, {-50.85f, -135.0f, .48f, .425f}, {-53.4f, -133.5f, .85f, .5f}, {-53.6f, -132.4f, .8f, .475f}, {-52.1f, -130.3f, .75f, .45f}, {-54.0f, -134.7f, .8f, .45f}}); at("laurel", {{-54.0f, -129.6f, 1.25f, .75f}, {-52.7f, -129.3f, 1.0f, .6f}, {-54.1f, -130.9f, 1.1f, .65f}});
    at("anemone", {{-52.0f, -137.7f, 1.0f, .36f}, {-52.7f, -137.9f, .95f, .34f}, {-53.4f, -137.7f, 1.05f, .36f}, {-54.1f, -137.9f, .9f, .32f}, {-51.4f, -137.95f, .9f, .34f}});
    // along the east wall of Butler before and after its side door (300 to 310)
    clearBed(w, 41.0f, -219.4f, 45.0f, -211.8f); at("hydrangea_white", {{42.7f, -213.2f, 2.0f, 1.25f}, {42.5f, -215.3f, 1.9f, 1.2f}, {43.6f, -214.4f, 1.45f, .9f}, {42.7f, -217.4f, 1.7f, 1.1f}}); at("oakleaf", {{43.5f, -216.4f, 1.35f, .85f}, {43.2f, -218.7f, 1.15f, .75f}}); at("euonymus", {{44.0f, -212.4f, .7f, .55f}});
    at("anemone", {{44.15f, -213.3f, 1.15f, .4f}, {44.2f, -214.1f, 1.05f, .38f}, {44.1f, -215.2f, 1.1f, .38f}, {44.2f, -216.1f, 1.0f, .36f}, {44.15f, -217.4f, 1.1f, .4f}, {44.1f, -218.4f, 1.0f, .36f}, {43.9f, -221.4f, .95f, .36f}, {43.9f, -230.2f, 1.0f, .36f}}); drift("pachysandra", 43.8f, -219.2f, 44.7f, -212.0f, .30f);
    // the bed between the chapel and the walk to Low, which is boxed in and mulched in winter: mounds of box, hostas, camellia and magnolia, a dogwood with white margins, a low purple maple at the gate (1036 to 1060)
    for (int k = 0; k < 9; k++) { const std::string n = "shrub_hedge_" + std::to_string(k); for (vec2 q : {vec2{61.4f, -11.6f}, vec2{64.5f, -13.05f}, vec2{67.5f, -13.05f}, vec2{70.5f, -13.05f}, vec2{73.2f, -13.05f}, vec2{74.5f, -11.5f}}) cold(w, q, 1.9f, {n.c_str()}); }
    auto G = [&](float x, float y) { return vec3{x, y, w.groundZ(x, y)}; }; Rng g(1048); const Tint BY{226, 236, 190};
    for (int k = 0; k < 13; k++) { const float x = 73.4f - .93f * k; warmShrub(w, "box", 1 + (k & 1), k & 1 ? 1.1f : .75f, k & 1 ? 1.45f : 1.f, G(x + g.range(-.08f, .08f), -12.80f + g.range(-.08f, .08f)), g.range(.60f, .74f), k < 3 ? g.range(.74f, .86f) : g.range(.52f, .72f), g.f() * 6, BY); }      // grown into one another, knee-high farther on
    for (int k = 0; k < 4; k++) warmShrub(w, "box", k & 1, k & 1 ? .75f : .45f, k & 1 ? 1.f : .70f, G(74.35f, -12.75f + .86f * k), .44f, .74f, g.f() * 6, BY);
    warmShrub(w, "magnolia", 0, 1.3f, 4.2f, G(72.4f, -10.9f), 1.35f, 4.7f, 2); at("oakleaf", {{69.3f, -10.2f, 1.45f, .95f}, {67.8f, -9.95f, 1.60f, 1.05f}});
    // the great blue-green hostas with yellow margins, three rows deep between the box and the shrubs (1052, 1054)
    for (int j = 0; j < 3; j++) for (float x = 65.6f + .35f * float(j & 1); x < 71.6f; x += .80f) { const float big = g.range(.84f, 1.12f); flora(w, "hosta_rim", x + g.range(-.14f, .14f), -12.0f + .62f * j + g.range(-.10f, .10f), (.56f + .06f * j) * big, .62f * big); }
    at("dogwood", {{65.3f, -10.7f, 1.45f, 1.12f}, {64.6f, -9.9f, 1.55f, 1.05f}}); at("laceleaf", {{62.7f, -10.9f, 1.70f, 1.45f}});
    drift("liriope_pale", 60.9f, -12.2f, 63.6f, -11.5f, .27f); drift("liriope_pale", 60.9f, -11.5f, 61.6f, -10.0f, .27f); drift("pachysandra", 63.6f, -12.4f, 73.9f, -9.9f, .31f);
    // Revson Plaza, the raised bed beside the bridge: full of white roses to .8 m above the coping, lilyturf hanging over its edge (786, 992 to 998)
    for (int j = 0; j < 3; j++) for (int k = 0; k < 5; k++) flora(w, "rose", 145.85f + .92f * k + (j & 1 ? .3f : 0) + g.range(-.12f, .12f), -15.45f + .72f * j + g.range(-.10f, .10f), g.range(.72f, 1.05f), g.range(.50f, .62f), {}, 48.82f);
    for (float x = 145.45f; x < 150.0f; x += .27f) flora(w, "liriope", x, -15.78f + .06f * hashf(int(x * 31), 5), .26f, .20f, {226, 240, 190}, 48.86f); for (float y = -15.8f; y < -13.8f; y += .27f) flora(w, "liriope", 145.50f + .05f * hashf(int(y * 31), 7), y, .26f, .20f, {226, 240, 190}, 48.86f);
}
