#include "chalk.h"
#include <cstdio>
#include "moment.h"
#include "player.h"
#include "render.h"
#include "ring.h"
#include "sound.h"
#include "things.h"
#include "washed.h"
namespace chalk {
using gear::Turn;
std::function<void(const Stroke&)> gDrawn;
namespace {
constexpr float EYE = 2.35f /* reach from the eyes */, SLIDE = 1.45f /* the holder at its longest */, SHORT = .20f, WIDE = .0115f, LIFT = .035f, OFF[3] = {.37f, .61f, .113f} /* as in washed.cpp */;
struct { bool on = false, down = false, fresh = true, joined = false; int colour = 0; gear::Frame at, was; float len = .4f, lenWas = .4f, press = 0, loud = 0, yaw = 0, pitch = 0; vec3 tip, last, n{0, 0, 1}, dir{1, 0, 0}; bool near_ = false; Stroke now; float drawn = 0; int lines = 0; Rng rng{23}; } W; int hold_ = -1, rod_ = -1, stick_[8];
const vec3 TINT[8] = {{.86f, .86f, .83f}, {.82f, .28f, .36f}, {.20f, .46f, .78f}, {.86f, .72f, .18f}, {.26f, .62f, .32f}, {.84f, .42f, .12f}, {.48f, .30f, .70f}, {.10f, .10f, .11f}};      // as in washed.frag
void buildHold(gear::Kit& k) {      // x along the holder, 0 where the hand is
    const gear::Skin shell{{.032f, .034f, .038f}, .50f, 0}, soft{{.016f, .016f, .017f}, .84f, 0, 4}, dust{{.46f, .46f, .45f}, .92f, 0}; k.skin = shell; k.lathe({-.070f, 0, 0}, {1, 0, 0}, {{0, 0}, {.0125f, .001f}, {.0145f, .005f}, {.0145f, .020f}, {.0125f, .024f}, {.0125f, .118f}, {.0150f, .124f}, {.0150f, .148f}, {.0130f, .153f}, {.0098f, .154f}}, 28);
    k.skin = soft; k.lathe({-.044f, 0, 0}, {1, 0, 0}, {{.0126f, 0}, {.0142f, .002f}, {.0148f, .030f}, {.0142f, .080f}, {.0126f, .084f}}, 28); k.skin = shell; k.box({.066f, 0, .0165f}, {.007f, .004f, .0030f}, .001f); k.skin = dust; k.lathe({.0555f, 0, 0}, {1, 0, 0}, {{.0151f, 0}, {.0152f, .002f}, {.0151f, .004f}}, 28);
}
void buildRod(gear::Kit& k) { k.skin = {{.40f, .40f, .39f}, .34f, 1}; k.rod({0, 0, 0}, {1, 0, 0}, .0090f, .0090f, 24, false); }      // one metre of the tube that slides; made as long as it is needed
void buildStick(gear::Kit& k, vec3 c) {      // the jaws and the chalk, 0 at its point; worn round on one side and dusty
    const gear::Skin steel{{.30f, .30f, .295f}, .40f, 1}; k.skin = steel; k.lathe({-.098f, 0, 0}, {1, 0, 0}, {{.0090f, 0}, {.0128f, .004f}, {.0146f, .018f}, {.0146f, .044f}, {.0132f, .049f}, {.0119f, .050f}}, 6); k.skin = {c * .93f, .95f, 0}; k.lathe({-.055f, 0, 0}, {1, 0, 0}, {{.0116f, 0}, {.0118f, .012f}, {.0117f, .030f}, {.0113f, .043f}, {.0099f, .050f}, {.0070f, .0535f}, {.0030f, .0550f}, {0, .0550f}}, 26);
    for (int i = 0; i < 9; i++) { const float a = i * 2.4f, x = -.012f - .0045f * i; k.skin = {c * (i & 1 ? .80f : 1.04f), .97f, 0}; k.ball({x, .0113f * std::cos(a), .0113f * std::sin(a)}, {.0019f, .0012f, .0012f}, 5); }      // crumbled places
}
bool takes(int m) { return m != M_LAWN && m != M_SOIL && m != M_LEAF && m != M_HEDGE && m != M_WATER && m != M_CARGLASS; }
int faceOf(vec3 n) { const vec3 a{std::fabs(n.x), std::fabs(n.y), std::fabs(n.z)}; return a.z >= a.x && a.z >= a.y ? (n.z > 0 ? 4 : 5) : a.x >= a.y ? (n.x > 0 ? 0 : 1) : (n.y > 0 ? 2 : 3); }
void lift() { if (W.joined && W.now.at.size() > 1) { W.lines++; if (gDrawn) gDrawn(W.now); } W.joined = false; W.now.at.clear(); }
void note(vec3 p, vec3 n) {      // what others will be told: a new stroke with each cube, each face and after 48 points; points no closer than 1.5 cm
    const float q[3] = {p.x, p.y, p.z}; int c[3]; for (int k = 0; k < 3; k++) c[k] = int(std::floor((q[k] - OFF[k]) / 2)); const int f = faceOf(n); Stroke& s = W.now; const bool same = !s.at.empty() && s.face == f && s.cube[0] == c[0] && s.cube[1] == c[1] && s.cube[2] == c[2];
    if (same && s.at.size() < 48) { if (length(p - s.at.back()) > .015f) s.at.push_back(p); return; } const vec3 from = s.at.empty() ? p : s.at.back(); const bool was = s.at.size() > 1; if (was) { W.lines++; if (gDrawn) gDrawn(s); } s = Stroke{{c[0], c[1], c[2]}, f, W.colour, {}}; if (was) s.at.push_back(from); s.at.push_back(p);
}
void mark(vec3 a, vec3 b, vec3 n, float much) { const float wet = clampf(weatherNow().wet, 0, 1) * (n.z > .5f ? 1.f : .4f); washed::chalk(a, b, n, WIDE * (.92f + .16f * W.rng.f()), much * (1 - .55f * wet), W.colour); }
}
int model() { if (hold_ < 0) { hold_ = gear::model(buildHold); rod_ = gear::model(buildRod); for (int i = 0; i < 8; i++) stick_[i] = gear::model([i](gear::Kit& k) { buildStick(k, TINT[i]); }); } return hold_; } bool on() { return W.on; }
void begin() { static bool once = false; if (once) return; once = true; model(); ring::row(things::wheel(), {"Sidewalk chalk", "Left mouse button  Draw on the ground or a wall (hold)|{RT}  Draw on the ground or a wall (hold)", [](ring::Pen& p) { things::draw(p, things::CHALK); }, {"White", "Pink", "Blue", "Yellow", "Green", "Orange", "Violet", "Charcoal"}, nullptr}); }
void start(int colour) { W.on = W.fresh = true; W.colour = std::max(0, std::min(7, colour)); W.press = W.loud = 0; W.joined = false; W.now.at.clear(); } void end() { lift(); W.on = false; soundLoop("jet", 0, 1, 0); }
void replay(const Stroke& s, vec3 n) { for (size_t i = 1; i < s.at.size(); i++) washed::chalk(s.at[i - 1], s.at[i], n, WIDE, .8f, s.colour); }
void step(Player& me, const Camera& view, bool draw, float dt) {
    if (!W.on) return; dt = clampf(dt, 1e-4f, .05f); if (me.s.flying || me.seated()) { end(); me.s.holds = false; return; }
    const vec3 eye = me.s.first ? view.p : me.s.feet + vec3{0, 0, 1.62f - .55f * me.s.crouch}; const auto look = [](float yaw, float pitch) { return vec3{std::cos(yaw) * std::cos(pitch), std::sin(yaw) * std::cos(pitch), std::sin(pitch)}; };
    // the hand follows the eyes a little late: that takes the trembling of the mouse out of the line
    const float q = W.fresh ? 1 : 1 - std::exp(-dt * 26), yaw0 = W.yaw, pitch0 = W.pitch; W.yaw += std::remainder(view.yaw - W.yaw, 2 * PI) * q; W.pitch += (view.pitch - W.pitch) * q; const Turn v = gear::facing(W.yaw, W.pitch); const float go = std::min(1.f, me.s.speed / 1.4f), bob = std::fabs(std::cos(me.s.phase * 2 * PI)) * go; const vec3 grip = eye + v * vec3{.40f, -.17f, -.27f + .010f * bob};
    const auto find = [&](vec3 d, vec3& p, vec3& n) { Bvh::Hit h; if (!me.col.trace(eye, d, EYE, h) || h.id >= M_COUNT || !takes(int(h.id))) return false; n = h.n; if (dot(n, d) > 0) n = n * -1.f; p = eye + d * h.t; return length(p - grip) < SLIDE; };
    W.press += ((draw ? 1.f : 0.f) - W.press) * (1 - std::exp(-dt * 24)); vec3 p{}, n{0, 0, 1}; const bool hit = find(look(W.yaw, W.pitch), p, n); W.near_ = hit; const bool touch = draw && hit; float went = 0;
    if (touch) {      // in short pieces along the way of the eyes, so that a quick stroke follows a step or a corner
        const float dy = std::remainder(W.yaw - yaw0, 2 * PI), dp = W.pitch - pitch0; const int m = W.joined ? std::max(1, std::min(10, int(std::ceil((std::fabs(dy) + std::fabs(dp)) / .02f)))) : 1;
        for (int i = 1; i <= m; i++) { const float t = float(i) / m; vec3 a = p, an = n; if (i < m && !find(look(yaw0 + dy * t, pitch0 + dp * t), a, an)) { lift(); continue; } const bool on = W.joined && length(a - W.last) < .45f && dot(an, W.n) > .85f && std::fabs(dot(a - W.last, an)) < .035f; if (!on) lift(); const float l = on ? length(a - W.last) : 0; const float fast = l * m / dt; if (!on || l > .0015f) { mark(on ? W.last : a, a, an, clampf(.88f - .055f * fast, .5f, .88f)); note(a, an); went += l; W.last = a; } W.n = an; W.joined = true; }
    } else lift();
    W.drawn += went; W.loud += (std::min(1.f, went / dt / 1.6f) - W.loud) * (1 - std::exp(-dt * 22)); soundLoop("jet", W.loud > .01f ? .13f * W.loud : 0, .52f + .16f * W.loud, 2300 + 2600 * W.loud);
    const vec3 rest = grip + v * vec3{.30f, .05f, -.02f}; vec3 want = hit ? p + n * (LIFT * (1 - W.press)) : rest; if (hit) { const float f = length(want - grip); if (f < SHORT) want = grip + v.x * SHORT; } W.tip = W.fresh ? want : W.tip + (want - W.tip) * (touch ? 1.f : 1 - std::exp(-dt * 18)); vec3 x = W.tip - grip; W.lenWas = W.len; W.len = std::max(SHORT, length(x)); x = length(x) > 1e-3f ? normalize(x) : v.x; vec3 y = cross(v.z, x); y = length(y) > .05f ? normalize(y) : v.y; W.was = W.at; W.at = {{x, y, cross(x, y)}, grip}; if (W.fresh) { W.was = W.at; W.lenWas = W.len; } W.fresh = false; me.s.holds = true; me.s.hold[1] = grip; me.s.hold[0] = eye + v * vec3{.16f, .30f, -.62f};
}
void show() {
    if (!W.on) return; gear::Draw d; d.model = model(); d.now = W.at; d.was = W.was; gear::gGear.push_back(d); const auto along = [](const gear::Frame& f, float s, float at) { return gear::Frame{{f.t.x * s, f.t.y, f.t.z}, f.p + f.t.x * at}; }; const float a = std::max(.01f, W.len - .078f - .085f), b = std::max(.01f, W.lenWas - .078f - .085f); d = gear::Draw(); d.model = rod_; d.now = along(W.at, a, .078f); d.was = along(W.was, b, .078f); gear::gGear.push_back(d); d = gear::Draw(); d.model = stick_[W.colour]; d.now = along(W.at, 1, W.len); d.was = along(W.was, 1, W.lenWas); gear::gGear.push_back(d);
}
int test() {      // draws on a wall, over its corner to the floor and into the air, without a picture
    Player me; std::vector<vec3> q; std::vector<uint32_t> id; const auto quad = [&](vec3 a, vec3 c, vec3 d, vec3 e, int m) { for (vec3 p : {a, c, d, a, d, e}) q.push_back(p); id.push_back(uint32_t(m)); id.push_back(uint32_t(m)); }; quad({-20, -20, 0}, {20, -20, 0}, {20, 0, 0}, {-20, 0, 0}, M_SIDEWALK); quad({-20, 0, 0}, {20, 0, 0}, {20, 20, 0}, {-20, 20, 0}, M_LAWN); quad({1.2f, -20, 0}, {1.2f, 20, 0}, {1.2f, 20, 6}, {1.2f, -20, 6}, M_SIDEWALK); me.col.build(q, id); int bad = 0; const auto want = [&](bool ok, const char* n) { if (!ok) { bad++; printf("chalk: %s: %d lines, %.2f m, last at %.2f %.2f %.2f\n", n, W.lines, W.drawn, W.last.x, W.last.y, W.last.z); } };
    Camera c{}; me.s.first = true; me.s.feet = {0, -3, 0}; c.p = {0, -3, 1.65f}; int far = 0; auto keep = gDrawn; gDrawn = [&](const Stroke& s) { for (size_t i = 1; i < s.at.size(); i++) far += length(s.at[i] - s.at[i - 1]) > .5f; if (s.at.size() > 48) far++; }; const auto run = [&](float yaw, float pitch, float yaw1, float pitch1, bool draw, int n) { for (int i = 0; i < n; i++) { const float t = float(i + 1) / n; c.yaw = mixf(yaw, yaw1, t); c.pitch = mixf(pitch, pitch1, t); step(me, c, draw, 1 / 60.f); } }; W.drawn = 0; W.lines = 0;
    start(2); run(-.2f, 0, -.2f, 0, false, 30); want(W.drawn == 0, "draws without the finger"); run(-.2f, 0, .2f, 0, true, 60); run(.2f, 0, .2f, 0, true, 20); run(.2f, 0, .2f, 0, false, 5); want(std::fabs(W.drawn - .487f) < .04f && W.lines >= 1 && std::fabs(W.last.x - 1.2f) < .01f, "a line on the wall"); W.drawn = 0; run(0, -.2f, 0, -1.2f, true, 90); run(0, -1.2f, 0, -1.2f, false, 5); want(W.drawn > 1.2f && W.last.z < .01f, "down the wall and over the floor"); W.drawn = 0; run(PI, .3f, PI, .1f, true, 60); want(W.drawn == 0, "in the air"); run(PI, .3f, PI, .1f, false, 5); me.s.feet.y = c.p.y = 3; run(PI, -1.1f, PI, -1.1f, false, 20); W.drawn = 0; run(PI, -1.1f, PI + .3f, -1.1f, true, 30); want(W.drawn == 0, "on the lawn"); want(!far, "a stroke with a leap in it"); want(length(W.at.p - c.p) < .8f && W.len < SLIDE + .1f, "the holder"); end(); me.s.holds = false; gDrawn = keep; washed::forget(); printf("chalk: %d of 7 failed\n", bad); return bad;
}
}
