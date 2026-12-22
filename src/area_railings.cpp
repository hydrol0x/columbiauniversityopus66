// Railings that belong to the grounds rather than to one building: the chained posts round the lawns of Low Plaza and College Walk. Lines from the leaf-off
// aerial, spacing and heights from seconds 100, 108, 120, 162, 1254 and 1266 of the walking tour. The kit is in railkit.h.
#include "campus.h"
#include "railkit.h"
#include <functional>
namespace {
void lawns(World& w) {
    using V = std::vector<vec2>; auto mir = [](V p) { for (auto& q : p) q.x = -1 - q.x; return p; };
    // College Walk: four lawns by the plaza and the four long tree beds
    for (float y : {-101.14f, -114.64f}) for (auto e : {vec2{-41.94f, -5.66f}, vec2{4.66f, 40.84f}, vec2{-112.64f, -49.36f}, vec2{47.76f, 112.64f}}) rk::chainLoop(w, {{e.x, y}, {e.y, y}, {e.y, y + 6.28f}, {e.x, y + 6.28f}}, true, 1.86f);      // just inside the kerbs of gate.cpp
    // Low Plaza: the lawns between the fountains and the stairs to Dodge and Kent
    const V L[] = {{{-40.35f, -69.0f}, {-33.05f, -69.0f}, {-33.05f, -61.85f}, {-37.85f, -61.85f}, {-38.35f, -64.1f}, {-39.4f, -64.72f}, {-40.35f, -64.8f}}, {{-31.35f, -69.0f}, {-27.62f, -69.0f}, {-26.25f, -67.6f}, {-23.95f, -66.75f}, {-23.95f, -61.85f}, {-31.35f, -61.85f}},
                   {{-38.85f, -80.4f}, {-33.05f, -80.4f}, {-33.05f, -73.35f}, {-38.85f, -73.35f}}, {{-31.35f, -80.4f}, {-23.95f, -80.4f}, {-23.95f, -75.75f}, {-26.25f, -74.9f}, {-27.62f, -73.35f}, {-31.35f, -73.35f}}, {{-49.6f, -81.5f}, {-42.25f, -81.5f}, {-42.25f, -73.9f}, {-49.6f, -73.9f}}};
    for (auto& p : L) { rk::chainLoop(w, p, true, 1.80f); rk::chainLoop(w, mir(p), true, 1.80f); }
}
// ---- garden gates before Butler's east door (1602, 1686): square openwork piers under a caged finial, leaves whose head sweeps up to the middle ----
int put3(World& w, const char* name, float d0, float d1, float d2, float rad, const std::function<void(MeshBuilder&, int)>& f) { Proto P; P.name = name; P.nlod = 3; P.dist[0] = d0; P.dist[1] = d1; P.dist[2] = d2; P.radius = rad; for (int l = 0; l < 3; l++) { MeshBuilder m; f(m, l); rk::quiet(m, 0); P.lod[l].v = std::move(m.v); P.lod[l].i = std::move(m.i); } return w.addProto(std::move(P)); }
const Tint IRON{33, 34, 37};
void finial(MeshBuilder& m, vec3 c, float s, int seg) { m.lathe({{.016f, 0}, {.030f, .02f}, {.030f, .04f}, {.014f, .055f}, {.013f, .075f}, {.024f, .09f}, {.013f, .105f}, {.018f, .13f}, {.026f, .155f}, {.020f, .20f}, {.010f, .25f}, {0, .29f}}, seg, c, M_PAINT); (void)s; }
void gardenGate(World& w) {
    const float H = 2.05f, A = .17f;
    const int pier = put3(w, "rl_gatepier", 12, 40, 260, 1.6f, [&](MeshBuilder& m, int l) {
        m.tint = IRON; const int per = l ? 0 : 1; const rk::Sec st = rk::bar(.036f, .036f, .004f, per), th = rk::bar(.012f, .026f, .003f, per); for (int i = 0; i < 4; i++) { const float a = i & 1 ? A : -A, b = i & 2 ? A : -A; rk::sweep(m, {{a, b, 0}, {a, b, H}}, st, M_PAINT, 0); if (l < 2) finial(m, {a, b, H + .055f}, 1, l ? 5 : 8); }
        for (float q : {.03f, .14f, 1.34f, H - .02f}) { const float e = A + .022f; std::vector<vec3> r{{-e, 0, q}}; m.box({-e, -e, q}, {e, -e + .036f, q + .036f}, M_PAINT); m.box({-e, e - .036f, q}, {e, e, q + .036f}, M_PAINT); m.box({-e, -e + .036f, q}, {-e + .036f, e - .036f, q + .036f}, M_PAINT); m.box({e - .036f, -e + .036f, q}, {e, e - .036f, q + .036f}, M_PAINT); (void)r; }
        m.sweep({{-A - .02f, -A - .02f}, {A + .02f, -A - .02f}, {A + .02f, A + .02f}, {-A - .02f, A + .02f}}, true, {{0, 0}, {.012f, .008f}, {.020f, .022f}, {.040f, .034f}, {.040f, .050f}, {-.16f, .058f}}, H, M_PAINT);
        // sides: two interlaced wavy straps that make a chain of pointed ovals, a rosette where they cross
        const int N = l == 0 ? 56 : l == 1 ? 28 : 14; for (int f = 0; f < 4; f++) { m.frame({0, 0, 0}, f * PI / 2); for (int e = -1; e <= 1; e += 2) { std::vector<vec3> q; for (int k = 0; k <= N; k++) { const float t = float(k) / N; q.push_back({e * .108f * std::sin(t * 7 * PI), -A - e * .006f, mixf(.17f, 1.34f, t)}); } rk::sweep(m, q, th, M_PAINT, 0); q.clear(); for (int k = 0; k <= N / 2; k++) { const float t = float(k) / (N / 2); q.push_back({e * .108f * std::sin(t * 3 * PI), -A - e * .006f, mixf(1.376f, H - .16f, t)}); } rk::sweep(m, q, th, M_PAINT, 0); }
            if (l < 2) { for (int k = 1; k < 7; k++) m.sphere({0, -A, mixf(.17f, 1.34f, k / 7.f)}, {.022f, .020f, .022f}, l ? 5 : 8, M_PAINT); for (int k = 1; k < 3; k++) m.sphere({0, -A, mixf(1.376f, H - .16f, k / 3.f)}, {.022f, .020f, .022f}, l ? 5 : 8, M_PAINT); for (int k = 0; k < 7; k++) rk::sweep(m, {{0, -A, mixf(.17f, 1.34f, (k + .18f) / 7)}, {0, -A, mixf(.17f, 1.34f, (k + .82f) / 7)}}, rk::tube(.008f, 5), M_PAINT, 0); }
            for (int k = 0; k < 5; k++) { std::vector<vec3> c; for (int q = 0; q <= (l ? 6 : 12); q++) { const float t = 2 * PI * q / (l ? 6 : 12); c.push_back({-.124f + .062f * k + .029f * std::cos(t), -A, H - .09f + .029f * std::sin(t) * 1.6f}); } if (l < 2) rk::sweep(m, c, rk::bar(.009f, .018f, .002f, 0), M_PAINT, 0); } }
        m.frame({0, 0, 0}); for (int k = 0; k < 8; k++) { std::vector<vec3> c; const float t = k * PI / 4; for (int q = 0; q <= (l ? 5 : 10); q++) { const float u = q / (l ? 5.f : 10.f), r = .150f * std::pow(std::max(0.f, 1 - std::pow(u, 2.4f)), .5f) + .020f; c.push_back({r * std::cos(t), r * std::sin(t), H + .055f + .30f * u}); } rk::sweep(m, c, rk::bar(.016f, .012f, .003f, 0), M_PAINT, 0); }
        m.lathe({{.030f, .33f}, {.046f, .355f}, {.030f, .375f}, {.022f, .41f}, {.040f, .44f}, {.060f, .47f}, {.040f, .485f}, {.030f, .50f}, {.050f, .54f}, {.062f, .59f}, {.052f, .65f}, {.026f, .72f}, {0, .775f}}, l == 0 ? 14 : 7, {0, 0, H}, M_PAINT); });
    // the leaf stands on its hinge at u = 0 and is 1.55 m wide; its head rises in a quarter of an ellipse from the lock rail to 1.98 m
    const float W = 1.55f, ZL = 1.30f, R = .70f; auto head = [=](float u) { const float t = 1 - clampf(u / W, 0, 1); return ZL + R * std::sqrt(std::max(0.f, 1 - t * t)); };
    const int leaf = put3(w, "rl_gateleaf", 12, 40, 260, 2, [&](MeshBuilder& m, int l) {
        m.tint = IRON; const int per = l ? 0 : 1; const rk::Sec st = rk::bar(.036f, .036f, .004f, per), br = l == 2 ? rk::bar(.022f, .022f, 0, 0) : rk::bar(.019f, .019f, .003f, per), fr = rk::bar(.034f, .040f, .004f, per); rk::sweep(m, {{0, 0, .04f}, {0, 0, ZL + .02f}}, st, M_PAINT); rk::sweep(m, {{W, 0, .04f}, {W, 0, ZL + R + .02f}}, st, M_PAINT);
        std::vector<vec3> h; for (int k = 0; k <= (l ? 8 : 18); k++) { const float a = PI / 2 * k / (l ? 8.f : 18.f); h.push_back({W * (1 - std::cos(a)), 0, ZL + R * std::sin(a)}); } rk::sweep(m, h, fr, M_PAINT, 0); for (float z : {.10f, ZL}) rk::sweep(m, {{0, 0, z}, {W, 0, z}}, fr, M_PAINT, 0);
        const int n = 9; for (int k = 1; k < n; k++) { const float u = W * k / n; rk::sweep(m, {{u, 0, .10f}, {u, 0, head(u)}}, br, M_PAINT, 0); if (l < 2) finial(m, {u, 0, head(u) + .012f}, 1, l ? 5 : 8); if (l < 2) m.sphere({u, 0, ZL + .055f}, {.019f, .019f, .024f}, l ? 4 : 6, M_PAINT); } for (int k = 0; k < n; k++) { const float u = W * (k + .5f) / n; rk::sweep(m, {{u, 0, .10f}, {u, 0, ZL}}, br, M_PAINT, 0); }
        for (float u : {0.f, W}) if (l < 2) { finial(m, {u, 0, u > 0 ? ZL + R + .02f : ZL + .05f}, 1, l ? 6 : 10); } m.box({W - .22f, -.045f, ZL - .30f}, {W - .02f, .045f, ZL - .13f}, M_PAINT); for (float z : {.25f, 1.05f}) m.cyl({-.03f, 0, z}, {-.03f, 0, z + .10f}, .018f, .018f, 7, M_PAINT); });
    for (int s = -1; s <= 1; s += 2) { const float x = 48.9f, y = -225.6f + s * 1.75f, z = w.groundZ(x, y); w.put(pier, {x, y, z}); const float a = PI + s * -.12f; const vec3 o{x - .22f, y - s * .10f, z}; w.put(leaf, o, a); rk::strip(w, {{x + .17f, y - s * .17f, z}, {x - .19f, y - s * .17f, z}, {o.x + W * std::cos(a), o.y + W * std::sin(a), z}}, 1.9f); rk::strip(w, {{x + .17f, y - s * .17f, z}, {x + .17f, y + s * .17f, z}}, 1.9f); }
}
void build(World& w) { lawns(w); gardenGate(w); }
}  // namespace
static Own reg({}, build, 1);
