// The quadrangle of Union Theological Seminary as a garden, after photographs of 2005 and 2017 (Flickr 173574349, 173582377, 23868996858; looked at only): green benches of slats along the path before the chapel tower, small tables with chairs,
// a pot on the steps, a black post with a white globe, loose shrubs in beds along the walls. How many there are and where the others stand is a guess; none is taken from a photograph of today.
#include "kit_p3_union.h"
#include "kit_p3_tc.h"
#include "tc_kit.h"
namespace p3 {
using namespace un;
namespace {
void parts(World& w) {
    if (w.proto("p3_qbench") >= 0) return; const Tint GR{58, 92, 70}, IR{40, 42, 42};
    { Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; const float X = .92f; b.tint = GR; const int n = l == 2 ? 1 : 6; for (int k = 0; k < n; k++) { const float u = float(k) / n, d = .44f / n; b.box({-X, -.40f + u * .44f + .006f, .425f + .012f * std::sin(u * 3)}, {X, -.40f + u * .44f + d - .006f, .452f + .012f * std::sin(u * 3)}, M_PAINT, l ? 16 : 0); } const int m = l == 2 ? 1 : 5; for (int k = 0; k < m; k++) { const float z = .53f + .36f * k / m, y = .055f + .055f * k / m; b.box({-X, y, z}, {X, y + .022f, z + .36f / m - .014f}, M_PAINT, 0); }
        b.tint = IR; for (float x : {-X + .10f, 0.f, X - .10f}) { if (l == 2 && x == 0) continue; b.box({x - .022f, -.38f, 0}, {x + .022f, -.335f, .425f}, M_IRON, 16); b.box({x - .022f, .06f, 0}, {x + .022f, .105f, .52f}, M_IRON, 16); b.box({x - .022f, .085f, .50f}, {x + .022f, .125f, .90f}, M_IRON, 0); b.box({x - .022f, -.38f, .395f}, {x + .022f, .10f, .425f}, M_IRON, 0); if (x != 0 && l < 2) { b.box({x - .026f, -.40f, .635f}, {x + .026f, .09f, .665f}, M_IRON, 0); b.box({x - .018f, -.375f, .43f}, {x + .018f, -.34f, .64f}, M_IRON, 48); } } b.tint = {}; } reg3(w, "p3_qbench", P, 14, 50, 1e9f, 1.3f, true, true); }
    { Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; const int n = l == 0 ? 24 : l == 1 ? 12 : 6; b.tint = GR; b.lathe({{.37f, .700f}, {.38f, .705f}, {.38f, .722f}, {.37f, .728f}, {0, .730f}}, n, {0, 0, 0}, M_PAINT); b.tint = IR; b.lathe({{.20f, 0}, {.21f, .015f}, {.05f, .05f}, {.026f, .09f}, {.026f, .68f}, {.10f, .70f}}, l ? 6 : 14, {0, 0, 0}, M_IRON); b.tint = {}; } reg3(w, "p3_qtable", P, 14, 45, 1e9f, .6f, true, true); }
    { Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; b.tint = GR; const int n = l ? 1 : 5; for (int k = 0; k < n; k++) b.box({-.20f, -.20f + .40f * k / n + .004f, .440f}, {.20f, -.20f + .40f * (k + 1) / n - .004f, .456f}, M_PAINT, 0); for (int k = 0; k < 3; k++) b.box({-.20f, .205f + .02f * k, .58f + .10f * k}, {.20f, .220f + .02f * k, .65f + .10f * k}, M_PAINT, 0); b.tint = IR; if (l < 2) for (float x : {-.195f, .195f}) { b.cyl({x, -.19f, 0}, {x, .20f, .45f}, .009f, .009f, 5, M_IRON, false); b.cyl({x, .20f, 0}, {x, -.19f, .45f}, .009f, .009f, 5, M_IRON, false); b.cyl({x, .19f, .44f}, {x, .26f, .87f}, .010f, .010f, 5, M_IRON, false); } b.tint = {}; } reg3(w, "p3_qchair", P, 12, 40, 1e9f, .6f, true, true); }
    { Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; b.tint = {206, 200, 188}; b.lathe({{.20f, 0}, {.21f, .05f}, {.13f, .10f}, {.10f, .16f}, {.14f, .20f}, {.27f, .34f}, {.33f, .52f}, {.34f, .60f}, {.39f, .64f}, {.39f, .69f}, {.32f, .69f}, {.30f, .62f}, {0, .60f}}, l == 0 ? 22 : l == 1 ? 12 : 6, {0, 0, 0}, SM); b.tint = {}; } reg3(w, "p3_qurn", P, 20, 70, 1e9f, .8f, true, true); }
}
}  // namespace
void quadrangle(World& w, float z) {
    parts(w); const float D = PI / 180; auto put = [&](const char* n, float x, float y, float deg) { w.put(n, {x, y, z}, deg * D); };
    // benches face the paths
    for (float x : {-204.0f, -199.6f}) put("p3_qbench", x, 298.75f, 180); for (float x : {-186.0f, -182.4f}) put("p3_qbench", x, 302.8f, 0); for (float y : {276.5f, 288.0f}) { put("p3_qbench", -195.5f, y, 90); put("p3_qbench", -191.7f, y + 3.2f, -90); } put("p3_qbench", -185.7f, 322.0f, -90); put("p3_qbench", -185.7f, 331.5f, -90);
    // two tables where the paths meet
    for (vec2 t : {vec2{-198.4f, 304.6f}, vec2{-195.0f, 305.4f}}) { put("p3_qtable", t.x, t.y, 0); int k = 0; for (float a : {20.f, 150.f, 265.f}) { const float r = a + 11 * (k++) + t.x * 7; put("p3_qchair", t.x + .62f * std::cos(r * D), t.y + .62f * std::sin(r * D), r - 90); } }
    for (vec2 u : {vec2{-207.2f, 296.6f}, vec2{-207.2f, 305.4f}, vec2{-195.2f, 267.0f}, vec2{-191.9f, 267.0f}}) { put("p3_qurn", u.x, u.y, 0); plant(w, "yew", u.x, u.y, .22f, .34f, {}, z + .60f); }
    // lamps
    for (vec2 q : {vec2{-206.6f, 294.8f}, vec2{-196.0f, 298.6f}, vec2{-191.4f, 303.0f}, vec2{-180.4f, 298.6f}, vec2{-196.0f, 283.0f}, vec2{-190.0f, 326.5f}, vec2{-180.6f, 346.2f}}) lampGlobe(w, {q.x, q.y, z});
    // beds: evergreens of several kinds with gaps, bare bushes, ground cover, nothing in a line
    static const char* EV[6] = {"yew", "rhodo", "laurel", "box", "rhodo", "yew"}; auto bed = [&](float x0, float x1, float y0, float y1, uint64_t seed, float dens) { Rng g(seed); const float A = (x1 - x0) * (y1 - y0); const int n = int(A * dens); for (int k = 0; k < n; k++) { const float x = g.range(x0 + .35f, x1 - .35f), y = g.range(y0 + .35f, y1 - .35f), r = g.f(); if (r < .34f) { const float s = g.range(.38f, .85f); plant(w, EV[g.i(6)], x, y, s, s * g.range(1.0f, 1.7f)); } else if (r < .52f) plant(w, g.i(2) ? "canes" : "open", x, y, g.range(.4f, .8f), g.range(.7f, 1.5f), {150, 138, 124}); else plant(w, r < .8f ? "cover" : "juniper", x, y, g.range(.3f, .55f), g.range(.18f, .4f)); } };
    bed(-179.7f, -178.0f, 264.0f, 298.6f, 11, .85f); bed(-179.7f, -178.0f, 303.6f, 346.6f, 12, .85f); bed(-207.9f, -206.5f, 266.0f, 293.6f, 13, .85f); bed(-206.0f, -198.8f, 264.2f, 267.3f, 14, .7f); bed(-188.4f, -180.2f, 264.2f, 267.3f, 15, .7f); bed(-188.6f, -178.4f, 350.0f, 354.8f, 16, .6f);
    // kerbs of stone round the beds
    auto& b = w.st; b.frame({0, 0, 0}); auto kerb = [&](vec2 a, vec2 c) { const vec2 d = normalize(c - a); const float L = length(c - a); const int n = std::max(1, int(L / 1.4f + .5f)); for (int k = 0; k < n; k++) { const vec2 p = a + d * (L * k / n + .004f), q = a + d * (L * (k + 1) / n - .004f); b.tint = mul({196, 190, 178}, .90f + .14f * float(hash2(int(p.x * 7), int(p.y * 7)) % 97) / 97); b.box({std::min(p.x, q.x) - (d.x == 0 ? .06f : 0), std::min(p.y, q.y) - (d.y == 0 ? .06f : 0), z - .15f}, {std::max(p.x, q.x) + (d.x == 0 ? .06f : 0), std::max(p.y, q.y) + (d.y == 0 ? .06f : 0), z + .055f}, SM, 16); } b.tint = {}; };
    kerb({-179.7f, 265.7f}, {-179.7f, 299.3f}); kerb({-179.7f, 302.2f}, {-179.7f, 346.9f}); kerb({-206.4f, 265.7f}, {-206.4f, 299.3f}); kerb({-206.4f, 265.6f}, {-195.0f, 265.6f}); kerb({-192.2f, 265.6f}, {-179.7f, 265.6f}); kerb({-188.8f, 349.5f}, {-177.9f, 349.5f});
}
}  // namespace p3
