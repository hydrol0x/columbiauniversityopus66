// Shapes of the birds, their joints, and how they are drawn. The files in assets/birds are made by tools/birds (README, "Birds").
#include "turning.h"
#include "lists.h"
#include "birds.h"
#include "soar.h"
#include "render.h"
#include "gl.h"
#include "meter.h"
#include "stb_image.h"
void loadLayers(GLuint& tex, const std::vector<std::string>& files, int size, bool bc, int kind, int first, int last); bool loadLayerBit(GLuint& tex, const std::vector<std::string>& files, int size, bool bc, int kind, int k); void loadArray(GLuint& tex, const std::vector<std::string>& files, int size, bool bc, int kind);      // render.cpp
std::vector<BirdDraw> gBirdDraws; size_t gBirdsPlaced = 0;
struct BirdArt { using Prog = Renderer::Prog; static Prog build(Renderer& R, const char* v, const char* f, const char* d = "") { return R.build(v, f, d); } static void bind(Renderer& R, int unit, GLenum t, GLuint id, Prog& p, const char* n) { R.bind(unit, t, id, p, n); } static bool read(Renderer& R, const struct BirdDraw& d, const vec4 pl[6]); static void view(Renderer& R, vec4 pl[6]) { frustum(R.F.curVP, pl); } };      // what it needs of the renderer
namespace {
struct Corner { int16_t p[4]; uint32_t n; uint16_t uv[2]; uint8_t b[4], w[4]; };
struct Range { uint32_t first = 0, count = 0; };
struct Shape { std::string name; vec3 tip /* of the bill */; vec3 j[BIRD_BONES]; float length = .2f; Range sit[4], fly[4]; };
struct Plumage { std::string name; int shape = 0, layer = 0, way = 0; vec4 under; };
struct Birds { bool tried = false, ok = false; std::vector<Shape> shape; std::vector<Plumage> plum; std::vector<Corner> v; std::vector<uint32_t> i; std::vector<std::string> alb, nrm; int of[BIRD_KINDS + 1] = {0}; } S;
const char* NAMES[BIRD_KINDS + 1] = {"starling", "sparrow", "pigeon", "crow", "cardinal", "jay", "mocker", "yellow", "squirrel"};
constexpr int TW = 144, ROWS = 192;
bool load() {
    if (S.tried) return S.ok; S.tried = true; Reader r; std::vector<uint8_t> z; uint32_t head[2] = {0, 0}; if (readFile(assetPath("assets/birds/birds.bin"), z) && z.size() > 8) memcpy(head, z.data(), 8); if (head[0] == (0x5a445242 | 32) && z.size() == size_t(head[1]) + 8) z.erase(z.begin(), z.begin() + 8), r.d.swap(z); /* unpacked by a helper of the page */ else r.d.resize(head[0] == 0x5a445242 ? head[1] : 0); if (r.d.empty() || (!z.empty() && stbi_zlib_decode_buffer((char*)r.d.data(), int(r.d.size()), (const char*)z.data() + 8, int(z.size()) - 8) != int(r.d.size()))) { fprintf(stderr, "no birds\n"); return false; }
    int n = r.get<int32_t>(), m = r.get<int32_t>(); for (int k = 0; k < n; k++) { Shape s; s.name = r.str(); s.length = r.get<float>(); for (auto& q : s.j) { q.x = r.get<float>(); q.y = r.get<float>(); q.z = r.get<float>(); } for (int l = 0; l < 4; l++) { uint32_t f = r.get<uint32_t>(), a = r.get<uint32_t>(), b = r.get<uint32_t>(), c = r.get<uint32_t>(); s.sit[l] = {f, a + b}; s.fly[l] = {f + a, b + c}; } S.nrm.push_back("assets/birds/" + s.name + "_n.jpg"); for (int q = 0; q <= BIRD_KINDS; q++) if (s.name == NAMES[q]) S.of[q] = k; S.shape.push_back(s); }
    for (int k = 0; k < m; k++) { Plumage p; p.shape = r.get<int32_t>(); p.name = r.str(); p.way = r.get<int32_t>(); p.under = r.get<vec4>(); p.layer = k; S.alb.push_back("assets/birds/" + S.shape[size_t(p.shape)].name + "_" + p.name + "_c.jpg"); S.plum.push_back(p); }
    const uint32_t nv = r.get<uint32_t>(), ni = r.get<uint32_t>(); S.v.resize(nv); S.i.resize(ni); if (r.p + nv * sizeof(Corner) > r.d.size()) return false; memcpy(S.v.data(), &r.d[r.p], nv * sizeof(Corner)); r.p += nv * sizeof(Corner);
    uint32_t base = 0; for (uint32_t k = 0; k < ni; k++) { const uint16_t q = r.get<uint16_t>(); if (q == 0xffff) { base = r.get<uint32_t>(); k--; continue; } S.i[k] = base + q; } for (auto& q : S.shape) { q.tip = {-1, 0, 0}; for (uint32_t k = q.sit[0].first; k < q.sit[0].first + q.sit[0].count; k++) { const Corner& c = S.v[S.i[k]]; if (c.p[0] * 2e-5f > q.tip.x) q.tip = vec3{float(c.p[0]), 0, float(c.p[2])} * 2e-5f; } } return S.ok = r.p <= r.d.size();      // 0xffff: from here on another piece's corners
}
// ---- matrices: three rows of four
struct M { float m[12] = {1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0}; };
M operator*(const M& a, const M& b) { M r; for (int i = 0; i < 3; i++) for (int j = 0; j < 4; j++) r.m[i * 4 + j] = a.m[i * 4] * b.m[j] + a.m[i * 4 + 1] * b.m[4 + j] + a.m[i * 4 + 2] * b.m[8 + j] + (j == 3 ? a.m[i * 4 + 3] : 0); return r; }
vec3 operator*(const M& a, vec3 p) { return {a.m[0] * p.x + a.m[1] * p.y + a.m[2] * p.z + a.m[3], a.m[4] * p.x + a.m[5] * p.y + a.m[6] * p.z + a.m[7], a.m[8] * p.x + a.m[9] * p.y + a.m[10] * p.z + a.m[11]}; }
vec3 turn(const M& a, vec3 p) { return {a.m[0] * p.x + a.m[1] * p.y + a.m[2] * p.z, a.m[4] * p.x + a.m[5] * p.y + a.m[6] * p.z, a.m[8] * p.x + a.m[9] * p.y + a.m[10] * p.z}; }
M rot(int axis, float a) { const float c = std::cos(a), s = std::sin(a); M r; const int i = (axis + 1) % 3, j = (axis + 2) % 3; r.m[i * 4 + i] = c; r.m[i * 4 + j] = -s; r.m[j * 4 + i] = s; r.m[j * 4 + j] = c; return r; }
M at(const M& R, vec3 from, vec3 to) { M r = R; const vec3 q = turn(R, from); r.m[3] = to.x - q.x; r.m[7] = to.y - q.y; r.m[11] = to.z - q.z; return r; }      // turned, and `from` lands on `to`
M frame(vec3 d, vec3 side) { d = normalize(d); vec3 u = normalize(cross(d, side)); side = cross(u, d); M r; const vec3 c[3] = {d, side, u}; for (int k = 0; k < 3; k++) { r.m[k] = c[k].x; r.m[4 + k] = c[k].y; r.m[8 + k] = c[k].z; } return r; }
M back(const M& a) { M r; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) r.m[i * 4 + j] = a.m[j * 4 + i]; r.m[3] = r.m[7] = r.m[11] = 0; return r; }
M along(vec3 a0, vec3 b0, vec3 a1, vec3 b1, vec3 s0, vec3 s1) { return at(frame(b1 - a1, s1) * back(frame(b0 - a0, s0)), a0, a1); }      // a piece between two joints
vec3 knee(vec3 a, vec3 c, float l1, float l2, vec3 pole, vec3& end) { vec3 d = c - a; float L = length(d); const float far = (l1 + l2) * .999f; if (L > far) { d = d * (far / L); L = far; end = a + d; } else end = c; const float least = std::fabs(l1 - l2) * 1.02f + 1e-5f; if (L < least) { d = L > 1e-6f ? d * (least / L) : pole * least; L = least; end = a + d; } const float x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = std::sqrt(std::max(0.f, l1 * l1 - x * x)); const vec3 u = d * (1 / L); vec3 p = pole - u * dot(pole, u); return a + u * x + normalize(p) * h; }
}
float birdLength(int kind) { return load() ? S.shape[size_t(S.of[kind])].length : .2f; }
vec3 birdFoot(int kind, int side) { return load() ? S.shape[size_t(S.of[kind])].j[BB_LEG + side * 4 + 2] : vec3{}; }
vec3 birdBill(int kind) { return load() ? S.shape[size_t(S.of[kind])].tip : vec3{}; }
vec3 birdJoint(int kind, int bone) { return load() ? S.shape[size_t(S.of[kind])].j[bone] : vec3{}; }
int birdPlumage(int kind, const char* name) { if (!load()) return 0; int first = -1; for (size_t k = 0; k < S.plum.size(); k++) if (S.plum[k].shape == S.of[kind]) { if (first < 0) first = int(k); if (S.plum[k].name == name) return int(k); } return std::max(0, first); }
void birdPose(int kind, const BirdPose& p, BirdBones& out) {
    if (!load()) return; const vec3* J = S.shape[size_t(S.of[kind])].j; auto put = [&](int k, const M& m) { memcpy(out.m[k], m.m, 48); }; const vec3 Y{0, 1, 0};
    const M body = at(rot(2, p.bodyYaw) * rot(1, -p.pitch) * rot(0, p.roll), J[BB_BODY], J[BB_BODY] + vec3{p.shift, 0, -p.sink}); put(BB_BODY, body);
    // the head is carried where it is wanted, the neck follows: two pieces that bow forward when it is drawn in
    { const vec3 a = body * J[BB_NECK1], want = J[BB_HEAD] + p.head + vec3{p.shift, 0, -p.sink} ; const float l1 = length(J[BB_NECK2] - J[BB_NECK1]), l2 = length(J[BB_HEAD] - J[BB_NECK2]); vec3 end; vec3 mid = knee(a, want, l1, l2, turn(body, normalize(vec3{1, 0, .6f})), end); const vec3 give = (want - end) * .85f; end += give; mid = mix(a + (end - a) * (l1 / (l1 + l2)), mid + give * .5f, .22f); const M h = at(rot(2, p.headYaw) * rot(1, -p.headPitch) * rot(0, p.headRoll), J[BB_HEAD], end); const vec3 s1 = turn(rot(2, p.headYaw * .25f) * body, Y), s2 = turn(rot(2, p.headYaw * .65f), Y);
        put(BB_NECK1, along(J[BB_NECK1], J[BB_NECK2], a, mid, Y, s1)); put(BB_NECK2, along(J[BB_NECK2], J[BB_HEAD], mid, end, Y, s2)); put(BB_HEAD, h); put(BB_JAW, h * at(rot(1, p.jaw), J[BB_JAW], J[BB_JAW])); }
    for (int s = 0; s < 2; s++) { const float g = s ? -1.f : 1.f; put(BB_TAILL + s, body * at(rot(1, -p.tail) * rot(2, p.tailYaw - g * p.fan), J[BB_TAILL], J[BB_TAILL]));
        const int l = BB_LEG + s * 4; const vec3 k = body * J[l], F0 = J[l + 2]; vec3 f = F0 + p.foot[s], away = body * (J[l] + vec3{-.30f * length(J[l] - J[l + 1]) - .55f * length(J[l + 1] - F0), 0, -.28f * length(J[l] - J[l + 1])}); f = mix(f, away, p.tuck); vec3 end; const vec3 an = knee(k, f, length(J[l + 1] - J[l]), length(F0 - J[l + 1]), turn(body, vec3{-1, 0, p.tuck * .4f}), end); const vec3 side = turn(rot(2, p.footYaw[s]), Y);
        put(l, along(J[l], J[l + 1], k, an, Y, side)); put(l + 1, along(J[l + 1], F0, an, end, Y, side)); const M fo = at(rot(2, p.footYaw[s] * (1 - p.tuck)) * rot(1, -(p.footPitch[s] * (1 - p.tuck) - 2.5f * p.tuck)), F0, end); put(l + 2, fo); put(l + 3, fo * at(rot(1, p.curl[s] + p.tuck * .9f), F0 + vec3{0, 0, 0}, F0));
        const int w = BB_WING + s * 3; const float b = p.bend; const M arm = body * at(rot(0, g * p.lift) * rot(2, g * (p.sweep + .95f * b)) * rot(1, -p.twist), J[w], J[w]), fore = arm * at(rot(2, -g * 1.75f * b) * rot(0, -g * p.tip * .35f), J[w + 1], J[w + 1]), hand = fore * at(rot(2, g * 2.05f * b) * rot(0, -g * p.tip) * rot(1, -p.twist * .6f), J[w + 2], J[w + 2]); put(w, arm); put(w + 1, fore); put(w + 2, hand); put(BB_FOLD + s, body * at(rot(0, g * p.shrug), J[BB_FOLD + s], J[BB_FOLD + s])); }
}
void squirrelPose(const SquirrelPose& p, vec3 ahead, vec3 up, BirdBones& out) {
    if (!load()) return; const vec3* J = S.shape[size_t(S.of[SQUIRREL])].j; const vec3 Y{0, 1, 0}; const vec3 side = normalize(cross(up, ahead)); ahead = cross(side, up); M W; { const vec3 c[3] = {ahead, side, up}; for (int k = 0; k < 3; k++) { W.m[k] = c[k].x; W.m[4 + k] = c[k].y; W.m[8 + k] = c[k].z; } }
    auto put = [&](int k, const M& m) { const M q = W * m; memcpy(out.m[k], q.m, 48); }; auto turnAt = [&](int k, const M& r) { return at(r, J[k], J[k]); };
    const M pel = at(rot(2, p.yaw) * rot(1, -p.pitch) * rot(0, p.roll), J[0], J[0] + vec3{p.ahead, 0, p.up}), che = pel * turnAt(1, rot(2, p.bendYaw) * rot(1, -p.bend)), nec = che * turnAt(2, rot(2, p.neckYaw) * rot(1, -p.neck)), hea = nec * turnAt(3, rot(2, p.headYaw) * rot(1, -p.head) * rot(0, p.headRoll)); put(0, pel); put(1, che); put(2, nec); put(3, hea);
    M t = pel; for (int k = 0; k < 7; k++) { t = t * turnAt(4 + k, rot(2, p.tailYaw[k]) * rot(1, p.tail[k])); put(4 + k, t); }
    for (int k = 0; k < 4; k++) {
        const bool fore = k > 1; const float g = k & 1 ? -1.f : 1.f; const int b = fore ? 17 + (k - 2) * 3 : 11 + k * 3; const M& body = fore ? che : pel; const vec3 a = body * J[b]; vec3 f = J[b + 2] + vec3{p.foot[k][0], p.foot[k][1], p.foot[k][2]}; M turnF = rot(2, p.foot[k][4]) * rot(1, -p.foot[k][3]);
        if (fore && p.mouth + p.breast > 0) { const vec3 m = hea * (J[3] + vec3{.048f, 0, -.030f}), q = m + turn(hea, vec3{-.013f, g * .0125f, -.015f}), c = che * (J[2] + vec3{-.006f, g * .011f, -.052f}); f = mix(f, q, p.mouth); f = mix(f, c, p.breast); const float w = std::max(p.mouth, p.breast); const M h = rot(1, mixf(-.10f, 1.2f, p.breast)) * rot(0, g * mixf(-1.15f, .9f, p.breast)); vec3 d = turn(h, vec3{1, 0, 0}), s = turn(h, Y), d0 = turn(turnF, vec3{1, 0, 0}), s0 = turn(turnF, Y); turnF = frame(mix(d0, d, w), mix(s0, s, w)); }      // the hands turn in and hold
        vec3 end; const vec3 mid = knee(a, f, length(J[b + 1] - J[b]), length(J[b + 2] - J[b + 1]), turn(body, fore ? vec3{-1, g * .35f, -.25f} : vec3{1, g * .45f, .15f}), end), s = turn(body, Y); put(b, along(J[b], J[b + 1], a, mid, Y, s)); put(b + 1, along(J[b + 1], J[b + 2], mid, end, Y, s)); put(b + 2, at(turnF, J[b + 2], end)); }
}
// ---- drawing ---------------------------------------------------------------------
namespace { struct { BirdArt::Prog p, sh; GLuint vao = 0, row = 0, bones = 0, alb = 0, nrm = 0; int n = 0; bool on = false; } G; }
#ifdef __EMSCRIPTEN__
static const int WIDE = 512;      // as tools/web_bundle.py packs them. Layers of 1024 were made for them: the feathers lay squeezed into the top quarter, and the rest of each bird was black
#else
static const int WIDE = 1024;
#endif
static int gBit = 0;      // of the plumages: how many are in, of both kinds together
static bool plumage(Renderer& R) {      // one of them; true: there are more
    const int na = int(S.alb.size()), all = na + int(S.nrm.size()); if (gBit >= all) return false; const bool nrm = gBit >= na; std::vector<std::string> f; for (auto& q : nrm ? S.nrm : S.alb) f.push_back(assetPath(q)); const int k = gBit - (nrm ? na : 0); if (loadLayerBit(nrm ? G.nrm : G.alb, f, std::min(WIDE, R.texSize), R.bc, nrm, k)) return true; return ++gBit < all; }
bool birdsBit(Renderer& R) { static bool in = false; if (getenv("NOBIRDS")) return false; if (!in) { in = true; return load(); } return S.ok && plumage(R); }      // before birdsLoad: the same work a plumage at a time
void birdsLoad(Renderer& R) {
    if (getenv("NOBIRDS") || !load()) return; G.p = BirdArt::build(R, "bird.vert", "bird.frag"); G.sh = BirdArt::build(R, "bird.vert", "bird.frag", "#define SHADOW\n"); if (!R.web) { std::vector<std::string> a, n; for (auto& f : S.alb) a.push_back(assetPath(f)); for (auto& f : S.nrm) n.push_back(assetPath(f)); loadArray(G.alb, a, std::min(1024, R.texSize), R.bc, 0); loadArray(G.nrm, n, std::min(1024, R.texSize), R.bc, 1); } else while (plumage(R)) {}
    glGenVertexArrays(1, &G.vao); glBindVertexArray(G.vao); GLuint b[3]; glGenBuffers(3, b); G.row = b[2]; glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(S.v.size() * sizeof(Corner)), S.v.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(S.i.size() * 4), S.i.data(), GL_STATIC_DRAW);
    auto at = [](GLuint k, int n, GLenum t, bool nm, size_t o) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, n, t, nm, sizeof(Corner), (void*)o); }; at(0, 4, GL_SHORT, 0, 0); at(1, 4, GL_INT_2_10_10_10_REV, 1, 8); at(2, 2, GL_UNSIGNED_SHORT, 1, 12); at(3, 4, GL_UNSIGNED_BYTE, 0, 16); at(4, 4, GL_UNSIGNED_BYTE, 1, 20);
    glBindBuffer(GL_ARRAY_BUFFER, G.row); glEnableVertexAttribArray(5); glVertexAttribPointer(5, 1, GL_FLOAT, 0, 4, (void*)0); glVertexAttribDivisor(5, 1); glBindVertexArray(0);
    glGenTextures(1, &G.bones); glBindTexture(GL_TEXTURE_2D, G.bones); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32F, TW, ROWS, 0, GL_RGBA, GL_FLOAT, nullptr); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
    std::vector<Corner>().swap(S.v); std::vector<uint32_t>().swap(S.i); G.on = true;
}
double* gAnimalClock = nullptr;
#ifndef __EMSCRIPTEN__
AnimalWatch::AnimalWatch() { if (!gAnimalClock) return; static GLuint one = 0; if (!one) glGenQueries(1, &one); q = one; glFinish(); glBeginQuery(GL_TIME_ELAPSED, q); }
AnimalWatch::~AnimalWatch() { if (!q) return; glEndQuery(GL_TIME_ELAPSED); GLuint64 ns = 0; glGetQueryObjectui64v(q, GL_QUERY_RESULT, &ns); if (gAnimalClock) *gAnimalClock += double(ns) * 1e-6; }
#else
AnimalWatch::AnimalWatch() {} AnimalWatch::~AnimalWatch() {}
#endif
// Into which grade of a shadow map a bird goes, -1: into none
static int castGrade(const Renderer& R, const BirdDraw& d, const mat4& m, float g) { const float L = S.shape[size_t(S.plum[size_t(d.plum)].shape)].length * d.size, r = 1 + g * L; const vec4 q = m * vec4{d.at.x, d.at.y, d.at.z + L * .4f, 1}; if (std::fabs(q.x) > r || std::fabs(q.y) > r) return -1; const float tx = L * g * float(R.shadowSize) * .5f; return tx > 90 ? 1 : tx > 14 ? 2 : tx > 2.5f ? 3 : -1; }
static float steps(const mat4& m) { return std::sqrt(m.m[0] * m.m[0] + m.m[4] * m.m[4] + m.m[8] * m.m[8]); }
static std::vector<uint8_t> gRead;      // of each bird of this picture: is its row on the card?
// Is it in the picture, or in a part of a shadow map that is drawn now (Renderer::shadows says by which matrix)? Of two hundred round the lawns most are neither
bool BirdArt::read(Renderer& R, const BirdDraw& d, const vec4 pl[6]) {
    const float L = S.shape[size_t(S.plum[size_t(d.plum)].shape)].length * d.size; if (seen(pl, d.at - vec3{1, 1, 1} * (L * 2 + .5f), d.at + vec3{1, 1, 1} * (L * 2 + .5f))) return true;
    for (size_t k = 0; k < R.nCast; k++) { const auto& t = R.casts[k]; if (t.ready && (!t.moves || !t.people)) continue; const bool keeps = t.lamp < 0 && R.keptDue; if ((keeps && t.map >= Renderer::KEPT ? t.map - Renderer::KEPT : t.map) > 2) continue; const mat4& M = t.turned ? R.turning.m : R.F.shadow[!keeps || !t.moves ? t.map : Renderer::KEPT2 + t.map]; if (castGrade(R, d, M, steps(M)) >= 0) return true; } return false; }
void birdsSend(Renderer& R, const Camera& cam) { AnimalWatch watch;      // matrices of all that may be seen or throw a shadow into the picture, before the shadows
    G.n = 0; if (!G.on || gBirdDraws.empty()) return; if (gBirdDraws.size() > size_t(ROWS)) { std::nth_element(gBirdDraws.begin(), gBirdDraws.begin() + ROWS, gBirdDraws.end(), [&](const BirdDraw& a, const BirdDraw& b) { return length(a.at - cam.p) < length(b.at - cam.p); }); gBirdDraws.resize(ROWS); }
    G.n = int(gBirdDraws.size()); static std::vector<float> t; t.resize(size_t(G.n) * TW * 4); vec4 pl[6]; BirdArt::view(R, pl); gRead.resize(size_t(G.n));
    for (int k = 0; k < G.n; k++) { const BirdDraw& d = gBirdDraws[size_t(k)]; if (!(gRead[size_t(k)] = BirdArt::read(R, d, pl))) continue; float* o = &t[size_t(k) * TW * 4]; for (int s = 0; s < 2; s++) { const BirdBones& b = s ? d.before : d.now; const float a = s ? d.yaw0 : d.yaw, c = std::cos(a) * d.size, e = std::sin(a) * d.size; const vec3 off = s ? d.at0 - d.at : vec3{};
            for (int j = 0; j < BIRD_BONES; j++, o += 12) { const float* m = b.m[j]; for (int i = 0; i < 4; i++) { o[i] = c * m[i] - e * m[4 + i]; o[4 + i] = e * m[i] + c * m[4 + i]; o[8 + i] = d.size * m[8 + i]; } o[3] += off.x; o[7] += off.y; o[11] += off.z; } }
        const Plumage& p = S.plum[size_t(d.plum)]; const float r[12] = {d.at.x, d.at.y, d.at.z, d.size, float(p.layer), float(p.shape), float(p.way), 0, p.under.x, p.under.y, p.under.z, p.under.w}; memcpy(o, r, 48); }
    static TurningRows rows; rows.send(G.bones, t, TW, G.n, ROWS, gRead.data());
}
static void drawBirds(Renderer& R, BirdArt::Prog& p, const std::function<int(const BirdDraw&)>& range) {
    static std::vector<std::pair<int, float>> of; of.clear(); for (int k = 0; k < G.n; k++) { const BirdDraw& d = gBirdDraws[size_t(k)]; const int l = range(d); static const bool check = getenv("STOCKCHECK") != nullptr; if (check && l >= 0 && !gRead[size_t(k)]) printf("STOCKCHECK: a bird is drawn whose row was not sent\n"); if (l >= 0) of.push_back({S.plum[size_t(d.plum)].shape * 8 + l * 2 + int(d.open), float(k)}); } if (of.empty()) return; std::sort(of.begin(), of.end());
    static std::vector<float> rows; rows.clear(); for (auto& q : of) rows.push_back(q.second); glUseProgram(p.id); glBindVertexArray(G.vao); glBindBuffer(GL_ARRAY_BUFFER, G.row); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(rows.size() * 4), rows.data(), GL_STREAM_DRAW); BirdArt::bind(R, 0, GL_TEXTURE_2D_ARRAY, G.alb, p, "uAlb"); if (&p == &G.p) BirdArt::bind(R, 1, GL_TEXTURE_2D_ARRAY, G.nrm, p, "uNrm"); BirdArt::bind(R, 2, GL_TEXTURE_2D, G.bones, p, "uBones"); glDisable(GL_CULL_FACE);
    for (size_t a = 0, b; a < of.size(); a = b) { for (b = a; b < of.size() && of[b].first == of[a].first; b++) {} const Shape& s = S.shape[size_t(of[a].first / 8)]; const int l = of[a].first / 2 % 4; const Range r = of[a].first & 1 ? s.fly[l] : s.sit[l]; glVertexAttribPointer(5, 1, GL_FLOAT, 0, 4, (void*)(a * 4)); glDrawElementsInstanced(GL_TRIANGLES, GLsizei(r.count), GL_UNSIGNED_INT, (void*)(size_t(r.first) * 4), GLsizei(b - a)); const int n = int(r.count / 3 * (b - a)); gMeter.draws++; gMeter.tris += n; R.stats[1]++; R.stats[2] += n; }
    glEnable(GL_CULL_FACE); glBindVertexArray(0);
}
void birdsSee(Renderer& R, const Camera& cam, const vec4 pl[6]) {
    if (!G.n) return; AnimalWatch watch; const float k = float(R.H) / (2 * std::tan(cam.fov * PI / 360)); static const int force = getenv("BIRDLOD") ? atoi(getenv("BIRDLOD")) : -1;
    drawBirds(R, G.p, [&](const BirdDraw& d) { const float L = S.shape[size_t(S.plum[size_t(d.plum)].shape)].length * d.size; const vec3 c = d.at + vec3{0, 0, L * .4f}; const float r = L * (d.open ? 1.3f : .8f); for (int q = 0; q < 6; q++) if (pl[q].x * c.x + pl[q].y * c.y + pl[q].z * c.z + pl[q].w < -r * length(vec3{pl[q].x, pl[q].y, pl[q].z})) return -1; const float px = L * k / std::max(.05f, length(c - cam.p)); return force >= 0 ? force : px > 150 ? 0 : px > 42 ? 1 : px > 13 ? 2 : px > .9f ? 3 : -1; });
}
void birdsCast(Renderer& R, const mat4& m, int map) { soarCast(m, map);
    if (!G.n || map > 2) return; AnimalWatch watch; glUseProgram(G.sh.id); glUniformMatrix4fv(G.sh.u("uLVP"), 1, 0, m.m); const float g = steps(m);
    drawBirds(R, G.sh, [&](const BirdDraw& d) { return castGrade(R, d, m, g); });
}
// "bird KIND PLUMAGE x y yaw POSE [t]": one stands there; z over the ground may follow the pose as @2.5
bool birdLine(const std::string& l, World& w) {
    if (l.rfind("bird ", 0)) return false; if (l == "bird off") { gBirdDraws.clear(); gBirdsPlaced = 0; return true; } char k[24], pl[24], po[24]; float x, y, yaw, t = 0; if (sscanf(l.c_str(), "bird %23s %23s %f %f %f %23s %f", k, pl, &x, &y, &yaw, po, &t) < 6) { fprintf(stderr, "bird kind plumage x y yaw pose [t]\n"); return true; }
    BirdDraw d; d.kind = -1; for (int q = 0; q <= BIRD_KINDS; q++) if (!strcmp(k, NAMES[q])) d.kind = q; if (d.kind < 0 || !load()) return true; float up = 0; if (char* c = strchr(po, '@')) { *c = 0; up = float(atof(c + 1)); }
    d.plum = birdPlumage(d.kind, pl); d.at = d.at0 = {x, y, w.groundZ(x, y) + up}; d.yaw = d.yaw0 = yaw * PI / 180; if (d.kind == SQUIRREL) { SquirrelPose p; vec3 a{1, 0, 0}, n{0, 0, 1}; squirrelShow(po, t, p, a, n); d.open = p.mouth < .5f; squirrelPose(p, a, n, d.now); } else { BirdPose p; birdShow(d.kind, po, t, p); d.open = p.open; birdPose(d.kind, p, d.now); }  d.before = d.now; gBirdDraws.insert(gBirdDraws.begin() + long(gBirdsPlaced++), d); return true;
}
