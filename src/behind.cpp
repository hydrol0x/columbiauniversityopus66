// The depth of the picture, eight times smaller each way (behind.frag: of 64 pixels the farthest), comes back from the card some pictures later, without anybody waiting for it. A box that lies wholly behind it is not drawn in the pictures until the next comes back.
// It errs on the safe side only: the box is asked where it stood in that older picture, with a border of eight pixels; where the eye has gone on since then, or will have until the next picture is here, all that lies so close beside an edge that it may come into sight counts as open; what moves by itself (people, cars, animals) hides
// nothing; and a thing has to be hidden in some pictures one after the other, for between leaves in the wind a gap may open in the next.
#include "behind.h"
#include "birds.h"
#include "dogs.h"
#include "gl.h"
#include "quality.h"
#include "render.h"
#include "switches.h"
#include <algorithm>
#include <cmath>
static const int B = 8, EVERY = 3; static const float OPEN = 1e9f;      // pixels; pictures from one to the next at least
struct Shot { mat4 vp; vec3 eye{0, 0, 0}; float nearZ = .1f, lines = 1; int w = 0, h = 0; std::vector<std::pair<vec3, vec3>> moves; };
static Shot was, sent; static std::vector<float> far_; static uint16_t no = 0; static bool there = false, same = false, waits = false; static float may = 0; static double at = 0, asked = 0; static int frames = 0;
static GLuint tex = 0, fbo = 0, pbo = 0; static int tw = 0, th = 0; 
#ifdef __EMSCRIPTEN__
static const bool OUT = true;      // not in the browser: at the gate it hid next to nothing (2.77 of 2.83 M triangles) and reading the depth back stood for 10 to 110 ms now and then (seen, 1 January 2027)
extern "C" void glGetBufferSubData(GLenum target, GLintptr at, GLsizeiptr size, void* to);      // emscripten has it, its GLES3/gl3.h does not say so
static GLsync fence = nullptr;
static bool back() { GLint v = 0; GLsizei n = 0; if (fence) glGetSynciv(fence, GL_SYNC_STATUS, 1, &n, &v); return v == GLint(GL_SIGNALED); }
#else
static const bool OUT = false;
static bool back() { return frames >= 3; }
#endif
// Where a box lies in the older picture, in its blocks; false: some of it is beside it or before the lens
static bool place(const Shot& s, vec3 lo, vec3 hi, int q[4], float& nearest, bool clip) {
    float x0 = 1e9f, x1 = -1e9f, y0 = 1e9f, y1 = -1e9f, w0 = 1e9f; for (int k = 0; k < 8; k++) { const vec4 c = s.vp * vec4{k & 1 ? hi.x : lo.x, k & 2 ? hi.y : lo.y, k & 4 ? hi.z : lo.z, 1}; if (c.w < .2f) return false; const float v = 1 / c.w; x0 = std::min(x0, c.x * v); x1 = std::max(x1, c.x * v); y0 = std::min(y0, c.y * v); y1 = std::max(y1, c.y * v); w0 = std::min(w0, c.w); }
    if (!clip && (x0 < -1 || x1 > 1 || y0 < -1 || y1 > 1)) return false; const float sx = .5f * float(s.w), sy = .5f * float(s.h); q[0] = std::max(0, int(std::floor((std::max(x0, -1.5f) + 1) * sx)) - 1); q[1] = std::min(s.w - 1, int(std::floor((std::min(x1, 1.5f) + 1) * sx)) + 1); q[2] = std::max(0, int(std::floor((std::max(y0, -1.5f) + 1) * sy)) - 1); q[3] = std::min(s.h - 1, int(std::floor((std::min(y1, 1.5f) + 1) * sy)) + 1); nearest = w0; return q[0] <= q[1] && q[2] <= q[3]; }
bool Behind::on() { return there; } bool Behind::known(const Seen& s) { return s.no == no; }
bool Behind::hides(Seen& s, vec3 lo, vec3 hi) {
    if (!there) return false; if (s.no != no) { int q[4]; float w = 0; bool yes = place(was, lo, hi, q, w, same); w = w * .998f - .05f; for (int j = q[2]; yes && j <= q[3]; j++) { const float* f = &far_[size_t(j) * size_t(was.w)]; for (int i = q[0]; i <= q[1]; i++) if (f[i] >= w) { yes = false; break; } }
        s.runs = yes ? uint8_t(s.no == uint16_t(no - 1) ? std::min(250, s.runs + 1) : 1) : uint8_t(0); s.no = no; } return s.runs >= AGAIN; }
void Behind::look(Renderer& r, const mat4& vp, vec3 eye) {
    static vec3 before{1e9f, 0, 0}; static float speed = 0; static double last = 0; const double now = r.clock; const float step = length(eye - before), dt = float(now - last); before = eye; last = now; speed = dt > 1e-4f && step < 3 ? std::max(speed * .9f, step / dt) : 0; frames++;
    there = false; if (OUT || (tierNow() > 0 && !gHand) || r.accum >= 0 || r.idPass) return;
    if (waits && back()) {
        waits = false; static std::vector<uint8_t> px; px.resize(size_t(sent.w) * size_t(sent.h) * 4); glBindBuffer(GL_PIXEL_PACK_BUFFER, pbo); glGetBufferSubData(GL_PIXEL_PACK_BUFFER, 0, GLsizeiptr(px.size()), px.data()); glBindBuffer(GL_PIXEL_PACK_BUFFER, 0);
        was = sent; at = asked; no++; const int w = was.w, h = was.h; std::vector<float> raw(size_t(w) * size_t(h)); for (size_t k = 0; k < raw.size(); k++) { const float v = (float(px[k * 4]) + float(px[k * 4 + 1]) / 256 + float(px[k * 4 + 2]) / 65536) / 256; raw[k] = v > 0 ? was.nearZ / v : OPEN; }
        for (auto& b : was.moves) { int q[4]; float n; if (!place(was, b.first, b.second, q, n, true)) { if (length((b.first + b.second) * .5f - was.eye) < 4) std::fill(raw.begin(), raw.end(), OPEN); continue; } for (int j = q[2]; j <= q[3]; j++) for (int i = q[0]; i <= q[1]; i++) if (float& z = raw[size_t(j) * size_t(w) + size_t(i)]; z > n * .8f - 1) z = OPEN; }
        may = length(eye - was.eye) + speed * .2f + .02f; far_ = raw; const float by = may * was.lines * .832f / B; for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) { float& z = far_[size_t(j) * size_t(w) + size_t(i)]; const int R = int(by / z); if (!R) continue; if (R > 12) { z = OPEN; continue; } const float edge = z * 1.15f + .3f; for (int y = std::max(0, j - R); y <= std::min(h - 1, j + R) && z < OPEN; y++) for (int x = std::max(0, i - R); x <= std::min(w - 1, i + R); x++) if (raw[size_t(y) * size_t(w) + size_t(x)] > edge) { z = OPEN; break; } }
    }
    there = no && now - at < 1 && length(eye - was.eye) <= may; same = !memcmp(&vp, &was.vp, sizeof vp); }
void Behind::take(Renderer& r, const mat4& vp, vec3 eye) {
    if (OUT || (tierNow() > 0 && !gHand) || r.accum >= 0 || r.idPass || waits || frames < EVERY) return; static Renderer::Prog prog; if (!prog.id) prog = r.build("fs.vert", "behind.frag");
    sent.w = (r.rw + B - 1) / B; sent.h = (r.rh + B - 1) / B; sent.vp = vp; /* the blocks begin at the corner of the picture and may reach beyond its far sides */ for (int c = 0; c < 4; c++) { const float sx = float(r.rw) / float(sent.w * B), sy = float(r.rh) / float(sent.h * B); sent.vp.at(0, c) = vp.at(0, c) * sx + vp.at(3, c) * (sx - 1); sent.vp.at(1, c) = vp.at(1, c) * sy + vp.at(3, c) * (sy - 1); }
    sent.eye = eye; sent.nearZ = r.nearZ; sent.lines = float(r.rh); sent.moves.clear(); auto moves = [&](vec3 p, float a, float z) { sent.moves.push_back({p - vec3{a, a, .2f}, p + vec3{a, a, z}}); }; for (auto& d : r.people) moves(d.at, .8f, 2.2f); for (auto& d : gDogDraws) moves(d.at, .9f, 1); for (auto& p : r.seenList.pick) if (r.world->protos[p.proto].vehicle && r.world->inst[p.proto][p.first].ex[0] & 16) sent.moves.push_back({p.r->lo, p.r->hi});
    if (!tex || tw != sent.w || th != sent.h) { tw = sent.w; th = sent.h; if (!tex) glGenTextures(1, &tex), glGenFramebuffers(1, &fbo), glGenBuffers(1, &pbo); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, tex); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, tw, th, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glBindFramebuffer(GL_FRAMEBUFFER, fbo); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, tex, 0); glBindBuffer(GL_PIXEL_PACK_BUFFER, pbo); glBufferData(GL_PIXEL_PACK_BUFFER, tw * th * 4, nullptr, GL_STREAM_READ); glBindBuffer(GL_PIXEL_PACK_BUFFER, 0); }
    glUseProgram(prog.id); r.bind(0, GL_TEXTURE_2D, r.depth.id, prog, "uDepth"); glUniform1f(prog.u("uEnd"), r.nearZ / 40000); r.pass(prog, fbo, tw, th, true); glBindBuffer(GL_PIXEL_PACK_BUFFER, pbo); glReadPixels(0, 0, tw, th, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); glBindBuffer(GL_PIXEL_PACK_BUFFER, 0); waits = true; frames = 0; asked = r.clock;
#ifdef __EMSCRIPTEN__
    if (fence) glDeleteSync(fence); fence = glFenceSync(GL_SYNC_GPU_COMMANDS_COMPLETE, 0);
#endif
}
void Behind::sift(Renderer& r) {
    if (!there) return; static std::vector<std::vector<Seen>> one, all; const size_t n = r.pg.size(); if (one.size() != n) one.assign(n, {}), all.assign(n, {}); auto& L = r.seenList.pick; static std::vector<Renderer::Pick> to; to.clear();
    for (auto& p : L) {      // what is heavy copy by copy, what is light square by square; what is next to nothing is not worth the question
        const auto& G = r.pg[p.proto]; const uint32_t t = G.count[p.lod] / 3; const size_t g = size_t(p.r - G.r.data()); if (t * p.n < 100) { to.push_back(p); continue; }
        if (p.n > 1) { auto& A = all[p.proto]; if (A.size() != G.r.size()) A.assign(G.r.size(), {}); vec3 lo = p.r->lo, hi = p.r->hi; if (hides(A[g], lo, hi)) continue; } if (t < 60) { to.push_back(p); continue; }
        auto& O = one[p.proto]; const auto& I = r.world->inst[p.proto]; if (O.size() != I.size()) O.assign(I.size(), {});
        for (uint32_t j = p.first, e; j < p.first + p.n; j = e) { e = j + 1; const auto gone = [&](uint32_t c) { return hides(O[c], [&](vec3& lo, vec3& hi) { r.bounds(p.proto, I[c], lo, hi, .6f); }); }; if (gone(j)) continue; while (e < p.first + p.n && !gone(e)) e++; Renderer::Pick q = p; q.first = j; q.n = e - j; to.push_back(q); if (e < p.first + p.n) e++; } }
    L.swap(to); }
