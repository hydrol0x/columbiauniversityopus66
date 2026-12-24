// Skeleton, clips and their blending; drawing of all people. The files are made by tools/person (README, "People").
#include <array>
#include <map>
#include <set>
#include "load.h"
#include "person.h"
#include "render.h"
#include "player.h"
#include "gl.h"
#include "meter.h"
// ---- a little algebra ------------------------------------------------------------
struct quat { float x = 0, y = 0, z = 0, w = 1; };
static quat operator*(quat a, quat b) { return {a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z}; }
static quat conj(quat q) { return {-q.x, -q.y, -q.z, q.w}; }
static vec3 rot(quat q, vec3 v) { vec3 u{q.x, q.y, q.z}, t = cross(u, v) * 2.f; return v + t * q.w + cross(u, t); }
static quat norm(quat q) { float l = 1 / std::sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w + 1e-20f); return {q.x * l, q.y * l, q.z * l, q.w * l}; }
static quat mixq(quat a, quat b, float t) { float s = a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w < 0 ? -t : t, r = 1 - t; return norm({a.x * r + b.x * s, a.y * r + b.y * s, a.z * r + b.z * s, a.w * r + b.w * s}); }
static quat about(vec3 ax, float a) { float s = std::sin(a / 2); return {ax.x * s, ax.y * s, ax.z * s, std::cos(a / 2)}; }
static quat yawq(float a) { return about({0, 0, 1}, a); }
// ---- files -----------------------------------------------------------------------
struct Clip { std::string name; bool loop; int n; float sec, v, L, duty; std::vector<vec3> hip; std::vector<int16_t> q; };
struct Piece { std::string name; int layer, kind; struct R { uint32_t first, count, base; } r[4]; int ranges;
    int build = 0, season = -1, what = 0 /* 1 bag, 2 cap, 3 hair, 4 hair under a cap */, hair = 0, whole = 0 /* all that somebody of the cast has on in one mesh: 1 above the hips, 2 the same with the hair under a cap, 3 below */, low = 0 /* bits: goes with these PersonDraw::low; 0: not a matter of the lower half */; bool head = false; bool loose() const { return what == 1 || what == 2 || what > 5; } /* always drawn by itself */ };
struct Body { vec3 rest[PB_BONES]; float leg = 1 /* how long the legs are against the player's */; };
struct Corner { float p[3]; uint32_t n; uint16_t uv[2]; uint8_t b[4], w[4], x[4]; };
static struct { std::vector<Body> cast /* 0 is the player */; std::vector<std::string> pics /* of the cast */; bool ok = false; vec3 rest[PB_BONES]; int parent[PB_BONES]; std::vector<Clip> clip; std::vector<int> gait; std::vector<Piece> part; std::vector<Corner> v; std::vector<uint32_t> i; } S;
static const char* kBone[PB_BONES] = {
#include "person_bones.inc"
};
int personBone(const char* n) { for (int k = 0; k < PB_BONES; k++) if (!strcmp(kBone[k], n)) return k; return -1; }
int personClip(const char* n) { for (size_t k = 0; k < S.clip.size(); k++) if (S.clip[k].name == n) return int(k); return -1; }
float personClipTime(int c) { return c >= 0 && c < int(S.clip.size()) ? S.clip[size_t(c)].sec : 1; }
template <class T> static T take(const uint8_t*& p) { T t; memcpy(&t, p, sizeof t); p += sizeof t; return t; }
static bool begins(const std::string& s, const char* w) { return s.rfind(w, 0) == 0; }
static uint32_t capped = 0;                             // bodies with a part hair0cap: hair pressed down for the cap, which stands for hair0 then
static void sortOut(Piece& p) {      // names of parts: head hands hair0.. eyes | top_summer legs shoes bag cap ...; without a season it goes with every outfit
    static const char* kSeason[3] = {"_summer", "_autumn", "_winter"}; for (int k = 0; k < 3; k++) if (p.name.find(kSeason[k]) != std::string::npos) p.season = k; p.what = p.name == "phone" ? 6 : p.name == "cup" ? 7 : p.name == "umbrella" ? 8 : p.name == "muffs" ? 9 : begins(p.name, "bag") ? 1 : p.name == "cap" ? 2 : p.name == "peak" ? 10 : p.name == "tote" ? 11 : p.name == "tail" ? 12 : begins(p.name, "topb") ? 13 : begins(p.name, "bike") ? 14 : begins(p.name, "case") ? 15 : begins(p.name, "hair") ? (p.name.size() > 5 ? (p.name[5] == 'c' ? 5 : 4) : 3) : 0; if (p.what == 5) capped |= 1u << p.build; if (p.what > 2 && p.what < 6) p.hair = p.name[4] - '0'; for (const char* w : {"head", "hair", "eyes", "brows", "cap", "topb", "peak"}) p.head |= begins(p.name, w);
    p.low = p.name == "legs" ? 1 : p.name == "legsshort" ? 2 : p.name == "bare" ? 6 : p.name == "tights" ? 24 : p.name == "skirt" ? 12 : p.name == "skirtlong" ? 16 : p.name == "shoes" ? 31 : 0;
}
vec3 personSkin(int b) { static const vec3 T[8] = {{.80f, .80f, .80f}, {.95f, 1.15f, 1.2f}, {.64f, .58f, .53f}, {.66f, .59f, .55f}, {.52f, 1.35f, 1.9f}, {1, 1.05f, 1.05f}, {.76f, .72f, .68f}, {.76f, .70f, .66f}}; return T[b & 7]; }      // the pictures of light skin are brighter than skin, those of dark skin redder
int personBuilds() { return int(S.cast.size()); }
bool packRead(const std::string& path, std::vector<uint8_t>& raw);
void personLoad() {
    static bool once = false; if (once) return; once = true; std::vector<uint8_t> a, b;
    if (!readFile(assetPath("assets/person/body.bin"), a) || !readFile(assetPath("assets/person/clips.bin"), b) || a.size() < 8 || b.size() < 8 || memcmp(&a[0], "BODY", 4) || memcmp(&b[0], "CLIP", 4)) { fprintf(stderr, "no people: assets/person\n"); return; }
    const auto body = [](const uint8_t* p, int build) { int parts = take<uint16_t>(p), n = take<uint16_t>(p); if (n != PB_BONES) return false; Body B; for (int k = 0; k < n; k++) { B.rest[k] = take<vec3>(p); const int up = take<int16_t>(p); if (!build) S.rest[k] = B.rest[k], S.parent[k] = up; }
    for (int k = 0; k < parts; k++) { Piece q; q.build = build; int l = take<uint8_t>(p); q.name.assign((const char*)p, size_t(l)); p += l; q.layer = take<uint8_t>(p); q.kind = take<uint8_t>(p); q.ranges = take<uint8_t>(p); uint32_t nv[3], ni[3]; for (int r = 0; r < q.ranges; r++) { nv[r] = take<uint32_t>(p); ni[r] = take<uint32_t>(p); }
        for (int r = 0; r < q.ranges; r++) { const uint32_t base = uint32_t(S.v.size()); q.r[r] = {uint32_t(S.i.size()), ni[r], base}; S.v.resize(base + nv[r]); memcpy(&S.v[base], p, nv[r] * sizeof(Corner)); p += nv[r] * sizeof(Corner); for (uint32_t j = 0; j < ni[r]; j++) S.i.push_back(base + take<uint32_t>(p)); }
        sortOut(q); S.part.push_back(q); } static const int T = personBone("thigh_l"); B.leg = B.rest[T].z / S.rest[T].z; S.cast.push_back(B); return true; };
    if (!body(&a[4], 0)) return;
    if (std::vector<uint8_t> c; packRead(assetPath("assets/person/cast.bin"), c) && c.size() > 8 && !memcmp(&c[0], "CAST", 4)) { const uint8_t* p = &c[4]; const int people = take<uint16_t>(p), pics = take<uint16_t>(p); for (int k = 0; k < pics; k++) { const int l = take<uint8_t>(p); S.pics.emplace_back((const char*)p, size_t(l)); p += l; } for (int k = 0; k < people; k++) { const uint32_t l = take<uint32_t>(p); if (!body(p + 4, k + 1)) break; p += l; } }
    const auto clips = [](const std::vector<uint8_t>& b) { if (b.size() < 8 || memcmp(&b[0], "CLIP", 4)) return; const uint8_t* p = &b[4]; const int count = take<uint16_t>(p); if (take<uint16_t>(p) != PB_BONES) return;
        for (int k = 0; k < count; k++) { Clip c; int l = take<uint8_t>(p); c.name.assign((const char*)p, size_t(l)); p += l; c.loop = take<uint8_t>(p); c.n = take<uint16_t>(p); c.sec = take<float>(p); c.v = take<float>(p); c.L = take<float>(p); c.duty = take<float>(p); c.hip.resize(size_t(c.n)); memcpy(&c.hip[0], p, size_t(c.n) * 12); p += c.n * 12; for (auto& h : c.hip) h.z -= S.rest[0].z; /* the file has the height over the ground */ c.q.resize(size_t(c.n) * PB_BONES * 4); memcpy(&c.q[0], p, c.q.size() * 2); p += c.q.size() * 2; S.clip.push_back(std::move(c)); } };
    clips(b); if (std::vector<uint8_t> more; readFile(assetPath("assets/person/clips_people.bin"), more)) clips(more);      // the second file: what only passers-by do
    for (const char* g : {"idle", "stroll", "walk", "brisk", "jog", "run", "sprint"}) if (int k = personClip(g); k >= 0) S.gait.push_back(k); S.ok = S.gait.size() > 1;
}
// ---- poses -----------------------------------------------------------------------
struct Pose { quat q[PB_BONES]; vec3 hip; };            // every bone against its parent; hip: from where the pelvis is at rest
struct Stand { quat q[PB_BONES]; vec3 p[PB_BONES]; };   // every bone in the space of the person
static void sample(const Clip& c, float t, Pose& o, float w) {      // adds the clip at t (0..1) with weight w to o; o begins with all zero
    t -= std::floor(t); float f = t * float(c.loop ? c.n : c.n - 1); int a = std::min(int(f), c.n - 1), b = c.loop ? (a + 1) % c.n : std::min(a + 1, c.n - 1); f -= float(a); const int16_t *A = &c.q[size_t(a) * PB_BONES * 4], *B = &c.q[size_t(b) * PB_BONES * 4]; const float ka = (1 - f) * w / 32767, kb = f * w / 32767;
    o.hip = o.hip + (c.hip[size_t(a)] * (1 - f) + c.hip[size_t(b)] * f) * w;
    for (int k = 0; k < PB_BONES; k++, A += 4, B += 4) { quat& q = o.q[k]; const float s = float(A[0]) * B[0] + float(A[1]) * B[1] + float(A[2]) * B[2] + float(A[3]) * B[3] < 0 ? -kb : kb; quat r{A[0] * ka + B[0] * s, A[1] * ka + B[1] * s, A[2] * ka + B[2] * s, A[3] * ka + B[3] * s}; if (q.x * r.x + q.y * r.y + q.z * r.z + q.w * r.w < 0) r = {-r.x, -r.y, -r.z, -r.w}; q = {q.x + r.x, q.y + r.y, q.z + r.z, q.w + r.w}; }
}
static void zero(Pose& o) { for (auto& q : o.q) q = {0, 0, 0, 0}; o.hip = {}; }
static void stand(const Pose& o, Stand& s, const Body& b) { for (int k = 0; k < PB_BONES; k++) { const int p = S.parent[k]; if (p < 0) { s.q[k] = o.q[k]; s.p[k] = b.rest[k] + vec3{o.hip.x, o.hip.y, 0}; s.p[k].z = (S.rest[k].z + o.hip.z) * b.leg; } else { s.q[k] = s.q[p] * o.q[k]; s.p[k] = s.p[p] + rot(s.q[p], b.rest[k] - b.rest[p]); } } }
static void matrices(const Stand& s, Bones& o, const Body& b) { for (int k = 0; k < PB_BONES; k++) { const vec3 X = rot(s.q[k], {1, 0, 0}), Y = rot(s.q[k], {0, 1, 0}), Z = rot(s.q[k], {0, 0, 1}), t = s.p[k] - rot(s.q[k], b.rest[k]); float m[12] = {X.x, Y.x, Z.x, t.x, X.y, Y.y, Z.y, t.y, X.z, Y.z, Z.z, t.z}; memcpy(o.m[k], m, sizeof m); } }
static int gaitOf(float v, float& f) { size_t k = 0; while (k + 2 < S.gait.size() && v > S.clip[size_t(S.gait[k + 1])].v) k++; const float a = S.clip[size_t(S.gait[k])].v, b = S.clip[size_t(S.gait[k + 1])].v; f = clampf((v - a) / (b - a), 0, 1); return int(k); }
float personStride(float v) { if (!S.ok) return 1.4f; float f; int k = gaitOf(v, f); const float b = S.clip[size_t(S.gait[size_t(k) + 1])].L; return k ? mixf(S.clip[size_t(S.gait[size_t(k)])].L, b, f) : b * std::max(f, .3f); }
static void gaitPose(const PersonIn& in, Pose& o) { zero(o); const float cw = in.clip >= 0 && in.clip < int(S.clip.size()) ? in.clipW : 0; if (cw > 0) sample(S.clip[size_t(in.clip)], in.clipW < 1 ? in.time / S.clip[size_t(in.clip)].sec : in.phase, o, cw); if (cw < 1) { float f; const int k = gaitOf(in.speed, f); const float ph = in.back ? 1 - in.phase : in.phase; auto part = [&](int g, float w) { if (w > .001f) { const Clip& c = S.clip[size_t(S.gait[size_t(g)])]; sample(c, g ? ph : in.time / c.sec, o, w); } }; part(k, (1 - f) * (1 - cw)); part(k + 1, f * (1 - cw)); } for (auto& q : o.q) q = norm(q); }
static void look(Pose& o, float yaw, float pitch) {      // chest, neck and head share it; the turn is given in the space of each bone's parent, which stands nearly upright
    static const float share[3] = {.18f, .34f, .48f}; for (int k = 0; k < 3; k++) { quat& q = o.q[PB_SPINE3 + k]; q = yawq(yaw * share[k]) * about({0, 1, 0}, -pitch * share[k]) * q; }
}
static void armOver(const PersonIn& in, Pose& o) {      // the bones of the right arm stand together in the list, from the collar bone to the last of the fingers
    if (in.over < 0 || in.over >= int(S.clip.size()) || in.overW <= 0) return; static const int a = personBone("clavicle_r"), b = personBone("finger_02_r"); Pose q; zero(q); const Clip& c = S.clip[size_t(in.over)]; sample(c, in.time / c.sec, q, 1);
    for (int k = a; k <= b; k++) { quat r = norm(q.q[k]); const quat& p = o.q[k]; const float w = p.x * r.x + p.y * r.y + p.z * r.z + p.w * r.w < 0 ? -in.overW : in.overW, v = 1 - in.overW; o.q[k] = norm({p.x * v + r.x * w, p.y * v + r.y * w, p.z * v + r.z * w, p.w * v + r.w * w}); }
}
static void bearing(const PersonIn& in, Pose& o) {      // how somebody holds themselves: a bent back with the head up again, arms that swing less than the one's whose walk was recorded
    if (in.stoop != 0) { static const float share[5] = {.25f, .35f, .40f, -.15f, -.60f}; for (int k = 0; k < 5; k++) { quat& q = o.q[PB_SPINE1 + k]; q = about({0, 1, 0}, in.stoop * share[k]) * q; } }
    if (in.swing < 1 && S.gait.size()) { static const int a[2] = {personBone("clavicle_l"), personBone("clavicle_r")}; Pose q; zero(q); const Clip& c = S.clip[size_t(S.gait[0])]; sample(c, in.time / c.sec, q, 1); const float w0 = (1 - in.swing) * (in.clip >= 0 ? 1 - in.clipW : 1); for (int s = 0; s < 2; s++) for (int k = a[s]; k < a[s] + 6; k++) { const quat r = norm(q.q[k]), p = o.q[k]; const float w = p.x * r.x + p.y * r.y + p.z * r.z + p.w * r.w < 0 ? -w0 : w0, v = 1 - w0; o.q[k] = norm({p.x * v + r.x * w, p.y * v + r.y * w, p.z * v + r.z * w, p.w * v + r.w * w}); } }
}
void personPose(const PersonIn& in, Bones& out) { if (!S.ok) return; Pose p; Stand s; gaitPose(in, p); bearing(in, p); armOver(in, p); if (in.lookYaw != 0 || in.lookPitch != 0) look(p, in.lookYaw, in.lookPitch); const Body& b = S.cast[size_t(in.build < int(S.cast.size()) ? in.build : 0)]; stand(p, s, b); matrices(s, out, b); }
void personBeside(Bones& b, float up, float lift, float roll) {      // it hangs on the bones of the backpack and of the coat tails, which nobody who pushes one has; axles as in tools/person/things.py
    static const int B[3] = {personBone("bag"), personBone("coat_f"), personBone("coat_b")}; static const vec3 AX[3] = {{0, 0, 0}, {.60f, 0, .335f}, {-.42f, 0, .335f}}, mid{.09f, 0, 0}; const quat P = about({0, 1, 0}, -std::atan(up)), R = about({0, 1, 0}, std::remainder(roll, 2 * PI));
    for (int k = 0; k < 3; k++) { const quat q = k ? P * R : P; const vec3 t = mid + vec3{0, 0, lift} + rot(P, AX[k] - mid) - rot(q, AX[k]), X = rot(q, {1, 0, 0}), Y = rot(q, {0, 1, 0}), Z = rot(q, {0, 0, 1}); const float m[12] = {X.x, Y.x, Z.x, t.x, X.y, Y.y, Z.y, t.y, X.z, Y.z, Z.z, t.z}; memcpy(b.m[B[k]], m, sizeof m); }
}
// ---- the player's body -----------------------------------------------------------
static float wrap(float a) { return std::remainder(a, 2 * PI); }
static quat between(vec3 a, vec3 b) { a = normalize(a); b = normalize(b); const float d = dot(a, b); const vec3 c = cross(a, b); return d < -.9999f ? about({0, 1, 0}, PI) : norm({c.x, c.y, c.z, 1 + d}); }
static vec3 spin(vec3 v, float a) { const float c = std::cos(a), s = std::sin(a); return {v.x * c - v.y * s, v.x * s + v.y * c, v.z}; }
static void carry(Stand& s, const Pose& o, int from, int to) { for (int k = from; k < to; k++) { const int p = S.parent[k]; s.q[k] = s.q[p] * o.q[k]; s.p[k] = s.p[p] + rot(s.q[p], S.rest[k] - S.rest[p]); } }      // children again, after a parent was moved
// thigh and shin turned so that the ankle comes to `to`; the knee stays on the side on which it was. Returns by how much the leg is too short.
static float leg(Stand& s, int thigh, vec3 to, quat foot, quat ball) {
    const vec3 h = s.p[thigh]; const float l1 = length(S.rest[thigh + 1] - S.rest[thigh]), l2 = length(S.rest[thigh + 2] - S.rest[thigh + 1]); vec3 d = to - h; const float D = length(d), R = (l1 + l2) * .9992f, L = clampf(D, .25f, R); const vec3 u = d * (1 / std::max(D, 1e-4f));
    vec3 f = rot(s.q[thigh + 1], {1, 0, 0}); f = f + rot(foot, {1, 0, 0}) * .35f; f = f - u * dot(f, u); f = normalize(f); const float a = (l1 * l1 - l2 * l2 + L * L) / (2 * L), e = std::sqrt(std::max(0.f, l1 * l1 - a * a)); const vec3 knee = h + u * a + f * e, an = h + u * L;
    const auto put = [&](int b, vec3 was, vec3 now) { s.q[b] = norm(between(was, now) * s.q[b]); vec3 g = rot(s.q[b], {1, 0, 0}), ax = normalize(now), w = f - ax * dot(f, ax), q = g - ax * dot(g, ax); s.q[b] = norm(about(ax, std::atan2(dot(cross(q, w), ax), dot(q, w))) * s.q[b]); };
    put(thigh, rot(s.q[thigh], S.rest[thigh + 1] - S.rest[thigh]), knee - h); s.p[thigh + 1] = knee; put(thigh + 1, rot(s.q[thigh + 1], S.rest[thigh + 2] - S.rest[thigh + 1]), an - knee); s.p[thigh + 2] = an; s.q[thigh + 2] = foot; s.q[thigh + 3] = ball; s.p[thigh + 3] = an + rot(foot, S.rest[thigh + 3] - S.rest[thigh + 2]); return D - R;
}
// Is there an edge within a foot's length of p? Then how far along F the foot has to go so that it stands in the middle of a tread; g: the floor there.
static float onTread(vec3 p, vec3 F, float& g) {
    float z[17]; bool step = false; const float D = .05f; for (int k = 0; k < 17; k++) { const float f = floorUnder({p.x + F.x * (k - 8) * D, p.y + F.y * (k - 8) * D, p.z}, .55f, .8f); z[k] = f > -1e8f ? f : k ? z[k - 1] : p.z; if (k > 4 && k <= 12) step |= std::fabs(z[k] - z[k - 1]) > .07f; }
    g = z[8]; if (!step) return 0; float best = 9, at = 0; for (int a = 0; a < 17;) { int b = a; while (b + 1 < 17 && std::fabs(z[b + 1] - z[b]) < .07f) b++; const float x0 = a ? (a - 8.5f) * D : -9, x1 = b < 16 ? (b - 7.5f) * D : 9; if (x1 - x0 > .17f) { const float c = x1 - x0 < .32f ? (x0 + x1) / 2 : clampf(0, x0 + .15f, x1 - .15f); if (std::fabs(c) < best) { best = std::fabs(c); at = c; g = z[a]; } } a = b + 1; } return best < .3f ? at : 0;
}
// the slope under a shoe that stands at p; an edge of a step is none
static vec3 floorTilt(vec3 p, float yaw) {
    const vec3 F{std::cos(yaw), std::sin(yaw), 0}, L{-F.y, F.x, 0}; float z[4]; const vec3 q[4] = {p + F * .09f, p - F * .09f, p + L * .05f, p - L * .05f}; for (int k = 0; k < 4; k++) { z[k] = floorUnder({q[k].x, q[k].y, p.z}, .3f, .3f); if (z[k] < -1e8f) return {0, 0, 1}; }
    const float a = (z[0] - z[1]) / .18f, b = (z[2] - z[3]) / .10f; if (std::fabs(a) > .4f || std::fabs(b) > .4f) return {0, 0, 1}; return normalize(vec3{0, 0, 1} - F * a - L * b);
}
static const int THIGH[2] = {30, 34}, ARM[2] = {7, 20}, HAND[2] = {11, 23};
static float dutyAt(float v) { static const float V[8] = {.5f, 1.3f, 2, 2.6f, 3.2f, 4.2f, 6, 8}, D[8] = {.68f, .62f, .58f, .40f, .35f, .30f, .24f, .21f}; int k = 0; while (k < 6 && v > V[k + 1]) k++; return mixf(D[k], D[k + 1], clampf((v - V[k]) / (V[k + 1] - V[k]), 0, 1)); }      // share of the stride for which a foot is down, the same as in tools/person/motion.py
void Figure::step(const Walker& w, float dt) {
    if (!S.ok || w.flying) { hidden = true; any = false; return; } hidden = false; dt = clampf(dt, 1e-4f, .05f); time += dt; const PersonDraw was = d; const bool fresh = !any || length(w.feet - was.at) > 2.5f; if (fresh) { any = false; speed = w.speed; dir = dip = dipV = air = drop = lean = bank = 0; base = w.feet.z; vel = {}; turn = 0; bag.on = hair.on = false; for (auto& f : foot) f = {}; }
    const auto ease = [dt](float& a, float b, float r) { a += (b - a) * (1 - std::exp(-dt * r)); }; const float v = length(vec2{w.vel.x, w.vel.y}), H = w.heading; ease(speed, std::min(v, w.onGround() ? w.speed + .4f : 99.f), 12);
    // which way it goes against the way the hips look: aside with the hips half turned, backwards with the walk played backwards
    float to = v > .15f ? wrap(std::atan2(w.vel.y, w.vel.x) - H) : 0; if (std::fabs(to) > (back ? 1.45f : 1.85f)) { back = true; to = wrap(to + PI); } else if (v > .15f) back = false; dir = wrap(dir); ease(dir, to, v > .15f ? 9 : 5); const float hips = dir * .55f, rest = dir - hips;
    const vec3 acc = fresh ? vec3{} : (w.vel - vel) * (1 / dt); vel = w.vel; const vec3 fw{std::cos(H), std::sin(H), 0}, lf{-fw.y, fw.x, 0}; const bool ground = w.onGround(); ease(lean, ground ? clampf(dot(acc, fw) * .022f, -.10f, .14f) : 0, 7); ease(bank, ground ? clampf(dot(acc, lf) * .025f, -.13f, .13f) : 0, 6);
    ease(turn, fresh ? 0 : clampf(wrap(H - was.yaw) / dt, -5, 5), 10); if (w.jumped) airPhase = w.phase; ease(air, ground ? 0.f : 1.f, ground ? 30 : 14); ease(crouch, w.crouch, 10);
    // the knees give on landing, and bend before a jump
    if (w.landed) dipV += clampf(w.landSpeed, 0, 6) * 1.25f; { const float k = 190, c = 21; for (int i = 0; i < 4; i++) { dipV += (-k * dip - c * dipV) * dt / 4; dip = clampf(dip + dipV * dt / 4, -.05f, .42f); } } const float want = dip + (w.jumpIn > 0 ? .13f * smoothstep(0, .09f, w.jumpIn) : 0) + crouch * .36f;
    PersonIn in; in.speed = speed; in.phase = air > .3f && !ground ? airPhase : w.phase; in.time = time; in.back = back; Pose p; gaitPose(in, p); const float clipL = personStride(speed), reach = clampf(w.stride / std::max(.4f, clipL), .55f, 1.35f), moving = smoothstep(.12f, .5f, speed);
    // body: hips half into the way it goes, chest back to the front; leans with the push of the legs, and forward over bent knees
    const float fold = want * 1.05f + crouch * .10f, effort = smoothstep(2.5f, 5.5f, speed); ease(breath, effort, effort > breath ? .12f : .05f); const float br = std::sin(time * (1.5f + 2.6f * breath)) * (.010f + .022f * breath) * (1 - moving * .6f);
    p.q[0] = yawq(hips) * about({0, 1, 0}, lean * .6f + fold * .45f) * about({1, 0, 0}, -bank * .7f) * p.q[0]; for (int k = 1; k < 4; k++) p.q[k] = yawq(-hips / 3) * about({0, 1, 0}, lean * .15f + fold * .30f + (k == 3 ? -br : 0)) * p.q[k];
    // jump: arms go up and out, and are held out on the way down
    if (air > .01f) { const float up = w.stand == Walker::RISING ? 1.f : .55f; for (int s = 0; s < 2; s++) { const float g = s ? -1.f : 1.f; p.q[ARM[s]] = about({1, 0, 0}, g * air * (.55f * (1.4f - up) + .20f)) * about({0, 1, 0}, -air * up * .22f) * p.q[ARM[s]]; p.q[ARM[s] + 2] = p.q[ARM[s] + 2] * about({0, 1, 0}, -air * .45f); } }
    ease(climb, w.climb > 0 ? 1.f : 0.f, 16); if (climb > .01f) { const float c = w.climb > 0 ? w.climb : 1.f; for (int s = 0; s < 2; s++) { p.q[ARM[s]] = mixq(p.q[ARM[s]], about({0, 1, 0}, -mixf(2.0f, .25f, smoothstep(0, .8f, c))) * p.q[ARM[s]], climb); p.q[ARM[s] + 2] = mixq(p.q[ARM[s] + 2], p.q[ARM[s] + 2] * about({0, 1, 0}, -.9f * std::sin(PI * std::min(1.f, c * 1.2f))), climb); } }      // pulls itself up: hands on the edge, from above the head to beside the hips
    if (want > .02f) for (int s = 0; s < 2; s++) p.q[ARM[s]] = about({0, 1, 0}, fold * .75f) * p.q[ARM[s]];      // arms keep hanging when the chest bends
    ease(lookYaw, clampf(wrap(w.view - H), -1.35f, 1.35f), 14); ease(lookPitch, clampf(w.pitch, -1.f, .8f), 14); look(p, lookYaw, lookPitch * (w.first ? .55f : .85f) + fold * .9f + lean * .8f);
    Stand s; ease(base, w.ground != 0 ? w.ground : w.feet.z, 18); if (!ground || std::fabs(base - w.feet.z) > .45f) base = w.feet.z; vec3 at = w.feet; at.z = base; if (w.first) { if (fresh) eye = S.rest[38]; at = at - spin({eye.x + .03f + .09f * smoothstep(0, 1.2f, -w.pitch), 0, 0}, H); }      // through its own eyes: the body stands so far back that the neck is behind and below the camera
    float lower = want; p.hip.z -= lower; stand(p, s, S.cast[0]);
    // feet: where the clip has them, stretched to the stride of the walker, turned into its way; the one that stands stays where it came down
    const float duty = dutyAt(speed); float shortBy = 0; vec3 goal[2]; quat fq[2], bq[2]; bool late[2] = {false, false}; const float still = 1 - moving; int busy = 0; for (auto& f : foot) busy += f.t < 1;
    for (int k = 0; k < 2; k++) {
        Foot& f = foot[k]; const int th = THIGH[k]; const float ph = in.phase + (k ? .5f : 0), mid = ph - std::floor(ph), m2 = back ? wrap((1 - mid) * 2 * PI) / (2 * PI) + (wrap((1 - mid) * 2 * PI) < 0 ? 1.f : 0.f) : mid;
        vec3 a = s.p[th + 2]; a.z += lower; const quat tw = yawq(rest); { vec3 e = spin(a, -hips); e.x *= mixf(1, reach, moving); a = spin(e, dir); } fq[k] = tw * s.q[th + 2]; bq[k] = tw * s.q[th + 3]; if (fold > 0) { const quat un = about({0, 1, 0}, -0.f); fq[k] = un * fq[k]; } { const quat hp = conj(yawq(dir) * about({0, 1, 0}, lean * .6f + fold * .45f) * about({1, 0, 0}, -bank * .7f) * conj(yawq(dir))); fq[k] = norm(hp * fq[k]); bq[k] = norm(hp * bq[k]); }
        const vec3 nose = rot(fq[k], {1, 0, 0}); const float yaw = H + std::atan2(nose.y, nose.x); /* where the clip points the foot; one that stands keeps its own */ if (f.down) f.tw = wrap(f.yaw - yaw); else f.tw *= std::exp(-dt * 13); const bool stance = ground && (moving > .5f ? m2 < duty - .02f : true), onHeel = stance && moving > .5f && m2 < duty * .30f && !back; const vec3 toBall = S.rest[th + 3] - S.rest[th + 2], offs[2] = {rot(fq[k], {toBall.x, toBall.y, -S.rest[th + 2].z}), rot(fq[k], {-.062f, 0, -S.rest[th + 2].z})};
        if (f.heel != onHeel) { if (f.down) f.at = f.at + spin(rot(yawq(clampf(f.tw, -.9f, .9f)), offs[onHeel] - offs[!onHeel]), H); f.heel = onHeel; }      // rolled over: from now on the ball of the foot is what stays
        const vec3 off = offs[onHeel]; const vec3 ball = at + spin(a + off, H), F = v > .1f ? w.vel * (1 / v) : fw; const float left = 1 - m2;
        if (moving > .5f || !ground) {
            f.t = 1; if (stance && !f.down) { f.at = ball + f.pull; f.yaw = yaw; const vec3 mid = f.at + F * (onHeel ? .13f : back ? .07f : -.07f); float g; onTread({mid.x, mid.y, w.feet.z}, F, g); f.z = g; } f.down = stance;
            if (stance) { f.pull = f.at - ball; f.pull.z = 0; if (const float l = length(f.pull); l > .36f) { f.pull = f.pull * (.36f / l); f.at = ball + f.pull; } f.z0 = f.z; }
            else if (ground) { const float part = left / std::max(.2f, 1 - duty); const vec3 land = at + F * ((left + .25f) * w.stride) + lf * (k ? -.08f : .08f); float g; const float shift = onTread({land.x, land.y, w.feet.z}, F, g); f.pull = f.pull + (F * shift - f.pull) * (1 - std::exp(-dt * mixf(16, 8, clampf(part, 0, 1)))); f.z = mixf(g, f.z0, smoothstep(.15f, .85f, part)); }      // on its way it makes for the middle of the tread on which it will stand
            else { f.pull = f.pull * std::exp(-dt * 11); f.z0 = f.z = w.feet.z; }
        } else {      // on the spot: a foot stays until the body has turned or moved too far for it, then it is set anew
            if (!f.down) { f.at = ball + f.pull; f.yaw = yaw; f.down = true; f.t = 1; const float g = floorUnder({f.at.x, f.at.y, w.feet.z}, .5f, .6f); f.z = g > -1e8f ? g : w.feet.z; }
            const float ahead = clampf(turn * .22f, -.55f, .55f), yaw1 = yaw + ahead; const vec3 to = at + spin(a + off, H + ahead); const float far = length(vec2{ball.x - f.at.x, ball.y - f.at.y}), twist = std::fabs(wrap(yaw - f.yaw)); if (f.t >= 1 && !busy && (far > .085f || twist > .42f)) { f.t = 0; f.from = f.at; f.fromYaw = f.yaw; f.z0 = f.z; busy++; }
            if (f.t < 1) { f.t = std::min(1.f, f.t + dt / mixf(.30f, .17f, clampf(std::fabs(turn) / 3, 0, 1))); const float q = smoothstep(0, 1, f.t); f.at = f.from + (to - f.from) * q; f.yaw = f.fromYaw + wrap(yaw1 - f.fromYaw) * q; const float g = floorUnder({to.x, to.y, w.feet.z}, .5f, .6f); f.z = mixf(f.z0, g > -1e8f ? g : w.feet.z, q) + .045f * std::sqrt(std::sin(PI * f.t)); if (f.t >= 1) f.z = g > -1e8f ? g : w.feet.z; }
            f.pull = f.at - ball; f.pull.z = 0;
        }
        if (f.down) f.tw = wrap(f.yaw - yaw); if (const float tw2 = f.tw; tw2 != 0) { const quat z = yawq(clampf(tw2, -.9f, .9f)); const vec3 o2 = rot(z, off); a = a + off - o2; fq[k] = z * fq[k]; bq[k] = z * bq[k]; }
        a = a + spin(f.pull, -H); a.z += (f.z - at.z) * (1 - air); if (air > .01f) { const float tuck = air * (w.stand == Walker::RISING ? .10f : .05f) * (1 + .5f * effort); a.z += tuck * (k ? 1.5f : .8f) * (ground ? air : 1.f) + (ground ? 0.f : dip); a.x += air * (k ? -.10f : .07f) * (1 - effort); fq[k] = fq[k] * about({0, 1, 0}, air * .45f); }
        if (!f.down) f.floor = f.set ? vec3{0, 0, 1} : f.floor; else if (!f.set) f.floor = floorTilt(f.at, H + dir); f.set = f.down;
        f.up = normalize(f.up + ((ground ? f.floor : vec3{0, 0, 1}) - f.up) * (1 - std::exp(-dt * 18))); if (f.up.z < .9995f) { const quat t = between({0, 0, 1}, spin(f.up, -H)); const vec3 o2 = rot(yawq(f.tw), off); a = a + o2 - rot(t, o2); fq[k] = t * fq[k]; bq[k] = t * bq[k]; }      // the sole lies on the slope, turned about the point that stands
        if (ground && !f.down && moving > .5f) {      // a foot on its way stays clear of the ground and of the steps before it, and comes down from above at the very end
            const float room = std::min(.018f, .45f * (1 - m2)); float up = 0; for (int e = 0; e < 3; e++) { const vec3 o = rot(e ? bq[k] : fq[k], e ? vec3{e == 1 ? .075f : 0.f, 0, -S.rest[th + 3].z} : vec3{-.062f, 0, -S.rest[th + 2].z}), q = at + spin(a + (e ? rot(fq[k], toBall) + o : o), H); for (int i = 0; i < 4; i++) { const float far = i * .05f; if (far > (1 - m2) * w.stride) break; const vec3 g{q.x + F.x * far, q.y + F.y * far, w.feet.z}; const float z = floorUnder(g, .55f, .8f); if (z > -1e8f) up = std::max(up, z + room - far * 1.3f - q.z); } }
            f.clear = std::max(up, f.clear * std::exp(-dt * 14)); a.z += std::min(f.clear, .35f);
        } else { f.clear *= std::exp(-dt * 30); }
        goal[k] = a; const float l = length(S.rest[th + 1] - S.rest[th]) + length(S.rest[th + 2] - S.rest[th + 1]); late[k] = f.down && ground && moving > .5f && m2 > (back ? 0.f : duty * .45f) && !onHeel; if (const float due = late[k] ? 1 - smoothstep(.45f, .65f, m2 / duty) : f.down || !ground ? 1.f : moving > .5f ? smoothstep(.80f, .99f, m2) : 0.f; due > 0) { const vec3 h = s.p[th]; const float r2 = l * l * .997f - (a.x - h.x) * (a.x - h.x) - (a.y - h.y) * (a.y - h.y), top = a.z + std::sqrt(std::max(.01f, r2)); shortBy = std::max(shortBy, (h.z - top) * due); }
    }
    if (shortBy > drop) drop = shortBy; else ease(drop, shortBy, 9); if (drop > .0005f) { for (auto& q : s.p) q.z -= drop; } 
    for (int k = 0; k < 2; k++) if (late[k]) {      // a leg left behind does not pull the hips down: its heel comes up, about the ball of the foot
        const int th = THIGH[k]; const vec3 h = s.p[th], tb = S.rest[th + 3] - S.rest[th + 2], sole{tb.x, tb.y, -S.rest[th + 2].z}, pivot = goal[k] + rot(fq[k], sole), side = rot(fq[k], {0, 1, 0}); const float far = (length(S.rest[th + 1] - S.rest[th]) + length(tb * 0 + S.rest[th + 2] - S.rest[th + 1])) * .9975f; const quat q0 = fq[k];
        for (int i = 1; i < 90 && length(goal[k] - h) > far; i++) { fq[k] = about(side, i * .0087f) * q0; goal[k] = pivot - rot(fq[k], sole); }
    }
    for (int k = 0; k < 2; k++) leg(s, THIGH[k], goal[k], fq[k], bq[k]); (void)still;
    // what hangs on the body comes after it: bag and hair, each a weight on a spring
    const auto swing = [&](Swing& g, int bone, vec3 arm, float k, float c, float max) { const vec3 home = at + spin(s.p[bone] + rot(s.q[bone], arm), H); if (!g.on || length(g.at - home) > .5f) g = {home, w.vel, true}; for (int i = 0; i < 4; i++) { const float h = dt / 4; g.v = g.v + ((home - g.at) * k - (g.v - w.vel) * c + vec3{0, 0, 0}) * h; g.at = g.at + g.v * h; } vec3 e = spin(g.at - home, -H); const float l = length(e); if (l > max) e = e * (max / l); return e; };
    { const vec3 a{-.05f, 0, -.34f}, e = swing(bag, PB_SPINE3, a, 420, 17, .05f); const vec3 arm = rot(s.q[PB_SPINE3], a); s.q[40] = norm(between(arm, arm + e) * s.q[PB_SPINE3]); s.p[40] = s.p[PB_SPINE3] + rot(s.q[PB_SPINE3], S.rest[40] - S.rest[PB_SPINE3]) + vec3{0, 0, clampf(e.z, -.02f, .02f)}; }
    { const vec3 a{0, 0, .22f}, e = swing(hair, PB_HEAD, a, 900, 26, .02f); const vec3 arm = rot(s.q[PB_HEAD], a); s.q[41] = norm(between(arm, arm + e) * s.q[PB_HEAD]); }
    // eyes do what is left for the head; the front and the back of a long coat go with the thighs
    { const float ex = clampf(wrap(w.view - H) - lookYaw, -.3f, .3f); for (int k = 38; k < 40; k++) s.q[k] = s.q[PB_HEAD] * yawq(ex); for (int k = 0; k < 2; k++) { const vec3 a = rot(s.q[THIGH[0]], {0, 0, -1}), b = rot(s.q[THIGH[1]], {0, 0, -1}); const float x = k ? std::min({a.x, b.x, 0.f}) : std::max({a.x, b.x, 0.f}); s.q[42 + k] = norm(about({0, 1, 0}, -std::asin(clampf(x, -.8f, .8f)) * .7f) * yawq(hips)); s.p[42 + k] = s.p[0] + rot(s.q[0], S.rest[42 + k] - S.rest[0]); } }
    const vec3 e = (s.p[38] + s.p[39]) * .5f; if (fresh) eye = e; ease(eye.x, e.x, 5); ease(eye.y, e.y, 2);
    matrices(s, d.now, S.cast[0]); d.at = at; d.yaw = H; d.at0 = fresh ? d.at : was.at; d.before = fresh ? d.now : was.now; d.yaw0 = fresh ? d.yaw : was.yaw;
    d.noHead = w.first || w.camera < .5f; const int wear = outfit >= 0 ? outfit : day < 75 || day > 320 ? PP_WINTER : day > 135 && day < 265 ? PP_SUMMER : PP_AUTUMN; d.outfit = uint8_t(wear); d.bag = bagOn; d.capOn = wear == PP_WINTER; any = true;
    static const vec3 TOP[3] = {{.22f, .31f, .40f}, {.21f, .222f, .235f}, {.040f, .052f, .080f}}; d.skin = {.70f, .615f, .555f}; d.hairC = {.125f, .080f, .054f}; d.top = TOP[wear]; d.legs = {.80f, .80f, .82f}; d.shoes = {.72f, .71f, .69f}; d.bagC = {.026f, .029f, .033f}; d.cap = {.115f, .040f, .045f};      // the colours of the walker's things, linear
}
float Figure::knee(int k) const { const auto way = [&](int b) { const float* m = d.now.m[b]; const vec3 a = S.rest[b + 1] - S.rest[b]; return normalize(vec3{m[0] * a.x + m[1] * a.y + m[2] * a.z, m[4] * a.x + m[5] * a.y + m[6] * a.z, m[8] * a.x + m[9] * a.y + m[10] * a.z}); }; return std::acos(clampf(dot(way(THIGH[k]), way(THIGH[k] + 1)), -1, 1)) * 180 / PI; }
vec3 Figure::sole(int k, bool ball, bool before) const { const int b = THIGH[k] + (ball ? 3 : 2); const Bones& B = before ? d.before : d.now; const float* m = B.m[b]; vec3 p = S.rest[b]; p.z = 0; if (!ball) p.x -= .062f; const vec3 q{m[0] * p.x + m[1] * p.y + m[2] * p.z + m[3], m[4] * p.x + m[5] * p.y + m[6] * p.z + m[7], m[8] * p.x + m[9] * p.y + m[10] * p.z + m[11]}; return (before ? d.at0 : d.at) + spin(q, before ? d.yaw0 : d.yaw); }
// ---- tests -----------------------------------------------------------------------
// In a list of --shots:  person off  |  person x y yaw gait|speed phase [summer|autumn|winter] [moving]      yaw in degrees; gait: the name of a clip; stands there for the pictures that follow
bool personLine(const std::string& l, std::vector<PersonDraw>& people, World& w) {
    if (l.rfind("person ", 0)) return false; if (l == "person off") { people.clear(); return true; } char g[40], wear[40] = "summer"; float x, y, yaw, ph; if (sscanf(l.c_str(), "person %f %f %f %39s %f %39s", &x, &y, &yaw, g, &ph, wear) < 5) { fprintf(stderr, "person x y yaw gait phase [summer|autumn|winter]\n"); return true; }
    int id = -1; if (char* c = strchr(wear, ':')) { *c = 0; id = atoi(c + 1); }      // autumn:17  dressed as number 17 of the crowd is on such a day
    int who = 0; if (size_t q = strlen(wear); q && isdigit(wear[q - 1])) { who = wear[q - 1] - '0'; wear[q - 1] = 0; }      // autumn3: the third of the cast
    PersonIn in; int thing = 0; in.build = who < personBuilds() ? who : 0; if (char* c = strchr(g, 43)) { *c = 0; in.over = personClip(c + 1); if (!strcmp(c + 1, "arm_phone")) in.lookPitch = -.62f; thing = !strcmp(c + 1, "arm_umbrella") ? 3 : !strcmp(c + 1, "arm_cup") ? 2 : !strcmp(c + 1, "arm_strap") ? 0 : !strcmp(c + 1, "arm_bike") ? 9 : !strcmp(c + 1, "arm_case") ? 10 : 1; } /* idle+arm_phone */ in.clip = personClip(g); in.speed = in.clip < 0 ? float(atof(g)) : 0; in.phase = ph; in.time = ph; PersonDraw d; d.at = d.at0 = {x, y, w.groundZ(x, y)}; d.yaw = d.yaw0 = yaw * PI / 180; d.outfit = !strcmp(wear, "winter") ? PP_WINTER : !strcmp(wear, "autumn") ? PP_AUTUMN : PP_SUMMER; d.build = uint8_t(in.build); d.thing = uint8_t(thing); if (who) { d.hair = uint8_t(int(ph * 10) & 1); d.skin = personSkin(who); d.hairC = {.12f, .09f, .07f}; static const vec3 TC[8] = {{1, 1, 1}, {.50f, .10f, .12f}, {.62f, .66f, .70f}, {.10f, .14f, .22f}, {.16f, .22f, .14f}, {.70f, .62f, .48f}, {.05f, .05f, .06f}, {.24f, .26f, .30f}}; d.top = TC[who & 7]; d.bagC = TC[(who + 3) & 7]; d.bag = who % 3 == 1; d.muffs = who == 6; d.capOn = who == 7 && d.outfit == PP_WINTER; d.cap = TC[1]; d.legs = who & 1 ? vec3{.9f, .9f, 1} : vec3{.35f, .35f, .38f}; d.shoes = who & 2 ? vec3{.9f, .9f, .9f} : vec3{.16f, .14f, .13f}; } if (id >= 0) { dress(d, uint32_t(id), d.outfit == PP_WINTER ? 1.f : d.outfit == PP_AUTUMN ? 14.f : 27.f, thing == 3); in.build = d.build; } personPose(in, d.now); if (thing > 8) { d.thing = 0; d.beside = uint8_t(thing - 8); d.bag = d.tote = d.tail = false; personBeside(d.now, 0, 0, ph * 6); } d.before = d.now; people.push_back(d); return true;
}
// ---- drawing ---------------------------------------------------------------------
void loadArray(GLuint& tex, const std::vector<std::string>& files, int size, bool bc, int kind);
static const int TW = PB_BONES * 6 + 11, ROWS = 128;    // of the texture of bones: this frame's matrices, last frame's, then place and colours
static bool wears(const Piece& p, const PersonDraw& d) { return (p.season < 0 || p.season == d.outfit) && (!p.low || p.low >> d.low & 1) && (p.what == 0 || (p.what > 13 ? d.beside == p.what - 13 : p.what == 13 ? d.hood : p.what == 12 ? d.tail : p.what == 11 ? d.tote : p.what == 10 ? d.capOn == 2 : p.what == 9 ? d.muffs : p.what > 5 ? d.thing == p.what - 5 : p.what == 1 ? d.bag : p.what == 2 ? d.capOn == 1 : p.hair == d.hair && (p.what == 5 ? d.capOn : p.what == 4 ? !d.capOn : !d.capOn || !(capped >> p.build & 1)))); }
// the fourth range of somebody all in one: corners of the third that lie in the same small box become one. For a person less than a hundred lines high
static void coarse(Piece& w) {
    std::map<std::array<int, 4>, uint32_t> box; std::set<std::array<uint32_t, 3>> seen; const auto q = w.r[2]; w.r[3] = {uint32_t(S.i.size()), 0, 0}; for (uint32_t k = 0; k + 2 < q.count; k += 3) { uint32_t t[3]; for (int j = 0; j < 3; j++) { const uint32_t v = S.i[q.first + k + uint32_t(j)]; const float* p = S.v[v].p; const float g = p[2] > 1.42f ? .055f : std::fabs(p[1]) > .26f ? .05f : .085f; t[j] = box.emplace(std::array<int, 4>{S.v[v].x[0], int(std::floor(p[0] / g)), int(std::floor(p[1] / g)), int(std::floor(p[2] / g))}, v).first->second; }
        if (t[0] == t[1] || t[1] == t[2] || t[0] == t[2]) continue; std::array<uint32_t, 3> id{t[0], t[1], t[2]}; std::sort(id.begin(), id.end()); if (!seen.insert(id).second) continue; for (uint32_t v : t) S.i.push_back(v); }
    w.r[3].count = uint32_t(S.i.size()) - w.r[3].first; static bool told = false; if (!told && getenv("MORE")) { told = true; fprintf(stderr, "somebody all in one: %u %u %u triangles\n", w.r[1].count / 3, w.r[2].count / 3, w.r[3].count / 3); }
}
void Renderer::loadPeople() {
    load::away(personLoad); if (!S.ok) return; auto& f = folk; f.p = build("person.vert", "person.frag"); f.sh = build("person.vert", "person.frag", "#define SHADOW\n"); std::vector<std::string> a, n; for (auto& p : S.part) if (!p.build) { char b[96]; snprintf(b, sizeof b, "assets/person/%02d_%s_", p.layer, p.name.c_str()); if (p.layer >= int(a.size())) { a.push_back(assetPath(std::string(b) + "c.jpg")); n.push_back(assetPath(std::string(b) + "n.jpg")); } }
    if (S.cast.size() > 1) {      // the others: their own pictures behind the player's, or his
        std::vector<int> to; for (auto& q : S.pics) if (q[0] == '=') { int l = 0; for (auto& p : S.part) if (!p.build && p.name == q.substr(1)) l = p.layer; to.push_back(l); } else { to.push_back(int(a.size())); a.push_back(assetPath("assets/person/" + q + "_c.jpg")); n.push_back(assetPath("assets/person/" + q + "_n.jpg")); }
        for (auto& p : S.part) if (p.build) { p.layer = to[size_t(p.layer)]; for (int r = 0; r < p.ranges; r++) for (uint32_t k = 0; k < p.r[r].count; k++) S.v[S.i[p.r[r].first + k]].x[0] = uint8_t(p.layer); }
        const size_t parts = S.part.size(); const auto add = [&](int b, int o, int hair, int cap, int low) {      // farther off than some steps everything somebody has on is two meshes, above and below the hips; bags, caps, hoods and coat tails stay by themselves
            PersonDraw d; d.outfit = uint8_t(std::max(o, 0)); d.capOn = uint8_t(cap); d.hair = uint8_t(hair); d.low = uint8_t(std::max(low - 1, 0)); Piece w; w.name = "whole"; w.layer = w.kind = 0; w.build = b; w.season = o; w.whole = low ? 3 : 1 + cap; w.low = low ? 1 << (low - 1) : 0; w.hair = hair; w.ranges = 4; w.r[0] = {0, 0, 0}; for (int r = 1; r < 3; r++) { w.r[r].first = uint32_t(S.i.size()); w.r[r].base = 0; for (size_t k = 0; k < parts; k++) { const Piece& p = S.part[k]; if (p.build != b || p.whole || p.loose() || !p.low != !low || !wears(p, d)) continue; const auto q = p.r[std::min(r, p.ranges - 1)]; for (uint32_t e = 0; e < q.count; e++) { const uint32_t v = S.i[q.first + e]; S.i.push_back(v); } } w.r[r].count = uint32_t(S.i.size()) - w.r[r].first; } coarse(w); S.part.push_back(w); };
        for (int b = 1; b < int(S.cast.size()); b++) for (int o = 0; o < 3; o++) for (int hair = 0; hair < 2; hair++) for (int cap = 0; cap < 2; cap++) add(b, o, hair, cap, 0);
        for (int b = 1; b < int(S.cast.size()); b++) for (int low = 0; low < 5; low++) add(b, -1, 0, 0, low + 1);
    }
    loadArray(f.alb, a, std::min(1024, texSize), bc, 0); loadArray(f.nrm, n, std::min(1024, texSize), bc, 1);
    glGenVertexArrays(1, &f.vao); glBindVertexArray(f.vao); GLuint b[3]; glGenBuffers(3, b); f.row = b[2]; glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(S.v.size() * sizeof(Corner)), S.v.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(S.i.size() * 4), S.i.data(), GL_STATIC_DRAW);
    auto at = [](GLuint k, int n, GLenum t, bool nm, size_t o) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, n, t, nm, sizeof(Corner), (void*)o); }; at(0, 3, GL_FLOAT, 0, 0); at(1, 4, GL_INT_2_10_10_10_REV, 1, 12); at(2, 2, GL_UNSIGNED_SHORT, 1, 16); at(3, 4, GL_UNSIGNED_BYTE, 0, 20); at(4, 4, GL_UNSIGNED_BYTE, 1, 24); at(5, 4, GL_UNSIGNED_BYTE, 0, 28);
    glBindBuffer(GL_ARRAY_BUFFER, f.row); glEnableVertexAttribArray(6); glVertexAttribPointer(6, 1, GL_FLOAT, 0, 4, (void*)0); glVertexAttribDivisor(6, 1); glBindVertexArray(0);
    glGenTextures(1, &f.bones); glBindTexture(GL_TEXTURE_2D, f.bones); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32F, TW, ROWS, 0, GL_RGBA, GL_FLOAT, nullptr); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
    std::vector<Corner>().swap(S.v); std::vector<uint32_t>().swap(S.i); f.on = true;
}
void Renderer::sendPeople(const Camera& cam) {      // matrices of everybody, before the shadows
    auto& f = folk; f.n = 0; if (!f.on || people.empty()) return; f.n = std::min(int(people.size()), ROWS); static std::vector<float> t; t.resize(size_t(f.n) * TW * 4);
    for (int k = 0; k < f.n; k++) { const PersonDraw& d = people[size_t(k)]; float* o = &t[size_t(k) * TW * 4]; for (int s = 0; s < 2; s++) { const Bones& b = s ? d.before : d.now; const float a = s ? d.yaw0 : d.yaw, c = std::cos(a) * d.height, e = std::sin(a) * d.height; const vec3 off = s ? d.at0 - d.at : vec3{0, 0, 0};
            for (int j = 0; j < PB_BONES; j++, o += 12) { const float* m = b.m[j]; const float wide = d.beside && (j == 40 || j > 41) ? 1 : d.wide; for (int i = 0; i < 4; i++) { o[i] = (c * m[i] - e * m[4 + i]) * wide; o[4 + i] = (e * m[i] + c * m[4 + i]) * wide; o[8 + i] = d.height * m[8 + i]; } o[3] += off.x; o[7] += off.y; o[11] += off.z; } }
        const vec3 c[9] = {d.skin, d.hairC, d.top, d.legs, d.shoes, d.bagC, d.cap, {1, 1, 1}, d.skirt}; float r[8] = {d.at.x, d.at.y, d.at.z, d.height, d.noHead ? 1.43f : 9.f, 0, 0, 0}; memcpy(o, r, 32); o += 8; for (auto& q : c) { *o++ = q.x; *o++ = q.y; *o++ = q.z; *o++ = -1; } }
    glBindTexture(GL_TEXTURE_2D, f.bones); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, TW, f.n, GL_RGBA, GL_FLOAT, t.data()); (void)cam;
}
PeopleCost gPeopleCost;
void Renderer::drawPeople(Prog& p, const std::function<int(const PersonDraw&)>& range, bool head) {      // range: which of the three meshes, -1 not at all
    auto& f = folk; if (!f.n) return; static std::vector<float> rows; struct Job { const Piece* p; int r; uint32_t first, n; }; static std::vector<Job> jobs; rows.clear(); jobs.clear(); int lod[ROWS]; bool any = false; for (int k = 0; k < f.n; k++) { lod[k] = range(people[size_t(k)]); any |= lod[k] >= 0; } if (!any) return;
    static std::vector<std::vector<int>> of; of.resize(S.cast.size()); for (auto& o : of) o.clear(); for (int k = 0; k < f.n; k++) if (lod[k] >= 0) of[size_t(std::min<int>(people[size_t(k)].build, int(S.cast.size()) - 1))].push_back(k);
    for (auto& q : S.part) if (!of[size_t(q.build)].empty()) for (int r = 0; r < q.ranges; r++) { Job j{&q, r, uint32_t(rows.size()), 0}; for (int k : of[size_t(q.build)]) if (std::min(lod[k], q.ranges - 1) == r && (!q.build || q.loose() || (q.whole ? r > 0 && (q.whole == 3 || (q.hair == people[size_t(k)].hair && q.whole == 1 + (people[size_t(k)].capOn > 0))) : lod[k] == 0)) && wears(q, people[size_t(k)]) && (head || !people[size_t(k)].noHead || !q.head)) { rows.push_back(float(k)); j.n++; } if (j.n) jobs.push_back(j); }
    glBindVertexArray(f.vao); glBindBuffer(GL_ARRAY_BUFFER, f.row); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(rows.size() * 4), rows.data(), GL_STREAM_DRAW); bind(0, GL_TEXTURE_2D_ARRAY, f.alb, p, "uAlb"); bind(1, GL_TEXTURE_2D_ARRAY, f.nrm, p, "uNrm"); bind(2, GL_TEXTURE_2D, f.bones, p, "uBones"); glDisable(GL_CULL_FACE);
    GLuint q = 0; auto& C = gPeopleCost; if (C.on) { glGenQueries(1, &q); glFinish(); glBeginQuery(GL_TIME_ELAPSED, q); }
    for (auto& j : jobs) { if (C.on) { C.draws++; C.tris += int(j.p->r[j.r].count / 3 * j.n); } glVertexAttribPointer(6, 1, GL_FLOAT, 0, 4, (void*)(size_t(j.first) * 4)); const auto& r = j.p->r[j.r]; glDrawElementsInstanced(GL_TRIANGLES, GLsizei(r.count), GL_UNSIGNED_INT, (void*)(size_t(r.first) * 4), GLsizei(j.n)); gMeter.draws++; gMeter.tris += int(r.count / 3 * j.n); stats[1]++; stats[2] += int(r.count / 3 * j.n); }
    if (C.on) { glEndQuery(GL_TIME_ELAPSED); GLuint64 ns = 0; glGetQueryObjectui64v(q, GL_QUERY_RESULT, &ns); (head ? C.shade : C.see) += double(ns) * 1e-6; }
    glEnable(GL_CULL_FACE); glBindVertexArray(0);
}
void Renderer::seePeople(const Camera& cam, const vec4 pl[6]) {
    if (!folk.n) return; glUseProgram(folk.p.id); const float k = std::tan(cam.fov * PI / 360) / .52f; drawPeople(folk.p, [&](const PersonDraw& d) { const vec3 c = d.at + vec3{0, 0, .95f}; for (int q = 0; q < 6; q++) if (pl[q].x * c.x + pl[q].y * c.y + pl[q].z * c.z + pl[q].w < -1.3f * length(vec3{pl[q].x, pl[q].y, pl[q].z})) return -1; const float z = length(c - cam.p) * k; return z < 6 ? 0 : z < 17 ? 1 : z < 40 ? 2 : 3; }, false);
}
void Renderer::castPeople(const mat4& m, int map) {      // into the part of a shadow map that is being drawn; the farthest of the four maps has nothing of them
    if (!folk.n || map > 2) return; glUseProgram(folk.sh.id); glUniformMatrix4fv(folk.sh.u("uLVP"), 1, 0, m.m); const float r = 2.f * std::sqrt(m.m[0] * m.m[0] + m.m[4] * m.m[4] + m.m[8] * m.m[8]) + 1;
    drawPeople(folk.sh, [&](const PersonDraw& d) { const vec4 q = m * vec4{d.at.x, d.at.y, d.at.z + .9f, 1}; return std::fabs(q.x) < r && std::fabs(q.y) < r ? map ? 3 : 2 : -1; }, true);
}
