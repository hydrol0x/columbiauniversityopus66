// The old court of Barnard's halls, shut in by Brooks (south), Hewitt (west), Reid (east) and the tower (north). No film and no photograph at hand shows its floor.
// From the lidar of 2017 and the state's aerial photograph: the raised walks and their heights, the steps down from them, the parapet in the west with its opening, the crowned floor, the red fields,
// the green middle with its ring of pale slabs and paved square, the four beds with rims, four trees with their heights, five evergreens, the roof of one storey before Brooks, something 1 x 2 m and
// 1.35 m high in the middle, a table in the north.
// Ours, because nothing shows it: the front of that storey (a caption of the nineties calls it Brooks' cloister), its door and lamps, that the thing in the middle is a tub, kinds of tree and shrub,
// benches, handrails, drains, bins.
#include "campus.h"
#include "railkit.h"
#include "uris.h"
#include <array>
#include <set>
namespace {
using uris::Wall; using uris::mul;
const float WE = -211.75f, XP = -209.6f, XC = -208.25f, XE = -180.55f, XW = -179.65f, EE = -175.65f, YS = -75.2f, YC = -71.25f, YD = -70.85f, YN = -44.9f, TX = -187.25f, TY = -47.55f, NW = 42.5f, FL = 42.35f, OPS = -59.3f, OPN = -55.6f, RIM = .28f;
const Tint PALE{226, 220, 206}, KERB{208, 204, 194}, RED{208, 178, 170}, STONE{206, 192, 176};
const vec4 BED[4] = {{-207.3f, -52.f, -200.95f, -45.f}, {-207.f, YD, -200.95f, -63.5f}, {-188.05f, YD, -181.f, -62.f}, {-187.5f, -57.f, -181.f, -49.6f}};      // x0 y0 x1 y1
const vec4 GREEN{-200.95f, -63.3f, -188.05f, -52.8f}, MID{-197.1f, -61.f, -191.9f, -55.3f};
float along(float y, std::initializer_list<vec2> L) { vec2 p = *L.begin(); for (vec2 q : L) { if (y <= q.x) return q.x - p.x < 1e-4f ? q.y : mixf(p.y, q.y, (y - p.x) / (q.x - p.x)); p = q; } return p.y; }
float eastWalk(float y) { return along(y, {{-75.2f, 42.35f}, {-70, 42.36f}, {-66, 42.42f}, {-62, 42.52f}, {-54, 42.52f}, {-52, 42.45f}, {-49.5f, 42.2f}, {-47, 42.2f}}); }
float westWalk(float y) { return along(y, {{-75.2f, 42.33f}, {-64, 42.33f}, {-61, 42.5f}, {-56, 42.5f}, {-54, 42.35f}, {-46, 42.35f}, {-44, NW}, {-39, NW}}); }
float court(float x, float y) { return std::max(41.90f, 42.18f - .013f * std::fabs(y + 57.5f) - (x < -195 ? .018f * (-195 - x) : .006f * (x + 195))); }
bool in(vec4 r, float x, float y, float e = 0) { return x > r.x + e && x < r.z - e && y > r.y + e && y < r.w - e; }
using Height = std::function<float(float, float)>;
// what lies in the cell of the grid whose middle is c, and how high; null: nothing of ours
const char* zone(vec2 c, Height& H) {
    if (c.x < WE || c.x > EE || c.y < YS || c.y > -39.85f || (c.x > TX && c.y > TY)) return nullptr;
    H = [](float x, float y) { return court(x, y); };
    if (c.y > -44) { H = [](float, float) { return NW; }; if (c.y < -43.2f) return "limestone"; for (float b : {-208.3f, -204.4f, -200.4f, -196.4f, -192.4f}) if (std::fabs(c.x - b) < .475f) return "limestone"; return "hallbrick"; }
    if (c.x > XW || (c.x > TX && c.y > -49.5f)) { H = [](float, float y) { return eastWalk(y); }; return c.x > XW && c.x < XW + .3f && c.y < -49.5f ? "limestone" : "hallbrick"; }
    if (c.x < XP) { H = [](float, float y) { return westWalk(y); }; return c.x > XP - .3f ? "limestone" : "hallbrick"; }
    if (c.y < YC) { H = [](float, float) { return FL; }; return "bluestone"; }
    if (c.x > XE) { const float t = c.x > -180.1f ? 1 / 3.f : 2 / 3.f; H = [t](float, float y) { return mixf(eastWalk(y), court(XE, y), t); }; return "limestone"; }
    if (c.y < YD) { H = [](float, float) { return 42.18f; }; return "limestone"; }
    if (c.x < XC && c.y > OPS && c.y < OPN) { const float t = (std::floor((c.x - XP) / .45f) + 1) / 4; H = [t](float, float y) { return mixf(westWalk(y), court(XC, y), t); }; return "limestone"; }
    if (c.y > YN) { const float t = c.y > -44.45f ? 1 / 3.f : 2 / 3.f; H = [t](float x, float) { return mixf(NW, court(x, YN), t); }; return "limestone"; }
    for (const vec4& b : BED) if (in(b, c.x, c.y)) { if (in(b, c.x, c.y, RIM)) { const float z = court((b.x + b.z) / 2, (b.y + b.w) / 2) + .36f; H = [z](float, float) { return z; }; return "mulch"; } return "tanpaver"; }
    if (in(MID, c.x, c.y)) return in(MID, c.x, c.y, .3f) ? "terracebrick" : "limestone"; if (in(GREEN, c.x, c.y)) return "lawn";
    for (const vec4 r : {vec4{-199.7f, -51.7f, -188.9f, -45.7f}, vec4{-199.7f, -70.5f, -188.9f, -64.5f}}) if (in(r, c.x, c.y)) return in(r, c.x, c.y, .35f) ? "hallbrick" : "limestone";
    return "tanpaver";
}
std::vector<std::array<vec3, 4>> riser;      // upright faces between the levels, found while the ground is laid and drawn with the stonework
// what remains of a triangle outside a rectangle
void outside(const SurfTri& t, vec4 r, std::vector<SurfTri>& o) {
    if (std::max({t.a.x, t.b.x, t.c.x}) <= r.x || std::min({t.a.x, t.b.x, t.c.x}) >= r.z || std::max({t.a.y, t.b.y, t.c.y}) <= r.y || std::min({t.a.y, t.b.y, t.c.y}) >= r.w) { o.push_back(t); return; }
    std::vector<vec3> p{t.a, t.b, t.c}; for (const vec3 e : {vec3{-1, 0, -r.x}, vec3{1, 0, r.z}, vec3{0, -1, -r.y}, vec3{0, 1, r.w}}) {
        std::vector<vec3> i, u; for (size_t k = 0; k < p.size(); k++) { const vec3 a = p[k], b = p[(k + 1) % p.size()]; const float d = a.x * e.x + a.y * e.y - e.z, f = b.x * e.x + b.y * e.y - e.z; (d > 0 ? u : i).push_back(a); if ((d > 0) != (f > 0)) { const vec3 x = mix(a, b, d / (d - f)); i.push_back(x); u.push_back(x); } }
        for (size_t k = 1; k + 1 < u.size(); k++) if (length(cross(u[k] - u[0], u[k + 1] - u[0])) > 1e-4f) o.push_back({u[0], u[k], u[k + 1]}); p.swap(i); if (p.size() < 3) return; }
}
}
// called while the world loads, before the walkable surface is indexed
void oldQuadGround(World& w) {
    if (!w.byBin(1082347)) return; riser.clear();
    for (auto& kv : w.ground) for (const vec4 r : {vec4{WE, YS, TX, -39.85f}, vec4{TX - .01f, YS, EE, TY}}) { std::vector<SurfTri> o; o.reserve(kv.second.size()); for (auto& t : kv.second) outside(t, r, o); kv.second.swap(o); }
    { std::vector<vec3> c; for (size_t k = 0; k + 3 < w.curbFaces.size(); k += 4) { const vec3 m = (w.curbFaces[k] + w.curbFaces[k + 2]) * .5f; if (m.x > WE && m.x < EE && m.y > YS && m.y < -39.85f && (m.x < TX || m.y < TY)) continue; c.insert(c.end(), w.curbFaces.begin() + long(k), w.curbFaces.begin() + long(k) + 4); } w.curbFaces.swap(c); }
    // one grid over the whole court, with a line wherever anything ends: so neighbours share their corners and no crack opens
    std::set<float> X{WE, XP - .3f, XP, XP + .45f, XP + .90f, XC, XE, -180.1f, XW, XW + .3f, EE, TX, -195.f}, Y{YS, YC, YD, OPS, OPN, YN, -44.45f, -44.f, -43.2f, -39.85f, TY, -49.5f, -57.5f, -70.f, -66.f, -64.f, -62.f, -61.f, -56.f, -54.f, -46.f};
    for (float b : {-208.3f, -204.4f, -200.4f, -196.4f, -192.4f}) X.insert(b - .475f), X.insert(b + .475f);
    auto cut = [&](vec4 r, float e) { X.insert(r.x), X.insert(r.z), Y.insert(r.y), Y.insert(r.w); if (e > 0) X.insert(r.x + e), X.insert(r.z - e), Y.insert(r.y + e), Y.insert(r.w - e); };
    for (const vec4& b : BED) cut(b, RIM); cut(GREEN, 0); cut(MID, .3f); cut({-199.7f, -51.7f, -188.9f, -45.7f}, .35f); cut({-199.7f, -70.5f, -188.9f, -64.5f}, .35f);
    auto list = [](const std::set<float>& s) { std::vector<float> r; for (float v : s) { if (!r.empty()) { if (v - r.back() < 2e-3f) continue; const float a = r.back(); const int n = int(std::ceil((v - a) / 2.f)); for (int k = 1; k < n; k++) r.push_back(mixf(a, v, float(k) / n)); } r.push_back(v); } return r; };
    const std::vector<float> x = list(X), y = list(Y); const size_t W = x.size() - 1, N = y.size() - 1; std::vector<Height> H(W * N); std::vector<const char*> S(W * N);
    for (size_t j = 0; j < N; j++) for (size_t i = 0; i < W; i++) { Height& h = H[j * W + i]; const char* s = S[j * W + i] = zone({(x[i] + x[i + 1]) / 2, (y[j] + y[j + 1]) / 2}, h); if (!s) continue; auto p = [&](size_t a, size_t b) { return vec3{x[a], y[b], h(x[a], y[b])}; }; auto& g = w.ground[s]; g.push_back({p(i, j), p(i + 1, j), p(i + 1, j + 1)}); g.push_back({p(i, j), p(i + 1, j + 1), p(i, j + 1)}); }
    auto face = [&](size_t a, size_t b, vec2 p, vec2 q) {      // a lies to the left of p -> q, b to the right; the face looks to the lower side
        if (!S[a] || !S[b]) return; float a0 = H[a](p.x, p.y), a1 = H[a](q.x, q.y), b0 = H[b](p.x, p.y), b1 = H[b](q.x, q.y); if (std::max(std::fabs(a0 - b0), std::fabs(a1 - b1)) < .004f || !strcmp(S[a], "mulch") || !strcmp(S[b], "mulch")) return;
        if (a0 + a1 < b0 + b1) std::swap(p, q), std::swap(a0, b1), std::swap(a1, b0); riser.push_back({vec3{p.x, p.y, b0 - .02f}, vec3{q.x, q.y, b1 - .02f}, vec3{q.x, q.y, std::max(a1, b1 - .02f)}, vec3{p.x, p.y, std::max(a0, b0 - .02f)}}); };
    for (size_t j = 0; j < N; j++) for (size_t i = 0; i < W; i++) { if (i + 1 < W) face(j * W + i, j * W + i + 1, {x[i + 1], y[j]}, {x[i + 1], y[j + 1]}); if (j + 1 < N) face((j + 1) * W + i, j * W + i, {x[i], y[j + 1]}, {x[i + 1], y[j + 1]}); }
    // trees: places, heights and widths from the lidar, kinds ours
    auto tree = [&](float tx, float ty, float dbh, const char* s) { Tree t; t.p = {tx, ty, court(tx, ty) + .36f}; t.dbh = dbh; t.species = s; w.trees.push_back(t); };
    tree(-203.4f, -49.1f, .50f, "maidenhair tree|h19.6"); tree(-185.1f, -66.6f, .38f, "Japanese zelkova|h11.8"); tree(-204.3f, -66.8f, .26f, "Callery pear|h10"); tree(-184.f, -52.7f, .10f, "Dwarf Maple|h4.6");
}
namespace {
void box(World& w, vec3 a, vec3 b, Mat m, Tint t, int skip = 0) { w.st.frame({0, 0, 0}); w.st.tint = t; w.st.box(a, b, m, skip); w.st.tint = {}; }
void stones(World& w, vec3 a, vec3 b, bool alongX, float len, Mat m, Tint t, int skip = 16) {      // a run of blocks with open joints, each a little off in tone
    const float L = alongX ? b.x - a.x : b.y - a.y; const int n = std::max(1, int(L / len + .5f)); for (int k = 0; k < n; k++) { const float p = L * k / n + .003f, q = L * (k + 1) / n - .003f, v = .92f + .10f * hashf(int(a.x * 13 + a.z * 7) + k * 5, int(a.y * 17) + k); box(w, alongX ? vec3{a.x + p, a.y, a.z} : vec3{a.x, a.y + p, a.z}, alongX ? vec3{a.x + q, b.y, b.z} : vec3{b.x, a.y + q, b.z}, m, mul(t, v), skip); }
}
void arcade(World& w, Wall& f, Wall& back, float L, const std::vector<Opening>& op, float z1) {      // one side of the cloister: outer face, the same openings from within, stone dressings
    std::vector<Opening> deep = op; for (auto& o : deep) o.z0 -= .06f; /* its sill lies under the floor */ f.on(RED); f.m.wall(0, L, 41.8f, z1, deep, .45f, M_BRICK_RED); f.off(); std::vector<Opening> in; for (size_t k = op.size(); k--;) { Opening o = op[k]; o.x = L - o.x; in.push_back(o); } back.on({232, 226, 214}); back.m.wall(0, L, 42.3f, 47.8f, in, 0, M_LIMESTONE); back.off();
    float s = -.05f; for (size_t k = 0; k <= op.size(); k++) { const float e = k < op.size() ? op[k].x - op[k].hw : L + .05f; f.box(s, e, -.05f, .02f, 41.8f, 42.85f, M_LIMESTONE, STONE, 8 | 16); const float sp = (k < op.size() ? op[k] : op.back()).z1 - op[0].hw; f.box(s, e + (k < op.size() ? .04f : 0), -.07f, .47f, sp - .17f, sp, M_LIMESTONE, STONE); if (k < op.size()) s = op[k].x + op[k].hw - .04f; }
    f.on(STONE); for (auto& o : op) { const float zc = o.z1 - o.hw, r0 = o.hw, r1 = o.hw + .24f; const int n = 14; for (int k = 0; k < n; k++) { const float a = PI - PI * k / n, b = PI - PI * (k + 1) / n; auto p = [&](float t, float r, float y) { return vec3{o.x + r * std::cos(t), y, zc + r * std::sin(t)}; }; f.m.quad(p(a, r0, -.03f), p(b, r0, -.03f), p(b, r1, -.03f), p(a, r1, -.03f), M_LIMESTONE); f.m.quad(p(a, r1, -.03f), p(b, r1, -.03f), p(b, r1, 0), p(a, r1, 0), M_LIMESTONE); f.m.quad(p(a, r0, 0), p(b, r0, 0), p(b, r0, -.03f), p(a, r0, -.03f), M_LIMESTONE); } } f.off();
    for (auto& o : op) f.box(o.x - .15f, o.x + .15f, -.08f, .01f, o.z1 - .02f, o.z1 + .42f, M_LIMESTONE, STONE, 8);
    f.box(-.05f, L + .05f, -.05f, .01f, 47.35f, 47.58f, M_LIMESTONE, STONE, 8); f.box(-.12f, L + .12f, -.12f, .01f, 47.98f, 48.06f, M_LIMESTONE, STONE, 8); f.box(-.20f, L + .20f, -.20f, .36f, 48.06f, 48.24f, M_LIMESTONE, STONE); f.box(0, L, 0, .32f, 48.24f, 48.86f, M_BRICK_RED, RED, 16); f.box(-.06f, L + .06f, -.06f, .38f, 48.86f, 49.04f, M_LIMESTONE, PALE);
}
void cloister(World& w) {
    const float x0 = -209.55f, x1 = -179.67f, yf = -71.3f, L = x1 - x0; std::vector<Opening> op; for (int k = 0; k < 7; k++) op.push_back({L / 2 + 4.1f * (k - 3), FL, 46.3f, 1.4f, true});
    Wall f(w, x1, yf, PI), b(w, x0, yf - .45f, 0); arcade(w, f, b, L, op, 48.f); const float D = yf - YS; const std::vector<Opening> e{{D - 2.2f, FL, 45.4f, .9f, true}}, u{{2.2f, FL, 45.4f, .9f, true}};
    { Wall a(w, x1, YS, PI / 2), c(w, x1 - .45f, yf, -PI / 2); arcade(w, a, c, D, u, 48.f); } { Wall a(w, x0, yf, -PI / 2), c(w, x0 + .45f, YS, PI / 2); arcade(w, a, c, D, e, 48.f); }
    auto& m = w.st; m.frame({0, 0, 0}); m.tint = {172, 164, 152}; const float y0 = YS + .02f, y1 = yf - .3f; m.quad({x0 + .3f, y0, 48.6f}, {x1 - .3f, y0, 48.6f}, {x1 - .3f, y1, 48.24f}, {x0 + .3f, y1, 48.24f}, M_ROOFTAR); m.tint = {236, 230, 218}; m.quad({x0, yf, 47.75f}, {x1, yf, 47.75f}, {x1, YS, 47.75f}, {x0, YS, 47.75f}, M_CONCRETE); m.tint = {};
    // beams under the ceiling on the piers, the door into the hall in the middle, a lantern on either side of it
    for (int k = 0; k <= 7; k++) { const float x = x1 - L / 2 - 4.1f * (k - 3.5f); if (k && k < 7) box(w, {x - .16f, YS, 47.35f}, {x + .16f, yf - .4f, 47.76f}, M_LIMESTONE, STONE, 32); }
    Wall h(w, x1, YS, PI); const float c = L / 2, q = .80f; for (float s : {-1.f, 1.f}) h.box(c + s * (q + .16f) - .16f, c + s * (q + .16f) + .16f, -.16f, .10f, FL, 45.55f, M_LIMESTONE, STONE, 8 | 16); h.box(c - q - .40f, c + q + .40f, -.20f, .10f, 45.55f, 45.90f, M_LIMESTONE, STONE, 8); h.box(c - q, c + q, -.04f, .10f, FL, 45.55f, M_PAINT, {38, 52, 46}, 8 | 16); h.box(c - q, c + q, -.075f, -.04f, 44.62f, 44.72f, M_PAINT, {48, 64, 56}, 8);
    h.quad(c - q + .08f, c + q - .08f, 44.79f, 45.47f, -.046f, M_GLASS, {40, 46, 46}); for (float s : {-1.f, 1.f}) { const float a = s < 0 ? c - q + .11f : c + .11f, d = a + .58f; h.quad(a, d, FL + 1.02f, FL + 2.1f, -.046f, M_GLASS, {34, 40, 40}); h.box(a, d, -.055f, -.04f, FL + .22f, FL + .82f, M_PAINT, {48, 64, 56}, 8); h.box(c + s * .055f - .012f, c + s * .055f + .012f, -.11f, -.04f, FL + .95f, FL + 1.25f, M_BRONZE, {190, 160, 100}, 8); }
    h.box(c - .006f, c + .006f, -.043f, -.04f, FL, 44.62f, M_SASH, {12, 14, 14}, 8); const Face F{{x1, YS, 0}, PI, L}; for (float s : {-1.f, 1.f}) { lanternSconce(w, F, c + s * 1.62f, 45.0f); light(w, fp(F, c + s * 1.62f, -.45f, 44.85f), WARM, 420, 7); }
}
void build(World& w) {
    if (!w.byBin(1082347) || riser.empty()) return; auto& m = w.st; m.frame({0, 0, 0}); m.tint = {214, 212, 206}; for (auto& r : riser) m.quad(r[0], r[1], r[2], r[3], M_GRANITE_PALE); m.tint = {}; Rng g(1907); cloister(w);
    // parapet of the west walk in two pieces, cheeks beside the steps in its opening
    for (vec2 r : {vec2{YC + .02f, OPS}, vec2{OPN, -43.7f}}) { stones(w, {-209.65f, r.x, 41.5f}, {-209.10f, r.y, 43.22f}, false, 1.9f, M_LIMESTONE, PALE); stones(w, {-209.72f, r.x - (r.x > -60 ? .05f : 0), 43.22f}, {-209.03f, r.y + .05f, 43.35f}, false, 1.3f, M_LIMESTONE, PALE, 0); }
    for (float y : {OPS - .30f, OPN}) box(w, {-209.10f, y, 41.5f}, {-208.05f, y + .30f, 42.66f}, M_LIMESTONE, PALE, 16);
    for (const vec4& b : BED) { const float z = court((b.x + b.z) / 2, (b.y + b.w) / 2), a = z - .4f, t = z + .45f, R = RIM + .02f; stones(w, {b.x, b.y, a}, {b.z, b.y + R, t}, true, 1.5f, M_GRANITE_PALE, KERB); stones(w, {b.x, b.w - R, a}, {b.z, b.w, t}, true, 1.5f, M_GRANITE_PALE, KERB); stones(w, {b.x, b.y + R, a}, {b.x + R, b.w - R, t}, false, 1.5f, M_GRANITE_PALE, KERB); stones(w, {b.z - R, b.y + R, a}, {b.z, b.w - R, t}, false, 1.5f, M_GRANITE_PALE, KERB); }
    // the ring of slabs in the grass: narrow ones across the way at half a step, square ones at the corners and where the middle axis crosses
    auto slab = [&](float x, float y, float a, float b) { const float z = court(x, y); box(w, {x - a / 2, y - b / 2, z - .08f}, {x + a / 2, y + b / 2, z + .012f}, M_GRANITE_PALE, mul(PALE, g.range(.88f, 1.f)), 16); };
    const float rx0 = -200.f, rx1 = -189.f, ry0 = -62.4f, ry1 = -53.7f, ax = -194.5f; for (float x : {rx0, ax, rx1}) for (float y : {ry0, ry1}) slab(x, y, 1.2f, 1.2f);
    for (float y : {ry0, ry1}) for (float x : {(rx0 + ax) / 2, (ax + rx1) / 2}) for (int k = -4; k <= 4; k++) slab(x + .45f * k, y, .28f, .9f); for (float x : {rx0, rx1}) for (int k = -8; k <= 8; k++) slab(x, (ry0 + ry1) / 2 + .435f * k, .9f, .28f); slab(ax, -54.75f, .9f, .28f); slab(ax, -61.45f, .9f, .28f);
    // the tub in the middle
    { const float x = ax, y = -57.6f, z = court(x, y); auto b = [&](float e, float a, float c, Tint t, int s = 0) { box(w, {x - .5f + e, y - 1.f + e, z + a}, {x + .5f - e, y + 1.f - e, z + c}, M_LIMESTONE, t, s); }; b(0, -.05f, .14f, PALE, 16); b(.06f, .14f, .62f, mul(PALE, .95f), 48); b(.01f, .62f, .74f, PALE); uris::slab(w, x - .40f, y - .90f, x + .40f, y + .90f, z + .745f, M_MULCH); for (float s : {-.5f, .5f}) plant(w, "yewloose", x, y + s, .42f, .60f, {}, z + .73f); }
    // iron drains where the floor is lowest, a bar grate in a frame
    for (vec2 q : {vec2{-208.f, -53.4f}, {-208.f, -61.4f}, {-194.3f, -45.25f}, {-180.80f, -58.f}, {-204.f, -62.4f}}) { const float z = court(q.x, q.y); box(w, {q.x - .20f, q.y - .20f, z - .05f}, {q.x + .20f, q.y + .20f, z + .004f}, M_IRON, {70, 68, 66}, 16); for (int k = 0; k < 6; k++) uris::slab(w, q.x - .155f + .054f * k, q.y - .15f, q.x - .125f + .054f * k, q.y + .15f, z + .006f, M_DARK, {16, 16, 16}); }
    // handrails: in the middle of the west steps, one at either end of the north steps
    { rk::Rail r = rk::pipe({34, 35, 38}, .0195f, M_SASH); r.h = .9f; r.ground = false; const float y = -57.45f; rk::rail(w, {{XP - .15f, y, westWalk(y)}, {XC + .15f, y, court(XC, y)}}, r); for (float x : {-199.4f, -188.3f}) rk::rail(w, {{x, -43.85f, NW}, {x, YN - .15f, court(x, YN)}}, r); }
    // benches on the red fields with their backs to the beds, a table, two bins by the wall
    if (w.proto("rv_stonebench") >= 0) for (vec2 q : {vec2{-200.2f, -48.6f}, {-188.35f, -50.5f}, {-200.2f, -67.4f}, {-188.8f, -67.4f}}) w.put("rv_stonebench", {q.x, q.y, court(q.x, q.y)}, 0, 0, 0, {226, 220, 210}, .72f, .3f);
    { const vec3 t{-196.4f, -47.f, court(-196.4f, -47.f)}; w.put("bc_table", t, .4f); for (int k = 0; k < 4; k++) { const float a = .4f + PI / 2 * k + g.range(0, .3f), r = g.range(.90f, 1.08f); w.put("bc_chair", {t.x + r * std::cos(a), t.y + r * std::sin(a), t.z}, a - PI / 2); } }
    for (float x : {-206.4f, -205.6f}) if (w.proto("trash_campus") >= 0) w.put("trash_campus", {x, -40.45f, NW}, PI);
    // evergreens: the five the lidar shows, low ones between them
    struct S { float x, y, r, h; const char* n; }; for (const S& s : {S{-206.0f, -54.5f, .75f, 2.3f, "yewcone"}, S{-205.9f, -60.3f, .75f, 2.3f, "yewcone"}, S{-184.5f, -60.f, .8f, 2.3f, "holly"}, S{-186.7f, -50.6f, .62f, 1.3f, "yewloose"}}) { float z = court(s.x, s.y); for (const vec4& b : BED) if (in(b, s.x, s.y)) z = court((b.x + b.z) / 2, (b.y + b.w) / 2) + .35f; else if (!in(b, s.x, s.y, -.8f) && &b == BED) { m.tint = {}; const int n = 16; for (int k = 0; k < n; k++) { const float a = 2 * PI * k / n, c = 2 * PI * (k + 1) / n, e = s.r + .15f; m.tri({s.x, s.y, z + .03f}, {s.x + e * std::cos(a), s.y + e * std::sin(a), z + .008f}, {s.x + e * std::cos(c), s.y + e * std::sin(c), z + .008f}, M_MULCH); } } plant(w, s.n, s.x, s.y, s.r, s.h, {}, z); }
    for (const vec4& b : BED) { const float z = court((b.x + b.z) / 2, (b.y + b.w) / 2) + .35f; for (float x = b.x + .95f; x < b.z - .7f; x += 1.35f) for (float y = b.y + .95f; y < b.w - .7f; y += 1.35f) { const vec2 q{x + g.range(-.2f, .2f), y + g.range(-.2f, .2f)}; const float r = g.range(.42f, .62f); bool free = g.f() < .72f && length(q - vec2{-186.7f, -50.6f}) > 1.2f; for (auto& t : w.trees) free &= length(q - vec2{t.p.x, t.p.y}) > .95f; if (free) plant(w, g.f() < .6f ? "yewloose" : "leucothoe", q.x, q.y, r, r * g.range(.9f, 1.3f), {}, z); } }
}
Own reg({}, build, 2);
}
