// Green market umbrellas over the strap tables: eight panels of acrylic canvas 2.26 m across on bright aluminium, put up in April and taken in at the end of October, folded when it rains, snows or blows.
// Size against the 36 inch table under them, form and places after the walk of early autumn: 106 to 120, 154 to 172, 326, 706 to 712, 1340, 1630 to 1664.
#include "campus.h"
#include "moment.h"
#include "render.h"
namespace {
constexpr float RIM = 1.13f, ZRIM = 2.02f, ZTOP = 2.47f, VENT = .30f;
const Tint CANVAS{14, 98, 74}, UNDER{9, 68, 52}, ALUM{226, 228, 228};
float hem(float r) { const float t = (r - .06f) / (RIM - .06f); return ZTOP - (ZTOP - ZRIM) * (t * .94f + t * t * .06f); }      // height of a rib
vec3 dirOf(float a) { return {std::cos(a), std::sin(a), 0}; }
// cloth between ribs k and k+1 from radius r0 to r1, taut and a little hollow in the middle; `up` lifts it off the ribs
void panel(MeshBuilder& b, int k, float r0, float r1, float up, int nr, int na, bool scallop) {
    const float a0 = k * PI / 4, h = std::cos(PI / 8); auto at = [&](float r, float t) { const vec3 p = dirOf(a0) * (r * (1 - t)) + dirOf(a0 + PI / 4) * (r * t); const float m = 4 * t * (1 - t), q = r / RIM; return p * (1 - (scallop && r > r1 - 1e-3f ? .022f * m : 0)) + vec3{0, 0, hem(r) + up - .018f * m * q * (1.6f - q)}; };
    (void)h; for (int side = 0; side < 2; side++) { b.tint = side ? UNDER : CANVAS; std::vector<uint32_t> id; for (int i = 0; i <= nr; i++) for (int j = 0; j <= na; j++) { const float r = mixf(r0, r1, float(i) / nr), t = float(j) / na; const vec3 p = at(r, t), n = normalize(cross(at(r + .02f, t) - at(r - .02f, t), at(r, t + .02f) - at(r, t - .02f))) * (side ? -1.f : 1.f); id.push_back(b.vert(p - vec3{0, 0, side ? .003f : 0}, n, r, t, M_FABRIC)); }
        for (int i = 0; i < nr; i++) for (int j = 0; j < na; j++) { const uint32_t a = id[size_t(i * (na + 1) + j)], c = id[size_t((i + 1) * (na + 1) + j)], d = c + 1, e = a + 1; if (side) for (uint32_t q : {a, e, d, a, d, c}) b.i.push_back(q); else for (uint32_t q : {a, c, d, a, d, e}) b.i.push_back(q); } }
    if (scallop) { b.tint = CANVAS; for (int j = 0; j < na; j++) { const vec3 p = at(r1, float(j) / na), q = at(r1, float(j + 1) / na), dn{0, 0, .022f}; b.quad(p - dn, q - dn, q, p, M_FABRIC); b.tint = UNDER; b.quad(q - dn, p - dn, p, q, M_FABRIC); b.tint = {232, 236, 230}; { const vec3 o = dirOf(a0 + PI / 8) * .0015f, bd{0, 0, .0075f}; b.quad(p - dn - bd + o, q - dn - bd + o, q - dn + o, p - dn + o, M_FABRIC); b.quad(q - dn - bd - o, p - dn - bd - o, p - dn - o, q - dn - o, M_FABRIC); } b.tint = CANVAS; } }      // the hem turned down
}
void pole(MeshBuilder& b, int l, float top) { b.tint = ALUM; b.cyl({0, 0, .60f}, {0, 0, top}, .019f, .019f, l == 0 ? 16 : l == 1 ? 6 : 3, M_ALU, false); if (l < 2) { b.lathe({{.0f, .075f}, {.010f, .070f}, {.020f, .045f}, {.013f, .020f}, {.030f, .010f}, {.034f, 0}}, l ? 6 : 14, {0, 0, top}, M_ALU); b.tint = {40, 42, 42}; b.cyl({0, 0, .775f}, {0, 0, .800f}, .034f, .030f, l ? 6 : 16, M_RUBBER, true); } }
Mesh opened(int l) {
    MeshBuilder b; pole(b, l, ZTOP + .045f); const int nr = l == 0 ? 5 : 1, na = l == 0 ? 6 : l == 1 ? 2 : 1; for (int k = 0; k < 8; k++) { panel(b, k, l == 2 ? .02f : VENT - .06f, RIM, 0, nr, na, l < 2); if (l < 2) panel(b, k, .02f, VENT + .05f, .045f, l ? 1 : 2, na, l == 0); }
    if (l < 2) { b.tint = ALUM; b.cyl({0, 0, ZTOP - .06f}, {0, 0, ZTOP - .01f}, .034f, .034f, l ? 6 : 14, M_ALU); const float zr = ZRIM - .06f; b.cyl({0, 0, zr - .035f}, {0, 0, zr + .035f}, .036f, .036f, l ? 6 : 14, M_ALU); 
        for (int k = 0; k < 8; k++) { const vec3 d = dirOf(k * PI / 4), s{-d.y, d.x, 0}; const float drop = .013f; auto bar = [&](vec3 p, vec3 q, float w, float h) { const vec3 t = normalize(q - p), u = cross(t, s); if (l) { for (float e : {-1.f, 1.f}) b.quad(p - s * (w * e), q - s * (w * e), q + s * (w * e), p + s * (w * e), M_ALU); return; } vec3 c[4] = {s * w + u * h, u * h - s * w, u * -h - s * w, s * w - u * h}; for (int j = 0; j < 4; j++) b.quad(p + c[(j + 1) % 4], q + c[(j + 1) % 4], q + c[j], p + c[j], M_ALU); };
            bar(d * .03f + vec3{0, 0, hem(.03f) - drop}, d * (RIM - .012f) + vec3{0, 0, hem(RIM) - drop + .004f}, .0075f, .006f); bar(d * .034f + vec3{0, 0, zr}, d * .60f + vec3{0, 0, hem(.60f) - drop - .008f}, .0060f, .005f); if (l == 0) { b.tint = {24, 26, 25}; b.sphere(d * (RIM - .004f) + vec3{0, 0, hem(RIM) - .008f}, {.013f, .013f, .010f}, 6, M_RUBBER); b.tint = ALUM; } }
        if (l == 0) for (int k : {1, 4}) { const vec3 d = dirOf((k + .5f) * PI / 4), s{-d.y, d.x, 0}; const vec3 p = d * (RIM * .90f) + vec3{0, 0, ZRIM + .0f}; b.tint = {16, 68, 52}; for (float e : {-1.f, 1.f}) b.quad(p - s * (.010f * e), p + s * (.010f * e), p + s * (.010f * e) - vec3{0, 0, .17f} + d * .015f, p - s * (.010f * e) - vec3{0, 0, .17f} + d * .015f, M_FABRIC); } }      // the ties hang down
    Mesh m; m.v = b.v; m.i = b.i; return m;
}
// the dining terrace before John Jay has another make: domed, without a vent, a valance with a notch at every rib, white piping round it and a white knob on top (320 to 334)
Mesh domed(int l) {
    MeshBuilder b; const float R = 1.18f, z1 = 2.46f, drop = .34f, V = .135f; pole(b, l, z1 + .02f); if (l < 2) { b.tint = {240, 240, 234}; b.sphere({0, 0, z1 + .055f}, {.034f, .034f, .036f}, l ? 6 : 12, M_FABRIC); }
    const int nr = l == 0 ? 7 : l == 1 ? 3 : 2, na = l == 0 ? 8 : l == 1 ? 4 : 1; auto rise = [&](float q) { return z1 - drop * (.34f * q + .66f * q * q); };
    auto at = [&](int k, float q, float t) { const vec3 e = dirOf(k * PI / 4) * (1 - t) + dirOf((k + 1) * PI / 4) * t; const float m = 4 * t * (1 - t); return e * (R * q) + vec3{0, 0, rise(q) - .020f * m * q * (1.5f - q)}; };
    for (int k = 0; k < 8; k++) { for (int side = 0; side < 2; side++) { b.tint = side ? UNDER : CANVAS; std::vector<uint32_t> id; for (int i = 0; i <= nr; i++) for (int j = 0; j <= na; j++) { const float q = mixf(.02f, 1, float(i) / nr), t = float(j) / na; const vec3 p = at(k, q, t), n = normalize(cross(at(k, q + .02f, t) - at(k, q - .02f, t), at(k, q, t + .02f) - at(k, q, t - .02f))) * (side ? -1.f : 1.f); id.push_back(b.vert(p - vec3{0, 0, side ? .003f : 0}, n, q * R, t, M_FABRIC)); }
            for (int i = 0; i < nr; i++) for (int j = 0; j < na; j++) { const uint32_t a = id[size_t(i * (na + 1) + j)], c = id[size_t((i + 1) * (na + 1) + j)], d = c + 1, e = a + 1; if (side) for (uint32_t q : {a, e, d, a, d, c}) b.i.push_back(q); else for (uint32_t q : {a, c, d, a, d, e}) b.i.push_back(q); } }
        std::vector<vec2> c = l == 2 ? std::vector<vec2>{{0, .8f}, {1, .8f}} : std::vector<vec2>{{0, .30f}, {.022f, .36f}, {.058f, .97f}, {.12f, 1}, {.5f, .97f}, {.88f, 1}, {.942f, .97f}, {.978f, .36f}, {1, .30f}};      // along the edge: how far down the valance hangs
        for (size_t j = 0; j + 1 < c.size(); j++) { auto P = [&](vec2 h, float add) { const vec3 e = at(k, 1, h.x); return e * vec3{1 - .010f * h.y, 1 - .010f * h.y, 1} - vec3{0, 0, V * h.y + add}; }; const vec3 a = at(k, 1, c[j].x), d = at(k, 1, c[j + 1].x), a1 = P(c[j], 0), d1 = P(c[j + 1], 0); b.tint = CANVAS; b.quad(a1, d1, d, a, M_FABRIC); b.tint = UNDER; b.quad(d1, a1, a, d, M_FABRIC);
            if (l < 2) { b.tint = {232, 236, 230}; const vec3 o = dirOf((k + .5f) * PI / 4) * .002f; vec3 t = normalize(d1 - a1), n = normalize(cross(t, dirOf((k + .5f) * PI / 4))) * .010f; if (n.z > 0) n = n * -1.f; b.quad(a1 + n + o, d1 + n + o, d1 + o, a1 + o, M_FABRIC); b.quad(d1 + n - o, a1 + n - o, a1 - o, d1 - o, M_FABRIC); } }
        if (l < 2) { b.tint = ALUM; const vec3 d = dirOf(k * PI / 4), z{0, 0, 1}; vec3 q = d * .03f + z * (rise(0) - .012f); for (int i = 1; i <= (l ? 2 : 5); i++) { const float u = float(i) / (l ? 2 : 5); const vec3 e = d * (R * u - .01f) + z * (rise(u) - .012f); b.cyl(q, e, .0042f, .0042f, l ? 3 : 5, M_ALU, false); q = e; } b.cyl(d * .03f + z * 1.98f, d * .56f + z * (rise(.56f / R) - .016f), .0040f, .0040f, l ? 3 : 5, M_ALU, false); } }
    if (l < 2) { b.tint = ALUM; b.cyl({0, 0, 1.95f}, {0, 0, 2.01f}, .032f, .032f, l ? 6 : 14, M_ALU); } Mesh m; m.v = b.v; m.i = b.i; return m;
}
Mesh folded(int l) {      // ribs down against the pole, the cloth in eight folds between them, a tie round it at two thirds
    MeshBuilder b; pole(b, l, ZTOP + .045f); const int na = l == 0 ? 48 : l == 1 ? 16 : 6, nz = l == 0 ? 9 : l == 1 ? 4 : 2; std::vector<uint32_t> id; auto at = [&](float t, float a) { const float w = t < .62f ? mixf(.022f, .075f, std::pow(std::max(0.f, t / .62f), .7f)) - .022f * std::exp(-(t - .62f) * (t - .62f) * 700) : mixf(.075f, .118f, (t - .62f) / .38f) - .030f * std::exp(-(t - .62f) * (t - .62f) * 300), f = std::cos(8 * a + 1.4f * t * std::sin(3 * a)); return dirOf(a) * (w * (1 + .30f * f * smoothstep(.02f, .4f, t))) + vec3{0, 0, ZTOP + .02f - 1.17f * t - (t > .98f ? .03f * f : 0)}; };
    b.tint = CANVAS; for (int i = 0; i <= nz; i++) for (int j = 0; j <= na; j++) { const float t = float(i) / nz, a = 6.28318f * j / na; id.push_back(b.vert(at(t, a), normalize(cross(at(t, a + .02f) - at(t, a - .02f), at(t - .01f, a) - at(t + .01f, a))), a, t, M_FABRIC)); } for (int i = 0; i < nz; i++) for (int j = 0; j < na; j++) { const uint32_t p = id[size_t(i * (na + 1) + j)], q = id[size_t((i + 1) * (na + 1) + j)]; for (uint32_t x : {p, q, q + 1, p, q + 1, p + 1}) b.i.push_back(x); }
    { b.tint = UNDER; const uint32_t c = b.vert({0, 0, ZTOP - 1.13f}, {0, 0, -1}, 0, 0, M_FABRIC); std::vector<uint32_t> r; for (int j = 0; j < na; j++) r.push_back(b.vert(at(1, 6.28318f * j / na), {0, 0, -1}, 0, 0, M_FABRIC)); for (int j = 0; j < na; j++) for (uint32_t x : {c, r[size_t((j + 1) % na)], r[size_t(j)]}) b.i.push_back(x); }
    if (l < 2) { b.tint = {16, 68, 52}; b.lathe({{.066f, -.012f}, {.068f, 0}, {.066f, .012f}}, l ? 8 : 20, {0, 0, ZTOP + .02f - 1.17f * .62f}, M_FABRIC); }
    Mesh m; m.v = b.v; m.i = b.i; return m;
}
void build(World& w) {
    for (int k = 0; k < 3; k++) { Proto P; P.name = k == 2 ? "shade_domed" : k ? "shade_shut" : "shade_open"; P.nlod = 3; P.dist[0] = 14; P.dist[1] = 60; P.dist[2] = 420; P.radius = 2.8f; P.shadowLod = 1; P.collide = false; for (int l = 0; l < 3; l++) P.lod[l] = k == 2 ? domed(l) : k ? folded(l) : opened(l); if (getenv("SHRUBSTATS")) fprintf(stderr, "%-28s %6zu %6zu %6zu triangles\n", P.name.c_str(), P.lod[0].i.size() / 3, P.lod[1].i.size() / 3, P.lod[2].i.size() / 3); w.addProto(std::move(P)); }
    // the tables the walk of early autumn found where the tour in December had none
    if (const int t = w.proto("tb_strap3"); t >= 0) { Proto q = w.protos[size_t(t)]; q.name = "tb_strap3_warm"; w.addProto(std::move(q)); }
    struct At { float x, y; bool table; };
    for (At q : {At{-60.0f, -138.65f, true}, {-64.1f, -138.6f, true}, {-68.3f, -138.5f, true}, {-72.2f, -138.45f, true},      // under the south wall of Pulitzer Hall: 106 to 120
                 {-80.9f, -157.35f, true}, {-81.2f, -166.2f, true}, {-81.4f, -172.7f, true}, {-81.0f, -179.0f, true}, {-95.8f, -179.8f, true},      // along the lawn before Furnald: 154 to 172
                 {183.3f, -4.0f, true}, {190.0f, -3.9f, true},      // by the sunken court of Revson Plaza: 846, 960
                 {204.1f, -33.9f, false}, {204.1f, -40.1f, false}, {204.3f, -46.5f, false}, {204.3f, -54.9f, false}, {195.2f, -34.4f, false},      // east of the Law School: 896, 908
                 {57.5f, -233.3f, true}, {61.2f, -233.1f, true}, {64.1f, -233.2f, true}, {66.9f, -233.0f, true}, {69.6f, -233.2f, true}, {72.0f, -233.1f, true}, {60.6f, -235.9f, true}, {65.4f, -236.0f, true}, {70.8f, -235.9f, true},      // the dining terrace before John Jay: 316 to 332
                 {-76.4f, -62.75f, true}, {-75.9f, -68.9f, true}, {-103.4f, -63.2f, true}, {-106.2f, -66.4f, true}, {-105.6f, -69.3f, true}, {-109.0f, -68.9f, true}, {-110.4f, -66.1f, true}, {-113.9f, -65.8f, true},      // the terrace before the porch of Dodge: 1620, 1630, 1640, 1646, 1662, placed with solved cameras
                 {-58.85f, 71.95f, false}, {-65.25f, 71.95f, false}, {-71.75f, 71.95f, false}, {-52.6f, 77.6f, false}, {-52.4f, 85.5f, false},      // Havemeyer: 1340 to 1344
                 {-39.6f, 72.3f, true}, {-33.75f, 72.35f, true}, {-29.1f, 72.4f, true}, {-35.0f, 77.2f, true}, {31.7f, 72.4f, true},      // the terraces beside Uris, seen over their parapets: 1208, 1270 to 1280
                 {-52.0f, -202.5f, false}, {-51.75f, -208.3f, false}, {-51.45f, -214.2f, false}, {-51.4f, -220.2f, false}, {-51.5f, -226.0f, false},      // Lerner's east side: 210 to 220
                 {53.55f, 81.4f, false}, {53.5f, 87.6f, false}, {53.6f, 94.0f, false},      // Schermerhorn Extension
                 {103.5f, -62.8f, false}, {109.1f, -63.1f, false}, {102.8f, -70.6f, false}}) {      // Kent, by the stairs to the bridge: 706 to 712
        const float u = hashf(int(q.x * 10), int(q.y * 10)), z = w.groundZ(q.x, q.y); if (q.table) w.put("tb_strap3_warm", {q.x, q.y, z}, u * 6.28f); const uint8_t v = uint8_t(236 + 19 * u); const bool jay = q.y < -230.f; for (const char* n : {jay ? "shade_domed" : "shade_open", "shade_shut"}) w.put(n, {q.x, q.y, z}, u * 6.28f, 0, 0, Tint{v, v, v}); }
}
#ifndef __EMSCRIPTEN__      // a browser builds nothing (cook.cpp)
Own reg({}, build, 1);
#endif
}
// put up from April to October, folded in rain, snow and wind; not in the pictures of the tour and the old presets, which are winter's
void Renderer::shades(float day) {
    static int open = -1, shut = -1, dome = -1; if (open < 0) { open = world->proto("shade_open"); dome = world->proto("shade_domed"); shut = world->proto("shade_shut"); } if (open < 0 || size_t(open) >= live.size()) return; const auto& now = weatherNow(); static bool folded = false; const float blow = now.mean; folded = (this->day.on && this->day.m.run >= 0 ? false : now.rain > .05f) || now.snow > .02f || blow > (folded ? 6.5f : 8.f);      // in the shared day a shower lasts three minutes: nobody runs to fold them for that, only for a storm
   
    const bool up = day > 98 && day < 304; live[size_t(open)] = up && !folded; if (dome >= 0) live[size_t(dome)] = up && !folded; live[size_t(shut)] = up && folded;
}
