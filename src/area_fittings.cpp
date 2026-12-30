// Small fixtures of the walks, read off the owner's film of September ("sept", with its second): the stone with letters south of the sundial, the round lights let into the brick at the head of
// College Walk's steps, the book returns on the library's terrace, the emergency telephones' posts with cameras and blue lamps.
#include "campus.h"
#include "signkit.h"
namespace {
const Tint BLACK{24, 25, 28}, DIRT{52, 48, 42};
Type txt(int f, float cap, Tint t, int align = 0) { Type y; y.face = f; y.cap = cap; y.ink = t; y.m = M_PAINT; y.align = align; return y; }
// ---- COLUMBIA COLLEGE CAMPUS (20 to 28): three slabs of 1.75, 1.48 and 1.39 m, a word on each, read with the sundial at one's back; thin Roman capitals, the later ones worn paler
void inlay(World& w) {
    signProto(w, "inlay_college", {30, 90, 260}, [](MeshBuilder& b, int l) {
        struct Q { const char* s; float x, fit, a; }; for (const Q& q : {Q{"COLUMBIA", -1.435f, 1.46f, .1f}, Q{"COLLEGE", .18f, 1.24f, .85f}, Q{"CAMPUS", 1.615f, 1.12f, .60f}}) {
            const float k = q.a; Type t; t.face = T_ROMAN; t.cap = .158f; t.track = .30f; t.fit = q.fit; t.lod = l; t.m = M_GRANITE; t.cut = INCISED; t.depth = .005f; t.ink = {uint8_t(118 + 60 * k), uint8_t(110 + 58 * k), uint8_t(103 + 54 * k)}; type(b, lying(q.x, -.079f, 0), q.s, t); } });
}
// ---- the lights in the brick: thick dark glass in a ring of dull steel, 15 cm across. Never seen lit
void lights(World& w) {
    signProto(w, "step_light", {7, 24, 90}, [](MeshBuilder& b, int) {
        if (!b.ink) return; Coat c; c.k = K_DISC; const Spot o = lying(0, 0, 0); auto D = [&](float d, Tint t, float gloss, float ring = 0) { c.t = t; c.gloss = gloss; c.r = ring; coat(b, o, d, d, c); };
        c.wear = 60; D(.162f, {58, 40, 34}, .85f); D(.150f, {158, 158, 152}, .38f); D(.150f, {96, 96, 92}, .5f, .004f); c.wear = 20; D(.112f, {22, 22, 22}, .7f); D(.104f, {52, 58, 58}, .07f); D(.070f, {70, 76, 74}, .07f, .006f); });
}
// ---- book return: a steel cabinet .98 m deep under a hood that stands out over a tray (248 to 250; the profile is tools/blender/b_butler_carved.py's)
void symbol(MeshBuilder& b, const Spot& o, int l, float worn) {      // the reader of American libraries, the two words round it
    const Tint K{uint8_t(34 + 50 * worn), uint8_t(34 + 48 * worn), uint8_t(37 + 42 * worn)}, P{200, 193, 178}; auto at = [&](float x, float z, float out) { return o.o + o.r * x + o.u * z + o.n * out; };
    auto fan = [&](std::vector<vec2> p, Tint t, float out) { std::vector<vec3> v; for (auto& q : p) v.push_back(at(q.x, q.y, out)); b.tint = t; b.poly(v, M_PAINT); b.tint = {}; }; auto round = [&](float x, float z, float r, int n, Tint t, float out) { std::vector<vec2> p; for (int k = 0; k < n; k++) p.push_back({x + r * std::cos(2 * PI * k / n), z + r * std::sin(2 * PI * k / n)}); fan(p, t, out); };
    round(0, 0, .165f, l ? 16 : 40, K, .0012f); if (l > 1) return; round(-.045f, .088f, .040f, l ? 10 : 20, P, .0020f);
    fan({{-.078f, -.122f}, {.052f, -.122f}, {.070f, -.112f}, {.074f, -.086f}, {.060f, -.078f}, {-.018f, -.074f}, {-.018f, .022f}, {-.030f, .036f}, {-.060f, .040f}, {-.078f, .028f}}, P, .0020f); fan({{.010f, -.046f}, {.066f, -.088f}, {.128f, -.036f}, {.118f, -.030f}, {.074f, .018f}}, P, .0020f);
    Spot c = o; c.o = at(0, 0, .0012f); Type t = txt(T_GILLB, .046f, K); t.track = .06f; typeRing(b, c, "LIBRARY", t, .186f, PI / 2, true); typeRing(b, c, "RETURN", t, .186f + .046f, -PI / 2, false);
}
void returns(World& w) {
    for (int kent = 0; kent < 2; kent++) signProto(w, kent ? "kent_return" : "butler_return", {12, 40, 400}, [kent](MeshBuilder& b, int l) {      // Kent's is older and white, with plain blue letters instead of the reader (kid 2068, 2070)
        const Tint C = kent ? Tint{178, 180, 176} : Tint{206, 192, 166}, D{150, 142, 126}; const float W = .52f, ZB = l > 1 ? 0 : .040f; const int n = l == 0 ? 6 : l == 1 ? 3 : 1; std::vector<vec2> back; for (int k = 0; k <= n; k++) { const float a = PI / 2 * k / n; back.push_back({.40f + .10f * std::sin(a), 1.24f + .10f * std::cos(a)}); }      // y, z
        b.tint = C; for (float s : {-1.f, 1.f}) {      // sides: body, then the hood with the tray's cheek
            const float x = s * W; auto F = [&](std::vector<vec2> p) { std::vector<vec3> v; for (auto& q : p) v.push_back({x, q.x, q.y}); if (s < 0) std::reverse(v.begin(), v.end()); b.poly(v, M_PAINT); };
            F({{-.50f, ZB}, {.50f, ZB}, {.50f, 1.050f}, {-.50f, 1.050f}}); std::vector<vec2> h{{-.50f, 1.050f}, {.50f, 1.050f}}; h.insert(h.end(), back.rbegin(), back.rend()); h.push_back({-.78f, 1.34f}); h.push_back({-.655f, 1.165f}); h.push_back({-.700f, 1.150f}); F(h); }
        auto Q = [&](vec2 p, vec2 q, float in = 0) { b.quad({-W + in, p.x, p.y}, {W - in, p.x, p.y}, {W - in, q.x, q.y}, {-W + in, q.x, q.y}, M_PAINT); };
        Q({-.50f, ZB}, {-.50f, 1.05f}); Q({-.50f, 1.05f}, {-.70f, 1.15f}); Q({.50f, 1.24f}, {.50f, ZB}); for (int k = n; k > 0; k--) { Q(back[size_t(k)], back[size_t(k) - 1]); } Q(back[0], {-.78f, 1.34f}); b.tint = D; Q({-.78f, 1.318f}, {-.78f, 1.34f}); Q({-.70f, 1.15f}, {-.694f, 1.156f});
        { const Tint I{70, 67, 62}; b.tint = I; const float in = .004f; Q({-.694f, 1.156f}, {-.34f, 1.02f}, in); Q({-.34f, 1.02f}, {-.34f, 1.318f}, in); Q({-.34f, 1.318f}, {-.78f, 1.318f}, in); for (float s : {-1.f, 1.f}) { std::vector<vec3> v; for (vec2 q : {vec2{-.694f, 1.156f}, {-.34f, 1.02f}, {-.34f, 1.318f}, {-.78f, 1.318f}}) v.push_back({s * (W - in), q.x, q.y}); if (s > 0) std::reverse(v.begin(), v.end()); b.poly(v, M_PAINT); } }      // the mouth
        // stands on a dark plinth set back under it; a flap hangs in the mouth, with a bar to pull it by; doors in both sides stand a little proud, each with a round lock and its T handle (kid 2578, tour 1790)
        const float DP = .006f; if (l < 2) {
            b.tint = {46, 45, 43}; rbox(b, {-W + .035f, -.465f, -.01f}, {W - .035f, .465f, ZB + .004f}, .002f, M_PAINT, l, 16); b.tint = D; Q({-.470f, 1.105f}, {-.415f, 1.316f}, .010f); if (!l) { b.tint = {34, 34, 36}; b.tube({{-.17f, -.448f, 1.180f}, {-.17f, -.482f, 1.172f}, {.17f, -.482f, 1.172f}, {.17f, -.448f, 1.180f}}, .008f, 8, M_CHROME); b.cyl({-W + .004f, -.418f, 1.312f}, {W - .004f, -.418f, 1.312f}, .007f, .007f, 8, M_CHROME); }
            for (float s : {-1.f, 1.f}) { const float a = std::min(s * (W - .002f), s * (W + DP)), c = std::max(s * (W - .002f), s * (W + DP)); b.tint = {70, 67, 62}; rbox(b, {std::min(s * (W - .002f), s * (W + .0012f)), -.462f, ZB + .014f}, {std::max(s * (W - .002f), s * (W + .0012f)), .478f, 1.042f}, 0, M_PAINT, l); b.tint = C; rbox(b, {a, -.456f, ZB + .020f}, {c, .472f, 1.036f}, .003f, M_PAINT, l);
                if (!l) { const float x = s * (W + DP), y = -.375f * s /* the doors turn the same way round: the lock is at the back on the west side (tour 1782, 1788, sept 248) */, z = .600f; auto ring = [&](float r, float d0, float d1, Tint t, Mat m) { b.tint = t; const int n = 20; for (int k = 0; k < n; k++) { const float p = 2 * PI * k / n, q = 2 * PI * (k + 1) / n; auto P = [&](float g, float e) { return vec3{x + s * e, y + s * r * std::cos(g), z + r * std::sin(g)}; }; b.quad(P(p, d0), P(q, d0), P(q, d1), P(p, d1), m); b.tri(P(p, d1), P(q, d1), {x + s * d1, y, z}, m); } }; ring(.050f, 0, .005f, {26, 26, 28}, M_RUBBER); ring(.021f, .005f, .009f, {200, 200, 198}, M_CHROME); b.tint = {206, 206, 202}; b.cyl({x + s * .008f, y, z}, {x + s * .030f, y, z}, .006f, .006f, 8, M_CHROME); b.cyl({x + s * .030f, y + .026f, z + .006f}, {x + s * .030f, y - .026f, z - .006f}, .006f, .006f, 8, M_CHROME); } } }
        const float WD = l < 2 ? W + DP : W; b.tint = {}; if (l > 1) { if (!kent) { symbol(b, {{W, 0, .68f}, {0, 1, 0}, {0, 0, 1}, {1, 0, 0}}, l, 0); symbol(b, {{-W, 0, .68f}, {0, -1, 0}, {0, 0, 1}, {-1, 0, 0}}, l, 0); } return; }
        Coat c; auto seam = [&](const Spot& o, float ww, float h) { c = {}; c.t = {58, 55, 50}; c.gloss = .8f; c.wear = 0; c.far = 16; coat(b, o, ww, h, c); }; auto dirt = [&](const Spot& o, float ww, float h) { c = {}; c.k = K_GRIME; c.t = DIRT; c.a = .42f; c.r = .018f; c.w = .35f; coat(b, o, ww, h, c); };
        if (kent) {      // back, towards the walk: the words, two patches where notices were torn off, a small black plate, rust at the foot
            auto B = [&](float x, float z) { return Spot{{x, .5004f, z}, {-1, 0, 0}, {0, 0, 1}, {0, 1, 0}}; }; Type t = txt(T_GILLB, .062f, {48, 58, 122}); t.track = .10f; t.lod = l; type(b, B(0, .74f), "BOOK RETURN", t); c = {}; c.k = K_GRIME; c.t = {92, 96, 84}; c.a = .75f; c.r = .012f; c.w = .8f; coat(b, B(.10f, 1.135f), .150f, .170f, c); c.a = .45f; coat(b, B(-.16f, 1.115f), .100f, .130f, c); c = {}; c.t = {30, 30, 32}; c.gloss = .4f; coat(b, B(-.35f, 1.10f), .11f, .06f, c); seam(B(0, 1.050f), 2 * W, .004f); c = {}; c.k = K_GRIME; c.t = {120, 70, 38}; c.a = .55f; c.r = .02f; c.w = .7f; for (float x : {-.38f, .02f, .40f}) coat(b, B(x, .085f), .16f, .09f, c); dirt(B(0, .56f), 2 * W, 1.02f); }
        for (float s : {-1.f, 1.f}) { Spot o{{s * (WD + .0004f), 0, .68f}, {0, s, 0}, {0, 0, 1}, {s, 0, 0}}; if (!kent) symbol(b, o, l, 0); auto P = [&](float y, float z) { Spot q = o; q.o.y = y; q.o.z = z; return q; }; dirt(P(.008f, .548f), .92f, .97f);
            if (s > 0 && !kent) { c = {}; c.k = K_BOARD; c.t = {206, 212, 226}; c.gloss = .3f; c.wear = 30; const float tilt = .05f; Spot q = P(-.265f, .985f); q.r = {0, std::cos(tilt), std::sin(tilt)}; q.u = {0, -std::sin(tilt), std::cos(tilt)}; coat(b, q, .216f, .279f, c); auto R = [&](float x, float z, float ww, float h, Tint t) { Spot k = q; k.o = q.o + q.r * x + q.u * z; c = {}; c.t = t; c.gloss = .3f; c.wear = 0; coat(b, k, ww, h, c); };      // a sheet of paper with a code of our own
                R(0, -.122f, .208f, .034f, {20, 30, 66}); for (int i = 0; i < 11; i++) for (int j = 0; j < 11; j++) { const bool eye = (i < 3 || i > 7) && (j < 3 || j > 7) && !(i > 7 && j < 3); const int u = i < 3 ? i : i - 8, v = j < 3 ? j : j - 8; if (eye ? u != 1 || v != 1 : hash2(i * 31 + 7, j * 17 + 3) % 2) R(-.0375f + .0075f * i, -.055f + .0075f * j, .0076f, .0076f, {28, 34, 54}); }
                Spot k = q; k.o = q.o + q.u * .092f; c = {}; c.k = K_DISC; c.t = {40, 52, 92}; c.r = .003f; coat(b, k, .036f, .036f, c); k.o = q.o + q.u * .046f; type(b, k, "WHERE IS MY BOOK?", txt(T_GILLB, .009f, {28, 34, 54})); k.o = q.o - q.u * .1255f; type(b, k, "ask at the desk inside", txt(T_GILL, .008f, {220, 224, 234})); } }
        if (!kent) { Spot o = ahead(0, -.5004f, .68f); symbol(b, o, l, .45f); dirt(ahead(0, -.5004f, .525f), 2 * W, 1.05f); c = {}; c.t = {44, 42, 42}; c.gloss = .4f; c.wear = 140; c.r = .003f; coat(b, ahead(0, -.5005f, .975f), .44f, .062f, c); type(b, ahead(0, -.5006f, .982f), "Books and media of this library only.", txt(T_GILL, .0125f, {196, 190, 176})); type(b, ahead(0, -.5006f, .958f), "Loans from elsewhere: at the desk inside.", txt(T_GILL, .0125f, {196, 190, 176})); }
        { Spot o{{0, -.21f, 1.3404f}, {1, 0, 0}, {0, 1, 0}, {0, 0, 1}}; dirt(o, 2 * W, 1.1f); } b.tint = {}; }, true, true);
}
// ---- telephones: the blue lamp is two sleeves of blue plastic over and under a black clamp (700, 1640); on Kent's post cameras in domes hang beside it
void lampAt(MeshBuilder& b, vec3 p, int l) {
    const int n = l ? 8 : 18; const size_t v0 = b.v.size(); b.tint = {8, 58, 226}; b.lathe({{0, .185f}, {.030f, .183f}, {.036f, .172f}, {.036f, .045f}}, n, p, M_SIGN); b.lathe({{.036f, -.045f}, {.036f, -.172f}, {.030f, -.183f}, {0, -.185f}}, n, p, M_SIGN); for (size_t k = v0; k < b.v.size(); k++) b.v[k].ex[1] = 255;      // shines after dark
    b.tint = BLACK; b.lathe({{0, .050f}, {.046f, .050f}, {.046f, -.050f}, {0, -.050f}}, n, p, M_PAINT);
}
void dome(MeshBuilder& b, vec3 p, int l) {      // p: where it hangs
    const int n = l ? 8 : 18; b.tint = BLACK; b.lathe({{.020f, 0}, {.020f, -.06f}}, n, p, M_PAINT); b.lathe({{0, -.056f}, {.036f, -.060f}, {.070f, -.080f}, {.084f, -.118f}, {.082f, -.150f}}, n, p, M_PAINT); b.tint = {30, 31, 34}; b.lathe({{.075f, -.150f}, {.072f, -.168f}, {.060f, -.190f}, {.034f, -.208f}, {0, -.214f}}, n, p, M_CARGLASS);
}
void posts(World& w) {
    signProto(w, "call_post", {14, 50, 400}, [](MeshBuilder& b, int l) {      // square post .15 m, 2.9 m high; an arm towards the building holds a flood lamp (tour 1216, kid 2064). Set in a square of mortar with a bead of it round the steel
        if (l < 2) { b.tint = {150, 144, 134}; rbox(b, {-.128f, -.122f, -.06f}, {.121f, .127f, .004f}, .003f, M_CONCRETE, l, 16); b.tint = {120, 115, 107}; for (int k = 0; k < 4; k++) { const vec2 q[4] = {{-1, -1}, {1, -1}, {1, 1}, {-1, 1}}; const vec2 e = q[k], f = q[(k + 1) % 4]; const float i = .0755f, o = .092f; b.quad({e.x * o, e.y * o, .0035f}, {f.x * o, f.y * o, .0035f}, {f.x * i, f.y * i, .020f}, {e.x * i, e.y * i, .020f}, M_CONCRETE); } }
        b.tint = BLACK; rbox(b, {-.022f, .07f, 1.612f}, {.022f, .66f, 1.652f}, .004f, M_PAINT, l); { const float y0 = .60f, y1 = .84f, z0 = 1.47f, z1 = 1.72f, s = .045f; const vec3 q[8] = {{-.10f, y0 + s, z0}, {.10f, y0 + s, z0}, {.10f, y1 - s, z0}, {-.10f, y1 - s, z0}, {-.13f, y0, z1}, {.13f, y0, z1}, {.13f, y1, z1}, {-.13f, y1, z1}}; b.quad(q[0], q[1], q[5], q[4], M_PAINT); b.quad(q[1], q[2], q[6], q[5], M_PAINT); b.quad(q[2], q[3], q[7], q[6], M_PAINT); b.quad(q[3], q[0], q[4], q[7], M_PAINT); b.quad(q[4], q[5], q[6], q[7], M_PAINT); b.tint = {70, 72, 74}; b.quad(q[3], q[2], q[1], q[0], M_CARGLASS); }
        b.tint = BLACK; rbox(b, {-.076f, -.076f, -.1f}, {.076f, .076f, 2.72f}, .010f, M_PAINT, l, 16); rbox(b, {-.095f, -.105f, 2.66f}, {.095f, .105f, 2.90f}, .012f, M_PAINT, l); rbox(b, {-.030f, -.300f, 2.755f}, {.030f, -.09f, 2.815f}, .006f, M_PAINT, l); lampAt(b, {0, -.335f, 2.785f}, l);
        b.tint = BLACK; rbox(b, {-.024f, .09f, 2.77f}, {.024f, .27f, 2.82f}, .006f, M_PAINT, l); dome(b, {0, .235f, 2.77f}, l); dome(b, {0, -.185f, 2.755f}, l); if (l < 2) rbox(b, {-.060f, .27f, 2.765f}, {.060f, .33f, 2.835f}, .012f, M_PAINT, l); Coat c; c.k = K_GRIME; c.t = {92, 84, 74}; c.a = .35f; c.r = .02f; c.w = .3f; if (!l) coat(b, ahead(0, -.0764f, .35f), .15f, .7f, c); b.tint = {}; }, true, true);
    signProto(w, "call_pipe", {14, 50, 400}, [](MeshBuilder& b, int l) {      // the thin white pipe beside Dodge's ramp
        b.tint = {206, 206, 200}; b.cyl({0, 0, -.1f}, {0, 0, 2.62f}, .024f, .024f, l ? 6 : 14, M_PAINT); b.lathe({{0, 2.636f}, {.020f, 2.632f}, {.026f, 2.62f}}, l ? 6 : 14, {0, 0, 0}, M_PAINT); b.tint = BLACK; rbox(b, {-.040f, -.135f, 2.40f}, {.040f, .036f, 2.50f}, .005f, M_PAINT, l); lampAt(b, {0, -.160f, 2.45f}, l); if (l < 2) { b.tint = {168, 170, 168}; rbox(b, {-.075f, -.05f, .52f}, {.075f, .03f, .70f}, .006f, M_PAINT, l); } b.tint = {}; }, true, true);
}
// Service cover before the sundial: a square of cast steel with a fine waffle, 74 cm, in a pale galvanised frame, a notch for the hook on either side (sept 42 to 48)
void cover(World& w) {
    signProto(w, "waffle_cover", {6, 16, 70}, [](MeshBuilder& b, int l) {
        const float H = .372f, F = .016f, I = H - F; b.tint = {176, 178, 176}; for (int k = 0; k < 4; k++) { const float s = k & 1 ? 1.f : -1.f; if (k < 2) b.box({-H, s > 0 ? I : -H, -.02f}, {H, s > 0 ? H : -I, .007f}, M_GRANITE_PALE, 16); else b.box({s > 0 ? I : -H, -I, -.02f}, {s > 0 ? H : -I, I, .007f}, M_GRANITE_PALE, 16); }
        b.tint = {20, 20, 20}; b.quad({-I, -I, .0005f}, {I, -I, .0005f}, {I, I, .0005f}, {-I, I, .0005f}, M_GRANITE_PALE); const float P = I - .006f; b.tint = l ? Tint{58, 60, 60} : Tint{42, 44, 45}; b.box({-P, -P, -.01f}, {P, P, l ? .0045f : .0022f}, M_GRANITE_PALE, 16);
        if (l < 2) { const int n = l ? 16 : 32; const float s = 2 * P / n, h = s * (l ? .28f : .27f); b.tint = {84, 87, 88}; for (int k = 0; k <= n; k++) { const float c = -P + s * k, a = std::max(c - h, -P), e = std::min(c + h, P), z = .0058f; if (l) { b.quad({a, -P, z}, {e, -P, z}, {e, P, z}, {a, P, z}, M_GRANITE_PALE); b.quad({-P, a, z}, {P, a, z}, {P, e, z}, {-P, e, z}, M_GRANITE_PALE); } else { b.box({a, -P, .002f}, {e, P, z}, M_GRANITE_PALE, 16); b.box({-P, a, .002f}, {P, e, z - .0004f}, M_GRANITE_PALE, 16); } } }
        b.tint = {12, 12, 12}; for (float s : {-1.f, 1.f}) { const float y = s * (P - .004f); b.lathe({{.020f, .0064f}, {0, .0065f}}, l ? 8 : 14, {0, y - s * .012f, 0}, M_DARK); } b.tint = {}; }, true, true);
    // round one in the brick before Lerner: pale steel, a cross and rings of raised studs, the bricks broken away round it (sept 190)
    signProto(w, "stud_cover", {5, 14, 60}, [](MeshBuilder& b, int l) {
        const float R = .143f; b.tint = {22, 21, 20}; { std::vector<vec3> q; for (int k = 0; k < 28; k++) { const float a = 2 * PI * k / 28, r = R + .016f + .030f * hashf(k, 71) * hashf(k, 72) + (k % 14 < 3 ? .030f : 0); q.push_back({r * std::cos(a), r * std::sin(a), .0022f}); } b.poly(q, M_GRANITE_PALE); }
        b.tint = {118, 125, 125}; b.lathe({{R, -.004f}, {R, .005f}, {R - .010f, .006f}, {R - .012f, .0035f}, {0, .0035f}}, l ? 16 : 36, {0, 0, 0}, M_GRANITE_PALE); if (l > 1) return;
        b.tint = {56, 60, 61}; for (float a : {.5f, .5f + PI / 2}) { const vec3 d{std::cos(a), std::sin(a), 0}, n{-d.y * .0042f, d.x * .0042f, 0}, o{0, 0, .0040f}; b.quad(o - d * .126f - n, o + d * .126f - n, o + d * .126f + n, o - d * .126f + n, M_GRANITE_PALE); }
        for (int r = 1; r < 5; r++) for (int k = 0; k < 6 * r; k++) { const float a = 2 * PI * (k + .5f) / (6 * r) + .13f * r, q = .026f * r + .007f; const float da = std::fabs(std::sin(2 * (a - .5f))) * q; if (da < .014f) continue; b.tint = {60, 64, 65}; b.lathe({{.0056f, .0038f}, {.0040f, .0062f}, {0, .0064f}}, l ? 5 : 8, {q * std::cos(a), q * std::sin(a), 0}, M_GRANITE_PALE); }
        b.tint = {}; }, true, true);
}
// The drum of the sundial has twenty-four flat sides, one to each relief and rosette (owner's film, 1858); the model is round
void flatSides(World& w) {
    const int id = w.proto("sundial"); if (id < 0) return;
    for (auto& m : w.protos[size_t(id)].lod) for (auto& v : m.v) { const float r = std::hypot(v.p.x, v.p.y); if (r < 1.10f || r > 1.27f || v.p.z < .20f) continue; const float a = std::atan2(v.p.y, v.p.x), s = PI / 12, q = a - PI / 2, d = q - s * std::floor(q / s + .5f), k = smoothstep(1.10f, 1.19f, r), f = 1 + (.9958f / std::cos(d) - 1) * k; v.p.x *= f; v.p.y *= f;
        vec3 n = unpackN(v.n); if (std::fabs(n.z) < .7f) { const float c = std::cos(-d * k), e = std::sin(-d * k); n = {n.x * c - n.y * e, n.x * e + n.y * c, n.z}; v.n = packN(n); } }
}
// The slab under the ring lies flush with the walk, and the walk falls: laid level, its corners towards Low lay under the bricks (film: whole square corners)
void slabWithWalk(World& w) {
    const int id = w.proto("sundial"); if (id < 0) return; const vec2 at{-.45f, -120.72f}; const float z0 = w.groundZ(at.x, -118.3f); float most = 0;
    for (auto& m : w.protos[size_t(id)].lod) for (auto& v : m.v) { if (v.p.z < -.03f || v.p.z > .03f || std::hypot(v.p.x, v.p.y) < 1.50f || v.p.y < -.60f) continue; const float up = w.groundZ(at.x + v.p.x * 1.02f, at.y + v.p.y * 1.02f) - z0; if (up > -.03f && up < .12f) v.p.z += up + .013f, most = std::max(most, up); }
    fprintf(stderr, "sundial: its slab raised by up to %.0f mm to lie flush with the walk\n", most * 1000);
}
void build(World& w) {
    flatSides(w); slabWithWalk(w);
    w.put("stud_cover", {-66.44f, -192.19f, w.groundZ(-66.44f, -192.19f) + .003f}, .3f); w.put("waffle_cover", {-.33f, -123.815f, w.groundZ(-.33f, -123.815f) + .002f}, .012f); w.put("inlay_college", {-.41f, -126.09f, w.groundZ(-.41f, -126.09f) + .004f}, PI);
    // in the soldier course before the stone, every 2.66 m, pairs round the band of brick beside the sundial and next to it (sept 60 to 64, 1880, 1882; the east half was only seen from far and is the mirror image)
    for (float x : {-21.69f, -19.04f, -16.39f, -13.72f, -11.04f, -8.39f, -7.42f, -5.79f, -4.82f, -2.62f}) for (float e : {x, -1.f - x}) w.put("step_light", {e, -119.66f, w.groundZ(e, -119.66f) + .004f}, hash2(int(e * 10), 3) % 7 * .9f);
}
}  // namespace
void fittingModels(World& w) { inlay(w); lights(w); returns(w); posts(w); cover(w); }
static Own reg({}, build, 1);
