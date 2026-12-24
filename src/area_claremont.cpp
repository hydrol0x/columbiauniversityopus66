// Round the head of Riverside Drive: the stone of the Amiable Child, and the small things of Sakura Park (sign, drinking fountains, baskets).
// The stone: urn 2 ft 4 in high and 1 ft 1 in wide on a pedestal 2 ft 4 in high and 2 ft wide, light grey Barre granite, 1967 (measures and wording from the monuments pages of the city's Parks Department).
#include "campus.h"
#include "lettering.h"
#include "masonry.h"
#include "ninekit.h"
namespace {
const Mat G = M_GRANITE;
void urn(World& w) {
    auto& m = w.st; const float x = -451.6f, y = 585.9f, z = w.groundZ(x, y); m.frame({x, y, z}, PI / 2); const Tint T = stoneTint({.50f, .50f, .485f});      // its -y looks east to the walk
    m.tint = stoneTint({.40f, .40f, .385f}); m.box({-.46f, -.46f, -.25f}, {.46f, .46f, .07f}, G, 16); m.tint = T; const float z0 = .07f, H = .711f;
    m.box({-.335f, -.335f, z0}, {.335f, .335f, z0 + .085f}, G, 16 | 32); auto slope = [&](float a, float za, float b, float zb) { for (int s = 0; s < 4; s++) { const float q = s * PI / 2, c = std::cos(q), k = std::sin(q); auto R = [&](float u, float v, float h) { return vec3{u * c - v * k, u * k + v * c, h}; }; m.quad(R(-a, -a, za), R(a, -a, za), R(b, -b, zb), R(-b, -b, zb), G); } };
    slope(.335f, z0 + .085f, .285f, z0 + .115f); m.box({-.285f, -.285f, z0 + .115f}, {.285f, .285f, z0 + H - .115f}, G, 16 | 32); slope(.285f, z0 + H - .115f, .325f, z0 + H - .080f); m.box({-.335f, -.335f, z0 + H - .080f}, {.335f, .335f, z0 + H - .02f}, G, 32); slope(.335f, z0 + H - .02f, .17f, z0 + H);
    m.box({-.12f, -.12f, z0 + H - .005f}, {.12f, .12f, z0 + H + .045f}, G, 16); const float u = z0 + H + .045f;
    m.lathe({{.100f, 0}, {.104f, .012f}, {.092f, .026f}, {.060f, .040f}, {.044f, .062f}, {.040f, .085f}, {.052f, .098f}, {.050f, .108f}, {.072f, .118f}, {.108f, .150f}, {.136f, .200f}, {.154f, .265f}, {.163f, .335f}, {.165f, .390f}, {.158f, .425f}, {.142f, .448f}, {.150f, .456f}, {.158f, .470f}, {.150f, .484f}, {.128f, .496f}, {.112f, .525f}, {.086f, .556f}, {.052f, .578f}, {.030f, .588f}, {.026f, .600f}, {.040f, .614f}, {.044f, .632f}, {.034f, .650f}, {0, .664f}}, 28, {0, 0, u}, G);
    Type t; t.cut = INCISED; t.depth = .003f; t.m = G; t.ink = {112, 112, 108}; const float f = -.2855f; const struct { const char* s; float z, cap, fit; } L[] = {{"ERECTED TO THE MEMORY", .565f, .026f, .47f}, {"OF AN AMIABLE CHILD", .515f, .026f, .42f}, {"ST. CLAIRE POLLOCK", .450f, .032f, .48f}, {"DIED 15 JULY 1797", .385f, .026f, .38f}, {"IN THE FIFTH YEAR OF HIS AGE", .335f, .021f, .48f}};
    for (auto& l : L) { t.cap = l.cap; t.fit = l.fit; type(m, ahead(0, f, l.z + .02f), l.s, t); }
    m.tint = {30, 32, 33}; for (float a : {-1.22f, 1.22f}) for (float b : {-1.22f, 1.22f}) { m.box({a - .025f, b - .025f, -.2f}, {a + .025f, b + .025f, 1.22f}, M_IRON, 16); m.sphere({a, b, 1.26f}, {.045f, .045f, .05f}, 8, M_IRON); }
    m.tint = {}; m.frame({0, 0, 0}); if (w.proto("rp_iron") >= 0) for (int q = 0; q < 4; q++) { const float a = q * PI / 2; w.put("rp_iron", {x + 1.22f * std::cos(a), y + 1.22f * std::sin(a), z}, a + PI / 2, 0, 0, {}, 1, .5f); }
}
void things(World& w) {
    if (w.proto("dk_fount") < 0) part(w, "dk_fount", 2, 24, 160, 0, [](Kit& k, int l) { const Tint GR{38, 52, 44}; k.tint = GR; k.bx({0, -.11f}, {0, .11f}, {0, -.05f}, {0, .84f}, -.11f, .11f, M_PAINT); k.bx({0, -.16f}, {0, .16f}, {0, -.05f}, {0, .06f}, -.16f, .16f, M_PAINT); k.tint = {176, 178, 178}; k.bx({0, -.19f}, {0, .19f}, {0, .84f}, {0, .90f}, -.30f, .14f, M_BRONZE); if (l) return; k.tint = {120, 124, 124}; k.bx({0, -.15f}, {0, .15f}, {0, .895f}, {0, .902f}, -.26f, .06f, M_BRONZE); k.tint = {190, 192, 190}; k.bx({0, -.018f}, {0, .018f}, {0, .90f}, {0, .955f}, .07f, .11f, M_BRONZE); k.bx({0, -.012f}, {0, .012f}, {0, .94f}, {0, .96f}, .02f, .09f, M_BRONZE); k.bx({0, -.03f}, {0, .03f}, {0, .70f}, {0, .76f}, -.135f, -.11f, M_BRONZE); });
    for (vec3 q : {vec3{-296.5f, 507.8f, PI / 2}, {-301.2f, 401.5f, 0}}) w.put("dk_fount", {q.x, q.y, w.groundZ(q.x, q.y)}, q.z, 0, 0, {}, 1, .5f);
    for (vec3 q : {vec3{-299.0f, 437.f, 0}, {-299.1f, 489.f, 0}, {-259.8f, 416.5f, 0}, {-259.6f, 497.5f, 0}, {-302.8f, 403.6f, 0}}) if (w.proto("trash_nyc") >= 0) w.put("trash_nyc", {q.x, q.y, w.groundZ(q.x, q.y)}, 0, 0, 0, {}, 1, .5f);
    // the sign of the park on the fence beside the gate, read from the Drive
    { auto& m = w.st; const float x = -309.18f, y = 491.2f, z = w.groundZ(-310.5f, y); m.frame({x, y, z}, -PI / 2); m.tint = {30, 62, 46}; m.box({-.62f, -.03f, .72f}, {.62f, 0, 1.36f}, M_PAINT); m.tint = {226, 222, 204}; for (float s : {-1.f, 1.f}) { m.box({s * .585f - .006f, -.0325f, .755f}, {s * .585f + .006f, -.029f, 1.325f}, M_PAINT, 8 | 16 | 32); m.box({-.585f, -.0325f, 1.04f + s * .285f - .006f}, {.585f, -.029f, 1.04f + s * .285f + .006f}, M_PAINT, 8 | 16 | 32); } Type t; t.ink = {226, 222, 204}; t.cap = .115f; t.fit = .92f; type(m, ahead(0, -.0315f, 1.12f), "Sakura Park", t); t.cap = .042f; t.fit = .74f; type(m, ahead(0, -.0315f, .97f), "City of New York", t); type(m, ahead(0, -.0315f, .87f), "Parks & Recreation", t); m.tint = {}; m.frame({0, 0, 0}); }
}
void island(World& w) {      // planted triangle where the lower drive leaves: low shrubs, taller in the middle
    Rng g(524); const vec2 T[3] = {{-323.6f, 536.f}, {-317.4f, 537.2f}, {-321.4f, 525.4f}}; for (int k = 0; k < 46; k++) { float a = g.f(), b = g.f(); if (a + b > 1) { a = 1 - a; b = 1 - b; } const vec2 p = T[0] + (T[1] - T[0]) * a + (T[2] - T[0]) * b, c = (T[0] + T[1] + T[2]) * (1 / 3.f); const float in = clampf(1 - length(p - c) / 5.5f, 0, 1); const int q = g.i(10); plant(w, q < 3 ? "euonymus" : q < 5 ? "barberry" : q < 8 ? "yewloose" : "azalea", p.x, p.y, g.range(.45f, .7f) + .25f * in, g.range(.5f, .8f) + .7f * in, q < 5 ? Tint{255, 250, 190} : Tint{}); }
    for (vec2 p : {vec2{-326.4f, 575}, {-325.8f, 597}, {-326.0f, 590}, {-324, 603}}) plant(w, "holly", p.x, p.y, 1.3f, 1.9f);      // evergreens on the bank behind the fence
}
void build(World& w) { urn(w); if (owned(1090100)) things(w); }
Own reg({}, build, 1), regP({}, island, 2);
}
