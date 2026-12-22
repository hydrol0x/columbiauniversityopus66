// Broadway gate at 116th Street. Every size here was measured from the opening shots of the walking tour (four frames
// solved together against the surveyed kerbs and the corners of Dodge and Pulitzer Halls) and checked against street photographs.
#include "roads.h"
static const Tint IRONT{255, 255, 255}, STONE{232, 219, 208};
static void ring(MeshBuilder& m, vec3 c, vec3 u, vec3 v, float r, float t) { std::vector<vec3> p; for (int i = 0; i <= 12; i++) { float a = 2 * PI * i / 12; p.push_back(c + u * (r * std::cos(a)) + v * (r * std::sin(a))); } m.tube(p, t, 4, M_IRON); }
// tall fence: square pickets with spear tips on a stone kerb, two rails near the top, short pickets between the tall ones
static void tallFence(World& w, vec2 a, vec2 b, float zk, float zr, float zt) {
    auto& m = w.st; float L = length(b - a); m.frame({a.x, a.y, 0}, std::atan2(b.y - a.y, b.x - a.x)); m.tint = {214, 206, 198}; m.box({0, -.21f, zk - .9f}, {L, .21f, zk}, M_GRANITE, 16); m.tint = IRONT;
    m.box({0, -.03f, zk + .07f}, {L, .03f, zk + .12f}, M_IRON); m.box({0, -.032f, zr - .03f}, {L, .032f, zr + .025f}, M_IRON); m.box({0, -.032f, zr - .30f}, {L, .032f, zr - .26f}, M_IRON);
    int n = int(L / .135f + .5f); for (int k = 0; k <= n; k++) { float x = clampf(L * k / n, .02f, L - .02f); const float q = .013f; m.box({x - q, -q, zk + .02f}, {x + q, q, zt - .16f}, M_IRON, 16); m.lathe({{.030f, -.20f}, {.034f, -.17f}, {.016f, -.15f}, {.030f, -.11f}, {0, 0}}, 5, {x, 0, zt}, M_IRON);
        if (k < n) { float xm = x + L / n / 2; ring(m, {xm, 0, zr - .14f}, {1, 0, 0}, {0, 0, 1}, .048f, .008f); } }
    w.st.frame({0, 0, 0}); w.st.tint = {}; vec3 A{a.x, a.y, zk}, B{b.x, b.y, zk}, U{0, 0, zt - zk}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q);
}
// open lattice pier carrying a lantern
static void lampPier(World& w, vec2 c, float z) {
    auto& m = w.st; m.frame({c.x, c.y, z}); m.tint = {214, 206, 198}; m.box({-.50f, -.50f, -.5f}, {.50f, .50f, .30f}, M_GRANITE, 16); m.tint = IRONT; const float r = .42f, H = 4.22f;
    m.box({-.45f, -.45f, .30f}, {.45f, .45f, .44f}, M_IRON); for (float x : {-r + .035f, r - .035f}) for (float y : {-r + .035f, r - .035f}) m.box({x - .035f, y - .035f, .44f}, {x + .035f, y + .035f, H - .1f}, M_IRON);
    for (float zb : {.95f, 1.08f, 2.05f, 2.98f, 3.10f, 3.92f}) m.box({-r, -r, zb}, {r, r, zb + .035f}, M_IRON);
    for (int f = 0; f < 4; f++) { float a = f * PI / 2; vec3 u{std::cos(a), std::sin(a), 0}, o{u.y, -u.x, 0}; o = o * (r - .035f); vec3 Z{0, 0, 1};
        for (float x : {-.13f, .13f}) m.tube({o + u * x + Z * .44f, o + u * x + Z * 3.92f}, .011f, 4, M_IRON);
        for (int k = 0; k < 5; k++) { float zc = 1.30f + k * .40f + (k > 1 ? .08f : 0) + (k > 3 ? .04f : 0); ring(m, o + Z * zc, u, Z, .125f, .012f); ring(m, o + Z * zc, u, Z, .06f, .009f); for (float s : {-1.f, 1.f}) { std::vector<vec3> p; for (int i = 0; i <= 10; i++) { float t = i / 10.f, q = t * 4.4f; p.push_back(o + u * (s * (.255f + .075f * std::cos(q))) + Z * (zc - .17f + .34f * t)); } m.tube(p, .010f, 4, M_IRON); } }
        ring(m, o + Z * .70f, u, Z, .20f, .012f); ring(m, o + Z * 3.52f, u, Z, .27f, .014f); ring(m, o + Z * 3.52f, u, Z, .15f, .011f); m.tube({o + u * -.34f + Z * .48f, o + u * .34f + Z * .93f}, .011f, 4, M_IRON); m.tube({o + u * .34f + Z * .48f, o + u * -.34f + Z * .93f}, .011f, 4, M_IRON); }
    m.box({-.46f, -.46f, H - .13f}, {.46f, .46f, H - .04f}, M_IRON); m.box({-.52f, -.52f, H - .04f}, {.52f, .52f, H + .04f}, M_IRON); m.box({-.40f, -.40f, H + .04f}, {.40f, .40f, H + .10f}, M_IRON);
    m.lathe({{.30f, .10f}, {.22f, .16f}, {.11f, .22f}, {.09f, .32f}, {.15f, .38f}, {.12f, .43f}, {.20f, .50f}, {.21f, .53f}}, 12, {0, 0, H}, M_IRON);
    for (int k = 0; k < 4; k++) { float a = PI / 4 + k * PI / 2; vec3 d{std::cos(a), std::sin(a), 0}; m.tube({vec3{0, 0, H + .10f} + d * .50f, vec3{0, 0, H + .22f} + d * .44f, vec3{0, 0, H + .34f} + d * .26f, vec3{0, 0, H + .30f} + d * .14f}, .022f, 5, M_IRON); }
    const float g = H + .53f; m.lathe({{.185f, 0}, {.265f, .36f}}, 8, {0, 0, g}, M_LAMPGLOW, PI / 8, 2 * PI + PI / 8, false); for (int k = 0; k < 8; k++) { float a = PI / 8 + k * PI / 4; vec3 d{std::cos(a), std::sin(a), 0}; m.tube({d * .19f + vec3{0, 0, g}, d * .272f + vec3{0, 0, g + .36f}}, .011f, 4, M_IRON); }
    m.lathe({{.30f, .36f}, {.32f, .39f}, {.30f, .42f}, {.22f, .50f}, {.10f, .57f}, {.05f, .60f}, {.07f, .66f}, {.03f, .72f}, {0, .80f}}, 12, {0, 0, g}, M_IRON); for (int k = 0; k < 8; k++) { float a = k * PI / 4; vec3 d{std::cos(a), std::sin(a), 0}; m.tube({d * .29f + vec3{0, 0, g + .40f}, d * .34f + vec3{0, 0, g + .50f}, d * .27f + vec3{0, 0, g + .58f}}, .012f, 4, M_IRON); }
    m.frame({0, 0, 0}); m.tint = {}; w.lights.push_back({{c.x, c.y, z + g + .18f}, 13, {1.f, .80f, .52f}, 1900});
}
// one leaf of the carriage gate, 2.95 m long, folded back into the walk; its head swings down in two linked scallops
static void leaf(World& w, vec3 hinge, float yaw) {
    auto& m = w.st; m.frame(hinge, yaw); m.tint = IRONT; const float L = 2.95f, H = 3.80f; auto top = [&](float x) { float t = x / L; return H - .42f * std::sin(PI * clampf(t, 0, 1)) + .10f * std::cos(4 * PI * t); };
    m.box({0, -.035f, .10f}, {.08f, .035f, H + .35f}, M_IRON); m.box({L - .08f, -.035f, .10f}, {L, .035f, H + .30f}, M_IRON); for (float z : {.10f, .52f, 1.15f, 1.32f}) m.box({0, -.03f, z}, {L, .03f, z + .05f}, M_IRON);
    std::vector<vec3> a, b, c; for (int i = 0; i <= 24; i++) { float x = L * i / 24; a.push_back({x, 0, top(x)}); b.push_back({x, 0, top(x) - .20f}); c.push_back({x, 0, top(x) - .40f}); } m.tube(a, .022f, 5, M_IRON); m.tube(b, .016f, 4, M_IRON); m.tube(c, .020f, 4, M_IRON);
    int n = 22; for (int k = 1; k < n; k++) { float x = L * k / n; m.box({x - .011f, -.011f, .12f}, {x + .011f, .011f, top(x) - .38f}, M_IRON, 48); if (k & 1) { m.tube({{x, 0, top(x) - .4f}, {x, 0, top(x) + .10f}}, .010f, 4, M_IRON); m.lathe({{.026f, -.05f}, {.014f, -.02f}, {.026f, .02f}, {0, .12f}}, 5, {x, 0, top(x) + .10f}, M_IRON); } ring(m, {x, 0, top(x) - .10f}, {1, 0, 0}, {0, 0, 1}, .06f, .009f); ring(m, {x, 0, 1.235f}, {1, 0, 0}, {0, 0, 1}, .045f, .008f); }
    for (int k = 0; k < 4; k++) { float x0 = .08f + k * (L - .16f) / 4, x1 = x0 + (L - .16f) / 4, xc = (x0 + x1) / 2; for (float s : {-.012f, .012f}) { m.tube({{x0, s, .56f}, {x1, s, 1.15f}}, .010f, 4, M_IRON); m.tube({{x1, s, .56f}, {x0, s, 1.15f}}, .010f, 4, M_IRON); } ring(m, {xc, 0, .85f}, {1, 0, 0}, {0, 0, 1}, .17f, .012f); ring(m, {xc, 0, .33f}, {1, 0, 0}, {0, 0, 1}, .14f, .010f); }
    m.box({0, -.006f, .15f}, {L, .006f, .52f}, M_IRON); m.frame({0, 0, 0}); m.tint = {}; float cs = std::cos(yaw), sn = std::sin(yaw); vec3 A = hinge, B = hinge + vec3{L * cs, L * sn, 0}, U{0, 0, H}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q);
}
// granite pylon with a triglyph frieze and carved urn; the figure stands before it on its own pedestal, looking out to Broadway
static void statuePylon(World& w, vec2 c, float z, const char* fig) {
    auto& m = w.st; m.frame({c.x, c.y, z}); m.tint = STONE; const float r = .80f; auto slab = [&](float o, float z0, float z1) { m.box({-r - o, -r - o, z0}, {r + o, r + o, z1}, M_GRANITE); };
    slab(.22f, -.6f, .62f); slab(.16f, .62f, .72f); slab(.10f, .72f, 1.90f); slab(.14f, 1.90f, 2.02f); m.box({-r, -r, 2.02f}, {r, r, 5.10f}, M_GRANITE); for (float h : {2.02f, 2.80f, 3.58f, 4.36f}) m.box({-r - .004f, -r - .004f, h - .006f}, {r + .004f, r + .004f, h + .006f}, M_CONCRETE);
    slab(.05f, 5.10f, 5.20f); slab(.02f, 5.20f, 5.62f); for (int f = 0; f < 4; f++) { m.frame({c.x, c.y, z}, f * PI / 2); for (int k = -2; k <= 2; k++) { for (int j = -1; j <= 1; j++) m.box({k * .34f + j * .062f - .022f, -r - .055f, 5.24f}, {k * .34f + j * .062f + .022f, -r - .02f, 5.58f}, M_GRANITE); for (int j = -2; j <= 2; j++) m.sphere({k * .34f + j * .042f, -r - .035f, 5.185f}, {.014f, .014f, .02f}, 6, M_GRANITE); } for (int k = -9; k <= 9; k++) m.box({k * .095f - .028f, -r - .15f, 5.70f}, {k * .095f + .028f, -r - .04f, 5.78f}, M_GRANITE); }
    m.frame({c.x, c.y, z}); slab(.06f, 5.62f, 5.70f); slab(.04f, 5.70f, 5.78f); slab(.24f, 5.78f, 5.84f); slab(.30f, 5.84f, 5.99f); slab(.34f, 5.99f, 6.05f); slab(.10f, 6.05f, 6.16f); m.box({-.42f, -.42f, 6.16f}, {.42f, .42f, 6.28f}, M_GRANITE);
    if (w.proto("urn_garland") >= 0) w.put("urn_garland", {c.x, c.y, z + 6.28f}, 0, 0, 0, {236, 226, 214}, .70f);
    float px = c.x - r - .62f; m.frame({px, c.y, z}); m.box({-.72f, -.74f, -.6f}, {.62f, .74f, .62f}, M_GRANITE); m.box({-.66f, -.68f, .62f}, {.62f, .68f, .72f}, M_GRANITE); m.box({-.56f, -.55f, .72f}, {.62f, .55f, 1.92f}, M_GRANITE); m.box({-.62f, -.61f, 1.92f}, {.62f, .61f, 2.06f}, M_GRANITE);
    if (w.proto(fig) >= 0) w.put(fig, {px, c.y, z + 2.06f}, -PI / 2, 0, 0, {255, 250, 244}, 1.12f); m.frame({0, 0, 0}); m.tint = {};
}
// black steel guard booth: glazed on all sides above a panelled dado, deep sloping hood, a strip lamp inside
static void booth(World& w, vec3 at) {
    auto& m = w.st; m.frame(at); const Tint K{26, 27, 30}; m.tint = {225, 222, 216}; m.box({-.95f, -1.0f, -.4f}, {.95f, 1.0f, .06f}, M_GRANITE, 16); m.tint = K; const float a = .80f, b = .86f; m.box({-a, -b, .06f}, {a, b, .20f}, M_SASH); m.box({-a + .03f, -b + .03f, .20f}, {a - .03f, b - .03f, 1.22f}, M_SASH); m.box({-a, -b, 1.18f}, {a, b, 1.26f}, M_SASH);
    for (float s : {-1.f, 1.f}) { for (int k = 0; k < 2; k++) { float y0 = -b + .10f + k * (b - .06f), y1 = y0 + b - .14f; m.box({s * (a - .02f) - .012f, y0, .28f}, {s * (a - .02f) + .012f, y1, 1.10f}, M_SASH); } }
    for (float x : {-a + .05f, a - .05f}) for (float y : {-b + .05f, b - .05f}) m.box({x - .05f, y - .05f, 1.26f}, {x + .05f, y + .05f, 2.62f}, M_SASH); m.box({-a, -b, 2.36f}, {a, b, 2.62f}, M_SASH, 16 | 32);
    m.tint = {}; for (float s : {-1.f, 1.f}) { float x = s * (a - .05f); m.quad({x, -s * -b, 1.26f}, {x, s * -b, 1.26f}, {x, s * -b, 2.36f}, {x, -s * -b, 2.36f}, M_GLASS); float y = s * (b - .05f); m.quad({s * a, y, 1.26f}, {-s * a, y, 1.26f}, {-s * a, y, 2.36f}, {s * a, y, 2.36f}, M_GLASS); }
    m.tint = {190, 192, 196}; m.box({-a - .01f, -b + .08f, 1.24f}, {-a + .06f, b - .08f, 1.30f}, M_SASH); m.box({-a, -b + .08f, 1.72f}, {-a + .04f, b - .08f, 1.76f}, M_SASH); m.box({-a, -.02f, 1.26f}, {-a + .04f, .02f, 1.76f}, M_SASH); m.tint = {}; m.box({-.12f, -.42f, 2.27f}, {.12f, .42f, 2.33f}, M_LAMPGLOW);
    m.tint = K; const float e = 1.12f, f = 1.20f; m.box({-e, -f, 2.60f}, {e, f, 2.90f}, M_SASH); auto V = [](float x, float y, float z) { return vec3{x, y, z}; }; const float t = .10f, zt = 3.42f; m.quad(V(-e, -f, 2.9f), V(e, -f, 2.9f), V(t, -t, zt), V(-t, -t, zt), M_SASH); m.quad(V(e, f, 2.9f), V(-e, f, 2.9f), V(-t, t, zt), V(t, t, zt), M_SASH); m.quad(V(e, -f, 2.9f), V(e, f, 2.9f), V(t, t, zt), V(t, -t, zt), M_SASH); m.quad(V(-e, f, 2.9f), V(-e, -f, 2.9f), V(-t, -t, zt), V(-t, t, zt), M_SASH); m.quad(V(-t, -t, zt), V(t, -t, zt), V(t, t, zt), V(-t, t, zt), M_SASH);
    m.frame({0, 0, 0}); m.tint = {}; w.lights.push_back({at + vec3{0, 0, 2.2f}, 5, {1.f, .93f, .80f}, 500});
}
// black planter boxes set in front of the fence, clipped yew above a skirt of trailing ivy
static void planters(World& w, vec2 a, vec2 b, int n, float hedgeTop, bool balls) {
    auto& m = w.st; vec2 d = normalize(b - a); float L = length(b - a), W = L / n, yaw = std::atan2(d.y, d.x); int card = w.proto("hedge_side"); if (card < 0) card = w.proto("hedge_card"); Rng g(uint64_t(a.y * -131)); for (int k = 0; k < n; k++) {
        vec2 c = a + d * (W * (k + .5f)); float z = w.groundZ(c.x, c.y), hx = W / 2 - .03f, hy = .42f; m.frame({c.x, c.y, z}, yaw); m.tint = {30, 31, 33}; m.box({-hx, -hy, .07f}, {hx, hy, .88f}, M_SASH, 16); m.box({-hx - .025f, -hy - .025f, .82f}, {hx + .025f, hy + .025f, .90f}, M_SASH); for (float x : {-hx + .1f, hx - .1f}) m.box({x - .08f, -hy, 0}, {x + .08f, hy, .07f}, M_SASH, 16);
        m.tint = {70, 78, 58}; const float r = balls ? .46f : 0; if (balls) m.sphere({0, 0, .88f + r + .28f}, {r * .92f, r * .92f, (hedgeTop - .9f) * .47f}, 16, M_IVY); else m.box({-W / 2 + .02f, -hy - .04f, 1.08f}, {W / 2 - .02f, hy + .04f, hedgeTop - .06f}, M_IVY, 0);
        m.frame({0, 0, 0}); m.tint = {}; if (card < 0) continue; float hz = hedgeTop - 1.0f; int N = balls ? 170 : int(W * 190);
        for (int i = 0; i < N; i++) { vec3 o; float yw; if (balls) { float u = g.f() * 2 * PI, t = g.range(-.85f, 1.f), q = std::sqrt(std::max(0.f, 1 - t * t)); o = {.46f * q * std::cos(u), .46f * q * std::sin(u), .88f + .74f + t * (hedgeTop - .9f) * .5f}; yw = u + PI / 2; }
            else { float x = g.range(-W / 2, W / 2), u = g.f() * (2 * hz + 1.0f); if (u < hz) { o = {x, -hy - .05f, 1.0f + u}; yw = 0; } else if (u < hz + 1) { o = {x, (u - hz - .5f) * (2 * hy + .08f), hedgeTop - .03f}; yw = g.f() * 6.28f; } else { o = {x, hy + .05f, 1.0f + u - hz - 1}; yw = PI; } }
            float s = std::sin(yaw), cc = std::cos(yaw); uint8_t v = uint8_t(150 + g.i(80)); w.put(card, {c.x + o.x * cc - o.y * s, c.y + o.x * s + o.y * cc, z + o.z}, yaw + yw + g.gauss() * .4f, 0, 0, {uint8_t(v * .86f), v, uint8_t(v * .62f)}, g.range(.55f, .95f), g.f()); }
        for (int i = 0; i < int(W * 26); i++) { float x = g.range(-hx, hx), zz = .30f + .62f * std::sqrt(g.f()), s = std::sin(yaw), cc = std::cos(yaw), y = -hy - .04f; uint8_t v = uint8_t(150 + g.i(100)); w.put(card, {c.x + x * cc - y * s, c.y + x * s + y * cc, z + zz}, yaw + g.gauss() * .35f, 0, 0, {uint8_t(v * .95f), v, uint8_t(v * .86f)}, g.range(.25f, .5f), g.f()); } }
}
void broadwayGate(World& w) {
    const float C = -104.75f, X = -117.0f; auto Z = [&](float x, float y) { return w.groundZ(x, y); }; const float z = Z(X, C);
    for (float s : {-1.f, 1.f}) { auto Y = [&](float u) { return C + s * u; };
        lampPier(w, {X, Y(3.50f)}, z); leaf(w, {X + .42f, Y(3.10f), z}, s * .05f);
        statuePylon(w, {X - .5f, Y(7.90f)}, z, s > 0 ? "keck_science" : "keck_letters"); tallFence(w, {X, Y(3.92f)}, {X, Y(7.05f)}, z + .52f, z + 3.42f, z + 3.98f);
        // side entrance between the pylon and the hall: fence, two square iron posts with finials, a pair of low gates standing shut
        const float xs = X + .45f; tallFence(w, {xs, Y(8.70f)}, {xs, Y(10.9f)}, z + .30f, z + 3.42f, z + 3.95f); tallFence(w, {xs, Y(14.7f)}, {xs, Y(16.1f)}, z + .30f, z + 3.42f, z + 3.95f);
        auto& m = w.st; for (float u : {11.1f, 14.5f}) { m.frame({xs, Y(u), z}); m.tint = IRONT; m.box({-.15f, -.15f, -.2f}, {.15f, .15f, 3.80f}, M_IRON, 16); m.box({-.20f, -.20f, .0f}, {.20f, .20f, .30f}, M_IRON); m.box({-.21f, -.21f, 3.42f}, {.21f, .21f, 3.52f}, M_IRON); m.box({-.23f, -.23f, 3.80f}, {.23f, .23f, 3.88f}, M_IRON); m.lathe({{.16f, 0}, {.09f, .06f}, {.07f, .12f}, {.13f, .22f}, {.12f, .30f}, {.05f, .38f}, {.03f, .42f}, {0, .52f}}, 12, {0, 0, 3.88f}, M_IRON); }
        m.frame({0, 0, 0}); m.tint = {}; for (int k = 0; k < 2; k++) { float u0 = k ? 14.33f : 11.27f, dir = k ? -1.f : 1.f, L = 1.50f; m.frame({xs, Y(u0), z}, s * dir > 0 ? PI / 2 : -PI / 2); m.tint = IRONT; for (float h : {.12f, 1.05f, 2.95f, 3.20f}) m.box({0, -.022f, h}, {L, .022f, h + .045f}, M_IRON); int n = 11; for (int i = 0; i <= n; i++) { float x = clampf(L * i / n, .02f, L - .02f); m.box({x - .011f, -.011f, .10f}, {x + .011f, .011f, 3.42f}, M_IRON, 16); m.lathe({{.024f, 0}, {.012f, .04f}, {0, .15f}}, 5, {x, 0, 3.42f}, M_IRON); } }
        m.frame({0, 0, 0}); m.tint = {}; vec3 A{xs, Y(11.1f), z}, B{xs, Y(14.5f), z}, U{0, 0, 3.4f}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q);
    }
    booth(w, {X - 1.35f, C + 4.95f, z}); 
    planters(w, {X - 1.05f, C - 4.2f}, {X - 1.05f, C - 7.0f}, 3, 2.42f, false); planters(w, {X - .7f, C + 9.2f}, {X - .7f, C + 10.4f}, 1, 2.1f, true); planters(w, {X - .7f, C + 15.0f}, {X - .7f, C + 16.1f}, 1, 2.1f, true);
}
// raised stone kerb, 13 cm high and 26 cm wide, round the planted beds and lawns of College Walk
void walkKerbs(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); m.tint = {222, 206, 188}; const float t = .26f, h = .13f;
    auto run = [&](vec2 a, vec2 b) { vec2 d = normalize(b - a), s{-d.y, d.x}; float L = length(b - a); int n = std::max(1, int(L / 1.8f + .5f)); for (int k = 0; k < n; k++) { vec2 p = a + d * (L * k / n + .004f), q = a + d * (L * (k + 1) / n - .004f); float zp = w.groundZ(p.x, p.y), zq = w.groundZ(q.x, q.y); auto V = [&](vec2 o, float f, float z) { return vec3{o.x + s.x * f, o.y + s.y * f, z}; }; const float c = .015f;
        m.quad(V(p, 0, zp - .2f), V(q, 0, zq - .2f), V(q, 0, zq + h - c), V(p, 0, zp + h - c), M_LIMESTONE); m.quad(V(p, 0, zp + h - c), V(q, 0, zq + h - c), V(q, c, zq + h), V(p, c, zp + h), M_LIMESTONE); m.quad(V(p, c, zp + h), V(q, c, zq + h), V(q, t, zq + h), V(p, t, zp + h), M_LIMESTONE); m.quad(V(q, t, zq - .2f), V(p, t, zp - .2f), V(p, t, zp + h), V(q, t, zq + h), M_LIMESTONE); } };
    const float R[8][4] = {{-116, -101.5f, -49, -94.5f}, {47.4f, -101.5f, 113, -94.5f}, {-116, -115, -49, -108}, {47.4f, -115, 113, -108}, {-42.3f, -101.5f, -5.3f, -94.5f}, {4.3f, -101.5f, 41.2f, -94.5f}, {-42.3f, -115, -5.3f, -108}, {4.3f, -115, 41.2f, -108}};
    for (auto& r : R) { vec2 A{r[0], r[1]}, B{r[2], r[1]}, C{r[2], r[3]}, D{r[0], r[3]}; run(A, B); run(B, C); run(C, D); run(D, A); } m.tint = {};
}
// brass handrails on Low's lower steps, at the places triangulated from the footage; the pair on the upper flight belongs to the building
// The great stair before Low: thirteen steps, a landing, nine broad steps. Nosing line of the stair at y (metres above datum).
static float nosing(float y) { const float P = 43.15f, L = 45.14f, T = 46.52f; if (y < -61.7f) return P; if (y < -57.2f) return mixf(P + .153f, L, (y + 61.7f) / 4.5f); if (y < -54.35f) return L; if (y < -48.91f) return mixf(L + .153f, T, (y + 54.35f) / 5.44f); return T; }
void stepRails(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); m.tint = {255, 214, 150};
    for (float x : {-17.5f, 16.5f}) for (int s = 0; s < 2; s++) {                 // brass rails, one length on each flight, each running level for a step at both ends
        const float y0 = s ? -54.5f : -61.85f, y1 = s ? -48.75f : -57.05f; const int n = 4; auto Z = [&](float y) { return nosing(clampf(y, s ? -54.34f : -61.69f, s ? -48.92f : -57.21f)) + .90f; };
        for (int k = 0; k <= n; k++) for (float o : {-.11f, .11f}) { float y = mixf(y0 + .18f, y1 - .18f, float(k) / n) + (k ? o : 0); if (!k && o > 0) continue; m.tube({{x, y, nosing(y) - .30f}, {x, y, Z(y)}}, .017f, 7, M_ALU); }
        m.tube({{x, y0 - .22f, Z(y0) - .10f}, {x, y0 - .10f, Z(y0) - .01f}, {x, y0 + .16f, Z(y0 + .16f)}, {x, y1 - .16f, Z(y1 - .16f)}, {x, y1 + .22f, Z(y1)}}, .025f, 8, M_ALU);
        vec3 A{x, y0, Z(y0) - .9f}, B{x, y1, Z(y1) - .9f}, U{0, 0, 1}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q); }
    // the sloping cheeks either side: pink granite, a raised panel on each length, stepping down with the flights
    const Mat G = M_PINKGRANITE; const Tint T{232, 226, 220};
    for (int s = 0; s < 2; s++) { const float a = s ? 19.8f : -22.05f, c = s ? 21.05f : -20.8f; const vec2 P[5] = {{-62.35f, 43.95f}, {-57.35f, 45.62f}, {-54.6f, 45.62f}, {-50.1f, 46.98f}, {-48.3f, 46.98f}};
        m.tint = T; for (int k = 0; k < 4; k++) { float y0 = P[k].x, z0 = P[k].y, y1 = P[k + 1].x, z1 = P[k + 1].y, B = 42.9f; m.quad({a, y0, z0}, {c, y0, z0}, {c, y1, z1}, {a, y1, z1}, G); m.quad({c, y0, B}, {c, y1, B}, {c, y1, z1}, {c, y0, z0}, G); m.quad({a, y1, B}, {a, y0, B}, {a, y0, z0}, {a, y1, z1}, G); auto q4 = [&](vec3 A, vec3 C, vec3 D, vec3 E) { for (vec3 q : {A, C, D, A, D, E}) w.colTri.push_back(q); }; q4({a, y0, z0}, {c, y0, z0}, {c, y1, z1}, {a, y1, z1}); q4({c, y0, B}, {c, y1, B}, {c, y1, z1}, {c, y0, z0}); q4({a, y1, B}, {a, y0, B}, {a, y0, z0}, {a, y1, z1}); if (!k) q4({a, y0, B}, {c, y0, B}, {c, y0, z0}, {a, y0, z0});
            if (k == 1 || k == 3) continue; const float e = .15f, h = .035f; vec3 q[4] = {{a + e, y0 + e, mixf(z0, z1, e / (y1 - y0))}, {c - e, y0 + e, mixf(z0, z1, e / (y1 - y0))}, {c - e, y1 - e, mixf(z1, z0, e / (y1 - y0))}, {a + e, y1 - e, mixf(z1, z0, e / (y1 - y0))}}; vec3 U{0, 0, h}; m.quad(q[0] + U, q[1] + U, q[2] + U, q[3] + U, G); for (int i = 0; i < 4; i++) m.quad(q[i], q[(i + 1) % 4], q[(i + 1) % 4] + U, q[i] + U, G); }
        m.quad({a, P[0].x, 42.9f}, {c, P[0].x, 42.9f}, {c, P[0].x, P[0].y}, {a, P[0].x, P[0].y}, G); }
    m.tint = {};
}
