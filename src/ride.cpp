// See ride.h. A car stands at the same places every time, so everything is reckoned from its number and from how far its train is from there (train::now). Nothing here is remembered for others: each player's own program carries him alone.
#include "ride.h"
#include "bvh.h"
#include "player.h"
#include "sound.h"
#include "train.h"
#include "world.h"
#include <algorithm>
#include <cmath>
namespace ride {
namespace {
constexpr float XC = -142, P = 33.70f, TRACK = 3.60f, EDGE = 5.05f, S0 = -211.0f, N0 = -48.0f, FRONT = -50.4f, PITCH = 15.65f, HL = 7.70f, DOOR = 4.95f, DW = .635f, IN = 1.255f /* face of a car's lining */, OUTER = 1.325f, BULK = 6.78f;      // as in in_subway.cpp and train.cpp
constexpr float NORTH = -30, SOUTH = -229;      // beyond these there is nothing of the tunnel: before, it has to be dark
constexpr bool BACK = true;      // out of the dark he comes with the train that arrives next, which is the one on the other track (after some ten seconds): one stop and back. false: on the same track, after more than a minute of darkness
Bvh solid; bool any = false; int side = 0 /* of the car he is in, 0: in none */, car = 0; float off = 0 /* so far north of its place was his car in the last picture */, gone = 0 /* seconds in the dark */, shade = 0, was[2] = {0, 0}; bool night = false, leave = false;
float middle(int c) { return FRONT - HL - float(c) * PITCH; }
float offset(int s, const train::Now& n) { return n.y * float(s); }
bool stands(const train::Now& n) { return n.here && n.v < .02f && std::fabs(n.y) < .05f; }
struct Make {
    std::vector<vec3> v; std::vector<uint32_t> id;
    void quad(vec3 a, vec3 b, vec3 c, vec3 d, uint32_t m) { for (vec3 p : {a, b, c, a, c, d}) v.push_back(p); id.push_back(m); id.push_back(m); }
    void wall(vec2 a, vec2 b, float z0, float z1, uint32_t m = 255) { if (length(b - a) > .01f) quad({a.x, a.y, z0}, {b.x, b.y, z0}, {b.x, b.y, z1}, {a.x, a.y, z1}, m); }
    void level(float x0, float x1, float y0, float y1, float z, uint32_t m) { if (x1 < x0) std::swap(x0, x1); quad({x0, y0, z}, {x1, y0, z}, {x1, y1, z}, {x0, y1, z}, m); }
    void box(float x0, float x1, float y0, float y1, float z0, float z1, uint32_t m) { if (x1 < x0) std::swap(x0, x1); wall({x0, y0}, {x1, y0}, z0, z1, m); wall({x1, y0}, {x1, y1}, z0, z1, m); wall({x1, y1}, {x0, y1}, z0, z1, m); wall({x0, y1}, {x0, y0}, z0, z1, m); level(x0, x1, y0, y1, z1, m); }
};
// one car, open: on the side of its platform one can get through
void cabin(Make& m, int s, float yc, bool open) {
    const float x = XC + float(s) * TRACK; const uint32_t FLOOR = M_CONCRETE; m.level(x - OUTER, x + OUTER, yc - BULK, yc + BULK, P, FLOOR); m.level(x - IN, x + IN, yc - BULK, yc + BULK, P + 2.24f, 255); for (int e : {-1, 1}) m.wall({x - IN, yc + e * BULK}, {x + IN, yc + e * BULK}, P - .2f, P + 2.24f);
    for (int e : {-1, 1}) { const bool way = open && e == s; const float X = x + e * IN; float from = yc - BULK; for (int d = -1; d <= 1; d++) { const float yd = yc + d * DOOR; if (way) { m.wall({X, from}, {X, yd - DW}, P - .2f, P + 2.24f); from = yd + DW; const float Y = XC + s * EDGE; for (int g : {-1, 1}) m.wall({X, yd + g * DW}, {Y, yd + g * DW}, P - .2f, P + 2.24f); m.level(X, Y + s * .05f, yd - DW, yd + DW, P + .001f, FLOOR); } } m.wall({X, from}, {X, yc + BULK}, P - .2f, P + 2.24f);
        const float cut[4][2] = {{-BULK, -DOOR - DW - .10f}, {-DOOR + DW + .10f, -DW - .10f}, {DW + .10f, DOOR - DW - .10f}, {DOOR + DW + .10f, BULK}}; for (auto& c : cut) { m.box(x + e * (IN - .48f), X, yc + c[0], yc + c[1], P, P + .43f, M_CONCRETE); m.wall({x + e * (IN - .06f), yc + c[0]}, {x + e * (IN - .06f), yc + c[1]}, P + .43f, P + .87f, M_CONCRETE); } }
    for (int n = 0; n < train::POLES; n++) { const vec2 q = train::pole(n); const float X = x + q.x, Y = yc + q.y, r = .03f; m.box(X - r, X + r, Y - r, Y + r, P, P + 2.2f, 255); }      // a car that is turned round has its poles at the same places
}
void build(vec3 feet, const train::Now* n) {
    Make m; for (int s : {-1, 1}) { const auto& t = n[s > 0]; const bool open = stands(t) && t.door > .30f; const float X = XC + s * EDGE; float from = S0; if (open) for (int c = 9; c >= 0; c--) for (int d = -1; d <= 1; d++) { const float yd = middle(c) + d * DOOR; m.wall({X, from}, {X, yd - DW}, P - .2f, P + 1.3f); from = yd + DW; } m.wall({X, from}, {X, N0}, P - .2f, P + 1.3f);
        for (int c = 0; c < 10; c++) if (side == s ? c == car : open && std::fabs(feet.y - middle(c)) < HL + 1.5f) cabin(m, s, middle(c) + (side == s ? off : 0), open); }
    solid = Bvh(); solid.build(m.v, m.id); any = true;
}
// ---- the turnstiles: twelve positions of the arms (in_subway.cpp), of which the place of whoever goes through chooses one. The same arm's place stands for the same angle, whichever way they go
}
vec3 step(Player& me, float dt) {
    train::rest(); if (!night) leave = false; const vec3 feet = me.s.feet; vec3 by{0, 0, 0}; const bool there = std::fabs(feet.x - XC) < 14 && feet.y > -242 && feet.y < -20 && feet.z > P - 3 && feet.z < P + 3.4f; const train::Now n[2] = {train::now(-1), train::now(1)};
    if (me.s.flying || (!there && !side)) { side = 0; night = false; shade = std::max(0.f, shade - dt); any = false; for (int k : {0, 1}) was[k] = n[k].door; return by; }
    if (side) {      // is he still in there? He may have walked out, or been put elsewhere
        const vec3 l = feet - vec3{XC + side * TRACK, middle(car) + off, P}; if (std::fabs(l.z) > 1.4f || std::fabs(l.y) > HL || std::fabs(l.x) > 2.5f) side = 0, night = false; else if (!night && l.x * side > EDGE - TRACK - .05f) side = 0; }
    if (side && !night) { const train::Now& t = n[side > 0]; const float o = offset(side, t); by.y = t.here ? o - off : 0; const float y = feet.y + by.y, left = side > 0 ? NORTH - y : y - SOUTH; off = t.here ? o : off;
        if (t.y > .05f && t.v > .05f) shade = std::max(shade, 1 - smoothstep(1.5f, 11, left)); else shade = std::max(0.f, shade - dt / 1.6f);
        if (t.y > .05f && (left < 1.5f || !t.here)) {      // out of sight: he waits in the car that comes next, at the place where it will stand
            night = true; gone = 0; shade = 1; const int to = BACK ? -side : side; by.y += -off; by.x = float(to - side) * TRACK; side = to; off = 0; } }
    else if (side) {      // in the dark, until that train is in the tunnel
        gone += dt; shade = 1; if (leave) { const vec3 to{XC + side * 6.35f, middle(car) + clampf(std::round((feet.y - middle(car)) / DOOR), -1, 1) * DOOR, P + .02f}; by = to - feet; side = 0; night = leave = false; build(to, n); return by; }
        const train::Now& t = n[side > 0]; const float o = offset(side, t), y = feet.y - off + o; if (t.here && t.y < -.05f && y < NORTH - 1.5f && y > SOUTH + 1.5f) { night = false; by.y = o - off; off = o; } else if (gone > 100) night = false, side = 0; }
    else { shade = std::max(0.f, shade - dt / 1.6f); for (int s : {-1, 1}) if (stands(n[s > 0]) && std::fabs(feet.x - XC - s * TRACK) < IN && std::fabs(feet.z - P) < .6f) { const int c = int(std::lround((FRONT - HL - feet.y) / PITCH)); if (c >= 0 && c < 10 && std::fabs(feet.y - middle(c)) < BULK) side = s, car = c, off = 0; } }
    // doors that shut close on nobody: whoever stands in one is moved on, to the side to which he is nearer
    for (int s : {-1, 1}) { const train::Now& t = n[s > 0]; const bool shuts = t.door < was[s > 0] && t.door < .999f; was[s > 0] = t.door; const float u = (feet.x - XC) * s; if (night || !stands(t) || std::fabs(feet.z - P) > .6f || u < TRACK + IN - .33f || u > EDGE + .33f) continue; if (!shuts && t.door > 0) continue; for (int c = 0; c < 10; c++) for (int d = -1; d <= 1; d++) if (std::fabs(feet.y - middle(c) - d * DOOR) < DW + .05f) { const bool out = u > TRACK + IN + .10f; const float need = out ? EDGE + .34f - u : u - (TRACK + IN - .34f), go = std::min(need, t.door > .32f ? 1.5f * dt : need); by.x += s * (out ? go : -go); } }
    build(feet + by, n); passes(feet); return by;
}
const Bvh* walls(const Bvh* room) { if (!any) return room; solid.also = room; return &solid; }
bool aboard() { return side != 0; }
float dark() { return shade; }
const char* words() { return night ? (BACK ? "One stop up the line, then back on the next train.   E   get off|One stop up the line, then back on the next train.   {X}   get off" : "The next train to 116th Street") : ""; }
bool use() { if (night) leave = true; return night; }
void passes(vec3 f) { static float before[6] = {}; const int k = train::gate(f); if (k < 0) return; const float t = train::turn(k, f.y); if ((before[k] < .5f) != (t < .5f) && std::fabs(before[k] - t) < .4f) soundAt("plate", f + vec3{0, 0, .82f}, 62); before[k] = t; }
int test(Player& me, void (*frame)(float dt, float ahead, float yaw)) {
    int bad = 0, n = 0; const auto say = [&](bool ok, const char* what, int s, int c, int d, float dt) { n++; if (!ok) bad++, printf("ride  FAIL %s: side %+d, car %d, door %+d, %.0f pictures a second; at %.2f %.2f %.2f%s\n", what, s, c, d, double(1 / dt), double(me.s.feet.x - XC), double(me.s.feet.y), double(me.s.feet.z), side ? ", aboard" : ""); };
    const auto level = [&] { return std::fabs(me.s.feet.z - P) < .12f; }; const auto clock = [](int s, float t) { train::set(t - (s > 0 ? 0 : 55)); }; const auto put = [&](int s, float u, float y) { me.teleport(XC + s * u, y, 0, P); side = 0; night = false; shade = 0; }; constexpr float OPEN = 16.18f + 3.2f;
    for (float dt : {1 / 60.f, 1 / 20.f}) for (int s : {1, -1}) for (int c : {0, 4, 9}) for (int d : {-1, 0, 1}) {
        const float yd = middle(c) + d * DOOR, in = s > 0 ? PI : 0, out = PI - in; const auto run = [&](float sec, float ahead, float yaw) { bool ok = true; for (int k = 0; k < int(sec / dt + .5f); k++) { frame(dt, ahead, yaw); ok &= level(); } return ok; };
        clock(s, OPEN); put(s, 6.3f, yd); bool ok = run(2.4f, 1, in); say(ok && side == s && car == c, "does not get on", s, c, d, dt);
        run(.8f, 0, in); /* he has come to a stand */ ok = true; float most = 0; vec2 l0{me.s.feet.x - XC - side * TRACK, me.s.feet.y - middle(car) - off}; int k = 0; for (; k < int(40 / dt) && !night; k++) { frame(dt, 0, in); const vec2 l{me.s.feet.x - XC - side * TRACK, me.s.feet.y - middle(car) - off}; most = std::max(most, length(l - l0)); ok &= level(); } if (most >= .10f) printf("ride  moved by %.2f m in the car\n", double(most)); say(ok && night && most < .10f, "is not carried out safely", s, c, d, dt);
        if (d == 1) { use(); run(2, 0, in); say(level() && !side && !night && std::fabs(me.s.feet.x - XC) > EDGE + .3f && shade < .01f, "E in the dark does not let him off", s, c, d, dt); continue; }
        const int to = side; ok = true; for (k = 0; k < int(120 / dt) && (night || !stands(train::now(side)) || train::now(side).door < 1) && side; k++) { frame(dt, 0, in); ok &= level(); } say(ok && side == to && to == (BACK ? -s : s) && shade < .01f, "is not brought back", s, c, d, dt);
        ok = run(2.6f, 1, to > 0 ? 0 : PI); say(ok && !side && (me.s.feet.x - XC) * to > EDGE, "does not get off", to, c, d, dt); }
    for (float dt : {1 / 60.f, 1 / 20.f}) for (int s : {1, -1}) for (float u = 4.5f; u < 5.5f; u += .1f) for (float w : {-.6f, 0.f, .6f}) { clock(s, 16.18f + 17 - 4); put(s, u, middle(3) + w); bool ok = true; for (int k = 0; k < int(9 / dt); k++) { frame(dt, 0, 0); ok &= level(); } const float at = (me.s.feet.x - XC) * s; say(ok && (side == s || at > EDGE + .28f), "is caught by the doors", s, 3, 0, dt); }
    for (int s : {1, -1}) for (float t : {5.f, 60.f, 14.f /* it brakes in */}) for (int c : {1, 6}) { clock(s, t); put(s, 6.6f, middle(c)); bool ok = true; for (int k = 0; k < 120; k++) { frame(1 / 60.f, 1, s > 0 ? PI : 0); ok &= level(); } say(ok && !side && (me.s.feet.x - XC) * s > EDGE + .25f, "falls from the platform", s, c, 0, 1 / 60.f); }
    printf("ride  %d of %d right\n", n - bad, n); return bad;
}
}
