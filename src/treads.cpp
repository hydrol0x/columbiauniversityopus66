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
void leg(Bones& B, int build, int thigh, vec3 to, float turn = 0 /* of the foot about its ankle, the knee goes half of the way with it */) {
    Mat T = bone(B, build, thigh), C = bone(B, build, thigh + 1), F = bone(B, build, thigh + 2), O = bone(B, build, thigh + 3); const vec3 h = T.p, d = to - h; const float l1 = length(C.p - h), l2 = length(F.p - C.p), D = length(d), L = clampf(D, .25f, (l1 + l2) * .998f); const vec3 u = d * (1 / std::max(D, 1e-4f));
    vec3 f = C.p - h; f = f - u * dot(f, u); f = f + (F.x - u * dot(F.x, u)) * .02f; if (turn != 0) { const float c = std::cos(turn * .5f), n = std::sin(turn * .5f); f = f * c + cross(u * -1.f, f) * n; } f = normalize(f); const float a = (l1 * l1 - l2 * l2 + L * L) / (2 * L), e = std::sqrt(std::max(0.f, l1 * l1 - a * a)); const vec3 knee = h + u * a + f * e, an = h + u * L;
    const Mat T2 = turned(T, C.p - h, knee - h); Mat C2 = turned(C, F.p - C.p, an - knee); C2.p = knee; vec3 toe = O.p - F.p; if (turn != 0) { const float c = std::cos(turn), n = std::sin(turn); const auto go = [&](vec3 v) { return vec3{v.x * c - v.y * n, v.x * n + v.y * c, v.z}; }; toe = go(toe); for (Mat* m : {&F, &O}) m->x = go(m->x), m->y = go(m->y), m->z = go(m->z); } F.p = an; O.p = an + toe; put(B, build, thigh, T2); put(B, build, thigh + 1, C2); put(B, build, thigh + 2, F); put(B, build, thigh + 3, O);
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
// A thigh is a round beam from the hip to the knee. Whatever of a hand is in it or hangs under it says how far the hand has to go up, across the beam; then the arm is bent anew, and the hand laid along the cloth with the fingers ahead
void lay(Bones& b, const PersonDraw& who, bool held, bool both) {
    constexpr int ARM = 7, HAND = 11, TIP[4] = {11, 13, 15, 17}; const float R0 = who.low == 2 || who.low == 3 || who.low == 4 ? .100f : .094f, R1 = R0 - .022f; vec3 hip[2], along[2], n[2]; float L[2]; for (int t = 0; t < 2; t++) { hip[t] = bone(b, who.build, THIGH[t]).p; const vec3 d = bone(b, who.build, THIGH[t] + 1).p - hip[t]; L[t] = length(d); along[t] = d * (1 / std::max(L[t], .1f)); n[t] = normalize(vec3{0, 0, 1} - along[t] * along[t].z); }
    Mat m[2][11]; float on[2] = {0, 0}; int whose[2] = {0, 1}; for (int s = 0; s < 2; s++) for (int k = 0; k < 11; k++) m[s][k] = bone(b, who.build, ARM + 12 * s + k);
    const auto most = [&](int s, vec3 by, float& l, int& t_) { l = 0; for (int t = 0; t < 2; t++) for (int k = 0; k < 7; k++) {      // wrist, knuckles and the ends of thumb and fingers
            const int K = k < 4 ? TIP[k] : TIP[k - 3]; const Mat& h = m[s][K - ARM]; vec3 q = h.p; const Mat& w = m[s][HAND - ARM]; if (!k) q = q + (m[s][5 + 4].p - w.p) * .45f; else if (k > 3) q = q + (q - m[s][K - ARM - 1].p) * .85f; q = q + by; const vec3 e = q - hip[t]; const float u = dot(e, along[t]); if (u < .02f || u > L[t] + .03f) continue; const vec3 a = cross(n[t], along[t]); const float y = std::fabs(dot(e, a)), z = dot(e, n[t]), R = mixf(R0, R1, clampf(u / L[t], 0, 1)) + (k ? .010f : .020f); if (y >= R) continue; const float w_ = (std::sqrt(R * R - y * y) - z) * (z < 0 ? smoothstep(R, .6f * R, y) : 1); if (w_ > l) l = w_, t_ = t; } };
    for (int s = 0; s < 2; s++) most(s, {0, 0, 0}, on[s], whose[s]); if (both) { const int s = on[1] > on[0]; on[1 - s] = on[s]; whose[1 - s] = whose[s]; }
    for (int s = 0; s < 2; s++) { if (on[s] < .002f) continue; const int t = whose[s]; const float w = (s && held) || both ? 0 : smoothstep(0, .06f, on[s]); Mat& H = m[s][4];
        if (w > 0) { const vec3 f = m[s][10].p - H.p, flat = normalize(f - n[t] * dot(f, n[t])), ahead = normalize(flat + along[t] * (.5f + (dot(flat, along[t]) < 0 ? .8f : 0))), to = normalize(mix(normalize(f), ahead - n[t] * .10f, w)); const Mat H2 = turned(H, f, to); const auto go = [&](vec3 v) { return H2.x * dot(v, H.x) + H2.y * dot(v, H.y) + H2.z * dot(v, H.z); }; const vec3 c = H.p; for (int k = 4; k < 11; k++) { Mat& q = m[s][k]; const vec3 e = q.p - c; q = {go(q.x), go(q.y), go(q.z), c + go(e)}; } int t2 = t; most(s, {0, 0, 0}, on[s], t2); }
        const vec3 by = n[t] * std::min(on[s], .30f), sh = m[s][0].p, el = m[s][2].p, wr = m[s][4].p, to = wr + by, d = to - sh; const float l1 = length(el - sh), l2 = length(wr - el), D = clampf(length(d), .12f, (l1 + l2) * .998f); const vec3 u = d * (1 / std::max(1e-4f, length(d))); vec3 e = el - sh; e = normalize(e - u * dot(e, u) + vec3{-.02f, s ? -.03f : .03f, 0}); e = normalize(e - u * dot(e, u)); const float x = (l1 * l1 - l2 * l2 + D * D) / (2 * D), y = std::sqrt(std::max(0.f, l1 * l1 - x * x)); const vec3 el2 = sh + u * x + e * y, wr2 = sh + u * D;
        for (int k = 0; k < 2; k++) { const Mat q = turned(m[s][k], el - sh, el2 - sh); const vec3 o = m[s][k].p - sh; m[s][k] = q; m[s][k].p = k ? sh + normalize(el2 - sh) * length(o) : sh; } for (int k = 2; k < 4; k++) { const float l = length(m[s][k].p - el); m[s][k] = turned(m[s][k], wr - el, wr2 - el2); m[s][k].p = el2 + normalize(wr2 - el2) * l; } for (int k = 4; k < 11; k++) m[s][k].p = m[s][k].p + (wr2 - wr); for (int k = 0; k < 11; k++) put(b, who.build, ARM + 12 * s + k, m[s][k]); }
}
PersonIn gives(PersonIn in, float side, float much) { in.turn *= 1 - 1.15f * much; in.stoop -= .16f * much; in.tilt -= .16f * side * much; in.lookYaw *= 1 - .18f * much; return in; }
namespace {
struct Shell { vec3 p[7]; float r[7]; int n = 0; void add(vec3 q, float w) { p[n] = q; r[n++] = w; } };      // skull and hair, chin and nose, the peak of a cap, headphones: balls, as the head is made
Shell shell(const PersonDraw& d, const Sits& s, float much) {
    Shell o; Bones b; personPose(gives(s.in, s.side, much), b); const float* m = b.m[PB_HEAD]; const float c = std::cos(s.yaw), n = std::sin(s.yaw); const auto at = [&](float x, float y, float z, float r) { const float X = (m[0] * x + m[1] * y + m[2] * z + m[3]) * d.wide, Y = (m[4] * x + m[5] * y + m[6] * z + m[7]) * d.wide, Z = m[8] * x + m[9] * y + m[10] * z + m[11]; o.add(s.p + vec3{c * X - n * Y, n * X + c * Y, Z} * d.height, r); };
    at(0, 0, 1.675f, .112f); at(.04f, 0, 1.612f, .080f); if (d.capOn == 2) at(.165f, .045f, 1.668f, .045f), at(.165f, -.045f, 1.668f, .045f), at(.11f, 0, 1.675f, .05f); if (d.muffs) at(-.005f, .10f, 1.635f, .038f), at(-.005f, -.10f, 1.635f, .038f); return o; }
}
float between(const PersonDraw& a, const Sits& A, const PersonDraw& b, const Sits& B) {
    const Shell s[2][2] = {{shell(a, A, 0), shell(a, A, 1)}, {shell(b, B, 0), shell(b, B, 1)}}; const auto room = [&](float w) { float l = 9; for (int i = 0; i < s[0][0].n; i++) for (int j = 0; j < s[1][0].n; j++) l = std::min(l, length(mix(s[0][0].p[i], s[0][1].p[i], w) - mix(s[1][0].p[j], s[1][1].p[j], w)) - s[0][0].r[i] - s[1][0].r[j] - (i == 1 && j == 1 ? .03f : 0.f) /* faces keep more */); return l; };
    if (room(0) >= REACH) return 0; float lo = 0, hi = 1.6f /* in a crowded row */; if (room(hi) < REACH) return hi; for (int k = 0; k < 6; k++) { const float w = (lo + hi) / 2; (room(w) < REACH ? lo : hi) = w; } return hi;
}
void stay(Planted& s, Bones& b, vec3 p, float yaw, const PersonDraw& who, bool stands, float dt, bool fresh) {
    if (!stands && s.on <= 0) { s.any = false; return; } dt = std::min(dt, .1f); const vec3 F{std::cos(yaw), std::sin(yaw), 0}, N{-F.y, F.x, 0}; vec3 want[2]; float to[2], up[2], far[2];
    for (int k = 0; k < 2; k++) { const Mat a = bone(b, who.build, THIGH[k] + 2); want[k] = p + F * (a.p.x * who.wide) + N * (a.p.y * who.wide); to[k] = yaw + std::atan2(a.x.y, a.x.x); up[k] = a.p.z; }
    if (fresh || !s.any || length(vec2{want[0].x - s.f[0].at.x, want[0].y - s.f[0].at.y}) > .9f) { for (int k = 0; k < 2; k++) s.f[k] = {want[k], want[k], to[k], to[k], 1, 9}; s.on = stands && fresh ? 1.f : 0.f; s.drop = 0; s.any = true; }
    s.on = clampf(s.on + (stands ? dt : -dt) / .16f, 0, 1); const float T = .36f;
    for (int k = 0; k < 2; k++) { auto& f = s.f[k]; f.rests += dt; far[k] = length(vec2{want[k].x - f.at.x, want[k].y - f.at.y}) + .20f * std::fabs(std::remainder(to[k] - f.yaw, 2 * PI)); }
    if (stands && s.f[0].t >= 1 && s.f[1].t >= 1) { const int k = far[1] > far[0]; auto& f = s.f[k]; if (far[k] > .055f && (f.rests > .18f || far[k] > .16f)) f.from = f.at, f.was = f.yaw, f.t = 0; }      // the one that stands worse; the other bears them meanwhile
    float need = 0; vec3 at[2]; float turn[2]; for (int k = 0; k < 2; k++) { auto& f = s.f[k]; float lift = 0; if (f.t < 1) { f.t = std::min(1.f, f.t + dt / T); const float e = f.t * f.t * (3 - 2 * f.t), l = length(vec2{want[k].x - f.from.x, want[k].y - f.from.y}) + .20f * std::fabs(std::remainder(to[k] - f.was, 2 * PI)); f.at = mix(f.from, want[k], e); f.yaw = f.was + std::remainder(to[k] - f.was, 2 * PI) * e; lift = (.018f + .20f * std::min(l, .2f)) * std::sin(PI * f.t); if (f.t >= 1) f.rests = 0; }
        const vec3 q = f.at - p; const float on = s.on * s.on * (3 - 2 * s.on); const Mat a = bone(b, who.build, THIGH[k] + 2); at[k] = mix(a.p, vec3{dot(q, F) / who.wide, dot(q, N) / who.wide, up[k] + lift / who.height}, on); turn[k] = std::remainder(f.yaw - to[k], 2 * PI) * on; need = std::max(need, short_(b, who.build, THIGH[k], at[k])); }
    s.drop += (clampf(need, 0, .12f) - s.drop) * (fresh ? 1 : 1 - std::exp(-dt * 14)); lower(b, s.drop); for (int k = 0; k < 2; k++) leg(b, who.build, THIGH[k], at[k], turn[k]);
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
