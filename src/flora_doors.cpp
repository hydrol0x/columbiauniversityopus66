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
}
void floraDoors(World& w) {
    // Journalism: one at either side of the middle door, one farther along the wall
    for (vec2 q : {vec2{-93.39f, -139.23f}, vec2{-89.50f, -139.25f}, vec2{-84.1f, -139.15f}}) cold(w, q, .75f, {"pz_pot", "pz_tub", "shrub_box_0", "shrub_box_1"});
    ballTub(w, {-88.86f, -139.42f, 41.18f}, .39f, .92f); ballTub(w, {-92.46f, -139.55f, 41.18f}, .37f, .84f); ballTub(w, {-82.35f, -139.40f, 41.22f}, .42f, .96f);
    // Hamilton: between the doors
    for (float x : {83.82f, 88.23f}) { float z = 0; if (const int k = w.proto("hm_box"); k >= 0) for (auto& i : w.inst[size_t(k)]) if (std::fabs(i.p.x - x) < .3f) z = i.p.z; if (z == 0) continue; cold(w, {x, -139.78f}, .6f, {"hm_box", "shrub_box_0", "shrub_box_1"}); ballTub(w, {x, -139.80f, z}, .36f, .76f); }
    auto at = [&](const char* sp, std::initializer_list<vec4> L) { for (const vec4& q : L) flora(w, sp, q.x, q.y, q.z, q.w); };
    auto drift = [&](const char* sp, float x0, float y0, float x1, float y1, float step) { int k = 0; for (float y = y0 + step * .5f; y < y1; y += step * .87f, k++) for (float x = x0 + step * (k & 1 ? .25f : .75f); x < x1; x += step) { const float u = hashf(int(x * 113), int(y * 127)), v = hashf(int(x * 71), int(y * 59)); flora(w, sp, x + (u - .5f) * step * .6f, y + (v - .5f) * step * .6f); } };
    // Buell, south: hydrangeas with cream heads before the bay window, a cone of yew in the corner, lilyturf along the kerb (652 to 660); the strip is as wide as the bay stands out
    if (w.proto("fl_buell_warm") < 0) { Proto P; P.name = "fl_buell_warm"; P.nlod = 1; P.dist[0] = 260; P.radius = 5; P.collide = false; MeshBuilder m; const float z = w.groundZ(50.f, -43.6f), xa = 46.6f, xb = 54.36f; const vec3 o{50.5f, -42.7f, z}; m.tint = {214, 208, 196}; m.box({xa - o.x, -43.30f - o.y, -.10f}, {xb - o.x, -43.14f - o.y, .10f}, M_LIMESTONE, 16); m.box({xa - o.x, -43.30f - o.y, -.10f}, {xa + .16f - o.x, -42.2f - o.y, .10f}, M_LIMESTONE, 16); m.tint = {}; m.quad({xa + .1f - o.x, -43.15f - o.y, .112f}, {xb - o.x, -43.15f - o.y, .112f}, {xb - o.x, -42.1f - o.y, .125f}, {xa + .1f - o.x, -42.1f - o.y, .125f}, M_MULCH); P.lod[0].v = m.v; P.lod[0].i = m.i; w.addProto(std::move(P)); w.put("fl_buell_warm", o, 0); }
    clearBed(w, 46.6f, -43.4f, 54.4f, -42.1f); at("paniculata", {{47.3f, -42.65f, 1.35f, .70f}, {48.4f, -42.55f, 1.40f, .72f}, {49.5f, -42.7f, 1.25f, .66f}, {50.6f, -42.6f, 1.22f, .68f}, {51.6f, -42.65f, 1.05f, .60f}, {52.5f, -42.7f, .95f, .55f}}); drift("liriope", 46.8f, -43.28f, 54.2f, -42.95f, .24f);
    warmShrub(w, "yewcone", 0, 1, 3.1f, {53.65f, -42.6f, w.groundZ(53.65f, -42.6f)}, .50f, 2.35f, 1, {150, 164, 150}); at("paniculata", {{66.4f, -42.9f, 1.0f, .55f}, {67.4f, -42.85f, 1.1f, .60f}, {68.4f, -42.8f, 1.0f, .55f}});
    // Buell, north: a cone at either side of the ramp, lilyturf below the rails (1066, 1070)
    clearBed(w, 59.0f, -23.2f, 61.6f, -17.3f); clearBed(w, 54.0f, -23.2f, 56.6f, -17.3f); for (float x : {60.75f, 55.45f}) warmShrub(w, "yewcone", 0, 1, 3.1f, {x, -22.75f, w.groundZ(x, -22.75f)}, .50f, 1.40f, x, {170, 184, 170}); drift("liriope", 59.1f, -23.1f, 61.4f, -17.4f, .28f); drift("liriope", 54.2f, -23.1f, 56.5f, -17.4f, .28f);
    // the corner before Pulitzer Hall: clipped balls round the flagpole where the hedge stands in the older films, white anemones at the kerb (106)
    for (int k = 0; k < 9; k++) { const std::string n = "shrub_hedge_" + std::to_string(k); for (vec2 q : {vec2{-51.2f, -144.0f}, vec2{-52.6f, -144.0f}, vec2{-53.7f, -144.2f}, vec2{-54.35f, -145.3f}, vec2{-54.35f, -146.4f}}) cold(w, q, .95f, {n.c_str()}); }
    for (vec4 q : {vec4{-50.98f, -144.07f, .50f, .76f}, vec4{-51.85f, -144.02f, .47f, .72f}, vec4{-53.05f, -144.15f, .43f, .66f}, vec4{-53.80f, -144.15f, .45f, .68f}}) warmShrub(w, "yew", 1, .85f, 1.05f, {q.x, q.y, w.groundZ(q.x, q.y)}, q.z, q.w, q.x * 3);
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
    for (float x = 145.3f; x < 150.0f; x += .27f) flora(w, "liriope", x, -15.98f + .06f * hashf(int(x * 31), 5), .36f, .30f, {226, 240, 190}, 48.86f); for (float y = -15.8f; y < -13.8f; y += .27f) flora(w, "liriope", 145.30f + .05f * hashf(int(y * 31), 7), y, .36f, .30f, {226, 240, 190}, 48.86f);
}
