// See treads.h.
#include "treads.h"
#include "bvh.h"
#include "player.h"
#include <algorithm>
#include <cmath>
#include <cstring>
namespace treads {
namespace {
int rays = 0;
constexpr int THIGH[2] = {30, 34}; constexpr float MID = .07f;      // the middle of a shoe lies so far before the ankle
struct Mat { vec3 x, y, z, p; };      // what the axes become, and where the joint is
Mat bone(const Bones& B, int build, int k) { const float* m = B.m[k]; const vec3 r = personRestOf(build, k); return {{m[0], m[4], m[8]}, {m[1], m[5], m[9]}, {m[2], m[6], m[10]}, {m[0] * r.x + m[1] * r.y + m[2] * r.z + m[3], m[4] * r.x + m[5] * r.y + m[6] * r.z + m[7], m[8] * r.x + m[9] * r.y + m[10] * r.z + m[11]}}; }
void put(Bones& B, int build, int k, const Mat& a) { const vec3 r = personRestOf(build, k), t = a.p - (a.x * r.x + a.y * r.y + a.z * r.z); const float m[12] = {a.x.x, a.y.x, a.z.x, t.x, a.x.y, a.y.y, a.z.y, t.y, a.x.z, a.y.z, a.z.z, t.z}; memcpy(B.m[k], m, sizeof m); }
// turned so that direction a comes to b, by the shortest way
Mat turned(const Mat& m, vec3 a, vec3 b) { a = normalize(a); b = normalize(b); const vec3 c = cross(a, b); const float d = dot(a, b), k = 1 / std::max(1e-3f, 1 + d); const auto go = [&](vec3 v) { return v * d + cross(c, v) + c * (dot(c, v) * k); }; return {go(m.x), go(m.y), go(m.z), m.p}; }
// the ankle to a place, the knee where it was as nearly as that goes, the foot turned as it was -> what is missing when the leg is too short
void leg(Bones& B, int build, int thigh, vec3 to) {
    Mat T = bone(B, build, thigh), C = bone(B, build, thigh + 1), F = bone(B, build, thigh + 2), O = bone(B, build, thigh + 3); const vec3 h = T.p, d = to - h; const float l1 = length(C.p - h), l2 = length(F.p - C.p), D = length(d), L = clampf(D, .25f, (l1 + l2) * .998f); const vec3 u = d * (1 / std::max(D, 1e-4f));
    vec3 f = C.p - h; f = f - u * dot(f, u); f = f + (F.x - u * dot(F.x, u)) * .02f; f = normalize(f); const float a = (l1 * l1 - l2 * l2 + L * L) / (2 * L), e = std::sqrt(std::max(0.f, l1 * l1 - a * a)); const vec3 knee = h + u * a + f * e, an = h + u * L;
    const Mat T2 = turned(T, C.p - h, knee - h); Mat C2 = turned(C, F.p - C.p, an - knee); C2.p = knee; const vec3 toe = O.p - F.p; F.p = an; O.p = an + toe; put(B, build, thigh, T2); put(B, build, thigh + 1, C2); put(B, build, thigh + 2, F); put(B, build, thigh + 3, O);
}
void lower(Bones& b, float by) { for (int k = 0; k < PB_BONES; k++) b.m[k][11] -= by; }
// by how much the hips have to come down for a foot to get there
float short_(const Bones& b, int build, int thigh, vec3 to) { const vec3 h = bone(b, build, thigh).p; const float R = (length(personRestOf(build, thigh + 1) - personRestOf(build, thigh)) + length(personRestOf(build, thigh + 2) - personRestOf(build, thigh + 1))) * .992f, across = length(vec2{to.x - h.x, to.y - h.y}); return h.z - to.z - std::sqrt(std::max(.01f, R * R - across * across)); }
}
float share(float v) { static const float V[4] = {.5f, 1.3f, 2, 2.6f}, D[4] = {.68f, .62f, .58f, .40f}; if (v < .1f) return 1; int k = 0; while (k < 2 && v > V[k + 1]) k++; return mixf(D[k], D[k + 1], clampf((v - V[k]) / (V[k + 1] - V[k]), 0, 1)); }      // as dutyAt() of person.cpp
int asked() { const int n = rays; rays = 0; return n; }
void sit(Bones& b, const PersonDraw& who, vec3 p, float yaw, vec3 seat, float seatYaw) {
    const vec3 F{std::cos(yaw), std::sin(yaw), 0}, N{-F.y, F.x, 0}, A{std::cos(seatYaw), std::sin(seatYaw), 0}; vec3 at[2]; float far[2]; for (int k = 0; k < 2; k++) { const vec3 a = bone(b, who.build, THIGH[k] + 2).p; at[k] = p + F * (a.x * who.wide) + N * (a.y * who.wide); far[k] = dot(at[k] - seat, A); }
    const float more = std::max(0.f, .615f - std::min(far[0], far[1])); vec3 to[2]; float need = 0; for (int k = 0; k < 2; k++) { const vec3 q = at[k] + A * more - p; to[k] = {dot(q, F) / who.wide, dot(q, N) / who.wide, personRestOf(who.build, THIGH[k] + 2).z + (seat.z - .312f - p.z) / who.height}; need = std::max(need, short_(b, who.build, THIGH[k], to[k])); }
    lower(b, std::min(need, .25f)); for (int k = 0; k < 2; k++) leg(b, who.build, THIGH[k], to[k]);
}
void walk(Feet& s, Bones& b, const Bvh* world, vec3 p, float yaw, const PersonDraw& who, float phase, float duty, bool stairs, float dt, bool fresh) {
    const float moved = length(vec2{p.x - s.was.x, p.y - s.was.y}); float turn = phase - s.phase; turn -= std::floor(turn); if (!s.any || moved > 1.5f) fresh = true;
    if (!fresh && turn > .002f && turn < .4f) { const float l = moved / turn; s.stride = s.stride > 0 ? mixf(s.stride, clampf(l, .3f, 2), .15f) : clampf(l, .3f, 2); } s.was = p; s.phase = phase; s.any = true; if (fresh) s.stride = 0, s.drop = 0, s.much = stairs; else s.much = clampf(s.much + (stairs ? dt : -dt) / .25f, 0, 1);
    if (s.much <= 0) { s.any = false; return; }
    const vec3 F{std::cos(yaw), std::sin(yaw), 0}, N{-F.y, F.x, 0}; const float stride = s.stride > 0 ? s.stride : 1.f; Bvh::Hit hit;
    const auto floor_ = [&](float x, float y, float z, float up, float down) { rays++; if (world) return world->trace({x, y, z + up}, {0, 0, -1}, up + down, hit) ? z + up - hit.t : -1e9f; return floorUnder({x, y, z}, up, down); };
    // how far along F the middle of a shoe has to go so that all of it stands on one tread, and how high that is
    const auto tread = [&](vec3 q, float& g) {
        constexpr int M = 15; constexpr float D = .05f; float z[M]; bool step = false; for (int k = 0; k < M; k++) { const float f = floor_(q.x + F.x * (k - M / 2) * D, q.y + F.y * (k - M / 2) * D, p.z, .6f, .8f); z[k] = f > -1e8f ? f : k ? z[k - 1] : p.z; if (k > 3 && k < M - 3) step |= std::fabs(z[k] - z[k - 1]) > .045f; }
        g = z[M / 2]; if (!step) return 0.f; float best = .3f, at = 0; for (int a = 0; a < M;) { int e = a; while (e + 1 < M && std::fabs(z[e + 1] - z[e]) < .045f) e++; const float x0 = a ? (a - M / 2 - .5f) * D : -9, x1 = e < M - 1 ? (e - M / 2 + .5f) * D : 9; if (x1 - x0 > .2f) { const float c = x1 - x0 < .34f ? (x0 + x1) / 2 : clampf(0, x0 + .16f, x1 - .16f); if (std::fabs(c) < best) best = std::fabs(c), at = c, g = z[std::min(e, std::max(a, M / 2 + int(std::lround(c / D))))]; } a = e + 1; } return at; };
    vec3 to[2]; float need = 0; for (int k = 0; k < 2; k++) {
        const vec3 a = bone(b, who.build, THIGH[k] + 2).p; const float up = std::max(0.f, a.z - personRestOf(who.build, THIGH[k] + 2).z) * who.height, rest = personRestOf(who.build, THIGH[k] + 2).z * who.height; const vec3 now = p + F * (a.x * who.wide + MID) + N * (a.y * who.wide); auto& f = s.f[k]; float u = phase + (k ? .5f : 0); u -= std::floor(u); const bool down = u < duty || duty >= 1; vec3 at; float g;
        if (down) {
            if (!f.down && !fresh && duty < 1 && f.part > .8f && length(vec2{now.x - f.last.x, now.y - f.last.y}) < .3f) f.at = f.last, f.z = f.lastZ; else if (!f.down || fresh || length(vec2{now.x - f.at.x, now.y - f.at.y}) > .38f) { const float m = tread(now, g); f.at = now + F * m; f.z = g; }
            f.down = true; at = f.at; g = f.z;
        } else {      // on its way it makes for the middle of the tread on which it will stand, and stays above the edges between
            const float left = 1 - u, part = clampf((u - duty) / std::max(.1f, 1 - duty), 0, 1), e = smoothstep(.05f, .9f, part); const vec3 land = p + F * (left * stride + .5f * duty * stride + .03f) + N * (a.y * who.wide); if (fresh || f.down || std::fabs(part - f.looked) > .22f) { float g1; const float m = tread(land, g1); f.last = land + F * m; f.lastZ = g1; f.looked = part; if (fresh) f.at = now, f.z = g1; } const float g1 = f.lastZ;
            const vec3 from{f.at.x, f.at.y, 0}, goal = f.last; at = mix(from, vec3{goal.x, goal.y, 0}, smoothstep(0, 1, part)); g = mixf(f.z, g1, e); for (float x : {-.10f, .16f}) { const float z = floor_(at.x + F.x * x, at.y + F.y * x, p.z, .6f, .8f); if (z > g + up - .02f && z < p.z + .5f) g = z - up + .02f; } f.down = false; f.part = part;
        }
        const vec3 q{at.x - p.x, at.y - p.y, 0}; const vec3 t{(dot(q, F) - MID) / who.wide, dot(q, N) / who.wide, (g + rest + up - p.z) / who.height}; to[k] = mix(a, t, s.much); need = std::max(need, short_(b, who.build, THIGH[k], to[k]));
    }
    need = clampf(need, 0, .22f); if (fresh) s.drop = need, s.sinks = 0; else { constexpr float W = 13; const float h = std::min(dt, .04f), x = s.drop - need, v = s.sinks, e = std::exp(-W * h), c = v + W * x; s.drop = need + (x + c * h) * e; s.sinks = (v - W * c * h) * e; } lower(b, s.drop); for (int k = 0; k < 2; k++) leg(b, who.build, THIGH[k], to[k]);
}
}
