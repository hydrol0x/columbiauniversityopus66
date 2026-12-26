// Heads of their own for players: the model of side A's people (src/face.cpp there; the same corners, places in the picture, bones, expressions, and their shaders face.vert and face.frag), but made of a file that comes while the game runs (docs/OWNHEADS.md).
// Each place holds the two coarser ranges and small pictures of its head all the time, and the finest one with large pictures while somebody stands near it. All of it is worked out beside the picture, natively by a thread, in a browser by the page's
// worker, and goes to the card in pieces, one a frame. What never differs (places in the picture, bones, triangles, expressions, pores, eyes) is there once.
#include <algorithm>
#include <cstring>
#include <deque>
#include <map>
#include "gl.h"
#include "load.h"
#include "meter.h"
#include "ownhead.h"
#include "ownwear.h"
#include "person.h"
#include "quality.h"
#include "render.h"
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#else
#include <condition_variable>
#include <mutex>
#include <thread>
#endif
void loadArray(GLuint& tex, const std::vector<std::string>& files, int size, bool bc, int kind);
struct OwnArt { using Prog = Renderer::Prog; };
using head::V3;
static const float NEAR = 2.4f, MIDDLE = 8, PICTURES = 4.2f /* large pictures and the finest range are fetched */, LEAVE = 6 /* and given back */, FARTHEST = 32 /* beyond, the body's ready head in the same tones */; static const int LARGE = 5;      // so many at once have them
namespace {
struct Body { GLuint vao = 0, vbo = 0, colour = 0, fold = 0, shape = 0, hair = 0, fvao = 0, fvbo = 0, fibo = 0; GLenum wide = GL_UNSIGNED_SHORT; uint32_t at[2][5] = {{0, 0, 0, 0, 0}, {0, 0, 0, 0, 0}}; bool on = false; size_t bytes = 0; };
struct Place { std::shared_ptr<std::vector<uint8_t>> file; int turn = 0 /* changes with every file: late work for the last one is thrown away */, wig = -1; bool asked[2] = {false, false}; Body b[2] /* small, large */; head::Cooked said; bool read = false, bad = false; float away = 1e9f; int seen = 0; int build = -1; uint32_t key = 0; PersonDraw wears;
    GLuint hVao = 0, hv = 0, hi = 0; uint32_t hf[4] = {0, 0, 0, 0}; vec3 swing{0, 0, 0}, was{0, 0, 0}, fast{0, 0, 0}, top{0, 0, 0}, topV{0, 0, 0}; double when = 0; };
struct Job { int place, turn; bool near; std::shared_ptr<std::vector<uint8_t>> file; };
struct Done { int place, turn; bool near; head::Cooked c; std::vector<V3> at; int step = 0; Body b; bool good = true; };
struct { bool tried = false, ok = false; head::Mean m; Place place[own::PLACES]; std::deque<Done> done; GLuint fixed = 0, index[3] = {0, 0, 0}, shape[2] = {0, 0}, nrm = 0, fine = 0, blank = 0; OwnArt::Prog p, sh, hair, hairSh, lens; int most = 1024; bool bc = true; } O;
#ifndef __EMSCRIPTEN__
struct Worker { std::mutex m; std::condition_variable come, gone; std::deque<Job> job; std::deque<Done> done; int busy = 0; bool stop = false; std::thread th; ~Worker() { { std::lock_guard<std::mutex> l(m); stop = true; } come.notify_all(); if (th.joinable()) th.join(); } } gWork;
#endif
}
static bool readMean() { if (O.tried) return !O.m.v.empty(); O.tried = true; std::vector<uint8_t> f; if (!readFile(assetPath("assets/person/face/face.bin"), f) || !O.m.read(f.data(), f.size())) { fprintf(stderr, "no head\n"); O.m = head::Mean(); return false; } return true; }
int headShape(const char* n) { return readMean() ? O.m.shape(n) : -1; }
static const char* const WHY[] = {"", "not a head", "cut short", "no corners", "no colour", "a picture cannot be read", "too much in it"};
static void make(const Job& j, Done& d) { d.place = j.place; d.turn = j.turn; d.near = j.near; head::Head h; const head::Err e = head::read(O.m, j.file->data(), j.file->size(), h); if (e) { fprintf(stderr, "head %d: %s\n", j.place, WHY[e]); d.good = false; return; } head::cook(O.m, h, j.near, O.bc, O.most, d.c); d.at = std::move(h.at); }
static void fetchHead(int k, bool near) {
    Place& p = O.place[k]; if (p.asked[near] || p.bad || !p.file) return; p.asked[near] = true;
#ifdef __EMSCRIPTEN__
    if (EM_ASM_INT({ return Module.headCook ? (Module.headCook($0, $1, $2, $3, $4, $5, $6), 1) : 0; }, k, p.turn, int(near), int(O.bc), O.most, p.file->data(), int(p.file->size()))) return; Done d; make({k, p.turn, near, p.file}, d); O.done.push_back(std::move(d));      // web/headworker.js; without it the head is made here, which holds the picture up for a fifth of a second
#else
    std::lock_guard<std::mutex> l(gWork.m); if (!gWork.th.joinable()) gWork.th = std::thread([] { for (;;) { Job j; { std::unique_lock<std::mutex> l(gWork.m); gWork.come.wait(l, [] { return gWork.stop || !gWork.job.empty(); }); if (gWork.stop) return; j = std::move(gWork.job.front()); gWork.job.pop_front(); gWork.busy++; } Done d; make(j, d); { std::lock_guard<std::mutex> l(gWork.m); gWork.done.push_back(std::move(d)); gWork.busy--; } gWork.gone.notify_all(); } });
    gWork.job.push_back({k, p.turn, near, p.file}); gWork.come.notify_one();
#endif
}
static void take() {
#ifndef __EMSCRIPTEN__
    std::lock_guard<std::mutex> l(gWork.m); for (auto& d : gWork.done) O.done.push_back(std::move(d)); gWork.done.clear();
#endif
}
static void free(Body& b) { if (b.vao) glDeleteVertexArrays(1, &b.vao); if (b.fvao) glDeleteVertexArrays(1, &b.fvao); for (GLuint* q : {&b.vbo, &b.fvbo, &b.fibo}) if (*q) glDeleteBuffers(1, q); for (GLuint* q : {&b.colour, &b.fold, &b.shape, &b.hair}) if (*q) glDeleteTextures(1, q); b = Body(); }

namespace own {
bool give(int k, const uint8_t* f, size_t n, int ready) {
    if (k < 0 || k >= PLACES || n < 8 || memcmp(f, "HEAD\2", 5)) return false; const int turn = O.place[k].turn; drop(k); Place& p = O.place[k]; p.turn = turn + 1; p.file = std::make_shared<std::vector<uint8_t>>(f, f + n); p.wig = ready; return true;
}
void cooked(int k, const uint8_t* b, size_t n) { Done d; int32_t h[3]; if (n < 12) return; memcpy(h, b, 12); d.place = k; d.turn = h[0]; d.near = h[1]; d.good = h[2] == 0 && d.c.from(b + 12, n - 12); O.done.push_back(std::move(d)); }
void drop(int k) { if (k < 0 || k >= PLACES) return; Place& p = O.place[k]; for (Body& b : p.b) free(b); if (p.hVao) glDeleteVertexArrays(1, &p.hVao), glDeleteBuffers(1, &p.hv), glDeleteBuffers(1, &p.hi); const int turn = p.turn + 1; p = Place(); p.turn = turn; }
bool has(int k) { return k >= 0 && k < PLACES && O.place[k].file && !O.place[k].bad; }
bool ready(int k) { return has(k) && O.place[k].b[0].on; }
const vec3* tones(int k) { return has(k) && O.place[k].read ? (const vec3*)O.place[k].said.tone : nullptr; }
// Arms and hands in the pictures of the eight bodies, linear light, measured where the light of the page and of the campus agrees: the tone that is wanted, divided by this, is what the picture is multiplied by
vec3 arms(int build, vec3 t) { static const vec3 ARM[8] = {{.558f, .314f, .209f}, {.178f, .105f, .068f}, {.434f, .266f, .188f}, {.456f, .283f, .205f}, {.138f, .082f, .056f}, {.156f, .084f, .054f}, {.366f, .223f, .159f}, {.423f, .266f, .198f}}; const vec3 a = ARM[build & 7]; return {t.x / a.x, t.y / a.y, t.z / a.z}; }
void wait() {
#ifndef __EMSCRIPTEN__
    std::unique_lock<std::mutex> l(gWork.m); gWork.gone.wait(l, [] { return gWork.job.empty() && !gWork.busy; });
#endif
}
}
void Renderer::headsLoad() {      // while loading, or with the first head
    if (O.ok || !readMean()) return; const std::string at = "assets/person/face/"; const int q = tierNow() < 1 ? 4 : tierNow() < 2 ? 2 : 1; O.bc = bc; O.most = tierNow() < 1 ? 512 : 1024;
    loadArray(O.nrm, {assetPath(at + "skin_n.jpg")}, 4096 / q, bc, 1); loadArray(O.fine, {assetPath(at + "fine_0eye_n.jpg"), assetPath(at + "fine_1hair_n.jpg")}, 1024 / std::min(q, 2), bc, 1);
    O.p = build("face.vert", "face.frag"); O.sh = build("face.vert", "face.frag", "#define SHADOW\n"); O.hair = build("strand.vert", "strand.frag"); O.hairSh = build("strand.vert", "strand.frag", "#define SHADOW\n"); O.lens = build("strand.vert", "ownlens.frag");
    glBindVertexArray(0); glGenBuffers(1, &O.fixed); glBindBuffer(GL_ARRAY_BUFFER, O.fixed); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(O.m.v.size() * sizeof(head::MeanCorner)), O.m.v.data(), GL_STATIC_DRAW); glGenBuffers(2, O.index);
    std::vector<uint16_t> i; for (int r = 0; r < 3; r++) { const auto& R = O.m.r[r]; const uint32_t base = r ? O.m.r[1].base : 0; if (r == 1) i.clear(); for (uint32_t k = 0; k < R.count; k++) i.push_back(uint16_t(O.m.i[R.first + k] - base)); if (r != 1) glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, O.index[r > 0]), glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(i.size() * 2), i.data(), GL_STATIC_DRAW); }
    glGenTextures(1, &O.blank); glBindTexture(GL_TEXTURE_2D_ARRAY, O.blank); const uint32_t white = ~0u; glTexImage3D(GL_TEXTURE_2D_ARRAY, 0, GL_RGBA8, 1, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, &white); for (GLenum w : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D_ARRAY, w, GL_NEAREST);
    O.ok = true; bound = false;
}
static void shapes(GLuint& t, const std::vector<int16_t>& s) {
    const size_t m = s.size() / 4; const int y = int((m + 2047) / 2048); std::vector<int16_t> a(size_t(y) * 2048 * 4); memcpy(a.data(), s.data(), s.size() * 2); if (!t) glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA16I, 2048, y, 0, GL_RGBA_INTEGER, GL_SHORT, a.data()); for (GLenum q : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, q, GL_NEAREST); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, q, GL_CLAMP_TO_EDGE);
}
static size_t picture(GLuint& t, const head::Levels& p, int layers, bool light) {      // an array, even of one layer: face.frag asks for a layer, and so each head may have pictures of its own size
    if (!p.size || !layers || p.l.empty()) return 0; const int n = int(p.l.size()) / layers; if (!t) glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D_ARRAY, t); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); const GLenum f = p.bc ? (light ? 0x8C4F : 0x83F3) : (light ? 0x8C43 : GL_RGBA8); size_t all = 0; std::vector<uint8_t> a;
    for (int l = 0, s = p.size; l < n && s >= 1; l++, s /= 2) { a.clear(); for (int k = 0; k < layers; k++) { const auto& q = p.l[size_t(k * n + l)]; a.insert(a.end(), q.begin(), q.end()); } all += a.size(); if (p.bc) glCompressedTexImage3D(GL_TEXTURE_2D_ARRAY, l, f, s, s, layers, 0, GLsizei(a.size()), a.data()); else glTexImage3D(GL_TEXTURE_2D_ARRAY, l, GLint(f), s, s, layers, 0, GL_RGBA, GL_UNSIGNED_BYTE, a.data()); }
    glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_LEVEL, n - 1); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameterf(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_ANISOTROPY_EXT, 4); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D_ARRAY, q, GL_CLAMP_TO_EDGE); return all;
}
static void way(GLuint k, int n, GLenum t, bool nm, size_t stride, size_t o) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, n, t, nm, GLsizei(stride), (void*)o); }
static bool upload(Done& d, const PersonDraw& w) {      /* w: what they have on */ const int build = w.build;      // a piece of it in each call; true: all of it is there
    head::Cooked& c = d.c; Body& b = d.b; glActiveTexture(GL_TEXTURE0); switch (d.step++) {
    case 0: {
        V3 go[PB_BONES]; for (int k = 0; k < PB_BONES; k++) { const vec3 a = personRestOf(build, k) - personRestOf(0, k); go[k] = {a.x, a.y, a.z}; } const uint32_t base = d.near ? 0 : O.m.r[1].base; if (build) head::stand(O.m, go, base, c.skin.data(), c.skin.size()), head::stand(go, c.v.data(), c.v.size());
        { std::vector<uint8_t> kinds(c.skin.size()); for (size_t k = 0; k < kinds.size(); k++) kinds[k] = O.m.v[base + k].x[0]; if (!d.near) { std::vector<uint32_t> i(c.i.begin(), c.i.begin() + c.at[0][1]); i.insert(i.end(), c.i.begin() + c.at[1][0], c.i.begin() + c.at[1][1]); const uint32_t n = uint32_t(i.size()); wearOver(w, personRestOf(build, PB_HEAD), c.skin, kinds, c.v, i, n, c.flags); } else wearOver(w, personRestOf(build, PB_HEAD), c.skin, kinds, c.v, c.i, c.at[0][1], c.flags); }
        glGenVertexArrays(1, &b.vao); glGenBuffers(1, &b.vbo); glBindVertexArray(b.vao); const size_t F = sizeof(head::MeanCorner), S = sizeof(head::Skin), o = base * F; glBindBuffer(GL_ARRAY_BUFFER, O.fixed); way(3, 2, GL_UNSIGNED_SHORT, true, F, o + 20); way(4, 4, GL_UNSIGNED_BYTE, false, F, o + 24); way(5, 4, GL_UNSIGNED_BYTE, true, F, o + 28);
        glBindBuffer(GL_ARRAY_BUFFER, b.vbo); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(c.skin.size() * S), c.skin.data(), GL_STATIC_DRAW); way(0, 3, GL_FLOAT, false, S, 0); way(1, 4, GL_INT_2_10_10_10_REV, true, S, 12); way(2, 4, GL_INT_2_10_10_10_REV, true, S, 16); way(6, 4, GL_UNSIGNED_BYTE, false, S, 20); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, O.index[!d.near]); glBindVertexArray(0); b.bytes += c.skin.size() * S; if (!c.shape.empty()) shapes(b.shape, c.shape), b.bytes += c.shape.size() * 2; return false; }
    case 1: if (!c.v.empty()) {
        glGenVertexArrays(1, &b.fvao); glGenBuffers(1, &b.fvbo); glGenBuffers(1, &b.fibo); glBindVertexArray(b.fvao); const size_t S = sizeof(head::Free); glBindBuffer(GL_ARRAY_BUFFER, b.fvbo); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(c.v.size() * S), c.v.data(), GL_STATIC_DRAW); way(0, 3, GL_FLOAT, false, S, 0); way(1, 4, GL_INT_2_10_10_10_REV, true, S, 12); way(2, 4, GL_INT_2_10_10_10_REV, true, S, 16); way(3, 2, GL_UNSIGNED_SHORT, true, S, 20); way(4, 4, GL_UNSIGNED_BYTE, false, S, 24); way(5, 4, GL_UNSIGNED_BYTE, false, S, 28);
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b.fibo); b.bytes += c.v.size() * S; if (c.v.size() < 65536) { std::vector<uint16_t> i(c.i.begin(), c.i.end()); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(i.size() * 2), i.data(), GL_STATIC_DRAW); b.bytes += i.size() * 2; } else { b.wide = GL_UNSIGNED_INT; glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(c.i.size() * 4), c.i.data(), GL_STATIC_DRAW); b.bytes += c.i.size() * 4; } glBindVertexArray(0); memcpy(b.at, c.at, sizeof b.at); } return false;
    case 2: b.bytes += picture(b.colour, c.colour, 1, true); return false;
    default: b.bytes += picture(b.fold, c.fold, 1, false); b.bytes += picture(b.hair, c.hair, c.layers, true); b.on = true; return true; }
}
// The loose ends of hair come after the head: a weight on a soft spring, pushed by the wind. top: a place at the back of the neck, in the world
static void swings(Place& p, const PersonDraw& d, float dt, vec4 wind) {
    const float* m = d.now.m[PB_HEAD]; const vec3 r = personRestOf(d.build, PB_HEAD) + vec3{-.07f, 0, -.10f}, l{m[0] * r.x + m[1] * r.y + m[2] * r.z + m[3], m[4] * r.x + m[5] * r.y + m[6] * r.z + m[7], m[8] * r.x + m[9] * r.y + m[10] * r.z + m[11]}; const float c = std::cos(d.yaw), s = std::sin(d.yaw); const vec3 home = d.at + vec3{(c * l.x - s * l.y) * d.height, (s * l.x + c * l.y) * d.height, l.z * d.height}; p.was = p.swing;
    if (length(home - p.top) > .6f || dt > .3f) { p.top = home; p.topV = {0, 0, 0}; p.fast = {0, 0, 0}; } const vec3 v = p.when > 0 && dt > 0 ? (home - p.fast) * (1 / std::max(dt, .004f)) : vec3{0, 0, 0}; const bool first = length(p.fast) == 0; p.fast = home; const float t = wind.w, gust = .5f + .5f * std::sin(t * 1.9f + home.x * .7f) * std::sin(t * .73f + home.y * .9f + d.own * 6); const vec3 blow{wind.x * .10f * gust, wind.y * .10f * gust, std::sin(t * 3.1f + d.own * 9) * .02f * std::min(1.f, wind.z)};
    if (!first) for (int k = 0; k < 4; k++) { const float h = std::min(dt, .05f) / 4; p.topV = p.topV + ((home - p.top) * 90.f - (p.topV - v * .85f) * 9.f + blow * 9.f) * h; p.top = p.top + p.topV * h; } vec3 e = p.top - home; const float n = length(e), most = .055f; p.swing = n > 1e-5f ? e * (most * std::tanh(n / most) / n) : vec3{0, 0, 0}; }
// Small life in a face: blinks every two to six seconds, now and then two; eyes that jump from place to place, mostly ahead, and for a while to somebody who stands before them; lids that go with them; a mouth that is never quite still
static void smallLife(PersonDraw& d, int place, double t, vec3 eye) {
    const auto h = [&](int n, int salt) { return hashf(place * 7919 + n, salt); }; static int blinkL = headShape("eyeBlinkLeft"), blinkR = headShape("eyeBlinkRight"), smileL = headShape("mouthSmileLeft"), smileR = headShape("mouthSmileRight");
    { const double T = 1.15; const int n = int(std::floor(t / T)); const auto look = [&](int k) { const float a = h(k, 11); vec2 g{(h(k, 12) - .5f) * (a > .75f ? .42f : .12f), (h(k, 13) - .62f) * (a > .75f ? .20f : .07f)}; if (a > .30f && a < .80f) { const float c = std::cos(d.yaw), s = std::sin(d.yaw); const float* m = d.now.m[PB_HEAD]; const vec3 to = eye - (d.at + vec3{0, 0, 1.64f * d.height}); const vec3 b{c * to.x + s * to.y, -s * to.x + c * to.y, to.z}, q{m[0] * b.x + m[4] * b.y + m[8] * b.z, m[1] * b.x + m[5] * b.y + m[9] * b.z, m[2] * b.x + m[6] * b.y + m[10] * b.z}; const float y = std::atan2(q.y, q.x), p = std::atan2(q.z, std::hypot(q.x, q.y)); if (length(to) < 5 && std::fabs(y) < .5f && std::fabs(p) < .35f) g = {y, p}; } return g; };
      const vec2 a = look(n - 1), b = look(n); const float k = smoothstep(0, .045f, float(t - n * T) - .5f * h(n, 14)); d.gaze = {mixf(a.x, b.x, k), mixf(a.y, b.y, k)}; }
    float shut = 0; { const double T = 3.7; for (int n = int(std::floor(t / T)) - 1, e = n + 2; n < e; n++) for (int two = 0; two < (h(n, 22) > .85f ? 2 : 1); two++) { const float q = float(t - (n + .85 * h(n, 21)) * T) - .32f * float(two); if (q > 0 && q < .26f) shut = std::max(shut, q < .07f ? smoothstep(0, .07f, q) : 1 - smoothstep(.10f, .26f, q)); } } shut = std::max(shut, clampf(-d.gaze.y * 1.1f, 0, .4f)); const float mood = .07f + .06f * float(std::sin(t * .31 + place) + std::sin(t * .17 + place * 2.3)) * .5f;
    for (int k : {blinkL, blinkR}) if (k >= 0) d.mien[k] = std::max(d.mien[k], shut); if (smileL >= 0 && d.mien[smileL] == 0) d.mien[smileL] = mood; if (smileR >= 0 && d.mien[smileR] == 0) d.mien[smileR] = mood * .85f;
}
void Renderer::headsStep(const Camera& cam) {      // before anything of this frame is drawn: what has come, what is wanted near by, and who has their own head on in this picture
    bool any = false; for (auto& d : people) { d.headed = false; any |= d.head > 0 && own::has(d.head - 1); } if (!any) return; headsLoad(); if (!O.ok) return; const float k = std::tan(cam.fov * PI / 360) / .52f; static int frame = 0; frame++;
    for (auto& p : O.place) p.away = 1e9f; for (auto& d : people) if (d.head > 0 && own::has(d.head - 1)) { Place& p = O.place[d.head - 1]; p.away = std::min(p.away, length(d.at + vec3{0, 0, 1.6f * d.height} - cam.p) * k); if (const uint32_t key = wearKey(d); p.key != key) { p.key = key; p.asked[0] = p.asked[1] = false; p.turn++; if (p.build != d.build) free(p.b[0]), free(p.b[1]), p.hf[3] = 0; p.build = d.build; p.wears = d; p.wears.noHead = false; } }
    std::vector<std::pair<float, int>> by; for (int q = 0; q < own::PLACES; q++) if (O.place[q].file && O.place[q].away < 60) { fetchHead(q, false); by.push_back({O.place[q].away, q}); } std::sort(by.begin(), by.end());
    for (size_t q = 0; q < by.size(); q++) { Place& p = O.place[by[q].second]; if (int(q) < LARGE && by[q].first < PICTURES) fetchHead(by[q].second, true); else if ((p.b[1].on || p.asked[1]) && (by[q].first > LEAVE || int(q) > LARGE)) free(p.b[1]), p.asked[1] = false; }
    if (headsNow) own::wait(); take();
    while (!O.done.empty()) { Done& d = O.done.front(); Place& p = O.place[d.place]; if (d.turn != p.turn || p.build < 0) { free(d.b); O.done.pop_front(); continue; } if (!d.good) { p.bad = true; O.done.pop_front(); continue; }
        if (d.step == 0 && !d.near) wig(d.place, d.c.form, d.at); const bool all = upload(d, p.wears); if (all) { free(p.b[d.near]); p.b[d.near] = d.b; if (!d.near || !p.read) { p.said = std::move(d.c); p.said.v.clear(); p.said.i.clear(); p.said.skin.clear(); p.said.shape.clear(); p.said.colour = p.said.fold = p.said.hair = head::Levels(); p.read = true; } O.done.pop_front(); } bound = false; if (!headsNow) break; }
    for (auto& d : people) if (d.head > 0 && own::ready(d.head - 1)) { const float z = length(d.at + vec3{0, 0, 1.6f * d.height} - cam.p) * k; d.headed = z < FARTHEST; if (d.headed && z < MIDDLE * 2) { Place& p = O.place[d.head - 1]; const double now = nowSeconds(); swings(p, d, headsNow ? 1 / 60.f : float(now - p.when), F.wind); p.when = now; if (!headsNow && z < MIDDLE * 1.5f) smallLife(d, d.head, std::fmod(now, 50000.), cam.p); } }
}
void Renderer::wig(int place, int form, const std::vector<V3>& at) {      // a ready head of hair, made for another skull, where the file brings none of its own
    Place& p = O.place[place]; p.hf[3] = 0; const int which = p.wig; (void)form; if (which < 0 || which >= int(gHair.size()) || gHair[size_t(which)].v[0].empty() || at.empty()) return;
    const HairStock& q = gHair[size_t(which)]; static std::map<int, SkullMap> under; auto it = under.find(which / 2); if (it == under.end()) { SkullMap m; m.make(gHair[size_t(which)].skull.data(), q.skull.size(), q.tri.data(), q.tri.size(), q.eye); it = under.emplace(which / 2, m).first; }
    std::vector<uint32_t> skin; for (uint32_t k = 0; k + 2 < O.m.r[0].solid; k += 3) if (O.m.v[O.m.i[k]].x[0] == 0) skin.insert(skin.end(), {O.m.i[k], O.m.i[k + 1], O.m.i[k + 2]}); const V3 a = O.m.pivot[0], b = O.m.pivot[1]; SkullMap mine; mine.make((const vec3*)at.data(), at.size(), skin.data(), skin.size(), vec3{a.x + b.x, a.y + b.y, a.z + b.z} * .5f);
    std::vector<HairCorner> hv; std::vector<uint32_t> hi; hairLay(q, it->second, mine, personRestOf(p.build, PB_HEAD) - personRestOf(0, PB_HEAD), HairFit(), hv, hi, p.hf); if (!p.hVao) glGenVertexArrays(1, &p.hVao), glGenBuffers(1, &p.hv), glGenBuffers(1, &p.hi);
    glBindVertexArray(p.hVao); glBindBuffer(GL_ARRAY_BUFFER, p.hv); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(hv.size() * sizeof(HairCorner)), hv.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, p.hi); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(hi.size() * 4), hi.data(), GL_STATIC_DRAW);
    const size_t C = sizeof(HairCorner); way(0, 3, GL_FLOAT, false, C, 0); way(1, 4, GL_INT_2_10_10_10_REV, true, C, 12); way(2, 2, GL_UNSIGNED_SHORT, true, C, 16); way(3, 4, GL_UNSIGNED_BYTE, false, C, 20); way(4, 4, GL_UNSIGNED_BYTE, true, C, 24); way(5, 4, GL_UNSIGNED_BYTE, false, C, 28); glDisableVertexAttribArray(6); glBindVertexArray(0);
}
static vec3 eyeNow;
static void drew(uint32_t n, bool shadow, int* stats) { gMeter.draws++; gMeter.tris += long(n / 3); stats[1]++; stats[2] += int(n / 3); if (gPeopleCost.on) { gPeopleCost.draws += !shadow; (shadow ? gPeopleCost.casts : gPeopleCost.tris) += int(n / 3); } }
void Renderer::headsDraw(const std::function<int(const PersonDraw&)>& range, bool shadow) {
    static std::vector<std::pair<int, int>> who; who.clear(); bool wigs = false; for (int k = 0; k < folk.n; k++) { const PersonDraw& d = people[size_t(k)]; if (!d.headed || (!shadow && d.noHead)) continue; if (const int l = range(d); l >= 0) who.push_back({k, l}), wigs |= O.place[d.head - 1].hf[3] > 0; } if (who.empty()) return; glDisable(GL_CULL_FACE);
    { Prog& p = shadow ? O.sh : O.p; glUseProgram(p.id); bind(0, GL_TEXTURE_2D, folk.bones, p, "uBones"); if (!shadow) bind(3, GL_TEXTURE_2D_ARRAY, O.nrm, p, "uSkinN"), bind(4, GL_TEXTURE_2D_ARRAY, O.fine, p, "uFine"), glUniform1i(p.u("uTone"), 0), glUniform1f(p.u("uPupil"), 3.f - 1.25f * clampf(F.sunDir.z * 6 + 1, 0, 1));
      for (auto& w : who) { const PersonDraw& d = people[size_t(w.first)]; Place& q = O.place[d.head - 1]; const bool large = q.b[1].on; const int l = w.second || !large ? std::max(1, w.second) : 0; const Body &b = q.b[l == 0], &pic = q.b[large]; const head::Cooked& h = q.said; const auto& r = O.m.r[l]; const vec3 up = personRestOf(d.build, PB_HEAD) - personRestOf(0, PB_HEAD); float pv[6]; for (int e = 0; e < 2; e++) pv[e * 3] = h.pivot[e].x + up.x, pv[e * 3 + 1] = h.pivot[e].y + up.y, pv[e * 3 + 2] = h.pivot[e].z + up.z;
        if (!O.shape[l > 0]) { shapes(O.shape[l > 0], O.m.r[l > 0].shape); } glBindVertexArray(b.vao); vec4 mien[8]; for (auto& e : mien) e = {0, 0, 0, 0}; int n = 0; if (r.shapes) for (int e = 0; e < int(r.shapes) && n < 8; e++) if (d.mien[e] != 0) mien[n++] = {float(e), d.mien[e] * (e < 2 && !b.shape ? h.lid[e] : 1.f), 0, 0};
        bind(1, GL_TEXTURE_2D, b.shape ? b.shape : O.shape[l > 0], p, "uShapes"); glUniform3fv(p.u("uPivot"), 2, pv); glUniform1i(p.u("uRow"), w.first); glUniform1i(p.u("uBase"), l == 2 ? int(O.m.r[1].corners) : 0); glUniform1i(p.u("uCount"), int(r.corners)); glUniform4fv(p.u("uMien"), 8, &mien[0].x); glUniform2f(p.u("uGaze"), d.gaze.x, d.gaze.y);
        if (!shadow) { bind(2, GL_TEXTURE_2D_ARRAY, pic.colour, p, "uSkinC"); bind(5, GL_TEXTURE_2D_ARRAY, pic.fold, p, "uOwn"); glUniform3fv(p.u("uIris"), 2, &h.tone[3].x); glUniform3fv(p.u("uHair"), 1, &h.tone[1].x); glUniform3fv(p.u("uBrow"), 1, &h.tone[2].x); }
        const uint32_t count = shadow ? r.solid : r.count; glDrawElements(GL_TRIANGLES, GLsizei(count), GL_UNSIGNED_SHORT, (void*)(size_t(l == 2 ? O.m.r[1].count : 0) * 2)); drew(count, shadow, stats); } }
    { Prog& p = shadow ? O.hairSh : O.hair; glUseProgram(p.id); bind(0, GL_TEXTURE_2D, folk.bones, p, "uBones");      // hair, beard and the frame of glasses in one draw
      for (auto& w : who) { const PersonDraw& d = people[size_t(w.first)]; Place& q = O.place[d.head - 1]; const bool large = q.b[1].on; const int l = w.second || !large ? std::max(1, w.second) : 0; const Body &b = q.b[l == 0], &pic = q.b[large]; if (!b.fvao) continue; const uint32_t* at = b.at[l == 2]; const uint32_t from = at[0], n = at[3] - from; if (!n) continue;
        glBindVertexArray(b.fvao); bind(1, GL_TEXTURE_2D_ARRAY, pic.hair ? pic.hair : O.blank, p, "uHairC"); glUniform1i(p.u("uRow"), w.first); glUniform3f(p.u("uSwing"), q.swing.x, q.swing.y, q.swing.z); if (!shadow) { glUniform3f(p.u("uSwingWas"), q.was.x, q.was.y, q.was.z); glUniform4f(p.u("uFrame"), q.said.tint.x, q.said.tint.y, q.said.tint.z, q.said.metal); glUniform1i(p.u("uCloth"), q.said.flags & head::CLOTH); glUniform1f(p.u("uFine"), length(d.at + vec3{0, 0, 1.6f * d.height} - eyeNow) < 6.5f && tierNow() > 0 ? 1.f : 0.f); }
        glDrawElements(GL_TRIANGLES, GLsizei(n), b.wide, (void*)(size_t(from) * (b.wide == GL_UNSIGNED_INT ? 4 : 2))); drew(n, shadow, stats); } }
    if (wigs) { Prog& q = shadow ? folk.sh : folk.p; glUseProgram(q.id); bind(0, GL_TEXTURE_2D_ARRAY, folk.alb, q, "uAlb"); bind(1, GL_TEXTURE_2D_ARRAY, folk.nrm, q, "uNrm"); bind(2, GL_TEXTURE_2D, folk.bones, q, "uBones"); bind(3, GL_TEXTURE_2D_ARRAY, folk.face ? folk.face : folk.alb, q, "uFace"); bind(4, GL_TEXTURE_2D_ARRAY, folk.shape ? folk.shape : folk.nrm, q, "uShape");
        for (auto& w : who) { const PersonDraw& d = people[size_t(w.first)]; const Place& s = O.place[d.head - 1]; if (!s.hf[3] || d.capOn) continue; glBindVertexArray(s.hVao); glVertexAttrib4f(6, float(w.first), 0, 0, 1); const uint32_t c = s.hf[w.second + 1] - s.hf[w.second]; glDrawElements(GL_TRIANGLES, GLsizei(c), GL_UNSIGNED_INT, (void*)(size_t(s.hf[w.second]) * 4)); drew(c, shadow, stats); } }
    glEnable(GL_CULL_FACE); glBindVertexArray(0);
}
void Renderer::headsLens() {      // over the lit picture, near by
    static std::vector<int> who; who.clear(); for (int k = 0; k < folk.n; k++) { const PersonDraw& d = people[size_t(k)]; if (!d.headed || d.noHead || length(d.at + vec3{0, 0, 1.6f * d.height} - eyeNow) > 6.5f) continue; const Place& q = O.place[d.head - 1]; const Body& b = q.b[q.b[1].on]; if (b.fvao && b.at[0][4] > b.at[0][3]) who.push_back(k); } if (who.empty()) return;
    std::sort(who.begin(), who.end(), [&](int a, int b) { return length(people[size_t(a)].at - eyeNow) > length(people[size_t(b)].at - eyeNow); }); Prog& p = O.lens; glUseProgram(p.id); glBindFramebuffer(GL_FRAMEBUFFER, fGlass); glViewport(0, 0, rw, rh); glEnable(GL_DEPTH_TEST); glDepthMask(GL_FALSE); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_SRC_ALPHA); glDisable(GL_CULL_FACE); int u = 0; bind(u++, GL_TEXTURE_2D, folk.bones, p, "uBones"); bind(u++, GL_TEXTURE_2D, day.on ? day.tex() : texSky, p, "uSky"); const char* vn[6] = {"uS0", "uB0", "uD0", "uS1", "uB1", "uD1"}; for (int k = 0; k < 6; k++) bind(u++, GL_TEXTURE_3D, vol[k], p, vn[k]);
    for (int k : who) { const PersonDraw& d = people[size_t(k)]; const Place& q = O.place[d.head - 1]; const Body& b = q.b[q.b[1].on]; glBindVertexArray(b.fvao); glUniform1i(p.u("uRow"), k); glUniform3f(p.u("uSwing"), 0, 0, 0); glUniform4f(p.u("uLens"), q.said.lens[0], q.said.lens[1], q.said.lens[2], q.said.lens[3]); const uint32_t n = b.at[0][4] - b.at[0][3]; glDrawElements(GL_TRIANGLES, GLsizei(n), b.wide, (void*)(size_t(b.at[0][3]) * (b.wide == GL_UNSIGNED_INT ? 4 : 2))); drew(n, false, stats); }
    glBindVertexArray(0); glDepthMask(GL_TRUE); glDisable(GL_BLEND); glDisable(GL_DEPTH_TEST); glEnable(GL_CULL_FACE); bound = false;
}
void Renderer::headsSee(const Camera& cam, const vec4 pl[6]) {
    if (!O.ok) return; eyeNow = cam.p; const float k = std::tan(cam.fov * PI / 360) / .52f; int* b = skin.box; b[0] = rw; b[1] = rh; b[2] = b[3] = 0; skin.hair = false; const auto seen = [&](const PersonDraw& d) { const vec3 c = d.at + vec3{0, 0, 1.6f * d.height}; for (int q = 0; q < 6; q++) if (pl[q].x * c.x + pl[q].y * c.y + pl[q].z * c.z + pl[q].w < -.6f * length(vec3{pl[q].x, pl[q].y, pl[q].z})) return false; return true; };
    for (int q = 0; q < folk.n; q++) { const PersonDraw& d = people[size_t(q)]; if (!d.headed || d.noHead || !seen(d)) continue; const vec3 c = d.at + vec3{0, 0, 1.6f * d.height}; if (length(c - cam.p) > 6.5f) continue; skin.hair |= O.place[d.head - 1].b[0].fvao != 0;      // the part of the picture in which light goes under the skin: round these heads and nothing else
        const float* m = d.now.m[PB_HEAD]; const vec3 r = personRestOf(d.build, PB_HEAD) + vec3{.02f, 0, .06f}, l{m[0] * r.x + m[1] * r.y + m[2] * r.z + m[3], m[4] * r.x + m[5] * r.y + m[6] * r.z + m[7], m[8] * r.x + m[9] * r.y + m[10] * r.z + m[11]}; const float ca = std::cos(d.yaw), sa = std::sin(d.yaw); const vec3 at = d.at + vec3{(ca * l.x - sa * l.y) * d.height, (sa * l.x + ca * l.y) * d.height, l.z * d.height};
        float s[4] = {1, 1, -1, -1}; bool behind = false; for (int e = 0; e < 8; e++) { const vec4 h = F.vp * vec4{at.x + (e & 1 ? .24f : -.24f), at.y + (e & 2 ? .24f : -.24f), at.z + (e & 4 ? .26f : -.42f), 1}; if (h.w < .05f) { behind = true; break; } s[0] = std::min(s[0], h.x / h.w); s[1] = std::min(s[1], h.y / h.w); s[2] = std::max(s[2], h.x / h.w); s[3] = std::max(s[3], h.y / h.w); } if (behind) s[0] = s[1] = -1, s[2] = s[3] = 1;
        b[0] = std::min(b[0], int((clampf(s[0], -1, 1) * .5f + .5f) * float(rw))); b[1] = std::min(b[1], int((clampf(s[1], -1, 1) * .5f + .5f) * float(rh))); b[2] = std::max(b[2], std::min(rw, int((clampf(s[2], -1, 1) * .5f + .5f) * float(rw) + 1))); b[3] = std::max(b[3], std::min(rh, int((clampf(s[3], -1, 1) * .5f + .5f) * float(rh) + 1))); }
    skin.near = b[2] > b[0] && b[3] > b[1];
    headsDraw([&](const PersonDraw& d) { if (!seen(d)) return -1; const float z = length(d.at + vec3{0, 0, 1.6f * d.height} - cam.p) * k * gQ.people; return z < NEAR ? 0 : z < MIDDLE ? 1 : 2; }, false);
}
void Renderer::headsCast(const mat4& m, int map) { if (!O.ok) return; for (Prog* p : {&O.sh, &O.hairSh}) glUseProgram(p->id), glUniformMatrix4fv(p->u("uLVP"), 1, 0, m.m); const float r = std::sqrt(m.m[0] * m.m[0] + m.m[4] * m.m[4] + m.m[8] * m.m[8]) + 1; headsDraw([&](const PersonDraw& d) { const vec4 q = m * vec4{d.at.x, d.at.y, d.at.z + 1.6f, 1}; return std::fabs(q.x) < r && std::fabs(q.y) < r ? (map ? 2 : 1) : -1; }, true); }
size_t Renderer::headsBytes() const { size_t n = 0; for (auto& p : O.place) for (auto& b : p.b) n += b.bytes; return n; }
bool headLine(const std::string& l, Renderer& r) {      // in lists of --shots, for the last person named: own FILE [hair:BODY,WHICH] [look:LEFT,UP] [eyeBlinkLeft=1 ...]
    static int place = 0; if (l.rfind("own ", 0) || r.people.empty()) return false; PersonDraw& d = r.people.back(); char w[400]; int n = 0; bool first = true;
    for (const char* c = l.c_str() + 4; sscanf(c, "%399s%n", w, &n) == 1; c += n, first = false) { if (first) { std::vector<uint8_t> f; int b = -1, s = 0; if (const char* q = strstr(l.c_str(), "hair:")) sscanf(q + 5, "%d,%d", &b, &s); if (!readFile(w, f) || !own::give(place, f.data(), f.size(), b < 0 ? -1 : b * 2 + s)) { fprintf(stderr, "not a head: %s\n", w); return true; }
            head::Head h; if (const head::Err e = readMean() ? head::read(O.m, f.data(), f.size(), h, false) : head::NOT_A_HEAD) fprintf(stderr, "%s: %s\n", w, WHY[e]); else { d.head = place + 1; d.hairC = {h.tone[1].x, h.tone[1].y, h.tone[1].z}; d.skin = own::arms(d.build, {h.tone[0].x, h.tone[0].y, h.tone[0].z}); place = (place + 1) % own::PLACES; } }
        else if (!strncmp(w, "hair:", 5)) {} else if (sscanf(w, "look:%f,%f", &d.gaze.x, &d.gaze.y) == 2) {} else if (char* e = strchr(w, '=')) { *e = 0; if (const int k = headShape(w); k >= 0) d.mien[k] = float(atof(e + 1)); else fprintf(stderr, "no expression %s\n", w); } }
    return true;
}
