// See camfeel.h. Everything here comes from what the walker and the aim do, nothing is thrown by dice, and the same turn gives the same picture at any frame rate: the springs run in steps of about 1/480 s.
#include "camfeel.h"
static float near0(float a) { return std::remainder(a, 2 * PI); }
void CamFeel::turn(Camera& c, const Walker& s, float dt) {
    const float k = mode == DIRECT ? 0 : clampf(strength, 0, 1), deg = PI / 180; if (k <= 0) { on = false; return; }
    if (!on || std::fabs(near0(c.yaw - aimY)) > 2.5f) { *this = [&] { CamFeel n; n.mode = mode; n.strength = strength; n.on = true; n.aimY = n.zoneY = n.yaw.x = c.yaw; n.aimP = n.zoneP = n.pitch.x = c.pitch; n.vx = s.vel.x; n.vy = s.vel.y; return n; }(); }
    const bool body = mode == BODY; const float zone = body ? 4 * deg * k : 0, w = body ? 15.f / (.35f + k) : 2 / (.02f + .16f * k), z = body ? .58f : 1.f;      // half behind by 2 z / w: 0.10 s at the usual strength, 0.14 s at the full one (soft: 0.12 and 0.18 s)
    const float dy = near0(c.yaw - aimY), dp = c.pitch - aimP, y0 = aimY, p0 = aimP, ax = dt > 0 ? (s.vel.x - vx) / dt : 0, ay = dt > 0 ? (s.vel.y - vy) / dt : 0; const int n = std::max(1, int(std::ceil(dt * 480))); const float h = dt / n; const float side = s.vel.x * std::sin(c.yaw) - s.vel.y * std::cos(c.yaw);
    if (body && s.landed) kick.v -= .33f * k * std::min(7.f, s.landSpeed); if (body && s.jumped) kick.v += .25f * k;
    for (int i = 1; i <= n && dt > 0; i++) {
        aimY = y0 + dy * i / n; aimP = p0 + dp * i / n;
        // the free zone: a small turn of the aim moves nothing at first, then the picture settles on it
        zoneY = clampf(zoneY, aimY - zone, aimY + zone); zoneP = clampf(zoneP, aimP - zone * .6f, aimP + zone * .6f); const float home = 1 - std::exp(-h / .55f); if (body) { zoneY += (aimY - zoneY) * home; zoneP += (aimP - zoneP) * home; }
        yaw.step(zoneY, w, z, h); pitch.step(zoneP, w * 1.15f, z, h); const float far = 38 * deg; yaw.x = clampf(yaw.x, aimY - far, aimY + far); pitch.x = clampf(pitch.x, aimP - far, aimP + far);
        if (body) { roll.step(clampf(-yaw.v * .035f + side * .008f, -5 * deg, 5 * deg) * k, 7, .7f, h); kick.step(0, 15, .4f, h); px.step(clampf(-ax / 144, -.05f, .05f) * k, 12, .7f, h); py.step(clampf(-ay / 144, -.05f, .05f) * k, 12, .7f, h);
            effort += (smoothstep(2, 6, s.speed) - effort) * (1 - std::exp(-h / (s.speed > 2 ? 9.f : 18.f))); breath += h * (.26f + .34f * effort); breath -= std::floor(breath); clock += h; } }
    vx = s.vel.x; vy = s.vel.y; aimY = c.yaw = aimY; const float turns = std::round(aimY / (2 * PI)); if (turns != 0) { const float t = turns * 2 * PI; aimY -= t; zoneY -= t; yaw.x -= t; }
    c.yaw = yaw.x; c.pitch = pitch.x;
    if (body) {
        // every heel gives a knock that dies away within the step; over the two steps of a stride the shoulders swing
        const float on = s.flying ? 0 : s.onGround() ? smoothstep(.15f, 1.f, s.speed) : 0, hard = on * (.18f + .16f * std::min(s.speed, 6.f)) * (s.fell.kind == Walker::STAIR_DOWN ? 1.4f : 1) * (s.first ? 1 : .4f) * k * deg, st = 2 * s.phase - std::floor(2 * s.phase), knock = std::exp(-5 * st) * std::sin(13 * st) * (1 - st), swing = 2 * PI * s.phase;
        const float quiet = (s.first ? 1 : .5f) * k * deg, t = clock; c.pitch += -1.3f * hard * knock + kick.x + quiet * ((.16f + .5f * effort) * std::sin(2 * PI * breath) + .035f * std::sin(6.9f * t) + .025f * std::sin(11.3f * t + 1)); c.yaw += .55f * hard * std::sin(swing) + quiet * (.05f * std::sin(4.7f * t + 2) + .03f * std::sin(9.1f * t));
        c.roll += roll.x + .5f * hard * std::sin(swing + .7f) + quiet * .06f * std::sin(3.1f * t); c.fov = std::min(92.f, c.fov + 12 * k); }
    c.pitch = clampf(c.pitch, -1.54f, 1.54f);
}
void CamFeel::shift(Camera& c, const Walker& s, float) const {
    if (mode != BODY || strength <= 0) return; const float on = s.onGround() && !s.flying ? smoothstep(.15f, 1.f, s.speed) : 0, st = 2 * s.phase - std::floor(2 * s.phase); c.p += vec3{px.x, py.x, -on * strength * (.006f + .004f * std::min(s.speed, 6.f)) * std::exp(-4 * st) * std::sin(PI * st) * 2};
}
