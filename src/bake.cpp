#include <atomic>
#include <cstring>
// Offline light bake: path-traced irradiance probes storing sky visibility and bounced light for every lighting preset at once.
#include "bake.h"
#include "bvh.h"
#include "stb_image.h"
#include "bounce.h"
// ---- probes ---------------------------------------------------------------------------
struct Ctx { Bvh bvh; std::vector<vec3> alb; std::vector<vec3> layer; };
static vec3 skyIrr(const SkyMap& s, vec3 n) { float Y[9] = {1, n.y, n.z, n.x, n.x * n.y, n.y * n.z, 3 * n.z * n.z - 1, n.x * n.z, n.x * n.x - n.y * n.y}; vec3 r; for (int k = 0; k < 9; k++) r += s.sh[k] * Y[k]; return vmax(r, {0, 0, 0}); }
// from where the sky lights a surface facing n (skyMean in gi.glsl)
// the compiler is told that numbers are always finite and drops tests for it, so the bits are asked
static bool fin(float f) { uint32_t u; memcpy(&u, &f, 4); return (u >> 23 & 255) != 255; }
static bool fin(vec3 v) { return fin(v.x) && fin(v.y) && fin(v.z); }
static vec3 skyBent(float a0, vec3 a1, vec3 n) {
    float zb = clampf(a1.z / std::max(3 * a0, .03f), .1f, 1), up = std::max(n.z, 0.f), dn = std::max(-n.z, 0.f), mz = zb + (1 - zb) * (-.15f + .48f * up - .48f * dn), bz = clampf((mz - .424f) / .243f, -.25f, 1), x = n.x * .7f + a1.x, y = n.y * .7f + a1.y, l = std::sqrt(x * x + y * y), k = std::sqrt(std::max(0.f, 1 - bz * bz)) * std::min(1.f, l * 3) / std::max(l, 1e-3f);
    return vec3{x * k, y * k, bz};      // shorter than 1 where no side is favoured: straight down there is no sky to divide by
}
static vec3 lin(const uint8_t* c) { auto f = [](float t) { return t * t * (.3f * t + .7f); }; return {f(c[0] / 255.f), f(c[1] / 255.f), f(c[2] / 255.f)}; }
static void collect(World& w, Ctx& C, size_t fine = 0, const std::vector<vec2>& at = {}, vec2 reach = {0, 0}) {      // fine: with small parts and props of up to so many triangles each, round the places `at`
    const float tiny = fine ? 1e-10f : 1.6e-3f;
    C.layer.resize(N_LAYERS); parallelFor(N_LAYERS, [&](int k) { char b[160]; snprintf(b, sizeof b, "assets/textures/%02d_%s_c.jpg", k, kLayerName[k]); int x = 0, y = 0, n = 0; std::vector<uint8_t> d; vec3 s{.4f, .4f, .4f}; if (readFile(assetPath(b), d)) if (uint8_t* p = stbi_load_from_memory(d.data(), int(d.size()), &x, &y, &n, 3)) { double q[3] = {0, 0, 0}; int c = 0; for (int i = 0; i < x * y; i += 97, c++) for (int j = 0; j < 3; j++) q[j] += std::pow(p[i * 3 + j] / 255., 2.2); s = {float(q[0] / c), float(q[1] / c), float(q[2] / c)}; stbi_image_free(p); } C.layer[k] = s; });
    static const vec3 cw[8] = {{.150f, .114f, .100f}, {.30f, .255f, .195f}, {.42f, .385f, .32f}, {.20f, .15f, .125f}, {.4f, .38f, .35f}, {.27f, .20f, .16f}, {.155f, .112f, .102f}, {.34f, .3f, .26f}} /* weathered, as shaders/rears.glsl shows them */, paint[8] = {{}, {}, {.44f, .42f, .39f}, {.29f, .27f, .24f}, {}, {.42f, .345f, .215f}, {}, {}};
    std::vector<vec3> v; std::vector<uint32_t> id; auto& m = w.st; v.reserve(m.i.size()); auto add = [&](vec3 a, vec3 b, vec3 c, vec3 al) { vec3 q = cross(b - a, c - a); if (!fin(q) || dot(q, q) < 1e-14f) return; /* no area, no normal: one such would spoil every point that sees it */ v.push_back(a); v.push_back(b); v.push_back(c); C.alb.push_back(al); };
    // Stains, joints and wear, which only the shader adds, against the plain sheet: colour as drawn / colour from the sheet, over sixty views (tools/light_rank.py)
    static const struct { int m; vec3 k; } kDrawn[] = {{M_LIMESTONE, {.91f, .93f, .92f}}, {M_ASPHALT, {.95f, .95f, .90f}}, {M_STEP, {.95f, .82f, .74f}}, {M_STEPPINK, {.93f, .80f, .79f}}, {M_BRICK_HALL, {.86f, .93f, 1.01f}}, {M_BRICK_RED, {.88f, .90f, .96f}}, {M_STACKBRICK, {.83f, .83f, .82f}}, {M_GRANITE, {.83f, .83f, .80f}}, {M_PINKGRANITE, {.89f, .88f, .88f}}, {M_PALESTONE, {.92f, .91f, .88f}}, {M_JURA, {.91f, .91f, .87f}}, {M_MARBLE, {.92f, .90f, .87f}},
        {M_DECKBRICK, {1.08f, 1.23f, 1.24f}}, {M_QUARRY, {1.04f, 1.36f, 1.42f}}, {M_ASPHBLOCK, {1.01f, 1.08f, 1.34f}}, {M_PRECAST, {.94f, .93f, .91f}}, {M_BRICK_CHAPEL, {1.02f, 1.06f, 1.09f}}, {M_CARPAINT, {1.12f, 1.12f, 1.12f}}, {M_SOIL, {1.4f, 1.28f, 1.3f}}}; std::vector<vec3> as(M_COUNT, vec3{1, 1, 1}); for (auto& q : kDrawn) as[size_t(q.m)] = q.k;
    auto albedo = [&](const Vtx& a) { const MatDef& d = kMat[a.mat]; vec3 al = d.flags == 16 || d.metal > .5f ? vec3{d.r, d.g, d.b} : C.layer[d.layer] * vec3{d.r, d.g, d.b}; al = al * lin(a.c); if (a.mat == M_CITYWALL) { const int st = a.ex[3] >> 5; al = (paint[st].x > 0 ? paint[st] : cw[a.ex[3] & 7]) * .85f; } if (a.mat == M_CITYROOF) al = lin(a.c) * .88f; if (a.mat == M_LAWN) al = vec3{.040f, .049f, .015f};      /* what blades of the drawn colour let out again */ if (d.metal > .5f) al = al * .5f; return vmin(al * as[a.mat], {.85f, .85f, .85f}); };
    // walls are drawn from both sides (no culling), so their corners may go round either way; a ray that meets a back is thrown away below, and with it the light of the whole wall: the normal that is drawn decides
    double wrong = 0, all = 0; std::vector<double> by(M_COUNT, 0.);
    for (size_t i = 0; i + 2 < m.i.size(); i += 3) { const Vtx &a = m.v[m.i[i]], &b = m.v[m.i[i + 1]], &c = m.v[m.i[i + 2]]; if (std::fabs(a.p.x) > 1500 || std::fabs(a.p.y) > 1700 || a.mat == M_ROADPAINT) continue; vec3 ar = cross(b.p - a.p, c.p - a.p); if (dot(ar, ar) < tiny) continue; const bool turned = dot(ar, unpackN(a.n) + unpackN(b.n) + unpackN(c.n)) < 0; const float A = length(ar) * .5f; all += A; if (turned) { wrong += A; if (std::fabs(a.p.x) < 200 && std::fabs(a.p.y) < 330) by[a.mat] += A; } add(a.p, turned ? c.p : b.p, turned ? b.p : c.p, albedo(a)); }
    { int k = int(std::max_element(by.begin(), by.end()) - by.begin()); fprintf(stderr, "bake: %.0f of %.0f square metres stood with their back outside and were turned round, on campus most of material %d (%.0f)\n", wrong, all, k, by[size_t(k)]); }
    const size_t nStat = v.size() / 3;
    // props: a coarse shape will do for light that has crossed a court; `fine` wants benches with legs
    for (size_t k = 0; k < w.protos.size(); k++) { auto& P = w.protos[k]; if (P.foliage || P.tree || w.inst[k].empty() || P.name.compare(0, 4, "col_") == 0 /* only there to be bumped into */ || (!fine && P.radius < .3f)) continue; int l = P.nlod - 1; if (fine) while (l > 0 && !P.lod[l - 1].i.empty() && P.lod[l - 1].i.size() < fine * 3) l--; const Mesh& g = P.lod[l]; if (g.i.empty()) continue; std::vector<vec3> al; for (size_t i = 0; i + 2 < g.i.size(); i += 3) al.push_back(albedo(g.v[g.i[i]]));
        for (auto& in : w.inst[k]) { if (P.vehicle && (in.ex[0] & 28)) continue; /* cars that are there only by day or only in the evening leave no shadow for the rest of the time */ if (fine && std::none_of(at.begin(), at.end(), [&](vec2 q) { return std::fabs(in.p.x - q.x) < reach.x && std::fabs(in.p.y - q.y) < reach.y; })) continue; vec3 tint = lin(in.c); for (size_t i = 0; i + 2 < g.i.size(); i += 3) add(instXf(in, g.v[g.i[i]]), instXf(in, g.v[g.i[i + 1]]), instXf(in, g.v[g.i[i + 2]]), al[i / 3] * tint); } }
    size_t nProp = v.size() / 3 - nStat;
    double t = nowSeconds(); C.bvh.build(v, id); fprintf(stderr, "bake: %zu triangles, %zu of them props, bvh %.1fs\n", v.size() / 3, nProp, nowSeconds() - t);
}
static std::vector<std::vector<int>> lampCells(const World& w) {      // which lamps reach a square of ten metres
    std::vector<std::vector<int>> lc(100 * 100); for (size_t k = 0; k < w.lights.size(); k++) { auto& l = w.lights[k]; int x0 = int((l.p.x - l.radius + 500) / 10), x1 = int((l.p.x + l.radius + 500) / 10), y0 = int((l.p.y - l.radius + 500) / 10), y1 = int((l.p.y + l.radius + 500) / 10); for (int y = std::max(0, y0); y <= std::min(99, y1); y++) for (int x = std::max(0, x0); x <= std::min(99, x1); x++) lc[size_t(y) * 100 + x].push_back(int(k)); } return lc;
}
struct Probe { vec3 a1; float a0 = 0; };
static Probe operator*(Probe p, float s) { p.a1 = p.a1 * s; p.a0 *= s; return p; }
static Probe operator+(Probe a, Probe b) { a.a1 += b.a1; a.a0 += b.a0; return a; }
struct Job { std::string name; vec3 sun, L; bool on; SkyMap sky; float lamps; bool part = false; /* one part of the light alone, at strength one (bounce.h) */ };
struct Grid { int nx, ny, nz; vec3 org, cell; std::vector<uint8_t> ok; std::vector<Probe> S; std::vector<std::vector<vec3>> B, D; size_t n() const { return size_t(nx) * ny * nz; } vec3 at(size_t i) const { int x = int(i % nx), y = int(i / nx % ny), z = int(i / nx / ny); return org + vec3{(x + .5f) * cell.x, (y + .5f) * cell.y, (z + .5f) * cell.z}; }
    template <class F> void tri(vec3 p, F f) const { float q[3] = {(p.x - org.x) / cell.x - .5f, (p.y - org.y) / cell.y - .5f, (p.z - org.z) / cell.z - .5f}; int d[3] = {nx, ny, nz}, i[3]; float a[3]; for (int k = 0; k < 3; k++) { q[k] = clampf(q[k], 0, d[k] - 1.001f); i[k] = int(q[k]); a[k] = q[k] - i[k]; } for (int c = 0; c < 8; c++) { int x = i[0] + (c & 1), y = i[1] + (c >> 1 & 1), z = i[2] + (c >> 2); float w = ((c & 1) ? a[0] : 1 - a[0]) * ((c >> 1 & 1) ? a[1] : 1 - a[1]) * ((c >> 2) ? a[2] : 1 - a[2]); f((size_t(z) * ny + y) * nx + x, w); } }
    // the same for a surface at P facing N: probes behind it do not count (as giNear in gi.glsl)
    template <class F> void triN(vec3 P, vec3 N, F f) const { size_t id[8]; float w[8], s = 0; int m = 0; tri(P + N * (cell.x * .3f), [&](size_t i, float a) { float b = dot(at(i) - P, N) / cell.x, t = clampf((b + .05f) / .2f, 0, 1); t = t * t * (3 - 2 * t); id[m] = i; w[m] = a * std::max(.004f, t); s += w[m++]; }); if (s > 0) for (int k = 0; k < 8; k++) f(id[k], w[k] / s); }
    bool in(vec3 p) const { vec3 q = p - org; return q.x > 0 && q.y > 0 && q.z > 0 && q.x < cell.x * nx && q.y < cell.y * ny && q.z < cell.z * nz; } };
static vec3 fibo(int i, int n, float r) { float z = 1 - 2 * (i + .5f) / n, a = i * 2.3999632f + r, q = std::sqrt(std::max(0.f, 1 - z * z)); return {q * std::cos(a), q * std::sin(a), z}; }
template <class T> static void dilate(const Grid& G, std::vector<uint8_t> ok, std::vector<T*> f) {     // grow valid probes into solids so interpolation never darkens a wall
    for (int it = 0; it < 5; it++) { std::vector<uint8_t> nk = ok; for (size_t i = 0; i < G.n(); i++) if (!ok[i]) { int x = int(i % G.nx), y = int(i / G.nx % G.ny), z = int(i / G.nx / G.ny); float ws = 0; std::vector<T> s(f.size()); for (int dz = -1; dz <= 1; dz++) for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) { int X = x + dx, Y = y + dy, Z = z + dz; if (X < 0 || Y < 0 || Z < 0 || X >= G.nx || Y >= G.ny || Z >= G.nz) continue; size_t j = (size_t(Z) * G.ny + Y) * G.nx + X; if (!ok[j]) continue; float w = 1.f / (dx * dx + dy * dy + 3 * dz * dz); ws += w; for (size_t k = 0; k < f.size(); k++) s[k] = s[k] + f[k][j] * w; } if (ws > 0) { for (size_t k = 0; k < f.size(); k++) f[k][i] = s[k] * (1 / ws); nk[i] = 1; } } ok = nk; }
}
// Which cells of a grid can ever be asked: those around anything that is drawn. The others keep the value of the cell before them, which costs nothing in the file.
static std::vector<uint8_t> asked(World& w, const Grid& g) {
    std::vector<uint8_t> a(g.n(), 0); const float step = std::min(g.cell.x, g.cell.z) * .7f; auto mark = [&](vec3 p) { if (p.x < g.org.x - g.cell.x || p.y < g.org.y - g.cell.y || p.z < g.org.z - g.cell.z || p.x > g.org.x + g.cell.x * (g.nx + 1) || p.y > g.org.y + g.cell.y * (g.ny + 1) || p.z > g.org.z + g.cell.z * (g.nz + 1)) return; g.tri(p, [&](size_t j, float) { a[j] = 1; }); };
    auto face = [&](vec3 A, vec3 B, vec3 C) { vec3 n = cross(B - A, C - A); const float l = length(n); if (l > 1e-9f) n = n * (1 / l); const int N = std::min(4000, std::max(1, int(std::ceil(std::max(length(B - A), std::max(length(C - A), length(C - B))) / step)))); for (int i = 0; i <= N; i++) for (int j = 0; j <= N - i; j++) { const vec3 p = A + (B - A) * (float(i) / N) + (C - A) * (float(j) / N); for (float o : {-.95f, 0.f, .95f}) mark(p + n * o); mark(p + vec3{0, 0, .9f}); } };
    auto& m = w.st; for (size_t i = 0; i + 2 < m.i.size(); i += 3) face(m.v[m.i[i]].p, m.v[m.i[i + 1]].p, m.v[m.i[i + 2]].p);
    for (size_t k = 0; k < w.protos.size(); k++) { auto& P = w.protos[k]; for (int l = 0; l < P.nlod; l++) { const Mesh& q = P.lod[l]; if (P.tree || P.foliage) { std::vector<vec3> some; for (size_t i = 0; i < q.v.size(); i += 7) some.push_back({float(i), 0, 0}); for (auto& in : w.inst[k]) for (vec3 i : some) { const vec3 p = instXf(in, q.v[size_t(i.x)]); mark(p); mark(p + vec3{.5f, .5f, .6f}); mark(p - vec3{.5f, .5f, .4f}); } } else if (l == P.nlod - 1) for (auto& in : w.inst[k]) for (size_t i = 0; i + 2 < q.i.size(); i += 3) face(instXf(in, q.v[q.i[i]]), instXf(in, q.v[q.i[i + 1]]), instXf(in, q.v[q.i[i + 2]])); } }
    std::vector<uint8_t> b = a; for (size_t i = 0; i < a.size(); i++) if (a[i]) { const int x = int(i % g.nx), y = int(i / g.nx % g.ny), z = int(i / g.nx / g.ny); if (x) b[i - 1] = 1; if (x < g.nx - 1) b[i + 1] = 1; if (y) b[i - g.nx] = 1; if (y < g.ny - 1) b[i + g.nx] = 1; if (z) b[i - size_t(g.nx) * g.ny] = 1; if (z < g.nz - 1) b[i + size_t(g.nx) * g.ny] = 1; } return b;      // and one more all round, for coarser and finer models of the same thing
}
// ---- the probes corrected by what the surfaces themselves see ---------------------------------
// Probes two metres apart tell the wall behind a row of columns how light it is outside, and the ceiling of a porch how open the street: up to four times too much. So the light is also traced where
// it is used, on about one spot to every square metre of wall, ceiling, column and ground, and the probes are changed until reading them as the renderer does (giNear) gives each spot its due. What
// nearer things than 1.7 m take away is left out, since shading by what is on the screen (gtao.frag) takes that away again; `share` is its fall-off.
struct Spot { uint32_t id[8]; float w[8]; vec3 p, n; float open, trust; };
static float share(float t) { return clampf(1.4f - 1.4f * t / 1.7f, 0, 1); }
static vec3 cosRay(vec3 n, int i, int m, float rot) { const float z = 1 - 2 * (i + .5f) / m, a = i * 2.3999632f + rot, q = std::sqrt(std::max(0.f, 1 - z * z)); return normalize(n * 1.001f + vec3{q * std::cos(a), q * std::sin(a), z}); }
static std::vector<Spot> spotsOf(const Ctx& C, const Grid& g, int rays) {
    const float per = 4 / (g.cell.x * g.cell.x); const size_t nt = C.bvh.tris.size(), CH = 4096; std::vector<std::vector<Spot>> part((nt + CH - 1) / CH);
    parallelFor(int(part.size()), [&](int c) { for (size_t t = size_t(c) * CH; t < std::min(nt, size_t(c + 1) * CH); t++) {
        const auto& T = C.bvh.tris[t]; vec3 n = cross(T.e1, T.e2); const float l = length(n); if (!(l > 1e-8f)) continue; n = n * (1 / l); const float want = l * .5f * per; int k = int(want + hashf(int(t), 71)); k = std::min(k, 4000);
        for (int i = 0; i < k; i++) {
            float a = hashf(int(t) * 31 + i, 72), b = hashf(int(t) * 17 + i, 73); if (a + b > 1) { a = 1 - a; b = 1 - b; } Spot s; s.p = T.a + T.e1 * a + T.e2 * b; s.n = n; if (!g.in(s.p) || !g.in(s.p + n * g.cell.x)) continue;
            const float rot = hashf(int(t) + i * 7, 74) * 6.283f; for (int side = 0; side < 2; side++, n = n * -1.f, s.n = n) {      // a face wound the wrong way round shows its back: then that side is what is lit
            int back = 0, out = 0, under = 0; float sky = 0, sum = 0; for (int r = 0; r < rays; r++) { vec3 d = cosRay(n, r, rays, rot); Bvh::Hit h; if (C.bvh.trace(s.p + n * .004f, d, 900, h)) { if (h.back && h.t < 6) back++; out += h.t > 9; sum += 1 - share(h.t); } else { out++; under += d.z < -.05f; sum += 1; sky += d.z > -.02f ? 1 : 0; } }
            if (back > rays / 4 || sum < rays * .2f || out < rays * .04f || under > rays / 16) continue;      // inside a wall, in a gap, in a room or on the underside of the ground: nobody sees it
            s.open = sky / sum; s.trust = std::pow(sum / rays, 1.5f); int m = 0; for (float& q : s.w) q = 0; for (auto& q : s.id) q = 0; g.triN(s.p, n, [&](size_t j, float w) { s.id[m] = uint32_t(j); s.w[m++] = w; }); part[c].push_back(s);
            if (side) n = n * -1.f; break; }
        } } });
    std::vector<Spot> r; for (auto& q : part) r.insert(r.end(), q.begin(), q.end()); return r;
}
static float stops(float a, float b) { return std::fabs(std::log2((a + .02f) / (b + .02f))); }
// Mean of the six neighbours, for corrections that must not jump from one probe to the next: a probe that few spots ask, or none, follows those round it.
template <class T> static void around(const Grid& g, const std::vector<T>& v, std::vector<T>& o) {
    const int X = g.nx, Y = g.ny, Z = g.nz; parallelFor(Z, [&](int z) { for (int y = 0; y < Y; y++) for (int x = 0; x < X; x++) { const size_t i = (size_t(z) * Y + y) * X + x, a = X, b = size_t(X) * Y; o[i] = (v[x ? i - 1 : i] + v[x < X - 1 ? i + 1 : i] + v[y ? i - a : i] + v[y < Y - 1 ? i + a : i] + v[z ? i - b : i] + v[z < Z - 1 ? i + b : i]) * (1 / 6.f); } });
}
// Probes that landed in a cranny (inside a hollow parapet, between a wall and what is set before it) see next to nothing, though they are in the open air by the count of back faces. The surfaces round them,
// which read them, get far more: those probes do not speak for the place and are filled in from their neighbours like the ones in walls.
static size_t dropBlind(Grid& g, const std::vector<Spot>& S) {
    const size_t n = g.n(); std::vector<float> w(n), want(n); std::vector<vec3> nw(n); for (auto& s : S) for (int k = 0; k < 8; k++) { const float a = s.w[k]; const uint32_t i = s.id[k]; w[i] += a; want[i] += a * s.open; nw[i] += s.n * a; }
    size_t c = 0; for (size_t i = 0; i < n; i++) if (g.ok[i] && w[i] > .2f && g.S[i].a0 < .15f) { const float has = g.S[i].a0 * w[i] + .667f * dot(g.S[i].a1, nw[i]); if (want[i] > .1f * w[i] && has < .5f * want[i]) { g.ok[i] = 0; g.S[i] = {}; c++; } } return c;
}
// Least squares on the relative error. A spot is met by eight probes, so many settings meet all spots equally well, among them such with one probe at nought and its neighbours far too bright: a black diamond
// two metres across on an open wall. So the change made to a probe is held to the change of its neighbours. With every other spot left out of the fit and used as a check, that is also nearer the truth: 0.255 stops off instead of 0.277.
static void fitSky(Grid& g, const std::vector<Spot>& S) {
    const size_t n = g.n(); auto read = [&](const Spot& s) { float a = 0; vec3 v; for (int k = 0; k < 8; k++) { a += g.S[s.id[k]].a0 * s.w[k]; v += g.S[s.id[k]].a1 * s.w[k]; } return clampf(a + .667f * dot(v, s.n), 0, 1); }; auto off = [&] { double e = 0; for (auto& s : S) e += stops(read(s), s.open); return e / std::max<size_t>(1, S.size()); };
    const double e0 = off(); const float HOLD = 5.f, EVEN = 5.f; const int IT = 60; const std::vector<Probe> was = g.S; std::vector<Probe> num(n), den(n), ch(n), nb(n);
    for (int it = 0; it < IT; it++) {
        std::fill(num.begin(), num.end(), Probe{}); for (size_t i = 0; i < n; i++) ch[i] = g.S[i] + was[i] * -1.f; around(g, ch, nb);
        for (auto& s : S) { const float W = s.trust / ((s.open + .2f) * (s.open + .2f)), l1 = .667f * (std::fabs(s.n.x) + std::fabs(s.n.y) + std::fabs(s.n.z)), r = s.open - read(s), x = r / (s.open + .2f), e = r * W / ((1 + l1) * (1 + x * x)) /* what no probe can tell, the shade in a groove, does not pull */; const vec3 A = s.n * .667f; for (int k = 0; k < 8; k++) { if (s.w[k] <= 0) continue; auto& q = num[s.id[k]]; q.a0 += s.w[k] * e; q.a1 += A * (s.w[k] * e); if (!it) { auto& d = den[s.id[k]]; d.a0 += s.w[k] * W; d.a1 += vec3{std::fabs(A.x), std::fabs(A.y), std::fabs(A.z)} * (s.w[k] * W); } } }
        for (size_t i = 0; i < n; i++) { Probe& p = g.S[i]; const Probe b = (nb[i] + ch[i] * -1.f) * EVEN; const float K = HOLD + EVEN; p.a0 = clampf(p.a0 + 1.5f * (num[i].a0 + b.a0) / (den[i].a0 + K), 0, 1); const vec3 d = num[i].a1 + b.a1, m = den[i].a1; p.a1 += vec3{d.x / (m.x + K), d.y / (m.y + K), d.z / (m.z + K)} * 1.5f; const float l = length(p.a1), top = std::min(1.f, 3 * p.a0); if (l > top) p.a1 = p.a1 * (top / std::max(l, 1e-6f)); }
    }
    fprintf(stderr, "sky light on %zu spots: off by %.3f stops before, %.3f after\n", S.size(), e0, off());
}
// T: per light, what arrives at each spot. Each probe gets a factor and a turn of its lean: with a factor alone the ground came out right on average only by being too light while the walls round it were too dark.
// Few rays find a small sunlit patch, so what arrives at one spot is a rough guess, right only on average. The mean of the logarithms of rough guesses lies far below the logarithm of their mean (a court's shady wall came out
// at two fifths of its light); the mean of the ratios to what the probes say does not.
static void fitBounce(Grid& g, const std::vector<Spot>& S, const std::vector<std::vector<float>>& T) {
    const size_t n = g.n(); struct Said { double off0, off1, up0, up1, side0, side1; }; std::vector<Said> say(T.size()); const vec3 LM{.21f, .72f, .07f}; parallelFor(int(T.size()), [&](int k) {
        std::vector<float> b(n), f(n, 1.f), lf(n, 0.f), nb(n), m(S.size()), u(S.size()); std::vector<vec3> turn(n), nt(n); for (size_t i = 0; i < n; i++) b[i] = dot(g.B[k][i], LM); double mean = 0; for (float t : T[k]) mean += t; const float eps = float(mean / std::max<size_t>(1, S.size())) * .02f + 1e-9f; auto& D = g.D[k];
        auto read = [&] { for (size_t s = 0; s < S.size(); s++) { const Spot& q = S[s]; float a = 0; vec3 d; for (int j = 0; j < 8; j++) { const uint32_t i = q.id[j]; a += q.w[j] * b[i] * f[i]; d += (D[i] + turn[i]) * q.w[j]; } u[s] = std::max(.12f, 1 + .667f * dot(d, q.n)); m[s] = a * u[s]; } };      // as giE has it
        auto off = [&](double& e, double& up, double& side) { double a[2] = {}, t[2] = {}; e = 0; for (size_t s = 0; s < S.size(); s++) { const int c = S[s].n.z > .8f ? 0 : std::fabs(S[s].n.z) < .3f ? 1 : -1; if (c >= 0) { a[c] += m[s]; t[c] += T[k][s]; } e += std::fabs(std::log2((m[s] + eps) / (T[k][s] + eps))); } e /= double(std::max<size_t>(1, S.size())); up = a[0] / std::max(1e-12, t[0]); side = a[1] / std::max(1e-12, t[1]); };
        read(); off(say[size_t(k)].off0, say[size_t(k)].up0, say[size_t(k)].side0); const float EVEN = 1.f, HOLD = .02f, KEEP = .15f; struct Sum { float a = 0, r = 0; vec3 c, cr; float xx = 0, yy = 0, zz = 0, xy = 0, xz = 0, yz = 0; }; std::vector<Sum> sm(n);
        for (int it = 0; it < 40; it++) {
            std::fill(sm.begin(), sm.end(), Sum{}); around(g, lf, nb); around(g, turn, nt); for (size_t s = 0; s < S.size(); s++) { const Spot& q = S[s]; const float r = std::min((T[k][s] + eps) / (m[s] + eps), 25.f) - 1; const vec3 c = q.n * (.667f / std::max(u[s], .4f)); for (int j = 0; j < 8; j++) { const float a = q.w[j] * q.trust; if (a <= 0) continue; Sum& x = sm[q.id[j]]; x.a += a; x.r += a * r; x.c += c * a; x.cr += c * (a * r); x.xx += a * c.x * c.x; x.yy += a * c.y * c.y; x.zz += a * c.z * c.z; x.xy += a * c.x * c.y; x.xz += a * c.x * c.z; x.yz += a * c.y * c.z; } }
            for (size_t i = 0; i < n; i++) {      // least squares for the four numbers of a probe, held to its neighbours
                const Sum& x = sm[i]; const float K = EVEN + HOLD, L = EVEN * .5f + KEEP; const vec3 pl = (nt[i] * EVEN - turn[i] * EVEN) * .5f - turn[i] * KEEP; float M[4][5] = {{x.a + K, x.c.x, x.c.y, x.c.z, x.r + EVEN * (nb[i] - lf[i]) - HOLD * lf[i]}, {x.c.x, x.xx + L, x.xy, x.xz, x.cr.x + pl.x}, {x.c.y, x.xy, x.yy + L, x.yz, x.cr.y + pl.y}, {x.c.z, x.xz, x.yz, x.zz + L, x.cr.z + pl.z}};
                for (int a = 0; a < 4; a++) for (int c = a + 1; c < 4; c++) { const float h = M[c][a] / M[a][a]; for (int d = a; d < 5; d++) M[c][d] -= h * M[a][d]; } float v[4]; for (int a = 3; a >= 0; a--) { v[a] = M[a][4]; for (int c = a + 1; c < 4; c++) v[a] -= M[a][c] * v[c]; v[a] /= M[a][a]; }
                lf[i] = clampf(lf[i] + clampf(v[0], -.5f, .5f) * .7f, -2.3f, 1.1f); f[i] = std::exp(lf[i]); vec3 t = turn[i] + vec3{clampf(v[1], -.4f, .4f), clampf(v[2], -.4f, .4f), clampf(v[3], -.4f, .4f)} * .7f; const float l = length(t); turn[i] = l > 1 ? t * (1 / l) : t; const vec3 e = D[i] + turn[i]; const float le = length(e); if (le > 2) turn[i] = e * (2 / le) - D[i]; }
            read(); }
        off(say[size_t(k)].off1, say[size_t(k)].up1, say[size_t(k)].side1); for (size_t i = 0; i < n; i++) { g.B[k][i] = g.B[k][i] * f[i]; D[i] = D[i] + turn[i]; }
    }); for (size_t k = 0; k < T.size(); k += 5) { const Said& q = say[k]; fprintf(stderr, "bounce %zu: off by %.3f stops before, %.3f after; what lies flat gets x%.2f before, x%.2f after, what stands x%.2f before, x%.2f after\n", k, q.off0, q.off1, q.up0, q.up1, q.side0, q.side1); }
}
// How much open sky the ground itself sees, every 16 cm over the whole campus. The probes above stand 2 m apart and know nothing of the shade under a bench or a table, and shading by what is on the
// screen cannot know it either: the underside of the seat is not in the picture. Straight-up texels only; the same 128 directions for all, so that the map is free of noise and packs well.
static bool bakeOpen(World& w) {
    const float x0 = -190, y0 = -330, s = .1625f; const int W = 2714, H = 4062, NR = 128; double t0 = nowSeconds(); Ctx C; collect(w, C, 1200, {{30, 0}}, {235, 345});
    std::vector<vec3> dir(NR); for (int i = 0; i < NR; i++) { float u = (i + .5f) / NR, a = i * 2.3999632f, r = std::sqrt(u); dir[i] = {r * std::cos(a), r * std::sin(a), std::sqrt(1 - u)}; }
    std::vector<uint8_t> v(size_t(W) * H), ok(v.size());
    std::vector<float> hz(v.size()); std::atomic<long> traced{0}; auto look = [&](int i, int j) {
        vec3 p{x0 + (i + .5f) * s, y0 + (j + .5f) * s, 0}; p.z = w.groundZ(p.x, p.y); Bvh::Hit h; if (C.bvh.trace(p + vec3{0, 0, .08f}, {0, 0, -1}, .6f, h)) { if (h.back) return; p.z += .08f - h.t; } p.z += .012f;
        int open = 0, back = 0; for (auto& d : dir) { if (!C.bvh.trace(p, d, 400, h)) open++; else if (h.back && h.t < 2) back++; } if (back > NR / 4) return; size_t k = size_t(j) * W + i; ok[k] = 1; v[k] = uint8_t(open * 127 / NR); hz[k] = p.z; traced++; };
    // every second one each way first; between them only where these differ, by shade or by height
    parallelFor(H / 2, [&](int j) { for (int i = 0; i < W; i += 2) look(i, j * 2); });
    parallelFor(H, [&](int j) { for (int i = 0; i < W; i++) { if (!(i & 1) && !(j & 1)) continue; int lo = 255, hi = 0, n = 0, sum = 0; float zl = 1e9f, zh = -1e9f; for (int b = (j & 1) ? -1 : 0; b <= 1; b += 2) for (int a = (i & 1) ? -1 : 0; a <= 1; a += 2) { const int x = i + a, y = j + b; if (x < 0 || y < 0 || x >= W || y >= H) continue; const size_t q = size_t(y) * W + x; if (!ok[q]) continue; n++; sum += v[q]; lo = std::min(lo, int(v[q])); hi = std::max(hi, int(v[q])); zl = std::min(zl, hz[q]); zh = std::max(zh, hz[q]); }
        const int want = ((i & 1) ? 2 : 1) * ((j & 1) ? 2 : 1); if (n == want && hi - lo <= 3 && zh - zl < .05f) { const size_t k = size_t(j) * W + i; v[k] = uint8_t((sum + n / 2) / n); ok[k] = 2; } else if (n) look(i, j); } });
    fprintf(stderr, "open sky: %.0f%% of the points traced\n", 100. * double(traced) / double(v.size()));
    for (int it = 0; it < 6; it++) { auto v2 = v; auto k2 = ok; parallelFor(H - 2, [&](int jj) { int j = jj + 1; for (int i = 1; i < W - 1; i++) { size_t k = size_t(j) * W + i; if (ok[k]) continue; int a = 0, n = 0; for (int d : {-1, 1, -W, W, -W - 1, -W + 1, W - 1, W + 1}) if (ok[k + d]) { a += v[k + d]; n++; } if (n) { v2[k] = uint8_t(a / n); k2[k] = 1; } } }); v.swap(v2); ok.swap(k2); }      // under the walls, so that their feet do not go dark
    { auto v2 = v; parallelFor(H - 2, [&](int jj) { int j = jj + 1; for (int i = 1; i < W - 1; i++) { size_t k = size_t(j) * W + i; v2[k] = uint8_t((v[k] * 4 + (v[k - 1] + v[k + 1] + v[k - W] + v[k + W]) * 2 + v[k - W - 1] + v[k - W + 1] + v[k + W - 1] + v[k + W + 1] + 8) / 16); } }); v.swap(v2); }
    std::vector<uint8_t> f(24 + v.size()); int32_t wh[2] = {W, H}; float g[4] = {x0, y0, 1 / (W * s), 1 / (H * s)}; memcpy(&f[0], wh, 8); memcpy(&f[8], g, 16); memcpy(&f[24], v.data(), v.size());
    fprintf(stderr, "open sky over the ground: %d x %d, %.0fs\n", W, H, nowSeconds() - t0); return packWrite(assetPath("assets/light/open.pak"), f, 1);
}
static void saveSuns(World& w, const Grid& g, int gi) {      // sun<gi>.pak: head, which cells are there, then for every place of the sun six bytes a cell as in saveVolume
    const auto a = asked(w, g); const size_t n = g.n(); size_t c = 0; for (auto q : a) c += q; std::vector<uint8_t> r(48 + (n / 8 / 6 + 1) * 6, 0); const size_t h0 = r.size(); int h[3] = {g.nx, g.ny, g.nz}; memcpy(&r[0], h, 12); memcpy(&r[12], &g.org, 12); memcpy(&r[24], &g.cell, 12); for (size_t i = 0; i < n; i++) if (a[i]) r[48 + i / 8] |= uint8_t(1 << (i & 7));
    r.resize(h0 + c * 6 * SUNS); uint8_t* q = &r[h0]; auto u8 = [](float f) { return clampf(f * 255 + .5f, 0, 255); }; for (int k = 0; k < SUNS; k++) for (size_t i = 0; i < n; i++) if (a[i]) { const vec3 d = g.D[k][i], b = g.B[k][i]; for (int j = 0; j < 3; j++) q[j] = coarse(int(u8(((&d.x)[j] + 2) / 4)), 6); packLight(b, q + 3); q += 6; }
    packWrite(assetPath("assets/light/sun" + std::to_string(gi) + ".pak"), r, 6); fprintf(stderr, "sun%d: %zu of %zu cells kept\n", gi, c, n);
}
static int bakeLight(World& w, const Ctx& C, std::vector<Job>& J, bool bSun);
// "light": everything that depends on the buildings, at one go: the parts for any hour, the presets, the open map. What stands on the same grid shares its rays.
int bake(World& w, const std::string& id) {
    if (id == "open") return bakeOpen(w) ? 0 : 1; const bool all = id == "light", bSky = all || id == "basis" || id == "basis_sky", bSun = all || id == "basis" || id == "basis_sun"; std::vector<int> pre; for (int k = 0; k < kPresetCount; k++) if (!kPresets[k].base && !kPresets[k].moment && (all || id == "all" || id == "sky" || id == "gi" || id == kPresets[k].id || id == std::string("sky_") + kPresets[k].id)) pre.push_back(k); if (pre.empty() && !bSky && !bSun) { fprintf(stderr, "unknown preset %s\n", id.c_str()); return 1; }
    if (id != "gi" && !all) for (int k : pre) bakeSky(k); if (!id.compare(0, 3, "sky")) return 0;
    { Ctx C; collect(w, C); std::vector<Job> J; for (int k : pre) { Job j; const Preset& P = kPresets[k]; j.name = P.id; j.sun = sunDirOf(P); j.L = P.sun; j.on = P.sun.x > 0; j.lamps = P.lamps; if (!loadSky(P.id, j.sky)) return 1; J.push_back(j); }
      if (bSky) { Job j; j.part = true; j.name = "sky"; j.on = false; j.lamps = 0; j.sky.sh[0] = j.sky.sh[2] = {.5f, .5f, .5f}; J.push_back(j); j.name = "lamps"; j.sky.sh[0] = j.sky.sh[2] = {}; j.lamps = BASE_LAMPS; J.push_back(j); }
      if (!J.empty()) if (int e = bakeLight(w, C, J, false)) return e;
      if (bSun) { J.clear(); for (int k = 0; k < SUNS; k++) { Job j; j.part = true; j.name = "sun" + std::to_string(k); j.sun = sunPlace(k); j.L = vec3{1, 1, 1} * BASE_SUN; j.on = true; j.lamps = 0; J.push_back(j); } if (int e = bakeLight(w, C, J, true)) return e; } }
    return all || id == "all" || (id == "gi" && !getenv("NOOPEN")) ? bakeOpen(w) ? 0 : 1 : 0;
}
static int bakeLight(World& w, const Ctx& C, std::vector<Job>& J, bool bSun) {
    Grid G[2]; G[1] = {118, 150, 22, {-708, -900, 4}, {12, 12, 6}, {}, {}, {}, {}}; float gc = getenv("BAKECELL") ? float(atof(getenv("BAKECELL"))) : bSun ? 4.f : 2.f; if (bSun) G[1] = {59, 75, 11, {-708, -900, 4}, {24, 24, 12}, {}, {}, {}, {}}; G[0] = {int(441 / gc + .5f), int(660 / gc + .5f), int(60 / (gc * .8333f) + .5f), {-190, -330, 37.5f}, {gc, gc, gc * .8333f}, {}, {}, {}, {}};
    const std::vector<std::vector<int>> lc = lampCells(w);
    for (int gi : {1, 0}) {
        Grid& g = G[gi]; size_t n = g.n(); double t0 = nowSeconds(); g.ok.assign(n, 0); g.S.assign(n, {}); g.B.assign(J.size(), std::vector<vec3>(n)); g.D = g.B; const int NR = gi ? 72 : 112; const int CH = 512;
        // pass 1: sky visibility
        parallelFor(int((n + CH - 1) / CH), [&](int c) { for (size_t i = size_t(c) * CH; i < std::min(n, size_t(c + 1) * CH); i++) { vec3 p = g.at(i); float tz = w.terrain.at(p.x, p.y); if (p.z < tz - (gi ? 6 : 2.6f)) continue; int back = 0; Probe s; float rot = hashf(int(i), gi) * 6.283f; for (int r = 0; r < NR; r++) { vec3 d = fibo(r, NR, rot); Bvh::Hit h; if (C.bvh.trace(p, d, 900, h)) { if (h.back) back++; } else if (d.z > 0) { s.a0 += 1; s.a1 += d; } } if (back > NR * .22f) continue; g.ok[i] = 1; s.a0 /= NR; s.a1 = s.a1 * (3.f / NR); g.S[i] = s; } });
        const bool fit = gi == 0 && !getenv("NOFIT"); std::vector<Spot> spots; if (fit) { spots = spotsOf(C, g, 96); fprintf(stderr, "%zu probes in crannies left out\n", dropBlind(g, spots)); }
        std::vector<uint8_t> valid = g.ok; { std::vector<Probe*> f{g.S.data()}; dilate(g, valid, f); } if (fit) fitSky(g, spots); double t1 = nowSeconds(); size_t nv = 0; for (auto o : valid) nv += o;
        // three passes sharing the same rays; each gathers the one before
        std::atomic<long> bad{0}; const int LAST = 2; for (int it = 0; it <= LAST; it++) {
            auto B = std::vector<std::vector<vec3>>(J.size(), std::vector<vec3>(n)); auto D = B; int nr = it == LAST ? NR : NR / 3;
            auto glow = [&](vec3 p, vec3 d, const Bvh::Hit& h, std::vector<vec3>& out) {      // what the surface that a ray has met sends back, for every light
                vec3 q = p + d * h.t; vec3 N = dot(h.n, d) > 0 ? -h.n : h.n; vec3 al = C.alb[h.id]; vec3 o = q + N * .05f; const Grid& L = gi == 0 && !g.in(q) ? G[1] : g; Probe s; L.triN(q, N, [&](size_t j, float a) { s = s + L.S[j] * a; }); float f = clampf(s.a0 + .667f * dot(s.a1, N), 0, 1); vec3 bent = skyBent(s.a0, s.a1, N);
                    for (size_t k = 0; k < J.size(); k++) { vec3 E = skyIrr(J[k].sky, bent) * (f / (.5f + .5f * bent.z)); if (it || &L != &g) { vec3 e, dr; L.triN(q, N, [&](size_t j, float a) { e += L.B[k][j] * a; dr += L.D[k][j] * a; }); E += e * std::max(.12f, 1 + .667f * dot(dr, N)); } if (J[k].on) { float nl = dot(N, J[k].sun); if (nl > 0 && !C.bvh.occluded(o, J[k].sun, 900)) E += J[k].L * (nl / PI); } if (J[k].lamps > 0) { int cx = int((q.x + 500) / 10), cy = int((q.y + 500) / 10); if (cx >= 0 && cy >= 0 && cx < 100 && cy < 100) for (int l : lc[size_t(cy) * 100 + cx]) { auto& lt = w.lights[l]; vec3 v = lt.p - q; float d2 = dot(v, v); float nl = dot(N, v); if (nl <= 0 || d2 > lt.radius * lt.radius || (lt.from > J[k].lamps && !J[k].part)) continue; float wd = 1 - d2 * d2 / std::pow(lt.radius, 4.f); E += lt.color * (lt.lumens * J[k].lamps * wd * wd * nl / std::sqrt(d2) / std::max(d2, .5f) / PI); } }
                        vec3 R = E * al; if (!fin(R)) { if (bad++ < 6) fprintf(stderr, "not a number at %.1f %.1f %.1f: normal %d %.2f, colour %d, open %d %.3f, bent %d, sky %d\n", q.x, q.y, q.z, fin(N), N.z, fin(al), fin(s.a0) && fin(s.a1), s.a0, fin(bent), fin(skyIrr(J[k].sky, bent))); R = {}; } out[k] = R; } };
            parallelFor(int((n + CH - 1) / CH), [&](int c) { std::vector<vec3> b(J.size()), dd(J.size()), R(J.size()); for (size_t i = size_t(c) * CH; i < std::min(n, size_t(c + 1) * CH); i++) { if (!valid[i]) continue; vec3 p = g.at(i); for (auto& q : b) q = {}; for (auto& q : dd) q = {}; float rot = hashf(int(i), gi) * 6.283f;
                for (int r = 0; r < nr; r++) { vec3 d = fibo(r, nr, rot); Bvh::Hit h; if (!C.bvh.trace(p, d, 900, h) || h.back) continue; glow(p, d, h, R); for (size_t k = 0; k < J.size(); k++) { b[k] += R[k]; dd[k] += d * dot(R[k], vec3{.21f, .72f, .07f}); } }
                for (size_t k = 0; k < J.size(); k++) { B[k][i] = b[k] * (1.f / nr); float lm = dot(b[k], vec3{.21f, .72f, .07f}); D[k][i] = lm > 0 ? dd[k] * (3 / lm) : vec3{}; } } });
            std::vector<vec3*> f; for (auto& q : B) f.push_back(q.data()); for (auto& q : D) f.push_back(q.data()); dilate(g, valid, f);
            std::vector<std::vector<float>> T; if (fit && it == LAST) {
                const int NS = bSun ? 64 : 48; T.assign(J.size(), std::vector<float>(spots.size())); parallelFor(int((spots.size() + 255) / 256), [&](int c) { std::vector<vec3> R(J.size()); std::vector<float> e(J.size()); for (size_t s = size_t(c) * 256; s < std::min(spots.size(), size_t(c + 1) * 256); s++) {
                    const Spot& q = spots[s]; float sum = 0; for (float& x : e) x = 0; const vec3 o = q.p + q.n * .004f; const float rot = hashf(int(s), 75) * 6.283f; for (int r = 0; r < NS; r++) { vec3 d = cosRay(q.n, r, NS, rot); Bvh::Hit h; if (!C.bvh.trace(o, d, 900, h)) { sum += 1; continue; } const float far = 1 - share(h.t); sum += far; if (h.back || far <= 0) continue; glow(o, d, h, R); for (size_t k = 0; k < J.size(); k++) e[k] += far * dot(R[k], vec3{.21f, .72f, .07f}); }
                    for (size_t k = 0; k < J.size(); k++) T[k][s] = e[k] / std::max(sum, .5f); } }); }
            g.B.swap(B); g.D.swap(D); if (!T.empty()) fitBounce(g, spots, T);
        }
        // light denoise along each axis between valid neighbours, then store
        if (bSun) { fprintf(stderr, "suns %d: visibility %.0fs, bounce %.0fs\n", gi, t1 - t0, nowSeconds() - t1); saveSuns(w, g, gi); continue; }
        for (size_t k = 0; k < J.size(); k++) { Volume v; v.nx = g.nx; v.ny = g.ny; v.nz = g.nz; v.org = g.org; v.cell = g.cell; v.S.resize(n * 4); v.D.resize(n * 4); v.B.resize(n); auto u8 = [](float f) { return uint8_t(clampf(f * 255 + .5f, 0, 255)); }; for (size_t i = 0; i < n; i++) { const Probe& s = g.S[i]; v.S[i * 4] = u8(s.a0); v.S[i * 4 + 1] = u8(s.a1.x * .5f + .5f); v.S[i * 4 + 2] = u8(s.a1.y * .5f + .5f); v.S[i * 4 + 3] = u8(s.a1.z * .5f + .5f); vec3 d = g.D[k][i]; v.D[i * 4] = u8((d.x + 2) / 4); v.D[i * 4 + 1] = u8((d.y + 2) / 4); v.D[i * 4 + 2] = u8((d.z + 2) / 4); v.D[i * 4 + 3] = 255; v.B[i] = rgb9e5(g.B[k][i]); } saveVolume(assetPath("assets/light/gi" + std::to_string(gi)), J[k].name, v, !J[k].part); }
        size_t dark = 0; for (size_t i = 0; i < n; i++) if (valid[i] && (!fin(g.B[0][i]) || dot(g.B[0][i], g.B[0][i]) <= 0)) dark++; fprintf(stderr, "gi%d: %zu/%zu probes, %.2f%% without any bounced light, %ld broken hits, visibility %.0fs, bounce %.0fs\n", gi, nv, n, 100. * dark / std::max<size_t>(1, nv), bad.load(), t1 - t0, nowSeconds() - t1); if (dark * 10 > nv) { fprintf(stderr, "the bounced light is broken; nothing usable was written\n"); return 1; }
    }
    return 0;
}

// ---- the truth -----------------------------------------------------------------------
// Light arriving at every pixel of a view, followed along real paths: what the fast methods of the renderer are measured against (--shots with TRUTH=samples writes
// NAME.truth: width, height, then per pixel light / pi, colour of the surface, distance, brightness of the light straight from the sun and straight from the sky; rows top first). No leaves.
static uint32_t rnd32(uint32_t& s) { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
static float rnd1(uint32_t& s) { return float(rnd32(s) >> 8) * (1.f / 16777216); }
static std::unique_ptr<Ctx> gT; static Bvh gLeaf; static std::vector<CrownAt> gCrown; static std::vector<std::pair<float, vec3>> gLook;      // cards of leaves by crown; what share of a card hides the light on this day, and its colour
static std::vector<std::vector<int>> gLamp; static const std::vector<Light>* gLights;
static vec3 cosDir(vec3 n, uint32_t& s) { float a = rnd1(s) * 2 * PI, z = 2 * rnd1(s) - 1, q = std::sqrt(std::max(0.f, 1 - z * z)); vec3 d = n + vec3{q * std::cos(a), q * std::sin(a), z} * .999f; return normalize(d); }
static bool leafOn(vec3 o, vec3 d, float tm, uint32_t& s, Bvh::Hit& h) { for (float t0 = 0; t0 < tm;) { if (!gLeaf.trace(o + d * t0, d, tm - t0, h)) return false; t0 += h.t; if (rnd1(s) < gLook[h.id].first) { h.t = t0; return true; } t0 += 1e-3f; } return false; }
static bool behindLeaves(vec3 o, vec3 d, float tm, uint32_t& s) { Bvh::Hit h; return !gLook.empty() && leafOn(o, d, tm, s, h); }
struct SkyLight { const SkyMap* s; vec3 k{1, 1, 1}, sun, L, fit[5]; bool on = false, smooth = false; float lamps = 0;
    vec3 raw(vec3 d) const { if (d.z <= 0) return {}; if (smooth) return vmax(fit[0] + fit[1] * d.z + fit[2] * (d.z * d.z) + fit[3] * d.x + fit[4] * d.y, {0, 0, 0}); float u = std::atan2(d.y, d.x) / (2 * PI) + .5f, v = std::sqrt(std::asin(std::min(1.f, d.z)) / (PI * .5f)); return unrgb9e5(s->px[size_t(std::min(s->h - 1, int(v * s->h))) * s->w + std::min(s->w - 1, int(u * s->w))]); }
    vec3 operator()(vec3 d) const { return raw(d) * k; }
    // The film's overcast has its light tuned apart from the picture of its clouds (kGround in sky.cpp): then a plain sky is taken that sends down just that light.
    void plain(const SkyMap& m) {
        const float w9[9] = {1, 1, 1, 1, .5f, .5f, .5f, .5f, .5f}; SkyMap t[5]; for (int j = 0; j < 5; j++) { t[j].w = 256; t[j].h = 64; for (int y = 0; y < 64; y++) for (int x = 0; x < 256; x++) { const float v = (y + .5f) / 64, el = v * v * PI / 2, a = ((x + .5f) / 256 - .5f) * 2 * PI, z = std::sin(el), q[5] = {1, z, z * z, 1 + std::cos(el) * std::cos(a), 1 + std::cos(el) * std::sin(a)}; t[j].px.push_back(rgb9e5({q[j], q[j], q[j]})); } finishSky(t[j]); if (j > 2) for (int k = 0; k < 9; k++) t[j].sh[k] = t[j].sh[k] - t[0].sh[k]; }
        for (int c = 0; c < 3; c++) { double M[5][6]; for (int i = 0; i < 5; i++) { for (int j = 0; j < 5; j++) { M[i][j] = 0; for (int k = 0; k < 9; k++) M[i][j] += double(t[i].sh[k].x) * t[j].sh[k].x * w9[k]; } M[i][5] = 0; for (int k = 0; k < 9; k++) M[i][5] += double(t[i].sh[k].x) * (&m.sh[k].x)[c] * w9[k]; }
            for (int i = 0; i < 5; i++) for (int r = 0; r < 5; r++) if (r != i) { const double f = M[r][i] / M[i][i]; for (int j = 0; j < 6; j++) M[r][j] -= f * M[i][j]; } for (int i = 0; i < 5; i++) (&fit[i].x)[c] = float(M[i][5] / M[i][i]); } smooth = true;
        fprintf(stderr, "plain sky: %.2f %+.2f z %+.2f zz %+.2f x %+.2f y\n", fit[0].y, fit[1].y, fit[2].y, fit[3].y, fit[4].y);
    }
    void init(const SkyMap& m, const Preset& P) { s = &m; lamps = P.lamps; if (!P.moment && P.sun.x <= 0 && strcmp(P.id, "free")) plain(m); vec3 e; for (int i = 0; i < 40000; i++) { float z = std::sqrt((i + .5f) / 40000), a = i * 2.3999632f, q = std::sqrt(1 - z * z); e += raw({q * std::cos(a), q * std::sin(a), z}); } e = e * (1 / 40000.f); vec3 w = skyIrr(m, {0, 0, 1}); k = {w.x / e.x, w.y / e.y, w.z / e.z}; sun = sunDirOf(P); L = P.sun; on = P.sun.x > 0; }
};
static vec3 lightAt(const Ctx& C, const SkyLight& S, vec3 p, vec3 n, uint32_t& s, int bounces, float* part) {      // one path: irradiance / pi at p; part: how much of it came straight from the sun, straight from the sky
    const vec3 LM{.2126f, .7152f, .0722f}; bool leaf = false; vec3 E, T{1, 1, 1}; for (int b = 0; ; b++) {
        vec3 o = leaf ? p : p + n * .002f; if (S.on) { float nl = dot(n, S.sun); if ((nl > 0 || leaf) && !C.bvh.occluded(o, S.sun, 900) && !behindLeaves(o, S.sun, 60, s)) { if (leaf) nl = std::fabs(nl) * .5f; E += T * S.L * (nl / PI); if (!b) part[0] += dot(E, LM); } }
        if (S.lamps > 0 && gLamp.size()) { const int cx = int((p.x + 500) / 10), cy = int((p.y + 500) / 10); if (cx >= 0 && cy >= 0 && cx < 100 && cy < 100) for (int l : gLamp[size_t(cy) * 100 + cx]) { auto& lt = (*gLights)[size_t(l)]; const vec3 v = lt.p - p; const float d2 = dot(v, v), nl = dot(n, v), l1 = std::sqrt(d2); if (nl <= 0 || d2 > lt.radius * lt.radius || lt.from > S.lamps || C.bvh.occluded(o, v * (1 / l1), l1 - .25f)) continue; const float wd = 1 - d2 * d2 / std::pow(lt.radius, 4.f); const vec3 q = T * lt.color * (lt.lumens * S.lamps * wd * wd * nl / l1 / std::max(d2, .06f) / PI); E += q; if (!b) part[0] += dot(q, LM); } }
        vec3 d = cosDir(n, s); Bvh::Hit h, l; if (leaf && rnd1(s) < .5f) d = d * -1.f; const bool hit = C.bvh.trace(o, d, 900, h); if (!gLook.empty() && leafOn(o, d, hit ? h.t : 80.f, s, l)) { if (b == bounces) return E; T = T * gLook[l.id].second; p = o + d * l.t; n = dot(l.n, d) > 0 ? -l.n : l.n; leaf = true; continue; } leaf = false; if (!hit) { E += T * S(d); if (!b) part[1] += dot(S(d), LM); return E; } if (b == bounces) return E; T = T * C.alb[h.id]; p = o + d * h.t; n = dot(h.n, d) > 0 ? -h.n : h.n;
    }
}
void truthInit(World& w, const std::vector<vec2>& at) { gT = std::make_unique<Ctx>(); collect(w, *gT, 4000, at, {90, 90}); gLamp = lampCells(w); gLights = &w.lights;
    std::vector<vec3> v; std::vector<uint32_t> id; gCrown.clear(); for (size_t k = 0; k < w.protos.size(); k++) { const Proto& P = w.protos[k]; if (P.name.rfind("leaf_", 0) != 0) continue; const Mesh& m = P.lod[1]; for (auto& i : w.inst[k]) { if (std::none_of(at.begin(), at.end(), [&](vec2 q) { return std::fabs(i.p.x - q.x) < 90 && std::fabs(i.p.y - q.y) < 90; })) continue; const float c = std::cos(i.yaw), n = std::sin(i.yaw), sx = (1 + i.hw) * i.scale, sz = (1 + i.hh) * i.scale; for (uint32_t q : m.i) { const vec3 p = m.v[q].p; v.push_back(i.p + vec3{(p.x * c - p.y * n) * sx, (p.x * n + p.y * c) * sx, p.z * sz}); } id.insert(id.end(), m.i.size() / 3, uint32_t(gCrown.size())); gCrown.push_back({0, i.p, c, n, sx, sz, i.ex[0], i.seed, vec3{i.c[0] / 255.f, i.c[1] / 255.f, i.c[2] / 255.f}}); } }
    gLeaf.build(v, id); fprintf(stderr, "bake: %zu crowns of %zu triangles in leaf\n", gCrown.size(), id.size()); }
void truth(const Preset& P, const Camera& c, int W, int H, int spp, std::vector<float>& out, const SkyMap* now, float day) {
    gLook.clear(); bool any = false; for (auto& q : gCrown) { const Foliage f = foliageOn(q.kind, day, q.seed); const float a = std::max(f.leaf, f.bloom); any |= a > .03f; gLook.push_back({a * .21f, leafColour(q, f)}); } if (!any || gLeaf.nodes.empty()) gLook.clear();
    static SkyMap sky; static const Preset* have = nullptr; if (!now && have != &P) { loadSky(P.base ? P.base : P.id, sky); have = &P; } SkyLight S; S.init(now ? *now : sky, P); out.assign(size_t(W) * H * 9, 0); vec3 f = c.dir(), r = normalize(cross(f, vec3{0, 0, 1})), u = cross(r, f); float t = std::tan(c.fov * PI / 360), as = float(W) / H;
    parallelFor(H, [&](int y) { for (int x = 0; x < W; x++) { uint32_t s = 0x9E3779B9u ^ uint32_t(y * 73856093) ^ uint32_t(x * 19349663); s = s ? s : 1; for (int i = 0; i < 4; i++) rnd32(s); float a = ((x + .5f) / W * 2 - 1) * t * as, b = (1 - (y + .5f) / H * 2) * t; vec3 d = normalize(f + r * a + u * b); Bvh::Hit h; float* q = &out[(size_t(y) * W + x) * 9]; if (!gT->bvh.trace(c.p, d, 900, h)) continue;
        vec3 n = dot(h.n, d) > 0 ? -h.n : h.n, p = c.p + d * h.t, E; float part[2] = {0, 0}; for (int i = 0; i < spp; i++) E += lightAt(*gT, S, p, n, s, 4, part); E = E * (1.f / spp); vec3 al = gT->alb[h.id]; float v[9] = {E.x, E.y, E.z, al.x, al.y, al.z, h.t, part[0] / spp, part[1] / spp}; memcpy(q, v, sizeof v); } });
}
