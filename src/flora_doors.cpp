// What stands beside the doors and along the houses in the warm half of the year: clipped balls of box in barrels of strap steel at Journalism and Hamilton (124 to 140, 400 to 420 of the walk of early autumn)
#include "flora.h"
#include "campus.h"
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
    warmShrub(w, "yewcone", 0, 1, 3.1f, {53.65f, -42.6f, w.groundZ(53.65f, -42.6f)}, .56f, 2.35f, 1); at("paniculata", {{66.4f, -42.9f, 1.0f, .55f}, {67.4f, -42.85f, 1.1f, .60f}, {68.4f, -42.8f, 1.0f, .55f}});
    // Buell, north: a cone at either side of the ramp, lilyturf below the rails (1066, 1070)
    clearBed(w, 59.0f, -23.2f, 61.6f, -17.3f); clearBed(w, 54.0f, -23.2f, 56.6f, -17.3f); for (float x : {60.75f, 55.45f}) warmShrub(w, "yewcone", 0, 1, 3.1f, {x, -22.75f, w.groundZ(x, -22.75f)}, .52f, 1.45f, x); drift("liriope", 59.1f, -23.1f, 61.4f, -17.4f, .28f); drift("liriope", 54.2f, -23.1f, 56.5f, -17.4f, .28f);
    // the corner before Pulitzer Hall: clipped balls round the flagpole where the hedge stands in the older films, white anemones at the kerb (106)
    for (const char* n : {"shrub_hedge_0", "shrub_hedge_1", "shrub_hedge_2", "shrub_hedge_3", "shrub_hedge_4", "shrub_hedge_5", "shrub_hedge_6", "shrub_hedge_7", "shrub_hedge_8"}) cold(w, {-54.2f, -145.3f}, 3.3f, {n});
    for (vec4 q : {vec4{-51.23f, -145.18f, .52f, .74f}, vec4{-52.16f, -145.13f, .48f, .70f}, vec4{-53.56f, -145.38f, .47f, .68f}, vec4{-54.52f, -145.35f, .50f, .70f}, vec4{-55.7f, -145.4f, .48f, .70f}}) warmShrub(w, "yew", 1, .85f, 1.05f, {q.x, q.y, w.groundZ(q.x, q.y)}, q.z, q.w, q.x * 3);
    at("anemone", {{-52.0f, -137.7f, 1.0f, .36f}, {-52.7f, -137.9f, .95f, .34f}, {-53.4f, -137.7f, 1.05f, .36f}, {-54.1f, -137.9f, .9f, .32f}, {-51.4f, -137.95f, .9f, .34f}});
    // along the east wall of Butler before and after its side door (300 to 310)
    at("anemone", {{44.05f, -213.4f, 1.1f, .4f}, {44.1f, -214.5f, 1.15f, .4f}, {44.1f, -216.0f, 1.05f, .38f}, {44.05f, -217.6f, 1.1f, .4f}, {44.0f, -218.9f, 1.0f, .36f}, {43.9f, -221.4f, .95f, .36f}, {43.9f, -230.2f, 1.0f, .36f}}); at("hydrangea", {{43.6f, -219.6f, 1.05f, .68f}, {44.0f, -215.3f, .85f, .55f}, {44.0f, -216.9f, .9f, .55f}}); at("oakleaf", {{42.9f, -218.4f, 1.5f, .9f}});
    // Revson Plaza, the raised bed beside the bridge: roses and a loose shrub over the grasses (992, 998)
    for (vec4 q : {vec4{145.4f, -15.2f, .95f, .55f}, vec4{146.6f, -14.9f, 1.05f, .60f}, vec4{147.9f, -15.1f, .95f, .55f}, vec4{149.0f, -14.8f, .9f, .5f}}) flora(w, "rose", q.x, q.y, q.z, q.w, {}, 48.82f);
}
