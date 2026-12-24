// What stands in Morningside Park: the Carl Schurz memorial on its terrace at 116th Street, Lafayette and Washington on their triangle, the Bear and Faun fountain, the waterfall
// that feeds the pond, courts, backstops and playgrounds. The bronzes are made by tools/blender/park_statues.py; forms and sizes after the photographs in the landmark report LP-2254.
#include "campus.h"
void parkPlayProtos(World& w); void parkHandball(World& w, vec3 a, vec3 b, float h);
namespace {
const Tint DG{128, 123, 116}, MG{176, 170, 160}, MB{236, 236, 230}, PALE{150, 190, 172};
struct Ring { float x, y, z; };
void rings(MeshBuilder& m, const std::vector<Ring>& r, Mat mt) { for (size_t k = 0; k + 1 < r.size(); k++) for (int s = 0; s < 4; s++) { static const float X[4] = {-1, 1, 1, -1}, Y[4] = {-1, -1, 1, 1}; auto V = [&](const Ring& q, int i) { return vec3{X[i & 3] * q.x, Y[i & 3] * q.y, q.z}; }; m.quad(V(r[k], s), V(r[k], s + 1), V(r[k + 1], s + 1), V(r[k + 1], s), mt); } auto& a = r.back(); m.quad({-a.x, -a.y, a.z}, {a.x, -a.y, a.z}, {a.x, a.y, a.z}, {-a.x, a.y, a.z}, mt); }
void solid(World& w, vec3 a, vec3 b, float h) { vec3 U{0, 0, h}; for (vec3 q : {a, b, b + U, a, b + U, a + U}) w.colTri.push_back(q); }
void lod(Proto& P, int l, MeshBuilder& m) { P.lod[l].v = std::move(m.v); P.lod[l].i = std::move(m.i); P.nlod = std::max(P.nlod, l + 1); for (auto& v : P.lod[l].v) P.radius = std::max(P.radius, length(v.p)); m = MeshBuilder(); }

void protos(World& w) {
    MeshBuilder m;
    { Proto P; P.name = "mp_green"; P.dist[0] = 22; P.dist[1] = 60; P.dist[2] = 300; for (int l = 0; l < 3; l++) { m.tint = PALE; const float L = 2.0f; for (float z : {.14f, .92f, 1.06f}) m.box({-L / 2, -.022f, z - .02f}, {L / 2, .022f, z + .02f}, M_PAINT, l ? 3 : 0); const int n = l == 2 ? 7 : 15; for (int k = 0; k < n; k++) { float x = -L / 2 + L * (k + .5f) / n, r = l == 2 ? .018f : .011f; m.box({x - r, -r * .8f, .14f}, {x + r, r * .8f, .92f}, M_PAINT, l == 2 ? 1 | 2 | 16 | 32 : 16 | 32); if (!l && k + 1 < n) m.tube({{x + .02f, 0, .94f}, {x + L / n / 2, 0, 1.02f}, {x + L / n - .02f, 0, .94f}}, .008f, 4, M_PAINT); } m.tint = {}; lod(P, l, m); } w.addProto(std::move(P)); }      // the light green railing of the terrace
    { Proto P; P.name = "mp_gpost"; P.collide = true; P.dist[0] = 30; P.dist[1] = 400; for (int l = 0; l < 2; l++) { m.tint = MG; if (l) rings(m, {{.24f, .24f, -.3f}, {.24f, .24f, 1.24f}}, M_GRANITE_PALE); else rings(m, {{.27f, .27f, -.3f}, {.27f, .27f, .14f}, {.24f, .24f, .18f}, {.24f, .24f, 1.12f}, {.27f, .27f, 1.15f}, {.27f, .27f, 1.24f}, {.18f, .18f, 1.31f}}, M_GRANITE_PALE); lod(P, l, m); } w.addProto(std::move(P)); }
    { Proto P; P.name = "mp_leafgate"; P.collide = true; P.dist[0] = 25; P.dist[1] = 80; P.dist[2] = 400; const float L = 1.72f, H = 2.55f; for (int l = 0; l < 3; l++) { for (float x : {0.f, L}) m.box({x - .032f, -.032f, .05f}, {x + .032f, .032f, H + .05f}, M_IRON); for (float z : {.18f, 1.10f, 2.28f}) m.box({0, -.012f, z - .028f}, {L, .012f, z + .028f}, M_IRON, 3); const int n = l == 2 ? 8 : 16; for (int k = 0; k < n; k++) { float x = L * (k + .5f) / n, r = l == 2 ? .018f : .0125f; m.box({x - r, -r, .08f}, {x + r, r, H - .02f}, M_IRON, l == 2 ? 16 | 32 : 16); if (!l) m.cyl({x, 0, H - .02f}, {x, 0, H + .16f}, .02f, .001f, 4, M_IRON, false); } lod(P, l, m); } w.addProto(std::move(P)); }      // one leaf of the gates at the stair heads
}

// ---- Carl Schurz: a curved bench of granite with a high back, the figure on a pedestal in front of a throne-like slab ----------------------
void schurz(World& w) {
    auto& m = w.st; const float zf = 41.02f; const vec2 C{318.5f, -105.72f}; const Mat GR = M_GRANITE_PALE; m.frame({C.x, C.y, zf}); const float A = 76 * PI / 180, gap = .185f; const int n = 22;      // gap: half the angle taken by the pedestal
    auto at = [](float r, float a, float z) { return vec3{r * std::cos(a), r * std::sin(a), z}; };
    for (int s = -1; s <= 1; s += 2) {
        static const vec2 pf[] = {{5.02f, 0}, {5.02f, .10f}, {5.12f, .14f}, {5.12f, .36f}, {4.98f, .39f}, {4.98f, .47f}, {5.46f, .49f}, {5.50f, .56f}, {5.52f, 1.24f}, {5.46f, 1.28f}, {5.46f, 1.36f}, {5.52f, 1.40f}, {6.10f, 1.40f}, {6.16f, 1.36f}, {6.16f, 1.28f}, {6.10f, 1.24f}, {6.10f, -.35f}};
        for (int k = 0; k < n; k++) { float a = s * mixf(gap, A, float(k) / n), b = s * mixf(gap, A, float(k + 1) / n); if (s < 0) std::swap(a, b); const int st = k / 4; float f = .93f + .12f * hashf(st, s + 7); for (size_t i = 0; i + 1 < sizeof pf / sizeof *pf; i++) { float d = i < 6 ? .92f : i > 14 ? .88f : 1.f; m.tint = {uint8_t(DG.r * f * d), uint8_t(DG.g * f * d), uint8_t(DG.b * f * d)}; float e = k % 4 == 0 ? .012f / 5.5f * 1 : 0; float a0 = a, b0 = b; if (k % 4 == 0) { if (s > 0) a0 += e; else b0 -= e; } m.quad(at(pf[i].x, b0, pf[i].y), at(pf[i].x, a0, pf[i].y), at(pf[i + 1].x, a0, pf[i + 1].y), at(pf[i + 1].x, b0, pf[i + 1].y), GR); }
            vec3 O{C.x, C.y, zf}; vec3 p = at(5.1f, a, 0) + O, q = at(5.1f, b, 0) + O; solid(w, q, p, .47f); vec3 p2 = at(5.5f, a, .4f) + O, q2 = at(5.5f, b, .4f) + O; solid(w, q2, p2, 1.f); vec3 p3 = at(6.12f, a, -.3f) + O, q3 = at(6.12f, b, -.3f) + O; solid(w, p3, q3, 1.7f); vec3 u0 = at(5.0f, a, .48f) + O, u1 = at(5.0f, b, .48f) + O, u2 = at(5.5f, b, .48f) + O, u3 = at(5.5f, a, .48f) + O; for (vec3 t : {u0, u3, u2, u0, u2, u1}) w.colTri.push_back(t); }
        { m.tint = {uint8_t(DG.r * .8f), uint8_t(DG.g * .8f), uint8_t(DG.b * .8f)}; std::vector<vec3> j; for (int k = 0; k <= n; k++) if (k % 4 == 0) { float a = s * mixf(gap, A, float(k) / n); m.quad(at(5.515f, a + .0012f, .5f), at(5.515f, a - .0012f, .5f), at(5.523f, a - .0012f, 1.25f), at(5.523f, a + .0012f, 1.25f), M_CONCRETE); } }
        // the back sweeps up to the slab behind the figure
        const float e0 = gap, e1 = gap + .09f; for (int k = 0; k < 6; k++) { auto H = [&](float t) { float q = 1 - t; return 1.40f + .5f * (1 - std::sqrt(std::max(0.f, 1 - q * q))); }; float t0 = k / 6.f, t1 = (k + 1) / 6.f, a = s * mixf(e0, e1, t0), b = s * mixf(e0, e1, t1), za = H(t0), zb = H(t1); if (s < 0) { std::swap(a, b); std::swap(za, zb); } m.tint = DG; m.quad(at(5.55f, b, 1.38f), at(5.55f, a, 1.38f), at(5.55f, a, za), at(5.55f, b, zb), GR); m.quad(at(6.10f, a, 1.38f), at(6.10f, b, 1.38f), at(6.10f, b, zb), at(6.10f, a, za), GR); m.quad(at(5.55f, a, za), at(6.10f, a, za), at(6.10f, b, zb), at(5.55f, b, zb), GR); }
        // end block of the bench
        float a = s * (A + .035f); vec3 e = at(5.56f, a, 0); m.frame({C.x + e.x, C.y + e.y, zf}, a); m.tint = DG; rings(m, {{.62f, .20f, -.35f}, {.62f, .20f, 1.42f}, {.58f, .16f, 1.46f}}, GR); m.frame({C.x, C.y, zf}); }
    // pedestal and slab, seen from the west: local x to the viewer's right (south), y away from the viewer
    const vec3 O{C.x + 4.98f, C.y, zf}; m.frame(O, -PI / 2); m.tint = DG; auto shade = [&](float f) { m.tint = {uint8_t(DG.r * f), uint8_t(DG.g * f), uint8_t(DG.b * f)}; };
    shade(.96f); m.box({-.76f, -.74f, 0}, {.76f, .62f, .55f}, GR, 16); shade(1.02f); m.box({-.70f, -.68f, .55f}, {.70f, .55f, 1.98f}, GR, 48); shade(1.05f); m.box({-.74f, -.72f, 1.98f}, {.74f, .55f, 2.05f}, GR); shade(1.f); m.box({-.72f, -.70f, 2.05f}, {.72f, .55f, 2.12f}, GR, 16);
    shade(.97f); m.box({-1.14f, .52f, 0}, {1.14f, 1.14f, 3.42f}, GR, 48); for (int s = -1; s <= 1; s += 2) { shade(s > 0 ? 1.03f : .95f); m.box({s > 0 ? .76f : -1.14f, .06f, 0}, {s > 0 ? 1.14f : -.76f, .52f, 3.42f}, GR, 48); } shade(1.04f); m.box({-1.17f, .03f, 3.42f}, {-.74f, .55f, 3.52f}, GR); m.box({.74f, .03f, 3.42f}, {1.17f, .55f, 3.52f}, GR); m.box({-1.17f, .50f, 3.42f}, {1.17f, 1.17f, 3.52f}, GR); shade(.7f); for (float z : {1.05f, 2.12f}) m.box({-1.143f, .058f, z}, {1.143f, 1.143f, z + .006f}, M_CONCRETE, 48); m.tint = {};
    w.put("mp_schurz", O + vec3{-.0f, 0, 2.02f}, -PI / 2, 0, 0, {}, 1.06f, .5f); w.put("mp_relief", O + vec3{-.66f, 0, 1.27f}, -PI / 2, 0, 0, {}, 1.f, .5f);
    { vec3 a = O + vec3{-.76f, .76f, 0}, b = O + vec3{-.76f, -.76f, 0}, c = O + vec3{.6f, -1.14f, 0}, d = O + vec3{.6f, 1.14f, 0}; solid(w, a, b, 2.1f); solid(w, b, c, 2.1f); solid(w, c, d, 2.1f); solid(w, d, a, 2.1f); }
    m.frame({0, 0, 0});
    // two steps up from the Drive
    for (int k = 0; k < 2; k++) for (int j = 0; j < 8; j++) { float y0 = -112.9f + 16.9f * j / 8, y1 = y0 + 16.9f / 8 - .012f, f = .92f + .12f * hashf(j, k + 40); m.tint = {uint8_t(150 * f), uint8_t(144 * f), uint8_t(136 * f)}; m.box({308.55f + .36f * k, y0, 40.4f}, {309.35f + .02f * k, y1, 40.87f + .15f * k}, GR, 16); }
    m.tint = {};
    // light green railing between granite posts along the straight sides
    auto run = [&](vec2 a, vec2 b, bool first, bool last) { vec2 d = b - a; float L = length(d), yaw = std::atan2(d.y, d.x); d = d * (1 / L); int n = std::max(1, int(L / 2.35f + .5f)); for (int k = 0; k <= n; k++) { vec2 q = a + d * (L * k / n); if ((k || first) && (k < n || last)) w.put("mp_gpost", {q.x, q.y, zf}, yaw, 0, 0, {}, 1, .5f); if (k == n) break; vec2 c = a + d * (L * (k + .5f) / n); w.put("mp_green", {c.x, c.y, zf}, yaw, (L / n - .46f - 2.0f) / 2, 0, {}, 1, .5f); } solid(w, {a.x, a.y, zf - .1f}, {b.x, b.y, zf - .1f}, 1.3f); };
    run({309.3f, -95.98f}, {312.8f, -96.05f}, true, true); run({312.8f, -96.05f}, {312.8f, -98.15f}, false, true); run({312.8f, -98.15f}, {319.5f, -98.05f}, false, true); run({319.62f, -112.4f}, {319.6f, -113.6f}, false, true);
    // gates of the stairs, folded back
    for (int s = -1; s <= 1; s += 2) { float x = 316.35f + s * 3.55f; for (int k = 0; k < 2; k++) w.put("mp_leafgate", {x - s * .10f * k, -113.35f - .02f * k, zf}, -PI / 2 + s * (.03f + .05f * k), 0, 0, {}, 1, .5f); }
}

// ---- Lafayette and Washington, 1900: white marble on two steps of granite, on the triangle at 114th Street ---------------------------------
void lafayette(World& w) {
    auto& m = w.st; const vec2 c{526.f, -291.f}; const float z = w.groundZ(c.x, c.y), yaw = PI * .02f; m.frame({c.x, c.y, z}, yaw); m.tint = {150, 145, 138}; rings(m, {{2.30f, 1.62f, -.3f}, {2.30f, 1.62f, .28f}, {2.27f, 1.59f, .30f}}, M_GRANITE_PALE); m.tint = {158, 153, 145}; rings(m, {{1.92f, 1.26f, .30f}, {1.92f, 1.26f, .60f}, {1.89f, 1.23f, .62f}}, M_GRANITE_PALE);
    m.tint = MB; auto oct = [&](const std::vector<vec3>& pr) { for (size_t k = 0; k + 1 < pr.size(); k++) for (int s = 0; s < 8; s++) { auto V = [&](vec3 q, int i) { const float e = .22f; static const float X[8] = {-1, 1, 1, 1, 1, -1, -1, -1}, Y[8] = {-1, -1, -1, 1, 1, 1, 1, -1}; static const float U[8] = {1, -1, 0, 0, -1, 1, 0, 0}, W_[8] = {0, 0, 1, -1, 0, 0, -1, 1}; i &= 7; return vec3{X[i] * q.x + U[i] * e, Y[i] * q.y + W_[i] * e, q.z}; }; m.quad(V(pr[k], s), V(pr[k], s + 1), V(pr[k + 1], s + 1), V(pr[k + 1], s), M_MARBLE); } auto q = pr.back(); m.quad({-q.x, -q.y, q.z}, {q.x, -q.y, q.z}, {q.x, q.y, q.z}, {-q.x, q.y, q.z}, M_MARBLE); };
    oct({{1.62f, 1.06f, .62f}, {1.62f, 1.06f, .84f}, {1.58f, 1.02f, .90f}, {1.50f, .94f, .94f}, {1.42f, .86f, 1.04f}, {1.38f, .82f, 1.10f}, {1.36f, .80f, 2.22f}, {1.40f, .84f, 2.26f}, {1.42f, .86f, 2.32f}, {1.54f, .98f, 2.40f}, {1.60f, 1.04f, 2.44f}, {1.60f, 1.04f, 2.56f}, {1.54f, .98f, 2.62f}, {1.44f, .90f, 2.70f}, {1.42f, .88f, 2.72f}});
    m.tint = {210, 210, 204}; for (int s = -1; s <= 1; s += 2) { float y = s * .815f; for (float x : {-1.02f, 1.02f}) m.box({x - .012f, std::min(y, y + s * .012f), 1.28f}, {x + .012f, std::max(y, y + s * .012f), 2.06f}, M_MARBLE); for (float zz : {1.28f, 2.06f}) m.box({-1.03f, std::min(y, y + s * .012f), zz - .012f}, {1.03f, std::max(y, y + s * .012f), zz + .012f}, M_MARBLE); }
    m.tint = {}; m.frame({0, 0, 0}); w.put("mp_lafayette", {c.x, c.y, z + 2.70f}, yaw, 0, 0, {}, 1.02f, .5f); float hx = 2.3f, hy = 1.62f; vec3 q[4] = {{c.x - hx, c.y - hy, z}, {c.x + hx, c.y - hy, z}, {c.x + hx, c.y + hy, z}, {c.x - hx, c.y + hy, z}}; for (int k = 0; k < 4; k++) solid(w, q[k], q[(k + 1) & 3], 2.5f);
}

// ---- Bear and Faun: the bronze stands on boulders behind a little basin of fieldstone ----------------------------------------------------
void fountain(World& w) {
    const vec2 c{443.4f, -259.0f}, d = normalize(vec2{1.8f, -1.5f}); const float z = w.groundZ(c.x + d.x * 1.2f, c.y + d.y * 1.2f), yaw = std::atan2(d.y, d.x) + PI / 2; auto& m = w.st; Rng g(1914);
    w.put("mp_bear", {c.x, c.y, z + .30f}, yaw, 0, 0, {}, 1.12f, .5f); for (int k = 0; k < 11; k++) { float a = yaw + 2 * PI * k / 11, r = (k % 2 ? 1.18f : 1.30f); w.put("rk_block" + std::to_string(g.i(6)), {c.x + r * std::cos(a), c.y + r * std::sin(a) * .9f, z + g.range(-.02f, .10f)}, a + g.range(-.5f, .5f) + PI / 2, 0, 0, {uint8_t(200 + g.i(40)), 226, 222}, g.range(.62f, .85f), g.f()); }
    m.frame({c.x + d.x * 1.72f, c.y + d.y * 1.72f, z}, yaw); m.tint = {150, 146, 140}; m.lathe({{.62f, -.1f}, {.62f, .34f}, {.60f, .38f}, {.48f, .38f}, {.46f, .34f}, {.42f, .24f}, {0, .22f}}, 24, {0, 0, 0}, M_GRANITE_PALE); m.tint = {40, 50, 44}; std::vector<vec3> p; for (int k = 0; k < 24; k++) p.push_back({.455f * std::cos(2 * PI * k / 24), .455f * std::sin(2 * PI * k / 24), .315f}); m.poly(p, M_WATER); m.tint = {}; m.frame({0, 0, 0}); solid(w, {c.x + d.x * 1.7f - d.y * .6f, c.y + d.y * 1.7f + d.x * .6f, z}, {c.x + d.x * 1.7f + d.y * .6f, c.y + d.y * 1.7f - d.x * .6f, z}, .4f);
}

// ---- the waterfall of 1989: a thin sheet over the ledges at the western end of the pond -----------------------------------------------------
void waterfall(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); const vec2 top{415.6f, -300.9f}, foot{425.6f, -303.4f}, d = normalize(foot - top), s{-d.y, d.x}; const float zp = 9.16f; Rng g(114); std::vector<vec3> c; float z0 = std::max(w.groundZ(top.x, top.y) + .10f, zp + 4.2f);
    // stepped rock of its own, so that the water has ledges to fall from
    static const float D[] = {0, 1.6f, 1.9f, 3.0f, 3.25f, 4.7f, 4.95f, 6.3f, 6.5f, 8.2f, 9.8f}, Z[] = {1, .97f, .72f, .69f, .47f, .43f, .23f, .19f, .04f, .0f, -.02f}; for (size_t k = 0; k < sizeof D / sizeof *D; k++) { vec2 q = top + d * D[k]; c.push_back({q.x, q.y, mixf(zp, z0, Z[k])}); }
    Proto Q; Q.name = "mp_fall"; Q.nlod = 1; Q.dist[0] = 180; Q.shadow = false; Q.leafy = true; Q.veil = true; Q.radius = 7; MeshBuilder b; b.tint = {255, 255, 255}; const vec3 O = c[4];      // falling water of the plaza's fountain (shaders/fountain.glsl), three loose sheets one behind another; turned off in winter
    for (size_t k = 0; k + 1 < c.size(); k++) { float w0 = .50f + .06f * k, w1 = .50f + .06f * (k + 1); const float H = c[k].z - c[k + 1].z; vec3 S{s.x, s.y, 0}, D3{d.x, d.y, 0}; if (H < .5f) { m.tint = {60, 70, 64}; for (int i = 0; i < 4; i++) { float u = -1 + i * .5f, v = u + .5f; auto R = [&](float t, bool e) { return (e ? c[k + 1] + S * (t * w1) : c[k] + S * (t * w0)) + vec3{0, 0, -.03f * t * t}; }; m.quad(R(u, false), R(u, true), R(v, true), R(v, false), M_WATER); } continue; }
        for (int L = 0; L < 3; L++) { const int nx = 10, nz = 6; uint32_t i0 = uint32_t(b.v.size()); for (int j = 0; j <= nz; j++) for (int i = 0; i <= nx; i++) { float u = -1 + 2.f * i / nx, t = float(j) / nz, dz = -H * t, q = std::sqrt(t); vec3 P = c[k] + S * (u * mixf(w0, w1, t) * (.94f + .05f * L)) + D3 * (length(vec2{c[k + 1].x - c[k].x, c[k + 1].y - c[k].y}) * q + .05f * L + .05f * std::sin(u * 7 + L * 2 + float(k)) * q) + vec3{0, 0, dz + .02f}; uint32_t v = b.vert(P - O, normalize(D3 + vec3{0, 0, .3f}), (u * w0 + 7 * L + 13 * float(k)) * 2.6f, .12f + -dz * .26f, M_FWATER); b.v[v].ex[0] = 32; }
            for (int j = 0; j < nz; j++) for (int i = 0; i < nx; i++) { uint32_t a = i0 + j * (nx + 1) + i, e = a + nx + 1; b.i.insert(b.i.end(), {a, e, e + 1, a, e + 1, a + 1}); } } }
    Q.lod[0].v = std::move(b.v); Q.lod[0].i = std::move(b.i); w.addProto(std::move(Q)); w.put("mp_fall", O, 0, 0, 0, {}, 1, .4f);
    for (size_t k = 0; k + 1 < c.size(); k += 1) for (int e = -1; e <= 1; e++) { if (e == 0 && c[k].z - c[k + 1].z < .5f) continue; float sc = g.range(.8f, 1.25f), off = e * (.75f + .07f * k + .35f * sc); vec3 q = mix(c[k], c[k + 1], e ? g.f() : .35f); w.put("rk_block" + std::to_string(g.i(6)), {q.x + s.x * off, q.y + s.y * off, q.z - .14f * sc + (e ? g.range(-.05f, .16f) : -.30f)}, std::atan2(d.y, d.x) + PI / 2 + g.range(-.5f, .5f), 0, 0, {uint8_t(196 + g.i(40)), 214, 210}, sc, g.f()); }
    m.tint = {};
}

// ---- courts, ball fields and playgrounds ------------------------------------------------------------------------------------------------------
void play(World& w) {
    parkPlayProtos(w); auto put = [&](const char* n, float x, float y, float yaw, Tint t = {}) { w.put(n, {x, y, w.groundZ(x, y)}, yaw, 0, 0, t, 1, .5f); };
    put("pk_hoop", 483.0f, -376.6f, PI / 2); put("pk_hoop", 501.4f, -376.4f, -PI / 2);      // full court by Morningside Avenue
    for (float x : {367.6f, 378.6f}) { put("pk_hoop", x, 122.4f, 0); put("pk_hoop", x, 100.6f, PI); put("pk_hoop", x, 98.6f, 0); put("pk_hoop", x, 77.4f, PI); }      // four half-size courts at 119th Street
    for (float x : {363.8f, 371.7f}) for (float y : {352.4f}) { float z = w.groundZ(x, y); parkHandball(w, {x - 3.1f, y, z}, {x + 3.1f, y, z}, 4.9f); }
    // backstops of the two ball fields: high chain-link wings behind the plate
    auto fence = [&](vec2 a, vec2 b, int rows) { vec2 d = b - a; float L = length(d), yaw = std::atan2(d.y, d.x); int n = std::max(1, int(L / 3 + .5f)); for (int k = 0; k < n; k++) { vec2 q = a + d * ((k + .5f) / n); float z = w.groundZ(q.x, q.y); for (int r = 0; r < rows; r++) { w.put("rp_chain", {q.x, q.y, z + 3.f * r}, yaw, 0, 0, {}, 1, .5f); w.put("rp_chainpost", {q.x, q.y, z + 3.f * r}, yaw, 0, 0, {}, 1, .5f); } solid(w, {a.x + d.x * k / n, a.y + d.y * k / n, z - .1f}, {a.x + d.x * (k + 1) / n, a.y + d.y * (k + 1) / n, z - .1f}, 3.f); } };
    fence({431.2f, -438.6f}, {436.0f, -432.2f}, 2); fence({436.0f, -432.2f}, {444.5f, -432.6f}, 2); fence({429.4f, -446.4f}, {431.2f, -438.6f}, 2); fence({503.6f, -386.6f}, {511.2f, -393.4f}, 2); fence({511.2f, -393.4f}, {511.0f, -401.5f}, 2); fence({495.4f, -386.2f}, {503.6f, -386.6f}, 2);
    // playgrounds: at 117th Street two round places, at 123rd the long one, at 111th a small one
    put("pk_tower0", 373.4f, -52.0f, .35f); put("pk_swing", 379.4f, -44.4f, -.75f); put("pk_spring", 369.0f, -45.0f, .8f); put("pk_spring", 370.8f, -43.6f, 2.0f); put("pk_tower1", 376.0f, -74.4f, -.4f);
    put("pk_tower1", 318.6f, 424.5f, .2f); put("pk_swing", 319.2f, 408.8f, PI / 2 + .1f); put("pk_swing", 321.4f, 394.4f, PI / 2 + .1f); put("pk_spring", 335.5f, 428.6f, .5f); put("pk_spring", 338.4f, 429.4f, 1.4f); put("pk_tower0", 337.6f, 394.8f, 0); put("pk_tower0", 473.6f, -531.4f, .1f); put("pk_spring", 479.4f, -528.0f, .9f);
}
void build(World& w) { if (w.terrain.parkM.z.empty()) return; protos(w); schurz(w); lafayette(w); fountain(w); waterfall(w); play(w); }
Own reg({}, build, 1);
}
