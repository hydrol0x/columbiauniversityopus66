// What grows between the trees of Morningside and Riverside Park: thickets and single bushes on the slopes, low herbs and seedlings under the trees while they are in leaf, ivy at the foot of the
// great wall, long grass along the walks. How green a slope is (parkGreen) is worked out once and shared with the ground (shaders/gbuffer.frag: slopeGrass).
#include "tuft.h"
#include "campus.h"
#include "kept.h"
int ivyCreep(World& w, int q);      // b_planting.cpp
namespace {
struct Part { float X0, Y0; int W, H; std::vector<uint8_t> kind; std::vector<float> path, lawn; }; Part gP[2] = {{230, -600, 320, 1075, {}, {}, {}}, {-650, -712, 350, 1712, {}, {}, {}}};      // Morningside, Riverside: rasters of one metre
void fields(kept::File& f, Part& p) { f(p.X0, p.Y0, p.W, p.H, p.kind, p.path, p.lawn); }
float ss(float a, float b, float x) { return smoothstep(a, b, x); }
size_t cell(const Part& P, float x, float y) { int i = std::clamp(int(x - P.X0), 0, P.W - 1), j = std::clamp(int(y - P.Y0), 0, P.H - 1); return size_t(j) * size_t(P.W) + size_t(i); }
void mark(const World& w, Part& P, const char* n, uint8_t k) { auto it = w.ground.find(n); if (it == w.ground.end()) return; for (auto& t : it->second) { float lx = std::min({t.a.x, t.b.x, t.c.x}), hx = std::max({t.a.x, t.b.x, t.c.x}), ly = std::min({t.a.y, t.b.y, t.c.y}), hy = std::max({t.a.y, t.b.y, t.c.y}); if (hx < P.X0 || lx > P.X0 + P.W || hy < P.Y0 || ly > P.Y0 + P.H) continue; int m = std::clamp(int(std::max(hx - lx, hy - ly) * 2.5f) + 1, 1, 24); for (int i = 0; i <= m; i++) for (int j = 0; i + j <= m; j++) { float u = float(i) / m, v = float(j) / m; P.kind[cell(P, t.a.x + (t.b.x - t.a.x) * u + (t.c.x - t.a.x) * v, t.a.y + (t.b.y - t.a.y) * u + (t.c.y - t.a.y) * v)] = k; } } }
std::vector<float> spread(const Part& P, uint8_t k) {      // rough distance in metres to the next cell of a kind
    std::vector<float> d(P.kind.size()); for (size_t i = 0; i < d.size(); i++) d[i] = P.kind[i] == k ? 0 : 99; const int W = P.W, H = P.H; auto at = [&](int x, int y) -> float& { return d[size_t(y) * size_t(W) + size_t(x)]; };
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { float& q = at(x, y); if (x) q = std::min(q, at(x - 1, y) + 1); if (y) { q = std::min(q, at(x, y - 1) + 1); if (x) q = std::min(q, at(x - 1, y - 1) + 1.41f); if (x + 1 < W) q = std::min(q, at(x + 1, y - 1) + 1.41f); } }
    for (int y = H; y--;) for (int x = W; x--;) { float& q = at(x, y); if (x + 1 < W) q = std::min(q, at(x + 1, y) + 1); if (y + 1 < H) { q = std::min(q, at(x, y + 1) + 1); if (x + 1 < W) q = std::min(q, at(x + 1, y + 1) + 1.41f); if (x) q = std::min(q, at(x - 1, y + 1) + 1.41f); } }
    return d;
}
Part& part(const World& w, bool river) {
    Part& P = gP[river]; if (!P.kind.empty()) return P; P.kind.assign(size_t(P.W) * size_t(P.H), 0);
    if (river) { for (const char* n : {"rp_wood", "rp_rock", "rp_edge"}) mark(w, P, n, 3); mark(w, P, "rp_grass", 2); for (const char* n : {"rp_path", "rp_hex", "rp_cherry", "rp_gravel", "rp_granite", "rp_conc", "rp_slab", "rp_step", "rp_tennis", "rp_tennisg", "rp_play", "rp_skate", "rp_court", "rp_hwy", "rp_hkerb", "rp_ballast", "road", "sidewalk"}) mark(w, P, n, 1); }
    else { for (const char* n : {"rp_mwood", "rp_mdirt", "rp_mrock"}) mark(w, P, n, 3); for (const char* n : {"rp_mlawn", "rp_mfield"}) mark(w, P, n, 2); for (const char* n : {"rp_mpath", "rp_mconc", "rp_mstep", "rp_mhexd", "rp_mpad", "rp_msafe", "rp_mcourt", "rp_mblue", "rp_mstone", "rp_mbrick", "sidewalk", "road"}) mark(w, P, n, 1); }
    P.path = spread(P, 1); P.lawn = spread(P, 2); return P;
}
}
static std::vector<std::vector<vec2>> gTrails; static bool gTrailsMade = false;      // parkTrails(): found while the parks are planted, when fewer things stood in the way than in the finished world
void keepsParks(kept::File& f) { f(gP[0], gP[1], gTrails, gTrailsMade); }      // the grass asks once more when the ground it was made from may be gone
float parkGreen(const World& w, vec3 p) {      // 0 litter and bare earth, 1 a closed sward
    const bool river = p.x < 0; const Part& P = part(w, river); if (p.x < P.X0 || p.x > P.X0 + P.W || p.y < P.Y0 || p.y > P.Y0 + P.H) return 0; const size_t k = cell(P, p.x, p.y); const float a = fbm2(p.x * .045f + 11, p.y * .045f + 5, 3), b = fbm2(p.x * .21f, p.y * .21f + 9, 2);
    float bank = 1; if (!river) { const float r = .8f, sx = w.groundZ(p.x + r, p.y) - w.groundZ(p.x - r, p.y), sy = w.groundZ(p.x, p.y + r) - w.groundZ(p.x, p.y - r); bank = 1 - .8f * ss(.20f, .46f, std::sqrt(sx * sx + sy * sy) / (2 * r)) * ss(.28f, .50f, fbm2(p.x * .75f + 3, p.y * .75f + 8, 2)); }      /* on a steep slope the rain washes the earth bare between the grass */ if (const float dq = length(vec2{p.x - 440, p.y + 318}); !river && dq < 46) bank *= 1 - .85f * ss(46, 36, dq) * ss(.44f, .60f, fbm2(p.x * .62f + 40, p.y * .62f + 3, 2)); /* thin and trodden round the pond */ if (river) { const float r = 1.5f, sx = w.groundZ(p.x + r, p.y) - w.groundZ(p.x - r, p.y), sy = w.groundZ(p.x, p.y + r) - w.groundZ(p.x, p.y - r); bank = 1 - .8f * ss(.12f, .26f, std::sqrt(sx * sx + sy * sy) / (2 * r)); }      // the wooded bank of Riverside Park has no sward but leaf litter, bare soil and ivy
    return bank * clampf(std::max(std::max(ss(8.f, .5f, P.lawn[k] + 5 * (b - .5f)), ss(.36f, .58f, a + .30f * (b - .5f)) * .92f), .60f * ss(.30f, .55f, b)) * (1 - .5f * ss(.55f, .8f, b)), 0, 1);
}
int parkGround(const World& w, float x, float y) {
    if (x < 230 && x > -300) return 0; if (x > 404 && x < 482 && y > -356 && y < -284) return 2; const Part& P = part(w, x < 0); if (x < P.X0 + 3 || x > P.X0 + P.W - 3 || y < P.Y0 + 3 || y > P.Y0 + P.H - 3) return 0;
    for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) if (P.kind[cell(P, x + i, y + j)] >= 2) return 1; return 0;
}
float parkWalk(const World& w, vec3 p) { const bool river = p.x < 0; const Part& P = part(w, river); if (p.x < P.X0 || p.x > P.X0 + P.W || p.y < P.Y0 || p.y > P.Y0 + P.H) return 99; const float s = river ? 99 : std::max(0.f, std::hypot(p.x - 440, p.y + 318) - 22); return std::min(P.path[cell(P, p.x, p.y)], s); }
float parkTurf(const World& w, vec3 p) {      // how thickly blades stand on the grassy banks: none farther from the walks than one sees them
    if (p.x < 230 && p.x > -300) return 0; const bool river = p.x < 0; const Part& P = part(w, river); if (p.x < P.X0 || p.x > P.X0 + P.W || p.y < P.Y0 || p.y > P.Y0 + P.H) return 0; const float d = parkWalk(w, p); return d > 13 ? 0 : parkGreen(w, p) * (1 - ss(9, 13, d));
}
// Trodden side paths: where a walk makes a long way round, people cut across the grass and the woods. Found on the raster of the ground: straight lines from walk to walk over soft ground, neither steep nor blocked by a wall, a fence or a
// trunk, that save more than half of the way. grass.cpp writes them into the map of the turf, the shaders lay the earth bare there (lawn.glsl, slopeGrass() in gbuffer.frag).
const std::vector<std::vector<vec2>>& parkTrails(const World& w) {
    auto& T = gTrails; if (gTrailsMade) return T; gTrailsMade = true;
    for (int e = 0; e < 2; e++) {
        if (e ? !w.ground.count("rp_wood") : w.terrain.parkM.z.empty()) continue; const Part& P = part(w, e == 1); const int W = P.W, H = P.H; Rng g(uint64_t(e) + 97); std::vector<uint8_t> shut(P.kind.size(), 0);
        for (size_t k = 0; k + 2 < w.colTri.size(); k += 3) { const vec3 *q = &w.colTri[k]; if (q[0].x < P.X0 + 1 || q[0].x > P.X0 + W - 1 || q[0].y < P.Y0 + 1 || q[0].y > P.Y0 + H - 1) continue; const float lo = std::min({q[0].z, q[1].z, q[2].z}), hi = std::max({q[0].z, q[1].z, q[2].z}), z = w.groundZ(q[0].x, q[0].y); if (hi < z + .25f || lo > z + 1.8f) continue;
            for (int s = 0; s < 3; s++) { const vec3 a = q[s], b = q[(s + 1) % 3]; const int n = int(std::hypot(b.x - a.x, b.y - a.y) * 1.6f) + 1; if (n > 60) continue; for (int i = 0; i <= n; i++) shut[cell(P, mixf(a.x, b.x, float(i) / n), mixf(a.y, b.y, float(i) / n))] = 1; } }
        for (auto& t : w.trees) if (t.p.x > P.X0 && t.p.x < P.X0 + W && t.p.y > P.Y0 && t.p.y < P.Y0 + H) shut[cell(P, t.p.x, t.p.y)] = 1;
        std::vector<int> rim; for (int y = 2; y < H - 2; y++) for (int x = 2; x < W - 2; x++) { const size_t k = size_t(y) * size_t(W) + size_t(x); if (P.kind[k] == 1 && (P.kind[k - 1] > 1 || P.kind[k + 1] > 1 || P.kind[k - size_t(W)] > 1 || P.kind[k + size_t(W)] > 1)) rim.push_back(int(k)); } if (rim.empty()) continue;
        auto at = [&](int k) { return vec2{P.X0 + k % W + .5f, P.Y0 + k / W + .5f}; }; std::vector<vec2> mids; std::vector<float> way(P.kind.size()); size_t n0 = T.size(), looked = 0;
        for (int tr = 0; tr < 60000 && T.size() - n0 < 16 && looked < 900; tr++) {
            const int a = rim[size_t(g.i(int(rim.size())))], b = rim[size_t(g.i(int(rim.size())))]; const vec2 A = at(a), B = at(b), d = B - A; const float L = length(d); if (L < 13 || L > 46 || (e && (A.x < -500 || B.x < -500))) continue; const vec2 mid = (A + B) * .5f; bool ok = true; for (auto& m : mids) if (length(m - mid) < 38) { ok = false; break; } if (!ok) continue;
            const vec2 s{-d.y / L, d.x / L}; const float bow = g.range(-.10f, .10f) * L, wv = g.range(.3f, .9f), ph = g.f() * 6; std::vector<vec2> q; const int n = int(L / 1.1f); float zl = 0; for (int i = 0; i <= n && ok; i++) { const float t = float(i) / n; const vec2 p = A + d * t + s * (bow * 4 * t * (1 - t) + wv * std::sin(t * PI) * std::sin(t * L * .35f + ph)); const float z = w.groundZ(p.x, p.y); if (i && std::fabs(z - zl) > .40f) ok = false; zl = z; const size_t k = cell(P, p.x, p.y); if (shut[k] || (i > 1 && i < n - 1 && P.kind[k] < 2)) ok = false; q.push_back(p); } if (!ok) continue;
            looked++; std::fill(way.begin(), way.end(), 1e9f); std::vector<int> Q{a}, N; way[size_t(a)] = 0; const float lim = 1.9f * L; bool near = false; for (float r = 0; r < lim && !Q.empty() && !near; r += 1) { N.clear(); for (int k : Q) { if (k == b) { near = true; break; } const int x = k % W, y = k / W; for (int o = 0; o < 4; o++) { const int X = x + (o == 0) - (o == 1), Y = y + (o == 2) - (o == 3); if (X < 0 || Y < 0 || X >= W || Y >= H) continue; const int m = Y * W + X; if (P.kind[size_t(m)] != 1 || way[size_t(m)] < 1e8f) continue; way[size_t(m)] = r + 1; N.push_back(m); } } Q.swap(N); }
            if (near) continue; mids.push_back(mid); T.push_back(std::move(q)); }
        fprintf(stderr, "%s: %zu trodden side paths\n", e ? "riverside" : "morningside", T.size() - n0); if (getenv("TRAILS")) for (size_t k = n0; k < T.size(); k++) fprintf(stderr, "trail %.1f %.1f  %.1f %.1f\n", T[k][0].x, T[k][0].y, T[k].back().x, T[k].back().y); }
    return T;
}
static float trailFar(const World& w, vec3 p) { float d = 99; for (auto& t : parkTrails(w)) { if (std::fabs(t[t.size() / 2].x - p.x) > 30 || std::fabs(t[t.size() / 2].y - p.y) > 30) continue; for (auto& q : t) d = std::min(d, std::hypot(q.x - p.x, q.y - p.y)); } return d; }
static void plantPark(World& w, bool river, Rng& g) {
    static const bool none = getenv("NOPARKSMALL"); if (none) return;
    const Part& P = part(w, river); size_t nb = 0, nh = 0, ni = 0, nt = 0; const int tuft[3] = {w.proto("grass0"), w.proto("grass1"), w.proto("grass2")}, iv = w.proto("ivy_tuft"), lf = w.proto("litter_leaf"); double cs = 0; size_t ns = 0; double cb = 0, ch = 0, ci = 0, ct = 0, cl = 0; auto far = [&](vec3 p) { return P.path[cell(P, p.x, p.y)]; };
    std::vector<vec3> foot; if (!river) for (float y = -590; y < 440; y += 1.2f) for (float x = 300; x < 345; x += .5f) { float a = w.terrain.at(x, y), b = w.terrain.at(x + .8f, y); if (a - b > 3.f) { foot.push_back({x + 1.6f, y, 0}); break; } }
    // ivy creeps in runs that follow each other, thick in the middle of a patch and in single shoots round it (b_planting.cpp). It takes its numbers from its own row; those of g are drawn as ever, so that the bushes stay where they were
    int creep[4]; for (int k = 0; k < 4; k++) creep[k] = ivyCreep(w, k); auto ivy = [&](vec3 p, vec3 n, float thick) { g.i(54); g.f(); g.range(.9f, 1.7f); g.f(); Rng h(uint64_t(std::fabs(p.x) * 977 + std::fabs(p.y) * 7919) + 19); const float here = thick * ss(.34f, .60f, fbm2(p.x * .85f + 9, p.y * .85f + 17, 2)); if (h.f() > .14f * thick + .95f * here) return;
        const float yw = 6.283f * 1.4f * fbm2(p.x * .16f + 50, p.y * .16f + 7, 2) + h.gauss() * .45f, sc = h.range(.78f, 1.22f), v = h.range(205, 254), old = h.f(); p.z -= .010f * h.f(); ::tuft(w, creep[here < .22f ? 3 : h.i(3)], p, n, {uint8_t(v * .95f), uint8_t(v * mixf(.86f, .76f, old)), uint8_t(v * mixf(.84f, .77f, old))}, sc, yw, h.f()); ni++; };
    for (const char* n : {river ? "rp_wood" : "rp_mwood", river ? "rp_edge" : "rp_mdirt"}) { auto it = w.ground.find(n); if (it == w.ground.end()) continue; const bool dirt = std::string(n) == "rp_mdirt"; const std::vector<SurfTri> T = it->second;
        for (auto& t : T) { const vec3 cr = cross(t.b - t.a, t.c - t.a); const float A = length(cr) * .5f; const vec3 m = (t.a + t.b + t.c) * (1 / 3.f); if (A < 1e-4f || std::fabs(cr.z) < A) continue; const float dp = far(m), gr = parkGreen(w, m), d = fbm2(m.x * .06f + 3, m.y * .06f + 21, 2);
            auto rnd = [&]() { float u = g.f(), q = g.f(); if (u + q > 1) { u = 1 - u; q = 1 - q; } return t.a + (t.b - t.a) * u + (t.c - t.a) * q; };
            cb += A * (river ? .095f : .055f) * ss(.42f, .66f, d) * (dirt ? .35f : 1) * (dp > 1.5f); for (; cb >= 1; cb--) { vec3 p = rnd(); float q = g.f(), h = g.range(.8f, 2.1f) * (g.f() < (river ? .42f : .24f) ? 1.9f : 1.f), r = h * g.range(.5f, .8f); static const char* const SP[] = {"haze", "open", "haze", "tan", "spirea", "rose", "open", "spirea"}; int s = std::min(7, int(q * 6 + 2 * fbm2(m.x * .02f, m.y * .02f, 2))); if (s == 5) { const float f = std::min(1.f, .95f / r); r *= f; h *= f; } if (far(p) < r + 1.1f || trailFar(w, p) < r + .8f) continue; uint8_t c = uint8_t(205 + g.i(45)); plant(w, SP[s], p.x, p.y, r, h, {c, uint8_t(c - 4), uint8_t(c - 8)}, p.z - .04f); nb++; }
            ch += A * (dirt ? .06f : river ? .32f : .24f) * ss(.26f, .56f, fbm2(m.x * .11f + 60, m.y * .11f, 2)) * (dp > 1.f); for (; ch >= 1; ch--) { vec3 p = rnd(); float r = g.range(.45f, .95f), h = g.range(.25f, .60f); if (far(p) < 1.4f || trailFar(w, p) < r + .45f) continue; int c = 178 + g.i(50); plant(w, "herb", p.x, p.y, r, h, {uint8_t(c), uint8_t(c + 10), uint8_t(c - 34)}, p.z - .05f); nh++; }
            cs += A * (dirt ? 0 : .010f) * (dp > 2.f); for (; cs >= 1; cs--) { const vec3 p = rnd(); const float h = g.range(1.6f, 3.4f), r = h * g.range(.17f, .27f); if (far(p) < 2 || trailFar(w, p) < 1.1f) continue; const uint8_t c = uint8_t(200 + g.i(45)); plant(w, g.f() < .6f ? "open" : "haze", p.x, p.y, r, h, {c, c, uint8_t(c - 10)}, p.z - .05f); ns++; }      // young trees, thin and tall, that the wood has sown itself
            if (iv >= 0) { ci += A * 4.5f * ss(.62f, .72f, fbm2(m.x * .05f + 40, m.y * .05f, 2)) * (dp > .8f); for (; ci >= 1; ci--) { const vec3 p = rnd(); ivy(p, cr, ss(.62f, .74f, fbm2(p.x * .05f + 40, p.y * .05f, 2))); } }
            if (lf >= 0) { cl += A * (dp < 6 ? 1.5f : .5f); for (; cl >= 1; cl--) { uint8_t q = uint8_t(205 + g.i(50)); w.put(lf, rnd(), g.f() * 6.283f, 0, 0, {q, q, q}, g.range(.9f, 1.7f), g.f()); } }
            if (tuft[0] >= 0) { ct += A * (dp < 2.5f ? 2.2f : .9f) * (parkTurf(w, m) > .4f ? 0 : gr) /* real blades there: grass.cpp */; for (; ct >= 1; ct--) { vec3 p = rnd(); const int v = g.i(3); const float a = g.f() * 6.283f; const Tint c{uint8_t(150 + g.i(40)), uint8_t(160 + g.i(35)), 150}; const float s = g.range(.8f, 1.6f); ::tuft(w, tuft[v], p, cr, c, s, a, g.f()); nt++; } } } }
    if (iv >= 0) for (auto& f : foot) { if (fbm2(f.y * .06f, 3, 2) < .46f) continue; for (int k = 0; k < 9; k++) { vec3 p{f.x + g.f() * 1.3f, f.y + g.range(-.7f, .7f), 0}; p.z = w.groundZ(p.x, p.y); if (far(p) >= 1) ivy(p, {0, 0, 1}, 1); } }
    fprintf(stderr, "%s planting: %zu bushes, %zu low herbs, %zu ivy, %zu tufts, %zu saplings\n", river ? "riverside" : "morningside", nb, nh, ni, nt, ns);
}
extern std::vector<std::pair<vec3, vec3>> gRockFoot;      // area_morningside.cpp
static void rockFoot(World& w) {      // where the bare schist comes out of the slope: long unmown grass against the stone, crumbled pieces of it lying before it, so that no straight edge shows
    const int id[3] = {w.proto("grass0"), w.proto("grass1"), w.proto("grass2")}; if (id[0] < 0) return; Rng g(4114); size_t n = 0, k = 0;
    for (auto& e : gRockFoot) {
        const vec3 d = e.second - e.first; const float L = length(d); const vec2 o = normalize(vec2{d.y, -d.x}); const bool near = parkWalk(w, (e.first + e.second) * .5f) < 6;
        for (float s = g.f() * .3f; s < L; s += near ? g.range(.16f, .42f) : g.range(.35f, .8f)) {
            const float side = g.range(-.30f, .30f); const vec3 m = e.first + d * (s / L); vec3 p{m.x + o.x * side, m.y + o.y * side, 0}; p.z = w.groundZ(p.x, p.y); if (std::fabs(p.z - m.z) > .45f) continue; const float a = g.f() * 6.283f, c = g.f();
            if (c < .74f) { const int v = g.i(3); ::tuft(w, id[v], p, lieOf(w, p.x, p.y), {uint8_t(150 + g.i(44)), uint8_t(156 + g.i(34)), uint8_t(140 + g.i(12))}, g.range(1.1f, 2.3f), a, g.f()); n++; }
            else if (c < .80f) plant(w, "grass", p.x, p.y, g.range(.16f, .30f), g.range(.28f, .55f), {206, 214, 180}, p.z - .04f);
            else { const float r = .05f + .16f * g.f() * g.f(); const int q = 150 + g.i(70); w.put("mp_rock_block" + std::to_string(g.i(6)), {p.x, p.y, p.z - .1f * r}, a, 0, 0, {uint8_t(q), uint8_t(q), uint8_t(q - 6)}, r, g.f()); k++; }
        }
    }
    fprintf(stderr, "morningside rock foot: %zu m of edges, %zu tufts, %zu stones\n", gRockFoot.size(), n, k);
}
void stairLeaves(World& w);      // area_morningside.cpp
void morningsidePlant(World& w) { Rng g(1895); stairLeaves(w); rockFoot(w); if (!w.terrain.parkM.z.empty()) plantPark(w, false, g); if (w.ground.count("rp_wood")) plantPark(w, true, g); }
