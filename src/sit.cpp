// Sitting down and getting up again (E, X on the gamepad). Nothing is listed: whatever is as high as a seat, has room for the head above it and for the legs before it will do, so benches of all kinds, chairs, low walls
// and the rim of the sundial. One goes to its edge, turns round and lets oneself down; any step or jump gets up again at the place from which one sat down.
#include "player.h"
#include <algorithm>
#include <cmath>
static constexpr float EYES = .755f, STAND = 1.63f, TAKES = 1.35f, RISES = .95f;      // height of the eyes over the seat and over the ground; seconds
static float wrapped(float a) { return std::remainder(a, 2 * PI); }
static bool under(const Bvh& c, vec3 feet, float yaw) {      // the top of a table over the feet
    const vec3 d{std::cos(yaw) * .2f, std::sin(yaw) * .2f, 0}; for (vec3 q : {vec3{}, d, d * -1.f, vec3{-d.y, d.x, 0}, vec3{d.y, -d.x, 0}}) if (c.occluded(feet + q + vec3{0, 0, .1f}, {0, 0, 1}, 1.5f)) return true; return false;
}
// The triangles of a box, in a tree of their own: over one seat thousands of short rays fall, and each went down through the tree of the whole world
static void gather(const Bvh& c, vec3 lo, vec3 hi, Bvh& to) {
    to.tris.clear(); to.nodes.clear(); c.query(lo, hi, [&](const Bvh::Tri& t) { const vec3 b = t.a + t.e1, e = t.a + t.e2, l = vmin(t.a, vmin(b, e)), h = vmax(t.a, vmax(b, e)); if (l.x <= hi.x && h.x >= lo.x && l.y <= hi.y && h.y >= lo.y && l.z <= hi.z && h.z >= lo.z) to.tris.push_back(t); });
    if (to.tris.empty()) return; to.nodes.push_back({{}, 0, {}, uint32_t(to.tris.size())}); for (size_t k = 0; k < to.nodes.size(); k++) { const Bvh::Node n = to.nodes[k]; if (n.count <= 4) continue; const uint32_t m = n.count / 2, f = uint32_t(to.nodes.size()); to.nodes.push_back({{}, n.first, {}, m}); to.nodes.push_back({{}, n.first + m, {}, n.count - m}); to.nodes[k].first = f; to.nodes[k].count = 0; }      // cut in halves as they came: neighbours come one after the other
    for (size_t k = to.nodes.size(); k--;) { Bvh::Node& n = to.nodes[k]; if (!n.count) { n.lo = vmin(to.nodes[n.first].lo, to.nodes[n.first + 1].lo); n.hi = vmax(to.nodes[n.first].hi, to.nodes[n.first + 1].hi); continue; } n.lo = {1e30f, 1e30f, 1e30f}; n.hi = -n.lo; for (uint32_t i = n.first; i < n.first + n.count; i++) { const Bvh::Tri& t = to.tris[i]; const vec3 b = t.a + t.e1, e = t.a + t.e2; n.lo = vmin(n.lo, vmin(t.a, vmin(b, e))); n.hi = vmax(n.hi, vmax(t.a, vmax(b, e))); } const vec3 r{1e-4f, 1e-4f, 1e-4f}; n.lo = n.lo - r; n.hi = n.hi + r; }
}
bool Player::perch(float yaw, Perch& best, const std::function<bool(const Perch&)>& taken) const {
    if (s.flying || !s.onGround() || col.empty()) return false; const vec3 at = s.feet; float score = 1e9f; bool found = false; Bvh::Hit h; static Bvh near; vec3 lo, hi;
    const auto top = [&](float x, float y, float z, float& out) { const bool in = x > lo.x && x < hi.x && y > lo.y && y < hi.y && z - .07f > lo.z && z + .20f < hi.z; if (!(in ? near : col).trace({x, y, z + .20f}, {0, 0, -1}, .27f, h) || std::fabs(h.n.z) < .80f) return false; out = z + .20f - h.t; return std::fabs(out - z) < .045f; };
    for (float off : {0.f, .2f} /* nothing: once more between the first ones, which may all have met the gaps of a seat of slats */) for (float a : {off, .4f + off, off - .4f, .85f + off, off - .85f, 1.4f + off, off - 1.4f}) for (float r = .25f + off * .3f; r < 1.35f; r += .12f) {
        if (found && off > 0) break; vec3 q = at; bool hit = false; for (float g : {0.f, .03f /* between two bars */}) if (!hit) q = {at.x + std::cos(yaw + a) * (r + g), at.y + std::sin(yaw + a) * (r + g), at.z}, hit = col.trace({q.x, q.y, q.z + .95f}, {0, 0, -1}, .64f, h) && std::fabs(h.n.z) >= .80f; if (!hit) continue; const float z = q.z + .95f - h.t;
        if (col.occluded({at.x, at.y, at.z + 1.0f}, vec3{q.x, q.y, z + .12f} - vec3{at.x, at.y, at.z + 1.0f}, .98f)) continue;      // not through a fence. But the near edge of a seat may hide behind its arm, and its middle not
        const auto along = [&](vec3 o, vec3 d, bool rough = false) { float e = 0, t, last = z; const auto on = [&](float n) { const auto by = [&](float g) { return top(o.x + d.x * n - d.y * g, o.y + d.y * n + d.x * g, last, t); }; return by(0) || (rough ? by(.03f) || by(-.03f) /* askew it leaves the outer slat at its side */ : (by(.03f) && by(-.03f)) || (by(.05f) && by(-.05f)) /* it runs down the gap between two slats, narrow or wide */); }; while (e < .62f) { const float n = e + .04f; if (!on(n) && !on(n + .04f)) break; last = t; e = n; } for (int i = 0; i < 3 && on(e + .01f); i++) e += .01f; return e; };      // a gap between two slats does not end it
        lo = {q.x - .8f, q.y - .8f, z - .2f}; hi = {q.x + .8f, q.y + .8f, z + .35f}; gather(col, lo, hi, near);
        float far16[16]; for (int k = 0; k < 16; k++) far16[k] = along({q.x, q.y, z}, {std::cos(k * PI / 8), std::sin(k * PI / 8), 0});      // once for all: ahead, behind and to both sides of every direction below
        bool arm = false; for (int k = 0; k < 16; k++) {
            float w = k * PI / 8; vec3 d{std::cos(w), std::sin(w), 0}, sd{-d.y, d.x, 0}, o = {q.x, q.y, z};
            arm |= far16[k] + far16[(k + 8) & 15] < .06f; if (far16[k] > .55f) continue;
            // a body is wide: both thighs on the seat, in the middle of a chair, and square to the edge before them. By the line through its middle alone one sat askew on benches, and past the back of a chair with the face to it
            const auto middle = [&](float l, float r) { o = o + sd * (l < r ? -std::min(std::max(0.f, .24f - l), (r - l) / 2) : std::min(std::max(0.f, .24f - r), (l - r) / 2)); return l + r > .30f; }; if (!middle(far16[(k + 4) & 15], far16[(k + 12) & 15])) continue;
            float a = along(o + sd * .14f, d, true), b = along(o - sd * .14f, d, true); if (std::max(a, b) > .55f || std::fabs(a - b) > .10f) continue; if (a != b) { w -= std::atan2(a - b, .28f); d = {std::cos(w), std::sin(w), 0}; sd = {-d.y, d.x, 0}; if (!middle(along(o, sd), along(o, sd * -1.f))) continue; } a = along(o + sd * .14f, d); b = along(o - sd * .14f, d);
            const float fore = along(o, d); if (std::fabs(a - b) > .015f || std::fabs(fore - (a + b) / 2) > .045f) continue;      // no edge there but a corner
            const float back = along(o, d * -1.f); if (fore + back < .20f) continue; const float in = std::min(.24f, (fore + back) * .55f); Perch p; p.p = {o.x + d.x * (fore - in), o.y + d.y * (fore - in), z}; p.yaw = w;
            const vec3 f{o.x + d.x * (fore + .30f), o.y + d.y * (fore + .30f), z}; if (!col.trace({f.x, f.y, z + .1f}, {0, 0, -1}, .85f, h) || std::fabs(h.n.z) < .7f) continue; p.front = {f.x, f.y, z + .1f - h.t}; const float high = z - p.front.z; if (high < .30f || high > .64f || p.front.z > at.z + .32f /* the feet on a chair, and oneself on the bins beside it */) continue;
            if (col.occluded({p.p.x, p.p.y, z + .10f}, {0, 0, 1}, .92f)) continue; const bool desk = under(col, p.front, w); bool tight = col.occluded({o.x + d.x * fore, o.y + d.y * fore, p.front.z + 1.3f}, d, .70f) /* the face to a wall */; for (float g : {0.f, -.14f, .14f}) { const vec3 s_ = p.p + sd * g; if (col.trace(s_ + vec3{0, 0, .28f}, d, .75f, h)) { tight |= !desk || h.t < .12f || col.occluded(s_ + vec3{0, 0, .12f}, d, .36f) || col.occluded(s_ + vec3{0, 0, .42f}, d, .75f); /* the legs may go under a table */ } tight |= col.occluded(s_ + d * in + vec3{0, 0, .05f}, d, desk ? .12f /* its thin legs stand between one's own */ : .42f) || (g != 0 && col.occluded({p.p.x, p.p.y, z + .30f}, sd * (g > 0 ? 1.f : -1.f), .24f)); } if (tight) continue;
            const vec3 to{at.x - p.p.x, at.y - p.p.y, 0}; const float far = length(to); if (off > 0 && dot(d, to) < -.9f * far) continue; /* from right behind it one would go through its back */ float v = far + .55f * (1 - dot(d, to) / std::max(.05f, far)) + (std::fabs(in - .24f) > .08f ? .25f : 0); if (col.occluded({p.p.x, p.p.y, z + .30f}, d * -1.f, .50f)) v -= .45f; else if (z < p.front.z + .40f) v += .05f;
            if (!desk && (col.occluded(o + d * (fore + .02f) + vec3{0, 0, .28f}, d, .70f) || col.occluded({o.x + d.x * (fore + .02f), o.y + d.y * (fore + .02f), p.front.z + .30f}, d, .70f))) v += .6f;      // with the knees to a wall or a hedge only where there is no other seat
            if (v >= score || (!desk && !freeAt(p.front)) || (taken && taken(p))) continue; score = v; best = p; found = true;
        }
        if (!arm) break;      // the first thing in this direction. Over the arm of a chair one comes to its seat
    }
    return found;
}
// Steps: the seat is the front edge of a tread, the feet stand on the second one below it, or on the next where treads are so deep that legs do not reach (Low Plaza: half a metre). It looks down the flight.
static float topOf(const Bvh& c, float x, float y, float z, float up = .5f, float down = .7f) { Bvh::Hit h; return c.trace({x, y, z + up}, {0, 0, -1}, up + down, h) && std::fabs(h.n.z) > .8f ? z + up - h.t : -1e9f; }
bool stepsAt(const Bvh& c, vec3 p, float yaw, Steps& s) {
    const vec3 d{std::cos(yaw), std::sin(yaw), 0}; const auto at = [&](float r) { return topOf(c, p.x + d.x * r, p.y + d.y * r, p.z); }; const float here = at(0); if (std::fabs(here - p.z) > .06f) return false; float e1 = 0, e2 = 0, z1 = 0, z2 = 0;
    int miss = 0; for (float r = .02f; r < 1.2f; r += .02f) { const float z = at(r); if (z < -1e8f) { if (++miss > 3) break; continue; } /* the rounded edge of a tread */ miss = 0; if (!e1) { if (p.z - z > .09f) { if (p.z - z > .22f || r > .50f) return false; e1 = r; z1 = z; } else if (z > p.z + .05f) return false; } else if (z1 - z > .09f) { if (z1 - z > .22f) break; e2 = r; z2 = z; break; } else if (z > z1 + .05f) return false; } if (!e1) return false;
    if (e2 && e2 < .66f) s.foot = std::max(e2 + .075f, .58f), s.drop = p.z - z2; else if (e2 || at(e1 + .30f) > z1 - .05f) s.foot = std::min(e1 + .27f, .50f), s.drop = p.z - z1; else return false;      // the last two steps of a flight end on level ground
    if (!e2 && e1 + .62f > .60f && at(.70f) > z1 - .05f && at(.70f) < z1 + .05f) s.foot = std::max(s.foot, std::min(.60f, e1 + .42f)); s.back = .6f; s.rise = 0; miss = 0; for (float r = .04f; r < .62f; r += .02f) { const float z = at(-r); if (z < -1e8f) { if (++miss > 3) break; continue; } miss = 0; if (z - p.z > .09f) { if (z - p.z < .24f) s.back = r, s.rise = z - p.z; break; } if (z < p.z - .06f) return false; } return true;
}
bool Player::perchStep(float yaw, Perch& best, const std::function<bool(const Perch&)>& taken) const {
    if (s.flying || !s.onGround() || col.empty()) return false; const vec3 at = s.feet; float most = .10f, way = 0; bool any = false;
    for (int k = 0; k < 16; k++) { const float w = k * PI / 8, c = std::cos(w), q = std::sin(w); const float a = topOf(col, at.x + c * .60f, at.y + q * .60f, at.z), b = topOf(col, at.x - c * .60f, at.y - q * .60f, at.z); if (a < -1e8f && b < -1e8f) continue; const float fall = a < -1e8f ? (b - at.z) * 2 : b < -1e8f ? (at.z - a) * 2 : b - a; if (fall > most) most = fall, way = w, any = true; } if (!any) return false;
    // the exact way down is the one square to the edges: between the neighbours that fall as much
    { float x = 0, y = 0; for (int k = -5; k <= 5; k++) { const float w = way + k * PI / 24, c = std::cos(w), q = std::sin(w), a = topOf(col, at.x + c * .60f, at.y + q * .60f, at.z), b = topOf(col, at.x - c * .60f, at.y - q * .60f, at.z); if (a > -1e8f && b > -1e8f && b - a > most - .04f) x += c, y += q; } if (x != 0 || y != 0) way = std::atan2(y, x);
      for (int turn = 0; turn < 2; turn++) { const float c = std::cos(way), q = std::sin(way); float e[2]; bool ok = true; for (int k = 0; k < 2; k++) { const float w = k ? .22f : -.22f; const vec3 o{at.x - q * w, at.y + c * w, at.z}; const float z0 = topOf(col, o.x, o.y, at.z); float r = 0; while (r < .7f) { const float z = topOf(col, o.x + c * r, o.y + q * r, at.z); if (z > -1e8f && z < z0 - .09f) break; r += .01f; } e[k] = r; ok &= r < .7f && z0 > -1e8f && std::fabs(z0 - at.z) < .05f; } if (!ok || std::fabs(e[1] - e[0]) > .3f) break; way -= std::atan2(e[1] - e[0], .44f); } }
    const vec3 d{std::cos(way), std::sin(way), 0}, sd{-d.y, d.x, 0}; float score = 1e9f; bool found = false; Bvh::Hit h;
    for (float r : {0.f, .3f, .6f, .9f}) for (float g : {0.f, .35f, -.35f, .7f, -.7f}) {
        if (r > 0 && g != 0) continue; vec3 q = at + vec3{std::cos(yaw), std::sin(yaw), 0} * r + sd * g; const float z = topOf(col, q.x, q.y, at.z, .75f, .6f); if (z < -1e8f || std::fabs(z - at.z) > .55f) continue; q.z = z; float e = 0; while (e < .55f) { const float t = topOf(col, q.x + d.x * (e + .02f), q.y + d.y * (e + .02f), z); if (t < z - .09f || t < -1e8f) break; e += .02f; } if (e >= .55f) continue;
        for (float in : {.11f, .16f}) {
            Perch p; p.p = {q.x + d.x * (e + .01f - in), q.y + d.y * (e + .01f - in), z}; p.yaw = way; if (std::fabs(topOf(col, p.p.x, p.p.y, z) - z) > .03f || !stepsAt(col, p.p, way, p.on)) continue; p.step = true; bool flat = true; for (float w : {-.22f, .22f}) for (float f : {0.f, p.on.foot}) { const float t = topOf(col, p.p.x + sd.x * w + d.x * f, p.p.y + sd.y * w + d.y * f, z); flat &= std::fabs(t - (f > 0 ? z - p.on.drop : z)) < .05f; } if (!flat) continue;
            const vec3 f = p.p + d * (in + .20f); p.front = {f.x, f.y, topOf(col, f.x, f.y, z)}; if (p.front.z < -1e8f || !freeAt(p.front) || (taken && taken(p))) continue; if (col.occluded({p.p.x, p.p.y, z + .10f}, {0, 0, 1}, .92f) || col.occluded({p.p.x, p.p.y, z + .30f}, d, .75f) || col.occluded({p.p.x, p.p.y, z + .35f}, d * -1.f, .22f)) continue; bool tight = false; for (int w : {-1, 1}) tight |= col.occluded({p.p.x, p.p.y, z + .30f}, sd * float(w), .24f); if (tight) continue;
            const float v = length(vec2{p.p.x - at.x, p.p.y - at.y}) + (r > 0 ? .1f : 0) + (std::fabs(p.on.foot - .64f) > .12f ? .1f : 0) + std::fabs(in - .16f); if (v < score) score = v, best = p, found = true; } }
    (void)h; return found;
}
void Player::sitDown(const Perch& p) { if (sat.on || s.flying) return; sat.on = true; sat.rise = sat.off = false; sat.lean = sat.owed = 0; sat.turns = s.first; sat.t = 0; sat.p = p; sat.from = s.feet; sat.yaw = s.view; sat.gone = 0; v = {0, 0, 0}; vz = 0; }
void Player::stepBack() { if (!sat.on || sat.rise) return; if (sat.t > .5f) return getUp(); sat.rise = sat.off = true; }
void Player::face(float yaw, float dt) { if (!sat.on && s.onGround() && s.speed < .3f) tilt += clampf(wrapped(yaw - tilt) * std::min(1.f, dt * 7), -3.4f * dt, 3.4f * dt); }
void Player::upAtOnce() { if (!sat.on) return; const vec3 f = sat.p.chair ? sat.p.by : sat.p.front; const float w = s.view, p = s.pitch; teleport(f.x, f.y, w * 180 / PI, f.z); s.pitch = p; }
void Player::getUp() {
    if (!sat.on || sat.rise) return; sat.rise = true; if (sat.p.chair) { if (openAt(sat.p.by) || sat.from.z > sat.p.by.z + .1f /* he came over a bag */) sat.from = sat.p.by; /* else between a bag and the next chair: back to where he came from */ return; }
    if (sat.p.tight || under(col, sat.p.front, sat.p.yaw) || !openAt(sat.p.front)) sat.off = true; else sat.from = sat.p.front;      // with a table over his feet he cannot stand up there and walk off: back to where he came from
}
// A chair at a table: up to its back, which one draws out; between it and the table, down, and up to the table with it. The same backwards, and it stays out (inside::chairs)
constexpr float DRAWN = .24f, ROUND = .46f, DOWN = .76f;      // the parts of it: the chair is out, one stands before it, one sits
bool Player::onChair(const Intent& in, float dt, float& turn) {
    if (!sat.rise && sat.t >= .97f && (std::fabs(in.ahead) + std::fabs(in.aside) > .3f || in.jump)) getUp();
    const Perch& P = sat.p; const float was = sat.t; sat.t = clampf(sat.t + (sat.rise ? -dt / 2.0f : dt / 2.6f), 0, 1); const float t = sat.t; const vec3 fwd{std::cos(P.yaw), std::sin(P.yaw), 0};
    const auto at = [&](float q) { if (q < DRAWN) return mix(sat.from, P.by, smoothstep(0, .12f, q)); const float g = smoothstep(DRAWN, ROUND, q); const vec3 side = P.by + fwd * dot(P.front - P.by, fwd); return g < .5f ? mix(P.by, side, g * 2) : mix(side, P.front, g * 2 - 1); };
    const float u = smoothstep(ROUND, DOWN, t), in_ = smoothstep(DOWN + .02f, 1, t), dive = std::sin(PI * u) * .13f; const vec3 g = at(t), hips = mix(P.out, P.p, in_); const float x = mixf(g.x, hips.x, u), y = mixf(g.y, hips.y, u);
    const float to = smoothstep(DRAWN, ROUND, t), to0 = smoothstep(DRAWN, ROUND, was), first = std::atan2(P.out.y - P.by.y, P.out.x - P.by.x); if (!sat.rise && sat.turns) turn = wrapped(P.yaw - sat.yaw) * (to - to0);
    const float eyes = mixf(g.z + STAND * tall, P.p.z + EYES * tall, u) - .13f * tall * sat.lean * u, far = .09f * u + dive; now.p = {x + fwd.x * far, y + fwd.y * far, eyes - STAND * tall}; now.lift = now.dip = now.duck = now.amp = now.steep = 0; last = now; eyeAt = eye(now);
    s.feet = {x, y, g.z}; s.ground = eyes - STAND * tall; s.eye = eyes - s.feet.z; s.vel = {0, 0, 0}; s.speed = s.walk = 0;
    s.jog = s.sprint = s.crouch = s.air = s.climb = s.slope = 0; s.stand = Walker::GROUND; s.sit = std::max(u, 1e-3f) /* never quite 0: his feet are not to stay planted where he is no more (Figure::step) */; s.seat = {x, y, P.p.z}; left = 0;
    { const float a = sat.yaw + wrapped(first - sat.yaw) * smoothstep(0, .12f, t); s.heading = a + wrapped(P.yaw - a) * to; }      // to the chair first, then round to the table
    if (sat.rise && t <= 0) { const float w = s.view, p = s.pitch, h = s.heading; const vec3 f = sat.from; sat.on = false; teleport(f.x, f.y, w * 180 / PI, f.z); s.pitch = p; tilt = h; s.sit = 0; return false; }
    return true;
}
// one frame of it, instead of update(); false when one stands again
bool Player::sitting(const Intent& in, float dt, float& turn) {
    // through his own eyes the view goes round with him; from behind the shoulder it stays: carried round with him the camera ended in the wall behind the bench, or in his neck. Who changes from one to the other meanwhile is turned so that there is something to see
    const bool was1 = s.first; s.view = in.yaw; s.pitch = in.pitch; s.first = !set.third && cam < .5f; if (s.first != was1) { sat.turns = false; const float off = wrapped(sat.p.yaw - in.yaw); sat.owed = s.first ? std::fabs(off) > PI / 2 ? off : 0 : col.occluded(sat.p.p + vec3{0, 0, .6f}, {-std::cos(in.yaw), -std::sin(in.yaw), 0}, 1.f) ? PI : 0; }
    turn = sat.owed * (1 - std::exp(-dt * 9)); sat.owed -= turn; s.jumped = s.landed = false; s.foot = -1; s.step = 0; if (sat.p.chair) return onChair(in, dt, turn);
    if (!sat.rise && sat.t >= .6f && (std::fabs(in.ahead) + std::fabs(in.aside) > .3f || in.jump)) getUp();
    const float was = sat.t; sat.t = clampf(sat.t + (sat.rise ? -dt / RISES : dt / TAKES), 0, 1); const float u = smoothstep(.34f, 1, sat.t), go = smoothstep(0, .42f, sat.t);      // first to the edge of the seat and round, then down
    if (!sat.rise && sat.turns) { const float all = wrapped(sat.p.yaw - sat.yaw), g = smoothstep(0, .62f, sat.t), g0 = smoothstep(0, .62f, was); turn = all * (g - g0); }
    const vec3 a = mix(sat.from, sat.p.front, go); const float x = mixf(a.x, sat.p.p.x, u), y = mixf(a.y, sat.p.p.y, u), dive = std::sin(PI * u) * .13f;      // the chest goes forward on the way down and up
    const float cy = std::cos(sat.p.yaw), sy = std::sin(sat.p.yaw), lean = sat.lean * u, eyes = mixf(a.z + STAND * tall, sat.p.p.z + EYES * tall, u) - .13f * tall * lean, far = .09f * u + dive - .36f * tall * lean; now.p = {x + cy * far, y + sy * far, eyes - STAND * tall}; now.lift = now.dip = now.duck = now.amp = now.steep = 0; last = now; eyeAt = eye(now);
    s.feet = {x, y, mixf(a.z, sat.p.front.z, u)}; s.ground = eyes - STAND * tall; s.eye = eyes - s.feet.z; s.vel = {0, 0, 0}; s.speed = s.walk = s.jog = s.sprint = s.crouch = s.air = s.climb = s.slope = 0; s.stand = Walker::GROUND; s.sit = std::max(u, 1e-3f); s.seat = sat.p.p; s.heading = sat.rise && !sat.off ? sat.p.yaw : sat.yaw + wrapped(sat.p.yaw - sat.yaw) * smoothstep(0, .62f, sat.t); left = 0;
    if (sat.rise && sat.t <= 0) { const float w = s.view, p = s.pitch, t = sat.off ? s.heading : sat.p.yaw; const vec3 f = sat.off ? sat.from : sat.p.front; sat.on = false; teleport(f.x, f.y, w * 180 / PI, f.z); s.pitch = p; tilt = t; s.sit = 0; return false; }
    return true;
}
// A list for --walk that begins with "sit": goes up to every bench and chair of the map from its open sides, sits down, gets up, and tells of those on which one cannot sit or from which one does not get away.
int sitTest(const World& w, Player& me) {
    int bad = 0; for (size_t k = 0; k < w.protos.size(); k++) {
        const std::string& n = w.protos[k].name; if ((n.find("bench") == std::string::npos && n.find("chair") == std::string::npos && n.find("table") == std::string::npos) || n.find("tablet") != std::string::npos || w.inst[k].empty()) continue; int sat = 0, near = 0, stuck = 0; std::string no;
        for (auto& i : w.inst[k]) { bool can = false, reach = false; for (int a = 0; a < 8 && !can; a++) for (float r : {.75f, 1.0f, 1.3f, 1.8f, 2.4f, 3.0f, 3.6f}) { const bool ring = n == "exedra_bench" || n == "goetze_bench"; if (r > 1.5f && !ring) break;      // these two lie round their origin
                const float g = i.yaw + a * PI / 4; const vec3 q{i.p.x + std::cos(g) * r, i.p.y + std::sin(g) * r, i.p.z}; Bvh::Hit h; if (!me.col.trace({q.x, q.y, q.z + .3f}, {0, 0, -1}, .8f, h)) continue; const vec3 f{q.x, q.y, q.z + .3f - h.t}; if (!me.freeAt(f)) continue; me.teleport(f.x, f.y, (ring ? g : g + PI) * 180 / PI, f.z); Intent in; in.yaw = ring ? g : g + PI; for (int t = 0; t < 4; t++) me.update(in, 1 / 60.f); reach = true;
                Perch p; if (!me.perch(in.yaw, p) || length(vec2{p.p.x - i.p.x, p.p.y - i.p.y}) > (ring ? 5.f : 2.2f)) continue; can = true; me.sitDown(p); float turn; for (int t = 0; t < 100; t++) me.sitting(in, 1 / 60.f, turn); if (me.s.sit < .999f) stuck++; me.getUp(); int t = 0; while (t++ < 200 && me.sitting(in, 1 / 60.f, turn)) {} const vec3 was = me.s.feet; in.ahead = 1; in.yaw = std::atan2(was.y - p.p.y, was.x - p.p.x) /* away from the seat */; for (int e = 0; e < 40; e++) me.update(in, 1 / 60.f); if (length(me.s.feet - was) < .25f) { stuck++; char b[64]; snprintf(b, sizeof b, " stuck(%.1f %.1f)", p.p.x, p.p.y); no += b; } break; }
            near += reach; sat += can; if (reach && !can && no.size() < 300) { char b[48]; snprintf(b, sizeof b, " (%.1f %.1f)", i.p.x, i.p.y); no += b; } }
        printf("%-18s %4zu there, %4d within reach, %4d to sit on, %d stuck%s\n", n.c_str(), w.inst[k].size(), near, sat, stuck, no.c_str()); bad += stuck; }
    return bad;
}
