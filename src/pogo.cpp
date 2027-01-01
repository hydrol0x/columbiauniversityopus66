#include "pogo.h"
#include "player.h"
#include "ring.h"
#include "sound.h"
#include "things.h"
namespace pogo {
using gear::Turn;
namespace {
constexpr float H = 1 / 480.f, G = 9.81f, PEG = .335f /* soles over the tip, spring at rest */, WAY = .150f /* the spring gives at most */, STIFF = 640 /* for a kilogram of the rider: 1/s² */;
struct State { vec3 p /* the tip */, v; float yaw = 0, lean = 0, tilt = 0 /* forward, to the right */, press = 0, knees = 0, best = 0; bool ground = true; int mat = M_SIDEWALK; } b, was; bool isOn = false; int model_ = -1; float lag = 0, bump = 0; int hops = 0;
void build(gear::Kit& k) {
    using gear::Skin; const Skin paint{{.52f, .018f, .014f}, .30f, 0}, steel{{.58f, .57f, .55f}, .22f, 1}, worn{{.30f, .29f, .28f}, .45f, 1}, rubber{{.018f, .018f, .019f}, .78f, 0}, foam{{.030f, .030f, .033f}, .92f, 0, 4}, white{{.75f, .73f, .68f}, .45f, 0}, bolt{{.45f, .44f, .43f}, .35f, 1};
    k.part = 1; k.skin = rubber; k.lathe({0, 0, 0}, {0, 0, 1}, {{.0f, 0}, {.0245f, .0005f}, {.0275f, .004f}, {.0275f, .012f}, {.0255f, .014f}, {.0255f, .020f}, {.0265f, .022f}, {.0230f, .040f}, {.0190f, .052f}, {.0165f, .053f}}, 32); k.skin = steel; k.rod({0, 0, .05f}, {0, 0, .52f}, .0140f, .0140f, 28); k.skin = bolt; k.lathe({0, 0, .053f}, {0, 0, 1}, {{.0215f, 0}, {.0215f, .003f}, {.0142f, .0035f}}, 28);      // piston with its foot
    { std::vector<vec3> c; const int N = 12 * 18; for (int i = 0; i <= N; i++) { const float t = i / float(N), a = t * 12 * 2 * PI; c.push_back({std::cos(a) * .0225f, std::sin(a) * .0225f, .058f + t * .150f}); } k.part = 2; k.skin = worn; k.tube(c, .0026f, 7); }      // outer spring under the tube: part 2 is squeezed by whoever draws it
    k.part = 0; k.skin = paint; k.rod({0, 0, .215f}, {0, 0, 1.265f}, .0232f, .0232f, 36); k.skin = steel; k.lathe({0, 0, .205f}, {0, 0, 1}, {{.0150f, 0}, {.0275f, .001f}, {.0275f, .026f}, {.0236f, .028f}}, 36); k.lathe({0, 0, 1.210f}, {0, 0, 1}, {{.0236f, 0}, {.0262f, .001f}, {.0262f, .030f}, {.0236f, .031f}}, 36);
    k.skin = white; for (float z : {.62f, .636f, .652f}) k.lathe({0, 0, z}, {0, 0, 1}, {{.0234f, 0}, {.0235f, .0003f}, {.0235f, .0077f}, {.0234f, .008f}}, 36);      // three rings of tape
    for (float s : {1.f, -1.f}) {      // pegs of folded sheet with rubber on them, handles with foam
        k.skin = paint; k.box({0, s * .078f, PEG - .0125f}, {.033f, .058f, .0022f}, .001f); k.box({.031f, s * .078f, PEG - .021f}, {.0018f, .058f, .0095f}); k.box({-.031f, s * .078f, PEG - .021f}, {.0018f, .058f, .0095f}); k.rod({0, s * .020f, PEG - .055f}, {0, s * .105f, PEG - .016f}, .0065f, .0065f, 12); k.skin = rubber; k.box({0, s * .082f, PEG - .0062f}, {.030f, .050f, .0040f}, .0015f); for (int i = 0; i < 8; i++) k.box({0, s * (.040f + i * .012f), PEG - .0012f}, {.028f, .0030f, .0012f}, .0008f); k.skin = bolt; k.lathe({.0232f, 0, PEG - .02f}, {1, 0, 0}, {{.0068f, 0}, {.0068f, .004f}, {0, .0045f}}, 6);
        k.skin = steel; k.rod({0, 0, 1.255f}, {-.010f, s * .165f, 1.275f}, .0112f, .0112f, 18); k.skin = foam; k.rod({-.0032f, s * .052f, 1.2613f}, {-.0100f, s * .165f, 1.275f}, .0170f, .0170f, 24); k.skin = rubber; k.lathe({-.0100f, s * .165f, 1.275f}, normalize(vec3{-.06f, s * 1.f, .12f}), {{.0172f, -.004f}, {.0182f, -.001f}, {.0160f, .004f}, {0, .0055f}}, 24);
    } k.skin = rubber; k.lathe({0, 0, 1.263f}, {0, 0, 1}, {{.0236f, 0}, {.0240f, .004f}, {.0180f, .009f}, {0, .011f}}, 28);
}
bool under(const Player& me, vec3 p, float up, float down, float& z, int* mat = nullptr) { Bvh::Hit h; if (!me.col.trace({p.x, p.y, p.z + up}, {0, 0, -1}, up + down, h) || std::fabs(h.n.z) < .5f) return false; z = p.z + up - h.t; if (mat && h.id < M_COUNT) *mat = int(h.id); return true; }
void tick(const Player& me, const Keys& k) {
    const vec3 f{std::cos(b.yaw), std::sin(b.yaw), 0}, r{f.y, -f.x, 0}; const float want = clampf(k.ahead, -1, 1) * .20f, wantA = clampf(k.aside, -1, 1) * .16f, q = 1 - std::exp(-H / .16f); b.lean += (want - b.lean) * q; b.tilt += (wantA - b.tilt) * q; const vec3 to = f * b.lean + r * b.tilt;
    if (b.ground) {      // the tip stands, the rider goes down and up again on the spring; pressing the knees at the right moment gives the height back that the spring lost
        const float x = b.press, a = STIFF * x - G - 1.1f * b.v.z; b.v.z += a * H; b.press -= b.v.z * H; b.best = std::max(b.best, x); if (b.press > WAY) { b.press = WAY; if (b.v.z < 0) { b.v.z = 0; } }
        const float v2 = b.v.z; if (b.press <= 0 && v2 > 0) { const float up = k.high ? 3.35f : 2.05f; b.v.z = mixf(std::max(v2, 1.2f), up, .85f); if (b.mat == M_LAWN || b.mat == M_SOIL) b.v.z *= .8f; const vec3 go = to * (b.v.z * 1.35f); b.v.x = mixf(b.v.x, go.x * 2.6f, .75f); b.v.y = mixf(b.v.y, go.y * 2.6f, .75f); b.ground = false; b.press = 0; b.p.z += .004f; hops++; soundHit("spring", .55f + (k.high ? .35f : 0.f), k.high ? .90f : 1.05f); }
    } else {
        b.v.z -= G * H; vec3 d{b.v.x * H, b.v.y * H, 0}; const float l = length(d); if (l > 1e-7f) { const vec3 n = me.slide(b.p + vec3{0, 0, .05f}, d), go{n.x - b.p.x, n.y - b.p.y, 0}; if (dot(go, d) < l * l * .5f) { b.v.x *= -.25f; b.v.y *= -.25f; } b.p.x = n.x; b.p.y = n.y; }
        float top = me.ceilingOver(b.p); if (b.v.z > 0 && top - b.p.z < 2.25f) b.v.z = 0; b.p.z += b.v.z * H; float z; if (b.v.z < 0 && under(me, b.p, .30f, .004f, z, &b.mat)) { b.p.z = z; b.ground = true; b.best = 0; bump = -b.v.z; b.press = .001f; b.v.x *= .35f; b.v.y *= .35f; soundHit("clack", std::min(.5f, .10f + bump * .09f), .62f); }
    }
    const float bend = b.ground ? b.press / WAY : smoothstep(.5f, 2.6f, std::fabs(b.v.z)) * .35f; b.knees += (bend - b.knees) * (1 - std::exp(-H / .035f));
}
Turn turned(const State& s) { return gear::facing(s.yaw, -s.lean * 1.05f, s.tilt * 1.05f); }
gear::Draw drawn(const State& a, const State& z) { gear::Draw d; d.model = model(); const auto body = [](const State& s) { const Turn t = turned(s); return gear::Frame{t, s.p - t.z * s.press}; }; d.now = body(a); d.was = body(z); d.slid[1] = {0, 0, a.press}; d.slidWas[1] = {0, 0, z.press}; const auto squeeze = [](const State& s, Turn& t, vec3& o) { const float k = 1 - s.press / .150f * .93f; t.z = {0, 0, k}; o = {0, 0, .208f * (1 - k)}; }; squeeze(a, d.part[2], d.slid[2]); squeeze(z, d.partWas[2], d.slidWas[2]); return d; }
}
int model() { if (model_ < 0) model_ = gear::model(build); return model_; } bool on() { return isOn; }
void begin() { static bool once = false; if (once) return; once = true; model(); ring::row(things::wheel(), {"Pogo stick", "W A S D  Lean      Space  Hop higher      E  Get off|Left stick  Lean      {A}  Hop higher      {X}  Get off", [](ring::Pen& p) { things::draw(p, things::POGO); }, {}, nullptr}); }
void start(Player& me, float yaw) { b = State(); b.p = me.s.feet; b.yaw = yaw; b.press = .02f; b.v = {0, 0, -.9f}; was = b; isOn = true; lag = bump = 0; hops = 0; } void end() { isOn = false; }
void step(Player& me, const Keys& k, float yaw, float pitch, float dt) {
    if (!isOn) return; was = b; bump = 0; lag += dt; b.yaw = yaw; int n = 0; while (lag >= H && n++ < 80) { tick(me, k); lag -= H; } if (n >= 80) lag = 0;
    const gear::Frame f = drawn(b, b).now; Rider& r = me.s.ride; r = Rider(); r.on = r.grip = true; r.face = b.yaw; for (int s = 0; s < 2; s++) { const float g = s ? -1.f : 1.f; r.sole[s] = f.p + f.t * vec3{.045f, g * .088f, PEG}; r.toe[s] = b.yaw + g * .14f; r.hand[s] = f.p + f.t * vec3{-.004f, g * .112f, 1.270f}; r.arms[s] = .2f; } r.hip = f.p + f.t * vec3{-.135f - .10f * b.knees, 0, .9f}; r.bend = .07f + .20f * b.knees; r.fore = .10f + .22f * b.knees + b.lean * .4f; r.side = -b.tilt;
    const float top = PEG - b.press; me.carry(b.p + vec3{0, 0, top}, {b.v.x, b.v.y, b.ground ? 0 : b.v.z}, b.ground, 0, yaw, pitch, dt); if (b.ground) me.s.mat = b.mat;
}
void show() { if (isOn) gear::gGear.push_back(drawn(b, was)); }
void place(vec3 p, Turn t) { gear::Draw d; d.model = model(); d.now = d.was = {t, p}; gear::gGear.push_back(d); }
int test() {
    Player me; std::vector<vec3> q; std::vector<uint32_t> id; const auto quad = [&](vec3 a, vec3 c, vec3 d, vec3 e) { for (vec3 p : {a, c, d, a, d, e}) q.push_back(p); id.push_back(M_SIDEWALK); id.push_back(M_SIDEWALK); }; quad({-60, -60, 0}, {5, -60, 0}, {5, 60, 0}, {-60, 60, 0}); quad({5, -60, -1}, {60, -60, -1}, {60, 60, -1}, {5, 60, -1}); quad({5, -60, 0}, {5, -60, -1}, {5, 60, -1}, {5, 60, 0}); quad({12, -60, -1}, {12, 60, -1}, {12, 60, 5}, {12, -60, 5}); me.col.build(q, id);
    int bad = 0; float top = 0; const auto run = [&](Keys k, float t) { top = -9; for (float u = 0; u < t; u += 1 / 60.f) { step(me, k, 0, 0, 1 / 60.f); top = std::max(top, b.p.z); } }; const auto want = [&](bool ok, const char* n) { if (!ok) { bad++; printf("pogo: %s: at %.2f %.2f %.2f, highest %.2f, %.2f m/s up, %d hops\n", n, b.p.x, b.p.y, b.p.z, top, b.v.z, hops); } };
    me.s.feet = {-20, 0, 0}; start(me, 0); run({}, 5); want(hops > 6 && hops < 16 && top > .12f && top < .32f && std::fabs(b.p.x + 20) < .05f, "hops where it is"); run({0, 0, true}, 3); want(top > .40f && top < .75f, "hops high"); const float x0 = b.p.x; run({1, 0, false}, 5); want(b.p.x > x0 + 3 && b.p.x < x0 + 14, "hops ahead"); run({}, 2); const float x1 = b.p.x; run({}, 2); want(std::fabs(b.p.x - x1) < .3f, "stays again"); run({0, 1, false}, 3); want(b.p.y < -1, "to the right"); me.s.feet = {4, 0, 0}; start(me, 0); run({1, 0, false}, 9); want(b.p.x < 12 && b.p.x > 6 && b.p.z < -.3f, "down a step, up to a wall"); end(); me.s.ride = {}; printf("pogo: %d of 6 failed\n", bad); return bad;
}
}
