#include "snowball.h"
#include <cstdio>
#include "moment.h"
#include "player.h"
#include "prints.h"
#include "render.h"
#include "ring.h"
#include "sound.h"
#include "things.h"
namespace snowball {
using gear::Turn;
namespace {
constexpr float R = .042f, G = 9.81f, SLOWEST = 7, FASTEST = 21 /* m/s: a child's toss, a good throw */;
struct Ball { vec3 p, was, v; Turn t, tw; vec3 axis{0, 1, 0}; float age = 0; bool on = false; }; struct Bit { vec3 p, was, v, n; float size = 1, age = 0, life = 0; bool on = false, rest = false; int kind = 0; Turn t, tw; vec3 axis; };
struct { bool on = false, held = false, fresh = true, dry = false; float wind = 0 /* 0..1 how far the arm is drawn back */, power = 0, next = 0 /* until the next one is made */, thrown = 9; gear::Frame at, was; Ball fly[6]; Bit bit[90]; Rng rng{41}; int hits = 0; vec3 last; } W; int model_ = -1, lump_ = -1, puff_ = -1;
float h3(int a, int b, int c) { uint32_t n = uint32_t(a) * 374761393u + uint32_t(b) * 668265263u + uint32_t(c) * 2147483647u; n = (n ^ (n >> 13)) * 1274126177u; return float((n ^ (n >> 16)) & 0xffff) / 65535.f; }
float vn(vec3 p) { const float x = std::floor(p.x), y = std::floor(p.y), z = std::floor(p.z); float u = p.x - x, v = p.y - y, w = p.z - z; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w); const auto a = [&](int i, int j, int k) { return h3(int(x) + i, int(y) + j, int(z) + k); }; return mixf(mixf(mixf(a(0, 0, 0), a(1, 0, 0), u), mixf(a(0, 1, 0), a(1, 1, 0), u), v), mixf(mixf(a(0, 0, 1), a(1, 0, 1), u), mixf(a(0, 1, 1), a(1, 1, 1), u), v), w); }
// pressed by hand: nearly round, with flats where the palms were, and grains that stand out
void lump(gear::Kit& k, float r, int n, float rough, int seed) {
    const auto at = [&](int i, int j) { const float a = i * 2 * PI / (2 * n), b = -PI / 2 + j * PI / n; const vec3 d{std::cos(b) * std::cos(a), std::cos(b) * std::sin(a), std::sin(b)}; const vec3 o{seed * 7.f, seed * 3.f, 5}; float q = 1 + rough * ((vn(d * 2.2f + o) - .5f) * .34f + (vn(d * 6.f + o) - .5f) * .15f + (vn(d * 17.f + o) - .5f) * .055f); const float f = std::fabs(d.z); if (f > .82f) q *= .82f / f * .4f + .6f; return d * (r * q); };
    const auto nor = [&](int i, int j) { const vec3 u = at(i + 1, j) - at(i - 1, j), v = at(i, std::min(n, j + 1)) - at(i, std::max(0, j - 1)); const vec3 c = cross(u, v), p = at(i, j); return length(c) > 1e-9f ? normalize(c) : normalize(p); };
    for (int j = 0; j < n; j++) for (int i = 0; i < 2 * n; i++) { const vec3 a = at(i, j), b = at(i + 1, j), c = at(i + 1, j + 1), d = at(i, j + 1); if (j > 0) k.tri(a, b, c, nor(i, j), nor(i + 1, j), nor(i + 1, j + 1)); if (j < n - 1) k.tri(a, c, d, nor(i, j), nor(i + 1, j + 1), nor(i, j + 1)); }
}
const gear::Skin SNOW{{.84f, .87f, .91f}, .78f, 0};
void build(gear::Kit& k) { k.skin = SNOW; lump(k, R, 26, 1, 1); } void buildLump(gear::Kit& k) { k.skin = SNOW; lump(k, 1, 7, 2.2f, 4); }
void buildPuff(gear::Kit& k) { k.skin = SNOW; for (int i = 0; i < 26; i++) { const float a = h3(i, 1, 0) * 2 * PI, z = h3(i, 2, 0) * 1.6f - .8f, q = std::sqrt(1 - z * z) * (.4f + .7f * h3(i, 3, 0)), s = .018f + .045f * h3(i, 4, 0); const vec3 m{q * std::cos(a), q * std::sin(a), z}; k.ball(m, {s, s, s * .8f}, 5); } }      // fine crumbs that fly together
Turn some(Rng& r) { return gear::about(normalize(vec3{r.f() - .5f, r.f() - .5f, r.f() - .5f + 1e-3f}), r.f() * 6); }
void burst(vec3 p, vec3 n, vec3 v) {
    W.hits++; W.last = p; soundHit("clack", .16f, .42f); int left = 34; const float hard = clampf(length(v) / FASTEST, .3f, 1); const vec3 off = v - n * (2 * dot(v, n));
    for (auto& b : W.bit) { if (b.on || !left) continue; left--; b = Bit(); b.on = true; b.kind = left < 7 ? 1 : 0; b.p = b.was = p + n * .02f; const vec3 q = normalize(vec3{W.rng.f() - .5f, W.rng.f() - .5f, W.rng.f() - .5f}); vec3 side = q - n * dot(q, n); b.v = side * (2.6f * hard * (.3f + W.rng.f())) + n * (.5f + 1.6f * W.rng.f()) * hard + off * (.06f * W.rng.f()); b.size = b.kind ? .10f + .12f * W.rng.f() : .004f + .011f * W.rng.f() * W.rng.f(); b.life = b.kind ? .28f + .30f * W.rng.f() : 9 + 9 * W.rng.f(); b.t = b.tw = some(W.rng); b.axis = q; if (!b.kind && left % 3 == 0) { b.v = vec3{}; b.p = b.was = p + side * (.045f * W.rng.f()) + n * .002f; b.size = .008f + .010f * W.rng.f(); b.rest = true; b.n = n; } }      // a third of the crumbs stick where it hit
}
bool snowHere(vec3 p) { (void)p; return W.dry || weatherNow().cover > .05f; }
}
int model() { if (model_ < 0) { model_ = gear::model(build); lump_ = gear::model(buildLump); puff_ = gear::model(buildPuff); } return model_; } bool on() { return W.on; }
void begin() { static bool once = false; if (once) return; once = true; model(); ring::row(things::wheel(), {"Snowball", "Left mouse button  Hold to aim, release to throw|{RT}  Hold to aim, release to throw", [](ring::Pen& p) { things::draw(p, things::SNOWBALL); }, {}, nullptr}); }
bool start() { if (!snowHere({})) return false; W.on = true; W.fresh = true; W.held = false; W.wind = W.power = 0; W.next = 0; W.thrown = 9; return true; } void end() { W.on = W.held = false; W.wind = W.power = 0; }
void step(Player& me, const Camera& view, bool fire, float dt) {
    dt = clampf(dt, 1e-4f, .05f);
    for (auto& b : W.fly) if (b.on) {      // in short pieces, so that nothing thin is flown through
        b.was = b.p; b.tw = b.t; b.age += dt; b.t = gear::about(b.axis, 9 * dt) * b.t; gear::tidy(b.t); for (int k = 0; k < 4 && b.on; k++) { const float h = dt / 4; b.v = b.v - vec3{0, 0, G * h} - b.v * (.012f * length(b.v) * h); const vec3 d = b.v * h; const float l = length(d); Bvh::Hit t; if (l > 1e-6f && me.col.trace(b.p, d * (1 / l), l + R * .6f, t)) { vec3 n = t.n; if (dot(n, d) > 0) n = n * -1.f; burst(b.p + d * (1 / l) * std::max(0.f, t.t - .01f), n, b.v); b.on = false; } else b.p = b.p + d; } if (b.age > 8) b.on = false; }
    for (auto& b : W.bit) if (b.on) { b.was = b.p; b.tw = b.t; b.age += dt; if (b.age > b.life) { b.on = false; continue; } if (b.rest) continue; const float air = b.kind ? 5.5f : 1.1f; b.v = b.v - vec3{0, 0, (b.kind ? 2.5f : G) * dt} - b.v * std::min(1.f, air * dt); const vec3 d = b.v * dt; const float l = length(d); Bvh::Hit t; if (l > 1e-6f && me.col.trace(b.p, d * (1 / l), l + .004f, t)) { b.p = b.p + d * (1 / l) * std::max(0.f, t.t - .003f); if (b.kind) b.life = std::min(b.life, b.age + .08f); else b.rest = true; } else b.p = b.p + d; b.t = gear::about(b.axis, 14 * dt) * b.t; gear::tidy(b.t); }
    if (!W.on) return; if (me.s.flying || me.seated()) { end(); me.s.holds = false; return; }
    W.thrown += dt; if (W.next > 0) { W.next -= dt; if (W.next <= 0) { if (!snowHere(me.s.feet)) { end(); me.s.holds = false; return; } W.fresh = true; } }
    const bool ready = W.next <= 0; if (fire && ready) { W.held = true; W.power = std::min(1.f, W.power + dt / .75f); }
    const vec3 eye = me.s.first ? view.p : me.s.feet + vec3{0, 0, 1.62f - .55f * me.s.crouch}; const vec3 dir{std::cos(view.yaw) * std::cos(view.pitch), std::sin(view.yaw) * std::cos(view.pitch), std::sin(view.pitch)}; const Turn v = gear::facing(view.yaw, view.pitch); const float go = std::min(1.f, me.s.speed / 1.4f), bob = std::fabs(std::cos(me.s.phase * 2 * PI)) * go;
    W.wind += ((W.held ? 1.f : 0.f) - W.wind) * (1 - std::exp(-dt * (W.held ? 9 : 16))); const float scoop = W.next > 0 ? std::sin(PI * clampf(1 - W.next / .8f, 0, 1)) : 0, out = std::exp(-W.thrown * 6.5f); const vec3 rest{.40f, -.17f, -.27f + .010f * bob}, back{.12f, -.34f, .05f}, over{.62f, -.05f, -.05f}; vec3 h = mix(mix(rest, back, W.wind), over, out); h.z -= .34f * scoop;
    W.was = W.at; W.at = {v, eye + v * h}; if (W.fresh) W.was = W.at; W.fresh = false; me.s.holds = true; me.s.hold[1] = W.at.p - v.z * .018f - v.x * .03f; me.s.hold[0] = eye + v * mix(vec3{.38f, .06f - .10f * scoop, -.30f - .30f * scoop}, vec3{.42f, .18f, -.12f}, W.wind);
    if (W.held && !fire) {      // let go: aimed a little up, so that it comes down where one looks some way off
        W.held = false; Ball* b = nullptr; for (auto& q : W.fly) if (!q.on) { b = &q; break; } if (!b) { b = &W.fly[0]; for (auto& q : W.fly) if (q.age > b->age) b = &q; } const float s = mixf(SLOWEST, FASTEST, W.power); vec3 from = W.at.p + dir * .15f; Bvh::Hit t; if (me.col.trace(eye, normalize(from - eye), length(from - eye) + R, t)) from = eye; Bvh::Hit g; const float far = me.col.trace(eye, dir, 60, g) ? g.t : 60; const vec3 aim = eye + dir * std::max(2.f, far); vec3 d = normalize(aim - from); d = normalize(d + vec3{0, 0, std::min(.35f, .5f * G * std::min(far, 25.f) / (s * s))}); *b = Ball(); b->on = true; b->p = b->was = from; b->v = d * s + vec3{me.s.vel.x, me.s.vel.y, 0} * .6f; b->axis = normalize(cross(vec3{0, 0, 1}, d) + vec3{.1f, 0, .2f}); W.power = 0; W.thrown = 0; W.next = .8f; soundHit("clack", .05f, .55f); }
}
void show() {
    const auto put = [](int m, vec3 p, vec3 q, const Turn& t, const Turn& u, float s) { gear::Draw d; d.model = m; d.now = {{t.x * s, t.y * s, t.z * s}, p}; d.was = {{u.x * s, u.y * s, u.z * s}, q}; gear::gGear.push_back(d); }; if (W.on && W.next <= .25f) put(model(), W.at.p, W.was.p, W.at.t, W.was.t, 1 - W.next / .25f * .4f * (W.next > 0)); for (auto& b : W.fly) if (b.on) put(model(), b.p, b.was, b.t, b.tw, 1); for (auto& b : W.bit) if (b.on) { const float gone = smoothstep(b.life, b.life * (b.kind ? .3f : .75f), b.age); put(b.kind ? puff_ : lump_, b.p, b.was, b.t, b.tw, std::max(.0005f, b.size * gone * (b.kind ? .5f + 2.2f * b.age / b.life : 1))); }
}
int test() {
    W.dry = true; Player me; std::vector<vec3> q; std::vector<uint32_t> id; const auto quad = [&](vec3 a, vec3 c, vec3 d, vec3 e) { for (vec3 p : {a, c, d, a, d, e}) q.push_back(p); id.push_back(M_LAWN); id.push_back(M_LAWN); }; quad({-60, -60, 0}, {60, -60, 0}, {60, 60, 0}, {-60, 60, 0}); quad({12, -60, 0}, {12, 60, 0}, {12, 60, 6}, {12, -60, 6}); me.col.build(q, id); int bad = 0; const auto want = [&](bool ok, const char* n) { if (!ok) { bad++; printf("snowball: %s: %d hits, last at %.2f %.2f %.2f\n", n, W.hits, W.last.x, W.last.y, W.last.z); } };
    me.s.feet = {0, 0, 0}; me.s.first = true; Camera c; c.p = {0, 0, 1.65f}; c.yaw = 0; c.pitch = 0; const auto run = [&](bool fire, float t) { for (float u = 0; u < t; u += 1 / 60.f) step(me, c, fire, 1 / 60.f); }; W.hits = 0; start(); run(false, .3f); run(true, .9f); run(false, 2); want(W.hits == 1 && std::fabs(W.last.x - 12) < .1f && std::fabs(W.last.z - 1.65f) < .35f, "against the wall it was aimed at"); run(true, .05f); run(false, 3); want(W.hits == 2 && W.last.z < 2 && W.last.x > 3, "a toss"); c.yaw = PI; c.pitch = -.3f; run(true, .5f); run(false, 2.5f); want(W.hits == 3 && W.last.z < .1f && W.last.x < -2, "to the ground"); c.pitch = .4f; run(true, .9f); run(false, 5); want(W.hits == 4 && W.last.x < -15, "far"); end(); W.dry = false; for (auto& b : W.fly) b.on = false; for (auto& b : W.bit) b.on = false; me.s.holds = false; printf("snowball: %d of 4 failed\n", bad); return bad;
}
}
