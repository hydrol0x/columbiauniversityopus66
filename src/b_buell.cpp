// Buell Hall / Maison Francaise (Macy Villa, 1885), BIN 1084471: the last building of the Bloomingdale Asylum. A small house in
// painted brick on a cross plan, a gabled wing on each side, slate mansard between them, eight dormers, four chimneys.
// The outline is the city survey's; heights, windows, roof and chimneys were measured on nine stills of the December 2021 film
// (seconds 278 to 306, 902 to 930, 1240) with cameras fitted together to that outline (median miss 1.2 pixels at 640 wide).
#include "campus.h"
namespace {
const float XC = 58.1f, YC = -33.41f, ZG = 45.3f, ZB = 54.82f, ZC = 55.02f, ZD = 58.17f;                 // centre, below ground, top of brick, top of cornice, roof deck
const float XW = 46.72f, XA = 49.03f, XB = 67.17f, XE = 69.85f, YS = -42.16f, YSB = -43.28f, YN = -24.84f, YNB = -23.50f, YA = -37.48f, YB = -29.34f, BX0 = 54.39f, BX1 = 61.77f;
const Mat K = M_BRICK_BUFF, T = M_SASH;                      // the brick is painted: a pale sheet takes the red from the tint
const Tint RED{206, 92, 90}, BARE{204, 126, 120}, GREY{166, 122, 118}, MOSS{142, 134, 62}, SOOT{96, 50, 50}, SILL{112, 78, 70}, TRIM{206, 198, 184}, SASHC{222, 220, 212}, SLT{150, 162, 186}, CU{168, 206, 188}, BLK{34, 35, 37};
struct Win { int face; float c, hw, z0, z1; char kind; int bl, br; };       // c along the wall in world coordinates; kind of sash; what is seen behind the left and right leaf
enum { DARK, BLIND, HALF, LIT };
Face edge(vec2 a, vec2 b, float z = 0) { vec2 d = b - a; return {{a.x, a.y, z}, std::atan2(d.y, d.x), length(d)}; }
float vn(float x, float y) { auto h = [](int i, int j) { uint32_t n = uint32_t(i) * 374761393u + uint32_t(j) * 668265263u; n = (n ^ (n >> 13)) * 1274126177u; return float((n ^ (n >> 16)) & 0xffff) / 65535.f; }; int i = int(std::floor(x)), j = int(std::floor(y)); float a = x - i, b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); return mixf(mixf(h(i, j), h(i + 1, j), a), mixf(h(i, j + 1), h(i + 1, j + 1), a), b); }
Tint mixT(Tint a, Tint b, float t) { t = clampf(t, 0, 1); return {uint8_t(mixf(a.r, b.r, t)), uint8_t(mixf(a.g, b.g, t)), uint8_t(mixf(a.b, b.b, t))}; }
float ss(float a, float b, float x) { x = clampf((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
// The window shader draws the room and the shade behind a pane from its seed; pick one that gives what the film shows (see facade.glsl).
float seedFor(int want, int k) {
    auto h = [](float p) { p *= .1031f; p -= std::floor(p); p *= p + 33.33f; p *= p + p; return p - std::floor(p); }; int n = 0;
    for (int q = 1; q < 4000; q++) { float s = q / 4000.f, S = s * 911.f + 1.f, b = h(S * 2.17f), l = h(S * 1.93f), c = h(S * 6.31f); bool ok = want == DARK ? b > .57f && b < .88f && l < .5f : want == BLIND ? b < .125f && l < .5f : want == HALF ? b > .15f && b < .53f && c > .22f && c < .5f && l < .5f : b > .57f && b < .88f && l > .985f && h(S * 4.7f) > .5f; if (ok && n++ == k) return s; } return .5f;
}
// ---- sashes: nine-slice prototypes, x and z are (anchor -1..1, offset) ----
void slab9(MeshBuilder& m, vec2 a, vec2 b, vec2 c, vec2 d, float y0, float y1, Mat mat, bool inst = true) {
    auto V = [&](vec2 x, vec2 z, float y, vec3 n) { uint32_t k = m.vert({x.y, y, z.y}, n, x.x, z.x, mat); m.v[k].ex[1] = inst ? 255 : 0; return k; };
    auto Q = [&](uint32_t p, uint32_t q, uint32_t r, uint32_t s) { m.i.insert(m.i.end(), {p, q, r, p, r, s}); };
    vec3 F{0, -1, 0}, W{-1, 0, 0}, E{1, 0, 0}, U{0, 0, 1}, D{0, 0, -1}; { uint32_t p = V(a, c, y0, F), q = V(b, c, y0, F), r = V(b, d, y0, F), s = V(a, d, y0, F); Q(p, q, r, s); } if (y1 <= y0) return;
    { uint32_t p = V(a, c, y1, W), q = V(a, c, y0, W), r = V(a, d, y0, W), s = V(a, d, y1, W); Q(p, q, r, s); } { uint32_t p = V(b, c, y0, E), q = V(b, c, y1, E), r = V(b, d, y1, E), s = V(b, d, y0, E); Q(p, q, r, s); }
    { uint32_t p = V(a, d, y0, U), q = V(b, d, y0, U), r = V(b, d, y1, U), s = V(a, d, y1, U); Q(p, q, r, s); } { uint32_t p = V(a, c, y1, D), q = V(b, c, y1, D), r = V(b, c, y0, D), s = V(a, c, y0, D); Q(p, q, r, s); }
}
void sashProtos(World& w) {
    const char* nm[] = {"bu_sash1", "bu_sash2", "bu_sash4", "bu_casement", "bu_doorleaf", "bu_light"};
    for (int s = 0; s < 6; s++) {
        MeshBuilder m; const vec2 L{-1, 0}, R{1, 0}, B{-1, 0}, U{1, 0}; auto fr = [&](float t, float bt, float y0, float y1, vec2 z0, vec2 z1) { slab9(m, L, {-1, t}, z0, z1, y0, y1, T); slab9(m, {1, -t}, R, z0, z1, y0, y1, T); slab9(m, {-1, t}, {1, -t}, z0, {z0.x, z0.y + bt}, y0, y1, T); slab9(m, {-1, t}, {1, -t}, {z1.x, z1.y - t}, z1, y0, y1, T); };
        if (s < 3) {
            fr(.055f, .06f, .00f, .12f, B, U); auto leaf = [&](vec2 z0, vec2 z1, float y) { slab9(m, {-1, .055f}, {-1, .10f}, z0, z1, y, y + .04f, T); slab9(m, {1, -.10f}, {1, -.055f}, z0, z1, y, y + .04f, T); slab9(m, {-1, .10f}, {1, -.10f}, z0, {z0.x, z0.y + .055f}, y, y + .04f, T); slab9(m, {-1, .10f}, {1, -.10f}, {z1.x, z1.y - .045f}, z1, y, y + .04f, T); };
            leaf({0, -.025f}, {1, -.055f}, .03f); leaf({-1, .06f}, {0, .025f}, .075f); m.tint = {20, 20, 20}; slab9(m, {-1, .055f}, {1, -.055f}, {0, -.045f}, {0, -.025f}, .032f, .09f, T, false); m.tint = {};
            if (s) slab9(m, {0, -.014f}, {0, .014f}, {0, .025f}, {1, -.09f}, .04f, .07f, T); if (s == 2) slab9(m, {-1, .10f}, {1, -.10f}, {.5f, -.014f}, {.5f, .014f}, .04f, .07f, T);
            slab9(m, {-1, .09f}, {1, -.09f}, {0, 0}, {1, -.09f}, .055f, .055f, M_GLASS, false); slab9(m, {-1, .09f}, {1, -.09f}, {-1, .10f}, {0, 0}, .095f, .095f, M_GLASS, false);
        } else if (s == 3) {         // tall French window: two casements under a fixed light (transom at .43 of the half height)
            fr(.075f, .10f, .00f, .12f, B, U); slab9(m, {-1, .075f}, {1, -.075f}, {.43f, -.04f}, {.43f, .04f}, .01f, .1f, T); slab9(m, {0, -.055f}, {0, .055f}, {-1, .10f}, {.43f, -.04f}, .02f, .1f, T); for (int e = -1; e <= 1; e += 2) { vec2 a = e < 0 ? vec2{-1, .075f} : vec2{1, -.12f}, b = e < 0 ? vec2{-1, .12f} : vec2{1, -.075f}; slab9(m, a, b, {-1, .10f}, {.43f, -.04f}, .03f, .08f, T); } slab9(m, {-1, .07f}, {1, -.07f}, {-1, .09f}, {1, -.07f}, .06f, .06f, M_GLASS, false);
        } else if (s == 4) { fr(.15f, .24f, .00f, .06f, B, U); slab9(m, {-1, .14f}, {1, -.14f}, {-1, .23f}, {1, -.14f}, .03f, .03f, M_GLASS, false); m.tint = {150, 150, 146}; slab9(m, {-1, .02f}, {-1, .11f}, {0, -.10f}, {0, .12f}, -.012f, .0f, T, false); m.tint = {}; }
        else { fr(.05f, .05f, .00f, .10f, B, U); slab9(m, {-1, .045f}, {1, -.045f}, {-1, .045f}, {1, -.045f}, .05f, .05f, M_GLASS, false); }
        Proto p; p.name = nm[s]; p.radius = 1.7f; p.dist[0] = 700; p.collide = true; p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p));
    }
}
// ---- paint and weather, by place on the wall ----
struct Skin { vec3 n; };
Tint paint(vec3 p, vec3 n) {
    float u = std::fabs(n.x) > .5f ? p.y : p.x, a = vn(u * .9f + 7, p.z * .8f), b = vn(u * 3.1f + 3, p.z * 2.6f), c = vn(u * .35f + 1, p.z * .30f + 5); Tint t = mixT(RED, {188, 84, 88}, a * .8f); t = mixT(t, {214, 104, 98}, c * .7f - .15f); bool north = n.y > .5f, wing = p.x < XA - .1f || p.x > XB + .1f;
    if (!wing) { float band = ss(49.75f, 50.0f, p.z) * (1 - ss(50.85f, 50.98f, p.z)); t = mixT(t, BARE, band * (.45f + .5f * b)); }                                   // the paint is gone below the string course
    if (north && !wing) { float e = ss(59.5f, 61.2f, p.x) * (1 - ss(48.4f, 49.2f, p.z)) * (p.y > YN + .3f ? 1.f : .25f); t = mixT(t, GREY, e * (.35f + .65f * a)); t = mixT(t, GREY, .55f * ss(.62f, .8f, a * .6f + b * .4f) * ss(52, 54, p.z)); }
    float m = 0; if (p.x < XA + .5f) { float dz = 1 - ss(50.2f, 51.6f, p.z + .8f * (b - .5f)); if (n.x < -.5f && wing) m = (1 - ss(.15f, 1.05f, (YB - p.y) + .5f * (b - .5f))) * dz; if (north && wing) m = (.55f + .45f * b) * dz; if (n.x < -.5f && !wing) m = ss(-1.0f, -.1f, (YB - p.y)) * dz * .75f * (p.y > YB ? 1.f : 0.f); if (n.x < -.5f && !wing && p.y > YB) m = std::max(m, .7f * (1 - ss(46.6f, 48.6f, p.z)) * ss(.4f, .7f, a)); }
    m = std::max(m, .5f * (1 - ss(46.4f, 47.3f, p.z + (a - .5f)))); return mixT(t, MOSS, m);
}
struct Hole { float x0, x1, z0, z1; };
void brick(World& w, const Face& f, float x0, float x1, float z0, float z1, const std::vector<Hole>& h, float rev) {     // painted wall in cells small enough to carry the weathering
    MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); std::vector<float> X{x0, x1}, Z{z0, z1}; vec3 n{std::sin(f.yaw), -std::cos(f.yaw), 0};
    for (auto& o : h) { X.push_back(o.x0); X.push_back(o.x1); Z.push_back(o.z0); Z.push_back(o.z1); }
    auto fill = [](std::vector<float>& v, float st) { std::sort(v.begin(), v.end()); std::vector<float> r; for (float q : v) { if (r.empty()) { r.push_back(q); continue; } float a = r.back(); if (q - a < .004f) continue; int k = std::max(1, int(std::ceil((q - a) / st))); for (int j = 1; j <= k; j++) r.push_back(mixf(a, q, float(j) / k)); } v = r; }; fill(X, .5f); fill(Z, .45f);
    for (size_t i = 0; i + 1 < X.size(); i++) for (size_t j = 0; j + 1 < Z.size(); j++) { float cx = (X[i] + X[i + 1]) / 2, cz = (Z[j] + Z[j + 1]) / 2; bool in = false; for (auto& o : h) in |= cx > o.x0 && cx < o.x1 && cz > o.z0 && cz < o.z1; if (in) continue;
        size_t v0 = b.v.size(); b.tint = {}; b.quad({X[i], 0, Z[j]}, {X[i + 1], 0, Z[j]}, {X[i + 1], 0, Z[j + 1]}, {X[i], 0, Z[j + 1]}, K); for (size_t v = v0; v < b.v.size(); v++) { Tint t = paint(b.v[v].p, n); b.v[v].c[0] = t.r; b.v[v].c[1] = t.g; b.v[v].c[2] = t.b; b.v[v].ex[0] = uint8_t(clampf((ZB - b.v[v].p.z) / 8.f * 127.f, 0, 128)); } }
    b.tint = {178, 78, 78}; for (auto& o : h) { b.quad({o.x0, 0, o.z0}, {o.x0, rev, o.z0}, {o.x0, rev, o.z1}, {o.x0, 0, o.z1}, K); b.quad({o.x1, rev, o.z0}, {o.x1, 0, o.z0}, {o.x1, 0, o.z1}, {o.x1, rev, o.z1}, K); b.quad({o.x0, rev, o.z1}, {o.x1, rev, o.z1}, {o.x1, 0, o.z1}, {o.x0, 0, o.z1}, K); b.quad({o.x0, 0, o.z0}, {o.x1, 0, o.z0}, {o.x1, rev, o.z0}, {o.x0, rev, o.z0}, K); b.tint = {}; b.quad({o.x0, rev + .12f, o.z0}, {o.x1, rev + .12f, o.z0}, {o.x1, rev + .12f, o.z1}, {o.x0, rev + .12f, o.z1}, M_DARK); b.tint = {178, 78, 78}; }
    b.tint = {};
}
void bx(World& w, const Face& f, float x0, float x1, float y0, float y1, float z0, float z1, Mat m, Tint t, int skip = 0) { w.st.frame({f.o.x, f.o.y, 0}, f.yaw); w.st.tint = t; w.st.box({x0, y0, z0}, {x1, y1, z1}, m, skip); w.st.tint = {}; w.st.frame({0, 0, 0}); }
// raking cornice standing on the level one: `hw` half width at the foot, `zr` top of the ridge
void rake(World& w, const Face& f, float xc, float hw, float zr, float th, float pr) {
    MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); const float sl = (zr - ZC) / hw, o[5] = {0, .16f, .34f, .62f, 1.f}, p[4] = {pr, pr * .88f, pr * .5f, pr * .16f};
    for (int s = -1; s <= 1; s += 2) { auto q = [&](vec3 A, vec3 B, vec3 C, vec3 D, Mat m) { if (s < 0) b.quad(A, B, C, D, m); else b.quad(B, A, D, C, m); }; auto E = [&](float d, float y) { return vec3{xc + s * (hw - d / sl), y, ZC}; }; auto A = [&](float d, float y) { return vec3{xc, y, zr - d}; }; b.tint = TRIM;
        for (int k = 0; k < 4; k++) { float d0 = th * o[k], d1 = th * o[k + 1], yb = k < 3 ? -p[k + 1] : .02f; q(E(d1, -p[k]), A(d1, -p[k]), A(d0, -p[k]), E(d0, -p[k]), M_LIMESTONE); q(E(d1, yb), A(d1, yb), A(d1, -p[k]), E(d1, -p[k]), M_LIMESTONE); }
        b.tint = SLT; q(E(0, -pr - .03f), A(0, -pr - .03f), A(0, .4f), E(0, .4f), M_SLATE); b.tint = TRIM; int n = int(hw / .23f); for (int k = 1; k < n; k++) { vec3 a = E(th * .5f, 0), c = A(th * .5f, 0), m = a + (c - a) * ((k + .5f) / n); b.box({m.x - .055f, -p[1] * .95f, m.z - .06f}, {m.x + .055f, -.05f, m.z + .09f}, M_LIMESTONE, 8); } }
    b.tint = {}; b.frame({0, 0, 0});
}
void ridge(World& w, vec3 a, vec3 b) {       // green copper roll with its knobs
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = CU; m.tube({a, b}, .10f, 8, M_COPPER); vec3 d = normalize(b - a), s{-d.y, d.x, 0}; for (int e = -1; e <= 1; e += 2) { vec3 o = s * (.24f * e) + vec3{0, 0, -.23f}, u{0, 0, .03f}; if (e > 0) m.quad(b + u, a + u, a + o + u, b + o + u, M_COPPER); else m.quad(a + u, b + u, b + o + u, a + o + u, M_COPPER); }
    int n = int(length(b - a) / 1.1f); for (int k = 0; k <= n; k++) m.sphere(mix(a, b, (k + .5f) / (n + 1)) + vec3{0, 0, .05f}, {.12f, .12f, .11f}, 6, M_COPPER); m.lathe({{.12f, -.05f}, {.13f, .06f}, {.06f, .12f}, {.10f, .22f}, {.05f, .33f}, {0, .36f}}, 8, a, M_COPPER); m.lathe({{.12f, -.05f}, {.13f, .06f}, {.06f, .12f}, {.10f, .22f}, {.05f, .33f}, {0, .36f}}, 8, b, M_COPPER); m.tint = {};
}
void pipe(World& w, std::vector<vec3> p, float r, Tint t, Mat m = M_PAINT) { w.st.frame({0, 0, 0}); w.st.tint = t; w.st.tube(p, r, 8, m); w.st.tint = {}; }

void fireStair(World& w) {      // open iron stair in the south-east corner: ground, first landing, attic door
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); const float z0 = w.groundZ(72.8f, -38.7f), z1 = 51.02f, z2 = 54.66f; const Tint TR{120, 122, 124};
    auto flight = [&](float xa, float xb, float y0, float y1, float za, float zb) { int n = int((zb - za) / .205f + .5f); for (int k = 1; k < n; k++) { float u = float(k) / n, x = mixf(xa, xb, u), z = mixf(za, zb, u); m.tint = TR; m.box({x - .14f, y0 + .04f, z - .035f}, {x + .14f, y1 - .04f, z}, M_IRON); }
        for (float y : {y0, y1}) { m.tint = BLK; vec3 a{xa, y, za}, b{xb, y, zb}; for (float h : {-.12f, .04f}) m.tube({a + vec3{0, 0, h}, b + vec3{0, 0, h}}, .03f, 4, M_IRON); for (float h : {.52f, .98f}) m.tube({a + vec3{0, 0, h}, b + vec3{0, 0, h}}, .02f, 5, M_IRON); for (int k = 0; k <= 3; k++) { vec3 p = mix(a, b, k / 3.f); m.box({p.x - .02f, p.y - .02f, p.z}, {p.x + .02f, p.y + .02f, p.z + .98f}, M_IRON); } } };
    auto deck = [&](float x0, float x1, float y0, float y1, float z) { m.tint = TR; m.box({x0, y0, z - .05f}, {x1, y1, z}, M_IRON); m.tint = BLK; m.box({x0, y0 - .03f, z - .16f}, {x1, y0, z + .02f}, M_IRON); m.box({x0, y1, z - .16f}, {x1, y1 + .03f, z + .02f}, M_IRON); m.box({x1, y0, z - .16f}, {x1 + .03f, y1, z + .02f}, M_IRON); };
    auto rail = [&](std::vector<vec3> p) { m.tint = BLK; m.railing(p, 1.0f, M_IRON, 1.1f); };
    flight(72.55f, 68.55f, -38.75f, -37.80f, z0, z1); deck(XB, 71.15f, -41.30f, -38.80f, z1); deck(XB, 68.55f, -38.80f, -37.72f, z1); flight(70.55f, 68.15f, -41.30f, -40.35f, z1, z2); deck(XB, 68.15f, -41.30f, -38.7f, z2);
    rail({{71.13f, -41.28f, z1}, {71.13f, -38.82f, z1}, {68.6f, -38.82f, z1}}); rail({{70.6f, -41.28f, z1}, {71.13f, -41.28f, z1}}); rail({{68.13f, -40.3f, z2}, {68.13f, -38.72f, z2}, {XB + .05f, -38.72f, z2}}); rail({{XB + .05f, -41.28f, z2}, {68.13f, -41.28f, z2}});
    m.tint = BLK; for (vec2 p : {vec2{71.1f, -41.27f}, vec2{71.1f, -38.83f}, vec2{68.12f, -41.27f}, vec2{68.12f, -38.75f}}) { float zt = p.x > 70 ? z1 : z2; m.box({p.x - .04f, p.y - .04f, w.groundZ(p.x, p.y) - .1f}, {p.x + .04f, p.y + .04f, zt}, M_IRON); } m.tint = {}; m.tint = {186, 180, 168}; m.box({72.4f, -38.85f, z0 - .2f}, {73.1f, -37.7f, z0 + .05f}, M_CONCRETE, 16); m.tint = {};
}

void build(World& w) {
    hero(w, 1084471)->hero = true; sashProtos(w); MeshBuilder& b = w.st;
    const std::vector<vec2> o{{XW, YA}, {XA, YA}, {XA, YS}, {BX0, YS}, {BX0, YSB}, {BX1, YSB}, {BX1, YS}, {XB, YS}, {XB, YA}, {XE, YA}, {XE, YB}, {XB, YB}, {XB, YN}, {BX1, YN}, {BX1, YNB}, {BX0, YNB}, {BX0, YN}, {XA, YN}, {XA, YB}, {XW, YB}}; const int N = int(o.size()); std::vector<Face> F; for (int k = 0; k < N; k++) F.push_back(edge(o[k], o[(k + 1) % N]));
    auto lx = [&](const Face& f, float c) { return std::fabs(std::cos(f.yaw)) > .5f ? (c - f.o.x) * (std::cos(f.yaw) > 0 ? 1 : -1) : (c - f.o.y) * (std::sin(f.yaw) > 0 ? 1 : -1); };
    // ---- windows: 1 single, 2 / 4 pair with that many lights in the upper sashes, f French window, d north door, s south door
    const float A0 = 47.45f, A1 = 49.75f, B0 = 51.57f, B1 = 53.79f, T0 = 51.10f;
    const std::vector<Win> W{
        {14, 60.535f, .515f, A0, A1, '1', LIT, 0}, {14, 55.635f, .505f, A0, A1, '1', LIT, 0}, {14, 60.535f, .515f, B0, B1, '1', DARK, 0}, {14, 55.635f, .505f, B0, B1, '1', DARK, 0}, {14, 58.105f, .555f, T0, B1, 'f', DARK, 0}, {14, 58.075f, .775f, 46.74f, 49.80f, 'd', LIT, LIT},
        {12, 64.36f, .86f, A0, A1, '2', DARK, DARK}, {12, 64.36f, .86f, B0, B1, '4', DARK, DARK}, {16, 51.735f, .865f, A0, A1, '2', BLIND, BLIND}, {16, 51.735f, .865f, B0, B1, '4', DARK, BLIND},
        {4, 60.535f, .515f, A0, A1, '1', HALF, 0}, {4, 55.635f, .505f, A0, A1, '1', DARK, 0}, {4, 60.535f, .515f, B0, B1, '1', DARK, 0}, {4, 55.635f, .505f, B0, B1, '1', HALF, 0}, {4, 58.105f, .555f, T0, B1, 'f', DARK, 0}, {4, 58.105f, .62f, 46.42f, A1, 's', DARK, DARK},
        {6, 64.35f, .85f, A0, A1, '2', DARK, DARK}, {6, 64.35f, .85f, B0, B1, '4', HALF, DARK}, {2, 51.75f, .85f, A0, A1, '2', BLIND, DARK}, {2, 51.75f, .85f, B0, B1, '4', DARK, DARK},
        {19, -30.76f, .51f, A0, A1, '1', BLIND, 0}, {19, -33.44f, .83f, A0, A1, '2', BLIND, BLIND}, {19, -36.26f, .53f, A0, A1, '1', BLIND, 0}, {19, -30.76f, .51f, B0, B1, '1', HALF, 0}, {19, -33.44f, .83f, B0, B1, '4', DARK, DARK}, {19, -36.26f, .53f, B0, B1, '1', DARK, 0},
        {9, -30.76f, .51f, A0, A1, '1', DARK, 0}, {9, -33.44f, .83f, A0, A1, '2', BLIND, DARK}, {9, -36.26f, .53f, A0, A1, '1', DARK, 0}, {9, -30.76f, .51f, B0, B1, '1', DARK, 0}, {9, -33.44f, .83f, B0, B1, '4', DARK, HALF}, {9, -36.26f, .53f, B0, B1, '1', DARK, 0},
        {17, -27.20f, .57f, A0, 49.82f, '1', BLIND, 0}, {17, -27.20f, .57f, T0, B1, '1', BLIND, 0}, {1, -39.80f, .50f, A0, 49.82f, '1', DARK, 0}, {1, -39.80f, .50f, T0, B1, '1', BLIND, 0}, {11, -27.20f, .57f, A0, 49.82f, '1', DARK, 0}, {11, -27.20f, .57f, T0, B1, '1', DARK, 0}, {7, -39.80f, .50f, A0, 49.82f, '1', DARK, 0}, {7, -39.80f, .50f, T0 - .05f, B1, 'e', DARK, 0}};
    int sc[4] = {0, 0, 0, 0}; auto leaf = [&](const Face& f, const char* p, float x, float y, float hw, float z0, float z1, int look, Tint t = SASHC) { w.put(p, fp(f, x, y, (z0 + z1) / 2), f.yaw, hw, (z1 - z0) / 2, t, 1, seedFor(look, sc[look]++ * 2 % 23)); };
    auto pair = [&](const Face& f, float x, float y, float hw, float z0, float z1, const char* p, int l, int r, float mh = .14f, Tint t = SASHC) { float q = (hw - mh) / 2; leaf(f, p, x - mh - q, y, q, z0, z1, l, t); leaf(f, p, x + mh + q, y, q, z0, z1, r, t); bx(w, f, x - mh, x + mh, y - .01f, y + .1f, z0, z1, T, t, 8); };
    const float RV = .07f; for (int k = 0; k < N; k++) {
        const Face& f = F[k]; std::vector<Hole> h; for (auto& q : W) if (q.face == k) { float x = lx(f, q.c); h.push_back({x - q.hw, x + q.hw, q.z0, q.z1}); } brick(w, f, 0, f.len, ZG, ZB, h, RV); b.frame({0, 0, 0});
        // corbelled courses under the eaves
        bx(w, f, -.05f, f.len + .05f, -.05f, .02f, 54.46f, 54.68f, K, RED, 8); bx(w, f, -.085f, f.len + .085f, -.085f, .02f, 54.62f, ZB, K, RED, 8); bx(w, f, 0, f.len, -.012f, .02f, 54.405f, 54.46f, K, SOOT, 8);
        for (auto& q : W) if (q.face == k) {
            float x = lx(f, q.c); const char* p = q.kind == '1' ? "bu_sash1" : q.kind == '2' ? "bu_sash2" : "bu_sash4"; bool door = q.kind == 'd' || q.kind == 's' || q.kind == 'e';
            if (!door) { bx(w, f, x - q.hw - .07f, x + q.hw + .07f, -.07f, .05f, q.z0 - .19f, q.z0 - .01f, M_LIMESTONE, SILL, 8); } if (q.kind != 'd') bx(w, f, x - q.hw - .04f, x + q.hw + .04f, -.018f, .02f, q.z1, q.z1 + .055f, K, SOOT, 8);
            if (q.kind == '1') leaf(f, p, x, RV - .03f, q.hw, q.z0, q.z1, q.bl); else if (q.kind == '2' || q.kind == '4') pair(f, x, RV - .03f, q.hw, q.z0, q.z1, p, q.bl, q.br); else if (q.kind == 'f') leaf(f, "bu_casement", x, RV - .03f, q.hw, q.z0, q.z1, q.bl);
            else if (q.kind == 'd') { const float zt = 48.87f; for (int s = -1; s <= 1; s += 2) { bx(w, f, x + (s < 0 ? -q.hw : q.hw - .10f), x + (s < 0 ? -q.hw + .10f : q.hw), .0f, .16f, q.z0, q.z1, T, SASHC, 8); leaf(f, "bu_doorleaf", x + s * .3375f, .09f, .3325f, q.z0 + .02f, zt, LIT); } bx(w, f, x - q.hw + .1f, x + q.hw - .1f, .05f, .16f, zt, q.z1 - .06f, T, {206, 200, 184}, 8); bx(w, f, x - q.hw + .1f, x + q.hw - .1f, .02f, .16f, q.z1 - .07f, q.z1, T, SASHC, 8); bx(w, f, x - q.hw + .1f, x + q.hw - .1f, .035f, .16f, zt - .01f, zt + .06f, T, SASHC, 8); }
            else if (q.kind == 's') { const float zt = 48.95f; for (int s = -1; s <= 1; s += 2) { bx(w, f, x + s * (q.hw - .05f) - .05f, x + s * (q.hw - .05f) + .05f, .0f, .16f, q.z0, q.z1, T, SASHC, 8); } leaf(f, "bu_light", x, .04f, q.hw - .1f, zt, q.z1 - .03f, DARK); bx(w, f, x - q.hw + .1f, x + q.hw - .1f, .07f, .14f, q.z0, zt, T, {214, 212, 204}, 8); for (float e : {-.27f, .27f}) for (vec2 r : {vec2{.2f, 1.0f}, vec2{1.15f, 2.3f}}) bx(w, f, x + e - .19f, x + e + .19f, .055f, .08f, q.z0 + r.x, q.z0 + r.y, T, {200, 198, 190}, 8); bx(w, f, x - .95f, x + .95f, -.75f, .02f, ZG + .6f, q.z0 - .02f, M_GRANITE, {190, 186, 178}, 8 | 16); }
            else if (q.kind == 'e') { leaf(f, "bu_doorleaf", x, RV, q.hw, q.z0, q.z1, DARK, {170, 164, 152}); }
        }
        // string course of two moulded brick lines; it steps down round the tall windows
        auto line = [&](float x0, float x1, float z, float pr) { bx(w, f, x0, x1, -pr, .02f, z, z + .075f, K, {158, 72, 72}, 8); bx(w, f, x0, x1, -pr * .55f, .02f, z - .035f, z, K, SOOT, 8); }; auto belt = [&](float x0, float x1) { line(x0, x1, 50.93f, .045f); line(x0, x1, 51.065f, .075f); };
        if (k == 2 || k == 6 || k == 12 || k == 16) belt(0, f.len); if (k == 3 || k == 5 || k == 13 || k == 15) belt(-.07f, f.len + .07f);
        if (k == 4 || k == 14) { belt(-.07f, 2.32f); belt(f.len - 2.41f, f.len + .07f); if (k == 14) line(2.37f, 4.97f, 50.56f, .07f); else line(2.37f, 4.97f, 50.56f, .07f); }
        if (k == 1 || k == 7 || k == 11 || k == 17) { float c = lx(f, k == 1 || k == 7 ? -39.80f : -27.20f); belt(0, c - 1.0f); belt(c + 1.08f, f.len); line(c - 1.05f, c + 1.1f, 50.56f, .07f); line(c - 1.0f, c + 1.0f, 54.16f, .05f); }
    }
    { Path P{o, true}; b.frame({0, 0, 0}); cornice(w, P, ZC, .40f, .34f, M_LIMESTONE, TRIM, 0); band(w, P, 46.42f, .10f, .05f, K, {150, 84, 82}); }
    // ---- roof: mansard round a flat deck, two gabled roofs crossing over it
    b.frame({0, 0, 0}); const vec2 e0{XA - .22f, YS - .22f}, e1{XB + .22f, YN + .22f}, d0{50.0f, -41.12f}, d1{66.12f, -25.75f}; { vec2 a[4] = {e0, {e1.x, e0.y}, e1, {e0.x, e1.y}}, c[4] = {d0, {d1.x, d0.y}, d1, {d0.x, d1.y}}; b.tint = SLT; for (int k = 0; k < 4; k++) { int q = (k + 1) & 3; b.quad({a[k].x, a[k].y, ZC}, {a[q].x, a[q].y, ZC}, {c[q].x, c[q].y, ZD}, {c[k].x, c[k].y, ZD}, M_SLATE); } }
    boxW(w, {d0.x - .07f, d0.y - .07f, ZD - .10f}, {d1.x + .07f, d1.y + .07f, ZD + .05f}, M_PAINT, {92, 98, 106}, 16 | 32); boxW(w, {d0.x - .07f, d0.y - .07f, ZD + .04f}, {d1.x + .07f, d1.y + .07f, ZD + .06f}, M_CONCRETE, {196, 196, 198}, 1 | 2 | 4 | 8 | 16);
    const float RX = 59.50f, RY = 59.38f, HW = 4.36f, HB = 3.98f; b.tint = SLT; b.quad({XW - .3f, YC - HW, ZC}, {XE + .3f, YC - HW, ZC}, {XE + .3f, YC, RX}, {XW - .3f, YC, RX}, M_SLATE); b.quad({XE + .3f, YC + HW, ZC}, {XW - .3f, YC + HW, ZC}, {XW - .3f, YC, RX}, {XE + .3f, YC, RX}, M_SLATE); b.quad({XC + HB, YSB - .3f, ZC}, {XC + HB, YNB + .3f, ZC}, {XC, YNB + .3f, RY}, {XC, YSB - .3f, RY}, M_SLATE); b.quad({XC - HB, YNB + .3f, ZC}, {XC - HB, YSB - .3f, ZC}, {XC, YSB - .3f, RY}, {XC, YNB + .3f, RY}, M_SLATE); b.tint = {};
    ridge(w, {XW - .36f, YC, RX + .04f}, {XE + .36f, YC, RX + .04f}); ridge(w, {XC, YSB - .36f, RY + .04f}, {XC, YNB + .36f, RY + .04f}); boxW(w, {XC - .45f, YC - .45f, 59.1f}, {XC + .45f, YC + .45f, 59.62f}, M_COPPER, CU, 16); for (float x : {64.7f, 66.9f}) { b.tint = {180, 186, 186}; b.cyl({x, YC + 1.2f, 58}, {x, YC + 1.2f, 58.85f}, .07f, .07f, 8, M_ALU); b.tint = {}; }
    for (int k : {4, 9, 14, 19}) {        // gables: painted brick to the north and south, slate to the west and east
        const Face& f = F[k]; bool ns = k == 4 || k == 14; float m = lx(f, ns ? XC : YC), hw = ns ? HB : HW, zr = ns ? RY : RX, r = (zr - ZC) / hw, u = ns ? .8f : .85f, z0 = 55.45f, z1 = ns ? 57.05f : 57.30f; b.frame({f.o.x, f.o.y, 0}, f.yaw);
        { auto X = [&](float z) { return hw - (z - ZC) / r; }; auto tri = [&](float za, float zb, float hole) { b.tint = ns ? Tint{198, 88, 88} : Tint{128, 138, 160}; Mat q = ns ? K : M_SLATE; for (int s = -1; s <= 1; s += 2) { vec3 A{m + s * X(za), .01f, za}, B{m + s * hole, .01f, za}, C{m + s * hole, .01f, zb}, D{m + s * X(zb), .01f, zb}; if (s < 0) b.quad(A, B, C, D, q); else b.quad(B, A, D, C, q); } }; tri(ZC - .02f, z0, 0); tri(z0, z1, u); tri(z1, zr - .03f, 0); }
        b.tint = {}; b.quad({m - u, .16f, z0}, {m + u, .16f, z0}, {m + u, .16f, z1}, {m - u, .16f, z1}, M_DARK); pair(f, m, ns ? .02f : -.03f, u, z0, z1, ns ? "bu_sash1" : "bu_sash4", DARK, DARK); bx(w, f, m - u - .06f, m + u + .06f, -.07f, .05f, z0 - .12f, z0, T, ns ? SASHC : TRIM, 8); if (ns) { bx(w, f, m - u - .03f, m + u + .03f, -.02f, .02f, z1, z1 + .06f, K, SOOT, 8); bx(w, f, m - 1.0f, m + 1.0f, -.05f, .02f, 57.42f, 57.50f, K, {158, 72, 72}, 8); } else bx(w, f, m - u - .06f, m + u + .06f, -.06f, .05f, z1, z1 + .10f, T, TRIM, 8);
        rake(w, f, m, hw + .10f, zr + .03f, .58f, .36f);
    }
    // ---- dormers: a pair of sashes between white posts under a low shed roof
    auto dormer = [&](int k, float c, int l, int r, bool door = false) {
        const Face& f = F[k]; const float x = lx(f, c), y = .12f, hw = .93f, z0 = 55.06f, z1 = 56.92f, wy = 1.35f; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = SASHC; for (int s = -1; s <= 1; s += 2) { b.box({x + s * (hw - .09f) - .09f, y, z0}, {x + s * (hw - .09f) + .09f, y + .14f, z1}, T, 8); b.tint = {120, 130, 150}; if (s > 0) b.quad({x + hw, y + .12f, z0}, {x + hw, wy, z0}, {x + hw, wy, z1 + .1f}, {x + hw, y + .12f, z1}, M_SLATE); else b.quad({x - hw, wy, z0}, {x - hw, y + .12f, z0}, {x - hw, y + .12f, z1}, {x - hw, wy, z1 + .1f}, M_SLATE); b.tint = SASHC; }
        b.box({x - hw, y + .02f, z0}, {x + hw, y + .14f, z0 + .08f}, T, 8); b.box({x - hw + .15f, y + .04f, 56.62f}, {x + hw - .15f, y + .14f, z1}, T, 8); b.tint = {}; b.quad({x - hw, y + .19f, z0}, {x + hw, y + .19f, z0}, {x + hw, y + .19f, z1}, {x - hw, y + .19f, z1}, M_DARK);
        if (door) { leaf(f, "bu_doorleaf", x, y + .04f, .62f, z0 - .3f, 56.62f, DARK, {196, 192, 182}); } else pair(f, x, y + .04f, hw - .18f, z0 + .08f, 56.62f, "bu_sash1", l, r, .10f);
        b.frame({f.o.x, f.o.y, 0}, f.yaw); const float xo = hw + .22f, y0 = y - .20f, zf = 56.92f, up = .22f; auto Z = [&](float yy) { return zf + (yy - y0) * up; }; b.tint = {84, 90, 100}; b.quad({x - xo, wy, Z(wy)}, {x + xo, wy, Z(wy)}, {x + xo, y0, zf}, {x - xo, y0, zf}, M_PAINT); b.quad({x - xo, y0, zf}, {x + xo, y0, zf}, {x + xo, y0, zf + .13f}, {x - xo, y0, zf + .13f}, M_PAINT);
        b.quad({x + xo, y0, zf}, {x + xo, wy, Z(wy)}, {x + xo, wy, Z(wy) + .13f}, {x + xo, y0, zf + .13f}, M_PAINT); b.quad({x - xo, wy, Z(wy)}, {x - xo, y0, zf}, {x - xo, y0, zf + .13f}, {x - xo, wy, Z(wy) + .13f}, M_PAINT); b.tint = {150, 160, 180}; b.quad({x - xo, y0, zf + .13f}, {x + xo, y0, zf + .13f}, {x + xo, wy, Z(wy) + .13f}, {x - xo, wy, Z(wy) + .13f}, M_SLATE); b.tint = {}; b.frame({0, 0, 0});
    };
    dormer(12, 64.27f, DARK, DARK); dormer(16, 51.83f, DARK, DARK); dormer(6, 64.27f, DARK, DARK); dormer(2, 51.83f, HALF, DARK); dormer(17, -27.15f, DARK, DARK); dormer(1, -39.7f, DARK, DARK); dormer(11, -27.15f, DARK, DARK); dormer(7, -39.7f, DARK, DARK, true);
    // ---- chimneys
    for (vec2 c : {vec2{61.3f, -28.1f}, vec2{54.8f, -28.1f}, vec2{54.6f, -38.8f}, vec2{61.0f, -38.7f}}) { const Tint q{188, 98, 92}, d{150, 80, 78}; auto bk = [&](float x, float y, float z0, float z1, Tint t, Mat m = K) { boxW(w, {c.x - x, c.y - y, z0}, {c.x + x, c.y + y, z1}, m, t, 16); }; bk(.335f, .70f, 57.6f, 60.22f, q); bk(.375f, .74f, 58.05f, 58.35f, {120, 126, 134}, M_PAINT); bk(.39f, .755f, 60.16f, 60.25f, d); bk(.445f, .81f, 60.25f, 61.22f, q); bk(.49f, .855f, 60.98f, 61.08f, d); bk(.47f, .835f, 61.22f, 61.30f, d); bk(.41f, .775f, 61.30f, 61.46f, CU, M_COPPER); }
    // ---- north porch: a slate lean-to on two white scroll brackets
    { const Face& f = F[14]; const float a = lx(f, 59.65f), c = lx(f, 56.65f), pr = 1.30f; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = {112, 120, 134}; b.quad({a - .05f, -pr - .08f, 50.0f}, {c + .05f, -pr - .08f, 50.0f}, {c - .05f, 0, 50.42f}, {a + .05f, 0, 50.42f}, M_SLATE); b.tri({a - .05f, 0, 50.0f}, {a - .05f, -pr - .08f, 50.0f}, {a + .05f, 0, 50.42f}, M_SLATE); b.tri({c + .05f, -pr - .08f, 50.0f}, {c + .05f, 0, 50.0f}, {c - .05f, 0, 50.42f}, M_SLATE);
      b.tint = {58, 62, 68}; b.box({a - .07f, -pr - .11f, 49.94f}, {c + .07f, .0f, 50.0f}, M_PAINT, 8); b.tint = {186, 180, 164}; b.box({a, -pr, 49.78f}, {c, .0f, 49.94f}, T, 8); b.tint = {150, 146, 134}; b.box({a + .10f, -pr + .10f, 49.70f}, {c - .10f, .0f, 49.79f}, T, 8);
      for (float x : {lx(f, 59.30f), lx(f, 56.90f)}) { b.tint = SASHC; b.box({x - .055f, -.10f, 48.45f}, {x + .055f, .02f, 49.72f}, T, 8); b.box({x - .055f, -1.12f, 49.60f}, {x + .055f, .0f, 49.72f}, T, 8); std::vector<vec3> s; for (int k = 0; k <= 10; k++) { float t = k / 10.f; s.push_back({x, -.08f - 1.0f * std::pow(t, 1.6f), 48.55f + 1.08f * std::pow(t, .62f)}); } for (size_t k = 0; k + 1 < s.size(); k++) { vec3 p = s[k], q = s[k + 1]; const float hx = .045f, th = .10f; b.quad({x - hx, p.y, p.z}, {x + hx, p.y, p.z}, {x + hx, q.y, q.z}, {x - hx, q.y, q.z}, T); b.quad({x + hx, p.y, p.z}, {x + hx, p.y + th, p.z + .02f}, {x + hx, q.y + th, q.z + .02f}, {x + hx, q.y, q.z}, T); b.quad({x - hx, p.y + th, p.z + .02f}, {x - hx, p.y, p.z}, {x - hx, q.y, q.z}, {x - hx, q.y + th, q.z + .02f}, T); } b.box({x - .07f, -.13f, 48.38f}, {x + .07f, .0f, 48.50f}, T, 8); }
      b.tint = {}; b.frame({0, 0, 0}); light(w, fp(f, lx(f, 58.1f), -.7f, 49.45f), WARM, 260, 6); }
    // downpipes, the air conditioners in the north front, wall vent
    pipe(w, {{59.52f, YNB + .10f, 49.9f}, {59.52f, YNB + .07f, 49.6f}, {59.52f, YNB + .07f, 46.3f}}, .045f, {128, 62, 62}); const Tint DP{176, 162, 142}; pipe(w, {{XA - .30f, YB + .32f, 54.70f}, {XA - .09f, YB + .10f, 54.35f}, {XA - .09f, YB + .10f, 46.3f}}, .055f, DP); pipe(w, {{BX1 + .30f, YS - .32f, 54.70f}, {BX1 + .10f, YS - .09f, 54.35f}, {BX1 + .10f, YS - .09f, 46.2f}}, .055f, DP); pipe(w, {{BX1 + .30f, YN + .32f, 54.70f}, {BX1 + .08f, YN + .08f, 54.35f}, {BX1 + .08f, YN + .08f, 46.2f}}, .045f, {150, 78, 78}); pipe(w, {{XB + .30f, YB + .32f, 54.70f}, {XB + .09f, YB + .10f, 54.35f}, {XB + .09f, YB + .10f, 46.2f}}, .055f, DP);
    { const Face& f = F[14]; float x = lx(f, 55.65f); bx(w, f, x - .34f, x + .34f, -.40f, .1f, 51.62f, 52.12f, M_PAINT, {206, 206, 200}); bx(w, f, x - .29f, x + .29f, -.415f, -.39f, 51.68f, 52.06f, M_PAINT, {92, 94, 96}, 8); const Face& g = F[16]; x = lx(g, 51.35f); bx(w, g, x - .22f, x + .22f, -.12f, .1f, 51.62f, 51.86f, M_PAINT, {70, 72, 74}); const Face& h = F[12]; x = lx(h, 64.35f); bx(w, h, x - .11f, x + .11f, -.10f, .02f, 46.88f, 47.12f, M_PAINT, {60, 54, 54}, 8); }
    fireStair(w);
    // ---- ramp to the north door, straight up from the walk, black pipe rails
    { const float xa = 56.98f, xb = 58.75f, ya = -16.75f, yb = -22.0f, za = w.groundZ(57.8f, -16.4f) + .01f, zd = 46.72f; b.frame({0, 0, 0}); b.tint = {196, 192, 184}; b.quad({xb, ya, za}, {xa, ya, za}, {xa, yb, zd}, {xb, yb, zd}, M_CONCRETE); b.quad({xb, yb, zd}, {xa, yb, zd}, {xa, YNB + .02f, zd}, {xb, YNB + .02f, zd}, M_CONCRETE); b.box({xb, YNB, zd - .6f}, {59.0f, yb, zd}, M_CONCRETE, 8 | 16); b.box({xa - .45f, YNB, zd - .6f}, {xa, yb + .4f, zd}, M_CONCRETE, 8 | 16);
      b.tint = {206, 200, 188}; for (float x : {xa - .16f, xb}) { vec3 p{x, ya, za + .05f}, q{x, yb, zd + .06f}; const vec3 u{.16f, 0, 0}, d{0, 0, -.5f}; b.quad(p + u, p, q, q + u, M_LIMESTONE); b.quad(q + d, q, p, p + d, M_LIMESTONE); b.quad(p + u + d, p + u, q + u, q + u + d, M_LIMESTONE); b.quad(p + d, p, p + u, p + u + d, M_LIMESTONE); b.quad(p + d, p, q, q + d, M_LIMESTONE); b.quad(q + u + d, q + u, p + u, p + u + d, M_LIMESTONE); }
      b.tint = BLK; for (float x : {xa - .08f, xb + .08f}) { const float y0 = -15.9f, y1 = -22.6f; auto Zr = [&](float y) { return y > ya ? za : y < yb ? zd : mixf(za, zd, (ya - y) / (ya - yb)); }; std::vector<vec3> t, l; for (float y : {y0, ya, yb, y1}) { t.push_back({x, y, Zr(y) + .88f}); l.push_back({x, y, Zr(y) + .46f}); } b.tube(t, .024f, 7, M_IRON); b.tube(l, .020f, 6, M_IRON); std::vector<vec3> s; for (int k = 0; k <= 8; k++) { float a = PI * k / 8; s.push_back({x, y0 + .21f * std::sin(a), za + .67f + .21f * std::cos(a)}); } b.tube(s, .024f, 7, M_IRON); for (int k = 0; k <= 5; k++) { float y = mixf(ya + .25f, y1, k / 5.f); b.cyl({x, y, Zr(y) - .05f}, {x, y, Zr(y) + .88f}, .024f, .024f, 8, M_IRON); } }
      b.box({56.78f, -22.62f, zd - .1f}, {56.94f, -22.46f, zd + 1.12f}, M_IRON, 16); b.tint = {150, 150, 150}; b.box({56.80f, -22.46f, zd + .80f}, {56.92f, -22.44f, zd + .95f}, M_PAINT); b.tint = {}; }
}
void plants(World& w) {          // the beds that touch the house
    Rng g(1885); auto G = [&](float x, float y) { return w.groundZ(x, y); }; auto P = [&](const char* n, float x, float y, float s, Tint t = {}) { w.put(n, {x, y, G(x, y) - .02f}, g.f() * 6, 0, 0, t, s, g.f()); };
    for (int k = 0; k < 9; k++) P(k % 3 ? "shrub_loose" : "shrub_low", g.range(59.1f, 59.6f), -17.4f - k * .55f, g.range(.35f, .55f), {225, 214, 190}); for (int k = 0; k < 14; k++) P(k % 3 == 0 ? "shrub_low" : k % 3 == 1 ? "shrub_strap" : "shrub_twig0", k & 1 ? g.range(61.9f, 66.9f) : g.range(49.3f, 54.0f), YN + g.range(.5f, .95f), g.range(.3f, .5f));
    for (int k = 0; k < 9; k++) P(k % 3 == 1 ? "shrub_dome" : "shrub_loose", g.range(70.5f, 71.6f), -29.6f - k * .92f, g.range(.8f, 1.15f), {176, 196, 160}); for (int k = 0; k < 8; k++) P(k & 1 ? "shrub_low" : "shrub_loose", g.range(45.7f, 46.3f), YB - .4f - k * 1.0f, g.range(.35f, .5f), {190, 205, 160});
    for (int k = 0; k < 6; k++) P(k & 1 ? "shrub_low" : "shrub_dome", g.range(62.2f, 66.8f), YS - g.range(.4f, .7f), g.range(.35f, .5f), {190, 200, 170});
}
}
static Own reg({1084471}, build);
static Own regp({}, plants, 1);
