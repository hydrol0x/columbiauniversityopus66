// See gesture.h.
#include "gesture.h"
#include <algorithm>
#include <array>
#include <cmath>
namespace gesture {
namespace {
struct quat { float x = 0, y = 0, z = 0, w = 1; };
quat operator*(quat a, quat b) { return {a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z}; }
quat conj(quat q) { return {-q.x, -q.y, -q.z, q.w}; }
quat norm(quat q) { const float l = 1 / std::sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w + 1e-20f); return {q.x * l, q.y * l, q.z * l, q.w * l}; }
vec3 rot(quat q, vec3 v) { const vec3 u{q.x, q.y, q.z}, t = cross(u, v) * 2.f; return v + t * q.w + cross(u, t); }
quat mixq(quat a, quat b, float t) { const float s = a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w < 0 ? -1.f : 1.f, c = std::min(1.f, std::fabs(a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w)), an = std::acos(c); float r = 1 - t, q = t; if (an > .02f) r = std::sin((1 - t) * an) / std::sin(an), q = std::sin(t * an) / std::sin(an); q *= s; return norm({a.x * r + b.x * q, a.y * r + b.y * q, a.z * r + b.z * q, a.w * r + b.w * q}); }
quat about(vec3 ax, float a) { const float s = std::sin(a / 2); return {ax.x * s, ax.y * s, ax.z * s, std::cos(a / 2)}; }
quat ofRows(vec3 X, vec3 Y, vec3 Z) {      // X, Y, Z: what the axes become
    const float t = X.x + Y.y + Z.z; if (t > 0) { const float s = std::sqrt(t + 1) * 2; return norm({(Y.z - Z.y) / s, (Z.x - X.z) / s, (X.y - Y.x) / s, .25f * s}); }
    if (X.x > Y.y && X.x > Z.z) { const float s = std::sqrt(1 + X.x - Y.y - Z.z) * 2; return norm({.25f * s, (Y.x + X.y) / s, (Z.x + X.z) / s, (Y.z - Z.y) / s}); }
    if (Y.y > Z.z) { const float s = std::sqrt(1 + Y.y - X.x - Z.z) * 2; return norm({(Y.x + X.y) / s, .25f * s, (Z.y + Y.z) / s, (Z.x - X.z) / s}); }
    const float s = std::sqrt(1 + Z.z - X.x - Y.y) * 2; return norm({(Z.x + X.z) / s, (Z.y + Y.z) / s, .25f * s, (X.y - Y.x) / s});
}
vec3 square(vec3 v, vec3 to) { return normalize(v - to * dot(v, to)); }
// turned so that a0 comes to a, and n0 as near to n as that allows
quat frame(vec3 a0, vec3 n0, vec3 a, vec3 n) { a0 = normalize(a0); a = normalize(a); n0 = square(n0, a0); n = square(n, a); const vec3 b0 = cross(a0, n0), b = cross(a, n); const auto go = [&](vec3 v) { return a * dot(v, a0) + n * dot(v, n0) + b * dot(v, b0); }; return ofRows(go({1, 0, 0}), go({0, 1, 0}), go({0, 0, 1})); }
quat rollOf(quat q, vec3 ax, float part) { if (q.w < 0) q = {-q.x, -q.y, -q.z, -q.w}; const float t = 2 * std::atan2(q.x * ax.x + q.y * ax.y + q.z * ax.z, q.w); return about(ax, t * part); }
struct Bone { quat q; vec3 p; };      // which way it is turned, and where its joint is
enum { CLAV, UPPER, UPTWIST, LOWER, LOTWIST, HAND, THUMB1, THUMB2, INDEX1, INDEX2, FINGER1, FINGER2, CHAIN };
constexpr int PARENT[CHAIN] = {-1, CLAV, UPPER, UPPER, LOWER, LOWER, HAND, THUMB1, HAND, INDEX1, HAND, FINGER1}, FIRST[2] = {PB_LEFT, PB_LEFT + 12};
vec3 rest(int build, int b) { return personRestOf(build, b); }
Bone bone(const Bones& B, int build, int k) { const float* m = B.m[k]; const vec3 r = rest(build, k); return {ofRows({m[0], m[4], m[8]}, {m[1], m[5], m[9]}, {m[2], m[6], m[10]}), {m[0] * r.x + m[1] * r.y + m[2] * r.z + m[3], m[4] * r.x + m[5] * r.y + m[6] * r.z + m[7], m[8] * r.x + m[9] * r.y + m[10] * r.z + m[11]}}; }
void put(Bones& B, int build, int k, const Bone& b) { const vec3 X = rot(b.q, {1, 0, 0}), Y = rot(b.q, {0, 1, 0}), Z = rot(b.q, {0, 0, 1}), t = b.p - rot(b.q, rest(build, k)); const float m[12] = {X.x, Y.x, Z.x, t.x, X.y, Y.y, Z.y, t.y, X.z, Y.z, Z.z, t.z}; memcpy(B.m[k], m, sizeof m); }
// a part of the body turned round one of its joints, with all that hangs on it
void swing(Bones& B, vec3 pivot, quat q, std::initializer_list<std::pair<int, int>> part) {
    const vec3 X = rot(q, {1, 0, 0}), Y = rot(q, {0, 1, 0}), Z = rot(q, {0, 0, 1}), o = pivot - rot(q, pivot); const float r[9] = {X.x, Y.x, Z.x, X.y, Y.y, Z.y, X.z, Y.z, Z.z}, t[3] = {o.x, o.y, o.z};
    for (auto& p : part) for (int k = p.first; k <= p.second; k++) { float* m = B.m[k]; float n[12]; for (int i = 0; i < 3; i++) for (int j = 0; j < 4; j++) n[i * 4 + j] = r[i * 3] * m[j] + r[i * 3 + 1] * m[4 + j] + r[i * 3 + 2] * m[8 + j] + (j == 3 ? t[i] : 0); memcpy(m, n, sizeof n); }
}
// fingers against the hand, open and closed, of each body: read from the poses there are
struct Hand { quat open[6], fist[6]; bool ok = false; };
const Hand& handOf(int build, int side) {
    static Hand H[8][2]; Hand& h = H[build & 7][side]; if (h.ok) return h; h.ok = true;
    for (int f = 0; f < 2; f++) { PersonIn in; in.build = build; in.curl = in.curlL = f ? 1.f : .02f; Bones b; personPose(in, b); const Bone hand = bone(b, build, FIRST[side] + HAND); for (int k = 0; k < 6; k++) { const Bone q = bone(b, build, FIRST[side] + THUMB1 + k), up = k & 1 ? bone(b, build, FIRST[side] + THUMB1 + k - 1) : hand; (f ? h.fist : h.open)[k] = norm(conj(up.q) * q.q); } }
    return h;
}
struct Target { vec3 wrist, dir{0, 0, 1}, palm{1, 0, 0}, pole{0, 0, -1}; float grip = .12f, index = .12f, lift = 0 /* of the shoulder, radians */; };
float ease(float t) { t = clampf(t, 0, 1); return t * t * t * (t * (t * 6 - 15) + 10); }
// The arm of one side goes over into the one that has its wrist there: every joint on its own arc, the shoulder first and the hand last, as a lifted arm goes. up: 0..1
void arm(Bones& B, int build, int side, const Target& T, float up) {
    const int A = FIRST[side]; const float sg = side ? -1.f : 1.f; Bone is[CHAIN], to[CHAIN]; for (int k = 0; k < CHAIN; k++) is[k] = bone(B, build, A + k); const auto R = [&](int k) { return rest(build, A + k); };
    to[CLAV] = is[CLAV]; to[CLAV].q = norm(about({1, 0, 0}, sg * T.lift) * is[CLAV].q); const vec3 S = is[CLAV].p + rot(to[CLAV].q, R(UPPER) - R(CLAV)); const float l1 = length(R(LOWER) - R(UPPER)), l2 = length(R(HAND) - R(LOWER)); const vec3 way = T.wrist - S; const float far = length(way), D = clampf(far, std::fabs(l1 - l2) + .09f, (l1 + l2) * .992f); const vec3 u = way * (1 / std::max(1e-4f, far));
    const vec3 e = square(T.pole, u); const float a = (l1 * l1 - l2 * l2 + D * D) / (2 * D), h = std::sqrt(std::max(0.f, l1 * l1 - a * a)); const vec3 elbow = S + u * a + e * h, wrist = S + u * D, up1 = normalize(elbow - S), lo1 = normalize(wrist - elbow);
    vec3 hinge = cross(up1, lo1); if (length(hinge) < .02f) hinge = cross(e * -1.f, u); hinge = normalize(hinge);      // the axis of the elbow: at rest it looks to the right hand side of the body
    to[UPPER] = {frame(R(LOWER) - R(UPPER), {0, -1, 0}, up1, hinge), S}; to[UPTWIST] = {to[UPPER].q, {}}; to[LOWER] = {frame(R(HAND) - R(LOWER), {0, -1, 0}, lo1, hinge), {}};
    const vec3 f0 = normalize(R(FINGER1) - R(HAND)), n0 = cross(f0, R(INDEX1) - R(FINGER1)) * sg; to[HAND] = {frame(f0, n0, T.dir, T.palm), {}};
    const vec3 ax = normalize(R(HAND) - R(LOWER)); const quat rel = norm(conj(to[LOWER].q) * to[HAND].q); const quat lowUnrolled = to[LOWER].q; to[LOWER].q = norm(lowUnrolled * rollOf(rel, ax, .22f)); to[LOTWIST].q = norm(lowUnrolled * rollOf(rel, ax, .62f));      // the forearm turns with the hand, more towards the wrist
    const Hand& H = handOf(build, side); quat fin[6]; for (int k = 0; k < 6; k++) fin[k] = mixq(H.open[k], H.fist[k], k == 2 || k == 3 ? T.index : k < 2 ? std::min(1.f, T.grip * 1.1f) : T.grip);
    static const float LAG[CHAIN] = {0, .02f, .02f, .10f, .10f, .20f, .22f, .24f, .22f, .24f, .24f, .26f}; quat L[CHAIN];
    for (int k = 0; k < CHAIN; k++) { const int p = PARENT[k]; const quat a0 = p < 0 ? is[k].q : norm(conj(is[p].q) * is[k].q), a1 = p < 0 ? to[k].q : k >= THUMB1 ? fin[k - THUMB1] : norm(conj(to[p].q) * to[k].q); const float w = ease((up - LAG[k]) / (1 - LAG[CHAIN - 1])); L[k] = mixq(a0, a1, w); }
    for (int k = 0; k < CHAIN; k++) { const int p = PARENT[k]; Bone b; if (p < 0) b = {L[k], is[k].p}; else b = {norm(is[p].q * L[k]), is[p].p + rot(is[p].q, R(k) - R(p))}; is[k] = b; put(B, build, A + k, b); }
}
vec3 toWorld(const PersonDraw& d, vec3 p) { const float k = d.height * d.wide, c = std::cos(d.yaw), s = std::sin(d.yaw); p.x *= k; p.y *= k; return d.at + vec3{p.x * c - p.y * s, p.x * s + p.y * c, p.z * d.height}; }
vec3 toBody(const PersonDraw& d, vec3 w) { const float k = d.height * d.wide, c = std::cos(d.yaw), s = std::sin(d.yaw); const vec3 e = w - d.at; return {(e.x * c + e.y * s) / k, (e.y * c - e.x * s) / k, e.z / d.height}; }
vec3 wayIn(const PersonDraw& d, vec3 v) { const float c = std::cos(d.yaw), s = std::sin(d.yaw); return {v.x * c + v.y * s, v.y * c - v.x * s, v.z}; }
vec3 yawed(vec3 v, float a) { const float c = std::cos(a), s = std::sin(a); return {v.x * c - v.y * s, v.x * s + v.y * c, v.z}; }
constexpr float PALM = .085f;      // from the wrist to the middle of the palm
int bodyOf(const PersonDraw& d) { return d.build < personBuilds() ? d.build : 0; }
}
// The ankle goes elsewhere by so much, the foot turned as it is, the knee in the plane in which it was.
static void legTo(Bones& B, int build, int side, vec3 by) {
    const int T = side ? 34 : 30; const Bone t = bone(B, build, T), c = bone(B, build, T + 1), f = bone(B, build, T + 2), b = bone(B, build, T + 3); const float l1 = length(c.p - t.p), l2 = length(f.p - c.p); const vec3 way = f.p + by - t.p; const float far = length(way), D = std::min(far, (l1 + l2) * .995f); const vec3 u = way * (1 / std::max(far, 1e-4f)), e = square(c.p - t.p, u); const float a = (l1 * l1 - l2 * l2 + D * D) / (2 * D), h = std::sqrt(std::max(0.f, l1 * l1 - a * a)); const vec3 knee = t.p + u * a + e * h, ankle = t.p + u * D;
    const auto swung = [&](quat q, vec3 was, vec3 now) { was = normalize(was); now = normalize(now); const vec3 x = cross(was, now); return norm(norm({x.x, x.y, x.z, 1 + dot(was, now)}) * q); }; put(B, build, T, {swung(t.q, c.p - t.p, knee - t.p), t.p}); put(B, build, T + 1, {swung(c.q, f.p - c.p, ankle - knee), knee}); put(B, build, T + 2, {f.q, ankle}); put(B, build, T + 3, {b.q, ankle + (b.p - f.p)});
}
// On a step one sits lower than on a bench, the feet two or three steps down: a clip of its own (the passers-by have it). Leaning back the trunk goes over behind the hips, the head stays up, and the elbows find the next step.
static void onStep(Arms& a, PersonDraw& d, const In& in, int build, float dt) {
    static const int CLIP = personClip("sit_step_b"); if (CLIP < 0 || in.sit <= 0) return; a.back = clampf(a.back + (in.seat == BACK ? dt / 1.1f : -dt / .9f), 0, 1); const float lean = ease(a.back);
    PersonIn p; p.build = build; p.time = in.time; p.clip = CLIP; p.clipW = in.sit; p.phase = in.time / personClipTime(CLIP); p.stoop = .55f * std::sin(PI * std::min(1.f, in.sit)); p.lookYaw = clampf(in.view, -1.25f, 1.25f); p.lookPitch = clampf(in.pitch, -.9f, .7f) * (in.first ? .4f : .8f); if (build) { const float s = p.stoop; personManner(p, d, in.who); p.stoop += s; } personPose(p, d.now); if (d.bag && d.bagDown) personBagDown(d.now, build, -1, 7);
    const float K = d.height * d.wide, foot = in.on.foot / K, drop = in.on.drop / d.height, behind = in.on.back / K, rise = in.on.rise / d.height; const bool elbows = rise > 0 && behind < .52f; const float LEAN = elbows ? clampf(std::asin(clampf((behind - .06f) / .43f, .3f, .88f)), .50f, 1.08f) : .42f;
    if (lean > 0) {
        const Bone hip = bone(d.now, build, PB_PELVIS); const vec3 seat = hip.p + rot(hip.q, vec3{0, 0, -.09f}); swing(d.now, seat, about({0, 1, 0}, -LEAN * .34f * lean), {{PB_PELVIS, 29}, {38, 43}}); for (int k = 0; k < 3; k++) { const Bone b = bone(d.now, build, PB_SPINE1 + k); swing(d.now, b.p, about({0, 1, 0}, -LEAN * .22f * lean), {{PB_SPINE1 + k, 29}, {38, 41}}); } const Bone n = bone(d.now, build, PB_NECK); swing(d.now, n.p, about({0, 1, 0}, LEAN * .62f * lean), {{PB_NECK, PB_HEAD}, {38, 39}, {41, 41}});
        for (int s = 0; s < 2; s++) { const float sg = s ? -1.f : 1.f; const vec3 S = bone(d.now, build, FIRST[s] + UPPER).p; Target t; t.lift = .10f; t.grip = .30f; t.index = .22f;      // on the elbows where a step is behind them, the forearms lying along it, else on the hands
            if (elbows) { const vec3 elbow{std::min(S.x - .015f, -behind - .045f), sg * .270f, rise + .048f}; const float out = d.sling && !s ? .85f : .10f; /* round the bag at the left hip, not into it */ t.wrist = elbow + normalize(vec3{1, sg * out, -.04f}) * .25f; t.dir = {.86f, sg * (out - .22f), -.50f}; t.palm = {-.35f, -sg * .75f, -.55f}; t.pole = elbow - S; }
            else { t.wrist = {std::max(S.x - .13f, -behind + .10f), sg * .31f, .055f}; t.dir = {-.75f, sg * .65f, 0}; t.palm = {0, 0, -1}; t.pole = {-.5f, sg * .8f, .1f}; t.grip = .05f; t.index = .05f; } arm(d.now, build, s, t, lean); } }
    for (int s = 0; s < 2; s++) legTo(d.now, build, s, vec3{foot - .640f, 0, .31f - drop} * in.sit);      // the clip is made for soles .31 lower, some .64 ahead
}
float lasts(uint8_t p) { static const float T[POSES] = {0, 2.0f, 1.9f, 1.8f, 2.1f, 5.f, 0, 0}; return p < POSES ? T[p] : 0; }
void start(Arms& a, uint8_t pose) { if (pose >= POSES) pose = NONE; if (pose != a.pose || pose == WAVE || pose == CLAP) { a.t = pose == a.pose ? std::min(a.t, .45f) : 0; a.pose = pose; a.claps = 0; a.any = a.any || pose; } }
void meet(Arms& a, vec3 palms) { a.met = 0; a.mate = palms; a.any = true; }
float leaning(const Arms& a) { return ease(a.back); }
bool busy(const Arms& a) { return a.any; }
vec3 hand(const PersonDraw& d, int right) { const int b = bodyOf(d), A = FIRST[right]; const Bone h = bone(d.now, b, A + HAND); return toWorld(d, h.p + rot(h.q, normalize(rest(b, A + FINGER1) - rest(b, A + HAND)) * PALM)); }
vec3 shoulder(const PersonDraw& d, int right) { return toWorld(d, bone(d.now, bodyOf(d), FIRST[right] + UPPER).p); }
int apply(Arms& a, PersonDraw& d, const In& in) {
    const int build = bodyOf(d); const float dt = clampf(in.dt, 0, .1f); int struck = 0; a.t += dt; if (in.seat) onStep(a, d, in, build, dt); else a.back = 0; const bool wants = in.pose != NONE || in.seat || (in.reach && in.reach->on) || a.met >= 0; if (!a.any && !wants) { a.fresh = true; return 0; } a.any = true;
    if (in.pose != a.pose) start(a, in.pose); if (a.met >= 0) { a.met += dt; if (a.met - dt < MEET && a.met >= MEET) struck = 1; if (a.met > MEET + .30f) a.met = -1, a.pose = in.pose == OFFER ? uint8_t(NONE) : a.pose; }
    Target T[2]; bool use[2] = {false, false}; const Bones base = d.now; float turn = 0, tilt = 0; const vec3 S[2] = {bone(base, build, FIRST[0] + UPPER).p, bone(base, build, FIRST[1] + UPPER).p}; const float view = clampf(std::remainder(in.view, 2 * PI), -PI, PI); const uint8_t pose = a.met >= 0 ? uint8_t(OFFER) : a.pose;
    const float own = hashf(int(in.who), 77), t = a.t;
    if (pose == WAVE) {      // the forearm stands up and swings from the elbow; the hand comes a little after it
        use[1] = true; Target& r = T[1]; const float face = clampf(view, -.9f, .9f); turn = face * .35f; const float q = std::max(0.f, t - .40f), w = 2 * PI * (1.75f + .35f * own), big = smoothstep(0, .25f, q) * (.27f + .06f * own), th = big * std::sin(w * q), late = big * 1.25f * std::sin(w * q - .75f); const vec3 elbow = S[1] + yawed({.125f, -.165f, -.105f}, face * .6f), fore{.045f, -.050f - std::sin(th) * .25f, .235f}; r.wrist = elbow + yawed(fore, face * .6f); r.dir = yawed({.08f, -.10f - std::sin(late + th * .3f), 1.f}, face * .6f); r.palm = yawed({1, .10f, .05f}, face * .8f); r.pole = {-.15f, -.55f, -.85f}; r.grip = .10f; r.index = .07f; r.lift = .09f;
    } else if (pose == POINT) {      // the arm goes where the eye looks; the chest turns when it is behind the arm's side
        use[1] = true; Target& r = T[1]; turn = view > .25f ? std::min(view - .25f, .75f) : view < -1.5f ? std::max(view + 1.5f, -.75f) : 0; const float y = clampf(view, -2.1f, 1.0f), p = clampf(in.pitch, -1.1f, 1.2f); const vec3 dir{std::cos(p) * std::cos(y), std::cos(p) * std::sin(y), std::sin(p)}; r.wrist = S[1] + dir * (.486f + .004f * std::sin(in.time * 1.7f)); r.dir = dir; r.palm = square(vec3{0, .45f, -1} + dir * .01f, dir); r.pole = {0, -.45f, -.9f}; r.grip = .92f; r.index = .0f; r.lift = .05f;
    } else if (pose == CLAP) {      // both hands before the chest, fast together and slower apart; the left one is held still more than the right
        use[0] = use[1] = true; const float hz = 3.6f + .5f * own, q = std::max(0.f, t - .47f) * hz, f = q - std::floor(q); const float open = q <= 0 ? 1.f : f < .62f ? std::sin(PI * .5f * f / .62f) : 1 - std::pow((f - .62f) / .38f, 1.6f); const float gap = .016f + .075f * open; if (const int n = int(std::floor(q)); q > 0 && n > a.claps) a.claps = n, struck = 1;
        const vec3 mid{.315f, -.01f, (S[0].z + S[1].z) / 2 - .185f}; for (int s = 0; s < 2; s++) { Target& r = T[s]; const float sg = s ? -1.f : 1.f; r.dir = normalize(vec3{.72f, -sg * .10f + (s ? .10f : 0), s ? .72f : .52f}); r.palm = square({.05f, -sg, .0f}, r.dir); r.wrist = mid + vec3{0, sg * gap * (s ? 1.25f : .75f), 0} - r.dir * PALM; r.pole = {-.25f, sg * .55f, -.8f}; r.grip = .10f; r.index = .06f; }
    } else if (pose == COME) {      // palm up, the forearm comes in and the fingers with it, a little later
        use[1] = true; Target& r = T[1]; const float face = clampf(view, -1.f, .7f), q = std::max(0.f, t - .47f) * (1.35f + .2f * own), f = q - std::floor(q), in1 = q <= 0 ? 0 : f < .45f ? smoothstep(0, .45f, f) : 1 - smoothstep(.45f, 1, f), g = std::max(0.f, q - .10f), fg = g - std::floor(g), in2 = g <= 0 ? 0 : fg < .45f ? smoothstep(0, .45f, fg) : 1 - smoothstep(.45f, 1, fg); turn = face * .3f; r.wrist = S[1] + yawed({.335f - .135f * in1, -.045f, -.125f + .105f * in1}, face * .8f); r.dir = yawed({1.f - .75f * in1, .06f, .22f + .95f * in1}, face * .8f); r.palm = yawed({-.25f - .65f * in1, .30f, 1.f - .5f * in1}, face * .8f); r.pole = {-.2f, -.35f, -1}; r.grip = .12f + .50f * in2; r.index = .06f + .48f * in2;
    } else if (pose == OFFER) {
        use[1] = true; Target& r = T[1]; const float face = clampf(view, -.6f, .6f); turn = face * .4f; r.wrist = S[1] + yawed({.225f, -.070f, .135f + .004f * std::sin(in.time * 1.9f)}, face); r.dir = yawed({.10f, .03f, 1}, face); r.palm = yawed({1, .05f, .08f}, face); r.pole = {-.1f, -.7f, -.75f}; r.grip = .06f; r.index = .04f; r.lift = .08f;
        if (a.met >= 0) {      // up, a little back, and there; the hand gives with the blow and falls away from it
            vec3 to = toBody(d, a.mate); const vec3 ahead = normalize(vec3{to.x - S[1].x * .5f, to.y - S[1].y * .5f, 0}); const float far = length(vec2{to.x, to.y}); const float over = std::max(0.f, length(to - vec3{0, 0, PALM} - S[1]) - .45f); tilt = clampf(over * 1.4f, 0, .19f); turn = clampf(std::atan2(to.y, std::max(.05f, to.x)) * .5f + .16f + over * 2.4f, -.5f, .62f); (void)far; const float back = smoothstep(.22f, MEET - .21f, a.met) * (1 - smoothstep(MEET - .19f, MEET, a.met)), hit = smoothstep(MEET - .23f, MEET - .01f, a.met) * (1 - .75f * smoothstep(MEET + .06f, MEET + .30f, a.met)); const vec3 dir = normalize(vec3{ahead.x * .16f, ahead.y * .16f, 1}), there = to - dir * PALM - ahead * .012f; r.wrist = mix(r.wrist - ahead * (.075f * back), there, hit); r.dir = normalize(mix(r.dir, dir, hit) - ahead * (.35f * back) + ahead * (.18f * smoothstep(MEET - .05f, MEET + .10f, a.met))); r.palm = normalize(mix(r.palm, ahead, hit)); }
    }
    if (in.reach && in.reach->on && !use[0] && !use[1]) {      // to a place in the world, with the palm on it; the hand on that side goes, and the one that has begun goes on
        const vec3 n = wayIn(d, in.reach->palm), dir = normalize(wayIn(d, in.reach->way)), to = toBody(d, in.reach->at); const bool busy_ = a.up[0] > .2f || a.up[1] > .2f; const int s = busy_ ? a.up[1] >= a.up[0] : to.y > .10f ? 0 : 1; const float sg = s ? -1.f : 1.f; if (a.up[s] > .9f && (sg * to.y < -.20f || to.x < .10f)) a.gone = true; /* a leaf that has swung across the body or past it is let go, not followed round it */ use[s] = !a.gone; Target& r = T[s]; r.dir = dir; r.palm = n; r.wrist = to - dir * PALM - n * .014f; r.pole = {-.2f, sg * .45f, -.85f}; r.grip = in.reach->grip; r.index = in.reach->grip * .6f; const float over = std::max(0.f, length(r.wrist - S[s]) - .44f); tilt = clampf(over * 2.8f, 0, .36f); turn = -sg * clampf(-sg * std::atan2(to.y - S[s].y, std::max(.1f, to.x)) * .3f + over * 2.4f, -.35f, .60f);
    }
    if (!in.reach || !in.reach->on) a.gone = false;
    const float rate = pose == CLAP || pose == COME ? 1 / .58f : pose == OFFER ? 1 / .60f : in.reach && in.reach->on ? 1 / .50f : 1 / .62f; for (int s = 0; s < 2; s++) a.up[s] = clampf(a.up[s] + (use[s] ? dt * rate : -dt / .74f), 0, 1);
    const float k = 1 - std::exp(-dt * 9); a.turn += (turn - a.turn) * k; a.tilt += (tilt - a.tilt) * k;
    // the chest goes with it, from the hips up; head and eyes keep looking where they looked
    if (std::fabs(a.turn) > .002f || std::fabs(a.tilt) > .002f) for (int s = 0; s < 3; s++) { const Bone b = bone(d.now, build, PB_SPINE1 + s); static const float SHARE[3] = {.30f, .35f, .35f}; const quat q = about({0, 0, 1}, a.turn * SHARE[s]) * about({0, 1, 0}, a.tilt * SHARE[s]); swing(d.now, b.p, q, {{PB_SPINE1 + s, 29}, {38, 41}}); }
    if (std::fabs(a.turn) > .002f || std::fabs(a.tilt) > .002f) { const Bone n = bone(d.now, build, PB_NECK); swing(d.now, n.p, about({0, 1, 0}, -a.tilt * .8f) * about({0, 0, 1}, -a.turn), {{PB_NECK, PB_HEAD}, {38, 39}, {41, 41}}); }
    for (int s = 0; s < 2; s++) { if (a.up[s] <= 0) continue; if (use[s]) { a.last[s] = T[s].wrist - S[s]; a.dir[s] = T[s].dir; a.palm[s] = T[s].palm; a.pole[s] = T[s].pole; a.grip[s] = T[s].grip; a.index[s] = T[s].index; } Target r = T[s]; if (!use[s]) r.wrist = S[s] + a.last[s], r.dir = a.dir[s], r.palm = a.palm[s], r.pole = a.pole[s], r.grip = a.grip[s], r.index = a.index[s]; arm(d.now, build, s, r, a.up[s]); }      // what is let go sinks from where it was
    if (!a.fresh) d.before = a.was; a.was = d.now; a.fresh = false; a.any = wants || a.up[0] > 0 || a.up[1] > 0 || std::fabs(a.turn) > .002f || std::fabs(a.tilt) > .002f; return struck;
}
// ---- for pictures and tests ---------------------------------------------------------------------------------------------------
static const char* NAMES[POSES] = {"none", "wave", "point", "clap", "come", "offer", "steps", "back"};
static void after(PersonDraw& d, Arms& a, uint8_t pose, float t, float view, float pitch) { const Bones raw = d.now; In in; in.pose = pose; in.view = view; in.pitch = pitch; in.dt = 1 / 30.f; in.who = 7; for (float q = 0; q <= t; q += in.dt) { d.now = raw; in.time = q; apply(a, d, in); } d.before = d.now; }
vec3 palmsMeet(const PersonDraw& a, const PersonDraw& b) { const vec3 u = shoulder(a, 1), v = shoulder(b, 1), m = (u + v) * .5f, c = (a.at + b.at) * .5f; return {mixf(m.x, c.x, .35f), mixf(m.y, c.y, .35f), std::min(m.z + .24f, std::min(u.z, v.z) + .36f)}; }
bool line(const std::string& l, std::vector<PersonDraw>& people) {
    if (l.rfind("gesture ", 0)) return false; char n[16] = ""; float t = 1, v = 0, p = 0; sscanf(l.c_str(), "gesture %15s %f %f %f", n, &t, &v, &p); if (people.empty()) return true;
    if (!strcmp(n, "meet")) { if (people.size() < 2) return true; PersonDraw &a = people[people.size() - 2], &b = people.back(); const vec3 m = palmsMeet(a, b); for (PersonDraw* d : {&a, &b}) { Arms q; meet(q, m); after(*d, q, NONE, t, 0, 0); } const vec3 x = hand(a, 1), y = hand(b, 1); fprintf(stderr, "palms %.3f m apart\n", length(x - y)); return true; }
    if (!strcmp(n, "touch")) { float x = .5f, y = -.2f, z = 1.1f; sscanf(l.c_str(), "gesture touch %f %f %f %f", &t, &x, &y, &z); PersonDraw& d = people.back(); Reach r; r.on = true; r.at = toWorld(d, {x, y, z}); const float c = std::cos(d.yaw), s = std::sin(d.yaw); r.palm = {c, s, 0}; r.way = {0, 0, 1}; Arms q; const Bones raw = d.now; In in; in.reach = &r; in.dt = 1 / 30.f; for (float e = 0; e <= t; e += in.dt) { d.now = raw; in.time = e; apply(q, d, in); } d.before = d.now; fprintf(stderr, "palm %.3f m from there\n", length(hand(d, 1) - r.at)); return true; }
    for (int k = 0; k < POSES; k++) if (!strcmp(n, NAMES[k])) { Arms q; after(people.back(), q, uint8_t(k), t, v * PI / 180, p * PI / 180); return true; } fprintf(stderr, "no gesture %s\n", n); return true;
}
int test() {
    personLoad(); int bad = 0; const auto say = [&](bool ok, const char* what, const char* f, float a, float b = 0) { bad += !ok; char t[160]; snprintf(t, sizeof t, f, double(a), double(b)); printf("gesture  %-28s %s %s\n", what, ok ? "ok  " : "FAIL", t); }; const int N = personBuilds(); const auto fresh = [&](int b, float x, float yaw) { PersonDraw d; d.build = uint8_t(b); d.at = d.at0 = {x, 0, 40}; d.yaw = d.yaw0 = yaw; PersonIn in; in.build = b; in.clip = personClip("wait"); in.time = .4f; in.phase = .1f; if (b) personManner(in, d, uint32_t(b)); personPose(in, d.now); d.before = d.now; return d; };
    float off = 0, fast = 0, bent = 0; for (int b = 0; b < N; b++) for (uint8_t p = WAVE; p < POSES; p++) { PersonDraw d = fresh(b, 0, 0); const Bones raw = d.now; Arms a; In in; in.dt = 1 / 60.f; in.who = uint32_t(b * 7); in.view = b * .3f - 1; vec3 was[2]; for (int f = 0; f < 240; f++) { d.now = raw; in.pose = f < 150 && p < STEPS ? p : uint8_t(NONE); if (p >= STEPS) in.seat = f < 100 ? STEPS : p, in.sit = std::min(1.f, f / 60.f); in.time = f / 60.f; apply(a, d, in);
            for (int s = 0; s < 2; s++) { const int A = FIRST[s]; for (auto& l : {std::array<int, 2>{UPPER, LOWER}, {LOWER, HAND}, {HAND, INDEX1}, {INDEX1, INDEX2}}) off = std::max(off, std::fabs(length(bone(d.now, b, A + l[0]).p - bone(d.now, b, A + l[1]).p) - length(rest(b, A + l[0]) - rest(b, A + l[1])))); const vec3 h = hand(d, s); if (f && (p < STEPS || f > 70)) { const float v = length(h - was[s]) * 60; if (getenv("ALL") && v > 5) printf("  body %d pose %d hand %d picture %d: %.1f m/s\n", b, p, s, f, v); fast = std::max(fast, v); } was[s] = h; const vec3 u = bone(d.now, b, A + LOWER).p - bone(d.now, b, A + UPPER).p, v = bone(d.now, b, A + HAND).p - bone(d.now, b, A + LOWER).p; bent = std::max(bent, std::acos(clampf(dot(normalize(u), normalize(v)), -1, 1)) * 180 / PI); } } }
    say(off < .002f, "bones keep their length", "%.4f m at most", off); say(fast < 5.5f, "no hand jumps", "%.1f m/s at most", fast); say(bent < 158, "no elbow folds up", "%.0f degrees at most", bent);
    float far = 0; for (int b = 0; b < N; b++) for (float x : {.34f, .42f, .48f}) for (float y : {-.26f, -.14f, .02f, .16f, .26f}) for (float z : {1.12f, 1.25f, 1.4f}) { PersonDraw d = fresh(b, 0, 1); const Bones raw = d.now; Reach r; r.on = true; r.at = toWorld(d, {x, y, z}); r.palm = {std::cos(1.f), std::sin(1.f), 0}; Arms a; In in; in.dt = 1 / 30.f; in.reach = &r; for (int f = 0; f < 40; f++) { d.now = raw; apply(a, d, in); } { const float e = std::min(length(hand(d, 0) - r.at), length(hand(d, 1) - r.at)); if (getenv("ALL") && e > .02f) printf("  body %d to %.2f %.2f %.2f: %.3f m\n", b, x, y, z, e); far = std::max(far, e); } } say(far < .03f, "a hand reaches its place", "%.3f m off at most", far);
    float gap = 0, early = 9; for (int b = 0; b < N; b++) for (int c = 0; c < N; c++) for (float w : {.62f, .8f, .98f}) { PersonDraw p = fresh(b, 0, 0), q = fresh(c, w, PI); p.height = .92f + .02f * c; q.height = 1.06f - .02f * b; const Bones rp = p.now, rq = q.now; const vec3 m = palmsMeet(p, q); Arms a, e; meet(a, m); meet(e, m); In in; in.dt = 1 / 60.f; for (int f = 0; f < 90; f++) { p.now = rp; q.now = rq; const int s = apply(a, p, in); apply(e, q, in); const float g = length(hand(p, 1) - hand(q, 1)); if (s) { if (getenv("ALL") && g > .03f) printf("  bodies %d and %d, %.2f m apart: %.3f\n", b, c, w, g); gap = std::max(gap, g); } else if (a.met >= 0 && a.met < MEET - .1f) early = std::min(early, g); } } say(gap < .035f, "palms meet", "%.3f m apart at most in the blow, never closer than %.2f before it", gap, early);
    printf("gesture test %s\n", bad ? "FAILED" : "passed"); return bad;
}
}
