// The wooden platform before Fayerweather's south door on the court: a deck level with the sill, four steps to the west and a ramp southward along the wall.
// Black posts, strings and skirts, rails and treads of bare wood gone grey. Measured in feb21 (852, 856 s) and drone2 (462 s); it stands in all four films.
#include "campus.h"
namespace {
const float ZD = 46.735f, X0 = 97.60f, X1 = 99.80f, Y0 = 29.0f, Y1 = 32.20f, XR = 98.20f, XRW = 99.25f, YR = 23.15f, NOSE = 96.62f;      // deck, its west edge and the wall, the ramp's two sides and its foot, the lowest step
const Tint BLACKP{30, 30, 32};
// boards gone silver grey: a tint a little greener than red tells oak() in detail.glsl; the greenest are bleached (oldDeck), the rails dark (feb21 852, 856)
Tint grey(float k) { const int v = 188 + int(26 * hashf(int(k * 97) + 13, 5)); return {uint8_t(v), uint8_t(v * 1.14f + 2), uint8_t(v * 1.10f)}; }
Tint rail(float k) { const float v = 153 + 12 * hashf(int(k * 97) + 13, 5); return {uint8_t(v), uint8_t(v * 1.075f + 1), uint8_t(v * 1.05f)}; }
// a sawn plank from a to b (the middles of its ends), t thick along s and h high
void plank(MeshBuilder& b, vec3 p, vec3 q, vec3 s, float t, float h, Mat m) {
    const vec3 u{0, 0, h / 2}; vec3 w = normalize(s) * (t / 2); if (cross(q - p, w).z > 0) w = w * -1.f; const vec3 A[4] = {p - w - u, p + w - u, p + w + u, p - w + u}, B[4] = {q - w - u, q + w - u, q + w + u, q - w + u};
    for (int k = 0; k < 4; k++) { const int n = (k + 1) & 3; b.quad(A[k], B[k], B[n], A[n], m); } b.quad(A[0], A[1], A[2], A[3], m); b.quad(B[3], B[2], B[1], B[0], m);
}
void build(World& w) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); const Mat W = M_WOOD, P = M_PAINT; auto G = [&](float x, float y) { return w.groundZ(x, y); };
    // posts of 9 cm with cut heads; none is quite plumb
    auto post = [&](float x, float y, float z0, float top) { const float a = .046f, c = .018f, dx = .007f * (hashf(int(x * 91), int(y * 77)) - .5f), dy = .007f * (hashf(int(y * 63), int(x * 31)) - .5f); b.tint = BLACKP; const vec3 o{x, y, 0}, l{dx, dy, 0}; auto ring = [&](float r, float z) { const vec3 m = o + l * ((z - z0) / 1.f); return std::array<vec3, 4>{m + vec3{-r, -r, z}, m + vec3{r, -r, z}, m + vec3{r, r, z}, m + vec3{-r, r, z}}; };
        const auto A = ring(a, z0), B = ring(a, top - c), C = ring(a - c, top); for (int k = 0; k < 4; k++) { const int n = (k + 1) & 3; b.quad(A[k], A[n], B[n], B[k], P); b.quad(B[k], B[n], C[n], C[k], P); } b.quad(C[0], C[1], C[2], C[3], P); };
    // two rails on the outer face of the posts, with the heads of the bolts; e: which side of the posts
    auto rails = [&](vec3 p, vec3 q, vec3 s, float seed) { b.tint = rail(seed); plank(b, p + vec3{0, 0, -.07f}, q + vec3{0, 0, -.07f}, s, .038f, .135f, W); b.tint = rail(seed + 3.7f); plank(b, p + vec3{0, 0, -.335f}, q + vec3{0, 0, -.335f}, s, .038f, .088f, W); };
    auto bolts = [&](vec3 p, vec3 n) { b.tint = {92, 88, 84}; for (float z : {-.035f, -.105f, -.335f}) b.cyl(p + vec3{0, 0, z}, p + vec3{0, 0, z} + n * .007f, .0085f, .007f, 6, M_IRON); };
    const float RT = .905f;      // the upper edge of the upper rail over the deck
    // boards of the deck, north to south, hollow and worn; the last ones run in between the jambs
    { int k = 0; for (float x = X0 - .02f; x < X1 - .02f; x += .1395f, k++) { const float x1 = std::min(x + .1335f, X1), d = .003f * hashf(k, 3), e = .004f * hashf(k, 7), y0 = x > XR && x < XRW ? Y0 + .012f : Y0 - .015f, y1 = Y1 + .015f + .006f * hashf(k, 11), ym = y0 + (y1 - y0) * (.3f + .4f * hashf(k, 5)); b.tint = grey(k + 21.f); for (int h = 0; h < 2; h++) { const float a = h ? ym + .0025f : y0, c = h ? y1 : ym - .0025f; b.tint = grey(k * 2 + h + 21.f); b.box({x, a, ZD - .038f}, {x1, c, ZD - d - (h ? e : 0)}, W, 16); } }
      b.tint = BLACKP; b.box({X0 + .01f, Y0 + .02f, ZD - .30f}, {X1, Y1 - .02f, ZD - .042f}, P, 32); /* dark under the gaps */ for (int j = 0; j < 4; j++) { b.tint = grey(60.f + j); b.box({X1 + .003f, 29.31f + j * .49f, ZD - .038f}, {100.50f, 29.31f + j * .49f + .484f, ZD - .002f * hashf(j, 2)}, W, 16); } b.tint = BLACKP; b.box({X1, 29.30f, ZD - .20f}, {100.45f, 31.28f, ZD - .042f}, P, 16 | 32); }
    // the skirt: a wide black board under the edge, open below it down to the bricks
    b.tint = BLACKP; b.box({X0 - .02f, Y1 - .02f, ZD - .30f}, {X1, Y1 + .018f, ZD - .04f}, P); b.box({X0 - .02f, Y0 - .018f, ZD - .30f}, {XR, Y0 + .02f, ZD - .04f}, P); b.box({X0 - .02f, Y0, ZD - .175f}, {X0 + .018f, Y1, ZD - .04f}, P);
    for (float x : {98.15f, 98.95f, 99.6f}) for (float y : {29.6f, 30.7f, 31.7f}) b.box({x - .045f, y - .045f, G(x, y)}, {x + .045f, y + .045f, ZD - .29f}, P, 32);
    // north side: three posts, the rail outside them, and on to the foot of the steps
    const float NY = Y1 - .03f, xs = 96.92f; auto foot = [&](float x) { return clampf((X0 - x) / (X0 - NOSE), 0, 1.35f) * (ZD - G(NOSE, 30.6f)) * .93f; };
    for (float x : {X0 + .02f, 98.56f, 99.56f}) post(x, NY, x < 98 ? G(x, NY) : ZD - .30f, ZD + RT + .012f); rails({X0 - .03f, NY + .066f, ZD + RT}, {99.62f, NY + .066f, ZD + RT}, {0, 1, 0}, 1); for (float x : {X0 + .02f, 98.56f, 99.56f}) bolts({x, NY + .085f, ZD + RT}, {0, 1, 0});
    for (int e = 0; e < 2; e++) { const float y = e ? Y0 + .03f : NY, o = e ? -1.f : 1.f, xe = 96.36f; const vec3 q{0, o, 0}; if (e) post(X0 + .02f, y, G(X0, y), ZD + RT + .012f); post(xs, y, G(xs, y), ZD + RT - foot(xs) + .012f);
        const vec3 a{X0 + .02f, y + o * .066f, ZD + RT}, c{xe, y + o * .066f, ZD + RT - foot(xe)}; rails(a, c, q, 5 + e); b.tint = rail(9.f + e); b.box({xe, y + o * .066f - .019f, c.z - .335f}, {xe + .088f, y + o * .066f + .019f, c.z - .13f}, W); bolts({xs, y + o * .085f, ZD + RT - foot(xs)}, q);
        // the string, a black board that follows the steps
        const float g = G(NOSE, y); b.tint = BLACKP; const float ys = y + o * .02f; std::vector<vec3> f{{X0 + .02f, ys, ZD - .30f}, {NOSE + .35f, ys, g + .002f}, {NOSE - .06f, ys, g + .002f}, {NOSE - .06f, ys, g + .10f}, {X0 - .10f, ys, ZD - .02f}, {X0 + .02f, ys, ZD - .02f}}; for (int k = 0; k < 2; k++) { std::vector<vec3> t = f; for (auto& p : t) p.y += (k ? .019f : -.019f); if (!k) std::reverse(t.begin(), t.end()); b.poly(t, P); }
        for (size_t k = 0; k < f.size(); k++) { vec3 p = f[k], r = f[(k + 1) % f.size()]; const vec3 h{0, .019f, 0}; b.quad(p - h, r - h, r + h, p + h, P); } }
    // three treads of two boards each on black risers
    { const int n = 4; const float g = G(NOSE, 30.6f), rise = (ZD - g) / n, run = (X0 - NOSE) / 3.0f; for (int k = 0; k < n; k++) { const float x = X0 - k * run, z = ZD - k * rise; b.tint = BLACKP; b.box({x + .015f, Y0 + .05f, z - rise - (k == n - 1 ? .02f : 0)}, {x + .035f, Y1 - .05f, z - .038f}, P); if (k == n - 1) break; for (int j = 0; j < 2; j++) { b.tint = grey(80.f + k * 2 + j); const float a = x - run - .012f + j * (run / 2 + .004f), s = .003f * hashf(k, j); b.box({a, Y0 + .05f, z - rise - .036f}, {a + run / 2 - .002f, Y1 - .05f, z - rise - s}, W); } } }
    // the ramp: boards across, a low kerb on either side, rails that stay level for a step and then go down with it
    { const float gz = G(98.7f, YR), len = Y0 - YR; auto z = [&](float y) { return mixf(gz + .012f, ZD, clampf((y - YR) / len, 0, 1)); }; int k = 0; for (float y = Y0; y > YR + .03f; y -= .1405f, k++) { const float y0 = std::max(y - .1345f, YR); b.tint = grey(110.f + k); const float s = .002f * hashf(k, 9); plank(b, {XR + .02f, (y + y0) / 2, z((y + y0) / 2) - .018f - s}, {XRW - .02f, (y + y0) / 2, z((y + y0) / 2) - .018f - s}, {0, 1, (z(y) - z(y0)) / (y - y0)}, y - y0, .036f, W); }
      b.tint = BLACKP; b.quad({XR, YR, gz - .02f}, {XRW, YR, gz - .02f}, {XRW, Y0, ZD - .05f}, {XR, Y0, ZD - .05f}, P);
      for (int e = 0; e < 2; e++) { const float x = e ? XRW - .03f : XR + .03f, o = e ? 1.f : -1.f; b.tint = BLACKP; plank(b, {x + o * .01f, Y0, ZD + .06f}, {x + o * .01f, YR + .25f, z(YR + .25f) + .06f}, {1, 0, 0}, .038f, .09f, P); { const float xo = x + o * .045f; const vec3 h{.019f, 0, 0}; const vec3 q0{xo, Y0, ZD - .30f}, q1{xo, YR + 2.4f, G(xo, YR + 2.4f) + .004f}, q2{xo, YR, G(xo, YR) + .004f}, q3{xo, Y0, ZD}; b.quad(q0 - h, q1 - h, q2 - h, q3 - h, P); b.quad(q0 + h, q3 + h, q2 + h, q1 + h, P); b.quad(q0 - h, q1 - h, q1 + h, q0 + h, P); }
          std::vector<float> ys{Y0 + .02f, 27.96f, 27.04f, 26.12f, 25.2f, 24.28f}; for (size_t j = 0; j < ys.size(); j++) { const float y = ys[j]; post(x, y, j % 2 ? z(y) - .10f : G(x, y), z(y) + RT + .012f); bolts({x + o * -.085f, y, z(y) + RT}, {-o, 0, 0}); } const float ye = YR + .28f; rails({x - o * .066f, Y0 + .02f, ZD + RT}, {x - o * .066f, ye, z(ye) + RT}, {1, 0, 0}, 14 + e); b.tint = grey(19.f + e); b.box({x - .019f - o * .066f, ye, z(ye) + RT - .335f}, {x + .019f - o * .066f, ye + .088f, z(ye) + RT - .12f}, W); }
      // the short level rail from the ramp to the wall, with its own post at the jamb
      post(99.70f, Y0 + .02f, ZD - .30f, ZD + RT + .012f); rails({XRW - .06f, Y0 + .085f, ZD + RT}, {99.76f, Y0 + .085f, ZD + RT}, {0, 1, 0}, 23); b.tint = BLACKP; b.box({XRW - .02f, Y0 - .018f, ZD - .30f}, {X1, Y0 + .02f, ZD - .04f}, P);
      // the push plate for the door on it (feb21 856): a steel box with a blue plate
      b.tint = {70, 72, 76}; b.box({99.56f, Y0 + .104f, ZD + .775f}, {99.70f, Y0 + .150f, ZD + .915f}, P); b.tint = {36, 92, 176}; b.box({99.575f, Y0 + .150f, ZD + .79f}, {99.685f, Y0 + .153f, ZD + .90f}, P, 4); }
    // a chest for salt, dark brown, against the north rail
    { const float x0 = 98.86f, x1 = 99.44f, y0 = 31.42f, y1 = 31.98f; b.tint = {58, 52, 48}; b.box({x0, y0, ZD}, {x1, y1, ZD + .60f}, P, 16); b.tint = {66, 60, 55}; b.box({x0 - .018f, y0 - .018f, ZD + .60f}, {x1 + .018f, y1 + .018f, ZD + .645f}, P); b.tint = {46, 41, 38}; for (int k = 1; k < 6; k++) { const float t = k / 6.f, x = mixf(x0, x1, t), y = mixf(y0, y1, t); b.box({x - .004f, y0 - .003f, ZD + .04f}, {x + .004f, y0, ZD + .57f}, P, 8); b.box({x0 - .003f, y - .004f, ZD + .04f}, {x0, y + .004f, ZD + .57f}, P, 2); } }
    b.tint = {}; b.frame({0, 0, 0});
}
}  // namespace
static Own reg({}, build, 2, "b_fayer_deck.cpp");
