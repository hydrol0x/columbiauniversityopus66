// The sunken court round the apse of St Paul's Chapel, towards Amsterdam Avenue at 118th Street: two flights down beside the
// church, a round walk behind a curved stone seat, two lawns, the street gate between urn piers, and Avery's granite podium.
// Plan from the leaf-off aerial, levels from the 2017 lidar (walk 43.4, lawns 43.1 to 42.8, seat 44.2, podium 46.3, pavement
// 41.9), checked in seconds 960 and 968 of the walk, where the church is seen standing on its crypt storey.
#include "campus.h"
#include <array>
namespace {
const vec2 AC{103.2f, -.20f}; const float ZW = 43.4f, ZS = 44.2f, YN = 10.75f, YS = -12.1f, XE = 117.75f, PY = 14.25f, PZ = 46.3f, WY = -.05f;
const Tint PINK{206, 184, 176}, PALE{226, 216, 206};
// inner edge of the curved seat: distance east of the origin at height y of the plan, the same north and south of the axis
float seat(float y) { static const float D[] = {1.9f, 2.9f, 4.2f, 5.4f, 6.6f, 9.4f, 15.f}, X[] = {112.0f, 111.7f, 111.0f, 110.1f, 109.5f, 109.3f, 109.1f}; float d = std::fabs(y - WY); int k = 1; while (k < 6 && d > D[k]) k++; return mixf(X[k - 1], X[k], clampf((d - D[k - 1]) / (D[k] - D[k - 1]), 0, 1)); }
const float SW = 1.15f;            // width of the seat and the strip behind it
std::vector<std::array<vec3, 4>> upright;      // upright faces between the levels, found while the ground is laid and drawn with the stonework
void face(vec2 a, vec2 b, float z0, float z1) { if (z1 - z0 > .01f) upright.push_back({vec3{a.x, a.y, z0}, vec3{b.x, b.y, z0}, vec3{b.x, b.y, z1}, vec3{a.x, a.y, z1}}); }
void quad(std::vector<SurfTri>& v, vec3 a, vec3 b, vec3 c, vec3 d) { v.push_back({a, b, c}); v.push_back({a, c, d}); }
// what remains of triangle t outside the rectangle
void outside(const SurfTri& t, vec4 r, std::vector<SurfTri>& o) {
    if (std::max({t.a.x, t.b.x, t.c.x}) <= r.x || std::min({t.a.x, t.b.x, t.c.x}) >= r.z || std::max({t.a.y, t.b.y, t.c.y}) <= r.y || std::min({t.a.y, t.b.y, t.c.y}) >= r.w) { o.push_back(t); return; }
    std::vector<vec3> p{t.a, t.b, t.c}; const vec3 pl[4] = {{-1, 0, -r.x}, {1, 0, r.z}, {0, -1, -r.y}, {0, 1, r.w}};      // outside: n.p > c
    for (auto& e : pl) { std::vector<vec3> in, out; for (size_t k = 0; k < p.size(); k++) { vec3 a = p[k], b = p[(k + 1) % p.size()]; float da = a.x * e.x + a.y * e.y - e.z, db = b.x * e.x + b.y * e.y - e.z; (da > 0 ? out : in).push_back(a); if ((da > 0) != (db > 0)) { vec3 x = mix(a, b, da / (da - db)); in.push_back(x); out.push_back(x); } }
        for (size_t k = 1; k + 1 < out.size(); k++) if (length(cross(out[k] - out[0], out[k + 1] - out[0])) > 1e-4f) o.push_back({out[0], out[k], out[k + 1]}); p.swap(in); if (p.size() < 3) return; }
}
const int NS = 13; const float TR = .32f;
// The southern flight, from lidar points beside the church and seconds 940 to 944: it starts at x 100.6 and is as deep as the bed leaves it.
const float FX = 100.6f, FT = .455f, FY = -11.0f; float bedz(float x) { return x < 101.5f ? mixf(45.36f, 44.93f, clampf((x - 99.6f) / 1.9f, 0, 1)) : x < 103 ? mixf(44.93f, 44.66f, (x - 101.5f) / 1.5f) : x < 104.5f ? mixf(44.66f, 44.42f, (x - 103) / 1.5f) : mixf(44.42f, 43.66f, clampf((x - 104.5f) / 4.f, 0, 1)); }
}
// called while the world loads, before the walkable surface is indexed
void apseCourtGround(World& w) {
    float zn = w.groundZ(102.6f, 9.6f), zs = w.groundZ(102.8f, -10.f); if (zn < 45 || zs < 45) return; upright.clear();
    for (auto& kv : w.ground) { const std::string& s = kv.first; if (s == "sidewalk" || s == "road" || s == "curb" || s == "yard" || s == "paint" || s == "crosswalk") continue; for (vec4 r : {vec4{95.9f, -8.3f, 103.2f, 8.1f}, vec4{99.6f, YS - 1.5f, 103.f, FY}, vec4{FX, FY, 103.f, -8.2f}, vec4{103.f, YS - 1.5f, 118.6f, YN}, vec4{102.f, YN, 118.6f, PY}}) { std::vector<SurfTri> o; for (auto& t : kv.second) outside(t, r, o); kv.second.swap(o); } }
    { std::vector<vec3> c; for (size_t k = 0; k + 3 < w.curbFaces.size(); k += 4) { vec3 m = (w.curbFaces[k] + w.curbFaces[k + 2]) * .5f; if (m.x > 103 && m.x < 118.7f && m.y > YS - 1.5f && m.y < PY && w.curbFaces[k + 2].z > 44.5f) continue; c.insert(c.end(), w.curbFaces.begin() + long(k), w.curbFaces.begin() + long(k) + 4); } w.curbFaces.swap(c); }
    auto &P = w.ground["chapelwalk"], &G = w.ground["granite"], &V = w.ground["lawn"], &I = w.ground["ivy"];
    // flights: NS risers each, from the campus paving down to the walk
    for (int s : {1, -1}) { float top = s > 0 ? zn : zs, y0 = s > 0 ? 4.5f : FY, y1 = s > 0 ? YN : -4.9f, h = (top - ZW) / NS, X = s > 0 ? 103 : FX, T = s > 0 ? TR : FT; for (int k = 0; k < NS; k++) face({X + k * T, y0}, {X + k * T, y1}, top - (k + 1) * h - .01f, top - k * h); for (int k = 0; k < NS - 1; k++) { float x = X + k * T, z = top - (k + 1) * h; quad(P, {x, y0, z}, {x + T, y0, z}, {x + T, y1, z}, {x, y1, z}); } }
    quad(P, {FX + (NS - 1) * FT, FY, ZW}, {103 + (NS - 1) * TR, FY, ZW}, {103 + (NS - 1) * TR, -4.9f, ZW}, {FX + (NS - 1) * FT, -4.9f, ZW}); for (int k = 0; k < 16; k++) { float a = mixf(99.6f, 107.1f, k / 16.f), c = mixf(99.6f, 107.1f, (k + 1) / 16.f); quad(w.ground["mulch"], {a, YS - 1.5f, bedz(a)}, {c, YS - 1.5f, bedz(c)}, {c, FY - .05f, bedz(c)}, {a, FY - .05f, bedz(a)}); }
    // round walk in rows, the seat's top beside it, then the lawn
    const float x0 = 103 + (NS - 1) * TR; std::vector<float> Y; for (float y = YS; y < PY - .3f; y += .55f) Y.push_back(y); Y.push_back(YN); Y.push_back(PY); std::sort(Y.begin(), Y.end());
    for (size_t k = 0; k + 1 < Y.size(); k++) { float a = Y[k], b = Y[k + 1]; if (b - a < .02f) continue; float xa = a >= YN - .01f ? 107.f : x0; auto L = [&](float x, float y) { return mixf(43.12f, 42.82f, clampf((x - 111) / 5, 0, 1)); };
        quad(P, {xa, a, ZW}, {seat(a), a, ZW}, {seat(b), b, ZW}, {xa, b, ZW}); const float hw = 1.85f; if (b > WY - hw && a < WY + hw) continue;
        quad(P, {seat(a), a, ZS}, {seat(a) + SW, a, ZS}, {seat(b) + SW, b, ZS}, {seat(b), b, ZS}); face({seat(a) + SW, a}, {seat(b) + SW, b}, 42.8f, ZS); const float g[4] = {0, .33f, .66f, 1}; for (int i = 0; i < 3; i++) { auto X = [&](float y, float u) { return mixf(seat(y) + SW, XE, u); }; float p = X(a, g[i]), q = X(a, g[i + 1]), r = X(b, g[i + 1]), t = X(b, g[i]); quad(V, {p, a, L(p, a)}, {q, a, L(q, a)}, {r, b, L(r, b)}, {t, b, L(t, b)}); } }
    // steps down to the street gate
    { const int n = 10; const float a = 112.0f, b = 117.2f, z1 = w.groundZ(118.5f, WY) + .02f; for (int k = 0; k < n; k++) { float u = mixf(a, b, float(k) / n), v = k == n - 1 ? 118.05f : mixf(a, b, float(k + 1) / n), z = mixf(ZW, z1, float(k + 1) / n); face({u, WY - 2.4f}, {u, WY + 2.4f}, z - .01f, mixf(ZW, z1, float(k) / n)); quad(P, {u, WY - 2.4f, z}, {v, WY - 2.4f, z}, {v, WY + 2.4f, z}, {u, WY + 2.4f, z}); } }
    face({102.03f, YN}, {102.03f, PY}, 42.5f, w.groundZ(101.8f, 12.5f));
    quad(w.ground["concrete"], {95.85f, 7.8f, zn}, {103.f, 7.8f, zn}, {103.f, 8.12f, zn}, {95.85f, 8.12f, zn});
    // areaway along Avery's podium, 42.6 at the west end; the podium itself; planted ledge under the stairs to Revson Plaza
    quad(P, {102, YN, 42.6f}, {104.5f, YN, 42.6f}, {104.5f, PY, 42.6f}, {102, PY, 42.6f}); quad(P, {104.5f, YN, 42.6f}, {107, YN, ZW}, {107, PY, ZW}, {104.5f, PY, 42.6f});
    quad(G, {100.2f, PY, PZ}, {118.1f, PY, PZ}, {118.1f, 17.3f, PZ}, {100.2f, 17.3f, PZ}); quad(I, {107.1f, YS - 1.5f, bedz(107.1f)}, {109.f, YS - 1.5f, 43.66f}, {109.f, YS, 43.66f}, {107.1f, YS, bedz(107.1f)}); quad(I, {109.f, YS - 1.5f, 43.66f}, {XE, YS - 1.5f, 43.3f}, {XE, YS, 43.3f}, {109.f, YS, 43.66f});
    // the lamp, the litter bin and the trees of the old layout follow the new plan
    for (auto& kv : w.feat.o) if (kv.first == "points") for (auto& q : kv.second.a) { auto at = [&](float x, float y) { return std::fabs(q["x"].f() - x) < .1f && std::fabs(q["y"].f() - y) < .1f; }; auto to = [&](float x, float y) { for (auto& e : q.o) { if (e.first == "x") e.second.n = x; if (e.first == "y") e.second.n = y; } }; if (at(104, 12)) to(110.6f, 8.4f); else if (at(103, 14)) to(100.8f, 12.6f); }
    w.trees.erase(std::remove_if(w.trees.begin(), w.trees.end(), [](const Tree& t) { return t.p.x > 108 && t.p.x < 117 && t.p.y > -9 && t.p.y < 11; }), w.trees.end());
    for (vec3 t : {vec3{113.4f, 8.3f, 4}, vec3{113.0f, -7.6f, 4}}) w.trees.push_back({{t.x, t.y, 42.9f}, t.z * .0254f, "Yoshino Cherry"});      // low crowns to 47.3 in the lidar
}
// stone, iron and planting of the court; called with the church
void apseCourt(World& w) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); const Mat G = M_GRANITE; auto wall = [&](vec2 a, vec2 c) { vec3 A{a.x, a.y, 41}, B{c.x, c.y, 41}, U{0, 0, 7}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q); };
    b.tint = {206, 190, 174}; for (auto& f : upright) b.quad(f[0], f[1], f[2], f[3], M_CONCRETE);
    // curved seat: moulded face and pale coping towards the walk
    for (int s : {1, -1}) { std::vector<vec2> p; for (float d = 1.9f; d < (s > 0 ? 14.3f : 12.1f); d += .5f) p.push_back({seat(WY + s * d), WY + s * d}); p.push_back({seat(s > 0 ? PY : YS), s > 0 ? PY : YS});
        for (size_t k = 0; k + 1 < p.size(); k++) { vec2 a = p[k], c = p[k + 1], d = normalize(c - a), n{s > 0 ? d.y : -d.y, s > 0 ? -d.x : d.x}; auto q = [&](float u0, float z0, float u1, float z1, Tint t) { b.tint = t; vec3 A{a.x + n.x * u0, a.y + n.y * u0, z0}, B{c.x + n.x * u0, c.y + n.y * u0, z0}, C{c.x + n.x * u1, c.y + n.y * u1, z1}, D{a.x + n.x * u1, a.y + n.y * u1, z1}; if (s > 0) b.quad(B, A, D, C, G); else b.quad(A, B, C, D, G); };
            q(-.02f, ZW - .1f, -.02f, ZW + .30f, PINK); q(-.02f, ZW + .30f, -.14f, ZW + .34f, PALE); q(-.14f, ZW + .34f, -.14f, ZW + .44f, PALE); q(-.14f, ZW + .44f, .24f, ZW + .46f, PALE); q(.24f, ZW + .46f, .24f, ZS + .03f, {150, 140, 134}); q(.24f, ZS + .03f, .42f, ZS + .03f, PALE); }
        b.tint = PALE; float x = seat(WY + s * 1.9f), y = WY + s * 1.9f; b.box({x - .14f, std::min(y, y + s * .3f), ZW - .4f}, {x + 1.2f, std::max(y, y + s * .3f), ZS + .06f}, G, 16);
        b.tint = PALE; float ya = WY + s * 1.85f, yb = WY + s * 2.1f; b.box({x + 1.2f, std::min(ya, yb), 41.6f}, {116.7f, std::max(ya, yb), 43.36f}, G, 16); }
    // cheek walls of the two flights and the pipe rails on them
    for (int s : {1, -1}) { float top = w.groundZ(102.6f, s > 0 ? 9.6f : -10.f), y0 = s > 0 ? YN : FY - .30f, y1 = y0 + .30f, X = s > 0 ? 103 : FX, T = s > 0 ? TR : FT, xb = s > 0 ? 102 : 99.95f, xe = X + (NS - 1) * T + .3f; b.tint = PINK; auto z = [&](float x) { return mixf(top, ZW, clampf((x - X) / (NS * T), 0, 1)) + .16f; };
        vec3 a{xb, y0, 42.4f}, c{xe, y0, 42.4f}, d{xe, y0, z(xe)}, e{X, y0, z(X)}, f{xb, y0, z(xb)}; vec3 o{0, y1 - y0, 0}; b.quad(a, c, d, e, G); b.quad(a, e, f, f, G); b.quad(c + o, a + o, e + o, d + o, G); b.quad(a + o, f + o, f + o, e + o, G); b.tint = PALE; b.quad(e, d, d + o, e + o, G); b.quad(f, e, e + o, f + o, G); b.quad(c, c + o, d + o, d, G); b.tint = PINK; b.quad(a + o, a, f, f + o, G);
        if (s > 0) { b.tint = {190, 186, 178}; float y = y0 + .15f; std::vector<vec3> r{{102.5f, y, z(102.5f) + .80f}, {103, y, z(103) + .80f}, {xe - .1f, y, z(xe) + .80f}}; b.tube(r, .024f, 7, M_SASH); for (float x : {102.6f, 104.f, 105.4f, xe - .15f}) b.tube({{x, y, z(x)}, {x, y, z(x) + .80f}}, .016f, 6, M_SASH); }
        if (s < 0) { const float y = y0 + .15f; const vec3 p0{FX - .55f, y + .32f, top + .95f}, p1{FX + .35f, y, top + .98f}, p2{xe - .1f, y, z(xe) + .85f}; b.tint = {34, 36, 36}; b.tube({p0 + vec3{-.12f, .04f, -.10f}, p0 + vec3{-.10f, .03f, 0}, p0, p1, p2, p2 + vec3{.12f, 0, -.05f}}, .025f, 7, M_IRON); b.tint = {96, 168, 128}; b.tube({{p0.x, p0.y, top - .02f}, p0}, .022f, 7, M_PAINT); for (float u : {0.f, .34f, .67f, .97f}) { const vec3 q = mix(p1, p2, u); b.tube({{q.x, y, z(q.x) - .02f}, q}, .022f, 7, M_PAINT); } b.tint = {}; }      // black handrail on posts painted green (942, 944)
        wall({xb, y0}, {xe, y0}); }
    // rail at the head of the areaway
    { b.tint = {52, 54, 54}; float z = w.groundZ(101.8f, 12.5f); for (float h : {.50f, .98f}) b.tube({{101.9f, YN + .15f, z + h}, {101.9f, PY, z + h}}, .02f, 6, M_IRON); for (int k = 0; k < 4; k++) { float y = mixf(YN + .15f, PY - .05f, k / 3.f); b.tube({{101.9f, y, z}, {101.9f, y, z + .98f}}, .02f, 6, M_IRON); } wall({101.9f, YN}, {101.9f, PY}); }
    // podium of Avery Hall: pink granite in long courses under a rounded coping
    { const float z0 = 41.f, x0 = 100.2f, x1 = 118.12f, y = PY - .02f; const float zc[] = {z0, 42.75f, 43.55f, 44.35f, 45.15f, 45.92f}; for (int r = 0; r < 5; r++) for (int k = 0; k < 13; k++) { float a = x0 + (k - (r & 1) * .5f) * 1.42f, c = std::min(a + 1.42f, x1); a = std::max(a, x0); if (c - a < .05f) continue; int h = (k * 7 + r * 5) % 5; b.tint = {uint8_t(178 + h * 5), uint8_t(158 + h * 4), uint8_t(150 + h * 4)}; b.quad({a + .006f, y, zc[r] + .006f}, {c - .006f, y, zc[r] + .006f}, {c - .006f, y, zc[r + 1] - .006f}, {a + .006f, y, zc[r + 1] - .006f}, G); }
      b.tint = {112, 102, 98}; b.quad({x0, y + .012f, z0}, {x1, y + .012f, z0}, {x1, y + .012f, 45.92f}, {x0, y + .012f, 45.92f}, G); b.tint = {186, 168, 160}; b.quad({x1, y, z0}, {x1, 17.3f, z0}, {x1, 17.3f, 45.92f}, {x1, y, 45.92f}, G); b.quad({x0, 17.3f, z0}, {x0, y, z0}, {x0, y, 45.92f}, {x0, 17.3f, 45.92f}, G);
      b.tint = {204, 186, 178}; std::vector<vec2> p{{x0, 17.3f}, {x0, y}, {x1, y}, {x1, 17.3f}}; b.sweep(p, false, {{0, 0}, {.05f, .02f}, {.12f, .08f}, {.16f, .18f}, {.14f, .30f}, {.08f, .38f}, {0, .40f}, {-.4f, .40f}}, 45.92f, G); }
    // wall and ivy under the stairs to the plaza
    b.tint = {204, 190, 180}; b.box({107.1f, YS - .02f, 42.4f}, {XE, YS + .16f, 43.84f}, G, 16); b.box({106.95f, YS - .02f, 42.4f}, {107.12f, FY - .28f, 44.02f}, G, 16); b.tint = PALE; b.box({107.05f, YS - .1f, 43.84f}, {XE, YS + .22f, 43.94f}, G); b.tint = {204, 190, 180}; b.box({XE - .1f, YS - 1.5f, 41}, {XE + .3f, YS, 43.84f}, G, 16);
    // street front: low wall with the iron fence, the gate piers with their urns, and two leaves standing open
    { const float px = 117.35f, yn = 3.45f, ys = -3.4f; auto run = [&](float y0, float y1) { b.tint = PINK; b.box({XE - .1f, y0, 40.6f}, {XE + .30f, y1, 43.05f}, G, 16); int n = std::max(1, int((y1 - y0) / 2.48f + .5f)); for (int k = 0; k < n; k++) w.put("lw_fence", {XE + .1f, mixf(y0, y1, (k + .5f) / n), 43.05f}, -PI / 2); wall({XE + .1f, y0}, {XE + .1f, y1}); }; run(yn + .5f, PY); run(YS, ys - .5f);
      for (float y : {yn, ys}) { b.frame({px, y, 0}); auto sq = [&](float r, float z0, float z1, Tint t, int skip = 0) { b.tint = t; b.box({-r, -r, z0}, {r, r, z1}, G, skip); }; sq(.72f, 41.f, 42.55f, PINK); sq(.65f, 42.55f, 42.67f, PALE); for (int k = 0; k < 5; k++) sq(.56f, 42.67f + k * .68f + .01f, 42.67f + (k + 1) * .68f - .01f, k & 1 ? Tint{186, 164, 156} : Tint{194, 172, 164}); sq(.545f, 42.67f, 46.07f, {112, 100, 94}); sq(.62f, 46.05f, 46.15f, {204, 188, 180}); sq(.80f, 46.15f, 46.32f, {204, 188, 180}); b.tint = {190, 174, 166}; b.lathe({{1.08f, 46.32f}, {.72f, 46.62f}, {0, 46.62f}}, 4, {0, 0, 0}, G, PI / 4, 2 * PI + PI / 4, false); b.frame({0, 0, 0}); w.put("ac_urn", {px, y, 46.62f}, 0);
          vec3 A{px - .7f, y - .7f, 41}, B{px + .7f, y - .7f, 41}, C{px + .7f, y + .7f, 41}, D{px - .7f, y + .7f, 41}, U{0, 0, 5}; for (auto& e : {std::pair<vec3, vec3>{A, B}, {B, C}, {C, D}, {D, A}}) for (vec3 q : {e.first, e.second, e.second + U, e.first, e.second + U, e.first + U}) w.colTri.push_back(q); }
      for (int s : {1, -1}) { float y = s > 0 ? yn - .62f : ys + .62f, zg = w.groundZ(116.2f, WY) + .1f; b.tint = {}; for (float h : {.08f, 1.05f, 2.55f}) b.box({px - 2.55f, y - .02f, zg + h}, {px, y + .02f, zg + h + .045f}, M_IRON); for (int k = 0; k <= 18; k++) { float x = px - k * 2.55f / 18; b.box({x - .011f, y - .011f, zg + .1f}, {x + .011f, y + .011f, zg + 2.75f + .35f * std::sin(k / 18.f * PI / 2)}, M_IRON, 16); } b.box({px - .05f, y - .035f, zg}, {px + .02f, y + .035f, zg + 3.15f}, M_IRON); } }
    b.tint = {}; b.frame({0, 0, 0});
}
// stone urn on the gate piers, 1.5 m high with its stepped foot
static void urn(World& w) {
    Proto P; P.name = "ac_urn"; P.nlod = 2; P.dist[0] = 45; P.dist[1] = 500; const std::vector<vec2> r{{.52f, 0}, {.52f, .10f}, {.44f, .14f}, {.38f, .24f}, {.24f, .36f}, {.15f, .42f}, {.13f, .50f}, {.19f, .55f}, {.15f, .60f}, {.26f, .67f}, {.36f, .79f}, {.39f, .94f}, {.35f, 1.04f}, {.34f, 1.20f}, {.40f, 1.32f}, {.48f, 1.40f}, {.49f, 1.47f}, {.42f, 1.49f}, {.32f, 1.38f}, {0, 1.36f}};
    for (int q = 0; q < 2; q++) { MeshBuilder m; m.tint = {176, 160, 154}; std::vector<vec2> p; for (size_t k = 0; k < r.size(); k += q ? 2 : 1) p.push_back(r[k]); m.lathe(p, q ? 10 : 22, {0, 0, 0}, M_GRANITE); P.lod[q] = m; }
    w.addProto(std::move(P));
}
void apseCourtProtos(World& w) { urn(w); }
