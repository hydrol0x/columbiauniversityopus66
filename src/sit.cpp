// Sitting down and getting up again (E, X on the gamepad). Nothing is listed: whatever is as high as a seat, has room for the head above it and for the legs before it will do, so benches of all kinds, chairs, low walls
// and the rim of the sundial. One goes to its edge, turns round and lets oneself down; any step or jump gets up again at the place from which one sat down.
#include "player.h"
#include <algorithm>
#include <cmath>
static constexpr float EYES = .755f, STAND = 1.63f, TAKES = 1.35f, RISES = .95f;      // height of the eyes over the seat and over the ground; seconds
static float wrapped(float a) { return std::remainder(a, 2 * PI); }
bool Player::perch(float yaw, Perch& best, const std::function<bool(vec3)>& taken) const {
    if (s.flying || !s.onGround() || !col.nodes.size()) return false; const vec3 at = s.feet; float score = 1e9f; bool found = false; Bvh::Hit h;
    const auto top = [&](float x, float y, float z, float& out) { if (!col.trace({x, y, z + .20f}, {0, 0, -1}, .27f, h) || std::fabs(h.n.z) < .80f) return false; out = z + .20f - h.t; return std::fabs(out - z) < .045f; };
    for (float a : {0.f, .4f, -.4f, .85f, -.85f, 1.4f, -1.4f}) for (float r = .25f; r < 1.35f; r += .12f) {
        const vec3 q{at.x + std::cos(yaw + a) * r, at.y + std::sin(yaw + a) * r, at.z}; if (!col.trace({q.x, q.y, q.z + .95f}, {0, 0, -1}, .64f, h) || std::fabs(h.n.z) < .80f) continue; const float z = q.z + .95f - h.t;
        if (col.occluded({at.x, at.y, at.z + 1.0f}, vec3{q.x, q.y, z + .12f} - vec3{at.x, at.y, at.z + 1.0f}, .98f)) break;      // not through a fence
        for (int k = 0; k < 16; k++) {
            const float w = k * PI / 8; const vec3 d{std::cos(w), std::sin(w), 0}; const auto along = [&](float sign) { float e = 0, t, last = z; while (e < .62f) { const float n = e + .04f; if (!top(q.x + d.x * n * sign, q.y + d.y * n * sign, last, t)) { const float m = n + .04f; if (!top(q.x + d.x * m * sign, q.y + d.y * m * sign, last, t)) break; } last = t; e = n; } return e; };      // a gap between two slats does not end it
            const float fore = along(1); if (fore > .55f) continue; const float back = along(-1); if (fore + back < .20f) continue; const float in = std::min(.24f, (fore + back) * .55f); Perch p; p.p = {q.x + d.x * (fore - in), q.y + d.y * (fore - in), z}; p.yaw = w;
            const vec3 f{q.x + d.x * (fore + .30f), q.y + d.y * (fore + .30f), z}; if (!col.trace({f.x, f.y, z + .1f}, {0, 0, -1}, .85f, h) || std::fabs(h.n.z) < .7f) continue; p.front = {f.x, f.y, z + .1f - h.t}; const float high = z - p.front.z; if (high < .30f || high > .64f) continue;
            if (col.occluded({p.p.x, p.p.y, z + .10f}, {0, 0, 1}, .92f) || col.occluded({p.p.x, p.p.y, z + .28f}, d, .75f) || col.occluded({p.p.x + d.x * in, p.p.y + d.y * in, z + .05f}, d, .42f)) continue; const vec3 sd{-d.y, d.x, 0}; bool tight = false; for (int g : {-1, 1}) tight |= col.occluded({p.p.x, p.p.y, z + .30f}, sd * float(g), .20f); if (tight) continue;
            const vec3 to{at.x - p.p.x, at.y - p.p.y, 0}; const float far = length(to); float v = far + .55f * (1 - dot(d, to) / std::max(.05f, far)) + (std::fabs(in - .24f) > .08f ? .25f : 0); if (col.occluded({p.p.x, p.p.y, z + .30f}, d * -1.f, .50f)) v -= .45f; else if (z < p.front.z + .40f) v += .05f;
            if (v >= score || !freeAt(p.front) || (taken && taken(p.p))) continue; score = v; best = p; found = true;
        }
        break;      // the first thing in this direction
    }
    return found;
}
void Player::sitDown(const Perch& p) { if (sat.on || s.flying) return; sat.on = true; sat.rise = false; sat.t = 0; sat.p = p; sat.from = s.feet; sat.yaw = s.view; sat.gone = 0; v = {0, 0, 0}; vz = 0; }
void Player::getUp() { if (sat.on && !sat.rise) { sat.rise = true; sat.from = sat.p.front; } }
// one frame of it, instead of update(); false when one stands again
bool Player::sitting(const Intent& in, float dt, float& turn) {
    turn = 0; s.view = in.yaw; s.pitch = in.pitch; s.first = !set.third && cam < .5f; s.jumped = s.landed = false; s.foot = -1; s.step = 0;
    if (!sat.rise && sat.t >= .6f && (std::fabs(in.ahead) + std::fabs(in.aside) > .3f || in.jump)) getUp();
    const float was = sat.t; sat.t = clampf(sat.t + (sat.rise ? -dt / RISES : dt / TAKES), 0, 1); const float u = smoothstep(.34f, 1, sat.t), go = smoothstep(0, .42f, sat.t);      // first to the edge of the seat and round, then down
    if (!sat.rise) { const float all = wrapped(sat.p.yaw - sat.yaw), g = smoothstep(0, .62f, sat.t), g0 = smoothstep(0, .62f, was); turn = all * (g - g0); }
    const vec3 a = mix(sat.from, sat.p.front, go); const float x = mixf(a.x, sat.p.p.x, u), y = mixf(a.y, sat.p.p.y, u), dive = std::sin(PI * u) * .13f;      // the chest goes forward on the way down and up
    const float cy = std::cos(sat.p.yaw), sy = std::sin(sat.p.yaw), eyes = mixf(a.z + STAND * tall, sat.p.p.z + EYES * tall, u); now.p = {x + cy * (.09f * u + dive), y + sy * (.09f * u + dive), eyes - STAND * tall}; now.lift = now.dip = now.duck = now.amp = now.steep = 0; last = now; eyeAt = eye(now);
    s.feet = {x, y, mixf(a.z, sat.p.front.z, u)}; s.ground = eyes - STAND * tall; s.eye = eyes - s.feet.z; s.vel = {0, 0, 0}; s.speed = s.walk = s.jog = s.sprint = s.crouch = s.air = s.climb = s.slope = 0; s.stand = Walker::GROUND; s.sit = std::max(u, 1e-3f); s.seat = sat.p.p; s.heading = sat.rise ? sat.p.yaw : sat.yaw + wrapped(sat.p.yaw - sat.yaw) * smoothstep(0, .62f, sat.t); left = 0;
    if (sat.rise && sat.t <= 0) { const float w = s.view, p = s.pitch, t = sat.p.yaw; const vec3 f = sat.p.front; sat.on = false; teleport(f.x, f.y, w * 180 / PI, f.z); s.pitch = p; tilt = t; s.sit = 0; return false; }
    return true;
}
// A list for --walk that begins with "sit": goes up to every bench and chair of the map from its open sides, sits down, gets up, and tells of those on which one cannot sit or from which one does not get away.
int sitTest(const World& w, Player& me) {
    int bad = 0; for (size_t k = 0; k < w.protos.size(); k++) {
        const std::string& n = w.protos[k].name; if ((n.find("bench") == std::string::npos && n.find("chair") == std::string::npos && n.find("table") == std::string::npos) || n.find("tablet") != std::string::npos || w.inst[k].empty()) continue; int sat = 0, near = 0, stuck = 0; std::string no;
        for (auto& i : w.inst[k]) { bool can = false, reach = false; for (int a = 0; a < 8 && !can; a++) for (float r : {.75f, 1.0f, 1.3f, 1.8f, 2.4f, 3.0f, 3.6f}) { const bool ring = n == "exedra_bench" || n == "goetze_bench"; if (r > 1.5f && !ring) break;      // these two lie round their origin
                const float g = i.yaw + a * PI / 4; const vec3 q{i.p.x + std::cos(g) * r, i.p.y + std::sin(g) * r, i.p.z}; Bvh::Hit h; if (!me.col.trace({q.x, q.y, q.z + .3f}, {0, 0, -1}, .8f, h)) continue; const vec3 f{q.x, q.y, q.z + .3f - h.t}; if (!me.freeAt(f)) continue; me.teleport(f.x, f.y, (ring ? g : g + PI) * 180 / PI, f.z); Intent in; in.yaw = ring ? g : g + PI; for (int t = 0; t < 4; t++) me.update(in, 1 / 60.f); reach = true;
                Perch p; if (!me.perch(in.yaw, p) || length(vec2{p.p.x - i.p.x, p.p.y - i.p.y}) > (ring ? 5.f : 2.2f)) continue; can = true; me.sitDown(p); float turn; for (int t = 0; t < 100; t++) me.sitting(in, 1 / 60.f, turn); if (me.s.sit < .999f) stuck++; me.getUp(); int t = 0; while (t++ < 200 && me.sitting(in, 1 / 60.f, turn)) {} const vec3 was = me.s.feet; in.ahead = 1; in.yaw = p.yaw; for (int e = 0; e < 40; e++) me.update(in, 1 / 60.f); if (length(me.s.feet - was) < .25f) { stuck++; char b[64]; snprintf(b, sizeof b, " stuck(%.1f %.1f)", p.p.x, p.p.y); no += b; } break; }
            near += reach; sat += can; if (reach && !can && no.size() < 300) { char b[48]; snprintf(b, sizeof b, " (%.1f %.1f)", i.p.x, i.p.y); no += b; } }
        printf("%-18s %4zu there, %4d within reach, %4d to sit on, %d stuck%s\n", n.c_str(), w.inst[k].size(), near, sat, stuck, no.c_str()); bad += stuck; }
    return bad;
}
