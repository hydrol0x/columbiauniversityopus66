// The court before Lewisohn: benches, bins and planting. Owner's film of autumn 2026, 1544 to 1586, through cameras fitted to its kerbs and lamps; the paving and the outlines of the beds are in
// tools/campus_layout.py ("court before Lewisohn"), the pair of lamps in b_lewisohn.cpp, the two maples and the oak in the list of trees.
#include "campus.h"
namespace {
const float A = -39.16f;      // axis of the door
Tint about(Rng& g, Tint t, float v) { const float k = 1 + g.range(-v, v); auto u = [&](float c) { return uint8_t(clampf(c * k, 0, 255)); }; return {u(t.r), u(t.g), u(t.b)}; }
void build(World& w) {
    auto put = [&](const char* n, float x, float y, float deg) { if (w.proto(n) >= 0) w.put(n, {x, y, w.groundZ(x, y)}, deg * PI / 180); };
    put("cu_bench", -91.25f, A - 3.18f, 180); put("cu_bench", -91.25f, A + 3.18f, 0);
    const char* N[3] = {"trash_campus_b", "trash_campus", "trash_campus_c"}; for (int k = 0; k < 3; k++) put(w.proto(N[k]) >= 0 ? N[k] : "trash_campus", -88.38f - .70f * k, A + 4.98f + .03f * k, 180 + 7.f * k);
}
void planting(World& w) {
    Rng g(1905);
    for (int k = 0; k < 11; k++) plant(w, "box", -88.15f - .94f * k + g.range(-.04f, .04f), -15.98f + g.range(-.04f, .04f), g.range(.40f, .45f), g.range(.50f, .60f), about(g, {182, 206, 168}, .07f));      // along the walk from Earl Hall (1538, 1542)
    for (int e = -1; e <= 1; e += 2) {
        auto P = [&](const char* s, float x, float d, float r, float h, Tint t) { plant(w, s, x, A + e * d, r, h, about(g, t, .07f)); };
        // clipped balls of box in a row at the edge of the lawn, from the walk to the wall (1552, 1580)
        for (int k = 0; k < 11; k++) P("box", -88.28f - .955f * k + g.range(-.04f, .04f), 6.55f + g.range(-.04f, .04f), g.range(.41f, .46f), g.range(.60f, .70f), {182, 206, 168});
        // behind the bench: a broad azalea, lower and lighter growth beside it, lilyturf at the corner by the walk (1560, 1564)
        P("azalea", -91.55f, 4.62f, .92f, 1.12f, {214, 224, 186}); P("azalea", -92.75f, 4.76f, .84f, 1.02f, {206, 220, 182}); P("azalea", -90.98f, 5.35f, .62f, .84f, {200, 216, 178}); P("azalea", -93.85f, 4.85f, .62f, .74f, {190, 200, 160});
        lilyturf(w, e < 0 ? std::vector<vec2>{{-91.0f, A - 6.0f}, {-90.25f, A - 6.0f}, {-90.25f, A - 3.85f}, {-91.0f, A - 3.85f}} : std::vector<vec2>{{-91.0f, A + 3.85f}, {-90.25f, A + 3.85f}, {-90.25f, A + 6.0f}, {-91.0f, A + 6.0f}}, .30f, {182, 208, 164});
        // round the lamp and the foot of the maple small box, not quite in line, and low evergreens before the wall (1568 to 1576)
        for (int k = 0; k < 4; k++) P("box", -94.55f - .88f * k, 3.44f + .02f * k + g.range(-.05f, .05f), g.range(.36f, .42f), g.range(.52f, .64f), {176, 204, 164});
        for (int k = 0; k < 3; k++) P("box", -94.40f - .1f * k + g.range(-.05f, .05f), 4.10f + .78f * k, g.range(.36f, .43f), g.range(.54f, .66f), {170, 198, 156});
        for (int k = 0; k < 4; k++) P("box", -98.95f + g.range(-.05f, .05f), 3.50f + .84f * k, g.range(.42f, .48f), g.range(.66f, .78f), {172, 200, 164});
        // dark evergreen along the foot of the wall behind the lawn, clipped level (1536, 1548)
        const float d1 = e < 0 ? 20.6f : 21.6f; for (float d = 7.2f; d < d1; d += .74f) P("yew", -99.12f + g.range(-.05f, .05f), d + g.range(-.05f, .05f), g.range(.50f, .56f), g.range(.62f, .70f), {176, 196, 172});
    }
}
}  // namespace
static Own reg({}, build, 1), reg2({}, planting, 2);
