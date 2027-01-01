#include "washer.h"
#include "player.h"
#include "render.h"
#include "ring.h"
#include "sound.h"
#include "things.h"
#include "washed.h"
namespace washer {
using gear::Turn;
namespace {
constexpr float NOZZLE = .775f, REACH = 6, FAN = .22f /* tangent of half its spread */; constexpr int RAYS = 13;
struct Ray { bool hit = false; vec3 p, n; }; struct Drip { vec3 p, n; float left = 0, v = 0; };
struct { bool on = false, fire = false; gear::Frame at, was; float push = 0, pushWas = 0, yaw = 0, pitch = 0, far = 2, back = 0; bool fresh = true; Ray ray[RAYS]; vec3 mid, midN; bool lands = false; std::vector<Drip> drip; Rng rng{77}; } W; int model_ = -1, spray_ = -1, splash_ = -1;
void build(gear::Kit& k) {      // x along the lance, 0 at the grip
    using gear::Skin; const Skin shell{{.030f, .031f, .034f}, .46f, 0}, lime{{.46f, .13f, .008f}, .38f, 0}, soft{{.016f, .016f, .017f}, .82f, 0, 4}, steel{{.27f, .27f, .265f}, .36f, 1}, brass{{.62f, .44f, .18f}, .30f, 1}, pale{{.52f, .55f, .57f}, .22f, 0}, label{{.62f, .61f, .58f}, .45f, 0};
    const Turn side{{1, 0, 0}, {0, 0, 1}, {0, -1, 0}}; const auto slab = [&](std::vector<vec2> o, float w, float b) { k.at = {side, {0, 0, 0}}; k.plate(o, -w, w, b); k.at = {}; };      // a shape seen from the side
    k.skin = shell; slab({{-.105f, .030f}, {-.090f, .012f}, {.120f, .006f}, {.172f, .022f}, {.180f, .050f}, {.168f, .080f}, {.080f, .100f}, {-.060f, .102f}, {-.098f, .084f}, {-.110f, .056f}}, .036f, .010f);      // the housing with motor and pump
    k.skin = lime; slab({{-.082f, .044f}, {.090f, .040f}, {.120f, .052f}, {.100f, .070f}, {-.070f, .074f}, {-.090f, .060f}}, .0385f, .002f); k.skin = label; k.box({.012f, .0388f, .0575f}, {.040f, .0006f, .0060f}); k.box({.012f, -.0388f, .0575f}, {.040f, .0006f, .0060f});
    k.skin = shell; for (int s = -1; s < 2; s += 2) for (int i = 0; i < 6; i++) k.box({.112f + i * .0075f, s * .0355f, .083f - i * .0022f}, {.0020f, .0016f, .0075f}, .0006f);      // slots for the motor's air
    k.skin = shell; slab({{-.052f, -.125f}, {.006f, -.120f}, {.014f, -.060f}, {.022f, .012f}, {-.040f, .016f}, {-.048f, -.050f}}, .0165f, .006f); k.skin = soft; slab({{-.055f, -.112f}, {-.030f, -.112f}, {-.026f, -.050f}, {-.018f, .004f}, {-.043f, .006f}, {-.051f, -.052f}}, .0150f, .006f);      // the grip, rubber behind
    k.skin = lime; k.part = 1; slab({{.014f, -.052f}, {.026f, -.050f}, {.031f, -.020f}, {.030f, .004f}, {.018f, .004f}, {.020f, -.022f}}, .0070f, .002f); k.part = 0;      // the trigger
    k.skin = shell; k.box({-.024f, 0, -.146f}, {.050f, .036f, .021f}, .007f); k.skin = soft; k.box({-.024f, 0, -.176f}, {.052f, .037f, .010f}, .006f); k.skin = lime; k.box({.0262f, 0, -.146f}, {.0012f, .012f, .006f}); { const Skin lamp{{.10f, .75f, .16f}, .4f, 0, 5}; k.skin = lamp; for (int i = 0; i < 3; i++) k.box({-.0745f, -.012f + i * .012f, -.146f}, {.0012f, .003f, .002f}); }      // the battery and its three lights
    k.skin = pale; k.lathe({.118f, 0, -.012f}, {0, 0, -1}, {{.0205f, 0}, {.0205f, .012f}, {.034f, .034f}, {.0405f, .055f}, {.0405f, .172f}, {.036f, .186f}, {.0f, .182f}}, 36); k.skin = lime; k.lathe({.118f, 0, .010f}, {0, 0, -1}, {{.0f, 0}, {.0245f, .001f}, {.0245f, .024f}, {.0215f, .026f}}, 28);      // the bottle and its cap
    k.skin = steel; k.rod({.172f, 0, .050f}, {.735f, 0, .050f}, .0088f, .0088f, 24); k.skin = soft; k.lathe({.300f, 0, .050f}, {1, 0, 0}, {{.0090f, 0}, {.0175f, .004f}, {.0185f, .020f}, {.0168f, .070f}, {.0185f, .125f}, {.0172f, .140f}, {.0090f, .144f}}, 28); k.skin = shell; k.lathe({.180f, 0, .050f}, {1, 0, 0}, {{.0225f, 0}, {.0225f, .010f}, {.0135f, .034f}, {.0090f, .036f}}, 28);
    k.skin = brass; k.lathe({.722f, 0, .050f}, {1, 0, 0}, {{.0090f, 0}, {.0125f, .001f}, {.0125f, .013f}, {.0100f, .015f}}, 6); k.skin = lime; k.lathe({.737f, 0, .050f}, {1, 0, 0}, {{.0095f, 0}, {.0130f, .003f}, {.0130f, .028f}, {.0105f, .037f}, {.0030f, .038f}}, 24); k.skin = shell; k.box({.7745f, 0, .050f}, {.0014f, .0082f, .0012f});
}
void buildSpray(gear::Kit& k) {      // the fan: sheets that start in the slit; the picture on them is made of streaks that run (gear.frag, kind 6)
    k.skin = {{.80f, .84f, .88f}, .30f, 0, 6}; const float L = REACH; for (int i = -1; i <= 1; i++) { const float up = i * .012f * L, y = FAN * L * 1.05f; const vec3 a{0, .004f, 0}, b{0, -.004f, 0}, c{L, -y, up}, d{L, y, up}; for (int q = 0; q < 24; q++) { const float t0 = q / 24.f, t1 = (q + 1) / 24.f; const auto at = [&](float t, float s) { return a * (1 - t) * (1 - s) + b * (1 - t) * s + d * t * (1 - s) + c * t * s; }; k.quad(at(t0, 0), at(t0, 1), at(t1, 1), at(t1, 0)); } }
}
void buildSplash(gear::Kit& k) { k.skin = {{.82f, .85f, .88f}, .5f, 0, 7}; for (int i = 0; i < 5; i++) { const float a = i * PI / 5, c = std::cos(a) * .5f, s = std::sin(a) * .5f; k.quad({-c, -s, -.05f}, {c, s, -.05f}, {c, s, .45f}, {-c, -s, .45f}); } for (float z : {.03f, .09f}) k.quad({-.5f, -.5f, z}, {.5f, -.5f, z}, {.5f, .5f, z}, {-.5f, .5f, z}); }      // what flies up where it lands: 1 m across, made smaller by whoever draws it
bool stoneLike(int m) { return m != M_LAWN && m != M_SOIL && m != M_LEAF && m != M_HEDGE && m != M_WATER; }
}
int model() { if (model_ < 0) { model_ = gear::model(build); spray_ = gear::model(buildSpray); splash_ = gear::model(buildSplash); } return model_; } bool on() { return W.on; }
void begin() { static bool once = false; if (once) return; once = true; model(); ring::row(things::wheel(), {"Pressure washer", "Left mouse button  Spray (hold)|{RT}  Spray (hold)", [](ring::Pen& p) { things::draw(p, things::WASHER); }, {}, nullptr}); }
void start() { W.on = true; W.fresh = true; W.fire = false; W.push = W.pushWas = 0; } void end() { W.on = W.fire = false; W.push = 0; soundLoop("jet", 0, 1, 0); }
void step(Player& me, const Camera& view, bool fire, float dt) {
    dt = clampf(dt, 1e-4f, .05f); for (auto& d : W.drip) {      // what runs down a wall
        if (d.left <= 0) continue; d.left -= dt; d.v += (clampf(d.left * .10f, .02f, .16f) - d.v) * .2f; const vec3 to = d.p - vec3{0, 0, d.v * dt}; Bvh::Hit h; if (!me.col.trace(to + d.n * .03f, d.n * -1.f, .06f, h) || dot(h.n, d.n) * (dot(h.n, d.n) < 0 ? -1 : 1) < .8f) { d.left = 0; continue; } washed::wash(d.p, to, d.n, .006f + .004f * W.rng.f(), 0, .75f); d.p = to; }
    if (!W.on) { me.s.holds = false; return; } if (me.s.flying || me.seated()) { end(); me.s.holds = false; return; }
    const vec3 eye = me.s.first ? view.p : me.s.feet + vec3{0, 0, 1.62f - .55f * me.s.crouch}; const vec3 dir{std::cos(view.yaw) * std::cos(view.pitch), std::sin(view.yaw) * std::cos(view.pitch), std::sin(view.pitch)}; Bvh::Hit h; const float far = me.col.trace(me.s.first ? eye : view.p, dir, REACH + 4, h) ? h.t - (me.s.first ? 0 : length(eye - view.p)) : REACH; W.far += (clampf(far, .5f, REACH) - W.far) * (W.fresh ? 1 : 1 - std::exp(-dt * 14));
    // the lance follows the eyes with a little delay, sways with the steps and is pulled back before a wall
    const float q = W.fresh ? 1 : 1 - std::exp(-dt * 20); W.yaw += std::remainder(view.yaw - W.yaw, 2 * PI) * q; W.pitch += (view.pitch - W.pitch) * q; W.back += (clampf(1.28f - W.far, 0, .46f) - W.back) * q; const Turn v = gear::facing(W.yaw, W.pitch); const float go = std::min(1.f, me.s.speed / 1.4f), sw = std::sin(me.s.phase * 2 * PI) * go, bob = std::fabs(std::cos(me.s.phase * 2 * PI)) * go;
    W.was = W.at; W.pushWas = W.push; const float low = smoothstep(.2f, 1.1f, W.pitch); vec3 grip = eye + v * vec3{.235f - W.back, -.170f + .008f * sw, -.285f - .05f * low + .010f * bob}; const vec3 aim = eye + v * vec3{std::max(W.far, 1.3f), 0, 0}; const float kick = W.push * .0016f * (W.rng.f() - .5f); const vec3 x = normalize(aim + v.z * kick * 6 - (grip + v.z * .05f)), y = normalize(cross(vec3{-std::cos(W.yaw) * std::sin(W.pitch), -std::sin(W.yaw) * std::sin(W.pitch), std::cos(W.pitch)}, x)); W.at = {{x, y, cross(x, y)}, grip}; if (W.fresh) W.was = W.at; W.fresh = false;
    me.s.holds = true; me.s.hold[0] = W.at.p + W.at.t * vec3{.345f, .012f, .022f}; me.s.hold[1] = W.at.p + W.at.t * vec3{-.020f, 0, -.055f}; W.fire = fire; W.push += ((fire ? 1.f : 0.f) - W.push) * (1 - std::exp(-dt * (fire ? 16 : 11))); soundLoop("jet", W.push > .01f ? W.push * .9f : 0, .97f + .06f * W.push, 5200 + 5200 * smoothstep(5, 1, W.far));
    W.lands = false; if (W.push < .5f) { for (auto& r : W.ray) r.hit = false; return; } const vec3 from = W.at.p + W.at.t * vec3{NOZZLE, 0, .050f}; int n = 0; vec3 mid{}, mn{};
    for (int i = 0; i < RAYS; i++) {
        Ray& r = W.ray[i]; const float a = (i / float(RAYS - 1) * 2 - 1) * FAN; const vec3 d = normalize(W.at.t.x + W.at.t.y * a); Bvh::Hit t; if (!me.col.trace(from, d, REACH, t)) { r.hit = false; continue; } const vec3 p = from + d * t.t; vec3 nn = t.n; if (dot(nn, d) > 0) nn = nn * -1.f; const bool stone = t.id < M_COUNT && stoneLike(int(t.id)); const float wide = FAN * t.t / (RAYS - 1) * 1.25f, strong = clampf(1.12f - t.t * .17f, .25f, 1) * clampf(-dot(nn, d) * 1.8f, .3f, 1);
        const bool joined = r.hit && length(p - r.p) < .60f && dot(r.n, nn) > .9f && std::fabs(dot(p - r.p, nn)) < .02f; washed::wash(joined ? r.p : p, p, nn, std::max(.010f, wide) * (.9f + .25f * W.rng.f()), stone ? strong : 0, .95f); if ((i & 3) == 1) { const vec3 off = normalize(vec3{W.rng.f() - .5f, W.rng.f() - .5f, W.rng.f() - .5f}) * (.03f + .16f * W.rng.f() * W.rng.f()); const vec3 at = p + off - nn * dot(off, nn); washed::wash(at, at, nn, .006f + .030f * W.rng.f(), 0, .8f); }      // spray beside the strip
        if (std::fabs(nn.z) < .4f && W.rng.f() < dt * 1.1f) { if (W.drip.size() < 40) W.drip.push_back({p, nn, 1.5f + 3.5f * W.rng.f(), .1f}); else for (auto& q2 : W.drip) if (q2.left <= 0) { q2 = {p, nn, 1.5f + 3.5f * W.rng.f(), .1f}; break; } }
        r = {true, p, nn}; mid = mid + p; mn = mn + nn; n++;
    }
    if (n) { W.lands = true; W.mid = mid * (1.f / n); W.midN = length(mn) > .1f ? normalize(mn) : vec3{0, 0, 1}; }
}
void show() {
    if (!W.on) return; gear::Draw d; d.model = model(); d.now = W.at; d.was = W.was; d.part[1] = gear::about({0, 1, 0}, .22f * W.push); d.partWas[1] = gear::about({0, 1, 0}, .22f * W.pushWas); d.pivot[1] = {.022f, 0, .004f}; gear::gGear.push_back(d); if (W.push < .15f) return;
    gear::Draw s; s.model = spray_; s.now = {W.at.t, W.at.p + W.at.t * vec3{NOZZLE, 0, .050f}}; s.was = {W.was.t, W.was.p + W.was.t * vec3{NOZZLE, 0, .050f}}; s.spin = W.push; gear::gGear.push_back(s);
    if (W.lands) { gear::Draw m; m.model = splash_; const float far = length(W.mid - s.now.p), wide = std::max(.16f, FAN * far * 2.3f); vec3 z = W.midN, x = W.at.t.y - z * dot(W.at.t.y, z); x = length(x) > .1f ? normalize(x) : normalize(cross(z, vec3{.3f, .8f, .5f})); const vec3 y = cross(z, x); m.now = m.was = {{x * wide, y * (.10f + .05f * far), z * (.22f + .05f * far)}, W.mid}; m.spin = W.push; gear::gGear.push_back(m); }
}
void place(vec3 p, Turn t, bool water) { gear::Draw d; d.model = model(); d.now = d.was = {t, p}; gear::gGear.push_back(d); if (water) { d.model = spray_; d.spin = 1; d.now = d.was = {t, p + t * vec3{NOZZLE, 0, .050f}}; gear::gGear.push_back(d); } }
int test() {      // sweeps a wall and a floor without a picture: does the water land, and does the lance stay out of the wall?
    Player me; std::vector<vec3> q; std::vector<uint32_t> id; const auto quad = [&](vec3 a, vec3 c, vec3 d, vec3 e) { for (vec3 p : {a, c, d, a, d, e}) q.push_back(p); id.push_back(M_SIDEWALK); id.push_back(M_SIDEWALK); }; quad({-20, -20, 0}, {20, -20, 0}, {20, 20, 0}, {-20, 20, 0}); quad({3, -20, 0}, {3, 20, 0}, {3, 20, 6}, {3, -20, 6}); me.col.build(q, id); int bad = 0; const auto want = [&](bool ok, const char* n) { if (!ok) { bad++; printf("washer: %s\n", n); } };
    Camera c{}; me.s.first = true; const auto run = [&](float x, float yaw, float pitch, bool fire, int n) { me.s.feet = {x, 0, 0}; c.p = {x, 0, 1.65f}; c.yaw = yaw; c.pitch = pitch; for (int i = 0; i < n; i++) step(me, c, fire, 1 / 60.f); }; start(); run(0, 0, 0, true, 60); want(W.lands && std::fabs(W.mid.x - 3) < .01f, "does not reach the wall"); run(0, 0, -.9f, true, 60); want(W.lands && std::fabs(W.mid.z) < .01f, "does not reach the floor"); run(0, PI, .2f, true, 60); want(!W.lands, "lands in the air"); run(2.4f, 0, 0, false, 60); want(W.at.p.x + W.at.t.x.x * NOZZLE < 3.02f, "stands in the wall"); want(W.push < .02f, "goes on without the finger"); end(); washed::forget(); printf("washer: %d of 5 failed\n", bad); return bad;
}
}
