// Sakura Park, Riverside Drive to Claremont Avenue, 122nd Street to International House: Olmsted Brothers 1932-34. A level terrace held up on the east by a buttressed wall (after the one at
// Kenilworth) with a planted ledge at its foot, two walks under lindens, a lawn with cherries, an eight-sided pavilion, stairs at the two eastern corners.
// Plan from the orthophoto of 2022, heights from the lidar of 2017 (the terrain of the model runs in a slope from the drive to the avenue and is replaced here), the street side from open street
// pictures of 2024: hexagonal pavers up to a kerb with an iron fence, three gates between rough granite posts, benches back to back with the fence, rhododendrons behind it.
// The figure of General Butterfield and the stone lantern: tools/blender/b_sakura.py.
#include "campus.h"
#include "masonry.h"
#include <array>
#include <functional>
#include <map>
namespace {
float vnoise(vec2 p) { const int i = int(std::floor(p.x)), j = int(std::floor(p.y)); const float a = smoothstep(0, 1, p.x - i), b = smoothstep(0, 1, p.y - j); return mixf(mixf(hashf(i, j), hashf(i + 1, j), a), mixf(hashf(i, j + 1), hashf(i + 1, j + 1), a), b); }
const int PAV = 1090100; const Mat S = M_SCHIST, G = M_GRANITE_PALE;
typedef std::vector<std::array<float, 2>> Tab;
float lut(const Tab& t, float x) { if (x <= t[0][0]) return t[0][1]; for (size_t k = 1; k < t.size(); k++) if (x < t[k][0]) return mixf(t[k - 1][1], t[k][1], (x - t[k - 1][0]) / (t[k][0] - t[k - 1][0])); return t.back()[1]; }
// ---- heights --------------------------------------------------------------------------------
float parkZ(float x, float y) {
    static const Tab Y{{396, 39.35f}, {402, 39.36f}, {408, 39.24f}, {414, 39.20f}, {420, 39.12f}, {432, 39.02f}, {444, 38.84f}, {456, 38.68f}, {468, 38.46f}, {480, 38.25f}, {492, 38.07f}, {504, 37.85f}, {510, 37.79f}, {522, 37.72f}, {528, 37.79f}, {560, 37.80f}},
        X{{-309, -.01f}, {-300, .03f}, {-292, -.04f}, {-284, .03f}, {-280, .06f}, {-272, .02f}, {-263, -.05f}, {-256, -.03f}, {-251, .07f}}; return lut(Y, y) + lut(X, x);
}
float ledgeZ(float y) { static const Tab T{{416, 34.60f}, {428, 34.10f}, {436, 33.75f}, {444, 33.45f}, {452, 33.05f}, {460, 32.65f}, {468, 32.40f}, {476, 32.15f}, {484, 31.75f}, {492, 31.50f}, {499, 31.25f}}; return lut(T, y); }
// Claremont Avenue lies level across; the coarse terrain had lifted its west side towards the park
float sag(float x, float y) {
    static const Tab Y{{396, 0}, {406, .02f}, {416, .20f}, {426, .36f}, {446, .36f}, {456, .40f}, {466, .47f}, {476, .58f}, {486, .82f}, {496, 1.05f}, {506, 1.36f}, {516, 1.42f}, {526, .97f}, {536, .43f}, {546, .12f}, {556, 0}}, X{{-247, 1}, {-246, .93f}, {-244, .70f}, {-241, .33f}, {-238, .06f}, {-236, 0}};
    return x < -258 || x > -236 ? 0 : lut(Y, y) * lut(X, x);
}
// ---- plan -----------------------------------------------------------------------------------
const float WX = -250.5f, WS = 396.85f, WN = 530.95f, FX = -309.4f, T2 = .35f;      // centre lines of the east, south and north walls, the fence, half a wall
const float LX = -248.15f;                                                          // face of the low wall on the avenue
const vec2 GATE[3] = {{433.8f, 436.8f}, {459.4f, 462.4f}, {485.9f, 488.9f}};
const float BUT[10] = {419.7f, 427.8f, 435.8f, 443.9f, 452.f, 460.f, 468.f, 476.f, 484.f, 492.f};
const std::vector<vec2> SEB{{WX, 401.1f}, {-248.85f, 402.5f}, {-248.9f, 412.9f}, {WX, 414.6f}}, NEB{{WX, 498.3f}, {-248.75f, 499.8f}, {-248.75f, 509.8f}, {-250.1f, 511.2f}, {WX, 511.2f}};
bool inside(const std::vector<vec2>& p, vec2 q) { bool in = false; for (size_t i = 0, j = p.size() - 1; i < p.size(); j = i++) if ((p[i].y > q.y) != (p[j].y > q.y) && q.x < (p[j].x - p[i].x) * (q.y - p[i].y) / (p[j].y - p[i].y) + p[i].x) in = !in; return in; }
enum Zone { KEEP, DROP, PARK };
Zone zone(vec2 q, std::string& n) {
    if (q.x < -311.6f && q.x > -320 && q.y > 397 && q.y < 531 && n == "sidewalk") n = "hexpale";
    if (q.x < -311.6f || q.x > -236 || q.y < 392.7f || q.y > 560) return KEEP;
    if (n == "parkpath") n = "hexpale";      // pavers as along the whole Drive: paler than the asphalt (street pictures of March 2024)
    if (q.y > WN) { if (q.x > -269.2f && q.x < -248.9f && q.y < 534.5f) return DROP; if (q.x > -307 && q.x < -258 && q.y < 545) { n = "terracebrick" /* light warm tan in the aerial of 2025 */; return PARK; } return KEEP; }
    if (q.x > WX) return inside(SEB, q) || inside(NEB, q) ? PARK : (q.y > 414 && q.y < 499.5f && q.x < LX) || (q.y > 511.2f && q.x < -249.4f) ? DROP : (n = n == "yard" || n == "parkgrass" || n == "lawn" ? "sidewalk" : n, KEEP);
    if (q.y < WS) {
        if (q.x < FX) { n = "hexpale"; return KEEP; } if (q.x > -296.6f && q.x < -291.3f) { n = "hexpale"; return q.y < 395.4f ? KEEP : DROP; }
        if (q.x > -261.9f && q.x < -258) { n = "sidewalk"; return q.y < 394.3f ? KEEP : DROP; } return DROP; }
    if (q.x > -261.9f && q.x < -258 && q.y < 401.8f) return DROP;
    if (q.y > 511.2f && q.x > -254.65f) return DROP; if (q.y > 515.7f && q.x > -258.2f) return DROP;
    if (n == "sidewalk" || n == "curb" || n == "yard") n = "hexpale";
    if (q.x < FX) { n = "hexpale"; return PARK; }
    if (q.x < -297.9f) {
        for (vec2 g : GATE) if (q.y > g.x && q.y < g.y) { n = "hexpale"; return PARK; }
        if (q.y > 404 && q.y < GATE[0].x && q.x < -305.5f) n = "hexpale"; if (q.x > -308.2f && q.x < -300.2f && q.y > 413.6f && q.y < 423.6f) n = "gravel";
        if (q.y > GATE[0].y && q.y < 512 && q.x < -306.9f) n = "bedsoil"; }
    if (q.x > -256 && q.y > 414.6f && q.y < 498.3f && q.x > -252.6f) n = "bedsoil";      // a border along the foot of the parapet
    return PARK;
}
void cutLine(std::vector<std::vector<vec3>>& P, vec2 a, vec2 d) {
    std::vector<std::vector<vec3>> o; for (auto& p : P) { bool lo = false, hi = false; std::vector<float> s; for (auto& v : p) { s.push_back(cross(d, vec2{v.x, v.y} - a)); lo |= s.back() < -1e-3f; hi |= s.back() > 1e-3f; } if (!lo || !hi) { o.push_back(p); continue; }
        std::vector<vec3> A, B; for (size_t i = 0; i < p.size(); i++) { const size_t j = (i + 1) % p.size(); if (s[i] >= -1e-3f) A.push_back(p[i]); if (s[i] <= 1e-3f) B.push_back(p[i]); if ((s[i] > 1e-3f && s[j] < -1e-3f) || (s[i] < -1e-3f && s[j] > 1e-3f)) { const vec3 m = p[i] + (p[j] - p[i]) * (s[i] / (s[i] - s[j])); A.push_back(m); B.push_back(m); } }
        if (A.size() > 2) o.push_back(A); if (B.size() > 2) o.push_back(B); } P.swap(o);
}
void lay(std::vector<SurfTri>& o, vec3 a, vec3 b, vec3 c, vec3 d) { o.push_back({a, b, c}); o.push_back({a, c, d}); }
const float PITS[] = {411, 426.4f, 441.3f, 484, 502.6f};      // of the street trees that are gone, from the aerial
void ground(World& w) {
    const float XS[] = {-320, -311.6f, FX, -308.2f, -306.9f, -305.5f, -300.2f, -297.9f, -296.6f, -291.3f, -269.2f, -261.9f, -258.2f, -258.f, -254.65f, -252.6f, WX, -249.4f, -248.9f, LX}, YS[] = {392.7f, 394.3f, 395.4f, WS, 397, 401.8f, 404, 413.6f, 414, 423.6f, 433.8f, 436.8f, 459.4f, 462.4f, 485.9f, 488.9f, 499.5f, 511.2f, 512, 515.7f, WN, 534.5f, 545};
    std::map<std::string, std::vector<SurfTri>> add; int np = 0;
    for (auto& kv : w.ground) {
        std::vector<SurfTri> o; o.reserve(kv.second.size()); for (auto& t : kv.second) {
            const float x0 = std::min({t.a.x, t.b.x, t.c.x}), x1 = std::max({t.a.x, t.b.x, t.c.x}), y0 = std::min({t.a.y, t.b.y, t.c.y}), y1 = std::max({t.a.y, t.b.y, t.c.y}); const vec2 mid{(t.a.x + t.b.x + t.c.x) / 3, (t.a.y + t.b.y + t.c.y) / 3}; if (mid.x < -315.5f && mid.x > -327 && mid.y > 513 && mid.y < 542 && kv.first != "road") { (kv.first == "parkgrass" ? add["bedsoil"] : kv.first == "parkpath" ? add["sidewalk"] : o).push_back(t); continue; }      // the island where the lower drive leaves: a poured walk round a bed
            if (x1 < -320 || x0 > -236 || y1 < 392.7f || y0 > 560) { o.push_back(t); continue; }
            std::vector<std::vector<vec3>> P{{t.a, t.b, t.c}}; for (float x : XS) if (x0 < x && x1 > x) cutLine(P, {x, 0}, {0, 1}); for (float y : YS) if (y0 < y && y1 > y) cutLine(P, {0, y}, {1, 0});
            if (x1 > WX - .1f && x0 < -248) for (auto* B : {&SEB, &NEB}) for (size_t k = 0; k + 1 < B->size(); k++) if (y1 > (*B)[k].y - 3 && y0 < (*B)[k].y + 3) cutLine(P, (*B)[k], (*B)[k + 1] - (*B)[k]);
            for (auto& p : P) { vec2 c{0, 0}; for (auto& v : p) c = c + vec2{v.x, v.y} * (1.f / p.size()); std::string n = kv.first; const Zone z = zone(c, n); if (z == DROP) continue; np++;
                for (auto& v : p) v.z = z == PARK ? mixf(v.z, parkZ(v.x, v.y), smoothstep(-311.6f, -309.5f, v.x)) : v.z - sag(v.x, v.y);
                auto& out = n == kv.first ? o : add[n]; for (size_t i = 1; i + 1 < p.size(); i++) if (length(cross(p[i] - p[0], p[i + 1] - p[0])) > 1e-4f) out.push_back({p[0], p[i], p[i + 1]}); } }
        kv.second.swap(o); }
    // the ledge between the two walls, the planters on 122nd Street, landings of the stairs
    auto& bed = add["bedsoil"]; for (float y = 414; y < 499.4f; y += 4.27f) { const float e = std::min(y + 4.27f, 499.5f); lay(bed, {WX, y, ledgeZ(y) + .10f}, {LX - .4f, y, ledgeZ(y) - .12f}, {LX - .4f, e, ledgeZ(e) - .12f}, {WX, e, ledgeZ(e) + .10f}); }
    auto sw = [&](float x) { static const Tab T{{-310, 39.30f}, {-304, 39.12f}, {-298, 38.63f}, {-290, 37.90f}, {-280, 37.03f}, {-270, 36.13f}, {-262, 35.46f}, {-257, 34.98f}, {-251, 34.40f}}; return lut(T, x); };
    for (int k = 0; k < 12; k++) { const float a = mixf(-291.f, -262.f, k / 12.f), c = mixf(-291.f, -262.f, (k + 1) / 12.f); lay(bed, {a, 392.9f, sw(a) + .88f}, {c, 392.9f, sw(c) + .88f}, {c, WS, sw(c) + 1.0f}, {a, WS, sw(a) + 1.0f}); }
    lay(bed, {-307.2f, 393.0f, 39.69f}, {-296.7f, 393.0f, 39.62f}, {-296.7f, WS, 39.68f}, {-307.2f, WS, 39.75f}); lay(bed, {-308.7f, 393.7f, 39.71f}, {-307.2f, 393.0f, 39.69f}, {-307.2f, WS, 39.75f}, {-308.7f, WS, 39.76f}); lay(bed, {FX, 395.3f, 39.74f}, {-308.7f, 393.7f, 39.71f}, {-308.7f, WS, 39.76f}, {FX, WS, 39.76f});      // its wall cuts the corner
    { auto& c = add["sidewalk"]; lay(c, {FX, 392.69f, 39.535f}, {-307.2f, 392.69f, 39.47f}, {-307.2f, 393.0f, 39.49f}, {-308.7f, 393.7f, 39.58f}); c.push_back({{FX, 392.69f, 39.535f}, {-308.7f, 393.7f, 39.58f}, {FX, 395.3f, 39.70f}}); }      // and the pavement goes up to it
    lay(bed, {-258, 392.9f, 35.9f}, {-250.9f, 392.9f, 35.3f}, {-250.9f, WS, 35.4f}, {-258, WS, 36.0f});
    auto& pv = add["hexpale"]; for (auto& r : std::vector<std::array<float, 6>>{{-258.2f, -254.65f, 520.6f, 522.5f, 35.60f, 35.60f}, {-258.2f, -249.6f, 527.0f, WN, 33.58f, 33.58f}, {-253.3f, -249.6f, 520.4f, 521.9f, 31.53f, 31.53f}, {-254.65f, -249.4f, 511.0f, 515.4f, 29.55f, 29.55f}}) lay(pv, {r[0], r[2], r[4]}, {r[1], r[2], r[5]}, {r[1], r[3], r[5]}, {r[0], r[3], r[4]});
    { const float za = 28.92f, zb = 28.80f; lay(pv, {-249.4f, 511.0f, 29.55f}, {-248.4f, 511.0f, za + .12f}, {-248.4f, 515.4f, zb + .06f}, {-249.4f, 515.4f, 29.55f}); }
    lay(bed, {-254.4f, 512, 33.2f}, {-253.3f, 512, 32.6f}, {-253.3f, 527, 33.4f}, {-254.4f, 527, 33.5f});
    for (auto& kv : add) { auto& g = w.ground[kv.first]; g.insert(g.end(), kv.second.begin(), kv.second.end()); }
    for (auto& v : w.curbFaces) if (v.y > 392 && v.y < 560) v.z -= sag(v.x, v.y);
    for (auto& t : w.trees) { if (t.p.x < -311.6f || t.p.x > -236 || t.p.y < 392.7f || t.p.y > 545) continue; std::string n; vec2 q{t.p.x, t.p.y};
        if (t.p.x > -252.2f && t.p.x < -248.2f && t.p.y < 500) { t.p.x = t.p.y < 414 ? -251.2f : -252.1f; q.x = t.p.x; } if (t.p.x > -258.2f && t.p.y > 511 && t.p.x < -249) { t.p.x = -259.6f; q.x = t.p.x; }
        if (t.p.y < WS && t.p.x > FX && t.p.x < -262) { t.p.y = clampf(t.p.y, 394.f, 395.9f); t.p.z = (t.p.x < -296 ? 39.66f : sw(t.p.x) + .95f); continue; }
        t.p.z = zone(q, n) == PARK ? parkZ(q.x, q.y) : t.p.z - sag(q.x, q.y); }
    for (auto& kv : w.feat.o) if (kv.first == "parkwalls" || kv.first == "retaining") { std::vector<Json> a; for (auto& q : kv.second.a) { float x = 0, y = 0; for (auto& p : q.a) { x += p[0].f() / q.a.size(); y += p[1].f() / q.a.size(); } if (x > -312 && x < -246 && y > 390 && y < 535) continue; a.push_back(q); } kv.second.a.swap(a); }
}
// ---- masonry --------------------------------------------------------------------------------
Tint grey(int id, float v = .285f, float amt = .10f) { const float h = hashf(id * 7 + 5, 13) - .5f, g = hashf(id * 3 + 2, 31) - .5f; return stoneTint(vec3{v * 1.02f, v, v * .93f} * (1 + 2 * amt * h) * vec3{1 + .04f * g, 1, 1 - .05f * g}); }
const Tint SCH{200, 199, 192};
struct Wl { World& w; MeshBuilder& b; int id; float run = 0;
    // one straight length of rough schist from a to c under a coping of dressed granite; the side to the right of the way is the outer one. zo, zi: feet outside and inside, zt: top of the coping
    void seg(vec2 a, vec2 c, float t, const std::function<float(vec2)>& zo, const std::function<float(vec2)>& zi, const std::function<float(vec2)>& zt, float cap = .17f, float lap = .06f, bool e0 = true, bool e1 = true) {
        const float L = length(c - a); const vec2 d = (c - a) * (1 / L), s{d.y, -d.x}; b.frame({0, 0, 0}); const int n = std::max(1, int(L / 2.6f + .5f)); auto V = [&](vec2 p, float o, float z) { return vec3{p.x + s.x * o, p.y + s.y * o, z}; };
        for (int i = 0; i < n; i++) { const vec2 p = mix(a, c, float(i) / n), q = mix(a, c, float(i + 1) / n); const float tp = zt(p) - cap, tq = zt(q) - cap, h = t / 2, u0 = run + L * i / n, u1 = run + L * (i + 1) / n; b.tint = SCH; const size_t v0 = b.v.size();
            b.quad(V(p, h, zo(p) - .3f), V(q, h, zo(q) - .3f), V(q, h, tq), V(p, h, tp), S); { size_t k = b.v.size() - 4; b.v[k].u = b.v[k + 3].u = u0; b.v[k + 1].u = b.v[k + 2].u = u1; }
            b.quad(V(q, -h, zi(q) - .3f), V(p, -h, zi(p) - .3f), V(p, -h, tp), V(q, -h, tq), S); { size_t k = b.v.size() - 4; b.v[k].u = b.v[k + 3].u = 5.3f - u1; b.v[k + 1].u = b.v[k + 2].u = 5.3f - u0; }
            if (!i && e0) b.quad(V(p, -h, zo(p) - .3f), V(p, h, zo(p) - .3f), V(p, h, tp), V(p, -h, tp), S); if (i == n - 1 && e1) b.quad(V(q, h, zo(q) - .3f), V(q, -h, zo(q) - .3f), V(q, -h, tq), V(q, h, tq), S);
            for (size_t k = v0; k < b.v.size(); k++) b.v[k].ex[0] = uint8_t(clampf((std::max(tp, tq) - b.v[k].p.z) * (127 / 8.f), 0, 127)); }
        // coping stones, each with worn edges and a joint
        const int m = std::max(1, int(L / 1.25f + .5f)); for (int i = 0; i < m; i++) { const float g = .004f, r = .018f; const vec2 p = a + d * (L * i / m + g - (i || !e0 ? 0 : lap)), q = a + d * (L * (i + 1) / m - g + (i < m - 1 || !e1 ? 0 : lap)); const float zp = zt(p), zq = zt(q), h = t / 2 + lap; b.tint = grey(id * 97 + i);
            b.quad(V(p, h, zp - cap), V(q, h, zq - cap), V(q, h, zq - r), V(p, h, zp - r), G); b.quad(V(q, -h, zq - cap), V(p, -h, zp - cap), V(p, -h, zp - r), V(q, -h, zq - r), G); b.quad(V(p, h, zp - r), V(q, h, zq - r), V(q, h - r, zq), V(p, h - r, zp), G); b.quad(V(q, -h, zq - r), V(p, -h, zp - r), V(p, -h + r, zp), V(q, -h + r, zq), G);
            b.quad(V(p, h - r, zp), V(q, h - r, zq), V(q, -h + r, zq), V(p, -h + r, zp), G); const size_t u = b.v.size(); b.quad(V(p, -h, zp - cap), V(q, -h, zq - cap), V(q, h, zq - cap), V(p, h, zp - cap), G); for (size_t k = u; k < b.v.size(); k++) b.v[k].ex[1] = 0;
            b.quad(V(p, -h, zp - cap), V(p, h, zp - cap), V(p, h, zp - r), V(p, -h, zp - r), G); b.quad(V(q, h, zq - cap), V(q, -h, zq - cap), V(q, -h, zq - r), V(q, h, zq - r), G); }
        run += L; b.tint = {}; id++; }
    void path(const std::vector<vec2>& p, float t, const std::function<float(vec2)>& zo, const std::function<float(vec2)>& zi, const std::function<float(vec2)>& zt) { for (size_t k = 0; k + 1 < p.size(); k++) { const vec2 d = normalize(p[k + 1] - p[k]); seg(p[k] - d * (k ? .10f : 0), p[k + 1] + d * (k + 2 < p.size() ? .10f : 0), t, zo, zi, zt); } }
};
// flight of n risers going up from (y0, z0) to (y1, z1) between x0 and x1 (or along x: turn)
struct Fl { bool alongX; float a0, a1; };
void flight(World& w, bool alongX, float a0, float a1, float s0, float z0, float s1, float z1, int n, int id, bool rail) {
    auto& b = w.st; b.frame({0, 0, 0}); const float H = (z1 - z0) / n, D = (s1 - s0) / n; const bool flip = (s1 > s0) == alongX; auto P = [&](float a, float s, float z) { return alongX ? vec3{s, a, z} : vec3{a, s, z}; };
    auto Q = [&](vec3 p, vec3 q, vec3 r, vec3 s) { if (flip) b.quad(q, p, s, r, G); else b.quad(p, q, r, s, G); };
    for (int k = 0; k < n; k++) { const int m = std::max(1, int((a1 - a0) / 1.7f + .5f)); for (int i = 0; i < m; i++) { const float u0 = mixf(a0, a1, float(i) / m) + .002f, u1 = mixf(a0, a1, float(i + 1) / m) - .002f, s = s0 + D * k, e = s + D * 1.03f, z = z0 + H * k, t = z + H, r = .012f, dr = D > 0 ? r : -r; b.tint = grey(id * 211 + k * 5 + i, .30f, .07f); const size_t v0 = b.v.size();
            Q(P(u0, s, k ? z : z - .6f), P(u1, s, k ? z : z - .6f), P(u1, s, t - r), P(u0, s, t - r)); Q(P(u0, s, t - r), P(u1, s, t - r), P(u1, s + dr, t), P(u0, s + dr, t)); Q(P(u0, s + dr, t), P(u1, s + dr, t), P(u1, e, t), P(u0, e, t)); for (size_t v = v0; v < v0 + 4; v++) b.v[v].ex[2] = uint8_t(b.v[v].p.z < z + .02f ? 150 : 235); } }
    if (rail) { b.tint = {40, 42, 42}; for (float a : {a0 + .10f, a1 - .10f}) { b.tube({P(a, s0 - D, z0 + .90f), P(a, s0, z0 + H + .90f), P(a, s1 - D, z1 + .90f), P(a, s1 + .25f * (D > 0 ? 1 : -1), z1 + .90f)}, .021f, 7, M_IRON); for (int k = 0; k <= 3; k++) { const float f = k / 3.f, s = mixf(s0 + D * .5f, s1 - D * .5f, f), z = mixf(z0 + H, z1, f); b.cyl(P(a, s, z - .05f), P(a, s, z + .90f), .017f, .017f, 6, M_IRON, false); } } }
    b.tint = {};
}
void buttress(World& w, float y, int id) {      // two stages; the slopes that shed the rain are of dressed stone, laid like large shingles
    auto& b = w.st; b.frame({WX + T2, y, 0}, 0); const float zt = parkZ(-251, y) + .62f, zb = ledgeZ(y) - .4f, z1 = zb + 2.1f, zf = zt - 1.55f;      // zf: where the upper face ends
    auto body = [&](float d, float h, float z0, float zF, float zW) { b.tint = SCH; const size_t v0 = b.v.size(); b.quad({d, -h, z0}, {d, h, z0}, {d, h, zF}, {d, -h, zF}, S); b.poly({{0, -h, z0}, {d, -h, z0}, {d, -h, zF}, {0, -h, zW}}, S); b.poly({{d, h, z0}, {0, h, z0}, {0, h, zW}, {d, h, zF}}, S); for (size_t k = v0; k < b.v.size(); k++) { b.v[k].ex[0] = uint8_t(clampf((zW - b.v[k].p.z) * 14, 0, 110)); b.v[k].u += y * .37f; } };
    auto slope = [&](float d0, float d1, float h, float zA, float zB, int n, int s) { for (int k = 0; k < n; k++) { const float f0 = float(k) / n, f1 = float(k + 1) / n + (k < n - 1 ? .05f : 0), e = .055f; const vec3 A{mixf(d0, d1, f0) + (k ? 0 : .05f), 0, mixf(zA, zB, f0)}, B{mixf(d0, d1, f1), 0, mixf(zA, zB, f1)}; const float H = h + .04f; b.tint = grey(id * 31 + k + s * 7, .30f); b.tint = {uint8_t(b.tint.r * .66f), uint8_t(b.tint.g * .65f), uint8_t(b.tint.b * .61f)}; const vec3 Y{0, H, 0}, U{.02f, 0, .10f}, V{.01f, 0, n == 1 ? .10f : e * .35f}; if (n == 1) b.quad(B - Y - vec3{0, 0, .05f}, B + Y - vec3{0, 0, .05f}, A + Y - vec3{0, 0, .05f}, A - Y - vec3{0, 0, .05f}, G);
            b.quad(A - Y + U, A + Y + U, B + Y + V, B - Y + V, G); b.quad(A - Y - vec3{0, 0, .05f}, A + Y - vec3{0, 0, .05f}, A + Y + U, A - Y + U, G); b.quad(B - Y - vec3{0, 0, .05f}, A - Y - vec3{0, 0, .05f}, A - Y + U, B - Y + V, G); b.quad(A + Y - vec3{0, 0, .05f}, B + Y - vec3{0, 0, .05f}, B + Y + V, A + Y + U, G); } };
    body(1.95f, .80f, zb, z1, z1 + .55f); slope(1.95f, 1.45f, .80f, z1, z1 + .50f, 1, 1); body(1.50f, .62f, z1, zf, zt); slope(1.50f, 0, .62f, zf, zt, 4, 0); b.tint = {};
}
// climbing ivy: leaves in a shallow layer over a patch of wall 1.5 m wide and high, tips down and out; the wall is the plane y = 0, the leaves look to -y
void ivyProtos(World& w) {
    if (w.proto("sk_ivy0") >= 0) return;
    for (int q = 0; q < 4; q++) { Proto P; P.name = "sk_ivy" + std::to_string(q); P.tree = true; P.collide = false; P.nlod = 3; P.dist[0] = 11; P.dist[1] = 38; P.dist[2] = 420; P.radius = 1.2f; const bool hang = q > 1;      // 2, 3: strands that hang over a coping
        for (int l = 0; l < 3; l++) { Rng g(uint64_t(q) * 71 + 5); MeshBuilder m; const int N = l == 0 ? 620 : l == 1 ? 300 : 84; const float big = l == 0 ? 1 : l == 1 ? 1.38f : 2.5f;
            struct St { float x, l, a; }; std::vector<St> st; if (hang) for (int k = 0; k < 13; k++) st.push_back({-.7f + 1.4f * (k + g.f()) / 13, g.range(.35f, 1) * 1.5f, g.f() * 6});
            for (int k = 0; k < N; k++) { float x, z, lift = g.f(); if (hang) { const auto& s = st[size_t(k) % st.size()]; const float t = std::pow(g.f(), .8f); z = -t * s.l; x = s.x + .06f * std::sin(t * 5 + s.a) + g.gauss() * .055f; } else { const float a = g.f() * 6.283f, r = std::sqrt(g.f()); x = r * std::cos(a) * .82f * (1 + .22f * std::sin(a * 3 + q)); z = r * std::sin(a) * .82f * (1 + .22f * std::sin(a * 4 + q * 2)); }
                const float s = g.range(.050f, .098f) * big * (hang ? .9f : 1), out = .015f + (.10f + (hang ? .06f : 0)) * lift * lift; const vec3 o{x, -out, z}; vec3 d = normalize(vec3{g.gauss() * .55f, -.38f - .5f * g.f(), -1 + .35f * g.gauss()}), n = normalize(vec3{g.gauss() * .30f, -1, .35f + .30f * g.gauss()}); const vec3 e = normalize(cross(d, n)); n = cross(e, d);
                const float c0 = g.f(); vec3 c = c0 < .5f ? vec3{62, 82, 42} : c0 < .8f ? vec3{44, 62, 34} : c0 < .95f ? vec3{88, 106, 54} : vec3{112, 82, 48}; c = c * (g.range(.75f, 1.2f) * (.55f + .45f * lift)); static const float L[6][2] = {{0, 0}, {.36f, -.06f}, {.44f, .18f}, {.55f, .40f}, {.27f, .58f}, {0, 1}}; const int F[3][6] = {{0, 1, 2, 3, 4, 5}, {0, 1, 3, 5, 0, 0}, {0, 3, 5, 0, 0, 0}}, nf = l == 0 ? 6 : l == 1 ? 4 : 3; const float fold = g.range(.08f, .35f), curl = g.range(0.f, .3f);
                for (float h : {1.f, -1.f}) { const uint32_t v0 = uint32_t(m.v.size()); const vec3 nn = normalize(n - e * (h * fold * .7f) + d * (curl * .4f)); for (int i = 0; i < nf; i++) { const float lx = L[F[l][i]][0], ly = L[F[l][i]][1]; Vtx v{}; v.p = o + d * (ly * s) + e * (h * lx * s) + n * (s * (fold * lx - curl * ly * ly)); v.n = packN(nn); const float t = lx < .01f && ly < .5f ? 1.22f : 1.f; v.c[0] = uint8_t(clampf(c.x * t, 0, 255)); v.c[1] = uint8_t(clampf(c.y * t, 0, 255)); v.c[2] = uint8_t(clampf(c.z * t, 0, 255)); v.mat = M_LEAF; v.ex[0] = 128; v.ex[1] = 6; v.ex[2] = uint8_t(120 + 130 * lift); v.ex[3] = 255; m.v.push_back(v); }
                    for (uint32_t i = 1; i + 1 < uint32_t(nf); i++) { if (h > 0) m.i.insert(m.i.end(), {v0, v0 + i, v0 + i + 1}); else m.i.insert(m.i.end(), {v0, v0 + i + 1, v0 + i}); } } }
            if (l < 2) { m.tint = {96, 82, 66}; if (hang) for (auto& s : st) { std::vector<vec3> t; for (int i = 0; i <= 6; i++) t.push_back({s.x + .06f * std::sin(i / 6.f * 5 + s.a), -.02f, -s.l * i / 6}); m.tube(t, .0035f, 3, M_BARK_SMOOTH); } else for (int k = 0; k < 7; k++) { const float a = -.6f + .2f * k; std::vector<vec3> t; for (int i = 0; i <= 5; i++) t.push_back({a + .09f * std::sin(i * 1.7f + k), -.012f, -.72f + 1.4f * i / 5}); m.tube(t, .005f, 3, M_BARK_SMOOTH); } }
            P.lod[l].v = m.v; P.lod[l].i = m.i; } w.addProto(std::move(P)); }
}
// ivy on a wall face: from a to c (outer face, wall to the left), over the heights z0(s) to z1(s); thick(s, h 0..1): how closely it grows
void ivyOn(World& w, vec2 a, vec2 c, const std::function<vec2(float)>& zz, const std::function<float(float, float)>& thick, uint64_t seed) {
    ivyProtos(w); Rng g(seed); const float L = length(c - a); const vec2 d = (c - a) * (1 / L), o{d.y, -d.x}; const float yaw = std::atan2(d.y, d.x); const float st = .82f;
    for (float s = st * .5f; s < L; s += st) { const vec2 z = zz(s); int r = 0; for (float h = z.x + .5f; h < z.y; h += st, r++) { const float k = thick(s, (h - z.x) / (z.y - z.x)); if (g.f() > k) continue; const float ss = clampf(s + g.range(-.35f, .35f) + (r & 1 ? .3f : 0), .3f, L - .3f), hh = std::min(h + g.range(-.3f, .3f), z.y - .45f); const vec2 p = a + d * ss + o * .02f; const uint8_t v = uint8_t(196 + g.i(56)); w.put(g.i(2) ? "sk_ivy0" : "sk_ivy1", {p.x, p.y, hh}, yaw, 0, 0, {v, uint8_t(v * g.range(.95f, 1.f)), v}, g.range(.85f, 1.2f), g.f()); } }
}
void ivyOver(World& w, vec2 a, vec2 c, const std::function<float(vec2)>& zt, float dens, uint64_t seed) { ivyProtos(w); Rng g(seed); const float L = length(c - a); const vec2 d = (c - a) * (1 / L), o{d.y, -d.x}; for (float s = .4f; s < L - .3f; s += 1.05f) { if (vnoise(vec2{s * .13f + seed, 3.7f}) * .6f + g.f() * .4f > dens) continue; const vec2 p = a + d * (s + g.range(-.3f, .3f)) + o * .03f; const uint8_t v = uint8_t(200 + g.i(54)); w.put(g.i(2) ? "sk_ivy2" : "sk_ivy3", {p.x, p.y, zt(p) + .02f}, std::atan2(d.y, d.x), 0, 0, {v, v, v}, g.range(.8f, 1.35f), g.f()); } }
void walls(World& w) {
    Wl W{w, w.st, 1}; auto P = [](vec2 q) { return parkZ(q.x, q.y); }; auto gz = [&](vec2 q) { return w.groundZ(q.x, q.y); }; auto top = [&](vec2 q) { return parkZ(q.x, q.y) + .92f; };
    auto south = [&](vec2 q) { return w.groundZ(q.x, 394.6f) - .1f; };
    W.seg({-291.3f, WS}, {-261.55f, WS}, .6f, south, P, top); W.seg({-261.9f, WS + .3f}, {-261.9f, 402.1f}, .5f, [](vec2 q) { return 35.2f + std::max(0.f, q.y - 394.3f) * .55f; }, P, top);      // south front and the west cheek of the south-east stairs
    W.seg({-257.75f, 402.1f}, {-257.75f, WS + .3f}, .5f, [](vec2 q) { return 35.2f + std::max(0.f, q.y - 394.3f) * .55f; }, P, top);
    const std::vector<vec2> E{{-258.f, WS}, {-250.75f, WS}, {-250.75f, 401.1f}, {-248.85f, 402.5f}, {-248.9f, 412.9f}, {WX, 414.6f}, {WX, 498.3f}, {-248.75f, 499.8f}, {-248.75f, 509.8f}, {-250.1f, 511.2f}, {-254.9f, 511.2f}, {-256.6f, 510.1f}};
    W.path(E, .7f, [&](vec2 q) { return q.y < WS + .2f ? 34.2f : q.y < 414.4f || q.y > 498.6f ? gz({-247.6f, q.y}) - .4f : ledgeZ(q.y) - .3f; }, P, [&](vec2 q) { return parkZ(q.x, q.y) + .90f; });
    for (int k = 0; k < 10; k++) buttress(w, BUT[k], k);
    // low wall along the avenue, returned to the bastions at its ends
    auto lo = [&](vec2 q) { return ledgeZ(q.y) + .10f; }; W.seg({LX - .25f, 413.2f}, {LX - .25f, 499.9f}, .5f, [&](vec2 q) { return gz({-247.7f, q.y}) - .2f; }, [&](vec2 q) { return ledgeZ(q.y) - .5f; }, lo, .14f, .04f);
    // planters on 122nd Street
    auto plan = [&](float a, float c, float h, int seed) { W.seg({a, 392.95f}, {c, 392.95f}, .42f, [&](vec2 q) { return gz({q.x, 392.4f}) - .2f; }, [&](vec2 q) { return gz({q.x, 392.4f}); }, [&](vec2 q) { return w.groundZ(q.x, 392.4f) + h; }, .13f, .04f); };
    plan(-291.1f, -261.8f, 1.02f, 1); plan(-257.9f, -250.6f, 1.0f, 2); W.seg({-291.15f, WS - .3f}, {-291.15f, 392.95f}, .42f, [&](vec2 q) { return gz({-292.f, 393.f}) - .2f; }, [](vec2) { return 38.4f; }, [](vec2) { return 39.02f; }, .13f, .04f); W.seg({-261.75f, 392.95f}, {-261.75f, WS - .3f}, .42f, [&](vec2 q) { return 35.2f; }, [](vec2) { return 36.f; }, [](vec2) { return 36.52f; }, .13f, .04f);
    { auto zo = [&](vec2 q) { return w.groundZ(q.x, std::min(q.y, 392.4f)) - .3f; }; auto zi = [](vec2) { return 39.4f; }; const std::vector<vec2> R{{FX, WS + .2f}, {FX, 395.3f}, {-308.7f, 393.7f}, {-307.2f, 393.0f}, {-296.8f, 393.0f}, {-296.8f, WS + .2f}, {FX, WS + .2f}}; const size_t n = R.size() - 1; auto on = [&](size_t i) { const vec2 p = normalize(R[i % n] - R[(i + n - 1) % n]), q = normalize(R[(i + 1) % n] - R[i % n]); return .20f * std::tan(.5f * std::acos(clampf(p.x * q.x + p.y * q.y, -1, 1))); }; for (size_t k = 0; k < n; k++) { const vec2 d = normalize(R[k + 1] - R[k]); W.seg(R[k] - d * on(k), R[k + 1] + d * on(k + 1), .40f, zo, zi, [&](vec2) { return 39.86f + .003f * float(k & 1); }, .13f, .04f); } }      // each piece so far on that the outer edges meet
    // north-east stairs: the shaft, the wall between the flights, the outer parapet that goes down with them
    auto westZ = [](float y) { static const Tab T{{515.7f, 37.74f}, {520.6f, 35.6f}, {522.5f, 35.6f}, {527, 33.58f}}; return lut(T, y); }; auto eastZ = [](float y) { static const Tab T{{515.4f, 29.55f}, {520.4f, 31.53f}, {521.9f, 31.53f}, {527, 33.58f}}; return lut(T, y); };
    W.seg({-259.2f, 512.5f}, {-258.35f, 513.7f}, .5f, P, P, top); W.seg({-258.35f, 513.5f}, {-258.35f, WN}, .5f, [&](vec2 q) { return westZ(q.y) - .3f; }, P, top);
    W.seg({-254.65f, 527.2f}, {-254.65f, 511.3f}, .45f, [&](vec2 q) { return westZ(q.y) - .3f; }, [](vec2) { return 29.2f; }, [&](vec2 q) { return westZ(q.y) + .95f; }); W.seg({-253.3f, 512.6f}, {-253.3f, 527.2f}, .40f, [&](vec2 q) { return eastZ(q.y) - .3f; }, [](vec2) { return 32.f; }, [&](vec2 q) { return std::max(32.75f, eastZ(q.y) + .75f); }); W.seg({-254.9f, 512.6f}, {-253.1f, 512.6f}, .4f, [](vec2) { return 29.2f; }, [](vec2) { return 32.f; }, [](vec2) { return 32.75f; }); W.seg({-253.1f, 527.1f}, {-254.9f, 527.1f}, .4f, [](vec2) { return 33.3f; }, [](vec2) { return 33.f; }, [](vec2) { return 34.5f; });
    W.seg({-249.6f, 515.2f}, {-249.6f, WN}, .5f, [&](vec2 q) { return gz({-248.6f, q.y}) - .4f; }, [&](vec2 q) { return eastZ(q.y) - .3f; }, [&](vec2 q) { return eastZ(q.y) + .92f; });
    W.seg({-249.6f, WN}, {-258.4f, WN}, .5f, [](vec2 q) { return mixf(27.9f, 32.5f, (-249.6f - q.x) / 8.8f); }, [](vec2) { return 33.4f; }, [](vec2) { return 34.5f; }); W.seg({-258.3f, WN}, {-269.4f, WN}, .5f, [](vec2 q) { return q.x > -263.5f ? 33.9f : 33.9f + (-263.5f - q.x) * .6f; }, P, top); W.seg({-269.4f, WN}, {-274.1f, WN}, .5f, P, P, [&](vec2 q) { return parkZ(q.x, q.y) + .92f; });
    flight(w, false, -261.65f, -258.0f, 394.3f, 35.42f, 400.45f, 38.80f, 22, 1, true); w.st.tint = grey(5, .30f); w.st.quad({-261.65f, 400.45f, 38.80f}, {-258.f, 400.45f, 38.80f}, {-258.f, 401.0f, 38.80f}, {-261.65f, 401.0f, 38.80f}, G); flight(w, false, -261.65f, -258.0f, 401.0f, 38.80f, 401.85f, 39.27f, 3, 2, false);
    { const float z0 = gz({-294, 395.3f}); flight(w, false, -296.6f, -291.35f, 395.4f, z0, 396.9f, 39.29f, 5, 3, false); }
    flight(w, false, -258.1f, -254.9f, 520.6f, 35.60f, 515.7f, 37.74f, 13, 4, true); flight(w, false, -258.1f, -254.9f, 527.0f, 33.58f, 522.5f, 35.60f, 13, 5, true); flight(w, false, -253.1f, -249.85f, 515.4f, 29.55f, 520.4f, 31.53f, 13, 6, true); flight(w, false, -253.1f, -249.85f, 521.9f, 31.53f, 527.0f, 33.58f, 13, 7, true);
    // the narrow stairs between the park and International House, down to its lower floors
    flight(w, true, 531.2f, 532.68f, -263.5f, 34.27f, -269.2f, 37.80f, 22, 8, true); flight(w, true, 531.2f, 532.68f, -249.3f, 28.52f, -260.5f, 34.27f, 37, 9, true); w.st.tint = grey(9, .30f); w.st.quad({-263.5f, 531.2f, 34.27f}, {-260.5f, 531.2f, 34.27f}, {-260.5f, 532.68f, 34.27f}, {-263.5f, 532.68f, 34.27f}, G); w.st.quad({-249.3f, 531.2f, 28.52f}, {-248.5f, 531.2f, 28.47f}, {-248.5f, 532.68f, 28.47f}, {-249.3f, 532.68f, 28.52f}, G); w.st.tint = {};
}
void ivies(World& w) {
    for (int k = 0; k <= 10; k++) { const float y0 = k ? BUT[k - 1] + .66f : 414.9f, y1 = k < 10 ? BUT[k] - .66f : 498.1f; if (y1 - y0 < 1.2f) continue; const uint64_t s = uint64_t(k) * 13 + 7; const float lush = .35f + .6f * hashf(k * 5 + 1, 77);
        ivyOn(w, {WX + T2, y0}, {WX + T2, y1}, [&](float q) { return vec2{ledgeZ(y0 + q), parkZ(-251, y0 + q) + .7f}; }, [&](float q, float h) { const float n = vnoise(vec2{q * .42f + k * 3.1f, h * 1.7f}); return clampf((lush - h * .75f + (n - .5f) * 1.3f + .35f) * 1.6f, 0, 1); }, s);
        ivyOver(w, {WX + T2 + .05f, y0}, {WX + T2 + .05f, y1}, [](vec2 q) { return parkZ(-251, q.y) + .90f; }, lush, s + 3); }
    ivyOver(w, {LX + .05f, 414.f}, {LX + .05f, 499.f}, [](vec2 q) { return ledgeZ(q.y) + .10f; }, .62f, 91); ivyOver(w, {LX + .05f, 414.4f}, {LX + .05f, 498.6f}, [](vec2 q) { return ledgeZ(q.y) + .06f; }, .40f, 92);
    ivyOver(w, {-248.5f, 402.8f}, {-248.55f, 412.7f}, [](vec2 q) { return parkZ(-251, q.y) + .90f; }, .55f, 93); ivyOver(w, {-248.4f, 500.f}, {-248.4f, 509.6f}, [](vec2 q) { return parkZ(-251, q.y) + .90f; }, .5f, 94); ivyOver(w, {-290.f, 392.69f}, {-262.4f, 392.69f}, [&](vec2 q) { return w.groundZ(q.x, 392.4f) + 1.02f; }, .45f, 95);
}
// ---- pavilion -------------------------------------------------------------------------------
const vec2 PC{-276.1f, 487.1f}; const float PZ = 38.20f;
void pavilion(World& w) {      // eight posts, a low roof of slates with a lead roll on each hip, a copper lantern (heights: lidar; posts and brackets after the street pictures)
    auto& b = w.st; const float A0 = PI / 8; auto R = [&](float r, int k, float z, float da = 0) { const float a = A0 + k * PI / 4 + da; return vec3{r * std::cos(a), r * std::sin(a), z}; };
    b.frame({PC.x, PC.y, PZ}); for (int s = 0; s < 4; s++) { const float r = 4.75f - .34f * s, z = .155f * s; for (int k = 0; k < 8; k++) { const vec3 a = R(r, k, z - (s ? 0 : .3f)), c = R(r, k + 1, z - (s ? 0 : .3f)); for (int i = 0; i < 2; i++) { const vec3 p = mix(a, c, i * .5f), q = mix(a, c, i * .5f + .5f); const vec3 P{p.x, p.y, z + .155f}, Q{q.x, q.y, z + .155f}; b.tint = grey(s * 40 + k * 2 + i + 900, .33f); b.quad(p, q, Q, P, G); const float f = (r - .36f) / r; b.quad(P, Q, {Q.x * f, Q.y * f, Q.z}, {P.x * f, P.y * f, P.z}, G); } } }
    const float F = .62f; for (int k = 0; k < 8; k++) { b.tint = {206, 202, 196}; b.tri({0, 0, F}, R(3.40f, k, F), R(3.40f, k + 1, F), M_HEX); }
    const Tint DK{52, 58, 50}, SL{186, 186, 182}, CU{176, 206, 190}; const float ZE = 4.22f;      // eaves
    for (int k = 0; k < 8; k++) { const float a = A0 + k * PI / 4; const vec3 p = R(3.22f, k, 0); b.frame({PC.x + p.x, PC.y + p.y, PZ}, a); b.tint = grey(k + 990, .30f); b.box({-.15f, -.15f, F}, {.15f, .15f, F + .16f}, G, 16); b.tint = DK; b.box({-.09f, -.09f, F + .16f}, {.09f, .09f, ZE - .05f}, M_PAINT, 48); b.box({-.115f, -.115f, F + .16f}, {.115f, .115f, F + .42f}, M_PAINT, 16); b.box({-.115f, -.115f, ZE - .95f}, {.115f, .115f, ZE - .87f}, M_PAINT);
        for (int e = 0; e < 2; e++) { const float s = e ? 1.f : -1.f; const float ya = s * (PI / 2 + PI / 8); b.frame({PC.x + p.x, PC.y + p.y, PZ}, a + ya); std::vector<vec3> t; for (int i = 0; i <= 5; i++) { const float u = i / 5.f * PI / 2; t.push_back({.08f + .62f * (1 - std::cos(u)), 0, ZE - .80f + .66f * std::sin(u)}); } for (int i = 0; i < 5; i++) { const vec3 A = t[size_t(i)], B = t[size_t(i) + 1], n = normalize(vec3{-(B.z - A.z), 0, B.x - A.x}) * .045f, y{0, .035f, 0}; b.quad(A - n - y, B - n - y, B + n - y, A + n - y, M_PAINT); b.quad(B - n + y, A - n + y, A + n + y, B + n + y, M_PAINT); b.quad(A + n - y, B + n - y, B + n + y, A + n + y, M_PAINT); b.quad(B - n - y, A - n - y, A - n + y, B - n + y, M_PAINT); } } }
    b.frame({PC.x, PC.y, PZ}); auto ring = [&](float r0, float z0, float r1, float z1, Mat m, Tint t) { b.tint = t; for (int k = 0; k < 8; k++) b.quad(R(r0, k, z0), R(r0, k + 1, z0), R(r1, k + 1, z1), R(r1, k, z1), m); };
    ring(3.32f, ZE - .22f, 3.32f, ZE + .06f, M_PAINT, DK); { b.tint = DK; for (int k = 0; k < 8; k++) { b.quad(R(3.12f, k + 1, ZE - .22f), R(3.12f, k, ZE - .22f), R(3.12f, k, ZE + .06f), R(3.12f, k + 1, ZE + .06f), M_PAINT); b.quad(R(3.12f, k, ZE - .22f), R(3.12f, k + 1, ZE - .22f), R(3.32f, k + 1, ZE - .22f), R(3.32f, k, ZE - .22f), M_PAINT); } }
    // rafters and boards below, slates above: rings of doubling pitch
    const float RR[7] = {4.05f, 3.4f, 2.7f, 2.0f, 1.5f, 1.05f, .62f}, ZZ[7] = {ZE, ZE + .24f, ZE + .56f, ZE + .92f, ZE + 1.22f, ZE + 1.50f, ZE + 1.78f}; const float eave = .045f; ring(4.05f, ZE - .13f, 4.07f, ZE + .02f, M_PAINT, {60, 64, 58});
    for (int j = 0; j < 6; j++) { const int n = std::max(2, int(length(vec2{RR[j] - RR[j + 1], ZZ[j + 1] - ZZ[j]}) / .19f + .5f)); for (int i = 0; i < n; i++) { const float f0 = float(i) / n, f1 = float(i + 1) / n + .10f / n, r0 = mixf(RR[j], RR[j + 1], f0) + .02f, r1 = mixf(RR[j], RR[j + 1], f1), z0 = mixf(ZZ[j], ZZ[j + 1], f0), z1 = mixf(ZZ[j], ZZ[j + 1], f1); const uint8_t v = uint8_t(170 + 40 * hashf(j * 9 + i, 4)); ring(r0, z0 + .030f, r1, z1 + .010f, M_SLATE, {v, v, uint8_t(v * .97f)}); ring(r0, z0 - .004f, r0, z0 + .030f, M_SLATE, {110, 110, 108}); }
        b.tint = {92, 78, 62}; for (int k = 0; k < 8; k++) b.quad(R(RR[j + 1], k, ZZ[j + 1] - eave), R(RR[j + 1], k + 1, ZZ[j + 1] - eave), R(RR[j], k + 1, ZZ[j] - eave), R(RR[j], k, ZZ[j] - eave), M_WOOD); }
    for (int k = 0; k < 8; k++) { std::vector<vec3> t, u; for (int j = 0; j < 7; j++) { t.push_back(R(RR[j], k, ZZ[j] + .035f)); u.push_back(R(RR[j] - .03f, k, ZZ[j] - .09f)); } b.tint = {150, 156, 156}; b.tube(t, .032f, 6, M_COPPERDARK); b.tint = {84, 72, 58}; b.tube(u, .05f, 4, M_WOOD); for (int e = 1; e < 4; e++) { const vec3 a = mix(R(3.95f, k, ZE - .07f), R(3.95f, k + 1, ZE - .07f), e / 4.f), c = mix(R(.7f, k, ZZ[6] - .16f), R(.7f, k + 1, ZZ[6] - .16f), e / 4.f), m0 = mix(R(2.0f, k, ZZ[3] - .09f), R(2.0f, k + 1, ZZ[3] - .09f), e / 4.f); b.tube({a, m0, c}, .032f, 4, M_WOOD); } }
    // lantern: panelled base, eight louvred openings, a bell roof and a finial
    const float L0 = ZZ[6] - .12f; ring(.70f, L0, .66f, L0 + .34f, M_VERDIGRIS, CU); ring(.72f, L0 + .34f, .72f, L0 + .40f, M_VERDIGRIS, CU); ring(.66f, L0 + .34f, .72f, L0 + .34f, M_VERDIGRIS, CU); ring(.72f, L0 + .40f, .58f, L0 + .42f, M_VERDIGRIS, CU); ring(.54f, L0 + .40f, .54f, L0 + 1.04f, M_DARK, {40, 44, 40});
    for (int k = 0; k < 8; k++) { b.tint = CU; const float a = A0 + k * PI / 4; const vec3 p = R(.60f, k, 0); b.frame({PC.x + p.x, PC.y + p.y, PZ}, a); b.box({-.06f, -.07f, L0 + .40f}, {.05f, .07f, L0 + 1.02f}, M_VERDIGRIS, 48); b.frame({PC.x, PC.y, PZ}); for (int i = 0; i < 6; i++) { const float z = L0 + .46f + .092f * i; b.quad(R(.60f, k, z), R(.60f, k + 1, z), R(.55f, k + 1, z + .07f), R(.55f, k, z + .07f), M_VERDIGRIS); } }
    ring(.60f, L0 + 1.00f, .76f, L0 + 1.06f, M_VERDIGRIS, CU); ring(.76f, L0 + 1.06f, .76f, L0 + 1.11f, M_VERDIGRIS, CU); { const float r[6] = {.78f, .60f, .42f, .27f, .13f, .05f}, z[6] = {1.11f, 1.17f, 1.29f, 1.45f, 1.62f, 1.70f}; for (int j = 0; j < 5; j++) ring(r[j], L0 + z[j], r[j + 1], L0 + z[j + 1], M_VERDIGRIS, CU); } b.lathe({{.05f, 1.69f}, {.05f, 1.74f}, {.085f, 1.79f}, {.10f, 1.85f}, {.07f, 1.92f}, {.025f, 1.96f}, {.018f, 2.12f}, {0, 2.2f}}, 10, {0, 0, L0}, M_VERDIGRIS); b.tint = {};
}
// ---- fence, posts, benches, planting -----------------------------------------------------------
void street(World& w) {
    auto& b = w.st; Rng g(1912); auto Z = [&](float x, float y) { return w.groundZ(x, y); };
    if (w.proto("sk_post") < 0) { Proto P; P.name = "sk_post"; P.nlod = 2; P.dist[0] = 45; P.dist[1] = 500; P.radius = 1.3f; for (int l = 0; l < 2; l++) { MeshBuilder m; const int n = l ? 1 : 7; const float h = .21f, H = 1.92f; m.tint = stoneTint({.40f, .385f, .355f});      // granite split and pointed, the arrises dressed
            auto V = [&](int s, int i, int j) { const float u = -h + 2 * h * i / n, z = -.3f + (H + .3f) * j / (l ? 1 : 30); const bool edge = i == 0 || i == n || (!l && j == 30); const float o = edge ? 0 : l ? 0 : .020f * hashf(s * 997 + i * 31 + j * 7, 3) - .003f; vec3 p{u, -h - o, z}; const float a = s * PI / 2, c = std::cos(a), q = std::sin(a); return vec3{p.x * c - p.y * q, p.x * q + p.y * c, p.z}; };
            for (int s = 0; s < 4; s++) for (int j = 0; j < (l ? 1 : 30); j++) for (int i = 0; i < n; i++) m.quad(V(s, i, j), V(s, i + 1, j), V(s, i + 1, j + 1), V(s, i, j + 1), G);
            for (int s = 0; s < 4; s++) { const float a = s * PI / 2, c = std::cos(a), q = std::sin(a); auto r = [&](vec3 p) { return vec3{p.x * c - p.y * q, p.x * q + p.y * c, p.z}; }; m.quad(r({-h, -h, H}), r({h, -h, H}), r({h - .05f, -h + .05f, H + .05f}), r({-h + .05f, -h + .05f, H + .05f}), G); } m.quad({-h + .05f, -h + .05f, H + .05f}, {h - .05f, -h + .05f, H + .05f}, {h - .05f, h - .05f, H + .05f}, {-h + .05f, h - .05f, H + .05f}, G);
            P.lod[l].v = m.v; P.lod[l].i = m.i; } w.addProto(std::move(P)); }
    std::vector<std::pair<vec2, vec2>> run; float y = 397.3f; for (vec2 q : GATE) { run.push_back({{FX, y}, {FX, q.x}}); for (float e : {q.x, q.y}) w.put("sk_post", {FX, e, Z(FX, e)}, hashf(int(e), 2) < .5f ? 0 : PI, 0, 0, {uint8_t(236 + g.i(19)), 244, 240}, 1, .5f); y = q.y; } run.push_back({{FX, y}, {FX, 506.5f}});
    const vec2 C[] = {{FX, 506.5f}, {-308.9f, 513.7f}, {-308.0f, 516.3f}, {-306.1f, 517.6f}, {-304.5f, 517.3f}, {-300.96f, 513.9f}}; for (int k = 0; k < 5; k++) run.push_back({C[k], C[k + 1]}); const vec2 D[] = {{-300.96f, 518.73f}, {-304.1f, 521.9f}, {-305.3f, 524.6f}, {-305.0f, 530.6f}}; for (int k = 0; k < 3; k++) run.push_back({D[k], D[k + 1]});
    for (auto& r : run) { const float L = length(r.second - r.first); const vec2 d = (r.second - r.first) * (1 / L); const float yaw = std::atan2(d.y, d.x); const int n = std::max(1, int(L / 2.44f + .5f)); const float s = L / n;
        for (int k = 0; k < n; k++) { const vec2 a = r.first + d * (s * k), c = r.first + d * (s * (k + 1)), m = (a + c) * .5f; const float za = Z(a.x, a.y), zc = Z(c.x, c.y), h = .13f, o = .13f; const vec2 q{d.y * o, -d.x * o}; b.frame({0, 0, 0}); b.tint = grey(int(m.y * 7) + 300, .27f); auto V = [&](vec2 p, float e, float z) { return vec3{p.x + q.x * e, p.y + q.y * e, z}; };      // granite kerb under the fence
            b.quad(V(a, 1, za - .1f), V(c, 1, zc - .1f), V(c, 1, zc + h), V(a, 1, za + h), G); b.quad(V(c, -1, zc - .1f), V(a, -1, za - .1f), V(a, -1, za + h), V(c, -1, zc + h), G); b.quad(V(a, 1, za + h), V(c, 1, zc + h), V(c, -1, zc + h), V(a, -1, za + h), G);
            if (w.proto("rp_iron") >= 0) w.put("rp_iron", {m.x, m.y, (za + zc) * .5f + h - .03f}, yaw, 0, 0, {}, s / 2.44f, .5f); const vec3 A{a.x, a.y, za}, B{c.x, c.y, zc}, U{0, 0, 1.45f}; for (vec3 v : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(v); } }
    b.tint = {};
    static const vec2 LAMPS[] = {vec2{-298.5f, 409}, {-291.2f, 434.5f}, {-298.3f, 456}, {-291.0f, 478}, {-263.9f, 407}, {-257.2f, 432}, {-263.9f, 456}, {-257.3f, 480}, {-283.5f, 494.6f}, {-268.5f, 480.5f}, {-288.5f, 507.6f}, {-262.6f, 508.6f}, {-254.0f, 528.8f}};
    auto bench = [&](float x, float yy, float yaw) { const float seed = g.f(); for (vec2 q : LAMPS) if (std::fabs(q.x - x) < .8f && std::fabs(q.y - yy) < 1.6f) return; /* a lamp has this place */ if (w.proto("wf_bench") >= 0) w.put("wf_bench", {x, yy, Z(x, yy)}, yaw, 0, 0, {}, 1, seed); };      // the bench looks to its -y; it is 2.44 m long
    for (float s = 405.2f; s < 433; s += 2.52f) bench(FX + .62f, s, PI / 2); for (int k = 0; k < 3; k++) g.f();
    for (float s = 408; s < 482; s += 13.6f) for (int k = 0; k < 3; k++) { bench(-290.75f, s + k * 2.52f, -PI / 2); if (s + 6 < 482) bench(-264.05f, s + 6.2f + k * 2.52f, PI / 2 * 1); bench(-257.0f, s + 2.5f + k * 2.52f, -PI / 2); }
    // the borders: rhododendrons and laurel behind the fence, low things on the ledge and in the planters
    auto row = [&](float x, float y0, float y1, float step, float r0, float r1, float h0, float h1) { for (float s = y0; s < y1; s += step * g.range(.8f, 1.15f)) { bool gate = false; for (vec2 q : GATE) gate |= s > q.x - .6f && s < q.y + .6f; if (gate) continue; const int k = g.i(10); plant(w, k < 6 ? "rhodo" : k < 8 ? "laurel" : k == 8 ? "yewloose" : "azalea", x + g.range(-.35f, .35f), s, g.range(r0, r1), g.range(h0, h1), {uint8_t(222 + g.i(30)), uint8_t(226 + g.i(28)), 226}); } };
    row(-308.1f, 437.6f, 512, 1.25f, .70f, 1.15f, 1.2f, 2.1f); row(-307.7f, 398, 403.6f, 1.2f, .6f, .9f, 1.0f, 1.5f); row(-251.7f, 415.5f, 497.8f, 1.7f, .55f, .85f, .8f, 1.35f);
    for (float s = 415; s < 499; s += g.range(.9f, 1.5f)) { bool at = false; for (float q : BUT) at |= std::fabs(s - q) < 1.15f; if (at) continue; const int k = g.i(8); plant(w, k < 3 ? "yewloose" : k < 5 ? "euonymus" : k == 5 ? "open" : "leucothoe", -249.35f + g.range(-.25f, .25f), s, g.range(.5f, .85f), k == 5 ? g.range(1.3f, 2.1f) : g.range(.6f, 1.3f), {}, ledgeZ(s) - .02f); }
    for (float x = -290; x < -263; x += g.range(1.2f, 1.9f)) plant(w, g.i(3) ? "yewloose" : "azalea", x, 395.f + g.range(-.6f, .6f), g.range(.5f, .8f), g.range(.6f, 1.0f)); for (float x = -308; x < -297.5f; x += g.range(1.1f, 1.7f)) plant(w, g.i(2) ? "azalea" : "barberry", x, 395.f + g.range(-.5f, .5f), g.range(.4f, .65f), g.range(.5f, .8f)); for (float x = -257; x < -251.5f; x += 1.3f) plant(w, "yewloose", x, 394.9f, .7f, .9f);
    for (float s = 513.2f; s < 526.5f; s += .9f) plant(w, "yewloose", -253.95f, s, .42f, .7f);
    // lamps along the two walks and at the stairs
    for (vec2 q : LAMPS) if (w.proto("rp_lamp") >= 0) { const float z = Z(q.x, q.y); w.put("rp_lamp", {q.x, q.y, z}, g.f() * 6.28f, 0, 0, {}, 1, .5f); w.lights.push_back({{q.x, q.y, z + 3.4f}, 15, {1.f, .76f, .48f}, 2400}); }
    if (w.proto("sakura_butterfield") >= 0) w.put("sakura_butterfield", {-254.55f, 407.95f, Z(-254.55f, 407.95f)}, -PI / 2, 0, 0, {216, 213, 205}, 1, .5f);
    if (w.proto("sakura_lantern") >= 0) w.put("sakura_lantern", {-273.0f, 516.3f, Z(-273.f, 516.3f)}, .3f, 0, 0, {186, 184, 174}, 1, .5f);
}
void hide(World& w) { for (auto& b : w.bld) if (std::fabs(b.c.x - PC.x) < 3 && std::fabs(b.c.y - PC.y) < 3 && b.hi.x - b.lo.x < 12) { b.hero = true; b.surf.clear(); } }      // the survey gives it the number of a building without one
void build(World& w) { const size_t i0 = w.st.i.size(); walls(w); ivies(w); pavilion(w); street(w); w.st.frame({0, 0, 0}); fprintf(stderr, "Sakura Park: %zuk static triangles\n", (w.st.i.size() - i0) / 3000); }
// what the lists put along the Drive and is not there in the street pictures of March 2024 and the aerial of 2025: young lindens (their pits lie empty), a shelter where a pole with a sign marks the stop, meters by the stop and on the island
void kerbside(World& w) {
    for (size_t k = 0; k < w.protos.size(); k++) { const std::string& s = w.protos[k].name; const bool stop = s == "bus_shelter" || s.rfind("stop_", 0) == 0, meter = s == "muni_meter"; if (!stop && !meter) continue; auto& v = w.inst[k]; v.erase(std::remove_if(v.begin(), v.end(), [&](auto& i) { return stop ? i.p.x > -322 && i.p.x < -308 && i.p.y > 400 && i.p.y < 440 : i.p.x > -326 && i.p.x < -311 && i.p.y > 397 && i.p.y < 545; }), v.end()); }
    for (size_t k = 0; k < w.protos.size(); k++) { const std::string& s = w.protos[k].name; if (s == "nyc_signal" || s == "street_pole" || s == "one_way" || s.rfind("blade_", 0) == 0 || s.rfind("parking_rule", 0) == 0 || s.rfind("cl_flyer", 0) == 0) { auto& v = w.inst[k]; v.erase(std::remove_if(v.begin(), v.end(), [](auto& i) { return i.p.x > -323 && i.p.x < -320 && i.p.y > 513.5f && i.p.y < 516; }), v.end()); } }      // no mast at the point of the island: the one on the park side reaches over the lanes
    if (w.proto("hydrant") >= 0) w.put("hydrant", {-316.6f, 505.2f, w.groundZ(-316.6f, 505.2f)}, PI, 0, 0, {}, 1, .5f);
    if (w.proto("bus_pole") >= 0) w.put("bus_pole", {-317.2f, 417.6f, w.groundZ(-317.2f, 417.6f)}, 0, 0, 0, {}, 1, .5f);
    auto& b = w.st; b.frame({0, 0, 0}); Rng g(2024); for (float y : PITS) { const vec2 c{-315.8f, y}; const float a = g.range(.72f, .85f), h = g.range(.95f, 1.25f); vec3 p[14]; for (int k = 0; k < 14; k++) { const float t = k * PI / 7, e = std::pow(std::fabs(std::cos(t)), .45f), f = std::pow(std::fabs(std::sin(t)), .45f), r = g.range(.90f, 1.05f); const vec2 q{c.x + a * r * (std::cos(t) < 0 ? -e : e), c.y + h * r * (std::sin(t) < 0 ? -f : f)}; p[k] = {q.x, q.y, w.groundZ(q.x, q.y) + .018f}; }
        b.tint = {198, 176, 158}; for (int k = 1; k < 13; k++) b.tri(p[0], p[k], p[k + 1], M_LITTER); } b.tint = {};
}
Own reg0({PAV}, hide), reg({PAV}, build, 1), reg2({}, kerbside, 2);
}
void sakuraGround(World& w) { if (!owned(PAV)) return; ground(w); w.trees.erase(std::remove_if(w.trees.begin(), w.trees.end(), [](const Tree& t) { return (t.p.x > -317 && t.p.x < -314 && t.p.y > 405 && t.p.y < 506) || length(vec2{t.p.x + 321.63f, t.p.y - 548.27f}) < .4f /* the city lists a pear and an elm on one spot; an elm stands there */; }), w.trees.end()); }
