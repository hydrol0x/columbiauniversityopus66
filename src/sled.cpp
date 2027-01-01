#include "sled.h"
#include <cstdio>
#include "moment.h"
#include "player.h"
#include "prints.h"
#include "ring.h"
#include "sound.h"
#include "things.h"
namespace sled {
using gear::Turn;
namespace {
constexpr float H = 1 / 240.f, G = 9.81f, HALF = .46f /* from the middle to where a runner bears */, SIDE = .205f /* a runner from the middle */, DECK = .185f /* top of the slats over the snow */;
struct State { vec3 p /* on the snow under the middle */, vel; float yaw = 0, pitch = 0, bank = 0, steer = 0, push = -1 /* of a push with the hands, 0 to 1; -1: none */, heels = 0, spin = 0; bool ground = true, snowy = true; int mat = M_LAWN; } b, was;
bool isOn = false, dry = false /* tests: no weather is asked */; int model_ = -1; float lag = 0, bump = 0, hitWait = 0; vec3 mark; bool marked = false; vec3 along(float yaw) { return {std::cos(yaw), std::sin(yaw), 0}; } vec3 across(float yaw) { return {-std::sin(yaw), std::cos(yaw), 0}; }
void build(gear::Kit& k) {      // 1.22 m of ash and red steel, the kind with a bar in front that bends the runners
    using gear::Skin; const Skin ash{{.50f, .31f, .14f}, .38f, 0}, edge{{.38f, .21f, .085f}, .50f, 0}, dark{{.27f, .14f, .055f}, .45f, 0}, red{{.40f, .020f, .014f}, .34f, 0}, steel{{.56f, .55f, .53f}, .24f, 1}, rope{{.46f, .37f, .23f}, .95f, 0}, stripe{{.36f, .025f, .018f}, .42f, 0};
    const auto run = [&](float s) {      // a runner of T steel: bright where it slides, painted above, turned up in front in a long bow and tied back to the deck
        std::vector<vec3> c; for (int i = 0; i <= 26; i++) { const float x = -.60f + i * .040f; c.push_back({x, s * SIDE, x < -.52f ? (-.52f - x) * .35f : 0}); } const vec2 m{.44f, .115f}; for (int i = 1; i <= 26; i++) { const float a = -PI / 2 + i / 26.f * PI * 1.02f; c.push_back({m.x + .115f * std::cos(a) * 1.35f, s * SIDE, m.y + .115f * std::sin(a)}); } c.push_back({.36f, s * SIDE, .200f});
        k.skin = steel; for (size_t i = 0; i + 1 < c.size(); i++) k.rod(c[i] + vec3{0, 0, .0045f}, c[i + 1] + vec3{0, 0, .0045f}, .0046f, .0046f, 10, i == 0); k.skin = red; for (size_t i = 0; i + 1 < c.size(); i++) { const vec3 d = normalize(c[i + 1] - c[i]), up{-d.z, 0, d.x}; const vec3 o0 = c[i] + up * .008f, o1 = c[i + 1] + up * .008f, q{0, .0022f, 0}, h = up * .017f; k.quad(o0 - q, o1 - q, o1 - q + h, o0 - q + h); k.quad(o1 + q, o0 + q, o0 + q + h, o1 + q + h); k.quad(o0 - q + h, o1 - q + h, o1 + q + h, o0 + q + h); }
        for (float x : {-.42f, -.02f, .30f}) { k.rod({x - .055f, s * SIDE, .018f}, {x, s * (SIDE - .012f), .158f}, .0052f, .0052f, 10); k.rod({x + .055f, s * SIDE, .018f}, {x, s * (SIDE - .012f), .158f}, .0052f, .0052f, 10); k.box({x, s * (SIDE - .012f), .160f}, {.020f, .016f, .0022f}, .001f); k.skin = steel; k.lathe({x, s * (SIDE - .012f), DECK + .0002f}, {0, 0, 1}, {{.0062f, 0}, {.0056f, .0014f}, {.0024f, .0022f}, {0, .0022f}}, 14); k.skin = red; }
    }; run(1); run(-1);
    for (float x : {-.42f, -.02f, .30f}) { k.skin = edge; k.box({x, 0, .1665f}, {.021f, .232f, .0085f}, .003f); }      // cross pieces under the slats
    const auto slat = [&](float y, float w, float x0, float x1, bool mid) { std::vector<vec2> o; const int n = 7; const auto end = [&](float x, float s) { for (int i = 0; i <= n; i++) { const float a = -PI / 2 + PI * i / n; o.push_back({x + s * w * .45f * std::cos(a), s * w * std::sin(a)}); } }; const float m = (x0 + x1) / 2; end(x1 - m, 1); end(x0 - m, -1); const gear::Frame keep = k.at; k.at = {Turn(), {m, y, 0}}; k.skin = ash; k.plate(o, .1752f, DECK, .0022f); k.at = keep;
        if (mid) { k.skin = stripe; k.box({m, y, DECK + .0002f}, {(x1 - x0) * .36f, .0055f, .0003f}); } k.skin = steel; for (float x : {-.42f, -.02f, .30f}) k.lathe({x, y, DECK + .0001f}, {0, 0, 1}, {{.0045f, 0}, {.0040f, .0011f}, {.0014f, .0016f}, {0, .0016f}}, 10); };
    slat(0, .044f, -.60f, .47f, true); for (float s : {1.f, -1.f}) { slat(s * .098f, .036f, -.57f, .42f, false); slat(s * .196f, .040f, -.53f, .36f, false); }
    k.part = 1; k.skin = ash; k.box({0, 0, .196f}, {.024f, .288f, .0095f}, .005f); k.skin = dark; for (float s : {1.f, -1.f}) k.box({0, s * .262f, .196f}, {.0246f, .012f, .0100f}, .005f); k.skin = steel; k.lathe({0, 0, .2055f}, {0, 0, 1}, {{.0125f, 0}, {.0125f, .0016f}, {.0070f, .0018f}, {.0070f, .0062f}, {0, .0068f}}, 20);      // the bar one steers with
    k.skin = rope; { std::vector<vec3> c; for (int i = 0; i <= 30; i++) { const float t = i / 30.f * 2 - 1; c.push_back({-.030f - .33f * (1 - t * t), t * .272f, .213f + .012f * (1 - t * t) + .006f * std::sin(t * 9)}); } k.tube(c, .0045f, 8); } k.part = 0;
}
// the ground there, with the snow that a runner has pressed together
bool under(const Player& me, vec3 p, float up, float down, float& z, int* mat = nullptr) { Bvh::Hit h; if (!me.col.trace({p.x, p.y, p.z + up}, {0, 0, -1}, up + down, h) || std::fabs(h.n.z) < .55f) return false; z = p.z + up - h.t; if (!dry) z += snowUnder(p.x, p.y, z); if (mat && h.id < M_COUNT) *mat = int(h.id); return true; }
bool snowHere() { return dry || weatherNow().cover > .05f; }
void tick(const Player& me, const Keys& k) {
    hitWait -= H; const vec3 f = along(b.yaw), l = across(b.yaw); float v = dot(b.vel, f), z[4]; bool on[4]; int n = 0, mat = b.mat; const float reach = b.ground ? .16f : .012f - std::min(0.f, b.vel.z) * H; const float s = std::sin(b.pitch) * HALF;
    for (int i = 0; i < 4; i++) { const float a = i < 2 ? 1.f : -1.f, o = i & 1 ? -1.f : 1.f; const vec3 q = b.p + f * (a * HALF * .8f) + l * (o * SIDE) + vec3{0, 0, a * s * .8f}; on[i] = under(me, q, .22f, reach, z[i], &mat); n += on[i]; }
    b.steer += (clampf(k.aside, -1, 1) - b.steer) * (1 - std::exp(-H / .14f)); if (b.ground && n < 2) b.ground = false;
    if (b.ground) {
        const auto pair = [&](int i, int j, float dead) { return on[i] && on[j] ? (z[i] + z[j]) / 2 : on[i] ? z[i] : on[j] ? z[j] : dead; }; const float fr = pair(0, 1, b.p.z + s * .8f), re = pair(2, 3, b.p.z - s * .8f), left = pair(0, 2, b.p.z), right = pair(1, 3, b.p.z); const float to = clampf(std::atan2(fr - re, 1.6f * HALF), -.75f, .75f), tilt = clampf(std::atan2(right - left, 2 * SIDE), -.55f, .55f);
        const float at = (fr + re) / 2, up = at - b.p.z; if (up < -.06f && std::fabs(v) > 2.5f) b.ground = false; else {
            if (up > .05f && hitWait < 0) { bump = std::min(3.f, 1.2f + std::fabs(v) * .3f); hitWait = .15f; } b.p.z += up * (1 - std::exp(-H / .022f)); b.mat = mat; b.snowy = snowHere(); b.pitch += (to - b.pitch) * (1 - std::exp(-H / .05f)); b.bank += (tilt - b.bank) * (1 - std::exp(-H / .05f));
            const bool deep = !dry && snowUnder(b.p.x, b.p.y, b.p.z - .2f) > 0; const float hold = !b.snowy ? .55f : deep ? .062f : .048f; float a = -G * std::sin(b.pitch) + 0.f;
            if (b.push >= 0) { const float t = b.push; b.push += H / .75f; if (t > .22f && t < .62f) a += 3.6f * std::max(0.f, 1 - v / 2.8f); if (b.push >= 1) b.push = -1; } else if (k.ahead > .3f && v < 2.0f) b.push = 0;
            b.heels += ((k.ahead < -.3f ? 1.f : 0.f) - b.heels) * (1 - std::exp(-H / .10f)); const float drag = G * hold + .013f * v * v + 3.6f * b.heels; if (std::fabs(v) > .02f) { const float d = drag * H; a -= 0; v = v > 0 ? std::max(0.f, v - d) : std::min(0.f, v + d); } else if (std::fabs(a) < G * hold * 1.25f) a = 0, v = 0; v += a * H;
            float side = dot(b.vel, l) + G * std::sin(b.bank) * H; const float grip = (b.snowy ? 5.2f : 7.5f) * H; side = side > 0 ? std::max(0.f, side - grip) : std::min(0.f, side + grip);      // runners go lengthwise; on a slope across the way it slips a little
            const float turn = -b.steer * std::min(std::fabs(v) * .42f, 3.4f / std::max(1.f, std::fabs(v))) * (v < 0 ? -1.f : 1.f) - (b.push >= 0 && v < 1 ? b.steer * .8f : 0); b.yaw += turn * H; b.spin = turn; const vec3 f2 = along(b.yaw), l2 = across(b.yaw); b.vel = f2 * v + l2 * side; b.vel.z = 0;
        }
        if (!b.ground) b.vel.z = std::max(-3.f, v * std::sin(b.pitch));
    } else {
        b.vel.z -= G * H; b.push = -1; b.pitch += (-.12f - b.pitch) * (1 - std::exp(-H / .5f)); b.bank *= std::exp(-H / .3f); float z0 = 0; if (n >= 1 && b.vel.z < .1f) { int c = 0; for (int i = 0; i < 4; i++) if (on[i]) z0 += z[i], c++; b.p.z = z0 / c; bump = -b.vel.z; b.ground = true; b.vel.z = 0; }
    }
    vec3 d{b.vel.x * H, b.vel.y * H, 0}; const float want = length(d); if (want > 1e-6f) { const vec3 q = me.slide(b.p + vec3{0, 0, .12f}, d), go{q.x - b.p.x, q.y - b.p.y, 0}; const float got = dot(go, d) / want; if (got < want * .7f) { const float hard = length(vec2{b.vel.x, b.vel.y}); if (hard > 1 && hitWait < 0) { bump = std::min(5.f, hard * .7f); hitWait = .3f; soundHit("clack", std::min(1.f, hard * .16f), .5f); } b.vel.x *= -.18f; b.vel.y *= -.18f; b.push = -1; } b.p.x = q.x; b.p.y = q.y; }
    if (!b.ground) b.p.z += b.vel.z * H;
}
Turn turned(const State& s) { return gear::facing(s.yaw, s.pitch, -s.bank); }
gear::Draw drawn(const State& a, const State& z) { gear::Draw d; d.model = model(); d.now = {turned(a), a.p}; d.was = {turned(z), z.p}; d.pivot[1] = {.415f, 0, 0}; d.part[1] = gear::about({0, 0, 1}, -a.steer * .30f); d.partWas[1] = gear::about({0, 0, 1}, -z.steer * .30f); return d; }
void pose(Rider& r) {      // sitting, feet on the bar, hands on the outer slats; for a push they reach down into the snow, to brake the heels go down beside the runners
    const Turn t = turned(b); const auto P = [&](float x, float y, float z) { return b.p + t * vec3{x, y, z}; }; r = Rider(); r.on = r.grip = true; r.face = b.yaw; const float q = b.push, out = q < 0 ? 0 : std::sin(PI * clampf(q, 0, 1)), sweep = q < 0 ? 0 : mixf(.22f, -.28f, smoothstep(.15f, .70f, q));
    for (int s = 0; s < 2; s++) { const float g = s ? -1.f : 1.f, bar = -b.steer * .30f; const vec3 rest = P(.400f - g * .17f * std::sin(bar), g * .165f, .215f), down = P(.44f, g * .31f, .045f); r.sole[s] = mix(rest, down, b.heels); r.toe[s] = b.yaw + g * .16f; r.tip[s] = -1.15f + .25f * b.heels; r.hand[s] = mix(P(-.16f, g * .262f, DECK + .02f), P(-.16f + sweep, g * .40f, .07f), out); r.arms[s] = .22f + .2f * out; }
    r.hip = P(-.30f, 0, .3f); r.bend = .70f; r.fore = -.70f - .10f + .30f * out + .12f * b.heels + clampf(-b.pitch * .5f, -.2f, .2f); r.side = b.steer * std::min(1.f, std::fabs(dot(b.vel, along(b.yaw))) / 4) * .22f;
}
}
int model() { if (model_ < 0) model_ = gear::model(build); return model_; } bool on() { return isOn; } float speed() { return dot(b.vel, along(b.yaw)); }
void begin() { static bool once = false; if (once) return; once = true; model(); ring::row(things::wheel(), {"Sled", "W  Push      A D  Steer      E  Get off|Left stick  Push, steer      {X}  Get off", [](ring::Pen& p) { things::draw(p, things::SLED); }, {}, nullptr}); }
bool start(Player& me, float yaw) { if (!snowHere()) return false; b = State(); b.p = me.s.feet; b.yaw = yaw; b.vel = along(yaw) * clampf(dot(me.s.vel, along(yaw)) * .9f, 0, 5); was = b; isOn = true; lag = bump = 0; marked = false; return true; } void end() { isOn = false; soundLoop("rolling", 0, 1, 0); }
float step(Player& me, const Keys& k, float yaw, float pitch, float dt) {
    if (!isOn) return 0; was = b; bump = 0; lag += dt; int n = 0; while (lag >= H && n++ < 40) { tick(me, k); lag -= H; } if (n >= 40) lag = 0;
    pose(me.s.ride); me.carry(b.p + vec3{0, 0, .01f}, {b.vel.x, b.vel.y, b.ground ? 0 : b.vel.z}, b.ground, 1, yaw, pitch, dt); if (bump > .8f) { me.s.landed = true; me.s.landSpeed = bump; } if (b.ground) me.s.mat = b.mat;
    if (!dry && b.ground && b.snowy) { if (!marked || length(b.p - mark) > 3) mark = b.p, marked = true; const vec3 d = b.p - mark; const float len = length(vec2{d.x, d.y}); if (len > .34f) { const vec3 l = across(std::atan2(d.y, d.x)), m = (b.p + mark) * .5f; for (float s : {SIDE, -SIDE}) snowGroove(m + l * s, std::atan2(d.y, d.x), len, .030f); mark = b.p; } } else marked = false;
    const float v = length(vec2{b.vel.x, b.vel.y}); soundLoop("rolling", b.ground && v > .15f ? std::min(.55f, .05f + v * .055f) + .25f * b.heels * std::min(1.f, v) : 0, .42f + v * .035f, 700 + v * 260); return b.yaw - was.yaw;
}
void show() { if (isOn) gear::gGear.push_back(drawn(b, was)); }
void place(vec3 p, Turn t) { gear::Draw d; d.model = model(); d.now = d.was = {t, p}; d.pivot[1] = {.415f, 0, 0}; gear::gGear.push_back(d); }
int test() {
    dry = true; Player me; std::vector<vec3> q; std::vector<uint32_t> id; const auto quad = [&](vec3 a, vec3 c, vec3 d, vec3 e) { for (vec3 p : {a, c, d, a, d, e}) q.push_back(p); id.push_back(M_LAWN); id.push_back(M_LAWN); }; quad({-60, -60, 0}, {60, -60, 0}, {60, 60, 0}, {-60, 60, 0}); quad({-60, 60, 0}, {60, 60, 0}, {60, 100, 10}, {-60, 100, 10}); quad({50, -60, 0}, {50, 60, 0}, {50, 60, 5}, {50, -60, 5}); quad({-60, 100, 10}, {60, 100, 10}, {60, 130, 10}, {-60, 130, 10}); me.col.build(q, id);
    int bad = 0; const auto run = [&](Keys k, float t) { for (float u = 0; u < t; u += 1 / 60.f) step(me, k, b.yaw, 0, 1 / 60.f); }; const auto want = [&](bool ok, const char* n) { if (!ok) { bad++; printf("sled: %s: at %.2f %.2f %.2f, %.2f m/s, yaw %.0f, pitch %.0f%s\n", n, b.p.x, b.p.y, b.p.z, speed(), b.yaw * 180 / PI, b.pitch * 180 / PI, b.ground ? "" : ", in the air"); } }; const auto from = [&](float x, float y, float z, float yaw) { me.s.feet = {x, y, z}; me.s.vel = {}; start(me, yaw * PI / 180); };
    from(0, 0, 0, 0); run({}, 2); want(speed() == 0 && std::fabs(b.p.x) < .02f, "stands on the flat"); run({1, 0}, 5); want(speed() > .5f && speed() < 3 && b.p.x > 1.5f, "pushed by hand"); run({}, 8); want(speed() < .05f, "comes to rest"); from(0, 98, 9.5f, -90); run({}, 5.5f); want(speed() > 6 && speed() < 13 && b.p.y < 75, "downhill"); const float y0 = b.yaw; run({0, 1}, 1); want(b.yaw < y0 - .25f && b.yaw > y0 - 1.6f, "steers right"); run({-1, 0}, 4); want(std::fabs(speed()) < .1f, "heels brake");
    from(0, 104, 10, -90); run({1, 0}, 14); want(b.p.y < 90 && b.p.z < 8 && std::fabs(b.pitch) < .4f, "over the crest"); from(44, 0, 0, 0); b.vel = {6, 0, 0}; run({}, 2); want(b.p.x < 50 && std::fabs(speed()) < 1.5f, "against a wall"); end(); me.s.ride = {}; dry = false; printf("sled: %d of 8 failed\n", bad); return bad;
}
}
