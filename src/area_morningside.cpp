// Morningside Park, 110th to 123rd Street, and the streets on its east side: the great retaining wall of 1882 with its bays and buttresses, the stairs
// down from Morningside Drive, paths, pond, courts and fences. The ground is cooked by tools/cook_morningside.py; the outcrops are built in
// src/area_morningside_rock.cpp. What stands where was read from the 2017 lidar, the aerial, OpenStreetMap and the photographs of the landmark report LP-2254.
#include "stairfoot.h"
#include "groundlip.h"
#include "campus.h"
#include "parkground.h"
#include "render.h"
#include <functional>
static park::Ground G; static Json J;
bool inMorningside(float x, float y) { return G.in(x, y); }
static float ss(float a, float b, float x) { return smoothstep(a, b, x); }
static uint8_t u8(float x) { return uint8_t(clampf(x, 0, 255)); }
static Tint tone(Tint t, float r, float g, float b) { return {u8(t.r * r), u8(t.g * g), u8(t.b * b)}; }
static std::vector<vec2> pts(const Json& P) { std::vector<vec2> r; for (size_t i = 0; i < P.size(); i++) r.push_back({P[i][0].f(), P[i][1].f()}); return r; }

void morningsideLoad(World& w) {
    if (!G.read(w, "morningpark")) return;
    J = Json::parse(readText(assetPath("assets/world/morningpark.json")));
    for (auto& kv : w.feat.o) if (kv.first == "parkwalls") {      // its walls were coarse lines; ours replace them
        std::vector<Json> a; for (auto& q : kv.second.a) { float x = 0, y = 0, n = float(std::max<size_t>(1, q.a.size())); for (auto& p : q.a) { x += p[0].f() / n; y += p[1].f() / n; } if (!(x > 230 && std::fabs(y) < 620)) a.push_back(q); }
        kv.second.a.swap(a); }
}

// ---- a line with a normal: everything along it is placed by the length from its start ------------------------------------
namespace { struct Line {
    std::vector<vec2> p, n; std::vector<float> s, top, bot; float L = 0;      // n: mitred normal on the left (the park's side)
    explicit Line(const std::vector<vec2>& q) : p(q) { init(); }
    explicit Line(const Json& W) : p(pts(W["p"])) { for (size_t i = 0; i < p.size(); i++) { top.push_back(W["top"][i].f()); bot.push_back(W["bot"][i].f()); } init(); }
    void init() {
        s.assign(p.size(), 0); n.resize(p.size()); for (size_t i = 1; i < p.size(); i++) s[i] = s[i - 1] + length(p[i] - p[i - 1]); L = s.empty() ? 0 : s.back();
        for (size_t i = 0; i < p.size(); i++) { vec2 a = i ? normalize(p[i] - p[i - 1]) : normalize(p[1] - p[0]), b = i + 1 < p.size() ? normalize(p[i + 1] - p[i]) : a, na{-a.y, a.x}, nb{-b.y, b.x}, m = normalize(na + nb); n[i] = m * (1 / std::max(.6f, dot(m, nb))); }
    }
    size_t seg(float d) const { size_t i = 0; while (i + 2 < s.size() && s[i + 1] <= d) i++; return i; }
    float frac(size_t i, float d) const { float l = s[i + 1] - s[i]; return l < 1e-4f ? 0 : clampf((d - s[i]) / l, 0, 1); }
    vec2 at(float d, float o) const { size_t i = seg(d); float u = frac(i, d); vec2 q = p[i] + (p[i + 1] - p[i]) * u, m = n[i] * (1 - u) + n[i + 1] * u; return q + m * o; }
    vec2 dir(float d) const { size_t i = seg(d); return normalize(p[i + 1] - p[i]); }
    float val(const std::vector<float>& v, float d) const { size_t i = seg(d); return mixf(v[i], v[i + 1], frac(i, d)); }
    std::vector<float> corners() const { std::vector<float> c{0}; for (size_t i = 1; i + 1 < p.size(); i++) if (dot(normalize(p[i] - p[i - 1]), normalize(p[i + 1] - p[i])) < .955f && s[i] - c.back() > .5f && L - s[i] > .5f) c.push_back(s[i]); c.push_back(L); return c; }
}; }

// ---- stones --------------------------------------------------------------------------------------------------------------
// One stone of a wall: its outline (counter-clockwise from the front) with joints round it and a broken face. l 0: rim and broken face, 1: a flat face.
namespace { struct Stone { std::vector<vec3> q; vec3 n; Tint t; float joint, relief; uint32_t seed; }; }
static uint32_t pv(MeshBuilder& m, vec3 p, vec3 n, float u, float v) { uint32_t k = m.vert(p, n, u, v, M_ROCK); m.v[k].ex[0] = 255; m.v[k].ex[1] = 128; m.v[k].ex[2] = 255; m.v[k].ex[3] = 255; return k; }
static void putStone(MeshBuilder& m, const Stone& s, int l) {
    const size_t N = s.q.size(); vec3 c{0, 0, 0}; for (auto& q : s.q) c = c + q * (1.f / N); vec3 U = normalize(s.q[1] - s.q[0]); U = normalize(U - s.n * dot(U, s.n)); vec3 V = cross(s.n, U); float uo = (s.seed % 977) * .173f, vo = (s.seed / 977 % 991) * .191f, tl = ((s.seed / 7 % 100) / 50.f - 1) * .12f;
    auto uv = [&](vec3 p, float& a, float& b) { vec3 d = p - c; float x = dot(d, U), y = dot(d, V); a = x + tl * y + uo; b = y - tl * x + vo; };
    m.tint = s.t; float a, b; std::vector<vec3> o(N), in(N); auto H = [&](size_t k) { return hashf(int(s.seed), int(k) + 11); };
    for (size_t k = 0; k < N; k++) { vec3 d = c - s.q[k]; float L = length(d); o[k] = s.q[k] + d * (std::min(.45f, s.joint * 1.2f / L)); }
    if (l) { uint32_t k0 = uint32_t(m.v.size()); for (size_t k = 0; k < N; k++) { uv(o[k], a, b); pv(m, o[k] + s.n * (s.relief * .35f), s.n, a, b); } for (uint32_t k = 1; k + 1 < N; k++) m.i.insert(m.i.end(), {k0, k0 + k, k0 + k + 1}); return; }
    for (size_t k = 0; k < N; k++) { vec3 d = c - o[k]; float L = length(d); in[k] = o[k] + d * std::min(.55f, (.035f + .05f * H(k)) / L) + s.n * (s.relief * (.25f + .75f * H(k + 20))); }
    vec3 mid = c + s.n * (s.relief * (.8f + .7f * H(50))) + U * ((H(51) - .5f) * .25f) * length(s.q[1] - s.q[0]); std::vector<vec3> fn(N); vec3 sm{0, 0, 0}; for (size_t k = 0; k < N; k++) { fn[k] = normalize(cross(in[k] - mid, in[(k + 1) % N] - mid)); sm = sm + fn[k]; } sm = normalize(sm);
    uv(mid, a, b); uint32_t im = pv(m, mid, sm, a, b); std::vector<uint32_t> ii(N); for (size_t k = 0; k < N; k++) { vec3 e = normalize(normalize(fn[k] + fn[(k + N - 1) % N]) * 1.4f + normalize(in[k] - mid) * .45f); uv(in[k], a, b); ii[k] = pv(m, in[k], e, a, b); }
    for (size_t k = 0; k < N; k++) m.i.insert(m.i.end(), {im, ii[k], ii[(k + 1) % N]});
    Tint t0 = m.tint; m.tint = tone(t0, .82f, .82f, .82f); for (size_t k = 0; k < N; k++) { size_t j = (k + 1) % N; vec3 e0 = o[k] - s.n * .05f, e1 = o[j] - s.n * .05f, nn = normalize(cross(e1 - e0, in[k] - e0)); uv(e0, a, b); uint32_t A = pv(m, e0, normalize(nn + s.n * .4f), a, b); uv(e1, a, b); uint32_t B = pv(m, e1, normalize(nn + s.n * .4f), a, b); m.i.insert(m.i.end(), {A, B, ii[j], A, ii[j], ii[k]}); } m.tint = t0;
}
// The colour of a stone: dark grey with some brown and a few pale ones; green and nearly black toward the foot, where the wall stays wet
static Tint stoneTint(uint32_t h, float up) {
    float a = (h % 1000) / 1000.f, b = (h / 1000 % 1000) / 1000.f, k = .62f + .55f * a * a + (b > .93f ? .35f : 0.f), wet = 1 - ss(.3f, 3.2f, up + (a - .5f) * 1.2f); float r = 1, g = 1, bl = 1;
    if (b < .16f) { r = 1.05f; bl = .93f; } else if (b < .30f) { r = .98f; bl = 1.015f; } const float moss = wet * (b > .55f ? 1.f : .35f); r *= 1 - .22f * wet - .03f * moss; g *= 1 - .20f * wet; bl *= 1 - .23f * wet - .06f * moss; return tone({150, 149, 147}, k * r, k * g, k * bl);
}
// The stones of a strip of wall between d0 and d1 (no sharp corner inside). rubble: beds that waver, stones of all sizes; coursed: long stones in level beds
static void strip(const Line& c, float d0, float d1, bool coursed, int seed, float under, const std::function<vec3(float, float)>& at, std::vector<Stone>& out) {
    const float P = coursed ? .40f : .47f; auto bed = [&](int k, float d) { float z = (k + (coursed ? .30f : .36f) * (hashf(k, seed) - .5f)) * P; return coursed ? z : z + .34f * (fbm2(d * .62f + k * 3.3f, seed * 1.7f, 2) - .5f); };
    float zmin = 1e9f, zmax = -1e9f; for (int i = 0; i <= 8; i++) { float d = mixf(d0, d1, i / 8.f); zmin = std::min(zmin, c.val(c.bot, d)); zmax = std::max(zmax, c.val(c.top, d)); }
    for (int k = int(std::floor((zmin - .5f) / P)); k * P < zmax + .3f; k++) {
        std::vector<float> j{d0}; Rng g(uint64_t(k + 4000) * 7919 + uint64_t(seed) * 104729 + uint64_t(int(d0 * 10) + 90000)); while (d1 - j.back() > .02f) { float wd = coursed ? g.range(.75f, 2.0f) : g.f() < .28f ? g.range(.95f, 1.45f) : g.range(.42f, .90f); if (d1 - j.back() < wd * 1.45f) wd = d1 - j.back(); j.push_back(j.back() + wd); }
        for (size_t i = 0; i + 1 < j.size(); i++) {
            float a = j[i], b = j[i + 1], m = (a + b) / 2, lo = c.val(c.bot, m), hi0 = c.val(c.top, a) - under, hi1 = c.val(c.top, b) - under; if (bed(k + 1, m) < lo - .25f || bed(k, m) > std::min(hi0, hi1) - .07f) continue;
            float sa = i ? (coursed ? .02f : .13f) * (g.f() - .5f) : 0; (void)sa; const uint32_t h = hash2(k * 131 + seed, int(m * 37)); int cut = !coursed && b - a > .55f && h % 100 < 34 ? 2 : 1; float f = .38f + .24f * ((h / 100) % 100) / 100.f;
            auto lean = [&](float d, bool end, int row) { return end ? 0.f : (coursed ? .015f : .24f) * (hashf(row * 17 + seed, int(d * 53)) - .5f); };
            for (int q = 0; q < cut; q++) {
                auto Z = [&](float d, bool up) { float z0 = bed(k, d), z1 = bed(k + 1, d), z = up ? (cut == 2 && !q ? mixf(z0, z1, f) : z1) : (q ? mixf(z0, z1, f) : z0); return std::min(z, mixf(hi0, hi1, clampf((d - a) / (b - a), 0, 1))); };
                float a0 = a + lean(a, i == 0, k), a1 = a + lean(a, i == 0, k + 1), b0 = b + lean(b, i + 2 == j.size(), k), b1 = b + lean(b, i + 2 == j.size(), k + 1); if (cut == 2) { float am = mixf(a0, a1, f), bm = mixf(b0, b1, f); if (!q) { a1 = am; b1 = bm; } else { a0 = am; b0 = bm; } }
                Stone s; const float mb = (a0 + b0) / 2, mt = (a1 + b1) / 2; for (auto e : {std::pair<float, bool>{a0, false}, {mb, false}, {b0, false}, {b1, true}, {mt, true}, {a1, true}}) s.q.push_back(at(e.first, Z(e.first, e.second)));
                if (s.q[4].z - s.q[1].z < .06f) continue; std::reverse(s.q.begin(), s.q.end()); s.n = normalize(cross(s.q[2] - s.q[0], s.q[4] - s.q[1])); s.seed = h + uint32_t(q) * 77777u; s.joint = coursed ? .010f : .017f; s.relief = coursed ? .075f : .070f; s.t = stoneTint(hash2(int(h), q), s.q[4].z - lo); out.push_back(std::move(s)); } } }
}
static void lodStones(Proto& P, const std::vector<Stone>& S, vec3 o) { for (int l = 0; l < 2; l++) { MeshBuilder m; m.i.swap(P.lod[l].i); m.v.swap(P.lod[l].v); m.frame(o * -1.f); for (auto& s : S) putStone(m, s, l); m.tint = {}; P.lod[l].v = std::move(m.v); P.lod[l].i = std::move(m.i); } }
static void wallQuad(MeshBuilder& m, vec3 a, vec3 b, vec3 c, vec3 d, float u0, float u1, Mat mt) { m.quad(a, b, c, d, mt); size_t k = m.v.size() - 4; m.v[k].u = m.v[k + 3].u = u0; m.v[k + 1].u = m.v[k + 2].u = u1; for (size_t i = k; i < k + 4; i++) { m.v[i].ex[0] = 255; m.v[i].ex[1] = 128; m.v[i].ex[2] = 255; m.v[i].ex[3] = 255; } }
static void solid(World& w, vec3 a, vec3 b, vec3 c, vec3 d) { for (vec3 q : {a, b, c, a, c, d}) w.colTri.push_back(q); }

static const float HALF = .28f;      // the cook places every wall by its centre line and a thickness of .56 m at the top
static size_t nStones = 0;
static float batterOf(const std::string& k) { return k == "main" ? .10f : k == "bay" ? .055f : .02f; }
static void wall(World& w, const Json& W, int id) {
    Line c(W); const std::string kind = W["kind"].s; const bool bay = kind == "bay", stair = kind == "stair"; const float bat = batterOf(kind); auto& m = w.st; m.frame({0, 0, 0}); if (c.L < .3f) return;
    const float under = bay ? .62f : stair ? -.62f : .06f;      // stones end this far below the level of the street (a stair's walls rise above its steps)
    auto at = [&](float d, float z) { vec2 q = c.at(d, HALF + bat * std::max(0.f, c.val(c.top, d) - z)); return vec3{q.x, q.y, z}; }; auto cs = c.corners();
    // faces, in pieces of some 12 m that change their detail together
    for (size_t e = 0; e + 1 < cs.size(); e++) { int n = std::max(1, int((cs[e + 1] - cs[e]) / 12 + .5f)); for (int k = 0; k < n; k++) {
            const float a = mixf(cs[e], cs[e + 1], float(k) / n), b = mixf(cs[e], cs[e + 1], float(k + 1) / n); std::vector<Stone> S; strip(c, a, b, bay || stair, id * 31 + 5, under, at, S); if (S.empty()) continue; nStones += S.size();
            vec3 lo{1e9f, 1e9f, 1e9f}, hi = lo * -1.f; for (auto& s : S) for (vec3 q : s.q) { lo = {std::min(lo.x, q.x), std::min(lo.y, q.y), std::min(lo.z, q.z)}; hi = {std::max(hi.x, q.x), std::max(hi.y, q.y), std::max(hi.z, q.z)}; } vec3 o = (lo + hi) * .5f;
            Proto P; P.name = "mp_wall" + std::to_string(id) + "_" + std::to_string(e) + "_" + std::to_string(k); P.tree = true; P.nlod = 3; P.dist[0] = 26; P.dist[1] = 110; P.dist[2] = 1e9f; P.radius = length(hi - lo) * .5f + .2f; lodStones(P, S, o);
            const int m2 = std::max(1, int((b - a) / 3 + .5f)); for (int l = 0; l < 3; l++) { MeshBuilder B; B.v.swap(P.lod[l].v); B.i.swap(P.lod[l].i); B.frame(o * -1.f); const float in = l < 2 ? -.045f : .012f; for (int q = 0; q < m2; q++) { float x0 = mixf(a, b, float(q) / m2), x1 = mixf(a, b, float(q + 1) / m2); auto V = [&](float d, float z) { vec3 p = at(d, z); vec2 r = c.at(d, 1) - c.at(d, 0); return p + vec3{r.x, r.y, 0} * in; };
                    B.tint = l < 2 ? Tint{44, 42, 38} : Tint{120, 119, 117}; float z0 = c.val(c.bot, x0) - .5f, z1 = c.val(c.bot, x1) - .5f; wallQuad(B, V(x1, z1), V(x0, z0), V(x0, c.val(c.top, x0) - under), V(x1, c.val(c.top, x1) - under), -x1, -x0, l < 2 ? M_CONCRETE : M_STONEWALL); } P.lod[l].v = std::move(B.v); P.lod[l].i = std::move(B.i); }
            int pid = w.addProto(std::move(P)); w.put(pid, o, 0, 0, 0, {}, 1, .5f);
            for (int q = 0; q < m2; q++) { float x0 = mixf(a, b, float(q) / m2), x1 = mixf(a, b, float(q + 1) / m2); solid(w, at(x0, c.val(c.bot, x0) - .5f), at(x1, c.val(c.bot, x1) - .5f), at(x1, c.val(c.top, x1) - under), at(x0, c.val(c.top, x0) - under)); } } }
    // mouldings, coping and the inner face: bands along the wall given by offsets from its middle and heights over the street
    auto band = [&](float o0, float z0, float o1, float z1, Mat mt, Tint t, float len = 1.6f) {
        for (size_t e = 0; e + 1 < cs.size(); e++) { int n = std::max(1, int((cs[e + 1] - cs[e]) / len + .5f)); for (int k = 0; k < n; k++) { float a = mixf(cs[e], cs[e + 1], float(k) / n), b = mixf(cs[e], cs[e + 1], float(k + 1) / n); vec2 a0 = c.at(a, o0), a1 = c.at(a, o1), b0 = c.at(b, o0), b1 = c.at(b, o1); float ta = c.val(c.top, a), tb = c.val(c.top, b); uint32_t h = hash2(id * 100 + int(e), k + int(z0 * 100)); float f = .86f + .2f * (h % 100) / 100.f; m.tint = tone(t, f, f, f * (.97f + .05f * (h / 100 % 100) / 100.f)); m.quad({b0.x, b0.y, tb + z0}, {a0.x, a0.y, ta + z0}, {a1.x, a1.y, ta + z1}, {b1.x, b1.y, tb + z1}, mt); } } };
    auto ends = [&](float o0, float o1, float z0, float z1, Mat mt, Tint t) { m.tint = t; for (int e = 0; e < 2; e++) { float d = e ? c.L : 0; vec2 a = c.at(d, e ? o0 : o1), b = c.at(d, e ? o1 : o0); float T = c.val(c.top, d); m.quad({a.x, a.y, T + z0}, {b.x, b.y, T + z0}, {b.x, b.y, T + z1}, {a.x, a.y, T + z1}, mt); } };
    const Tint DK{104, 101, 96}, CP{150, 146, 138};
    if (bay) { if (int(W["n"].f()) != 116) { const float F[][2] = {{HALF - .02f, -.66f}, {HALF + .07f, -.60f}, {HALF + .07f, -.50f}, {HALF + .15f, -.44f}, {HALF + .15f, -.34f}, {HALF + .24f, -.27f}, {HALF + .24f, -.12f}, {HALF + .10f, -.08f}, {HALF + .06f, -.06f}, {HALF + .06f, .16f}, {HALF + .10f, .16f}, {HALF + .10f, .30f}, {HALF + .06f, .33f}, {-HALF, .33f}, {-HALF, -.4f}}; for (size_t k = 0; k + 1 < 15; k++) band(F[k][0], F[k][1], F[k + 1][0], F[k + 1][1], k < 12 ? M_GRANITE_PALE : M_GRANITE_PALE, k < 10 ? DK : CP, k < 10 ? 1.9f : 1.5f); }
        else { const float F[][2] = {{HALF - .02f, -.66f}, {HALF + .10f, -.56f}, {HALF + .10f, -.42f}, {HALF + .22f, -.33f}, {HALF + .22f, -.16f}, {HALF + .08f, -.08f}, {HALF + .08f, .02f}, {-HALF, .02f}}; for (size_t k = 0; k + 1 < 8; k++) band(F[k][0], F[k][1], F[k + 1][0], F[k + 1][1], M_GRANITE_PALE, DK, 1.9f); } }
    else if (stair) { for (auto& f : {std::array<float, 4>{HALF + .05f, .62f, HALF + .05f, .78f}, std::array<float, 4>{HALF + .05f, .78f, -HALF - .05f, .78f}, std::array<float, 4>{-HALF - .05f, .78f, -HALF - .05f, .62f}, std::array<float, 4>{HALF, .62f, HALF + .05f, .62f}, std::array<float, 4>{-HALF - .05f, .62f, -HALF, .62f}}) band(f[0], f[1], f[2], f[3], M_GRANITE_PALE, CP, 1.5f); band(-HALF, .62f, -HALF, -.8f, M_STONEWALL, {112, 111, 109}, 3); ends(-HALF, HALF, -1.5f, .62f, M_STONEWALL, {112, 111, 109}); ends(-HALF - .05f, HALF + .05f, .62f, .78f, M_GRANITE_PALE, CP); }
    else { const float o = HALF + .05f; band(o, -.10f, o, .12f, M_GRANITE_PALE, DK); band(o, .12f, -o, .12f, M_GRANITE_PALE, DK); band(-o, .12f, -o, -.4f, M_GRANITE_PALE, DK); band(HALF - .04f, -.10f, o, -.10f, M_GRANITE_PALE, DK); ends(-o, o, -.4f, .12f, M_GRANITE_PALE, DK); }
    // the body's two ends down to the foot, a little into the earth behind: where a wall stops beside a stair or a bay one looked into it
    if (!stair) for (int e = 0; e < 2; e++) { const float d = e ? c.L - .01f : .01f, zb = c.val(c.bot, d) - .5f, zt = c.val(c.top, d) - (bay ? .5f : .08f); if (zt - zb < .3f) continue; const vec3 f0 = at(d, zb), f1 = at(d, zt); const vec2 b = c.at(d, -HALF - .35f); m.tint = {112, 111, 109}; if (e) m.quad(f0, {b.x, b.y, zb}, {b.x, b.y, zt}, f1, M_STONEWALL); else m.quad({b.x, b.y, zb}, f0, f1, {b.x, b.y, zt}, M_STONEWALL); }
    m.tint = {};
}
// Where one wall stops and the next begins, up to a metre on (at every bay): the strip between their faces, front and back, one wedge of masonry
static void joints(World& w, const Json& A) {
    struct End { int wall; vec2 mid; vec3 f0, f1, b0, b1; }; std::vector<End> E; for (size_t k = 0; k < A.size(); k++) { const std::string kind = A[k]["kind"].s; Line c(A[k]); if (kind == "stair" || c.L < .3f) continue; for (float d : {.01f, c.L - .01f}) { const float zb = c.val(c.bot, d) - .5f, zt = c.val(c.top, d) - (kind == "bay" ? .5f : .08f); auto P = [&](float o, float z) { const vec2 q = c.at(d, o); return vec3{q.x, q.y, z}; };
            const float h = std::max(0.f, zt - zb); E.push_back({int(k), c.at(d, 0), P(HALF + batterOf(kind) * h, zb), P(HALF, zt), P(-HALF, zb), P(-HALF, zt)}); } }
    auto& m = w.st; m.frame({0, 0, 0}); m.tint = {112, 111, 109}; for (size_t i = 0; i < E.size(); i++) for (size_t j = i + 1; j < E.size(); j++) { auto &p = E[i], &q = E[j]; if (p.wall == q.wall || length(p.mid - q.mid) > 1.1f) continue; m.quad(p.f0, q.f0, q.f1, p.f1, M_STONEWALL); m.quad(p.b0, q.b0, q.b1, p.b1, M_STONEWALL); } m.tint = {};
}
// A buttress: a rib a metre wide that leans on the wall from just under the coping to four metres out at its foot, one or two stones to a course
static void buttress(World& w, const Line& c, float d, int id) {
    const float zt = c.val(c.top, d) - .55f, zb0 = c.val(c.bot, d); vec2 n = c.at(d, 1) - c.at(d, 0), t{-n.y, n.x}, o = c.at(d, HALF); const float H = zt - zb0, foot = std::min(3.9f, H * .47f), hw = .52f; float zb = std::min(zb0, w.groundZ(o.x + n.x * foot, o.y + n.y * foot)) - .4f; const float slope = foot / H;
    auto out = [&](float z) { return std::max(0.f, (zt - z) * slope) + .06f; }; std::vector<Stone> S; Rng g(uint64_t(id) * 97 + 5); float z = zb; int row = 0; auto P = [&](float s, float r, float zz) { return vec3{o.x + t.x * s + n.x * r, o.y + t.y * s + n.y * r, zz}; };
    auto add = [&](std::vector<vec3> q, int k) { Stone s; for (size_t i = 0; i < 4; i++) { s.q.push_back(q[i]); s.q.push_back((q[i] + q[(i + 1) % 4]) * .5f); } s.n = normalize(cross(q[2] - q[0], q[3] - q[1])); s.seed = hash2(id * 1000 + row, k); s.joint = .012f; s.relief = .05f; s.t = stoneTint(hash2(int(s.seed), 3), q[0].z - zb0); S.push_back(std::move(s)); };
    while (z < zt - .12f) { float h = std::min(zt - z, g.range(.30f, .46f)), r0 = out(z) + g.range(-.03f, .03f), r1 = out(z + h) + g.range(-.01f, .06f), a = g.f() < .45f ? g.range(-.12f, .12f) : 9; if (a > 1) add({P(-hw, r0, z), P(hw, r0, z), P(hw, r1, z + h), P(-hw, r1, z + h)}, 0); else { add({P(-hw, r0, z), P(a, r0, z), P(a, r1, z + h), P(-hw, r1, z + h)}, 0); add({P(a, r0, z), P(hw, r0, z), P(hw, r1, z + h), P(a, r1, z + h)}, 1); }
        for (int s = -1; s <= 1; s += 2) { float r = r0; int k = 2; while (r > .05f) { float l = g.range(.55f, 1.05f), q = r - l < .35f ? 0.f : r - l; float R = r == r0 ? r1 : r; if (R > q + .02f) { vec3 A = P(s * hw, r, z), B = P(s * hw, q, z), C = P(s * hw, q, z + h), D = P(s * hw, R, z + h); if (s > 0) add({A, B, C, D}, k++ + 20); else add({B, A, D, C}, k++ + 40); } r = q; } } z += h; row++; }
    vec3 mid = P(0, foot * .4f, (zb + zt) / 2); Proto Q; Q.name = "mp_buttress" + std::to_string(id); Q.tree = true; Q.nlod = 2; Q.dist[0] = 28; Q.dist[1] = 1e9f; Q.radius = H * .62f + 1; lodStones(Q, S, mid); for (int l = 0; l < 2; l++) { MeshBuilder B; B.v.swap(Q.lod[l].v); B.i.swap(Q.lod[l].i); B.frame(mid * -1.f); B.tint = {44, 42, 38}; const float e = hw - .045f; vec3 a = P(-e, out(zb) - .05f, zb), b = P(e, out(zb) - .05f, zb), cc = P(e, 0, zt), dd = P(-e, 0, zt), r = P(-e, 0, zb), s = P(e, 0, zb); wallQuad(B, a, b, cc, dd, 0, 1, M_CONCRETE); wallQuad(B, b, s, cc, cc, 0, 1, M_CONCRETE); wallQuad(B, r, a, dd, dd, 0, 1, M_CONCRETE); Q.lod[l].v = std::move(B.v); Q.lod[l].i = std::move(B.i); }
    int k = w.addProto(std::move(Q)); w.put(k, mid, 0, 0, 0, {}, 1, .5f); vec3 a = P(-hw, out(zb), zb), b = P(hw, out(zb), zb), cc = P(hw, 0, zt), dd = P(-hw, 0, zt); solid(w, a, b, cc, dd); solid(w, b, P(hw, 0, zb), cc, cc); solid(w, P(-hw, 0, zb), a, dd, dd); nStones += S.size();
}

// ---- prototypes ----------------------------------------------------------------------------------------------------------
static void lod(Proto& P, int l, MeshBuilder& m) { P.lod[l].v = std::move(m.v); P.lod[l].i = std::move(m.i); P.nlod = std::max(P.nlod, l + 1); for (auto& v : P.lod[l].v) P.radius = std::max(P.radius, length(v.p)); m = MeshBuilder(); }
static const Tint PG{186, 176, 164};      // the pinkish grey granite of posts, caps and balls
static void prism(MeshBuilder& m, const std::vector<std::array<float, 3>>& r, Mat mt, bool top = true) {      // square rings: half width, half depth, height
    for (size_t k = 0; k + 1 < r.size(); k++) { auto& a = r[k]; auto& b = r[k + 1]; for (int s = 0; s < 4; s++) { auto V = [&](const std::array<float, 3>& q, int i) { static const float X[4] = {-1, 1, 1, -1}, Y[4] = {-1, -1, 1, 1}; return vec3{X[i & 3] * q[0], Y[i & 3] * q[1], q[2]}; }; m.quad(V(a, s), V(a, s + 1), V(b, s + 1), V(b, s), mt); } }
    if (top) { auto& a = r.back(); m.quad({-a[0], -a[1], a[2]}, {a[0], -a[1], a[2]}, {a[0], a[1], a[2]}, {-a[0], a[1], a[2]}, mt); }
}
static void protos(World& w) {
    MeshBuilder m;
    { // post of the parapet: a base that hangs over the face of the wall, chamfered shaft, head rounded across the wall
        Proto P; P.name = "mp_post"; P.collide = true; P.dist[0] = 30; P.dist[1] = 140; P.dist[2] = 900; for (int l = 0; l < 3; l++) { m.tint = PG; const float hx = .15f, hy = .21f, z1 = .80f, r = hy; if (l < 2) prism(m, {{.19f, .37f, -.16f}, {.19f, .37f, .10f}, {hx, .24f, .22f}, {hx, hy, .30f}, {hx, hy, z1}}, M_GRANITE_PALE, false); else prism(m, {{hx, .3f, 0}, {hx, hy, z1}}, M_GRANITE_PALE, false);
            const int n = l ? l == 1 ? 5 : 3 : 9; for (int k = 0; k < n; k++) { float a = PI * k / n, b = PI * (k + 1) / n; auto V = [&](float x, float t, float q) { return vec3{x, -q * std::cos(t), z1 + q * .95f * std::sin(t)}; }; const float e = l ? 0 : .02f; m.quad(V(-hx + e, a, r), V(hx - e, a, r), V(hx - e, b, r), V(-hx + e, b, r), M_GRANITE_PALE); for (int s = -1; s <= 1; s += 2) { float x = s * hx; vec3 A = V(x, a, r - e), B = V(x, b, r - e), C{x, 0, z1}; if (s > 0) m.tri(C, A, B, M_GRANITE_PALE); else m.tri(C, B, A, M_GRANITE_PALE); if (!l) { vec3 A2 = V(x - s * e, a, r), B2 = V(x - s * e, b, r); if (s > 0) m.quad(A, A2, B2, B, M_GRANITE_PALE); else m.quad(A2, A, B, B2, M_GRANITE_PALE); } } } lod(P, l, m); } w.addProto(std::move(P)); }
    for (int v = 0; v < 2; v++) { // corner posts with a ball; at the stairs piers of schist with a cap like a tent and a ball on it
        Proto P; P.name = v ? "mp_pier" : "mp_ball"; P.collide = true; P.dist[0] = 30; P.dist[1] = 120; P.dist[2] = 900; for (int l = 0; l < 3; l++) { m.tint = PG; const float R = v ? .27f : .235f, zc = v ? 1.62f : 1.02f; if (v) { m.tint = {124, 123, 121}; prism(m, {{.46f, .46f, -2.4f}, {.44f, .44f, 1.10f}}, M_STONEWALL, false); m.tint = PG; prism(m, {{.56f, .56f, 1.10f}, {.56f, .56f, 1.24f}, {.30f, .30f, 1.42f}}, M_GRANITE_PALE); m.quad({-.56f, .56f, 1.10f}, {.56f, .56f, 1.10f}, {.56f, -.56f, 1.10f}, {-.56f, -.56f, 1.10f}, M_GRANITE_PALE); } else prism(m, {{.27f, .30f, -.16f}, {.27f, .30f, .10f}, {.22f, .22f, .20f}, {.22f, .22f, .72f}, {.26f, .26f, .76f}, {.26f, .26f, .84f}, {.17f, .17f, .90f}}, M_GRANITE_PALE);
            m.sphere({0, 0, zc}, {R, R, R}, l == 0 ? 18 : l == 1 ? 9 : 6, M_GRANITE_PALE, -.75f); lod(P, l, m); } w.addProto(std::move(P)); }
    { // railing between two posts, 2.1 m clear: two rails, pickets that end in points above the upper one
        Proto P; P.name = "mp_rail"; P.dist[0] = 20; P.dist[1] = 55; P.dist[2] = 240; for (int l = 0; l < 3; l++) { for (float z : {.16f, .84f}) m.box({-1.08f, -.009f, z - .02f}, {1.08f, .009f, z + .02f}, M_IRON, l ? 3 : 0); const int n = l == 2 ? 8 : 16; for (int k = 0; k < n; k++) { float x = -1.0f + 2.0f * (k + .5f) / n, r = l == 2 ? .013f : .009f; if (l == 2) m.box({x - r, -.003f, .05f}, {x + r, .003f, 1.0f}, M_IRON, 1 | 2 | 16 | 32); else { m.box({x - r, -r, .05f}, {x + r, r, 1.0f}, M_IRON, 16 | 32); if (!l) m.cyl({x, 0, 1.0f}, {x, 0, 1.06f}, .0127f, .001f, 4, M_IRON, false); } } lod(P, l, m); } w.addProto(std::move(P)); }
    { // the park's outer fence: 6 ft pickets with spear heads on a concrete curb
        Proto P; P.name = "mp_fence"; P.dist[0] = 20; P.dist[1] = 55; P.dist[2] = 280; const float L = 2.44f, H = 1.72f; for (int l = 0; l < 3; l++) { m.tint = {190, 187, 180}; m.box({-L / 2, -.11f, -.5f}, {L / 2, .11f, .14f}, M_CONCRETE, 16 | (l ? 3 : 0)); m.tint = {}; for (float z : {.32f, 1.46f}) m.box({-L / 2, -.012f, z - .02f}, {L / 2, .012f, z + .02f}, M_IRON, l ? 3 : 0); const int n = l == 2 ? 9 : 18; for (int k = 0; k < n; k++) { float x = -L / 2 + L * (k + .5f) / n, r = l == 2 ? .015f : .0095f; if (l == 2) m.box({x - r, -.004f, .14f}, {x + r, .004f, H}, M_IRON, 1 | 2 | 16 | 32); else { m.box({x - r, -r, .2f}, {x + r, r, H - .1f}, M_IRON, 16 | 32); m.box({x - .017f, -.005f, H - .1f}, {x + .017f, .005f, H - .03f}, M_IRON, 16); if (!l) m.cyl({x, 0, H - .03f}, {x, 0, H + .03f}, .015f, .001f, 4, M_IRON, false); } } m.box({-L / 2 - .025f, -.025f, .1f}, {-L / 2 + .025f, .025f, H + .02f}, M_IRON, 16); lod(P, l, m); } w.addProto(std::move(P)); }
}

// ---- stairs --------------------------------------------------------------------------------------------------------------
namespace { struct Tread { float d0, d1, z0, z1; }; struct Stair { Line c; float w; bool grand, rail; std::vector<Tread> t; vec3 at(float d, float o, float z) const { vec2 q = c.at(d, o); return {q.x, q.y, z}; } }; }
static std::vector<Stair> stairs;
void morningsideStairs(World& w) {
    stairs.clear(); if (!G.S.size()) return; auto& A = J["stairs"]; auto& out = w.ground["rp_mstep"];
    for (size_t k = 0; k < A.size(); k++) { auto& s = A[k]; Stair q{Line(pts(s["p"])), s["w"].f(), s["kind"].s == "grand", s["rail"].f(0) > 0, {}}; auto& T = s["t"]; for (size_t i = 0; i < T.size(); i++) q.t.push_back({T[i][0].f(), T[i][1].f(), T[i][2].f(), T[i][3].f()});
        for (auto& t : q.t) { if (t.d1 - t.d0 < .004f) continue; int n = std::max(1, int((t.d1 - t.d0) / 1.2f)); for (int i = 0; i < n; i++) { float a = mixf(t.d0, t.d1, float(i) / n), b = mixf(t.d0, t.d1, float(i + 1) / n), za = mixf(t.z0, t.z1, float(i) / n), zb = mixf(t.z0, t.z1, float(i + 1) / n), h = q.w / 2; out.push_back({q.at(a, -h, za), q.at(b, -h, zb), q.at(b, h, zb)}); out.push_back({q.at(a, -h, za), q.at(b, h, zb), q.at(a, h, za)}); } }
        stairs.push_back(std::move(q)); }
}
static void drawStairs(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); int id = 0;
    for (auto& s : stairs) { const float h = s.w / 2; float zl = s.t.empty() ? 0 : s.t[0].z0; id++; const Mat ST = s.grand ? M_GRANITE_PALE : M_STEP;
        for (auto& t : s.t) { if (t.d1 - t.d0 < .004f) continue; uint32_t hh = hash2(id, int(t.d0 * 100)); float f = .88f + .16f * (hh % 100) / 100.f; const Tint T0 = tone(s.grand ? Tint{170, 163, 152} : Tint{98, 94, 88}, f, f, f); bool land = t.d1 - t.d0 > .62f; m.tint = tone(T0, .9f, .9f, .9f);
            const int NS = s.grand ? 1 : std::max(2, int(s.w / 1.15f + .5f)); struct Stone1 { float o0, o1, dz, dd, f; }; Stone1 S1[12]; const int ns = std::min(NS, 12);      // a step of the plain stairs is several stones, none of them quite level or in line, each with a tone of its own
            for (int q = 0; q < ns; q++) { auto r = [&](int k) { return hashf(id * 131 + q * 17 + k, int(t.d0 * 100)); }; auto cut = [&](int k) { return k <= 0 ? -h : k >= ns ? h : -h + s.w * (k + .5f * (hashf(id * 57 + k, int(t.d0 * 100) + 9) - .5f)) / ns; }; S1[q] = {cut(q), cut(q + 1), s.grand ? 0 : (r(1) - .5f) * .026f - .004f, s.grand ? 0 : -.034f * r(2), s.grand ? 1 : .87f + .22f * r(3)}; }
            const bool rise = t.z0 > zl + .01f, drop = t.z0 < zl - .01f;
            if (!s.grand) { m.tint = {46, 43, 39}; const float d1 = std::min(t.d1, t.d0 + (land ? .36f : 9.f)), z1 = mixf(t.z0, t.z1, (d1 - t.d0) / (t.d1 - t.d0)); m.quad(s.at(t.d0, -h, t.z0 - .036f), s.at(d1, -h, z1 - .036f), s.at(d1, h, z1 - .036f), s.at(t.d0, h, t.z0 - .036f), ST); if (rise) m.quad(s.at(t.d0 + .004f, h, zl - .06f), s.at(t.d0 + .004f, -h, zl - .06f), s.at(t.d0 + .004f, -h, t.z0 - .02f), s.at(t.d0 + .004f, h, t.z0 - .02f), ST); }      // the dark of the joints
            for (int q = 0; q < ns; q++) { const auto& e = S1[q]; m.tint = tone(T0, .9f * e.f, .9f * e.f, .9f * e.f); if (rise) m.quad(s.at(t.d0 + e.dd, e.o1, zl - .05f), s.at(t.d0 + e.dd, e.o0, zl - .05f), s.at(t.d0 + e.dd, e.o0, t.z0 + e.dz), s.at(t.d0 + e.dd, e.o1, t.z0 + e.dz), ST); else if (drop) m.quad(s.at(t.d0, e.o0, t.z0 - .05f), s.at(t.d0, e.o1, t.z0 - .05f), s.at(t.d0, e.o1, zl), s.at(t.d0, e.o0, zl), ST); }
            const float nose = land && !s.grand ? .34f : 0; int n = std::max(1, int((t.d1 - t.d0) / 1.2f)); auto Z = [&](float d) { return mixf(t.z0, t.z1, (d - t.d0) / (t.d1 - t.d0)); }; std::vector<float> d; if (nose > 0) d.push_back(t.d0); for (int i = 0; i <= n; i++) d.push_back(mixf(t.d0 + nose, t.d1 - nose, float(i) / n)); if (nose > 0) d.push_back(t.d1);
            for (size_t i = 0; i + 1 < d.size(); i++) { bool stone = !land || s.grand || i == 0 || i + 2 == d.size(); m.tint = stone ? T0 : Tint{142, 137, 133}; float a = d[i], b = d[i + 1]; if (s.grand && land) { for (int q = 0; q < 3; q++) { float o0 = mixf(-h, h, q / 3.f), o1 = mixf(-h, h, (q + 1) / 3.f); uint32_t g = hash2(id * 100 + q, int(a * 10)); m.tint = tone(T0, .95f + .1f * (g % 100) / 100.f, .95f + .1f * (g % 100) / 100.f, .95f + .1f * (g % 100) / 100.f); m.quad(s.at(a, o0, Z(a)), s.at(b, o0, Z(b)), s.at(b, o1, Z(b)), s.at(a, o1, Z(a)), ST); } } else if (stone && i == 0 && !s.grand) for (int q = 0; q < ns; q++) { const auto& e = S1[q]; m.tint = tone(T0, e.f, e.f, e.f); const float a0 = a + (rise ? e.dd : 0), mo = (e.o0 + e.o1) / 2, hol = .010f + .008f * (1 - std::fabs(mo / h)), z0 = Z(a) + e.dz, z1 = Z(b) + (land ? 0 : e.dz * .5f); const float c = std::min(1.f, (b - a) / .30f);      // hollowed by feet, most in the middle of the front edge
                    m.quad(s.at(a0, e.o0, z0), s.at(b, e.o0, z1), s.at(b, mo, z1 - hol * .4f * c), s.at(a0, mo, z0 - hol * c), ST); m.quad(s.at(a0, mo, z0 - hol * c), s.at(b, mo, z1 - hol * .4f * c), s.at(b, e.o1, z1), s.at(a0, e.o1, z0), ST); }
                else m.quad(s.at(a, -h, Z(a)), s.at(b, -h, Z(b)), s.at(b, h, Z(b)), s.at(a, h, Z(a)), stone ? ST : M_ASPHALT);
                m.tint = tone(T0, .8f, .8f, .8f); if (!s.grand) { const float dn = 1.0f; m.quad(s.at(a, -h, Z(a) - dn), s.at(b, -h, Z(b) - dn), s.at(b, -h, Z(b)), s.at(a, -h, Z(a)), ST); m.quad(s.at(b, h, Z(b) - dn), s.at(a, h, Z(a) - dn), s.at(a, h, Z(a)), s.at(b, h, Z(b)), ST); } } zl = t.z1; }
        if (!s.grand && !s.t.empty()) for (int e = 0; e < 2; e++) { const auto& t = e ? s.t.back() : s.t[0]; const float d0 = e ? s.c.L : 0; stairFoot(w, [&](float o, float z) { return s.at(d0, o, z); }, s.c.dir(clampf(d0, .02f, s.c.L - .02f)) * (e ? 1.f : -1.f), h, e ? t.z1 : t.z0, t.d1 - t.d0 > .62f, e, {150, 146, 143}, M_STEP); }
        m.tint = {}; const float L = s.c.L; auto zAt = [&](float d) { for (auto& t : s.t) if (d <= t.d1) return mixf(t.z0, t.z1, clampf((d - t.d0) / std::max(.001f, t.d1 - t.d0), 0, 1)); return s.t.back().z1; };
        if (s.grand) { // a pier at each side wherever a flight begins or ends
            float last = -9; for (size_t k = 0; k < s.t.size(); k++) { auto& t = s.t[k]; if (t.d1 - t.d0 < 1.3f && k && k + 1 < s.t.size()) continue; for (int e = 0; e < 2; e++) { if ((k == 0 && !e) || (k + 1 == s.t.size() && e)) continue; float d = clampf(e ? t.d1 - .1f : t.d0 + .1f, .3f, L - .3f); if (d - last < 1.6f) continue; last = d; for (float o : {-h - .29f, h + .29f}) { vec2 q = s.c.at(d, o), r = s.c.dir(d); w.put("mp_pier", {q.x, q.y, zAt(d)}, std::atan2(r.y, r.x), 0, 0, {}, 1, .5f); } } } }
        else if (s.rail || s.t.size() > 8) for (float o : s.rail ? std::vector<float>{-h + .12f, h - .12f} : std::vector<float>{h - .10f}) { std::vector<vec3> r0, r1; const int n = std::max(1, int(L / 1.8f)); for (int i = 0; i <= n; i++) { float d = clampf(L * i / n, .05f, L - .05f); vec3 p = s.at(d, o, zAt(d)); r0.push_back(p + vec3{0, 0, .94f}); r1.push_back(p + vec3{0, 0, .52f}); m.cyl(p - vec3{0, 0, .05f}, p + vec3{0, 0, .94f}, .024f, .022f, 6, M_IRON); } m.tube(r0, .022f, 6, M_IRON); m.tube(r1, .015f, 5, M_IRON); for (size_t i = 0; i + 1 < r0.size(); i++) { vec3 dn{0, 0, -.6f}; solid(w, r0[i] + dn, r0[i + 1] + dn, r0[i + 1], r0[i]); } } }
}

// what the wind leaves on the steps: leaves against the risers, most in the corners, where nobody treads
void stairLeaves(World& w) {
    const int lf = w.proto("litter_leaf"), dr = w.proto("leaf_drift"); if (lf < 0 || dr < 0) return; Rng g(733);
    for (auto& s : stairs) { if (s.grand) continue; const float h = s.w / 2; for (size_t k = 0; k < s.t.size(); k++) { auto& t = s.t[k]; const float L = t.d1 - t.d0; if (L < .15f) continue; const bool up = k + 1 < s.t.size() && s.t[k + 1].z0 > t.z1 + .02f, down = k > 0 && s.t[k - 1].z1 > t.z0 + .02f;
        const float foot = up ? t.d1 - .07f : down ? t.d0 + .07f : -1; for (float sd : {-1.f, 1.f}) { if (g.f() > .62f) continue; const float d = foot >= 0 ? foot : g.range(t.d0, t.d1), o = sd * (h - g.range(.08f, .22f)); const vec3 p = s.at(d, o, mixf(t.z0, t.z1, (d - t.d0) / L) - .012f); const uint8_t q = uint8_t(150 + g.i(80)); w.put(dr, p, g.f() * 6.283f, 0, 0, {q, uint8_t(q - 8), uint8_t(q - 18)}, g.range(.30f, .52f), g.f()); }
        for (float n = s.w * std::min(L, 3.f) * 1.6f; n > g.f(); n--) { const float d = g.range(t.d0 + .05f, t.d1 - .05f), u = g.range(-1, 1), o = h * (.96f - .5f * u * u) * (g.f() < .5f ? -1 : 1); const uint8_t q = uint8_t(170 + g.i(80)); w.put(lf, s.at(d, o, mixf(t.z0, t.z1, (d - t.d0) / L) - .004f), g.f() * 6.283f, 0, 0, {q, q, q}, g.range(.6f, .95f), g.f()); } } }
}

// ---- the ground ----------------------------------------------------------------------------------------------------------
float parkGreen(const World& w, vec3 p);      // area_morningside_plant.cpp
namespace { struct Look { Mat m; Tint t; float var; }; }
static Look lookOf(const std::string& n) {
    static const std::map<std::string, Look> L = {{"rp_mbay", {M_SIDEWALK, {206, 202, 196}, .16f}}, {"rp_mlip", {M_SIDEWALK, {206, 202, 196}, .12f}}, {"rp_mbrick", {M_HERRINGBONE, {255, 246, 226}, .06f}}, {"rp_mstone", {M_GRANITE_PALE, {168, 161, 150}, .06f}}, {"rp_mhexd", {M_HEXPALE, {214, 212, 212}, .10f}}, {"rp_mline", {M_ROADPAINT, {244, 244, 238}, .1f}}, {"rp_mstrip", {M_BANK, {240, 236, 230}, .2f}}, {"rp_mbank", {M_BANK, {226, 222, 214}, .3f}},
        {"rp_mblue", {M_CONCRETE, {96, 118, 142}, .06f}}, {"rp_mcourt", {M_ASPHALT, {226, 226, 228}, .08f}}, {"rp_msafe", {M_ASPHALT, {196, 194, 192}, .10f}}, {"rp_mpad", {M_SIDEWALK, {226, 224, 220}, .1f}}, {"rp_mconc", {M_SIDEWALK, {222, 219, 214}, .12f}}, {"rp_mpath", {M_ASPHALT, {172, 168, 165}, .18f}}, {"rp_medge", {M_CONCRETE, {170, 166, 158}, .14f}}, {"rp_mclay", {M_GRAVEL, {176, 146, 118}, .14f}},
        {"rp_mfield", {M_LAWN, {236, 234, 222}, .16f}}, {"rp_mlawn", {M_LAWN, {232, 230, 218}, .22f}}, {"rp_mrock", {M_BANK, {196, 192, 186}, .3f}}, {"rp_mdirt", {M_BANK, {226, 216, 204}, .3f}}, {"rp_mwood", {M_BANK, {240, 238, 236}, .32f}}, {"rp_myard", {M_SLAB, {222, 219, 212}, .1f}}};
    auto it = L.find(n); return it == L.end() ? Look{M_CONCRETE, {}, 0} : it->second;
}
static void drawGround(World& w) {
    auto& m = w.st; const size_t i0 = m.i.size(); m.frame({0, 0, 0}); std::map<std::array<int, 3>, vec3> nrm; auto key = [](vec3 p) { return std::array<int, 3>{int(std::lround(p.x * 100)), int(std::lround(p.y * 100)), int(std::lround(p.z * 25))}; }; auto mine = [](const std::string& n) { return n.compare(0, 3, "rp_") == 0 && n != "rp_mstep"; };
    for (auto& kv : G.S) { if (!mine(kv.first)) continue; auto& s = kv.second; for (size_t k = 0; k + 2 < s.i.size(); k += 3) { vec3 a = s.v[s.i[k]], b = s.v[s.i[k + 1]], c = s.v[s.i[k + 2]], n = cross(b - a, c - a); if (n.z < 0) n = -n; for (vec3 p : {a, b, c}) nrm[key(p)] += n; } }
    for (auto& kv : G.S) { const std::string& n = kv.first; if (!mine(n)) continue; auto& s = kv.second; const Look L = lookOf(n); const bool paint = L.m == M_ROADPAINT, green = n == "rp_mlawn" || n == "rp_mfield", wood = n == "rp_mwood"; std::vector<uint32_t> id(s.v.size(), ~0u), is(s.v.size(), ~0u);      // is: the same corners where the ground is too steep for a lawn
       
        for (size_t k = 0; k + 2 < s.i.size(); k += 3) { uint32_t q[3] = {s.i[k], s.i[k + 1], s.i[k + 2]}; vec3 fn = cross(s.v[q[1]] - s.v[q[0]], s.v[q[2]] - s.v[q[0]]); if (fn.z < 0) { std::swap(q[1], q[2]); fn = -fn; } if (fn.z < 1e-7f) continue; const float nz = fn.z / length(fn);
            if (L.m == M_BANK && nz < (n == "rp_mrock" ? .74f : .60f)) {      // too steep for soil: the bare rock, its sheet laid along the face
                const bool alongX = std::fabs(fn.y) > std::fabs(fn.x); uint32_t t[3]; for (int e = 0; e < 3; e++) { const vec3 p = s.v[q[e]]; const float a = fbm2((alongX ? p.x : p.y) * .4f + 7, p.z * 1.3f, 3), f = .70f + .75f * a; m.tint = {u8(120 * f), u8(117 * f), u8(110 * f)}; t[e] = pv(m, p, normalize(nrm[key(p)] + fn * (2.f / length(fn))), alongX ? p.x : p.y, p.z); } m.i.insert(m.i.end(), {t[0], t[1], t[2]}); continue; }
            const bool steep = green && nz < .80f; const Mat M = steep ? M_BANK : L.m;
            for (int e = 0; e < 3; e++) { uint32_t& t = (steep ? is : id)[q[e]]; if (t == ~0u) { vec3 p = s.v[q[e]], N = normalize(nrm[key(p)]); float a = fbm2(p.x * .11f + 7, p.y * .11f, 3), b = fbm2(p.x * .031f, p.y * .031f + 3, 2), r = L.t.r, g = L.t.g, bl = L.t.b, d = 1 - L.var * (a * .8f + b * .5f - .35f);
                    if (green) { float bare = ss(.50f, .74f, a) * (n == "rp_mfield" ? .45f : .8f); r = mixf(r, 224, bare); g = mixf(g, 196, bare); bl = mixf(bl, 176, bare); } if (wood) { float soil = ss(.45f, .75f, b); r = mixf(r, 208, soil); g = mixf(g, 206, soil); bl = mixf(bl, 212, soil); }
                    m.tint = {u8(r * d), u8(g * d), u8(bl * d)}; t = m.vert({p.x, p.y, p.z}, N, p.x, p.y, M); if (M == M_BANK) m.v[t].ex[1] = u8(255 * parkGreen(w, p)); } m.i.push_back(t); } } }
    m.tint = {}; groundLips(m, i0);
    auto& W = J["water"]; if (W["rings"].size()) { std::vector<vec3> p; for (auto& q : pts(W["rings"][0])) p.push_back({q.x, q.y, W["z"].f()}); float a = 0; for (size_t i = 0; i < p.size(); i++) { vec3 u = p[i], v = p[(i + 1) % p.size()]; a += u.x * v.y - u.y * v.x; } if (a < 0) std::reverse(p.begin(), p.end()); const size_t v0 = m.v.size(); m.tint = {46, 56, 44}; m.poly(p, M_WATER); for (size_t i = v0; i < m.v.size(); i++) m.v[i].ex[1] = 255;      // ex[1]: still water, shallow and full of algae
        Rng g(1989); auto up = [&](vec3 q, vec3 o) { float h = q.z + .02f; for (float d : {.1f, .3f, .6f}) h = std::max(h, w.groundZ(q.x + o.x * d, q.y + o.y * d) + .03f); return std::min(h, q.z + 1.1f); };      // the bank down into the water, boulders and rushes along it
        std::vector<vec3> e; for (size_t i = 0; i < p.size(); i++) { const vec3 u = p[i], v = p[(i + 1) % p.size()]; const int n = std::max(1, int(length(v - u) / .6f + .5f)); if (length(v - u) > .05f) for (int c = 0; c < n; c++) e.push_back(u + (v - u) * (float(c) / n)); }
        { const int R = 6; std::vector<uint32_t> id; const size_t n = e.size();      // mud from under the water up to the sward in a slope of uneven width: grass hangs over the top, the foot is wet and dark
          for (size_t i = 0; i < n; i++) { const vec3 q = e[i]; vec2 d = normalize(vec2{e[(i + 1) % n].x - e[(i + n - 1) % n].x, e[(i + 1) % n].y - e[(i + n - 1) % n].y}); const vec3 o{d.y, -d.x, 0}; const float top = up(q, o), H = top - q.z, a = fbm2(q.x * .55f, q.y * .55f + 31, 3) - .5f, b = fbm2(q.x * 1.9f + 7, q.y * 1.9f, 2) - .5f, foot = -.30f - .55f * H + .7f * a;
              const float off[R] = {foot - .35f, foot, mixf(foot, .35f, .30f + .3f * b), mixf(foot, .35f, .72f + .2f * b), .42f + .3f * a, 1.0f}, ht[R] = {-.32f, .012f, .22f * H + .02f + .06f * b, .66f * H + .02f + .08f * b, H + .015f, 0}, gr[R] = {0, 0, .05f, .30f + .6f * a, .9f, 1}; const float tone[R] = {.42f, .46f, .66f, .84f, 1, 1};
              for (int r = 0; r < R; r++) { vec3 v = q + o * off[r]; v.z = r + 1 < R ? q.z + ht[r] : w.groundZ(v.x, v.y) - .03f; if (r == R - 2) v.z = std::max(v.z, w.groundZ(v.x, v.y) + .012f); const float slope = r + 1 < R && r ? clampf(H / .8f, 0, 1) : 0; const vec3 N = normalize(vec3{-o.x * slope, -o.y * slope, 1}); m.tint = {u8(206 * tone[r]), u8(196 * tone[r]), u8(182 * tone[r])}; const uint32_t t = m.vert(v, N, v.x, v.y, M_BANK); m.v[t].ex[1] = u8(255 * clampf(gr[r], 0, 1) * (r + 1 < R ? 1 : parkGreen(w, v))); id.push_back(t); } }
          for (size_t i = 0; i < n; i++) for (int r = 0; r + 1 < R; r++) { const uint32_t A = id[i * R + r], B = id[(i + 1) % n * R + r], C = id[(i + 1) % n * R + r + 1], D = id[i * R + r + 1]; for (uint32_t t : {B, A, D, B, D, C}) m.i.push_back(t); } }
        for (size_t i = 0; i < p.size(); i++) { vec3 u = p[i], v = p[(i + 1) % p.size()]; const float L = length(v - u); if (L < .05f) continue; const vec3 t = (v - u) * (1 / L), o{t.y, -t.x, 0};
            for (float s = g.f() * .5f; s < L; s += g.range(.35f, .95f)) { const vec3 q = u + t * s; const float n = fbm2(q.x * .09f, q.y * .09f + 4, 2); if (n > .40f || g.f() < .25f) { const float sc = g.range(.26f, .72f); const int c = 150 + g.i(60); w.put("mp_rock_block" + std::to_string(g.i(6)), {q.x + o.x * g.range(-.1f, .4f), q.y + o.y * g.range(-.1f, .4f), u.z - .22f * sc + g.range(.0f, .12f)}, g.f() * 6.283f, 0, 0, {uint8_t(c), uint8_t(c + 4), uint8_t(c - 4)}, sc, g.f()); } else if (g.f() < .55f && length(vec2{q.x - 426.f, q.y + 303.5f}) > 2.2f) plant(w, g.f() < .6f ? "strap" : "grass", q.x + o.x * g.range(-.35f, .3f), q.y + o.y * g.range(-.35f, .3f), g.range(.25f, .5f), g.range(.5f, 1.05f), {214, 226, 190}, u.z - .03f); } } m.tint = {}; }
}

// ---- posts, rails, fences, lamps and benches -----------------------------------------------------------------------------
static void every(const Line& c, float a, float b, float step, const std::function<void(float, float)>& f) { int n = std::max(1, int((b - a) / step + .5f)); for (int k = 0; k < n; k++) f(mixf(a, b, (k + .5f) / n), (b - a) / n); }
static void barrier(World& w, vec3 a, vec3 b, float h) { vec3 U{0, 0, h}; solid(w, a, b, b + U, a + U); }
static void parapets(World& w) {
    auto& A = J["walls"]; for (size_t k = 0; k < A.size(); k++) { auto& W = A[k]; const std::string kind = W["kind"].s; const int n = int(W["n"].f()); if (kind == "stair" || (kind == "bay" && n == 116)) continue; Line c(W); auto cs = c.corners(); const float z0 = kind == "bay" ? .33f : .12f;
        auto post = [&](const char* p, float d) { vec2 q = c.at(d, 0), t = c.dir(d); w.put(p, {q.x, q.y, c.val(c.top, d) + z0}, std::atan2(t.y, t.x), 0, 0, tone({255, 255, 255}, .9f + .1f * hashf(int(d * 9), int(k)), .9f + .1f * hashf(int(d * 9), int(k)), .9f + .1f * hashf(int(d * 9), int(k))), 1, .5f); };
        for (size_t e = 0; e + 1 < cs.size(); e++) { const float a = cs[e], b = cs[e + 1]; if (b - a < .7f) continue; if (kind == "bay" || e) post("mp_ball", a); else post("mp_post", a + .2f); int q = std::max(1, int((b - a) / 2.44f + .5f)); for (int i = 0; i < q; i++) { if (i) post("mp_post", mixf(a, b, float(i) / q)); float u = mixf(a, b, float(i) / q), v = mixf(a, b, float(i + 1) / q), mid = (u + v) / 2, sc = (v - u) / 2.44f; vec2 p = c.at(mid, 0), t = normalize(c.at(v, 0) - c.at(u, 0)); if (sc > .45f) w.put("mp_rail", {p.x, p.y, c.val(c.top, mid) + z0}, std::atan2(t.y, t.x), (sc - 1) * 1.05f, 0, {}, 1, .5f); vec2 P0 = c.at(u, 0), P1 = c.at(v, 0); barrier(w, {P0.x, P0.y, c.val(c.top, u) - .1f}, {P1.x, P1.y, c.val(c.top, v) - .1f}, 1.3f); } }
        if (kind == "bay") post("mp_ball", c.L); }
}
void parkBins(World& w, std::vector<std::string> benches, bool east);      // area_riverside.cpp
static void furniture(World& w) {
    auto& L = J["lamps"]; for (size_t k = 0; k < L.size(); k++) { float x = L[k][0].f(), y = L[k][1].f(), z = w.groundZ(x, y); w.put("rp_lamp", {x, y, z}, hashf(int(x), int(y)) * 6.28f, 0, 0, {}, 1, .5f); w.lights.push_back({{x, y, z + 3.4f}, 15, {1.f, .76f, .48f}, 2400}); }
    std::vector<std::vector<vec2>> path; auto& P = J["paths"]; for (size_t k = 0; k < P.size(); k++) path.push_back(pts(P[k])); auto near = [&](vec2 p) { float best = 1e9f; vec2 r = p; for (auto& q : path) for (size_t i = 0; i < q.size(); i++) { vec2 a = q[i], d = q[(i + 1) % q.size()] - a; float u = clampf(dot(p - a, d) / std::max(1e-6f, dot(d, d)), 0, 1); vec2 e = a + d * u; if (length(p - e) < best) { best = length(p - e); r = e; } } return r; };
    auto& B = J["benches"]; for (size_t k = 0; k < B.size(); k++) { vec2 p{B[k][0].f(), B[k][1].f()}; if (length(p - vec2{321, -105}) < 5) continue; /* the stone bench of the Schurz memorial */ vec2 e = near(p), d = e - p; bool inside = false; { auto it = w.groundZ(p.x, p.y); (void)it; } if (length(d) < .05f || length(d) > 9) d = {1, 0}; if (inside) d = d * -1.f; w.put("rp_settee", {p.x, p.y, w.groundZ(p.x, p.y)}, std::atan2(d.y, d.x) + PI / 2, 0, 0, {uint8_t(230 + int(k * 7 % 14)), 255, 250}, 1, .5f); }
    parkBins(w, {"rp_settee"}, true);
    auto& F = J["fences"]; for (size_t k = 0; k < F.size(); k++) { auto p = pts(F[k]); if (p.size() < 2) continue; for (size_t i = 0; i + 1 < p.size(); i++) { float l = length(p[i + 1] - p[i]); int n = std::max(1, int(l / 2.44f + .5f)); if (l < .8f) continue; vec2 t = (p[i + 1] - p[i]) * (1 / l); for (int j = 0; j < n; j++) { vec2 a = p[i] + t * (l * j / n), b = p[i] + t * (l * (j + 1) / n), q = (a + b) * .5f; if (q.y > -457.6f && q.y < -455.4f && q.x > 519.5f && q.x < 524.8f) continue; /* the gate where the walk goes through */ float za = w.groundZ(a.x, a.y), zb = w.groundZ(b.x, b.y), z = std::max({w.groundZ(q.x, q.y), za - .2f, zb - .2f}) - .04f; w.put("mp_fence", {q.x, q.y, z}, std::atan2(t.y, t.x), 0, 0, {}, 1, .5f); barrier(w, {a.x, a.y, za - .1f}, {b.x, b.y, zb - .1f}, 1.8f); } } }
}
// ---- outcrops (tools/cook_outcrops.py) and the blocks laid beside the steps --------------------------------------------
static void rocks(World& w) {
    Json R = Json::parse(readText(assetPath("assets/world/outcrops.json"))); for (size_t k = 0; k < w.protos.size(); k++) if (w.protos[k].name.compare(0, 8, "mp_rock_") == 0) w.protos[k].tree = true;      // drawn with their own texture directions
    for (auto& kv : R.o) w.put(kv.first, {kv.second[0].f(), kv.second[1].f(), kv.second[2].f()}, 0, 0, 0, {}, 1, .5f);
    auto tint = [](Rng& g) { float f = g.range(.80f, 1.0f); return Tint{u8(255 * f), u8(244 * f), u8(226 * f)}; }; Rng g(1887); auto name = [&]() { return "mp_rock_block" + std::to_string(g.i(6)); };
    for (auto& s : stairs) { if (s.grand) continue; for (float sd : {-1.f, 1.f}) for (float d = .1f; d < s.c.L; d += g.range(.75f, 1.35f)) { const Tread* t = &s.t.back(); for (auto& q : s.t) if (d <= q.d1) { t = &q; break; } if (t->d1 - t->d0 > 2.2f && g.f() < .7f) continue; float z = mixf(t->z0, t->z1, clampf((d - t->d0) / std::max(.01f, t->d1 - t->d0), 0, 1)), sc = g.range(.55f, 1.05f); vec3 p = s.at(d, sd * (s.w / 2 + .30f + .28f * sc), 0); float zg = w.groundZ(p.x, p.y); vec2 e = s.c.dir(d); w.put(name(), {p.x, p.y, std::max(z - .06f, std::min(zg, z + .8f)) + sc * g.range(-.12f, .10f)}, std::atan2(e.y, e.x) + g.range(-.35f, .35f) + (g.f() < .5f ? PI : 0), 0, 0, tint(g), sc, g.f()); } }
    static const float HU[][4] = {{316.2f, -74, 1, .8f}, {314.8f, -66.5f, 1, .9f}, {317.4f, -84, .8f, 1.4f}, {328.5f, -68, 1.35f, 1.1f}, {326.5f, -80, .7f, 2.f}, {318.5f, -40, .8f, .3f}, {317.5f, -30, .7f, .8f}, {319, 24, .8f, .6f}, {321, 58, .7f, 1.5f}, {318, 128, .8f, .9f}, {341, -128, .7f, .4f}, {337, -121, .6f, 1.9f}, {356, -290, .9f, .5f}, {376, -388, .8f, .8f}, {402, -520, .9f, 1.2f}};      // polished humps that stand out of the slope below the wall (photograph from the 116th Street terrace)
    auto onPath = [&](vec2 p, float r) { for (const char* n : {"rp_mpath", "rp_mconc", "rp_mstep"}) for (auto& t : w.ground[n]) { vec2 c{(t.a.x + t.b.x + t.c.x) / 3, (t.a.y + t.b.y + t.c.y) / 3}; if (length(c - p) < r || park::inTri({vec2{t.a.x, t.a.y}, vec2{t.b.x, t.b.y}, vec2{t.c.x, t.c.y}}, p)) return true; } return false; };
    for (auto& h : HU) if (!onPath({h[0], h[1]}, 2.0f * h[2])) w.put("mp_rock_block" + std::to_string(6 + g.i(3)), {h[0], h[1], w.groundZ(h[0], h[1]) + .12f * h[2]}, h[3], 0, 0, tint(g), h[2], g.f());
}
static void build(World& w) {
    if (G.S.empty()) return; double t0 = nowSeconds(); size_t n0 = w.st.i.size(); protos(w); drawGround(w); size_t n1 = w.st.i.size(); drawStairs(w);
    auto& A = J["walls"]; for (size_t k = 0; k < A.size(); k++) wall(w, A[k], int(k)); joints(w, A); const Line* west = nullptr; std::vector<Line> mains; for (size_t k = 0; k < A.size(); k++) if (A[k]["kind"].s == "main" && A[k]["low"].f() == 0) mains.emplace_back(A[k]); (void)west; int id = 0;
    for (float y : {-57.f, -64.f, 8.5f, 172.f, 179.f, 195.f, 260.f, 267.f, -128.f}) for (auto& c : mains) { bool done = false; for (float d = .5f; d < c.L && !done; d += .25f) if (std::fabs(c.at(d, 0).y - y) < .2f && c.val(c.top, d) - c.val(c.bot, d) > 3.5f) { buttress(w, c, d, id++); done = true; } if (done) break; }
    parapets(w); furniture(w); rocks(w); size_t n2 = w.st.i.size(); fprintf(stderr, "morningside park: ground %zuk, other fixed parts %zuk triangles, %zu wall stones, %.1fs\n", (n1 - n0) / 3000, (n2 - n1) / 3000, nStones, nowSeconds() - t0);
}
static Own reg({}, build, 1);
