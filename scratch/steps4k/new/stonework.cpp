// Cut stone laid block by block: flights of steps, landings and borders. Every block is a small mesh of its own, set a few millimetres higher, lower, forward or
// back than its neighbours, with a real gap at its ends, a rounded and unevenly worn nosing and a tread that feet have hollowed. The bonds were measured on the
// unrolled 4K film: Low's lower flights alternate 3.0 and 2.06 m, a short block over the middle of a long one; the upper flight breaks joint at the half.
// What the shader needs (stepStone in shaders/stone.glsl): u = 8 * number of the block + 1 + metres from its left end, v = metres from the nosing (tread above
// zero, riser below), ex0 = length / 5.1 m, ex1 = depth of the tread / 2.04 m, ex3 = how stained (high half), height of the riser (low half, 10 cm + 5 mm each; 15: a flat slab).
#include "world.h"
namespace {
struct Bond { float x, y; int kind; float A, B, shift, jit, gap, round, wear, off; int stain; };       // corner of the flight; two block lengths, shift of every second step, scatter, gap, radius of the arris (m), depth of wear, how far blocks have moved, stains 0..15
const Bond BOND[] = {
    {-50, -89, 1, 3.80f, 3.70f, .45f, .16f, .010f, .024f, .008f, .0045f, 5},            // College Walk up to Low Plaza: pink granite, very round arrises
    {-20.8f, -61.7f, 0, 3.0f, 2.06f, 2.53f, .03f, .008f, .015f, .006f, .0040f, 12}, {-20.8f, -54.35f, 0, 3.0f, 2.06f, 2.53f, .05f, .008f, .015f, .006f, .0045f, 13},
    {-15.8f, -43, 0, 2.30f, 2.30f, 1.15f, .22f, .010f, .014f, .006f, .0060f, 14},       // Low's upper flight
    {-23.2f, -123.4f, 2, 2.75f, 2.35f, .90f, .18f, .007f, .014f, .005f, .0035f, 7},     // down to South Lawn
    {-24.3f, 65, 3, 2.60f, 2.40f, 1.25f, .15f, .006f, .012f, .003f, .0025f, 5},          // Uris
    {-47.5f, -122.6f, 4, 2.40f, 2.30f, 1.2f, .15f, .006f, .012f, .003f, .0025f, 4}, {41.6f, -123.6f, 4, 2.70f, 2.70f, 1.35f, .10f, .006f, .012f, .003f, .0025f, 4},
    {0, 0, 5, 2.30f, 2.00f, 1.1f, .20f, .006f, .012f, .004f, .0030f, 8} };
struct Tone { float share; vec3 a; };
// albedo of the kinds of granite, most common first
const Tone TONE[6][5] = {
    {{1.f, {.400f, .355f, .300f}}, {.17f, {.415f, .350f, .262f}}, {.11f, {.410f, .340f, .298f}}, {.08f, {.318f, .322f, .335f}}, {.06f, {.465f, .435f, .390f}}},
    {{1.f, {.435f, .315f, .280f}}, {.24f, {.425f, .345f, .265f}}, {.20f, {.385f, .262f, .238f}}, {.05f, {.430f, .370f, .335f}}, {.03f, {.350f, .310f, .270f}}},
    {{1.f, {.480f, .395f, .305f}}, {.18f, {.480f, .375f, .312f}}, {.09f, {.425f, .410f, .395f}}, {.10f, {.445f, .350f, .285f}}, {.06f, {.510f, .455f, .380f}}},
    {{1.f, {.385f, .262f, .250f}}, {.20f, {.350f, .238f, .232f}}, {.18f, {.410f, .288f, .268f}}, {.06f, {.360f, .275f, .265f}}, {0, {}}},
    {{1.f, {.430f, .415f, .395f}}, {.18f, {.400f, .392f, .385f}}, {.15f, {.455f, .432f, .400f}}, {.05f, {.420f, .385f, .345f}}, {0, {}}},
    {{1.f, {.375f, .345f, .312f}}, {.16f, {.390f, .345f, .298f}}, {.12f, {.345f, .330f, .318f}}, {.08f, {.400f, .345f, .318f}}, {0, {}}} };
const float BASE = .50f;           // mean albedo of M_STEP and M_STEPPINK at full tint (world.cpp)
uint8_t enc(float lin) { float L = clampf(lin / BASE, 0, 1), c = std::sqrt(L); for (int i = 0; i < 6; i++) { float f = c * c * (c * .3f + .7f) - L, d = .9f * c * c + 1.4f * c; c -= f / std::max(d, .05f); } return uint8_t(clampf(c, 0, 1) * 255 + .5f); }      // the shader's tint curve, backwards
Tint toneOf(int kind, Rng& r, float even = 1) { const Tone* T = TONE[kind]; vec3 a = T[0].a; float q = r.f(); for (int i = 1; i < 5; i++) { if (q < T[i].share) { a = T[i].a; break; } q -= T[i].share; } float l = 1 + even * .085f * clampf(r.gauss(), -1.8f, 1.8f), w = even * .022f * clampf(r.gauss(), -2.f, 2.f); return {enc(a.x * l * (1 + w)), enc(a.y * l), enc(a.z * l * (1 - w * 1.4f))}; }
float wave(float x, uint32_t s) { auto h = [&](int i) { uint32_t q = uint32_t(i) * 374761393u + s * 668265263u; q = (q ^ (q >> 13)) * 1274126177u; return float((q ^ (q >> 16)) & 0xffff) / 65535.f; }; float f = std::floor(x), t = x - f; t = t * t * (3 - 2 * t); return mixf(h(int(f)), h(int(f) + 1), t) * 2 - 1; }
int blockNo = 0;

// One block. Local frame of the builder: x along the step from X0 to X1, y going up the flight, the nosing at y = Y, tread at z = Z; r = riser, run = depth of the tread that shows.
struct Laid { float dz, dy, tiltX, tiltY; };
void block(MeshBuilder& b, float X0, float X1, float Y, float Z, float r, float run, float foot, const Bond& B, Mat m, Rng& g, bool near, bool slab) {
    const float L = X1 - X0; if (L < .02f) return; const int id = blockNo++ % 250; const uint32_t sd = uint32_t(g.next());
    const Laid q{B.off * g.range(-1, 1), slab ? 0 : B.off * 1.1f * g.range(-1, 1), B.off * .8f * g.range(-1, 1), B.off * .5f * g.range(-1, 1)};
    const float R = B.round * g.range(.75f, 1.3f), chipL = g.f() < .22f ? g.range(.018f, .05f) : 0, chipR = g.f() < .22f ? g.range(.018f, .05f) : 0, e = std::min(R * 1.2f, L * .2f);
    // stations along the block: a skirt down into the gap, the rounded end, the length, the other end
    std::vector<float> xs; const int n = std::max(1, int(L / (near ? .42f : 1.4f) + .5f)); if (near) xs = {0, 0, e * .35f, e}; else xs = {0, 0, e}; for (int i = 1; i < n; i++) xs.push_back(L * i / n); if (near) { xs.push_back(L - e); xs.push_back(L - e * .35f); } else xs.push_back(L - e); xs.push_back(L); xs.push_back(L); const int N = int(xs.size());
    // section: v along it, from the foot of the riser over the nosing to the back of the tread
    struct P { float y, z, v; vec3 n; float w; }; std::vector<P> ps; const float back = run + (slab ? 0 : .025f);
    if (!slab) { ps.push_back({0, -r - foot, -r - foot, {0, -1, 0}, 0}); ps.push_back({0, -r * .45f, -r * .45f, {0, -1, 0}, .2f}); } else ps.push_back({0, -.03f, -.03f, {0, -1, 0}, 0});
    const float Rs = slab ? .006f : R; const int na = near && !slab ? 3 : 1; for (int k = 0; k <= na; k++) { float a = PI / 2 * k / na, c = std::cos(a), s = std::sin(a); ps.push_back({Rs * (1 - c), -Rs * (1 - s), Rs * (a - PI / 4) * 1.27f, {0, -c, s}, slab ? 0 : 1.f}); }
    if (near) { if (!slab) ps.push_back({run * .22f, 0, run * .22f, {0, 0, 1}, .75f}); ps.push_back({run * .58f, 0, run * .58f, {0, 0, 1}, .55f}); } if (slab) { ps.push_back({back - Rs, 0, back - Rs, {0, 0, 1}, 0}); ps.push_back({back, -Rs, back, {0, .7f, .7f}, 0}); ps.push_back({back, -.03f, back + .001f, {0, 1, 0}, 0}); } else ps.push_back({back, 0, back, {0, 0, 1}, .1f}); const int M = int(ps.size());
    const float dish = slab ? .0015f : B.wear * .6f * g.range(.5f, 1.3f), worn = slab ? 0 : B.wear * g.range(.6f, 1.4f);
    auto at = [&](int i, int j) { const float s = xs[size_t(i)], u = s / L - .5f; const P& p = ps[size_t(j)]; float w = wave((X0 + s) * 1.9f, sd) * .6f + wave((X0 + s) * 5.3f, sd + 7) * .4f, d = std::min(s, L - s), c = s < L / 2 ? chipL : chipR, E = d < e ? 1 - d / e : 0; E = E * E;
        float up = p.n.z, y = p.y + q.dy + q.tiltY * u, z = p.z + q.dz + q.tiltX * u;
        if (up > .3f && !slab) z -= p.w * (worn * (.55f + .45f * w) * (p.y < Rs * 1.5f ? 1.f : .35f) + (p.y > Rs * 1.5f ? dish : 0)); if (!slab && p.w == 1.f) y += worn * .5f * (.5f + .5f * w); if (!slab && up < .3f) y += .0035f * wave((X0 + s) * 3.1f + j * 5, sd + 31) * (p.w < .5f ? 1 : .3f);
        const float er = slab ? Rs : R * .55f, cc = p.w == 1.f ? c * E : 0; y += (1 - up) * (er * E) + cc * .7f * (up < .9f); z -= up * er * E + cc * .6f; if (i == 0 || i == N - 1) { y += (1 - up) * .02f; z -= up * .02f; }
        return vec3{X0 + s, Y + y, Z + z}; };
    const size_t v0 = b.v.size(); const uint8_t e0 = uint8_t(clampf(L / 5.1f * 255 + .5f, 1, 255)), e1 = uint8_t(clampf(run / 2.04f * 255 + .5f, 1, 255)), e3 = uint8_t(B.stain * 16 + (slab ? 15 : int(clampf((r - .10f) / .005f + .5f, 0, 14))));
    for (int i = 0; i < N; i++) for (int j = 0; j < M; j++) { vec3 p = at(i, j), n = ps[size_t(j)].n; int i0 = std::max(1, i - 1), i1 = std::min(N - 2, i + 1); if (i1 > i0) { vec3 t = at(i1, j) - at(i0, j); float l = length(t); if (l > 1e-5f) n = normalize(n - t * (dot(n, t) / (l * l))); } if (i <= 1) n = normalize(n + vec3{-.9f, 0, 0}); else if (i >= N - 2) n = normalize(n + vec3{.9f, 0, 0});
        uint32_t k = b.vert(p, n, 8.f * id + 1 + xs[size_t(i)], ps[size_t(j)].v, m); Vtx& x = b.v[k]; x.ex[0] = e0; x.ex[1] = e1; x.ex[3] = e3; }
    for (int i = 0; i + 1 < N; i++) for (int j = 0; j + 1 < M; j++) { uint32_t a = uint32_t(v0 + size_t(i * M + j)), c = a + uint32_t(M); b.i.insert(b.i.end(), {a, c, c + 1, a, c + 1, a + 1}); }
}
// ends of the blocks along a row from a to c; the pattern is anchored at the middle of the flight, as the film shows a short block near its axis
void row(float w, int k, const Bond& B, Rng& g, std::vector<float>& ends) {
    const float per = B.A + B.B; ends = {0}; float x = w / 2 - B.B / 2 + (k & 1 ? B.shift : 0); x -= per * std::ceil(x / per); int i = 0; std::vector<float> c; while (x < w + per) { c.push_back(x + B.jit * g.gauss() * .6f); x += i & 1 ? B.A : B.B; i++; }
    for (float q : c) { if (q < .45f || q > w - .45f || q - ends.back() < .5f) continue; ends.push_back(q); } ends.push_back(w); if (B.jit > .12f) for (size_t j = 1; j + 1 < ends.size(); j++) if (g.f() < .035f && ends[j + 1] - ends[j] > 2.f) ends.insert(ends.begin() + long(j) + 1, ends[j] + g.range(.8f, 1.2f));      // now and then a short piece let in
}
const Bond& bondOf(float x, float y) { for (auto& q : BOND) if (std::fabs(q.x - x) < .3f && std::fabs(q.y - y) < .3f) return q; return BOND[sizeof(BOND) / sizeof(BOND[0]) - 1]; }
}  // namespace

void stairFlight(MeshBuilder& b, float x0, float y0, float x1, float y1, char d, float a0, float a1, float b0, float b1, Mat m, float rise) {
    // local frame: ascent along +Y, width along X
    float w = d == 'N' || d == 'S' ? x1 - x0 : y1 - y0, L = d == 'N' || d == 'S' ? y1 - y0 : x1 - x0; float top = std::max(b0, b1), bot = std::min(a0, a1);
    if (d == 'N') b.frame({x0, y0, 0}, 0); else if (d == 'S') { b.frame({x1, y1, 0}, PI); std::swap(a0, a1); } else if (d == 'E') { b.frame({x0, y1, 0}, -PI / 2); std::swap(a0, a1); } else b.frame({x1, y0, 0}, PI / 2);
    // a very wide flight follows the fall of the pavement along its top or foot with the same number of steps from end to end (College Walk falls 85 cm along the steps up to Low Plaza, 36 along those to South Lawn)
    const float da = std::fabs(a1 - a0), db = std::fabs(b1 - b0); const bool fall = d == 'N' && w > 20 && std::max(da, db) < .012f * w && std::max(da, db) > .05f; const float mean = (b0 + b1 - a0 - a1) / 2;
    const int n = std::max(1, int((fall ? mean / .143f : (top - bot) / rise) + .5f)); const float r = (top - bot) / n, run = L / n; const size_t first = b.v.size(); const Tint t0 = b.tint;
    const bool stone = m == M_JURA || m == M_GRANITE || m == M_PINKGRANITE; const Mat ms = !stone ? m : m == M_PINKGRANITE ? M_STEPPINK : M_STEP;
    if (stone) {
        const Bond& B = bondOf(x0, y0); Rng g(uint64_t(std::fabs(x0 * 73 + y0 * 137) * 10) + 5); const bool near = std::fabs(y0) < 260 && std::fabs(x0) < 125; std::vector<float> e;
        for (int k = 0; k < n; k++) {
            const float z = k == n - 1 ? top : top - (n - 1 - k) * r, y = k * run; row(w, n - 1 - k, B, g, e); const float ye = k == n - 1 ? run - .025f : run;
            for (size_t j = 0; j + 1 < e.size(); j++) { const float h = B.gap * g.range(.35f, .9f) / 2; b.tint = toneOf(B.kind, g); Bond C = B; if (!j || j + 2 == e.size()) C.off *= .5f; block(b, e[j] + (j ? h : 0), e[j + 1] - (j + 2 < e.size() ? h : 0), y, z, r, ye, .03f, C, ms, g, near, false); }
            // the bed behind the joints, in the dark
            b.tint = {58, 54, 48}; size_t v = b.v.size(); b.quad({0, y + .016f, z - r - .03f}, {w, y + .016f, z - r - .03f}, {w, y + .016f, z - .016f}, {0, y + .016f, z - .016f}, ms); b.quad({0, y + .016f, z - .018f}, {w, y + .016f, z - .018f}, {w, y + ye, z - .018f}, {0, y + ye, z - .018f}, ms); for (; v < b.v.size(); v++) b.v[v].ex[2] = 90;
            b.tint = toneOf(B.kind, g, .3f); b.quad({0, L, bot - .3f}, {0, y, bot - .3f}, {0, y, z - .004f}, {0, L, z - .004f}, ms); b.quad({w, y, bot - .3f}, {w, L, bot - .3f}, {w, L, z - .004f}, {w, y, z - .004f}, ms);
        }
    } else for (int k = 0; k < n; k++) {
        const float z = k == n - 1 ? top : top - (n - 1 - k) * r, y = k * run, ye = k == n - 1 ? L : y + run + .02f, ch = .012f;
        b.quad({0, y, z - r - .03f}, {w, y, z - r - .03f}, {w, y, z - ch}, {0, y, z - ch}, ms); b.quad({0, y, z - ch}, {w, y, z - ch}, {w, y + ch, z}, {0, y + ch, z}, ms); b.quad({0, y + ch, z}, {w, y + ch, z}, {w, ye, z}, {0, ye, z}, ms);
        b.quad({0, L, bot - .3f}, {0, y, bot - .3f}, {0, y, z}, {0, L, z}, ms); b.quad({w, y, bot - .3f}, {w, L, bot - .3f}, {w, L, z}, {w, y, z}, ms);
    }
    if (fall) for (size_t i = first; i < b.v.size(); i++) { vec3& p = b.v[i].p; float u = clampf((p.x - x0) / w, 0, 1), t = clampf((p.z - bot) / (top - bot), 0, 1); p.z = p.z - top * t - bot * (1 - t) + mixf(b0, b1, u) * t + mixf(a0, a1, u) * (1 - t); }
    b.frame({0, 0, 0}); b.tint = t0;
}
// Flat slabs in rows along x: landings and borders. depths = depth of each row from the south; zAt gives the paving they lie in.
void slabRows(MeshBuilder& b, float x0, float y0, float x1, const std::vector<float>& depths, int kind, int stain, float A, float B2, const std::function<float(float, float)>& zAt) {
    const Tint t0 = b.tint; b.frame({0, 0, 0}); Bond B{0, 0, kind, A, B2, (A + B2) * .27f, .22f, .007f, .006f, 0, .0025f, stain}; Rng g(uint64_t(std::fabs(x0 * 31 + y0 * 57) * 10) + 9); std::vector<float> e; float y = y0; int k = 0;
    for (float dp : depths) { row(x1 - x0, k++, B, g, e); for (size_t j = 0; j + 1 < e.size(); j++) { b.tint = toneOf(kind, g); float a = x0 + e[j] + (j ? .0025f : 0), c = x0 + e[j + 1] - (j + 2 < e.size() ? .0025f : 0); size_t v = b.v.size(); block(b, a, c, y + .0025f, 0, .1f, dp - .005f, 0, B, M_STEP, g, true, true); for (; v < b.v.size(); v++) b.v[v].p.z += zAt(b.v[v].p.x, b.v[v].p.y); } y += dp; }
    b.tint = t0;
}
