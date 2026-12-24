// Clipped hedges: yew by default, box where the film shows small round leaves. A hedge is laid in lengths of one metre, each a skin of bosses (shrubkit.h) over the dark body
// that trees.cpp draws: flat on top, nearly flat on the sides, light on the upper rim and almost black at the foot (tour 152, 300, 1616, 1850). Thin lengths show their stems.
#include "shrubkit.h"
using namespace shrub;
bool thinHedge(float x, float y) { return y < -206 && y > -262 && x > 38 && x < 46; }      // on the library side of the walk between Butler and John Jay one sees through it below (1608 to 1616)
namespace {
const float HW[3] = {.80f, 1.10f, 1.55f};
struct Row { vec2 a, d; float L, wd, h; int ends; }; std::vector<Row> gHedge;
// where a length of hedge one metre high has its surface: s runs from the foot of one side over the top to the foot of the other
struct Around { float wd, rc = .105f, y, z, ny, nz; float side() const { return .955f - rc - .04f; } float bend() const { return rc * 1.5708f; } float top() const { return wd - .09f - 2 * rc; } float all() const { return 2 * side() + 2 * bend() + top(); }
    void at(float s) {
        const float hw = wd / 2 - .045f, S = side(), B = bend(), T = top(), H = .955f; const bool far = s > S + B + T * .5f; if (far) s = all() - s; float yy, zz, n0, n1;
        if (s < S) { yy = -hw + .055f * (1 - smoothstep(0, .5f, s)); zz = .04f + s; n0 = -1; n1 = -.05f; } else if (s < S + B) { const float a = (s - S) / rc; yy = -hw + rc - rc * std::cos(a); zz = H - rc + rc * std::sin(a); n0 = -std::cos(a); n1 = std::sin(a); } else { yy = -hw + rc + (s - S - B); zz = H; n0 = 0; n1 = 1; }
        y = far ? -yy : yy; z = zz; ny = far ? -n0 : n0; nz = n1; }
};
const Skin BRONZE = [] { Skin s = YEWSKIN; s.deep = {.66f, .48f, .34f}; s.side = {1.f, .80f, .56f}; s.top = {1.f, .85f, .54f}; return s; }();
void length1(Mesh& m, int lod, uint64_t seed, float wd, const Skin& K, bool thin) {
    Rng g(seed * 13 + uint64_t(lod)); Around P{wd}; const float sp = (lod == 0 ? .060f : lod == 1 ? .098f : .25f) * K.L / .098f * K.tight, sc = lod == 0 ? 1.f : lod == 1 ? 1.55f : 3.7f, A = P.all(); const int nx = std::max(3, int(1 / sp + .5f)), ns = int(A / (sp * .87f));
    for (int j = 0; j < ns; j++) for (int i = 0; i < nx; i++) {
        const float x = (i + .5f + (j & 1 ? .25f : -.25f) + g.range(-.34f, .34f)) / nx - .5f, s = clampf((j + .5f + g.range(-.38f, .38f)) / ns, 0, 1) * A; P.at(s); const vec3 n{0, P.ny, P.nz}; const float X = 2 * PI * x, sd = P.ny * 1.7f + P.y * 3, win = 1 - 4 * x * x, foot = smoothstep(.62f, .02f, P.z);
        const float lump = clampf(.5f + .16f * std::sin(X * 2 + sd + P.z * 4) + (1 - win) * .22f * std::sin(X * 5 - sd * 1.3f - s * 11) + win * (.55f * n3(vec3{x * 7.5f + seed * 7.3f, s * 7.5f, 1.7f}, int(seed) + 8)), 0, 1);      // soft swellings a hand or two wide, alike at both ends so that any two lengths join
        const float gap = n3(vec3{x * 5.5f + seed * 3.1f, P.y * 5.5f, P.z * 5.5f}, int(seed) + 4); if (P.nz < .5f ? gap > (thin ? (P.z < .16f ? -.40f : mixf(.74f, .05f, smoothstep(.70f, .30f, P.z))) : mixf(.95f, .22f, smoothstep(.50f, .05f, P.z))) : gap > .60f && g.f() < .6f) continue;      // brown gaps on the shady side, more towards the ground
        const bool proud = !lod && P.nz > .3f && g.f() < .06f; const float dep = proud ? -g.range(.004f, .036f) : g.f() * .042f + smoothstep(.15f, .7f, gap) * .050f + (1 - lump) * mixf(.074f, .030f, P.nz), L = K.L * sc; const bool rusty = win * n3(vec3{x * 4.1f + seed * 5.7f, P.y * 4.6f, P.z * 4.6f}, int(seed) + 31) + g.gauss() * .16f > .40f;      // shoots the frost or the shears have bronzed, in patches of a hand or two
        const float swell = .030f * win * n3(vec3{x * 2.6f + seed * 3.7f, P.y * 2.2f, 3.f}, int(seed) + 51) * smoothstep(.55f, .95f, P.z);      // the shears ride up and down over it
        const vec3 c = vec3{x, P.y, P.z + swell} - n * (dep + L * (lod ? .70f : .62f)); const float light = smoothstep(.0f, .85f, P.nz), rim = smoothstep(.62f, .97f, P.z), open = mixf(mixf(.25f, .76f, smoothstep(.05f, .80f, P.z)) * mixf(.56f, 1.20f, lump) + .20f * rim, mixf(.60f, 1.16f, lump), light) * (1 - .40f * smoothstep(.0f, .6f, gap)) * (1 - 4.f * std::max(0.f, dep - .075f));
        if (c.z < .012f) continue;
        if (!lod && P.nz > .55f && K.farLayer >= 0 && !proud) {      // on top one looks down on single shoots, two or three fingers long, that lie and stand every way across each other
            const float ph = g.f() * 6.283f, up = light * mixf(.30f, .95f, lump) + .1f; for (int k = 0, e = g.f() < .84f ? 3 : 2; k < e; k++) { const float a = ph + k * 2.1f + g.gauss() * .3f, rise = k ? g.range(.10f, .75f) : 1.6f; const vec3 o{std::cos(a), std::sin(a), 0}, d = normalize(o + vec3{0, 0, rise}), v = normalize(cross(d, vec3{0, 0, 1} + rnd3(g) * .25f)); const float l = K.L * g.range(.78f, 1.08f), q = clampf(up + g.gauss() * .24f, 0, 1), tone = g.range(.80f, 1.12f); C3 t = mixc(rusty ? BRONZE.side : K.side, rusty ? BRONZE.top : K.top, q); t = {t.r * tone, t.g * tone, t.b * tone};
                spray(m, c + vec3{0, 0, .018f + .012f * k} - d * (l * .35f), d, v, normalize(n + o * .35f), l, l * .80f, K.layer, K.tuft, 1, 0, mixc(K.deep, t, .62f), t, std::max(K.dark * 1.6f, open * .52f), std::max(K.dark * 1.6f, open), .05f); }
            if (g.f() < .82f) face(m, c, normalize(n + rnd3(g) * .3f), {std::cos(ph), std::sin(ph), 0}, K.L * 1.30f, K.layer, K.face, mixc(K.deep, K.side, .4f), std::max(K.dark * 1.8f, open * .62f), .05f, .22f);      /* no black holes from above */ continue; }
        boss(m, g, c, n, rusty ? BRONZE : K, sc, lod, open, light * mixf(.30f, .95f, lump) + rim * .22f + (proud ? .3f : 0));
    }
    if (!lod) for (int k = 0; k < 9; k++) { const float y = g.range(-.42f, .42f) * wd, h = .955f - .02f * g.f(), a = g.f() * 6.283f; const vec3 b{g.range(-.48f, .48f), y, h - .10f}, v = normalize(vec3{std::cos(a) * .55f, std::sin(a) * .55f, 1}); stick(m, {b, b + v * .06f, b + v * (.105f + .05f * g.f()) + rnd3(g) * .008f}, .0042f, .0024f, {1.f, .80f, .62f}, .35f, 1.f); }      // cut ends that stand in the shoots, bare and brown
    if (lod < 2) {      // stems: a few from the ground, forked at knee height, their twigs ending in the skin
        const int N = thin ? 7 : 3; for (int k = 0; k < N; k++) { vec3 p{(k + g.f()) / N - .5f, g.range(-.16f, .16f) * wd, 0}; std::vector<vec3> t{p}; vec3 d = normalize(vec3{g.gauss() * .16f, g.gauss() * .16f, 1}); for (int e = 0; e < 4; e++) { d = normalize(d + rnd3(g) * .16f); p += d * .09f; t.push_back(p); } stick(m, t, .015f, .010f, {.80f, .72f, .66f}, thin ? .30f : .16f, thin ? .55f : .30f); const int q = lod ? 3 : thin ? 11 : 6;
            for (int e = 0; e < q; e++) { const float a = e * 2.4f + g.f(); vec3 b = t[size_t(1 + g.i(4))], v = normalize(vec3{std::cos(a) * .9f, std::sin(a) * .9f, g.range(.35f, 1.3f)}); std::vector<vec3> u{b}; const float len = g.range(.18f, .38f); for (int f = 0; f < 3; f++) { v = normalize(v + rnd3(g) * .20f); b += v * (len / 3); b.y = clampf(b.y, -wd * .5f + .07f, wd * .5f - .07f); b.z = std::min(b.z, .88f); u.push_back(b); } stick(m, u, .0065f, .0028f, {.86f, .76f, .70f}, thin ? .40f : .22f, thin ? .60f : .34f); } } }
    if (lod == 0) for (int k = 0; k < 3; k++) { if (g.f() < .45f) continue; const float b = g.range(.75f, 1.1f); face(m, {g.range(-.5f, .5f), g.range(-.36f, .36f) * wd, .985f + g.range(0, .02f)}, normalize(vec3{0, 0, 1} + rnd3(g) * .30f), {std::cos(k * 2.f + seed), std::sin(k * 2.f + seed), 0}, g.range(.045f, .070f), L_GARDEN, 3, {b, b * .95f, b * .85f}, 1, 0, .1f); }      // leaves of the trees above, caught on top
}
}
void hedgeRow(vec2 a, vec2 d, float L, float wd, float h, int ends) { gHedge.push_back({a, d, L, wd, h, ends}); }      // ends: 1 and 2, the ends that show and get a face of their own
void hedgeRow(vec2 a, vec2 d, float L, float wd, float h) { hedgeRow(a, d, L, wd, h, 3); }
// The hedges round the lawns beside Earl Hall had grown to a man's chest in the walk of early autumn (1336, 1486, 1514); in the cold half they keep the height of the survey. 0: as surveyed
static float lateHeight(vec2 p) { return p.x > -83 && p.x < -44 && p.y > 9 && p.y < 17.5f ? 1.32f : p.x > -83 && p.x < -53.5f && p.y > 56 && p.y < 63 ? 1.24f : p.x > -55.6f && p.x < -44 && p.y > -14.2f && p.y < -10 ? 1.16f : 0; }
static void putHedge(World& w, const std::string& n, vec3 p, float yaw, float sx, float h, Tint t, float seed, float cut) {
    const float late = lateHeight({p.x, p.y}); if (late <= h) { w.put(n, p, yaw, sx, h - cut, t, 1, seed); return; }
    for (const char* e : {"_cold", "_warm"}) { if (w.proto(n + e) < 0) { Proto q = w.protos[size_t(w.proto(n))]; q.name = n + e; w.addProto(std::move(q)); } w.put(n + e, p, yaw, sx, (e[1] == 'w' ? late : h) - cut, t, 1, seed); }
}
void buildHedges(World& w) {
    for (int q = 0; q < 9; q++) add(w, "shrub_hedge_" + std::to_string(q), false, 9, 30, 260, [&](Mesh& m, int l) { length1(m, l, 201 + q, HW[q / 3], YEWSKIN, q % 3 == 2); }); Rng g(19); int n = 0;
    for (auto& r : gHedge) { int c = 0; { const vec2 q = r.a + r.d * (r.L * .5f); if (q.x > -17 && q.x < 16 && q.y > 42 && q.y < 62) { int N = std::max(1, int(r.L / (r.wd * .82f) + .5f)); for (int i = 0; i < N; i++) { vec2 p = r.a + r.d * (r.L * (i + .5f) / N); float k = g.range(.95f, 1.12f); plant(w, i % 4 == 2 ? "yew" : "box", p.x + g.range(-.04f, .04f), p.y + g.range(-.04f, .04f), r.wd * .60f * k, r.h * g.range(.90f, 1.06f), {uint8_t(188 + g.i(24)), 206, 182}); } continue; } }      // separate rounded mounds grown together round Curl's lawn (372)
        for (int k = 1; k < 3; k++) if (std::fabs(std::log(r.wd / HW[k])) < std::fabs(std::log(r.wd / HW[c]))) c = k; const float k = r.wd / HW[c]; const int N = std::max(1, int(r.L / k + .5f)); const float st = r.L / N, yaw = std::atan2(r.d.y, r.d.x);
        for (int i = 0; i < N; i++) { const vec2 p = r.a + r.d * (st * (i + .5f)); const bool bronze = std::fabs(r.d.y) > .7f && std::fabs(p.x - 37.f) < 2.2f && p.y > -25 && p.y < 18, thin = thinHedge(p.x, p.y) || g.f() < .05f; const float b = g.range(.90f, 1.f), old = .62f + .38f * smoothstep(-.35f, .45f, n3(vec3{p.x * .13f, p.y * .13f, 2.f}, 77)); const Tint t = bronze ? Tint{u8(b), u8(b * g.range(.89f, .94f)), u8(b * .90f)} : Tint{u8(b * mixf(.90f, 1.f, old)), u8(b * mixf(.94f, .87f, old)), u8(b * mixf(.90f, .72f, old))}; putHedge(w, "shrub_hedge_" + std::to_string(c * 3 + (thin ? 2 : g.i(2))), {p.x, p.y, w.groundZ(p.x, p.y)}, yaw + (g.f() < .5f ? PI : 0), k - 1, r.h, t, g.f(), 1); n++; }
        for (int e = 0; e < 2; e++) { if (!(r.ends >> e & 1)) continue; vec2 p = e ? r.a + r.d * r.L : r.a; p = p + r.d * ((HW[0] * .5f - .05f) * (e ? -1 : 1)); putHedge(w, "shrub_hedge_" + std::to_string(g.i(2)), {p.x, p.y, w.groundZ(p.x, p.y)}, yaw + PI / 2, r.wd - .14f - 1, r.h, {235, 240, 235}, g.f(), 1.02f); } }
    fprintf(stderr, "hedges: %d lengths\n", n);
}
