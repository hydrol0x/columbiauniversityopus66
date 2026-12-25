// A red-tailed hawk that circles over campus, the cathedral and the two parks now and then on a dry day, and gulls over the Hudson. Neither ever comes near, so each is a light model whose corners carry the colours, made from the measures
// of handbooks: red-tailed hawk 50 cm long, 1.22 m across; ring-billed gull 46 cm and 1.14 m, herring gull 60 cm and 1.4 m (the same outline, larger).
#include "cook.h"
#include "soar.h"
#include "birds.h"
#include "bvh.h"
#include "fall.h"
#include "gl.h"
#include "meter.h"
#include "render.h"
#include <map>
struct SoarArt { using Prog = Renderer::Prog; static Prog build(Renderer& R, const char* d) { return R.build("soar.vert", "soar.frag", d); } };
namespace {
constexpr float TAU = 2 * PI, SEEN = 800; enum { HAWK, GULL, YOUNG, FORMS };
struct Quat { float x = 0, y = 0, z = 0, w = 1; };
Quat about(vec3 a, float t) { const float s = std::sin(t * .5f); return {a.x * s, a.y * s, a.z * s, std::cos(t * .5f)}; }
Quat operator*(const Quat& a, const Quat& b) { return {a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z}; }
struct Winged { vec3 p; float size; Quat q; vec3 p0; float o0; Quat q0; float w[4]; };
struct Soarer {
    int form = GULL, home = 0; float size = 1, own = 0; vec3 p, p0, goal; Quat q, q0; float yaw = 0, turn = 0, bank = 0, climb = 0, beat = 0, flap = 0 /* how hard it beats its wings */, change = 0, w[4] = {0, 0, 0, 0}; bool beats = false, shown = false;
};
uint64_t mixed(uint64_t a) { a ^= a >> 31; a *= 0x7fb5d329728ea185ull; a ^= a >> 27; a *= 0x81dadef4bc2dd44dull; return a ^ a >> 33; }
struct Sky {
    const World* w = nullptr; const Bvh* col = nullptr; std::vector<Soarer> all; std::map<int, bool> live; float clock = 0, start = -1, look = 0; Rng g{41}; int64_t slot = -1; vec3 hub; float ring = 24, sense = 1, in = 0, out = 0, from = 0; bool hawk = false;
    void fresh() { all.clear(); live.clear(); clock = look = 0; start = -1; g = Rng(41); slot = -1; hawk = false; }
    void pose(Soarer& b, float dt, float arm, float hand, float up, float upHand, float rate) {      // wings: held so when gliding, and how far they go when beating
        b.flap += ((b.beats ? 1.f : 0.f) - b.flap) * std::min(1.f, dt * 5); b.beat += dt * TAU * rate; b.w[2] = b.w[0]; b.w[3] = b.w[1]; b.w[0] = arm + b.flap * up * std::sin(b.beat); b.w[1] = hand + b.flap * upHand * std::sin(b.beat - .8f);
        const Quat q = about({0, 0, 1}, b.yaw) * about({0, 1, 0}, -std::atan(b.climb) - .04f) * about({1, 0, 0}, -b.bank); b.q0 = b.q; b.q = q; if (!b.shown) { b.q0 = b.q; b.p0 = b.p; b.w[2] = b.w[0]; b.w[3] = b.w[1]; b.shown = true; }
    }
    // ---- the hawk. The day has pieces of ten minutes; in one of five one comes gliding in, goes round over one of its places for some minutes and is off again
    vec3 circling(float t) const { const float a = from + sense * t * 10.5f / ring, far = 430; const float i = 1 - smoothstep(0, 60, t), o = smoothstep(250, 320, t); return hub + vec3{std::cos(in) * i * far + std::cos(out) * o * far + std::cos(a) * ring, std::sin(in) * i * far + std::sin(out) * o * far + std::sin(a) * ring, 9 * std::sin(t * .021f + from) + 14 * o}; }
    static bool dry() { const WeatherNow& a = weatherNow(); return a.rain + a.snow < .1f && a.mean < 14; }
    bool visit(const Moment& m, int64_t s) {      // whether one comes in this piece of the day, and where to
        static const vec2 AT[] = {{10, -140}, {345, -170}, {215, -390}, {-425, -120}, {60, 95}}; Rng r(mixed(uint64_t(s) * 7919 + uint64_t(int(m.day)) * 104729 + 5)); r.f(); const bool yes = r.f() < .2f && s >= 52 && s < 101; const vec2 c = AT[r.i(5)]; ring = r.range(20, 28); sense = r.f() < .5f ? 1.f : -1.f; in = r.f() * TAU; out = in + r.range(1.5f, 4.5f); from = r.f() * TAU; hub = {c.x, c.y, w->groundZ(c.x, c.y) + r.range(36, 60)}; return yes; }
    void hawks(const Moment& m, vec3 eye, float dt) {
        const float t = start + clock; const int64_t s = int64_t(t / 600); 
        if (s != slot) { slot = s; hawk = visit(m, s) && dry();
            if (hawk && length(vec2{hub.x - eye.x, hub.y - eye.y}) < SEEN + 300) for (int k = 0; k < 9; k++) { bool clear = true; for (int i = 0; i < 160 && clear; i++) { const vec3 p = circling(i * 2.f), d = circling(i * 2.f + 2) - p; clear = !col->occluded(p, d * (1 / length(d)), length(d) + 3); } if (clear) break; hub.z += 11; } }      // above all roofs and towers on its way
        const float u = t - float(s) * 600 - 90; auto it = std::find_if(all.begin(), all.end(), [](const Soarer& b) { return b.form == HAWK; }); if (!hawk || u < 0 || u > 320) { if (it != all.end()) all.erase(it); return; }
        if (it == all.end()) { Soarer b; b.form = HAWK; b.own = g.f(); b.size = 1.02f; all.push_back(b); it = all.end() - 1; }
        Soarer& b = *it; const vec3 a = circling(u - .2f), p = circling(u), c = circling(u + .2f), v0 = p - a, v1 = c - p; b.p0 = b.p; b.p = p; const float y0 = std::atan2(v0.y, v0.x), rate = std::remainder(std::atan2(v1.y, v1.x) - y0, TAU) / .2f, v = length(v1) / .2f; b.yaw = y0 + rate * .1f; b.climb = v1.z / std::max(.1f, length(vec2{v1.x, v1.y})); b.bank = clampf(std::atan(v * rate / 9.81f), -.8f, .8f); b.beats = std::fmod(u + b.own * 20, 31.f) < 1.5f; pose(b, dt, .13f, .10f, .42f, .40f, 2.7f);
    }
    // ---- gulls. Every quarter of a kilometre of the river has a few; each wanders over its stretch, beats its wings a while and glides a while
    void gulls(const Moment& m, vec3 eye, float dt) {
        look -= dt; if (look <= 0) { look = 1; const bool day = sunAt(m).z > -.04f; const int j = int(std::floor(eye.y / 250));
            for (int k = j - 3; k <= j + 3; k++) { if (live.count(k) || !day || length(vec2{-620 - eye.x, k * 250.f + 125 - eye.y}) > SEEN) continue; live[k] = true; Rng r(mixed(uint64_t(k + 999) * 6151 + uint64_t(int(m.day)) * 31 + 1)); r.f(); const int n = 2 + r.i(5); for (int i = 0; i < n; i++) { Soarer b; b.home = k; b.own = r.f(); b.form = r.f() < .3f ? YOUNG : GULL; b.size = r.f() < .3f ? 1.24f : r.range(.97f, 1.04f); b.yaw = r.f() * TAU; b.p = b.p0 = b.goal = {r.range(-720, -550), k * 250.f + r.f() * 250, r.range(8, 26)}; b.beat = r.f() * TAU; all.push_back(b); } }
            all.erase(std::remove_if(all.begin(), all.end(), [&](const Soarer& b) { return b.form != HAWK && (!day || length(vec2{b.p.x - eye.x, b.p.y - eye.y}) > SEEN + 150); }), all.end()); for (auto i = live.begin(); i != live.end();) { bool any = false; for (auto& b : all) any |= b.form != HAWK && b.home == i->first; if (any) ++i; else i = live.erase(i); } }
        for (auto& b : all) { if (b.form == HAWK) continue; b.change -= dt;
            const vec2 d{b.goal.x - b.p.x, b.goal.y - b.p.y}; if (length(d) < 14) b.goal = {g.range(-730, -548), b.home * 250.f + g.range(-60, 310), g.range(7, 30)}; if (b.change <= 0) { b.beats = !b.beats; b.change = b.beats ? g.range(1.5f, 5) : g.range(2, 7); }
            const float want = clampf(std::remainder(std::atan2(d.y, d.x) - b.yaw, TAU) * .7f, -.55f, .55f); b.turn += (want - b.turn) * std::min(1.f, dt * 1.1f); b.yaw += b.turn * dt; const float v = 9.2f / std::sqrt(b.size) * (1.05f - .1f * b.own); float low = b.goal.z; if (length(vec2{b.p.x - eye.x, b.p.y - eye.y}) < 25) low = std::max(low, eye.z + 6);
            const float up = clampf((low - b.p.z) * .06f, -.11f, .12f) + (b.beats ? .03f : -.045f); b.climb += (up - b.climb) * std::min(1.f, dt * 1.5f); b.p0 = b.p; const WeatherNow& wn = weatherNow(); const vec2 air{std::cos(wn.blow) * wn.mean * .3f, std::sin(wn.blow) * wn.mean * .3f}; b.p = b.p + vec3{std::cos(b.yaw) * v + air.x, std::sin(b.yaw) * v + air.y, b.climb * v} * dt; b.p.z = std::max(b.p.z, 4.f); b.bank += (std::atan(v * b.turn / 9.81f) - b.bank) * std::min(1.f, dt * 4); pose(b, dt, .20f, -.06f, .50f, .48f, 2.9f / std::sqrt(b.size)); }
    }
    void run(const Moment& m, vec3 eye, float dt, bool alive) { if (!w) return; if (!alive) { if (!all.empty()) fresh(); return; } if (start < 0) start = m.hour * 3600; clock += dt; hawks(m, eye, dt); gulls(m, eye, dt); }
} S;
std::vector<Soarer> gShown;      // put into the air by a list, for looking at them
// ---- the bodies
struct Corner { vec3 p; float s; vec3 n, up, dn; };
vec3 hex(uint32_t h) { auto f = [](uint32_t v) { const float c = float(v & 255) / 255; return c < .04045f ? c / 12.92f : std::pow((c + .055f) / 1.055f, 2.4f); }; return {f(h >> 16), f(h >> 8), f(h)}; }
float along(std::initializer_list<vec2> l, float x) { auto a = l.begin(); if (x <= a->x) return a->y; for (auto b = a + 1; b != l.end(); a = b++) if (x < b->x) return mixf(a->y, b->y, (x - a->x) / (b->x - a->x)); return a->y; }
struct Look { vec3 up, dn; };
Look feather(int form, float s, float c, float x) {      // on the wing: s 0 .. 1 out to the tip, c 0 leading .. 1 trailing edge
    if (form == HAWK) { const vec3 brown = hex(0x5b4331), dark = hex(0x2f2520), buff = hex(0xd9c6a8), pale = hex(0xd3cdc2); const float band = smoothstep(.88f, .97f, c), tip = smoothstep(.80f, .92f, s);
        vec3 dn = mix(buff, pale, smoothstep(.40f, .52f, c)); dn = mix(dn, hex(0x9a7a58), .35f * smoothstep(.52f, .56f, c) * (1 - smoothstep(.60f, .64f, c))); dn = mix(dn, dark * 1.3f, .9f * (1 - smoothstep(.20f, .27f, c)) * smoothstep(.12f, .17f, s) * (1 - smoothstep(.46f, .50f, s)) /* the dark bar before the wing: its mark */); dn = mix(dn, dark, .8f * std::exp(-(s - .56f) * (s - .56f) * 900 - (c - .30f) * (c - .30f) * 60)); dn = mix(dn, dark, std::max(.75f * band, tip));
        vec3 up = mix(brown, hex(0x7c6450), .5f * smoothstep(.55f, .7f, c)); up = mix(up, dark, std::max(.6f * band, .7f * smoothstep(.7f, .9f, s))); return {up, dn}; }
    const float black = smoothstep(.735f + .10f * c, .775f + .10f * c, s), mirror = smoothstep(.905f, .92f, s) * (1 - smoothstep(.955f, .97f, s)), edge = smoothstep(.80f, .90f, c) * (1 - black); (void)x;
    if (form == GULL) { const vec3 white = hex(0xe6e8e8), ink = hex(0x26262a); vec3 up = mix(hex(0xa9b0b7), white, edge); up = mix(mix(up, ink, black), white, mirror * .9f); vec3 dn = mix(white, hex(0xc9ced2), .5f * smoothstep(.45f, .7f, c)); dn = mix(mix(dn, ink * 1.5f, black * .92f), white, mirror * .9f); return {up, dn}; }
    const vec3 mott = hex(0x9b8d7d), ink = hex(0x3a332e); const float n = .5f + .5f * std::sin(s * 61 + c * 23) * std::sin(c * 37 - s * 17); vec3 up = mix(mix(mott, hex(0xc6bdb0), .6f * n), ink, smoothstep(.72f, .86f, c) * smoothstep(.10f, .5f, s) * .8f); up = mix(up, hex(0xa9acae), .7f * smoothstep(.3f, .4f, c) * (1 - smoothstep(.6f, .7f, c))); up = mix(up, ink, smoothstep(.66f, .76f, s)); return {up, mix(mix(hex(0xb9ab9a), hex(0xd6cec2), n), ink * 1.4f, smoothstep(.76f, .86f, s) * .85f)}; }
void model(int form, std::vector<Corner>& out) {
    const bool h = form == HAWK; const float half = h ? .61f : .57f; auto quad = [&](const Corner& a, const Corner& b, const Corner& c, const Corner& d) { for (const Corner& q : {a, b, c, a, c, d}) out.push_back(q); };
    auto lead = [&](float s) { return h ? along({{0, .06f}, {.15f, .09f}, {.30f, .125f}, {.45f, .135f}, {.60f, .115f}, {.78f, .080f}}, s) : along({{0, .04f}, {.15f, .075f}, {.30f, .100f}, {.42f, .115f}, {.52f, .103f}, {.65f, .068f}, {.80f, .015f}, {.92f, -.040f}, {1, -.082f}}, s); };
    auto trail = [&](float s) { return h ? along({{0, -.13f}, {.12f, -.145f}, {.30f, -.138f}, {.48f, -.112f}, {.65f, -.112f}, {.78f, -.092f}}, s) : along({{0, -.070f}, {.15f, -.078f}, {.30f, -.062f}, {.42f, -.046f}, {.60f, -.056f}, {.80f, -.074f}, {.92f, -.085f}, {1, -.090f}}, s); };
    const float end = h ? .78f : 1.f; const int ns = 26, nc = 9;
    for (float g : {1.f, -1.f}) {
        auto at = [&](int i, int j) { const float s = end * float(i) / ns, c = float(j) / nc, a = lead(s), b = trail(s), x = mixf(a, b, c), y = std::max(s * half, .02f); Corner q; q.p = {x, g * y, .028f + .16f * (a - b) * c * (1 - c) * (1.6f - c)}; q.s = g * y; q.n = normalize(vec3{(c - .35f) * -.5f, 0, 1}); const Look l = feather(form, s, c, x); q.up = l.up; q.dn = l.dn; return q; };
        for (int i = 0; i < ns; i++) for (int j = 0; j < nc; j++) quad(at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1));
        if (h) { static const float T[6][3] = {{.905f, .040f, .028f}, {.965f, .012f, .029f}, {1.f, -.024f, .030f}, {.985f, -.062f, .030f}, {.93f, -.093f, .030f}, {.865f, -.106f, .028f}};      // the fingers, parted at their ends
            for (int f = 0; f < 6; f++) { const float x0 = mixf(.066f, -.080f, f / 5.f); auto fin = [&](int i, float e) { const float u = i / 5.f, s = mixf(.755f, T[f][0], u), wd = T[f][2] * (u > .85f ? .45f : 1.f); Corner q; q.p = {mixf(x0, T[f][1], u) + e * wd / 2, g * s * half, .030f + .002f * f}; q.s = g * s * half; q.n = {0, 0, 1}; const Look l = feather(form, mixf(.79f, 1, u), .55f, 0); q.up = l.up; q.dn = l.dn; return q; }; for (int i = 0; i < 5; i++) quad(fin(i, 1), fin(i + 1, 1), fin(i + 1, -1), fin(i, -1)); } }
    }
    // the tail, a fan
    const float r0 = h ? -.125f : -.105f, len = h ? .185f : .145f, open = h ? .58f : .30f; auto fan = [&](int i, int j) { const float a = open * (i / 6.f - 1), u = j / 6.f, r = .03f + u * len * (1 - (h ? .05f : -.03f) * (i / 6.f - 1) * (i / 6.f - 1)); Corner q; q.p = {r0 - std::cos(a) * r, std::sin(a) * r * (1 + .0f * u), .012f - .006f * std::fabs(a)}; q.s = .002f; q.n = {0, 0, 1};
        if (h) { const float bar = smoothstep(.80f, .83f, u) * (1 - smoothstep(.88f, .91f, u)); q.up = mix(mix(hex(0xa4512b), hex(0x2f2520), bar), hex(0xd8b394), smoothstep(.93f, .97f, u)); q.dn = mix(hex(0xcfa68a), hex(0x6b4a3a), bar * .5f); } else if (form == GULL) q.up = q.dn = hex(0xe8eaea); else { q.up = q.dn = mix(hex(0xcfc7bb), hex(0x352e2a), smoothstep(.62f, .70f, u) * (1 - smoothstep(.93f, .97f, u))); } return q; };
    for (int i = 0; i < 12; i++) for (int j = 0; j < 6; j++) quad(fan(i, j), fan(i + 1, j), fan(i + 1, j + 1), fan(i, j + 1));
    // the body: x, half width, half height, how high its middle is carried
    struct Ring { float x, w, h, z; }; const std::vector<Ring> R = h ? std::vector<Ring>{{-.175f, .012f, .010f, .012f}, {-.14f, .030f, .026f, .008f}, {-.09f, .044f, .042f, .002f}, {-.03f, .055f, .054f, 0}, {.03f, .060f, .058f, 0}, {.08f, .053f, .051f, .004f}, {.115f, .040f, .039f, .009f}, {.14f, .035f, .034f, .012f}, {.162f, .031f, .031f, .012f}, {.176f, .019f, .021f, .009f}, {.186f, .009f, .013f, .004f}, {.196f, .003f, .006f, -.004f}}
        : std::vector<Ring>{{-.15f, .010f, .009f, .010f}, {-.11f, .026f, .023f, .006f}, {-.06f, .039f, .038f, .001f}, {0, .046f, .046f, 0}, {.05f, .046f, .045f, .001f}, {.09f, .038f, .038f, .005f}, {.12f, .030f, .030f, .009f}, {.143f, .028f, .028f, .011f}, {.160f, .022f, .022f, .010f}, {.170f, .011f, .012f, .007f}, {.190f, .006f, .008f, .003f}, {.208f, .002f, .003f, 0}};
    auto skin = [&](size_t i, int k) { const Ring& r = R[i]; const float a = k * TAU / 14, co = std::cos(a), si = std::sin(a); const Ring &p = R[i ? i - 1 : 0], &n = R[std::min(i + 1, R.size() - 1)]; const float sl = ((p.w + p.h) - (n.w + n.h)) * .5f / std::max(.004f, n.x - p.x); Corner q; q.p = {r.x, co * r.w, r.z + si * r.h}; q.s = 0; q.n = normalize(vec3{sl, co, si}); const float back = smoothstep(-.05f, .45f, si);
        if (h) { const float belly = std::exp(-(r.x + .035f) * (r.x + .035f) * 900) * (.55f + .45f * std::sin(k * 5.1f + i * 2.7f)); q.up = mix(mix(hex(0xdccbb0), hex(0x5a3f2c), .75f * belly), hex(0x5b4331), back); if (r.x > .10f) q.up = mix(q.up, hex(0x6b4b34), smoothstep(-.6f, .0f, si)); if (r.x > .172f) q.up = r.x > .18f ? hex(0x2b2a2b) : hex(0x857746); }
        else { q.up = form == GULL ? r.x < .07f && r.x > -.11f ? mix(hex(0xe8eaea), hex(0xa9b0b7), back) : hex(0xe8eaea) : mix(hex(0xcac0b2), hex(0x9b8d7d), back * (.6f + .4f * std::sin(k * 3.f + i * 5.f))); if (r.x > .165f) q.up = form == GULL ? r.x > .185f && r.x < .20f ? hex(0x2a2622) : hex(0xd0a836) : hex(0x5a4640); }
        q.dn = q.up; return q; };
    for (size_t i = 0; i + 1 < R.size(); i++) for (int k = 0; k < 14; k++) quad(skin(i, k), skin(i + 1, k), skin(i + 1, k + 1), skin(i, k + 1));
}
struct { SoarArt::Prog p, sh; GLuint vao = 0, row = 0; int first[FORMS + 1] = {0}; bool on = false; } G;
}
void soarBuild(const World& w, const Bvh& col) { if (!getenv("NOBIRDS")) S.w = &w, S.col = &col; }
void soarShow(int form, vec3 p, float yaw, float bank, float beat) { if (form < 0) { gShown.clear(); return; } Soarer b; b.form = std::min(form, 2); b.size = 1; b.p = b.p0 = p; b.yaw = yaw; b.bank = bank; b.beats = beat != 0; b.flap = b.beats; b.beat = beat; const bool h = form == HAWK; S.pose(b, 0, h ? .13f : .20f, h ? .10f : -.06f, h ? .42f : .50f, h ? .40f : .48f, 0); gShown.push_back(b); }
void soarStep(const Moment& m, vec3 eye, float dt, bool alive) { S.run(m, eye, dt, alive); }
void soarStill() { for (auto& b : S.all) { b.p0 = b.p; b.q0 = b.q; b.w[2] = b.w[0]; b.w[3] = b.w[1]; } }
void soarFresh() { S.fresh(); }
void soarList(const Moment& m) { const Sky was = S; fprintf(stderr, "  hawks of the day:"); for (int64_t q = 52; q < 101; q++) if (S.visit(m, q)) fprintf(stderr, " %d:%02d at %.0f %.0f;", int(q / 6), int(q % 6) * 10, S.hub.x, S.hub.y); fprintf(stderr, "\n"); S = was; for (auto& b : S.all) fprintf(stderr, "  %s at %.1f %.1f %.1f\n", b.form == HAWK ? "hawk" : b.form == GULL ? "gull" : "young gull", b.p.x, b.p.y, b.p.z); }
void soarLoad(Renderer& R) {
    if (getenv("NOBIRDS")) return; G.p = SoarArt::build(R, ""); G.sh = SoarArt::build(R, "#define SHADOW\n"); std::vector<Corner> v; for (int f = 0; f < FORMS; f++) { G.first[f] = int(v.size()); model(f, v); } G.first[FORMS] = int(v.size()); GLuint b; glGenVertexArrays(1, &G.vao); glBindVertexArray(G.vao); glGenBuffers(1, &b); glBindBuffer(GL_ARRAY_BUFFER, b); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(v.size() * sizeof(Corner)), v.data(), GL_STATIC_DRAW);
    const int n[4] = {4, 3, 3, 3}; for (int k = 0, o = 0; k < 4; o += n[k++] * 4) { glEnableVertexAttribArray(GLuint(k)); glVertexAttribPointer(GLuint(k), n[k], GL_FLOAT, 0, sizeof(Corner), (void*)size_t(o)); } glGenBuffers(1, &G.row); glBindBuffer(GL_ARRAY_BUFFER, G.row); for (GLuint k = 4; k < 9; k++) { glEnableVertexAttribArray(k); glVertexAttribDivisor(k, 1); } glBindVertexArray(0); G.on = true;
}
void soarCast(const mat4& m, int map) {      // the shadow of a hawk slips over the lawn near by; gulls are too far
    if (!G.on || map > 1) return; for (auto* l : {&S.all, &gShown}) for (auto& b : *l) { if (b.form != HAWK || !b.shown) continue; const vec4 q = m * vec4{b.p.x, b.p.y, b.p.z, 1}; if (std::fabs(q.x) > 1.1f || std::fabs(q.y) > 1.1f || std::fabs(q.z) > 1) continue; AnimalWatch watch; const Winged w{b.p, b.size, b.q, b.p0, 0, b.q0, {b.w[0], b.w[1], b.w[2], b.w[3]}};
        glUseProgram(G.sh.id); glUniformMatrix4fv(G.sh.u("uLVP"), 1, 0, m.m); glBindVertexArray(G.vao); glBindBuffer(GL_ARRAY_BUFFER, G.row); glBufferData(GL_ARRAY_BUFFER, sizeof w, &w, GL_STREAM_DRAW); for (int k = 0; k < 5; k++) glVertexAttribPointer(GLuint(4 + k), 4, GL_FLOAT, 0, sizeof(Winged), (void*)(size_t(k) * 16)); glDisable(GL_CULL_FACE); const int c = G.first[HAWK + 1] - G.first[HAWK]; glDrawArraysInstanced(GL_TRIANGLES, G.first[HAWK], c, 1); glEnable(GL_CULL_FACE); glBindVertexArray(0); gMeter.draws++; gMeter.tris += c / 3; }
}
void soarSee(Renderer& R, const Camera& cam, const vec4 pl[6]) {
    if (!G.on || (S.all.empty() && gShown.empty())) return; const float k = float(R.H) / (2 * std::tan(cam.fov * PI / 360)); std::vector<Winged> rows; int to[FORMS + 1] = {0};
    for (int f = 0; f < FORMS; f++) { for (auto* l : {&S.all, &gShown}) for (auto& b : *l) { if (b.form != f || !b.shown || 1.2f * k < .9f * length(b.p - cam.p)) continue; bool in = true; for (int q = 0; q < 6; q++) in &= pl[q].x * b.p.x + pl[q].y * b.p.y + pl[q].z * b.p.z + pl[q].w > -.9f * length(vec3{pl[q].x, pl[q].y, pl[q].z}); if (in) rows.push_back({b.p, b.size, b.q, b.p0, 0, b.q0, {b.w[0], b.w[1], b.w[2], b.w[3]}}); } to[f + 1] = int(rows.size()); }
    if (rows.empty()) return; AnimalWatch watch; glUseProgram(G.p.id); glBindVertexArray(G.vao); glBindBuffer(GL_ARRAY_BUFFER, G.row); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(rows.size() * sizeof(Winged)), rows.data(), GL_STREAM_DRAW); glDisable(GL_CULL_FACE);
    for (int f = 0; f < FORMS; f++) { const int n = to[f + 1] - to[f], c = G.first[f + 1] - G.first[f]; if (!n) continue; for (int q = 0; q < 5; q++) glVertexAttribPointer(GLuint(4 + q), 4, GL_FLOAT, 0, sizeof(Winged), (void*)(size_t(to[f]) * sizeof(Winged) + size_t(q) * 16)); glDrawArraysInstanced(GL_TRIANGLES, G.first[f], c, n); gMeter.draws++; gMeter.tris += c / 3 * n; R.stats[1]++; R.stats[2] += c / 3 * n; }
    glEnable(GL_CULL_FACE); glBindVertexArray(0);
}
void soarArk(Ark& a, const World& w, const Bvh& col) { if (!a.out) S.w = &w, S.col = &col; }
