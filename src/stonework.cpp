// Cut stone laid block by block: flights of steps, landings and borders. Every block is a small mesh of its own, set a few millimetres higher, lower, forward or
// back than its neighbours, with a real gap at its ends, a rounded and unevenly worn nosing and a tread that feet have hollowed. The bonds were measured on the
// unrolled 4K film: Low's lower flights alternate 3.0 and 2.06 m, a short block over the middle of a long one; the upper flight breaks joint at the half.
// What the shader needs (stepStone in shaders/stone.glsl): u = 8 * number of the block + 1 + metres from its left end, v = metres from the nosing (tread above
// zero, riser below), ex0 = length / 5.1 m, ex1 = depth of the tread / 2.04 m, ex3 = how stained and whether the joints are cemented (high half), height of the riser (low half, 10 cm + 5 mm each; 15: a flat slab).
#include "world.h"
Tint stoneTint(vec3 albedo); void paleStone(MeshBuilder& b, size_t v0, float top);
namespace {
struct Bond { float x, y; int kind; float A, B, shift, jit, gap, round, wear, off; int stain; float deep; float rise = 0; };       // corner of the flight; two block lengths, shift of every second step, scatter, gap, radius of the arris (m), depth of wear, how far blocks have moved, stains 0..15 (even), how much further back the blocks of the top step reach, height of a riser where it is not the usual one
const Bond BOND[] = {
    {-50, -87.9f, 1, 3.80f, 3.70f, .45f, .16f, .008f, .024f, .008f, .0045f, 5, 0, .1545f},            // College Walk up to Low Plaza: pink granite, very round arrises; nine risers (owner's film, 526 and 532)
    {-20.8f, -61.7f, 0, 3.0f, 2.06f, 2.53f, .03f, .005f, .006f, .004f, .0035f, 6, .255f}, {-20.8f, -54.35f, 0, 3.0f, 2.06f, 2.53f, .05f, .005f, .006f, .004f, .0040f, 7, .24f},
    {-15.8f, -43, 7, 2.30f, 2.30f, 1.15f, .22f, .010f, .013f, .006f, .0055f, 5, 0},       // Low's upper flight
    {-23.2f, -123.4f, 2, 2.75f, 2.35f, .90f, .18f, .008f, .028f, .011f, .0024f, 4, 0},     // down to South Lawn
    {-24.3f, 65, 3, 2.60f, 2.40f, 1.25f, .15f, .007f, .016f, .005f, .0028f, 14, 0},         // Uris
    {-47.5f, -122.6f, 4, 2.40f, 2.30f, 1.2f, .15f, .006f, .012f, .003f, .0025f, 4, 0}, {41.4f, -124.25f, 9, 2.70f, 2.70f, 1.35f, .10f, .006f, .012f, .003f, .0025f, 4, 0},
    {44.38f, -259.55f, 10, 2.55f, 2.20f, 1.25f, .34f, .016f, .012f, .008f, .0060f, 6, 0},      // up from John Jay's door: old brown blocks set in cement
    {-50.1f, -259.55f, 10, 2.55f, 2.20f, 1.25f, .34f, .016f, .012f, .008f, .0060f, 6, 0}, {77.95f, -149.75f, 11, 2.60f, 2.30f, 1.2f, .15f, .006f, .012f, .004f, .0030f, 5, .62f}, {-4.4f, -201.95f, 12, 2.40f, 2.10f, 1.1f, .20f, .005f, .010f, .003f, .0025f, 5, 0},      // Hamilton, with a broad head slab; Butler
    {53.95f, -228.1f, 13, 9.f, 9.f, 0, 0, .005f, .010f, .003f, .0025f, 5, 0, .122f},      // John Jay's forecourt: dark, a single stone to each step
    {-94.2f, -149.45f, 14, 2.30f, 2.00f, 1.1f, .20f, .006f, .012f, .004f, .0030f, 9, 0},      // Furnald: blue-grey and pinkish slabs, ochre along the joints
    {-51.1f, -73.7f, 15, 2.60f, 2.30f, 1.1f, .20f, .006f, .016f, .005f, .0035f, 5, 1.05f, .133f}, {41.0f, -73.8f, 15, 2.60f, 2.30f, 1.1f, .20f, .006f, .016f, .005f, .0035f, 5, 1.05f, .133f},      // from the plaza's lawns up to the terraces at Dodge and Kent: 22 risers
    {63.34f, -6.84f, 16, 4.5f, 3.8f, 2.1f, .20f, .010f, .012f, .004f, .0040f, 4, .05f, .115f},      // up to the chapel's porch
    {0, 0, 5, 2.30f, 2.00f, 1.1f, .20f, .006f, .012f, .004f, .0030f, 8, 0} };
struct Tone { float share; vec3 a; };
// albedo of the kinds of granite, most common first
const Tone TONE[17][5] = {
    {{1.f, {.415f, .408f, .408f}}, {.17f, {.415f, .400f, .388f}}, {.12f, {.400f, .390f, .394f}}, {.045f, {.345f, .355f, .374f}}, {.06f, {.450f, .444f, .438f}}},      // Low's lower flights: grey-white in the sun (sept 550 to 600, 1736 to 1794)
    {{1.f, {.222f, .154f, .136f}}, {.24f, {.227f, .164f, .136f}}, {.20f, {.205f, .138f, .122f}}, {.06f, {.226f, .170f, .158f}}, {.05f, {.186f, .150f, .146f}}},      // a paler buff since the photograph of 17 November 2026; warm buff-pink, one tone from end to end (sept 510, 532; as light as the grey blocks beside it in red, .7 in green, .57 in blue)
    {{1.f, {.253f, .227f, .228f}}, {.18f, {.257f, .214f, .217f}}, {.09f, {.231f, .234f, .249f}}, {.10f, {.217f, .148f, .129f}}, {.06f, {.276f, .263f, .266f}}},      // pale grey-pink (sept 20, 498; laid beside Low and the brick in 500)
    {{1.f, {.243f, .173f, .176f}}, {.20f, {.221f, .157f, .163f}}, {.18f, {.258f, .190f, .188f}}, {.06f, {.227f, .182f, .186f}}, {0, {}}},
    {{1.f, {.315f, .238f, .196f}}, {.18f, {.300f, .234f, .200f}}, {.15f, {.335f, .250f, .200f}}, {.05f, {.300f, .222f, .176f}}, {0, {}}},
    {{1.f, {.375f, .345f, .312f}}, {.16f, {.390f, .345f, .298f}}, {.12f, {.345f, .330f, .318f}}, {.08f, {.400f, .345f, .318f}}, {0, {}}},
    {{1.f, {.490f, .420f, .335f}}, {.25f, {.460f, .400f, .330f}}, {.15f, {.495f, .405f, .325f}}, {0, {}}, {0, {}}},
    {{1.f, {.290f, .286f, .282f}}, {.16f, {.298f, .286f, .272f}}, {.10f, {.280f, .274f, .276f}}, {.04f, {.262f, .270f, .286f}}, {.03f, {.316f, .312f, .306f}}},      // as light against the lower flight as in tour 232: .92 .94 1.06
    {{1.f, {.280f, .229f, .211f}}, {.25f, {.264f, .224f, .218f}}, {.18f, {.318f, .311f, .305f}}, {.12f, {.295f, .238f, .205f}}, {0, {}}},
    {{1.f, {.285f, .296f, .296f}}, {.18f, {.272f, .286f, .289f}}, {.15f, {.297f, .303f, .293f}}, {.05f, {.266f, .270f, .260f}}, {0, {}}},
    {{1.f, {.262f, .186f, .160f}}, {.22f, {.244f, .178f, .160f}}, {.18f, {.282f, .196f, .158f}}, {.06f, {.222f, .166f, .152f}}, {0, {}}},
    {{1.f, {.232f, .206f, .176f}}, {.20f, {.222f, .202f, .182f}}, {.15f, {.243f, .211f, .172f}}, {0, {}}, {0, {}}},
    {{1.f, {.335f, .280f, .252f}}, {.20f, {.322f, .276f, .256f}}, {.15f, {.345f, .278f, .245f}}, {0, {}}, {0, {}}},
    {{1.f, {.182f, .170f, .170f}}, {.30f, {.168f, .160f, .164f}}, {.20f, {.196f, .180f, .174f}}, {0, {}}, {0, {}}},
    {{1.f, {.312f, .264f, .232f}}, {.30f, {.290f, .262f, .248f}}, {.18f, {.335f, .270f, .220f}}, {.08f, {.270f, .246f, .238f}}, {0, {}}},
    {{1.f, {.238f, .184f, .170f}}, {.24f, {.250f, .196f, .166f}}, {.20f, {.222f, .166f, .154f}}, {.06f, {.246f, .204f, .190f}}, {0, {}}},
    {{1.f, {.435f, .355f, .262f}}, {.25f, {.418f, .347f, .266f}}, {.20f, {.435f, .338f, .242f}}, {0, {}}, {0, {}}} };      // the chapel: cream with a brown front (sept 1102)
const float BASE = .50f;           // mean albedo of M_STEP and M_STEPPINK at full tint (world.cpp)
uint8_t enc(float lin) { float L = clampf(lin / BASE, 0, 1), c = std::sqrt(L); for (int i = 0; i < 6; i++) { float f = c * c * (c * .3f + .7f) - L, d = .9f * c * c + 1.4f * c; c -= f / std::max(d, .05f); } return uint8_t(clampf(c, 0, 1) * 255 + .5f); }      // the shader's tint curve, backwards
vec3 gTone{1, 1, 1};              // the tint of the flight in the layout, on the general kind
Tint toneOf(int kind, Rng& r, float even = 1) { const Tone* T = TONE[kind]; vec3 a = T[0].a; float q = r.f(); for (int i = 1; i < 5; i++) { if (q < T[i].share) { a = T[i].a; break; } q -= T[i].share; }
    // the blocks of a flight are one stone: next to the film (232 and 240 s) the full spread of the measured kinds read as separately coloured steps, so it is drawn in towards their mean, hue more than lightness
    { vec3 A = T[0].a; for (int i = 1; i < 5; i++) A = A + (T[i].a - T[0].a) * T[i].share; const float la = dot(A, vec3{.3f, .6f, .1f}), l0 = dot(a, vec3{.3f, .6f, .1f}) / la; const float own = kind == 2 ? .75f : .28f; a = (A * (1 - own) + a * (own / l0)) * (1 + .55f * (l0 - 1)); }
    float l = 1 + even * .032f * clampf(r.gauss(), -1.8f, 1.8f), w = even * .006f * clampf(r.gauss(), -2.f, 2.f); if (kind == 5) a = a * gTone; if (kind != 1) a = a * vec3{.81f, .835f, .865f};      /* Low Library's steps against its limestone in 76 frames of five films */ return {enc(a.x * l * (1 + w)), enc(a.y * l), enc(a.z * l * (1 - w * 1.4f))}; }
float wave(float x, uint32_t s) { auto h = [&](int i) { uint32_t q = uint32_t(i) * 374761393u + s * 668265263u; q = (q ^ (q >> 13)) * 1274126177u; return float((q ^ (q >> 16)) & 0xffff) / 65535.f; }; float f = std::floor(x), t = x - f; t = t * t * (3 - 2 * t); return mixf(h(int(f)), h(int(f) + 1), t) * 2 - 1; }
int blockNo = 0;
// How feet have hollowed a flight, across its whole width: nobody treads close to the cheeks, on a narrow one all go up the middle, on a broad one along its axis and in lanes three metres apart, fewer and fewer towards the sides.
// from: where the block that is laid begins, metres from the left end; whole: width of the flight; deep: how far the nosing is worn down where most people walk (m)
struct Lane { float from = 0, whole = 0, deep = 0; } gLane;
float trodden(float s) {
    const float W = gLane.whole, x = gLane.from + s, e = std::min(x, W - x); if (W < .9f || gLane.deep <= 0) return 0; float a = clampf((e - .10f) / std::min(.6f, W * .3f), 0, 1), f = 0; a = a * a * (3 - 2 * a);
    if (W < 4.5f) { const float t = (x - W / 2) / (W * .30f); f = std::exp(-t * t); } else { const int n = int(W / 6.2f); for (int k = -n; k <= n; k++) { const float c = W / 2 + 3.1f * k + (k ? .8f * (hashf(k + 40, 7) - .5f) : 0), t = (x - c) / (k ? .62f : .95f); f = std::max(f, std::exp(-t * t) * (k ? std::max(.40f, .92f - .09f * std::abs(k)) : 1.f)); } f = .28f + .72f * f; }
    return gLane.deep * a * f;
}
// by kind of flight (TONE): the old granite of Low, John Jay, Hamilton, Furnald and the chapel deepest, the steps of the sixties and the ramps of the south hardly
const float DEEP[17] = {.010f, .008f, .009f, .004f, .006f, .007f, 0, .012f, .007f, .006f, .013f, .011f, .008f, .008f, .009f, .009f, .009f};

// One block (head: nothing rises behind its tread, so no dirt gathers there). Local frame of the builder: x along the step from X0 to X1, y going up the flight, the nosing at y = Y, tread at z = Z; r = riser, run = depth of the tread that shows.
struct Laid { float dz, dy, tiltX, tiltY; };
struct End { std::vector<vec3> p, n; }; End endL, endR;      // both ends of the block laid last: its section with the normals, from the foot of the riser over the nosing to the back of the tread
void block(MeshBuilder& b, float X0, float X1, float Y, float Z, float r, float run, float foot, const Bond& B, Mat m, Rng& g, bool near, bool slab, bool head = false) {
    const float L = X1 - X0; if (L < .02f) return; const int id = blockNo++ % 250; const uint32_t sd = uint32_t(g.next());
    const Laid q{B.off * g.range(-1, 1), slab ? 0 : B.off * 1.1f * g.range(-1, 1), B.off * .8f * g.range(-1, 1), B.off * .5f * g.range(-1, 1)};
    const float R = B.round * g.range(.75f, 1.3f), chipL = g.f() < .22f ? g.range(.018f, .05f) : 0, chipR = g.f() < .22f ? g.range(.018f, .05f) : 0, e = std::min(R * .85f, L * .2f);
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
        if (!slab && p.w > 0) { const float h = trodden(s); z -= p.w * h; if (p.w == 1.f) y += h * .65f; }      /* the hollow that feet have left, and the nosing rounded back with it */
        const float er = slab ? Rs : R * .42f, cc = p.w == 1.f ? c * E : 0; y += (1 - up) * (er * E) + cc * .7f * (up < .9f); z -= up * er * E + cc * .6f; if (i == 0 || i == N - 1) { y += (1 - up) * .02f; z -= up * .02f; }
        return vec3{X0 + s, Y + y, Z + z}; };
    endL = endR = {}; for (int j = 0; j < M; j++) { endL.p.push_back(at(1, j)); endR.p.push_back(at(N - 2, j)); endL.n.push_back(ps[size_t(j)].n); endR.n.push_back(ps[size_t(j)].n); }
    const size_t v0 = b.v.size(); const uint8_t e0 = uint8_t(clampf(L / 5.1f * 255 + .5f, 1, 255)), e1 = uint8_t(clampf((run + (head ? .16f : 0)) / 2.04f * 255 + .5f, 1, 255)), e3 = uint8_t((B.stain / 2 * 2 + (B.kind == 10)) * 16 + (slab ? 15 : int(clampf((r - .10f) / .005f + .5f, 0, 14))));
    for (int i = 0; i < N; i++) for (int j = 0; j < M; j++) { vec3 p = at(i, j), n = ps[size_t(j)].n; int i0 = std::max(1, i - 1), i1 = std::min(N - 2, i + 1); if (i1 > i0) { vec3 t = at(i1, j) - at(i0, j); float l = length(t); if (l > 1e-5f) n = normalize(n - t * (dot(n, t) / (l * l))); } if (i <= 1) n = normalize(n + vec3{-.9f, 0, 0}); else if (i >= N - 2) n = normalize(n + vec3{.9f, 0, 0});
        uint32_t k = b.vert(p, n, 8.f * id + 1 + xs[size_t(i)], ps[size_t(j)].v, m); Vtx& x = b.v[k]; x.ex[0] = e0; x.ex[1] = e1; x.ex[3] = e3; }
    for (int i = 0; i + 1 < N; i++) for (int j = 0; j + 1 < M; j++) { uint32_t a = uint32_t(v0 + size_t(i * M + j)), c = a + uint32_t(M); b.i.insert(b.i.end(), {a, c, c + 1, a, c + 1, a + 1}); }
}
// ends of the blocks along a row from a to c; the pattern is anchored at the middle of the flight, as the film shows a short block near its axis
void row(float w, int k, const Bond& B, Rng& g, std::vector<float>& ends) {
    const float per = B.A + B.B; ends = {0}; float x = w / 2 - B.B / 2 + (k & 1 ? B.shift : 0); x -= per * std::ceil(x / per); int i = 0; std::vector<float> c; while (x < w + per) { c.push_back(x + B.jit * g.gauss() * .6f); x += i & 1 ? B.A : B.B; i++; }
    for (float q : c) { if (q < .45f || q > w - .45f || q - ends.back() < .5f) continue; ends.push_back(q); } ends.push_back(w); if (B.jit > .12f) for (size_t j = 1; j + 1 < ends.size(); j++) if (g.f() < .035f && ends[j + 1] - ends[j] > 2.f) ends.insert(ends.begin() + long(j) + 1, ends[j] + g.range(.8f, 1.2f));      // now and then a short piece let in
}
// Of the steps up to Low Plaza each has a block of white-grey granite under the middle rail, the last but one also a longer course east of it, and a single one is let in here and there (owner's film, 526 and 532). s: distance from that rail
void greyJoints(std::vector<float>& e, float xm, int k, int n, Rng& g) { float a = xm - 2.0f + g.range(-.3f, .3f), c = xm + 1.6f + g.range(-.25f, .25f); if (k == n - 2) c = xm + 4.0f; std::vector<float> o; for (float q : e) if (q <= .001f || (q < a - .7f) || q > c + .7f) o.push_back(q); o.push_back(a); o.push_back(c); if (c - a > 4) o.push_back(a + 3.0f); std::sort(o.begin(), o.end()); e = o; }
bool isGrey(float s, int k, int n, Rng& g) { return (s > -1.8f && s < (k == n - 2 ? 3.9f : 1.4f)) || g.f() < .03f; }
Tint greyTone(Rng& g) { const float l = 1 + .035f * clampf(g.gauss(), -1.8f, 1.8f); return {enc(.238f * l), enc(.236f * l), enc(.250f * l)}; }      // cool beside the warm granite: red a twentieth above green, blue nearly level with it once the sheet and the sun have had their say (sept 532); a touch less blue than that asks for, or the blocks turn blue under a grey sky
const Bond& bondOf(float x, float y) { for (auto& q : BOND) if (std::fabs(q.x - x) < .3f && std::fabs(q.y - y) < .3f) return q; return BOND[sizeof(BOND) / sizeof(BOND[0]) - 1]; }
}  // namespace
float stepHollow(float at, float whole, float deep) { const Lane was = gLane; gLane = {0, whole, deep}; const float h = trodden(at); gLane = was; return h; }
void stepLane(float from, float whole, float deep) { gLane = {from, whole, deep}; }      // for the next laidBlock(): where on its flight it lies

void stairFlight(MeshBuilder& b, float x0, float y0, float x1, float y1, char d, float a0, float a1, float b0, float b1, Mat m, float rise, const World* gw) {
    // local frame: ascent along +Y, width along X
    float w = d == 'N' || d == 'S' ? x1 - x0 : y1 - y0, L = d == 'N' || d == 'S' ? y1 - y0 : x1 - x0; float top = std::max(b0, b1), bot = std::min(a0, a1);
    if (d == 'N') b.frame({x0, y0, 0}, 0); else if (d == 'S') { b.frame({x1, y1, 0}, PI); std::swap(a0, a1); } else if (d == 'E') { b.frame({x0, y1, 0}, -PI / 2); std::swap(a0, a1); } else b.frame({x1, y0, 0}, PI / 2);
    // a very wide flight follows the fall of the pavement along its top or foot with the same number of steps from end to end (College Walk falls 85 cm along the steps up to Low Plaza, 36 along those to South Lawn)
    const float da = std::fabs(a1 - a0), db = std::fabs(b1 - b0); const bool fall = d == 'N' && w > 20 && std::max(da, db) < .012f * w && std::max(da, db) > .05f; const float mean = (b0 + b1 - a0 - a1) / 2;
    const Bond& B = bondOf(x0, y0); if (B.rise) rise = B.rise; const bool open = B.kind == 15; const int n = std::max(1, int((fall ? mean / (B.rise ? B.rise : .143f) : (top - bot) / rise) + .5f)); const float r = (top - bot) / n, run = L / n; const size_t first = b.v.size(); const Tint t0 = b.tint;
    const bool stone = m == M_JURA || m == M_GRANITE || m == M_PINKGRANITE; const Mat ms = !stone ? m : m == M_PINKGRANITE || B.kind == 1 ? M_STEPPINK : M_STEP;
    { auto f = [](uint8_t c) { float x = c / 255.f; return x * x * (x * .3f + .7f); }; gTone = {1.12f * f(t0.r), 1.08f * f(t0.g), 1.03f * f(t0.b)}; }
    if (stone) {
        Rng g(uint64_t(std::fabs(x0 * 73 + y0 * 137) * 10) + 5); const bool near = std::fabs(y0) < 260 && std::fabs(x0) < 125; std::vector<float> e;
        gLane = {0, w, DEEP[B.kind]};
        for (int k = 0; k < n; k++) {
            const float z = k == n - 1 ? top : top - (n - 1 - k) * r, y = k * run; row(w, n - 1 - k, B, g, e); std::vector<std::pair<End, End>> ends; const bool grey = B.kind == 1 && w > 60; if (grey) greyJoints(e, -.45f - x0, k, n, g); const float ye = k == n - 1 ? run - .025f + B.deep : run;
            for (size_t j = 0; j + 1 < e.size(); j++) { const float h = B.gap * g.range(.3f, .75f) / 2; b.tint = toneOf(B.kind, g); const bool pale = grey && isGrey((e[j] + e[j + 1]) / 2 - (-.45f - x0), k, n, g); if (pale) b.tint = greyTone(g); if (B.kind == 7 && w > 20) { const float dx = std::fabs((e[j] + e[j + 1]) / 2 - w / 2 + .8f); if (hashf(k * 37 + 5, int(j) * 11 + 3) < (dx < 5.5f ? .20f : .05f)) { const float q = .84f + .09f * hashf(k * 13 + 1, int(j) * 7); b.tint = {uint8_t(b.tint.r * q * .985f), uint8_t(b.tint.g * q), uint8_t(b.tint.b * q * 1.01f)}; } }      /* darker blocks let in beside the rails: grey, not brown (September film, 1780) */ Bond C = B; if (!j || j + 2 == e.size()) C.off *= .5f; block(b, e[j] + (j ? h : 0), e[j + 1] - (j + 2 < e.size() ? h : 0), y, z, r, ye, k ? .03f : .20f, C, pale ? M_STEP : ms, g, near, false, k == n - 1 && B.kind); ends.push_back({endL, endR}); }
            // the bed behind the joints, in the dark. It follows the section of the two blocks it lies between: a flat one came through where a nosing is worn by three or four centimetres and drew a dark line along it
            const bool mortar = B.kind == 10 || B.kind == 0 || B.kind == 2; const float in = mortar ? .007f : .016f; b.tint = mortar ? Tint{158, 158, 162} : B.kind == 1 || B.kind == 2 || open ? Tint{120, 108, 92} : Tint{66, 60, 52}; size_t v = b.v.size();
            for (size_t q = 0; q + 1 < ends.size(); q++) { const End &l = ends[q].second, &a = ends[q + 1].first; if (l.p.empty() || l.p.size() != a.p.size()) continue; auto pt = [&](const End& e, size_t j, float dx) { return e.p[j] - e.n[j] * in + vec3{dx, 0, 0}; }; for (size_t j = 0; j + 1 < l.p.size(); j++) b.quad(pt(l, j, -.012f), pt(a, j, .012f), pt(a, j + 1, .012f), pt(l, j + 1, -.012f), ms); }
            if (k == n - 1) { const float zb = z - std::max(in, .014f) - .002f; b.quad({0, y + ye - .03f, zb}, {w, y + ye - .03f, zb}, {w, y + ye + .15f, zb}, {0, y + ye + .15f, zb}, ms); }      // reaches under the landing, so that no light shows between
            for (; v < b.v.size(); v++) b.v[v].ex[2] = mortar || B.kind == 1 || B.kind == 2 || open ? 200 : 110;
            b.tint = toneOf(B.kind, g, .3f); const float zl = open ? z - r : k ? z - r - .008f : bot - .3f /* one course over the other, not one behind the other in one plane */, yl = open ? y + ye : L;
            for (int side = 0; side < 2 && !ends.empty(); side++) { const std::vector<vec3>& P = side ? ends.back().second.p : ends[0].first.p; const float x = side ? w : 0; for (size_t j = 0; j < P.size(); j++) { const bool last = j + 1 == P.size(); const vec3 a{x, P[j].y + .004f, P[j].z - .005f}, c = last ? vec3{x, yl, a.z} : vec3{x, P[j + 1].y + .004f, P[j + 1].z - .005f}; if (c.y - a.y < 1e-4f || a.z < zl) continue; if (side) b.quad({x, a.y, zl}, {x, c.y, zl}, c, a, ms); else b.quad({x, c.y, zl}, {x, a.y, zl}, a, c, ms); }
                if (!open && k < n - 1 && yl > y + run + .03f) { const float y0 = y + run + .012f, za = z - .02f, zb = z + .012f; if (side) b.quad({x, y0, za}, {x, yl, za}, {x, yl, zb}, {x, y0, zb}, ms); else b.quad({x, yl, za}, {x, y0, za}, {x, y0, zb}, {x, yl, zb}, ms); } /* the course under the next step: a line of daylight showed between the two at a free end */ }
            if (open) for (int e = 0; e < 2; e++) {      // the ends of the steps show, a little proud of the wall that carries them (seconds 86, 90 and 202)
                const float x = e ? w : 0, q = e ? w - .05f : .05f, ya = y + .02f, yb = y + run + .02f, zb = bot - .3f; b.quad({std::min(x, q), y, z - r}, {std::max(x, q), y, z - r}, {std::max(x, q), y + ye, z - r}, {std::min(x, q), y + ye, z - r}, ms);
                b.tint = stoneTint({.245f, .203f, .184f}); const size_t v0 = b.v.size(); b.quad({q, e ? ya : yb, zb}, {q, e ? yb : ya, zb}, {q, e ? yb : ya, z - r}, {q, e ? ya : yb, z - r}, M_GRANITE_PALE); for (size_t v = v0; v < b.v.size(); v++) { b.v[v].ex[3] = 98; b.v[v].ex[1] = uint8_t((47.58f / .98f - std::floor(47.58f / .98f)) * 255); b.v[v].ex[0] = uint8_t(clampf((z - b.v[v].p.z) * (127 / 8.f), 0, 127)); } b.tint = toneOf(B.kind, g, .3f); } 
        }
        gLane = {};
    } else for (int k = 0; k < n; k++) {
        const float z = k == n - 1 ? top : top - (n - 1 - k) * r, y = k * run, ye = k == n - 1 ? L : y + run + .02f, ch = .012f;
        b.quad({0, y, z - r - .03f}, {w, y, z - r - .03f}, {w, y, z - ch}, {0, y, z - ch}, ms); b.quad({0, y, z - ch}, {w, y, z - ch}, {w, y + ch, z}, {0, y + ch, z}, ms); b.quad({0, y + ch, z}, {w, y + ch, z}, {w, ye, z}, {0, ye, z}, ms);
        const float zl = k ? z - r : bot - .3f; b.quad({0, L, zl}, {0, y, zl}, {0, y, z}, {0, L, z}, ms); b.quad({w, y, zl}, {w, L, zl}, {w, L, z}, {w, y, z}, ms);
        // the last tread has a back, and a tongue that lies just under the paving behind it: where the paving ends short of the flight or below it one looked into the hollow steps (flag 60)
        if (k == n - 1) { float e[2] = {z, z}; if (gw) for (int s = 0; s < 2; s++) for (float o : {.02f, .06f, .12f}) { const float u = s ? w - .05f : .05f; const vec2 p = d == 'N' ? vec2{x0 + u, y1 + o} : d == 'S' ? vec2{x1 - u, y0 - o} : d == 'E' ? vec2{x1 + o, y1 - u} : vec2{x0 - o, y0 + u}; const float g = gw->groundZ(p.x, p.y); if (g > z - .25f) e[s] = std::min(e[s], g); }
            const float za = e[0] - .014f, zc = e[1] - .014f; b.quad({w, L, zc}, {0, L, za}, {0, L, z}, {w, L, z}, ms); b.quad({0, L - .01f, za}, {w, L - .01f, zc}, {w, L + .12f, zc}, {0, L + .12f, za}, ms); }
    }
    // the walked middle of a flight is darker and yellow-brown. Measured on Low's upper flight against its sides: 2.4 m between the rails (.95 .88 .65 in tour 232, .60 .50 .38 in the sun of feb21:300; laid between the two),
    // fading to the west; on the long steps below it comes in rusty patches some four metres to either side of the axis, where people pass Alma Mater. The edge of the band wanders from step to step
    if (stone && w > 3 && !(B.kind == 1 && w > 60) /* the steps of College Walk have no such band (sept 528, 532) */) { const bool up = B.kind == 7 && w > 20, low = B.kind == 0 && w > 20, ns = d == 'N' || d == 'S'; const float half = up ? 1.25f : low ? .9f : clampf(w * .15f, .7f, 1.9f), k = up || low ? 1.f : .45f, mid = (ns ? (x0 + x1) / 2 : (y0 + y1) / 2) + (up ? .4f : 0.f); const float f[2][3] = {{.07f, .09f, .13f}, {.12f, .19f, .27f}};      // the upper flight has been cleaned since: hardly a trace in the owner's film of September (1780)
        for (size_t i = first; i < b.v.size(); i++) { auto& v = b.v[i]; const float s = (ns ? v.p.x : v.p.y) - mid, row = std::floor(v.p.z / .07f), e = half * (1 + .20f * wave(row * .37f, 91)); float t = clampf((e * 1.75f - std::fabs(low ? std::fabs(s) - 4.4f : s)) / (e * .95f), 0, 1); t = t * t * (3 - 2 * t) * k;
            if (low) t *= clampf((wave(s * .9f + row * .31f, 17) + .15f) * 1.5f, 0, 1); else t *= .85f + .15f * wave(s * 1.7f + row * 3.1f, 17); if (up) t = std::max(t, .28f * clampf((s + 4.8f) / 2.6f, 0, 1) * clampf(1.8f - s, 0, 1)); for (int q = 0; q < 3; q++) v.c[q] = uint8_t(v.c[q] * std::pow(1 - f[low][q] * t, .47f) + .5f); } }
    if (fall) for (size_t i = first; i < b.v.size(); i++) { vec3& p = b.v[i].p; float u = clampf((p.x - x0) / w, 0, 1), t = clampf((p.z - bot) / (top - bot), 0, 1); p.z = p.z - top * t - bot * (1 - t) + mixf(b0, b1, u) * t + mixf(a0, a1, u) * (1 - t); }
    if ((B.kind == 2 || B.kind == 11 || open) && gw) for (size_t i = first; i < b.v.size(); i++) if (vec3& p = b.v[i].p; (d == 'N' ? p.y - y1 : d == 'E' ? p.x - x1 : d == 'W' ? x0 - p.x : -1) > -.10f && (!open || p.z > top - .02f)) p.z = std::max(p.z, (d == 'N' ? gw->groundZ(p.x, std::max(p.y, y1) + .40f) : gw->groundZ(d == 'E' ? std::max(p.x, x1) + .40f : std::min(p.x, x0) - .40f, clampf(p.y, y0 + 1.4f, y1 - 1.4f))) + (b.v[i].ex[2] == 110 || b.v[i].ex[2] == 200 ? -.014f : .010f));      // the head of the flight lies a little proud of the brick
    if (stone && gw && !fall && B.kind != 2 && B.kind != 11 && !open) for (size_t i = first; i < b.v.size(); i++) { vec3& p = b.v[i].p; const float in = d == 'N' ? y1 - p.y : d == 'S' ? p.y - y0 : d == 'E' ? x1 - p.x : p.x - x0; if (in > run - .01f || p.z < top - .06f) continue; const float g = gw->groundZ(d == 'E' ? x1 + .40f : d == 'W' ? x0 - .40f : p.x, d == 'N' ? y1 + .40f : d == 'S' ? y0 - .40f : p.y) + .005f - top; const bool face = p.z > top - .014f && b.v[i].ex[2] != 110 && b.v[i].ex[2] != 200; if (std::fabs(g) < .06f) { p.z += g; if (face && B.deep > .1f) p.z = std::max(p.z, top + g - .002f); } }      // its last stone lies level with the paving behind it, from end to end
    b.frame({0, 0, 0}); b.tint = t0;
}
void stairFlight(MeshBuilder& b, float x0, float y0, float x1, float y1, char d, float a0, float a1, float b0, float b1, Mat m, float rise) { stairFlight(b, x0, y0, x1, y1, d, a0, a1, b0, b1, m, rise, nullptr); }
// Flat slabs in rows along x: landings and borders. depths = depth of each row from the south; zAt gives the paving they lie in.
static void slabRows(MeshBuilder& b, float x0, float y0, float x1, const std::vector<float>& depths, int kind, int stain, float A, float B2, const std::function<float(float, float)>& zAt, float rail = 1e9f, const std::vector<float>& cuts = {}, vec3 tone = {}) {      // rail: grey blocks lie to either side of this x
    const Tint t0 = b.tint; b.frame({0, 0, 0}); Bond B{0, 0, kind, A, B2, (A + B2) * .27f, .22f, .007f, .006f, 0, .0025f, stain, 0}; Rng g(uint64_t(std::fabs(x0 * 31 + y0 * 57) * 10) + 9); std::vector<float> e; float y = y0; int k = 0;
    for (float dp : depths) { row(x1 - x0, k++, B, g, e); if (!cuts.empty()) { e = {0}; for (float q : cuts) if (q - x0 > .4f && q < x1 - .4f) e.push_back(q - x0); e.push_back(x1 - x0); B.kind = 10; } for (size_t j = 0; j + 1 < e.size(); j++) { if (!cuts.empty()) B.stain = e[j + 1] - e[j] > 1.2f ? stain : 2;  const bool pale = std::fabs(x0 + (e[j] + e[j + 1]) / 2 - rail) < 1.9f; b.tint = pale ? greyTone(g) : toneOf(kind, g); if (tone.x > 0) b.tint = stoneTint(tone * g.range(.95f, 1.05f)); if (rail < 1e8f) { b.tint = pale ? Tint{uint8_t(b.tint.r * .93f), uint8_t(b.tint.g * .945f), uint8_t(b.tint.b * .95f)} : Tint{uint8_t(b.tint.r * .905f), uint8_t(b.tint.g * .925f), uint8_t(std::min(255.f, b.tint.b * 1.035f))}; } float a = x0 + e[j] + (j ? .0025f : 0), c = x0 + e[j + 1] - (j + 2 < e.size() ? .0025f : 0); size_t v = b.v.size(); block(b, a, c, y + .0025f, 0, .1f, dp - .005f, 0, B, kind == 1 && !pale ? M_STEPPINK : M_STEP, g, true, true); for (; v < b.v.size(); v++) b.v[v].p.z += zAt(b.v[v].p.x, b.v[v].p.y); } y += dp; }
    b.tint = t0;
}
// one free-standing block of a step in the builder's present frame: x along it, y up the flight from the nosing at 0, tread at z (mas::stepRow)
void laidBlock(MeshBuilder& b, float L, float run, float z, float rise, vec3 alb, int seed, Mat m, bool first, bool last, bool faces) {
    Bond B{0, 0, 5, 0, 0, 0, 0, .009f, .007f, .004f, .0015f, 5, 0}; Rng g(uint64_t(seed) * 7919 + 3); b.tint = stoneTint(alb); const size_t v0 = b.v.size(); block(b, 0, L, 0, z, rise, run, 0, B, m, g, true, false, true); gLane = {}; b.tint = {};
    // a free end shows stone, no joint: the grain runs on over the arris and down the skirt, 3 cm of stone are counted beyond it
    const size_t n = b.v.size(); size_t M = 0; auto along = [&](size_t v) { const float u = b.v[v].u; return u - 8 * std::floor(u / 8) - 1; }; while (v0 + M < n && along(v0 + M) < 1e-4f) M++; M /= 2; const float A = first ? .03f : 0, len = L + A + (last ? .03f : 0);
    for (size_t v = v0; v < n; v++) { Vtx& q = b.v[v]; q.u += A + (first && v < v0 + M ? -.02f : last && v >= n - M ? .02f : 0); q.ex[0] = uint8_t(clampf(len / 5.1f * 255 + .5f, 1, 255)); }
    // the whole upright face of a free end, where nothing stands behind the skirt: the section filled down to the foot, laid like a riser; its normals differ by a hair, or weather.cpp takes the plain face under a lip for the foot of a ledge
    for (int e = 0; faces && e < 2; e++) if (e ? last : first) { const End& E = e ? endR : endL; const float d = e ? 1.f : -1.f, id = 8 * std::floor(b.v[v0].u / 8); b.tint = stoneTint(alb); const uint32_t f0 = uint32_t(b.v.size()); const int K = int(E.p.size()) - 1;
        for (int k = 1; k <= K; k++) for (int r = 0; r < 3; r++) { vec3 p = E.p[size_t(k)]; p.z = mixf(z - rise, p.z, r / 2.f); const uint32_t q = b.vert(p, normalize(vec3{d, .010f * (k & 1 ? 1 : -1), .012f * (r - 1)}), id + 1.03f + std::max(0.f, p.y), clampf(p.z - z, -rise + .004f, -.003f), m); Vtx& x = b.v[q]; x.ex[0] = uint8_t(clampf((run + .06f) / 5.1f * 255 + .5f, 1, 255)); x.ex[1] = b.v[v0].ex[1]; x.ex[3] = b.v[v0].ex[3]; }
        for (int k = 0; k + 1 < K; k++) for (int r = 0; r < 2; r++) { const uint32_t a = f0 + uint32_t(k * 3 + r), c = a + 3; if (e) b.i.insert(b.i.end(), {a, c, c + 1, a, c + 1, a + 1}); else b.i.insert(b.i.end(), {a, c + 1, c, a, a + 1, c + 1}); } b.tint = {}; } }
// What lies between the flights: Low's landing and the border of its terrace, the pale strip at the foot of the pink steps;
// and the block behind Alma Mater, whose sloping cheeks close the steps off on both sides (seconds 232, 240 and 266).
Tint stoneTint(vec3 albedo) { return {enc(albedo.x), enc(albedo.y), enc(albedo.z)}; }      // the tint that gives M_STEP and M_GRANITE_PALE this colour
// plain faces of M_STEP made since vertex v0 with an ordinary tint (1.25, 1.21, 1.15 times the sheet), brought to the measure of stoneTint
void plainStep(MeshBuilder& b, size_t v0) { auto dec = [](uint8_t t) { float c = t / 255.f; return c * c * (c * .3f + .7f) * .5f; }; for (; v0 < b.v.size(); v0++) { auto& v = b.v[v0]; if (v.mat != M_STEP || v.ex[1]) continue; Tint t = stoneTint({dec(v.c[0]) * .842f, dec(v.c[1]) * .7455f, dec(v.c[2]) * .637f}); v.c[0] = t.r; v.c[1] = t.g; v.c[2] = t.b; } }
// water runs down from the edge at height top over the faces of pale granite made since vertex v0
void paleStone(MeshBuilder& b, size_t v0, float top) { for (; v0 < b.v.size(); v0++) if (b.v[v0].mat == M_GRANITE_PALE) b.v[v0].ex[0] = uint8_t(clampf((top - b.v[v0].p.z) * (127 / 8.f), 0, 127)); }
// low sloping kerb beside a flight that climbs north from y0 to y1: along the nosings, level at its head, a short upright face at its foot (seconds 166 and 1882)
static void sideKerb(MeshBuilder& b, float xa, float xc, float y0, float y1, float yh, float z0, float z1, Tint t) {
    b.frame({0, 0, 0}); b.tint = t; const size_t v0 = b.v.size(); const Mat m = M_GRANITE_PALE; const float h = .13f, B = z0 - .3f; const vec2 P[4] = {{y0 - .22f, z0 + h * .7f}, {y0 - .05f, z0 + h + .06f}, {y1 - .30f, z1 + h}, {yh, z1 + h}};
    for (int s = 0; s < 2; s++) { const float x = s ? xc : xa; std::vector<vec3> f{{x, P[0].x, B}, {x, yh, B}}; for (int k = 3; k >= 0; k--) f.push_back({x, P[k].x, P[k].y}); if (!s) std::reverse(f.begin(), f.end()); b.poly(f, m); }
    for (int k = 0; k < 3; k++) b.quad({xa, P[k].x, P[k].y}, {xc, P[k].x, P[k].y}, {xc, P[k + 1].x, P[k + 1].y}, {xa, P[k + 1].x, P[k + 1].y}, m); b.quad({xa, P[0].x, B}, {xc, P[0].x, B}, {xc, P[0].x, P[0].y}, {xa, P[0].x, P[0].y}, m); b.quad({xc, yh, B}, {xa, yh, B}, {xa, yh, P[3].y}, {xc, yh, P[3].y}, m); paleStone(b, v0, z1 + h); b.tint = {};
}
// stone string of a flight: its top runs along the nosings and ends level with the landing (sept 76 and 1786, tour 166 and 244). P: (y, z) from the foot to the head, B: how deep it goes
static void stringer(MeshBuilder& b, float xa, float xc, const std::vector<vec2>& P, float B, Tint top, Tint side) {
    b.frame({0, 0, 0}); const Mat m = M_GRANITE_PALE; const size_t v0 = b.v.size(), n = P.size(); const float e = .010f; b.tint = side;
    for (int s = 0; s < 2; s++) { const float x = s ? xc : xa; for (size_t k = 0; k + 1 < n; k++) { const vec3 a{x, P[k].x, B}, c{x, P[k + 1].x, B}, d{x, P[k + 1].x, P[k + 1].y - e}, f{x, P[k].x, P[k].y - e}; if (s) b.quad(a, c, d, f, m); else b.quad(c, a, f, d, m); } }
    b.quad({xa, P[0].x, B}, {xc, P[0].x, B}, {xc, P[0].x, P[0].y - e}, {xa, P[0].x, P[0].y - e}, m); b.quad({xc, P[n - 1].x, B}, {xa, P[n - 1].x, B}, {xa, P[n - 1].x, P[n - 1].y - e}, {xc, P[n - 1].x, P[n - 1].y - e}, m); b.tint = top;
    for (size_t k = 0; k + 1 < n; k++) { const vec2 p = P[k], q = P[k + 1]; const float u = k ? 0 : e, v = k + 2 == n ? .002f : 0; const vec2 A{p.x + u, p.y}, C{q.x - v, q.y}; b.quad({xa + e, A.x, A.y}, {xc - e, A.x, A.y}, {xc - e, C.x, C.y}, {xa + e, C.x, C.y}, m); b.quad({xa, p.x, p.y - e}, {xa + e, A.x, A.y}, {xa + e, C.x, C.y}, {xa, q.x, q.y - e}, m); b.quad({xc - e, A.x, A.y}, {xc, p.x, p.y - e}, {xc, q.x, q.y - e}, {xc - e, C.x, C.y}, m); if (!k) b.quad({xa, p.x, p.y - e}, {xc, p.x, p.y - e}, {xc - e, A.x, A.y}, {xa + e, A.x, A.y}, m); }
    paleStone(b, v0, P[n - 1].y + .02f); b.tint = {};
}
// the rectangles (x0, y0, x1, y1) in which a flight or stepSlabs() lays flat slabs at the level of the paving: edgingGround() keeps the ground, strips and bricks out of them
void landingSlabs(const World& w, const std::function<void(float, float, float, float)>& f) {
    for (auto& s : w.stairR) { const float d = bondOf(s.r[0], s.r[1]).deep - .025f; if (d < .05f) continue; if (s.d == 'N') f(s.r[0], s.r[3], s.r[2], s.r[3] + d); else if (s.d == 'S') f(s.r[0], s.r[1] - d, s.r[2], s.r[1]); else if (s.d == 'E') f(s.r[2], s.r[1], s.r[2] + d, s.r[3]); else f(s.r[0] - d, s.r[1], s.r[0], s.r[3]); }
    f(-20.8f, -56.495f, 20.2f, -54.345f); f(-20.8f, -50.264f, 20.2f, -48.45f);
    for (auto& s : w.stairR) if (s.d == 'N' && std::fabs(s.r[1] + 123.4f) < .3f && s.r[2] - s.r[0] > 40) { f(s.r[0], s.r[3], s.r[2], s.r[3] + 1.002f); f(s.r[0] - 2.4f, -120.50f, s.r[0], s.r[3] + 1.002f); f(s.r[2], -120.50f, s.r[2] + 2.4f, s.r[3] + 1.002f); } else if (s.d == 'N' && std::fabs(s.r[1] + 87.9f) < .1f && s.r[2] - s.r[0] > 60) f(s.r[0], -88.92f, s.r[2], -87.90f);
}
// Flights that an area file builds stone by stone, where the plan drew flush strips on the treads: a strip ends at the lowest riser. Laid as planned, its bed ran down past the end of the lowest step like a ramp
// and pale slabs lay on the treads (the steps to Havemeyer's west door, area_mathcourt.cpp)
static const float gBuilt[][4] = {{-105.32f, 69.99f, -99.10f, 71.05f}, {-51.0f, -188.9f, -50.62f, -187.85f} /* the end of the raised bed before Lerner: the strip beside the walk climbed onto it as a hollow frame (area_sitwalls.cpp) */};
bool builtSteps(float x, float y) { for (auto& r : gBuilt) if (x > r[0] && x < r[2] && y > r[1] && y < r[3]) return true; return false; }      // the plan's own treads there lay at the height of the stones and flickered through them: world.cpp does not draw them; one still walks on them
void stripsOffSteps(World& w) {
    auto& R = gBuilt; int out = 0, cut = 0; Json* E = nullptr; for (auto& q : w.feat.o) if (q.first == "edging") E = &q.second; if (!E) return;
    for (auto& q : E->a) { Json *k = nullptr, *p = nullptr; for (auto& m : q.o) { if (m.first == "k") k = &m.second; if (m.first == "p") p = &m.second; } if (!k || !p || (k->s != "strip" && k->s != "slab") || p->a.size() != 4) continue; const float t = q["w"].f() / 2;
        for (auto& r : R) { double v[4]; for (int i = 0; i < 4; i++) v[i] = p->a[size_t(i)].n; const int ax = std::fabs(v[2] - v[0]) > std::fabs(v[3] - v[1]) ? 0 : 1; const double side = (v[1 - ax] + v[3 - ax]) / 2, a = std::min(v[ax], v[ax + 2]), e = std::max(v[ax], v[ax + 2]); if (side + t < r[1 - ax] + .02f || side - t > r[3 - ax] - .02f || e < r[ax] + .02f || a > r[ax + 2] - .02f) continue;
            const double low = r[ax] - a, high = e - r[ax + 2]; if (std::max(low, high) < .20) { k->s = "none"; out++; break; } if (low >= high) { p->a[size_t(ax)].n = a; p->a[size_t(ax + 2)].n = r[ax]; } else { p->a[size_t(ax)].n = r[ax + 2]; p->a[size_t(ax + 2)].n = e; } cut++; } }
    fprintf(stderr, "strips of the plan on built steps: %d left out, %d ended at the riser\n", out, cut);
}
// Kerbs of the plan and what has been built since: a run that comes to a cheek or a pedestal ends there. The plan carried some on beside the cheek, or right through a pedestal so that a short stub looked out on either side. False: nothing of the run is left
bool endRun(std::vector<vec2>& P, float t) {
    static const float R[][4] = {{-78.75f, -146.0f, -76.95f, -144.7f} /* pedestal by Furnald's steps */, {-74.65f, -163.47f, -71.92f, -162.80f}, {-74.65f, -167.60f, -71.92f, -166.93f} /* the cheeks of the steps west of the south lawns */, {49.3f, -254.8f, 50.7f, -254.4f} /* the slabs beside the gate to 114th Street run on level to the balustrade */, {44.6f, -255.2f, 45.1f, -254.4f} /* its western pier (tour 1616, 1622) */};
    for (int e = 0; e < 2; e++) for (bool again = true; again && P.size() > 1;) { again = false; vec2 &p = e ? P.back() : P.front(), q = e ? P[P.size() - 2] : P[1]; const vec2 d = normalize(q - p), in{e ? d.y : -d.y, e ? -d.x : d.x}, m = in * (t / 2);
        for (auto& r : R) { const vec2 c = p + m, f = q + m; if (c.x < r[0] || c.x > r[2] || c.y < r[1] || c.y > r[3]) continue; if (f.x >= r[0] && f.x <= r[2] && f.y >= r[1] && f.y <= r[3]) { if (e) P.pop_back(); else P.erase(P.begin()); again = P.size() > 1; break; }
            const float tx = d.x > 1e-4f ? (r[2] - c.x) / d.x : d.x < -1e-4f ? (r[0] - c.x) / d.x : 1e9f, ty = d.y > 1e-4f ? (r[3] - c.y) / d.y : d.y < -1e-4f ? (r[1] - c.y) / d.y : 1e9f; p = p + d * std::max(0.f, std::min(tx, ty) - .01f); break; } }
    return P.size() > 1;
}
void stepSlabs(World& w) {
    MeshBuilder& b = w.st; const float XA = -20.8f, XB = 20.2f; auto level = [](float z) { return [z](float, float) { return z; }; };
    // the middle landing: slabs of 1.73 and .62 m in turn right through its depth, a brown stain in the middle of every wide one (owner's film, 1740 to 1760)
    std::vector<float> cut; for (int k = -9; k <= 9; k++) for (float e : {-.865f, .865f}) cut.push_back(-.47f + 2.35f * k + e); slabRows(b, XA, -56.495f, XB, {2.15f}, 0, 7, 2.06f, 3.0f, level(45.093f), 1e9f, cut, {.212f, .202f, .190f});
    // the head of the flight: one row of coarse grey granite from the top riser to the brick, pale cement in its joints (owner's film, 1750)
    cut.clear(); for (int k = -7; k <= 7; k++) cut.push_back(-.47f + 2.9f * k); slabRows(b, XA, -50.264f, XB, {1.814f}, 0, 14, 2.9f, 2.9f, level(46.364f), 1e9f, cut, {.142f, .140f, .140f});
    for (auto& s : w.stairR) {
        if (s.d == 'N' && std::fabs(s.r[1] + 123.4f) < .3f && s.r[2] - s.r[0] > 40) { auto z = [&](float x, float y) { return w.groundZ(x, std::max(y, s.r[3] + .40f)) + .012f; }; slabRows(b, s.r[0], s.r[3] + .002f, s.r[2], {1.0f}, 8, 6, 2.6f, 2.2f, z); for (int e = 0; e < 2; e++) { const float xo = e ? s.r[2] : s.r[0] - 2.4f; slabRows(b, xo, -120.50f, xo + 2.4f, {s.r[3] + 120.50f + 1.002f}, 8, 6, 1.4f, 1.0f, z); } }      // the band goes on before the piers (seconds 122 and 158)
        if (s.d == 'N' && std::fabs(s.r[1] + 123.4f) < .3f && s.r[2] - s.r[0] > 40) for (int e = 0; e < 2; e++) { const float L = s.r[3] - s.r[1], run = L / 6, z0 = s.a[e], z1 = s.b[e], rs = (z1 - z0) / 6, y0 = s.r[1]; stringer(b, e ? s.r[2] - .04f : s.r[0] - .40f, e ? s.r[2] + .33f : s.r[0] + .04f, {{y0 - .26f, z0 + .045f}, {y0, z0 + rs + .050f}, {s.r[3] - run - .038f * run / rs, z1 + .012f}, {s.r[3] - run + .10f, z1 + .012f}, {-120.505f, z1 + .012f}}, z0 - .3f, stoneTint({.31f, .26f, .22f}), stoneTint({.28f, .235f, .20f})); }
        if (s.d == 'N' && std::fabs(s.r[1] + 122.6f) < .1f && s.r[0] < -40) sideKerb(b, s.r[2] - .02f, s.r[2] + .62f, s.r[1], s.r[3], s.r[3] + .5f, s.a[1], s.b[1], stoneTint({.200f, .178f, .150f}));
        if (s.d == 'N' && std::fabs(s.r[1] + 87.9f) < .1f && s.r[2] - s.r[0] > 60) slabRows(b, s.r[0], -88.92f, s.r[2], {.51f, .51f}, 1, 5, 2.9f, 3.4f, [&](float x, float y) { return w.groundZ(x, std::min(y, -87.95f)) + .009f; }, -.45f);      // two rows of flat slabs before the first riser
    }
    // behind Alma Mater the paving comes forward to her block, and a string either side goes down from its corner to the footing
    const float XC = -.15f, Y = -50.262f, ZT = 46.364f, k = .1413f / .51f; b.frame({0, 0, 0}); b.tint = stoneTint({.27f, .245f, .225f}); { const size_t v0 = b.v.size(); b.box({XC - .98f, -51.56f, 45.0f}, {XC + .98f, Y, ZT}, M_GRANITE_PALE, 16); paleStone(b, v0, ZT); }
    for (int s = -1; s <= 1; s += 2) { const float a = XC + s * .972f, c = XC + s * 1.31f, yf = -53.10f; stringer(b, std::min(a, c), std::max(a, c), {{yf, ZT + .046f + k * (yf - Y)}, {Y - .045f / k, ZT + .001f}, {Y, ZT + .001f}}, 45.0f, stoneTint({.31f, .25f, .215f}), stoneTint({.27f, .245f, .225f})); }
    b.tint = {};
}
