// Shapes of the dogs, their joints, and how they are drawn: the skin many times over, a little further out each time, and only where a hair goes through. assets/dogs/dogs.bin is made by tools/dogs (README, "Dogs").
#include "dogs.h"
#include "birds.h"
#include "render.h"
#include "gl.h"
#include "meter.h"
#include "stb_image.h"
std::vector<DogDraw> gDogDraws;
struct DogArt { using Prog = Renderer::Prog; static Prog build(Renderer& R, const char* v, const char* f, const char* d = "") { return R.build(v, f, d); } static void bind(Renderer& R, int unit, GLenum t, GLuint id, Prog& p, const char* n) { R.bind(unit, t, id, p, n); } };
unsigned artProgram(Renderer& R, const char* v, const char* f, const char* d) { return DogArt::build(R, v, f, d).id; }      // for others who draw a few things of their own (gear.cpp)
namespace {
struct Corner { int16_t p[3]; uint16_t fur; int8_t n[3]; uint8_t kind; int8_t fl[3]; uint8_t pad; uint8_t mix[4], b[4], w[4]; }; static_assert(sizeof(Corner) == 28);
struct Range { uint32_t first = 0, count = 0; };
struct Dogs { bool tried = false, ok = false; DogForm form[DOG_BREEDS]; Range lod[DOG_BREEDS][4]; std::vector<Corner> v; std::vector<uint32_t> i; } S;
constexpr int TW = 200, ROWS = 48;
bool load() {
    if (S.tried) return S.ok; Reader r; std::vector<uint8_t> z; uint32_t head[2] = {0, 0}; const bool in = readFile(assetPath("assets/dogs/dogs.bin"), z);
#ifdef __EMSCRIPTEN__
    if (!in) return false;      // it comes some seconds after the start: asked for again with the next picture
#endif
    S.tried = true; if (in && z.size() > 8) memcpy(head, z.data(), 8); r.d.resize(head[0] == 0x5a474f44 ? head[1] : 0); if (r.d.empty() || stbi_zlib_decode_buffer((char*)r.d.data(), int(r.d.size()), (const char*)z.data() + 8, int(z.size()) - 8) != int(r.d.size())) { fprintf(stderr, "no dogs\n"); return false; }
    const int n = r.get<int32_t>(), nb = r.get<int32_t>(); if (n != DOG_BREEDS || nb != DOG_BONES) { fprintf(stderr, "dogs.bin is of another kind\n"); return false; } auto v3 = [&] { vec3 q; q.x = r.get<float>(); q.y = r.get<float>(); q.z = r.get<float>(); return q; };
    for (int k = 0; k < n; k++) { const uint8_t l = r.get<uint8_t>(); r.p += l; DogForm& f = S.form[k]; for (auto& q : f.joint) q = v3(); f.tailEnd = v3(); f.eye = v3(); f.nose = v3(); f.mouth = v3(); f.corner = v3(); f.hollar = v3(); f.along = v3(); f.round = r.get<float>(); f.eyeR = r.get<float>(); f.size = r.get<float>(); f.withers = r.get<float>(); for (auto& q : S.lod[k]) { q.first = r.get<uint32_t>(); q.count = r.get<uint32_t>(); } }
    const uint32_t nv = r.get<uint32_t>(), ni = r.get<uint32_t>(); if (r.p + nv * sizeof(Corner) + size_t(ni) * 4 > r.d.size()) return false; S.v.resize(nv); S.i.resize(ni); memcpy(S.v.data(), &r.d[r.p], nv * sizeof(Corner)); r.p += nv * sizeof(Corner); memcpy(S.i.data(), &r.d[r.p], size_t(ni) * 4); return S.ok = true;
}
// ---- matrices: three rows of four, as in birdbody.cpp
struct M { float m[12] = {1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0}; };
M operator*(const M& a, const M& b) { M r; for (int i = 0; i < 3; i++) for (int j = 0; j < 4; j++) r.m[i * 4 + j] = a.m[i * 4] * b.m[j] + a.m[i * 4 + 1] * b.m[4 + j] + a.m[i * 4 + 2] * b.m[8 + j] + (j == 3 ? a.m[i * 4 + 3] : 0); return r; }
vec3 turn(const M& a, vec3 p) { return {a.m[0] * p.x + a.m[1] * p.y + a.m[2] * p.z, a.m[4] * p.x + a.m[5] * p.y + a.m[6] * p.z, a.m[8] * p.x + a.m[9] * p.y + a.m[10] * p.z}; }
vec3 operator*(const M& a, vec3 p) { return turn(a, p) + vec3{a.m[3], a.m[7], a.m[11]}; }
M rot(int axis, float a) { const float c = std::cos(a), s = std::sin(a); M r; const int i = (axis + 1) % 3, j = (axis + 2) % 3; r.m[i * 4 + i] = c; r.m[i * 4 + j] = -s; r.m[j * 4 + i] = s; r.m[j * 4 + j] = c; return r; }      // about y: ahead goes down
M at(const M& R, vec3 from, vec3 to) { M r = R; const vec3 q = turn(R, from); r.m[3] = to.x - q.x; r.m[7] = to.y - q.y; r.m[11] = to.z - q.z; return r; }      // turned, and `from` lands on `to`
M frame(vec3 d, vec3 side) { d = normalize(d); vec3 u = normalize(cross(d, side)); side = cross(u, d); M r; const vec3 c[3] = {d, side, u}; for (int k = 0; k < 3; k++) { r.m[k] = c[k].x; r.m[4 + k] = c[k].y; r.m[8 + k] = c[k].z; } return r; }
M back(const M& a) { M r; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) r.m[i * 4 + j] = a.m[j * 4 + i]; r.m[3] = r.m[7] = r.m[11] = 0; return r; }
M along(vec3 a0, vec3 b0, vec3 a1, vec3 b1, vec3 s0, vec3 s1) { return at(frame(b1 - a1, s1) * back(frame(b0 - a0, s0)), a0, a1); }      // a piece between two joints
vec3 knee(vec3 a, vec3 c, float l1, float l2, vec3 pole, vec3& end) { vec3 d = c - a; float L = length(d); const float far = (l1 + l2) * .998f; if (L > far) { d = d * (far / L); L = far; end = a + d; } else end = c; const float least = std::fabs(l1 - l2) * 1.05f + 1e-5f; if (L < least) { d = L > 1e-6f ? d * (least / L) : pole * least; L = least; end = a + d; } const float x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = std::sqrt(std::max(0.f, l1 * l1 - x * x)); const vec3 u = d * (1 / L); vec3 p = pole - u * dot(pole, u); return a + u * x + normalize(p) * h; }
}
const DogForm& dogForm(int breed) { load(); return S.form[breed]; }
bool dogsThere() { return load(); }
vec3 DogForm::toes(int foot) const { const vec3 q = joint[foot < 2 ? DB_FORE + foot * 5 + 4 : DB_HIND + (foot - 2) * 4 + 3]; return {q.x + .036f * size, q.y, 0}; }
float dogPose(int breed, const DogPose& p, DogBones& out) {
    if (!load()) return 0; const DogForm& F = S.form[breed]; const vec3* J = F.joint; const vec3 Y{0, 1, 0}; float shortBy = 0; auto put = [&](int k, const M& m) { memcpy(out.m[k], m.m, 48); }; auto turnAt = [&](int k, const M& r) { return at(r, J[k], J[k]); };
    const M che = at(rot(2, p.yaw) * rot(1, -p.pitch) * rot(0, p.roll), J[DB_CHE], J[DB_CHE] + vec3{p.ahead, p.aside, -p.down}), loin = che * turnAt(DB_CHE, rot(2, -p.bend * .5f) * rot(1, -p.loin) * rot(0, p.hipRoll * .5f)), pel = loin * turnAt(DB_LOIN, rot(2, -p.bend * .5f) * rot(1, -p.pelvis) * rot(0, p.hipRoll * .5f)); put(DB_CHE, che); put(DB_LOIN, loin); put(DB_PEL, pel);
    const M n1 = che * turnAt(DB_NECK1, rot(2, p.neckYaw * .4f) * rot(1, -p.neck * .5f)), n2 = n1 * turnAt(DB_NECK2, rot(2, p.neckYaw * .6f) * rot(1, -p.neck * .5f)), h = n2 * turnAt(DB_HEAD, rot(2, p.headYaw) * rot(1, -p.head) * rot(0, p.headRoll)); put(DB_NECK1, n1); put(DB_NECK2, n2); put(DB_HEAD, h); put(DB_JAW, h * turnAt(DB_JAW, rot(1, p.jaw))); for (int s = 0; s < 2; s++) put(DB_EAR + s, h * turnAt(DB_EAR + s, rot(1, -p.ear) * rot(0, (s ? -1 : 1) * p.ear * .4f)));
    M t = pel; for (int k = 0; k < 5; k++) { t = t * turnAt(DB_TAIL + k, rot(2, -p.tailYaw[k]) * rot(1, p.tail[k])); const vec3 j = t * J[DB_TAIL + k], e = t * (k < 4 ? J[DB_TAIL + k + 1] : F.tailEnd); if (e.z < p.floor) { const vec3 d = e - j; const float l = length(d), up = std::asin(clampf((p.floor - j.z) / l, -1, .9f)) - std::asin(clampf(d.z / l, -1, 1)), yw = std::atan2(d.y, d.x) /* it does not go into the ground */; t = at(rot(2, yw) * rot(1, -up) * rot(2, -yw) * t, J[DB_TAIL + k], j); } put(DB_TAIL + k, t); }
    for (int k = 0; k < 4; k++) {
        const bool fore = k < 2; const int b = fore ? DB_FORE + k * 5 : DB_HIND + (k - 2) * 4; const DogPose::Foot& f = p.foot[k]; const vec3 toe0 = F.toes(k), toe = toe0 + f.off; const M pr = rot(2, f.yaw) * rot(1, f.toe); const vec3 paw = toe + turn(pr, J[b + (fore ? 4 : 3)] - toe0); const M& body = fore ? che : pel; const vec3 side = turn(body, Y), sideF = turn(rot(2, f.yaw), Y);
        const int u = fore ? b + 1 : b; const float l1 = length(J[u + 1] - J[u]), l2 = length(J[u + 2] - J[u + 1]); M blade = body; vec3 top = body * J[u], shank = turn(rot(2, f.yaw) * rot(1, f.shank), J[u + 2] - J[u + 3]);
        if (fore) { const float r = clampf(f.off.x / (.2f * F.size), -1.4f, 1.4f); float a = .16f * r; for (int i = 0; i < 6; i++) { blade = body * turnAt(b, rot(1, -a)); top = blade * J[u]; const float gap = length(paw + shank - top) - (l1 + l2) * .985f; if (gap <= 0) break; a += (f.off.x > 0 ? 1 : -1) * std::min(.12f, gap / (.17f * F.size)); } put(b, blade); }
        vec3 end; const vec3 mid = knee(top, paw + shank, l1, l2, fore ? turn(body, vec3{-1, 0, -.15f}) : turn(rot(2, p.yaw), vec3{1, (k == 2 ? 1 : -1) * (.10f + .45f * smoothstep(.3f, .8f, p.pitch + p.loin + p.pelvis)), .1f}), end); const vec3 give = end - (paw + shank); shortBy = std::max(shortBy, length(give));
        put(u, along(J[u], J[u + 1], top, mid, Y, side)); put(u + 1, along(J[u + 1], J[u + 2], mid, end, Y, mix(side, sideF, .5f))); put(u + 2, along(J[u + 2], J[u + 3], end, paw + give, Y, sideF)); put(u + 3, at(pr, J[u + 3], paw + give)); }
    return shortBy;
}
// ---- drawing ---------------------------------------------------------------------
namespace { struct { DogArt::Prog p, sh, ro, rosh; GLuint vao = 0, bones = 0, hair = 0, rvao = 0, rbuf = 0; int n = 0; size_t rope = 0; bool on = false; } G; struct Strand { vec3 p, p0, n; float c[3]; }; }
void dogsLoad(Renderer& R) {
    if (G.on || getenv("NODOGS") || !load()) return; G.p = DogArt::build(R, "dog.vert", "dog.frag"); G.sh = DogArt::build(R, "dog.vert", "dog.frag", "#define SHADOW\n"); G.ro = DogArt::build(R, "dog.vert", "dog.frag", "#define ROPE\n"); G.rosh = DogArt::build(R, "dog.vert", "dog.frag", "#define ROPE\n#define SHADOW\n");
    glGenVertexArrays(1, &G.vao); glBindVertexArray(G.vao); GLuint b[2]; glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(S.v.size() * sizeof(Corner)), S.v.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(S.i.size() * 4), S.i.data(), GL_STATIC_DRAW);
    auto at = [](GLuint k, int n, GLenum t, bool nm, size_t o) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, n, t, nm, sizeof(Corner), (void*)o); }; at(0, 3, GL_SHORT, 0, 0); at(1, 1, GL_UNSIGNED_SHORT, 0, 6); at(2, 4, GL_BYTE, 0, 8); at(3, 4, GL_BYTE, 0, 12); at(4, 4, GL_UNSIGNED_BYTE, 1, 16); at(5, 4, GL_UNSIGNED_BYTE, 0, 20); at(6, 4, GL_UNSIGNED_BYTE, 1, 24);
    glGenVertexArrays(1, &G.rvao); glBindVertexArray(G.rvao); glGenBuffers(1, &G.rbuf); glBindBuffer(GL_ARRAY_BUFFER, G.rbuf); for (GLuint k = 0; k < 4; k++) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, 3, GL_FLOAT, 0, sizeof(Strand), (void*)(size_t(k) * 12)); } glBindVertexArray(0);
    glGenTextures(1, &G.bones); glBindTexture(GL_TEXTURE_2D, G.bones); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32F, TW, ROWS, 0, GL_RGBA, GL_FLOAT, nullptr); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
    // where hairs are: noise in space, four of them, which goes away by itself with the distance
    std::vector<uint8_t> t(64 * 64 * 64 * 4); Rng g(9); for (auto& q : t) { float s = 0; for (int k = 0; k < 6; k++) s += g.f(); q = uint8_t(clampf((s - 3) * 1.414f * 1.6f / 8 + .5f, 0, 1) * 255 + .5f); }
    glGenTextures(1, &G.hair); glBindTexture(GL_TEXTURE_3D, G.hair); glTexImage3D(GL_TEXTURE_3D, 0, GL_RGBA8, 64, 64, 64, 0, GL_RGBA, GL_UNSIGNED_BYTE, t.data()); glGenerateMipmap(GL_TEXTURE_3D); glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_3D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T, GL_TEXTURE_WRAP_R}) glTexParameteri(GL_TEXTURE_3D, p, GL_REPEAT);
    std::vector<Corner>().swap(S.v); std::vector<uint32_t>().swap(S.i); G.on = true;
}
void dogsSend(Renderer& R, const Camera& cam) { (void)R;      // before the shadows
    G.n = 0; G.rope = 0; if (!G.on && !gDogDraws.empty()) dogsLoad(R);      // browser: the file came after the other stuffs were made
    if (!G.on || gDogDraws.empty()) return; AnimalWatch watch; if (gDogDraws.size() > size_t(ROWS)) { std::nth_element(gDogDraws.begin(), gDogDraws.begin() + ROWS, gDogDraws.end(), [&](const DogDraw& a, const DogDraw& b) { return length(a.at - cam.p) < length(b.at - cam.p); }); gDogDraws.resize(ROWS); }
    G.n = int(gDogDraws.size()); static std::vector<float> t; t.resize(size_t(G.n) * TW * 4); static std::vector<Strand> s; s.clear();
    for (int k = 0; k < G.n; k++) { const DogDraw& d = gDogDraws[size_t(k)]; const DogForm& F = S.form[d.breed]; float* o = &t[size_t(k) * TW * 4];
        for (int q = 0; q < 2; q++) { const DogBones& b = q ? d.before : d.now; const float a = q ? d.yaw0 : d.yaw, c = std::cos(a) * d.size, e = std::sin(a) * d.size; const vec3 off = q ? d.at0 - d.at : vec3{}; for (int j = 0; j < DOG_BONES; j++, o += 12) { const float* m = b.m[j]; for (int i = 0; i < 4; i++) { o[i] = c * m[i] - e * m[4 + i]; o[4 + i] = e * m[i] + c * m[4 + i]; o[8 + i] = d.size * m[8 + i]; } o[3] += off.x; o[7] += off.y; o[11] += off.z; } }
        const bool curl = d.breed >= DOG_TERRIER; const float r[32] = {d.at.x, d.at.y, d.at.z, d.size, d.coat[0].x, d.coat[0].y, d.coat[0].z, d.gloss, d.coat[1].x, d.coat[1].y, d.coat[1].z, d.breed == DOG_DOODLE ? .55f : curl ? .25f : 0.f, d.coat[2].x, d.coat[2].y, d.coat[2].z, d.own, F.hollar.x, F.hollar.y, F.hollar.z, F.round, F.along.x, F.along.y, F.along.z, d.lead ? .0115f * std::sqrt(F.size) : 0, d.collar.x, d.collar.y, d.collar.z, F.size, F.nose.x, F.nose.y, F.nose.z, d.breed <= DOG_SHEPHERD ? 1.f : 0.f}; memcpy(o, r, sizeof r);
        if (d.lead && length(d.at - cam.p) < 45) {      // a flat strap, three sides of it are enough
            const float w = d.leadW * .5f, th = .0022f; vec3 q[2][DOG_LEAD + 1][3], nn[DOG_LEAD + 1][3]; for (int i = 0; i <= DOG_LEAD; i++) for (int u = 0; u < 2; u++) { const vec3* P = u ? d.rope0 : d.rope; const vec3 a = normalize(P[std::min(i + 1, DOG_LEAD)] - P[std::max(i - 1, 0)]); vec3 x = cross(a, vec3{0, 0, 1}); x = length(x) > .05f ? normalize(x) : vec3{std::sin(d.yaw), -std::cos(d.yaw), 0}; const float tw = .9f * std::sin(i * .45f + d.own * 6); const vec3 y = cross(x, a), wd = x * std::cos(tw) + y * std::sin(tw), hd = y * std::cos(tw) - x * std::sin(tw); q[u][i][0] = P[i] + wd * w; q[u][i][1] = P[i] - wd * w; q[u][i][2] = P[i] + hd * th * 2; if (!u) { nn[i][0] = hd; nn[i][1] = hd; nn[i][2] = hd; } }
            for (int i = 0; i < DOG_LEAD; i++) for (int e = 0; e < 3; e++) { const int f = (e + 1) % 3; const vec3 n = normalize(cross(q[0][i + 1][e] - q[0][i][e], q[0][i][f] - q[0][i][e])); auto add = [&](int a, int b) { s.push_back({q[0][a][b], q[1][a][b], n, {d.leadC.x, d.leadC.y, d.leadC.z}}); }; add(i, e); add(i + 1, e); add(i, f); add(i, f); add(i + 1, e); add(i + 1, f); } (void)nn; } }
    glBindTexture(GL_TEXTURE_2D, G.bones); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, TW, G.n, GL_RGBA, GL_FLOAT, t.data()); G.rope = s.size(); if (G.rope) { glBindBuffer(GL_ARRAY_BUFFER, G.rbuf); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(s.size() * sizeof(Strand)), s.data(), GL_STREAM_DRAW); }
}
static void drawRope(DogArt::Prog& p) { if (!G.rope) return; glUseProgram(p.id); glBindVertexArray(G.rvao); glDisable(GL_CULL_FACE); glDrawArrays(GL_TRIANGLES, 0, GLsizei(G.rope)); glEnable(GL_CULL_FACE); glBindVertexArray(0); gMeter.draws++; gMeter.tris += int(G.rope / 3); }
static void drawDog(Renderer& R, DogArt::Prog& p, int k, int lod, int layers) { const DogDraw& d = gDogDraws[size_t(k)]; const Range r = S.lod[d.breed][lod]; glUniform2f(p.u("uDog"), float(k), float(layers)); glDrawElementsInstanced(GL_TRIANGLES, GLsizei(r.count), GL_UNSIGNED_INT, (void*)(size_t(r.first) * 4), layers); const int n = int(r.count / 3) * layers; gMeter.draws++; gMeter.tris += n; R.stats[1]++; R.stats[2] += n; }
void dogsSee(Renderer& R, const Camera& cam, const vec4 pl[6]) {
    if (!G.n) return; AnimalWatch watch; const float f = float(R.H) / (2 * std::tan(cam.fov * PI / 360)); bool any = false; static const int most = getenv("DOGLAYERS") ? atoi(getenv("DOGLAYERS")) : 10;
    for (int k = 0; k < G.n; k++) { const DogDraw& d = gDogDraws[size_t(k)]; const DogForm& F = S.form[d.breed]; const float L = F.withers * d.size; const vec3 c = d.at + vec3{0, 0, L * .6f}; bool out = false; for (int q = 0; q < 6; q++) out |= pl[q].x * c.x + pl[q].y * c.y + pl[q].z * c.z + pl[q].w < -L * 1.4f * length(vec3{pl[q].x, pl[q].y, pl[q].z}); if (out) continue; const float m = f / std::max(.3f, length(c - cam.p)), px = L * m; if (px < 2) continue;
        if (!any) { any = true; glUseProgram(G.p.id); glBindVertexArray(G.vao); DogArt::bind(R, 0, GL_TEXTURE_2D, G.bones, G.p, "uBones"); DogArt::bind(R, 1, GL_TEXTURE_3D, G.hair, G.p, "uHair"); }
        const float hair = (d.breed == DOG_DOODLE ? .030f : d.breed == DOG_TERRIER ? .034f : .014f) * F.size * m; drawDog(R, G.p, k, px > 280 ? 0 : px > 60 ? 1 : px > 22 ? 2 : 3, px < 26 ? 1 : int(clampf(3 + hair * .7f, 3, float(most)))); }
    if (any) glBindVertexArray(0); drawRope(G.ro);
}
void dogsCast(Renderer& R, const mat4& m, int map) {
    if (!G.n || map > 2) return; AnimalWatch watch; bool any = false; const float g = std::sqrt(m.m[0] * m.m[0] + m.m[4] * m.m[4] + m.m[8] * m.m[8]);
    for (int k = 0; k < G.n; k++) { const DogDraw& d = gDogDraws[size_t(k)]; const float L = S.form[d.breed].withers * d.size, r = 1 + g * L * 1.4f, tx = L * g * float(R.shadowSize) * .5f; const vec4 q = m * vec4{d.at.x, d.at.y, d.at.z + L * .6f, 1}; if (std::fabs(q.x) > r || std::fabs(q.y) > r || tx < 3) continue; if (!any) { any = true; glUseProgram(G.sh.id); glUniformMatrix4fv(G.sh.u("uLVP"), 1, 0, m.m); glBindVertexArray(G.vao); DogArt::bind(R, 0, GL_TEXTURE_2D, G.bones, G.sh, "uBones"); } drawDog(R, G.sh, k, tx > 90 ? 1 : tx > 25 ? 2 : 3, 1); }
    if (any) glBindVertexArray(0); if (map == 0 && G.rope) { glUseProgram(G.rosh.id); glUniformMatrix4fv(G.rosh.u("uLVP"), 1, 0, m.m); drawRope(G.rosh); }
}
