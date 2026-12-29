#include "quad.h"
namespace quad {
using gear::Turn;
namespace {
constexpr float RHO = 1.2f, DISC = .0132f /* m2 swept by one rotor */, KT = 1.52e-6f /* N per (rad/s)2: 1.4 kg at 29,000 turns a minute */, KQ = 2.2e-8f, KV = 205 /* rad/s per volt */, KI = 1 / 205.f, OHM = .15f /* winding, leads, iron */, SPIN = 8e-6f /* kg m2, bell and blades */, PACK = .020f /* ohm */, FULL = 1300 /* mAh */;
constexpr float ZERO = 57 /* (rad/s) per (m/s): at n / ZERO metres a second along its axis a rotor screws itself through the air and pulls no more */, IDLE = 380 /* rad/s, never slower while armed */;
const vec3 I{.0022f, .0026f, .0043f}, CDA{.0088f, .0125f, .026f} /* drag areas of frame, battery and camera seen from ahead, from the side, from above */, MID{-.004f, 0, .011f} /* where the wind takes hold: the battery on top */;
const vec3 AT[4] = {{ARM, -ARM, -.012f}, {-ARM, -ARM, -.012f}, {ARM, ARM, -.012f}, {-ARM, ARM, -.012f}}; const float WAY[4] = {1, -1, -1, 1};
float rnd(uint32_t& s) { s = s * 1664525u + 1013904223u; return float(s >> 8) / 16777216.f * 2 - 1; }
vec3 mul(vec3 a, vec3 b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; } vec3 over(vec3 a, vec3 b) { return {a.x / b.x, a.y / b.y, a.z / b.z}; }
float ask(float push, float along) { push = std::max(push, 0.f); const float k = KT * ZERO * along, q = k * k + 4 * KT * push; return std::max(IDLE, (k + std::sqrt(std::max(q, 0.f))) / (2 * KT)); }      // the speed that gives this push while the air comes along the axis so fast
float volts(float n) { return n / KV + OHM * KQ * n * n / KI; }
}
float open(float used) { const float at[6] = {0, .05f, .5f, .8f, .92f, 1.05f}, v[6] = {4.20f, 4.08f, 3.82f, 3.70f, 3.52f, 3.15f}, x = clampf(used / FULL, 0, 1.05f); int k = 0; while (k < 4 && x > at[k + 1]) k++; return 6 * mixf(v[k], v[k + 1], (x - at[k]) / (at[k + 1] - at[k])); }
void step(Body& b, const Want& want, vec3 wind, float above, uint32_t& seed) {
    const vec3 air = b.t.back(b.v - wind); float duty[4]; vec3 torque;
    // the controller: it compares the turning it has with the turning it should have and shares the difference out among four motors; none may stand still, none can give more than there is (what is wanted of the turn comes first, the height gives way)
    if (want.off) { b.sum = {}; for (float& d : duty) d = 0; }
    else if (want.turtle) for (int k = 0; k < 4; k++) duty[k] = (k < 2) == (want.turtle < 0) ? -.55f : 0;
    else {
        const vec3 e = want.rate - b.w, turning = (b.w - b.last) * (1 / H); const auto calm = [](float x) { return x * std::max(0.f, 1 - std::fabs(x) / 1.2f); }; b.sum = b.sum + vec3{calm(e.x), calm(e.y), calm(e.z)} * H;      // it only gathers what stays wrong for a while, not the way to a new wish, or it would shoot past the mark
        for (float* q : {&b.sum.x, &b.sum.y, &b.sum.z}) *q = clampf(*q, -.5f, .5f);
        const vec3 a = mul(e, {34, 34, 20}) + mul(b.sum, {90, 90, 60}) - mul(turning, {.5f, .5f, .1f}), T = mul(I, a); float p[4], lo = 1e9f, hi = -1e9f;
        const float yaw = clampf(T.z / (4 * KQ / KT), -3.2f, 3.2f); for (int k = 0; k < 4; k++) { p[k] = T.x * AT[k].y / (4 * ARM * ARM) - T.y * AT[k].x / (4 * ARM * ARM) - WAY[k] * yaw; lo = std::min(lo, p[k]); hi = std::max(hi, p[k]); }
        const float most = MOST / 4 * 1.12f, least = KT * IDLE * IDLE, share = std::min(1.f, (most - least) / std::max(hi - lo, 1e-3f)), mid = clampf(want.lift / 4, least - lo * share, most - hi * share);
        for (int k = 0; k < 4; k++) { const float n = ask(mid + p[k] * share, want.exact ? air.z + b.w.x * AT[k].y - b.w.y * AT[k].x : 0); duty[k] = clampf(volts(n) / (want.exact ? b.volts : 22.4f), .05f, 1); }
    }
    b.last = b.w; float amps = .7f, dirt = 0; vec3 force;
    for (int k = 0; k < 4; k++) {
        Rotor& r = b.r[k]; const vec3 u = air + cross(b.w, AT[k]); const float n = std::fabs(r.n), side = std::hypot(u.x, u.y), sag = std::sqrt(std::max(r.push, .15f) / (2 * RHO * DISC)) /* how fast it sucks the air down */, sink = -u.z / sag;
        // it falls into the air it has just thrown down, at about the speed at which that air sinks itself: the wash closes to a ring, the blades cut through swirls, the push flutters. Flying sideways it leaves the wash behind
        const float ring = smoothstep(.22f, .75f, sink) * smoothstep(2.6f, 1.5f, sink) * smoothstep(1.7f, .5f, side / sag); r.dirt += (ring - r.dirt) * H / (ring > r.dirt ? .05f : .24f); r.swirl += rnd(seed) * .56f - r.swirl * H / .04f;
        float f = clampf(1 - u.z * ZERO / std::max(n, 200.f), -.35f, 1.30f); f *= 1 + .13f * smoothstep(.4f, 2.2f, side / sag); f *= std::max(.2f, 1 - r.dirt * (.20f + .27f * r.swirl) - .012f * r.swirl);
        if (const float h = above + (b.t * AT[k]).z; b.t.z.z > .5f && h < .5f) { const float q = .065f / std::max(h, .035f); f *= 1 + .16f * std::min(1.6f, q * q) + .02f * q; }      // on the cushion of its own wash
        const float drag = KQ * n * n * clampf(1 - .45f * u.z * ZERO / std::max(n, 200.f), .35f, 1.35f), back = r.n < 0 ? -1.f : 1.f; r.push = KT * n * n * f * (back < 0 ? -.62f : 1.f);
        r.duty += (duty[k] - r.duty) * std::min(1.f, H / .004f); r.amps = clampf((r.duty * b.volts - r.n / KV) / OHM, -45, 75); const float pull = KI * r.amps; amps += std::max(r.duty * r.amps, -1.f); r.n += (pull - drag * back) / SPIN * H; if (want.off && n < 25) r.n *= .97f;
        const vec3 F{-2.9e-5f * n * u.x, -2.9e-5f * n * u.y, r.push}; force = force + F; torque = torque + cross(AT[k], F); torque.z -= WAY[k] * pull; dirt = std::max(dirt, r.dirt); }      // a rotor in a side wind is dragged along; the motor's pull turns the frame the other way
    b.dirt = dirt; b.amps = amps; b.used += std::max(0.f, amps) * H / 3.6f; b.volts += (open(b.used) - amps * PACK - b.volts) * std::min(1.f, H / .010f);
    const vec3 F = mul(air, CDA) * (-.5f * RHO * length(air)); force = force + F; torque = torque + cross(MID, F) - mul(b.w, {4e-4f, 4e-4f, 3e-4f});
    b.w = b.w + over(torque - cross(b.w, mul(I, b.w)), I) * H; for (float* q : {&b.w.x, &b.w.y, &b.w.z}) *q = clampf(*q, -35, 35); b.v = b.v + (b.t * force * (1 / MASS) - vec3{0, 0, G}) * H;
}
void move(Body& b, const Bvh& world) {
    static std::vector<Bvh::Tri> near; near.clear(); b.hit = 0; b.touches = false; const float far = length(b.v) * H, box = .19f + far; world.query(b.p - vec3{box, box, box}, b.p + vec3{box, box, box}, [&](const Bvh::Tri& t) { near.push_back(t); });
    struct Knob { vec3 at; float r; }; static const Knob K[6] = {{{ARM, -ARM, .002f}, .040f}, {{-ARM, -ARM, .002f}, .040f}, {{ARM, ARM, .002f}, .040f}, {{-ARM, ARM, .002f}, .040f}, {{-.012f, 0, .018f}, .040f}, {{.062f, 0, -.004f}, .026f}};      // the guards it does not have: round each motor, battery, camera
    const int n = near.empty() ? 1 : 1 + int((far + length(b.w) * .15f * H) / .022f); const float dt = H / n;
    for (int s = 0; s < n; s++) {
        b.p = b.p + b.v * dt; const float l = length(b.w); if (l > 1e-5f) b.t = b.t * gear::about(b.w, l * dt); if (near.empty()) return;
        for (int turn = 0; turn < 3; turn++) { bool any = false; for (int k = 0; k < 6; k++) {
            const vec3 arm = b.t * K[k].at, p = b.p + arm; float d = K[k].r; vec3 m; for (const auto& t : near) { const vec3 a = p - t.a; const float e11 = dot(t.e1, t.e1), e12 = dot(t.e1, t.e2), e22 = dot(t.e2, t.e2), q1 = dot(a, t.e1), q2 = dot(a, t.e2), den = std::max(1e-12f, e11 * e22 - e12 * e12); float u = (e22 * q1 - e12 * q2) / den, w = (e11 * q2 - e12 * q1) / den;
                if (u < 0 || w < 0 || u + w > 1) { float bu = 0, bw = 0, best = 1e9f; const auto at = [&](float x, float y) { const vec3 r = a - t.e1 * x - t.e2 * y; const float q = dot(r, r); if (q < best) best = q, bu = x, bw = y; }; at(clampf(q1 / std::max(1e-9f, e11), 0, 1), 0); at(0, clampf(q2 / std::max(1e-9f, e22), 0, 1)); const vec3 e = t.e2 - t.e1; const float z = clampf(dot(a - t.e1, e) / std::max(1e-9f, dot(e, e)), 0, 1); at(1 - z, z); u = bu; w = bw; }
                const vec3 r = a - t.e1 * u - t.e2 * w; const float q = length(r); if (q < d && q > 1e-5f) d = q, m = r * (1 / q); }
            if (d >= K[k].r) continue; any = b.touches = true; b.p = b.p + m * std::max(0.f, K[k].r - d - .0005f) * .8f;
            const vec3 c = arm - m * d; const auto give = [&](vec3 way) { const vec3 q = b.t.back(cross(c, way)); return 1 / MASS + dot(cross(b.t * over(q, I), c), way); }; const auto shove = [&](vec3 J) { b.v = b.v + J * (1 / MASS); b.w = b.w + over(b.t.back(cross(c, J)), I); };
            const vec3 v = b.v + cross(b.t * b.w, c); const float in = dot(v, m); if (in >= 0) continue; b.hit = std::max(b.hit, -in); const float J = (1 + (in < -.8f ? .30f : 0.f)) * -in / give(m); shove(m * J); if (k < 4 && in < -2) b.r[k].n *= .55f;      // the blades strike: that motor nearly stops
            const vec3 v2 = b.v + cross(b.t * b.w, c), slide = v2 - m * dot(v2, m); const float q = length(slide); if (q > 1e-4f) { const vec3 way = slide * (1 / q); shove(way * -std::min(.45f * J, q / give(way))); } } if (!any) break; }
    }
}
}
