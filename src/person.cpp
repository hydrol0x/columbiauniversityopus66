// Skeleton, clips and their blending; drawing of all people. The files are made by tools/person (README, "People").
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
struct Part { std::string name; int layer, kind; struct R { uint32_t first, count, base; } r[3]; int ranges; };
struct Corner { float p[3]; uint32_t n; uint16_t uv[2]; uint8_t b[4], w[4], x[4]; };
static struct { bool ok = false; vec3 rest[PB_BONES]; int parent[PB_BONES]; std::vector<Clip> clip; std::vector<int> gait; std::vector<Part> part; std::vector<Corner> v; std::vector<uint32_t> i; } S;
static const char* kBone[PB_BONES] = {
#include "person_bones.inc"
};
int personBone(const char* n) { for (int k = 0; k < PB_BONES; k++) if (!strcmp(kBone[k], n)) return k; return -1; }
int personClip(const char* n) { for (size_t k = 0; k < S.clip.size(); k++) if (S.clip[k].name == n) return int(k); return -1; }
float personClipTime(int c) { return c >= 0 && c < int(S.clip.size()) ? S.clip[size_t(c)].sec : 1; }
template <class T> static T take(const uint8_t*& p) { T t; memcpy(&t, p, sizeof t); p += sizeof t; return t; }
void personLoad() {
    static bool once = false; if (once) return; once = true; std::vector<uint8_t> a, b;
    if (!readFile(assetPath("assets/person/body.bin"), a) || !readFile(assetPath("assets/person/clips.bin"), b) || a.size() < 8 || b.size() < 8 || memcmp(&a[0], "BODY", 4) || memcmp(&b[0], "CLIP", 4)) { fprintf(stderr, "no people: assets/person\n"); return; }
    const uint8_t* p = &a[4]; int parts = take<uint16_t>(p), n = take<uint16_t>(p); if (n != PB_BONES) return; for (int k = 0; k < n; k++) { S.rest[k] = take<vec3>(p); S.parent[k] = take<int16_t>(p); }
    for (int k = 0; k < parts; k++) { Part q; int l = take<uint8_t>(p); q.name.assign((const char*)p, size_t(l)); p += l; q.layer = take<uint8_t>(p); q.kind = take<uint8_t>(p); q.ranges = take<uint8_t>(p); uint32_t nv[3], ni[3]; for (int r = 0; r < q.ranges; r++) { nv[r] = take<uint32_t>(p); ni[r] = take<uint32_t>(p); }
        for (int r = 0; r < q.ranges; r++) { const uint32_t base = uint32_t(S.v.size()); q.r[r] = {uint32_t(S.i.size()), ni[r], base}; S.v.resize(base + nv[r]); memcpy(&S.v[base], p, nv[r] * sizeof(Corner)); p += nv[r] * sizeof(Corner); for (uint32_t j = 0; j < ni[r]; j++) S.i.push_back(base + take<uint32_t>(p)); }
        S.part.push_back(q); }
    p = &b[4]; int clips = take<uint16_t>(p); n = take<uint16_t>(p); if (n != PB_BONES) return;
    for (int k = 0; k < clips; k++) { Clip c; int l = take<uint8_t>(p); c.name.assign((const char*)p, size_t(l)); p += l; c.loop = take<uint8_t>(p); c.n = take<uint16_t>(p); c.sec = take<float>(p); c.v = take<float>(p); c.L = take<float>(p); c.duty = take<float>(p); c.hip.resize(size_t(c.n)); memcpy(&c.hip[0], p, size_t(c.n) * 12); p += c.n * 12; c.q.resize(size_t(c.n) * PB_BONES * 4); memcpy(&c.q[0], p, c.q.size() * 2); p += c.q.size() * 2; S.clip.push_back(std::move(c)); }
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
static void stand(const Pose& o, Stand& s) { for (int k = 0; k < PB_BONES; k++) { const int p = S.parent[k]; if (p < 0) { s.q[k] = o.q[k]; s.p[k] = S.rest[k] + o.hip; } else { s.q[k] = s.q[p] * o.q[k]; s.p[k] = s.p[p] + rot(s.q[p], S.rest[k] - S.rest[p]); } } }
static void matrices(const Stand& s, Bones& o) { for (int k = 0; k < PB_BONES; k++) { const vec3 X = rot(s.q[k], {1, 0, 0}), Y = rot(s.q[k], {0, 1, 0}), Z = rot(s.q[k], {0, 0, 1}), t = s.p[k] - rot(s.q[k], S.rest[k]); float m[12] = {X.x, Y.x, Z.x, t.x, X.y, Y.y, Z.y, t.y, X.z, Y.z, Z.z, t.z}; memcpy(o.m[k], m, sizeof m); } }
static int gaitOf(float v, float& f) { size_t k = 0; while (k + 2 < S.gait.size() && v > S.clip[size_t(S.gait[k + 1])].v) k++; const float a = S.clip[size_t(S.gait[k])].v, b = S.clip[size_t(S.gait[k + 1])].v; f = clampf((v - a) / (b - a), 0, 1); return int(k); }
float personStride(float v) { if (!S.ok) return 1.4f; float f; int k = gaitOf(v, f); const float b = S.clip[size_t(S.gait[size_t(k) + 1])].L; return k ? mixf(S.clip[size_t(S.gait[size_t(k)])].L, b, f) : b * std::max(f, .3f); }
static void gaitPose(const PersonIn& in, Pose& o) { zero(o); if (in.clip >= 0 && in.clip < int(S.clip.size())) { sample(S.clip[size_t(in.clip)], in.phase, o, 1); } else { float f; const int k = gaitOf(in.speed, f); const float ph = in.back ? 1 - in.phase : in.phase; auto part = [&](int g, float w) { if (w > .001f) { const Clip& c = S.clip[size_t(S.gait[size_t(g)])]; sample(c, g ? ph : in.time / c.sec, o, w); } }; part(k, 1 - f); part(k + 1, f); } for (auto& q : o.q) q = norm(q); }
static void look(Pose& o, float yaw, float pitch) {      // chest, neck and head share it; the turn is given in the space of each bone's parent, which stands nearly upright
    static const float share[3] = {.18f, .34f, .48f}; for (int k = 0; k < 3; k++) { quat& q = o.q[PB_SPINE3 + k]; q = yawq(yaw * share[k]) * about({0, 1, 0}, -pitch * share[k]) * q; }
}
void personPose(const PersonIn& in, Bones& out) { if (!S.ok) return; Pose p; Stand s; gaitPose(in, p); if (in.lookYaw != 0 || in.lookPitch != 0) look(p, in.lookYaw, in.lookPitch); stand(p, s); matrices(s, out); }
// ---- the player's body -----------------------------------------------------------
static float wrap(float a) { return std::remainder(a, 2 * PI); }
void Figure::step(const Walker& w, float dt) {
    if (!S.ok || w.flying) { hidden = true; any = false; return; } hidden = false; if (dt <= 0) dt = 1e-4f; time += dt; const float v = length(vec2{w.vel.x, w.vel.y}); speed = any ? speed + (v - speed) * (1 - std::exp(-dt * 10)) : v; if (!any) yaw = w.heading; yaw = w.heading;
    PersonIn in; in.speed = speed; in.phase = w.phase; in.time = time; in.lookYaw = clampf(wrap(w.view - yaw), -1.2f, 1.2f); in.lookPitch = clampf(w.pitch, -.9f, .7f); const vec3 was = d.at; const Bones b = d.now; const float y0 = d.yaw; personPose(in, d.now); d.at = w.feet; d.yaw = yaw;
    if (w.first) { const vec3 f{std::cos(w.view), std::sin(w.view), 0}; d.at = d.at - f * (.10f + .10f * smoothstep(0, 1.2f, -w.pitch)); }
    d.at0 = any ? was : d.at; d.before = any ? b : d.now; d.yaw0 = any ? y0 : d.yaw; if (length(d.at - d.at0) > 2) { d.at0 = d.at; d.before = d.now; d.yaw0 = d.yaw; } d.noHead = w.first || w.camera < .5f; d.outfit = uint8_t(outfit >= 0 ? outfit : day < 75 || day > 320 ? PP_WINTER : day > 135 && day < 265 ? PP_SUMMER : PP_AUTUMN); any = true;
}
// ---- tests -----------------------------------------------------------------------
// In a list of --shots:  person off  |  person x y yaw gait|speed phase [summer|autumn|winter] [moving]      yaw in degrees; gait: the name of a clip; stands there for the pictures that follow
bool personLine(const std::string& l, std::vector<PersonDraw>& people, World& w) {
    if (l.rfind("person ", 0)) return false; if (l == "person off") { people.clear(); return true; } char g[40], wear[40] = "summer"; float x, y, yaw, ph; if (sscanf(l.c_str(), "person %f %f %f %39s %f %39s", &x, &y, &yaw, g, &ph, wear) < 5) { fprintf(stderr, "person x y yaw gait phase [summer|autumn|winter]\n"); return true; }
    PersonIn in; in.clip = personClip(g); in.speed = in.clip < 0 ? float(atof(g)) : 0; in.phase = ph; in.time = ph; PersonDraw d; d.at = d.at0 = {x, y, w.groundZ(x, y)}; d.yaw = d.yaw0 = yaw * PI / 180; d.outfit = !strcmp(wear, "winter") ? PP_WINTER : !strcmp(wear, "autumn") ? PP_AUTUMN : PP_SUMMER; personPose(in, d.now); d.before = d.now; people.push_back(d); return true;
}
// ---- drawing ---------------------------------------------------------------------
void loadArray(GLuint& tex, const std::vector<std::string>& files, int size, bool bc, int kind);
static const int TW = PB_BONES * 6 + 10, ROWS = 128;    // of the texture of bones: this frame's matrices, last frame's, then place and colours
static bool wears(const Part& p, const PersonDraw& d) {      // names of parts: head hands hair0.. eyes | top_summer legs shoes bag cap ...; without a season it goes with every outfit
    static const char* kSeason[3] = {"_summer", "_autumn", "_winter"}; bool any = false, mine = false; for (int k = 0; k < 3; k++) if (p.name.find(kSeason[k]) != std::string::npos) { any = true; mine |= k == d.outfit; } if (any && !mine) return false; if (p.name.rfind("bag", 0) == 0) return d.bag; return true;
}
static bool ofHead(const Part& p) { return p.name.rfind("head", 0) == 0 || p.name.rfind("hair", 0) == 0 || p.name.rfind("eyes", 0) == 0 || p.name.rfind("brows", 0) == 0 || p.name.rfind("cap", 0) == 0; }
void Renderer::loadPeople() {
    personLoad(); if (!S.ok) return; auto& f = folk; f.p = build("person.vert", "person.frag"); f.sh = build("person.vert", "person.frag", "#define SHADOW\n"); std::vector<std::string> a, n; for (auto& p : S.part) { char b[96]; snprintf(b, sizeof b, "assets/person/%02d_%s_", p.layer, p.name.c_str()); if (p.layer >= int(a.size())) { a.push_back(assetPath(std::string(b) + "c.jpg")); n.push_back(assetPath(std::string(b) + "n.jpg")); } }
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
            for (int j = 0; j < PB_BONES; j++, o += 12) { const float* m = b.m[j]; for (int i = 0; i < 4; i++) { o[i] = c * m[i] - e * m[4 + i]; o[4 + i] = e * m[i] + c * m[4 + i]; o[8 + i] = d.height * m[8 + i]; } o[3] += off.x; o[7] += off.y; o[11] += off.z; } }
        const vec3 c[8] = {d.skin, d.hairC, d.top, d.legs, d.shoes, d.bagC, d.cap, {1, 1, 1}}; float r[8] = {d.at.x, d.at.y, d.at.z, d.height, 0, 0, 0, 0}; memcpy(o, r, 32); o += 8; for (auto& q : c) { *o++ = q.x; *o++ = q.y; *o++ = q.z; *o++ = -1; } }
    glBindTexture(GL_TEXTURE_2D, f.bones); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, TW, f.n, GL_RGBA, GL_FLOAT, t.data()); (void)cam;
}
void Renderer::drawPeople(Prog& p, const std::function<int(const PersonDraw&)>& range, bool head) {      // range: which of the three meshes, -1 not at all
    auto& f = folk; if (!f.n) return; static std::vector<float> rows; struct Job { const Part* p; int r; uint32_t first, n; }; static std::vector<Job> jobs; rows.clear(); jobs.clear(); int lod[ROWS]; bool any = false; for (int k = 0; k < f.n; k++) { lod[k] = range(people[size_t(k)]); any |= lod[k] >= 0; } if (!any) return;
    for (auto& q : S.part) for (int r = 0; r < q.ranges; r++) { Job j{&q, r, uint32_t(rows.size()), 0}; for (int k = 0; k < f.n; k++) if (lod[k] >= 0 && std::min(lod[k], q.ranges - 1) == r && wears(q, people[size_t(k)]) && (head || !people[size_t(k)].noHead || !ofHead(q))) { rows.push_back(float(k)); j.n++; } if (j.n) jobs.push_back(j); }
    glBindVertexArray(f.vao); glBindBuffer(GL_ARRAY_BUFFER, f.row); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(rows.size() * 4), rows.data(), GL_STREAM_DRAW); bind(0, GL_TEXTURE_2D_ARRAY, f.alb, p, "uAlb"); bind(1, GL_TEXTURE_2D_ARRAY, f.nrm, p, "uNrm"); bind(2, GL_TEXTURE_2D, f.bones, p, "uBones"); glDisable(GL_CULL_FACE);
    for (auto& j : jobs) { glVertexAttribPointer(6, 1, GL_FLOAT, 0, 4, (void*)(size_t(j.first) * 4)); const auto& r = j.p->r[j.r]; glDrawElementsInstanced(GL_TRIANGLES, GLsizei(r.count), GL_UNSIGNED_INT, (void*)(size_t(r.first) * 4), GLsizei(j.n)); gMeter.draws++; gMeter.tris += int(r.count / 3 * j.n); stats[1]++; stats[2] += int(r.count / 3 * j.n); }
    glEnable(GL_CULL_FACE); glBindVertexArray(0);
}
void Renderer::seePeople(const Camera& cam, const vec4 pl[6]) {
    if (!folk.n) return; glUseProgram(folk.p.id); const float k = std::tan(cam.fov * PI / 360) / .52f; drawPeople(folk.p, [&](const PersonDraw& d) { const vec3 c = d.at + vec3{0, 0, .95f}; for (int q = 0; q < 6; q++) if (pl[q].x * c.x + pl[q].y * c.y + pl[q].z * c.z + pl[q].w < -1.3f * length(vec3{pl[q].x, pl[q].y, pl[q].z})) return -1; const float z = length(c - cam.p) * k; return z < 7 ? 0 : z < 28 ? 1 : 2; }, false);
}
void Renderer::castPeople(const mat4& m, int map) {      // into the part of a shadow map that is being drawn; the farthest of the four maps has nothing of them
    if (!folk.n || map > 2) return; glUseProgram(folk.sh.id); glUniformMatrix4fv(folk.sh.u("uLVP"), 1, 0, m.m); const float r = 2.f * std::sqrt(m.m[0] * m.m[0] + m.m[4] * m.m[4] + m.m[8] * m.m[8]) + 1;
    drawPeople(folk.sh, [&](const PersonDraw& d) { const vec4 q = m * vec4{d.at.x, d.at.y, d.at.z + .9f, 1}; return std::fabs(q.x) < r && std::fabs(q.y) < r ? map ? 2 : 1 : -1; }, true);
}
