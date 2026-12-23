// Is the walker a person? Speeds, stopping, jumps, stairs, walls and ledges on a small test floor far from everything, at many frame rates.
#include "player.h"
#include "robot.h"
namespace {
const float X = 3000, Y = 3000, Z = 500;
void box(std::vector<vec3>& v, vec3 a, vec3 b) {
    const vec3 p[8] = {{a.x, a.y, a.z}, {b.x, a.y, a.z}, {b.x, b.y, a.z}, {a.x, b.y, a.z}, {a.x, a.y, b.z}, {b.x, a.y, b.z}, {b.x, b.y, b.z}, {a.x, b.y, b.z}};
    for (auto& q : {std::array<int, 4>{0, 3, 2, 1}, {4, 5, 6, 7}, {0, 1, 5, 4}, {1, 2, 6, 5}, {2, 3, 7, 6}, {3, 0, 4, 7}}) for (int k : {0, 1, 2, 0, 2, 3}) v.push_back(p[q[size_t(k)]] + vec3{X, Y, Z});
}
int bad = 0; void say(bool ok, const char* what, const std::string& s) { bad += !ok; printf("move  %-22s %s %s\n", what, ok ? "ok  " : "FAIL", s.c_str()); }
std::string f(const char* a, double x, double y = 0, double z = 0) { char b[200]; snprintf(b, sizeof b, a, x, y, z); return b; }
}
int moveTest(World& w) {
    bad = 0; Player P; P.w = &w; std::vector<vec3> v; const float RISE = .17f, TREAD = .30f; const int STEPS = 12;
    box(v, {-150, -60, -1}, {150, 60, 0});                                                                  // a floor
    for (int k = 0; k < STEPS; k++) box(v, {20 + k * TREAD, -20, -1}, {20 + (k + 1) * TREAD, -10, RISE * (k + 1)}); box(v, {20 + STEPS * TREAD, -20, -1}, {60, -10, RISE * STEPS});      // a flight of steps to a landing 2.04 m up
    box(v, {-60, 20, -1}, {60, 21, 3}); box(v, {-20, -40, -1}, {-10, -30, 1}); box(v, {-40, -40, -1}, {-30, -30, 3}); box(v, {-60, 5, -1}, {-55, 10, .5f});      // a wall, a block 1 m high, one of 3 m, one of 0.5 m
    P.col.build(v, {}, 4);
    auto go = [&](Intent in, float sec, float dt, auto&& each) { const int n = int(sec / dt + .5f); for (int k = 0; k < n; k++) { P.update(in, dt); each(); } }; auto none = [] {}; Intent fw; fw.ahead = 1; auto at = [&](float x, float y, float yaw, float z = 0) { P.set = {}; fw.yaw = yaw * PI / 180; P.teleport(X + x, Y + y, yaw, Z + z); P.update({}, 1 / 60.f); P.teleport(X + x, Y + y, yaw, Z + z); /* the first lets go of all keys */ }; const float D = 1 / 60.f;
    // paces
    { struct { const char* n; float want; bool fast, sprint, slow, hurry; float ahead, aside; } T[] = {{"stroll", .9f, 0, 0, 1, 0, 1, 0}, {"walk", 1.4f, 0, 0, 0, 0, 1, 0}, {"jog", 3, 1, 0, 0, 0, 1, 0}, {"sprint", 5.8f, 0, 1, 0, 0, 1, 0}, {"cross the map", 12, 0, 1, 0, 1, 1, 0}, {"diagonal", 1.4f * (.9f + .1f * .7071f), 0, 0, 0, 0, 1, 1}, {"backwards", .98f, 0, 0, 0, 0, -1, 0}};
      for (auto& t : T) { at(-100, 0, 0); P.set.hurry = t.hurry; Intent in; in.ahead = t.ahead; in.aside = t.aside; in.fast = t.fast; in.sprint = t.sprint; in.slow = t.slow; float up = 0, down = 0; for (int k = 0; k < 240; k++) { P.update(in, D); if (P.s.speed < .9f * t.want) up = (k + 1) * D; } const float got = P.s.speed; in = {}; for (int k = 0; k < 240; k++) { P.update(in, D); if (P.s.speed > .1f * t.want) down = (k + 1) * D; }
          say(std::fabs(got - t.want) < .05f * t.want && up < .65f && down < .65f && P.s.speed == 0, t.n, f("%.2f m/s, there in %.2f s, stands after %.2f s", got, up, down)); } }
    { at(-100, 0, 0); Intent in = fw; float got[2]; go(in, 2, D, none); got[0] = P.s.speed; go(in, 8, D, none); got[1] = P.s.speed; say(std::fabs(got[1] - 1.7f) < .03f, "walking on", f("%.2f m/s after 2 s, %.2f after 10 s", got[0], got[1])); }
    { at(-100, 0, 0); Intent in = fw; in.fast = true; go(in, .1f, D, none); in.fast = false; go(in, .1f, D, none); in.fast = true; go(in, 2, D, none); say(P.s.speed > 5.5f, "Shift twice", f("%.2f m/s", P.s.speed)); }
    // jumps, at every frame rate; a fast frame sees the top, a slow one only comes near it
    for (float dt : {1 / 15.f, 1 / 30.f, 1 / 60.f, 1 / 120.f, 1 / 144.f, 1 / 240.f}) { at(0, 0, 0); Intent in; in.jump = true; float top = 0, up = 0; go(in, 1.5f, dt, [&] { top = std::max(top, P.s.feet.z - Z); if (!P.s.onGround()) up += dt; }); say(top > (dt > .03f ? .40f : .44f) && top < .455f && std::fabs(up - .606f) < dt * 1.5f && P.s.jumps == P.s.landings, "jump", f("%.0f frames a second: %.3f m high, %.2f s in the air", 1 / dt, top, up)); }
    { at(0, 0, 0); Intent in; in.jump = true; const uint32_t j = P.s.jumps; go(in, 3, D, none); say(P.s.jumps == j + 1, "held Space", "one jump"); }
    { at(0, 0, 0); Intent in; in.jump = true; const uint32_t j = P.s.jumps; go(in, .1f, D, none); in.jump = false; for (int k = 0; k < 120 && (!P.s.onGround() ? P.s.vel.z > -2.4f || P.s.feet.z - Z > .16f : true); k++) { P.update(in, D); if (P.s.onGround() && P.s.sinceLand < 1) break; } in.jump = true; go(in, .5f, D, none); say(P.s.jumps == j + 2, "jump asked early", "waits for the ground"); }
    { at(-11, -35, 0, 1); Intent in = fw; int k = 0; while (P.s.onGround() && k++ < 600) P.update(in, D); P.update(in, D); in.jump = true; const uint32_t j = P.s.jumps; go(in, .2f, D, none); say(P.s.jumps == j + 1, "jump asked late", "just over the edge it still counts"); }
    { at(0, 0, 0); Intent in = fw; in.jump = true; go(in, .15f, D, none); const float a = P.s.speed; go(in, .4f, D, none); say(!P.s.onGround() && P.s.speed - a < .9f, "steering in the air", f("%.2f to %.2f m/s", a, P.s.speed)); }
    // steps
    for (float sec : {1.f, -1.f}) for (int fast = 0; fast < 2; fast++) { const bool up = sec > 0; at(up ? 18.5f : 25.6f, -15, up ? 0 : 180, up ? 0 : RISE * STEPS); Intent in = fw; in.fast = fast; const uint32_t f0 = P.s.footfalls; uint32_t f1 = 0; bool hop = false; float e0 = P.eyeAt.z, v0 = 0, acc = 0, back = 0, t = 0; P.set.sway = 0; const float dt = 1 / 120.f;
        for (int k = 0; k < 2400; k++) { P.update(in, dt); hop |= !P.s.onGround(); const float e = P.eyeAt.z, u = (e - e0) / dt; if (k > 2) { acc = std::max(acc, std::fabs(u - v0) / dt); back = std::max(back, up ? -u : u); } e0 = e; v0 = u; const float x = P.s.feet.x - X; if (x > 20 && x < 20 + STEPS * TREAD) { t += dt; f1 = P.s.footfalls; } if (up ? x > 25.4f : x < 18.6f) break; } (void)f0;
        const float rate = STEPS * TREAD / std::max(t, .01f); say(!hop && back < .05f && acc < (fast ? 10.f : 6.f) && std::fabs(P.s.feet.z - Z - (up ? RISE * STEPS : 0)) < .01f, up ? fast ? "steps up, jogging" : "steps up" : fast ? "steps down, jogging" : "steps down", f("%.2f m/s, eye jolted by %.1f m/s2 at most", rate, acc) + f(", wavers %.3f m/s", back)); }
    { at(19, -15, 0); Intent in = fw; std::vector<float> x; go(in, 12, 1 / 120.f, [&] { if (P.s.foot >= 0 && P.s.feet.x - X > 20.7f && P.s.feet.x - X < 20 + (STEPS - 1) * TREAD) x.push_back(P.s.feet.x - X); }); float a = 9, b = 0; for (size_t k = 1; k < x.size(); k++) { a = std::min(a, x[k] - x[k - 1]); b = std::max(b, x[k] - x[k - 1]); } say(x.size() > 6 && a > .22f && b < .38f, "a foot on every tread", f("%.0f footfalls, %.2f to %.2f m apart", double(x.size()), a, b)); }
    // walls and ledges
    { at(0, 19.5f, 45); Intent in = fw; go(in, 1, D, none); const float x0 = P.s.feet.x; go(in, 2, D, none); const float u = (P.s.feet.x - x0) / 2; say(u > .85f && P.s.feet.y - Y < 19.71f, "along a wall", f("%.2f m/s", u)); }
    { at(0, 19.5f, 90); Intent in = fw; go(in, 2, D, none); const uint32_t n = P.s.footfalls; const float y = P.s.feet.y; go(in, 3, D, none); say(P.s.footfalls == n && std::fabs(P.s.feet.y - y) < .001f && P.s.speed < .06f, "against a wall", f("stands, %.4f m/s", P.s.speed)); }
    { at(-11, -35, 0, 1); go(fw, 2, D, none); say(std::fabs(P.s.feet.z - Z) < .01f && P.s.feet.x - X > -9.5f, "off a ledge of 1 m", f("lands with %.1f m/s", P.s.landSpeed)); at(-31, -35, 0, 3); go(fw, 3, D, none); say(P.s.feet.z - Z > 2.9f, "a ledge of 3 m", "stops"); }
    { at(-61.5f, 7, 0); go(fw, 2, D, none); const bool stood = P.s.feet.z - Z < .01f; at(-61.5f, 7, 0); Intent in = fw; go(in, .5f, D, none); in.jump = true; go(in, 1.5f, D, none); say(stood && P.s.feet.z - Z > .49f, "onto a block of 0.5 m", "only with a jump"); }
    for (float x : {-21.f, -41.f}) { at(x, -35, 0); go(fw, 1, D, none); Intent in = fw; in.jump = true; go(in, 2, D, none); const float z = P.s.feet.z - Z; say(x > -30 ? std::fabs(z - 1) < .01f : z < .01f, x > -30 ? "climbs 1 m" : "climbs no 3 m", f("feet at %.2f m", z)); }
    { at(0, 0, 0); Intent in = fw; in.duck = true; go(in, 2, D, none); const float e = P.eyeAt.z - Z; in.duck = false; in.ahead = 0; go(in, 1.5f, D, none); say(e < 1.2f && P.s.speed == 0 && std::fabs(P.eyeAt.z - Z - 1.63f) < .002f, "crouch", f("eye %.2f m, upright %.2f m", e, P.eyeAt.z - Z)); }
    // the same way at every frame rate: a jog with bends, a jump, the steps, a stop
    { vec3 ref; float ph = 0, worst = 0, wp = 0; bool same = true; uint32_t n = 0; for (float dt : {1 / 120.f, 1 / 12.f, 1 / 15.f, 1 / 24.f, 1 / 30.f, 1 / 60.f, 1 / 144.f, 1 / 240.f}) {
          at(5, -5, -45); P.s.footfalls = 0; Intent in = fw; in.yaw = -45 * PI / 180; go(in, 2, dt, none); in.fast = true; go(in, 2, dt, none); in.yaw = -90 * PI / 180; go(in, 1, dt, none); in.yaw = 0; in.jump = true; go(in, 1, dt, none); in.jump = false; go(in, 4, dt, none); in.fast = false; in.aside = .5f; go(in, 2, dt, none); in.ahead = in.aside = 0; go(in, 2, dt, none);
          if (n == 0) { ref = P.s.feet; ph = P.s.phase; n = P.s.footfalls; } else { worst = std::max(worst, length(P.s.feet - ref)); wp = std::max(wp, std::fabs(std::remainder(P.s.phase - ph, 1.f))); same = same && P.s.footfalls == n; } }
      say(worst < .06f && same, "12 to 240 frames", f("end within %.3f m, stride within %.3f, %.0f footfalls each", worst, wp, n)); }
    return bad;
}
