// See life.h. Tried out first in tools/person/life/proto.py, with pictures in docs/life.
#include "life.h"
#include "people.h"
#include "person.h"
#include <algorithm>
#include <map>
#include <queue>
namespace {
// The ball of an eye: the sphere that its corners lie on, without the front, where the iris is hollow
bool ballOf(const std::vector<vec3>& e, float side, vec3& c, float& R) {
    float front = -1e9f; for (auto& p : e) if (p.y * side > 0) front = std::max(front, p.x); double M[4][5] = {{0}}; int n = 0;
    for (auto& p : e) if (p.y * side > 0 && p.x < front - .0035f) { const double r[5] = {2 * p.x, 2 * p.y, 2 * (p.z - 1.6), 1, double(p.x) * p.x + double(p.y) * p.y + (p.z - 1.6) * (p.z - 1.6)}; for (int i = 0; i < 4; i++) for (int j = 0; j < 5; j++) M[i][j] += r[i] * r[j]; n++; } if (n < 8) return false;
    for (int i = 0; i < 4; i++) { int k = i; for (int j = i + 1; j < 4; j++) if (std::fabs(M[j][i]) > std::fabs(M[k][i])) k = j; std::swap(M[i], M[k]); if (std::fabs(M[i][i]) < 1e-15) return false; for (int j = 0; j < 4; j++) if (j != i) { const double f = M[j][i] / M[i][i]; for (int q = i; q < 5; q++) M[j][q] -= f * M[i][q]; } }
    const double x = M[0][4] / M[0][0], y = M[1][4] / M[1][1], z = M[2][4] / M[2][2], w = M[3][4] / M[3][3], r2 = w + x * x + y * y + z * z; if (r2 <= 0) return false; c = {float(x), float(y), float(z + 1.6)}; R = float(std::sqrt(r2)); return R > .008f && R < .025f;
}
// Between the lids: the lower and the upper edge as angles round the ball, slice by slice from its inner to its outer end
struct Slit { static constexpr int N = 31; float half = 0; int a = -1, b = -1; float lo[N], up[N];
    void at(float y, float& l, float& u) const { const float s = clampf((y + half) / (2 * half) * (N - 1), float(a), float(b)); const int k = std::min(int(s), b - 1); const float f = s - float(k); l = mixf(lo[k], lo[k + 1], f); u = mixf(up[k], up[k + 1], f); } float y(int k) const { return -half + 2 * half * float(k) / (N - 1); } };
bool slitOf(const LifePart& h, vec3 c, float R, Slit& s) {
    s.half = R * 1.35f; std::vector<std::array<vec3, 3>> near; for (size_t k = 0; k + 2 < h.tri.size(); k += 3) { std::array<vec3, 3> q; bool in = true; for (size_t e = 0; e < 3; e++) { q[e] = h.p[h.tri[k + e]]; in &= length(q[e] - c) < R * 1.9f && q[e].x > c.x; } if (in) near.push_back(q); }
    for (int i = 0; i < Slit::N; i++) { const float y = c.y + s.y(i); std::vector<vec2> cover; for (auto& q : near) { float a = 9, b = -9; int n = 0; for (size_t e = 0; e < 3; e++) { const vec3 &u = q[e], &v = q[(e + 1) % 3]; const float f = u.y - y, g = v.y - y; if (f * g >= 0) continue; const vec3 x = u + (v - u) * (f / (f - g)); const float t = std::atan2(x.z - c.z, x.x - c.x); a = std::min(a, t); b = std::max(b, t); n++; } if (n == 2) cover.push_back({a, b}); }
        std::sort(cover.begin(), cover.end(), [](vec2 a, vec2 b) { return a.x < b.x; }); float e = -.9f, best = .03f; bool open = false; for (auto& q : cover) { if (q.x > e && e > -.9f && q.x - e > best) best = q.x - e, s.lo[i] = e, s.up[i] = q.x, open = true; e = std::max(e, q.y); }
        if (open) { if (s.a < 0) s.a = i; else if (s.b != i - 1 && s.b >= 0) return s.b - s.a > 6; /* a second gap, farther out, is none of the eye */ s.b = i; } else if (s.a >= 0 && s.b - s.a > 6) break; else s.a = s.b = -1; }
    return s.a >= 0 && s.b - s.a > 6;
}
float lidTurn(const Slit& s, vec3 c, float R, vec3 p, bool lash) {      // radians upwards when the eye is shut
    const vec3 v = p - c; if (v.x <= 0 || std::fabs(v.y) > R * 1.7f) return 0; float lo, up; s.at(v.y, lo, up); const float t = std::atan2(v.z, v.x), meet = mixf(lo, up, .10f) /* the upper lid does nearly all of it */, w = t > (lo + up) * .5f ? (meet - up) * (1 - smoothstep(.04f, .62f, t - up)) : (meet - lo) * (1 - smoothstep(.02f, .5f, lo - t));
    const float a = s.y(s.a), b = s.y(s.b); return w * smoothstep(a - .004f, a + .002f, v.y) * smoothstep(-b - .004f, -b + .002f, -v.y) * (lash ? 1 : 1 - smoothstep(R * 1.32f, R * 1.75f, length(v)));
}
// What goes with the jaw: what lies nearer to the chin than to the nose, along the skin and not through the air. So the two lips part, and round the corners of the mouth one goes over into the other
bool jawOf(LifePart& h, vec3 eye, vec2& lips) {
    std::map<std::array<int, 3>, uint32_t> at; std::vector<uint32_t> weld(h.p.size()); std::vector<vec3> q; for (size_t k = 0; k < h.p.size(); k++) { const vec3 p = h.p[k]; const auto f = at.emplace(std::array<int, 3>{int(std::lround(p.x * 2e4f)), int(std::lround(p.y * 2e4f)), int(std::lround(p.z * 2e4f))}, uint32_t(q.size())); if (f.second) q.push_back(p); weld[k] = f.first->second; }
    std::vector<std::vector<std::pair<uint32_t, float>>> next(q.size()); std::map<std::pair<uint32_t, uint32_t>, int> edges; for (size_t k = 0; k + 2 < h.tri.size(); k += 3) for (size_t e = 0; e < 3; e++) { const uint32_t a = weld[h.tri[k + e]], b = weld[h.tri[k + (e + 1) % 3]]; if (a == b) continue; const float l = length(q[a] - q[b]); next[a].push_back({b, l}); next[b].push_back({a, l}); edges[{std::min(a, b), std::max(a, b)}]++; }
    std::vector<uint8_t> rim(q.size()); for (auto& e : edges) if (e.second == 1) rim[e.first.first] = rim[e.first.second] = 1; float zs = 0, xs = 0; int n = 0; for (size_t k = 0; k < q.size(); k++) if (rim[k] && std::fabs(q[k].y) < .007f && q[k].z < eye.z - .055f && q[k].z > eye.z - .09f && q[k].x > eye.x - .01f) zs += q[k].z, xs += q[k].x, n++; if (n < 2) return false; zs /= float(n); lips = {xs / float(n), zs};      // the lips meet where the mesh has an edge
    const auto far = [&](const auto& from) { std::vector<float> D(q.size(), 1e9f); typedef std::pair<float, uint32_t> E; std::priority_queue<E, std::vector<E>, std::greater<E>> o; for (uint32_t k = 0; k < q.size(); k++) if (from(k)) D[k] = 0, o.push({0.f, k}); while (!o.empty()) { const E e = o.top(); o.pop(); if (e.first > D[e.second] || e.first > .09f) continue; for (auto& w : next[e.second]) if (const float d = e.first + w.second; d < D[w.first]) D[w.first] = d, o.push({d, w.first}); } return D; };
    const auto front = [&](uint32_t k) { return q[k].x > eye.x - .055f; }; const auto low = far([&](uint32_t k) { return front(k) && q[k].z < zs - .013f && q[k].z > zs - .05f; }), high = far([&](uint32_t k) { return front(k) && q[k].z > zs + .013f && q[k].z < zs + .03f; });
    const auto lip = [&](uint32_t k) { return rim[k] && std::fabs(q[k].z - zs) < .014f && std::fabs(q[k].y) < .036f && q[k].x > eye.x - .02f; }; const auto in = far(lip); int moved = 0;
    for (size_t k = 0; k < h.p.size(); k++) { const uint32_t w = weld[k]; const vec3 p = q[w]; const float along = p.z > zs + .013f ? 0 : p.z < zs - .013f ? 1 : smoothstep(-.014f, .014f, std::min(high[w], .2f) - std::min(low[w], .2f)); const float j = along * smoothstep(zs - .085f, zs - .05f, p.z) * smoothstep(-.012f, .03f, p.x - eye.x + .078f) * (lip(w) ? .45f : 1.f); h.b[k][1] = uint8_t(j * 255 + .5f); h.b[k][2] = lip(w) && low[w] < high[w] ? 255 : uint8_t((1 - smoothstep(.0025f, .0060f, in[w])) * (low[w] < high[w] ? 240 : 100) /* the upper lip less: behind it person.frag has teeth */); moved += j > .5f; }
    return moved > 20;
}
}
bool lifeOf(const std::vector<vec3>& eyes, LifePart* head, int heads, LifePart* lash, int lashes, vec3& eye, vec2& lips) {
    const auto clear = [](LifePart& q) { q.b.assign(q.p.size(), {128, 0, 0}); }; for (int k = 0; k < heads; k++) clear(head[k]); for (int k = 0; k < lashes; k++) clear(lash[k]); if (heads < 1) return false; bool all = true;
    for (float side : {1.f, -1.f}) { vec3 c; float R; Slit s; if (!ballOf(eyes, side, c, R) || !slitOf(head[0], c, R, s)) { all = false; continue; } if (side > 0) eye = c; const auto go = [&](LifePart& q, bool l) { for (size_t k = 0; k < q.p.size(); k++) if (q.p[k].y * side > 0) q.b[k][0] = uint8_t(clampf(128 + lidTurn(s, c, R, q.p[k], l) * (127 / .8f) + .5f, 0, 255)); }; for (int k = 0; k < heads; k++) go(head[k], false); for (int k = 0; k < lashes; k++) go(lash[k], true); }
    if (all) for (int k = heads - 1; k >= 0; k--) all &= jawOf(head[k], eye, lips); return all;
}
// ---- when -------------------------------------------------------------------------------------------------------------------
// A blink takes .13 s down and up, every three to six seconds, one in eight comes twice. The eyes rest for half a second to two, then jump: mostly a little, now and then farther, and there they often blink. Whoever stands before them they find now and then, and while they are spoken to more often
Look lifeAt(int who, double t, bool meets, vec2 them, bool speaks) {
    Look o; const double S = 4.5; const int n0 = int(std::floor(t / S)); for (int n = n0 - 1; n <= n0; n++) for (int two = 0; two < (hashf(who * 31 + n, 7) < .125f ? 2 : 1); two++) { const float q = float(t - (n + .33 * hashf(who * 31 + n, 5) + .1) * S) - .24f * float(two); if (q > 0 && q < .13f) o.shut = std::max(o.shut, q < .045f ? smoothstep(0, .045f, q) : 1 - smoothstep(.060f, .13f, q)); }
    const double T = 1.25; const int k0 = int(std::floor(t / T)); const auto at = [&](int k) { const auto h = [&](int s) { return hashf(who * 131 + k, s); }; const float a = h(11); if (meets && a < (speaks ? .75f : .55f)) return them + vec2{(h(12) - .5f) * .04f, (h(13) - .5f) * .03f}; const bool far = a > .88f; return vec2{(h(12) - .5f) * (far ? .50f : .12f), (h(13) - .6f) * (far ? .22f : .06f)}; };
    const double jump = (k0 + .55 * hashf(who * 131 + k0, 14)) * T; const float k = smoothstep(0, .04f, float(t - jump)); const vec2 a = at(k0 - 1), b = at(k0); o.gaze = {clampf(mixf(a.x, b.x, k), -.5f, .5f), clampf(mixf(a.y, b.y, k), -.35f, .3f)}; o.shut = std::max(o.shut, clampf(-o.gaze.y * .5f, 0, .12f)) /* the lid goes down with the eye, a little: with more of it all looked half asleep */; return o;
}
// Vowels open the mouth, what hisses hardly does, nor what lies low ("ee", "oo", "m"). Three bands hardly tell "oo" from "ee", so the lips grow round only where there is clearly nothing high: rather too seldom than wrongly
void Lips::step(float loud, float low, float mid, float high, float dt) {
    const float sum = low + mid + high, l = sum > 1e-6f ? low / sum : 0, h = sum > 1e-6f ? high / sum : 0, to = smoothstep(.08f, .75f, loud) * .5f * (1 - .75f * smoothstep(.25f, .6f, h)) * (1 - .6f * smoothstep(.68f, .82f, l)), r = loud > .08f ? .8f * smoothstep(.68f, .80f, l) * (1 - smoothstep(.22f, .32f, high / std::max(mid + high, 1e-6f))) : 0;
    jaw += (to - jaw) * (1 - std::exp(-dt / (to > jaw ? .025f : .060f))); round += (r - round) * (1 - std::exp(-dt / .07f)); slow += (jaw - slow) * (1 - std::exp(-dt / .4f)); if (loud <= 0 && slow < .003f) slow = 0; if (loud <= 0 && jaw < .004f) jaw = 0; if (loud <= 0 && round < .01f) round = 0;
}
void Lips::lift(float to, float dt) { brow += (to - brow) * (1 - std::exp(-dt / .07f)); if (to <= 0 && brow < .01f) brow = 0; }
void lifeOn(PersonDraw& d, int who, double t, vec3 you, const Lips& lips, vec3 at, float eyes, bool meets) {
    for (int k : {int(MIEN_SHUT_L), int(MIEN_SHUT_R), int(MIEN_JAW), int(MIEN_ROUND)}) d.mien[k] = 0; d.gaze = {0, 0}; d.brow = 0; d.lives = false; const vec3 to = you - (d.at + vec3{0, 0, 1.63f * d.height}); const float far = length(to); if (far > 9) return;
    const float c = std::cos(d.yaw), s = std::sin(d.yaw), *m = d.now.m[PB_HEAD]; const auto seen = [&](vec3 e) { const vec3 b{c * e.x + s * e.y, -s * e.x + c * e.y, e.z}, q{m[0] * b.x + m[4] * b.y + m[8] * b.z, m[1] * b.x + m[5] * b.y + m[9] * b.z, m[2] * b.x + m[6] * b.y + m[10] * b.z}; return vec2{std::atan2(q.y, q.x), std::atan2(q.z, std::hypot(q.x, q.y))}; };      // against the head as it is turned now
    const vec2 them = seen(to); Look l = lifeAt(who, std::fmod(t, 1e6), meets && far > .3f && far < 5 && std::fabs(them.x) < .5f && std::fabs(them.y) < .32f, them, lips.jaw > 0);
    if (eyes > 0) { const vec2 a = seen(at - (d.at + vec3{0, 0, 1.63f * d.height})); const int k = int(std::floor(std::fmod(t, 1e6) / .7)); const vec2 on{clampf(a.x + (hashf(who * 131 + k, 31) - .5f) * .05f, -.5f, .5f), clampf(a.y + (hashf(who * 131 + k, 32) - .5f) * .04f, -.35f, .3f)}; /* from one eye to the other and to the mouth */ l.gaze = l.gaze + (on - l.gaze) * eyes; }
    d.lives = true; d.brow = lips.brow; d.mien[MIEN_SHUT_L] = d.mien[MIEN_SHUT_R] = l.shut; d.gaze = l.gaze; d.mien[MIEN_JAW] = lips.jaw; d.mien[MIEN_ROUND] = lips.round;
}
Lips prattle(int who, double t) {
    Lips o; const double B = 2.6; const int b = int(std::floor(t / B)); const float u = float(t - b * B), ends = 1.3f + 1.2f * hashf(who * 17 + b, 21); if (u > ends) return o; const double s = t * (4.2 + .8 * hashf(who, 22)); const int k = int(std::floor(s)); const float w = std::sin(PI * float(s - k)), size = hashf(who * 53 + k, 23);
    const float in = w * w * smoothstep(0, .12f, u) * smoothstep(0, .12f, ends - u); o.jaw = in * (.08f + .34f * size); o.round = hashf(who * 53 + k, 24) < .2f ? .7f * in : 0; return o;
}
void lifeFolk(std::vector<PersonDraw>& people, double t, vec3 you) {
    for (auto& d : people) if (d.folk >= 0 && d.folk < int(gPeople.all.size())) { const Folk& f = gPeople.all[size_t(d.folk)]; const bool says = f.act == Folk::TALK && (f.pose == Folk::SPEAK || f.pose == Folk::SPEAK2) && f.fade > .5f || (f.act == Folk::SIT && f.says); Lips lips = says ? prattle(int(f.id & 0xffff), t) : Lips(); if (f.laugh > 0) { lips.jaw = std::max(lips.jaw, f.laugh * (.20f + .06f * float(std::sin(std::fmod(t, 600.) * 27 + f.id % 7)))); lips.brow = std::max(lips.brow, .5f * f.laugh); } lifeOn(d, int(f.id & 0xffffff) + 5000, t, you, lips, f.to, f.with == 2 ? .95f : 0, !f.with); if (d.lives && f.laugh > 0) { static const int S[4] = {faceShape("mouthSmileLeft"), faceShape("mouthSmileRight"), faceShape("cheekSquintLeft"), faceShape("cheekSquintRight")}; for (int k = 0; k < 4; k++) if (S[k] >= 0) d.mien[S[k]] = f.laugh * (k < 2 ? .75f : .5f); } }      // who talks to friends looks at them: their eyes found whoever came by more than half of the time, past the friend
}
bool looksAway(int who, double t, bool speaks) {
    const double S = speaks ? 4 : 5; const int n = int(std::floor(t / S)); for (int k = n - 1; k <= n; k++) { const float q = float(t - (k + .4 * hashf(who * 71 + k, 41)) * S); if (q >= 0 && q < (speaks ? .9f : .5f) + .7f * hashf(who * 71 + k, 42)) return true; } return false;
}
vec2 headTalks(int who, double t, const Lips& lips) {
    const float on = smoothstep(.01f, .08f, lips.slow), a = float(std::fmod(t, 3600.)), w = hashf(who, 43) * 6; return {on * (.022f * std::sin(a * 1.9f + w) + .014f * std::sin(a * 3.7f + 2 * w)), on * (.010f * std::sin(a * 1.3f + 3 * w) - .16f * clampf(lips.jaw - lips.slow, -.05f, .25f))};
}
float browTalks(int who, double t) {
    const double S = 3.1; const int n = int(std::floor(t / S)); const float q = float(t - (n + .5 * hashf(who * 61 + n, 47)) * S), len = .5f + .8f * hashf(who * 61 + n, 48); return hashf(who * 61 + n, 49) < .7f && q > 0 && q < len ? 1.f : .25f;
}
float headNods(int who, double t) {
    const double S = 9; const int n = int(std::floor(t / S)); const float q = float(t - (n + .7 * hashf(who * 37 + n, 44)) * S); if (hashf(who * 37 + n, 45) < .25f || q < 0 || q > .9f) return 0; return -.055f * std::sin(PI * q / .9f) * std::pow(std::sin(2 * PI * q / .9f), 2.f) * 1.5f;
}
