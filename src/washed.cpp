#include "washed.h"
#include "gl.h"
#include "meter.h"
#include "moment.h"
#include "render.h"
#include <array>
#include <cstring>
unsigned artProgram(Renderer& R, const char* v, const char* f, const char* d);      // dogbody.cpp
struct WashArt {      // what of the renderer is needed here
    static unsigned g(Renderer& r, int k) { return k == 0 ? r.g0.id : k == 1 ? r.g1.id : k == 2 ? r.g2.id : r.depth.id; } static int w(Renderer& r) { return r.rw; } static int h(Renderer& r) { return r.rh; } static unsigned vao(Renderer& r) { return r.vaoE; }
};
namespace washed {
namespace {
constexpr float SIDE = 2; constexpr int PX = 512, MOST = 64; const vec3 OFF{.37f, .61f, .113f};      // the cubes stand a little off the whole metres, where walls like to be
struct Tile { int c[3]; int face; GLuint tex = 0, fbo = 0; float dry = 0 /* seconds since it was dried last */, wetFor = 0; bool stale = false; uint32_t used = 0; float rained = 0 /* seconds of full rain since it last took some chalk */; bool chalked = false; };
struct Stroke { vec3 a, b, n; float r, clean, wet, much; int colour; };
struct State { std::vector<Tile> t; std::vector<Stroke> q; GLuint copy[2] = {0, 0}, fCopy[2] = {0, 0}, fOut = 0, pPaint = 0, pDraw = 0; int w = 0, h = 0; unsigned g[2] = {0, 0}; uint32_t clock = 0; size_t turn = 0; } S;
int faceOf(vec3 n) { const vec3 a{std::fabs(n.x), std::fabs(n.y), std::fabs(n.z)}; return a.z >= a.x && a.z >= a.y ? (n.z > 0 ? 4 : 5) : a.x >= a.y ? (n.x > 0 ? 0 : 1) : (n.y > 0 ? 2 : 3); }
vec2 flat(vec3 p, int face) { return face < 2 ? vec2{p.y, p.z} : face < 4 ? vec2{p.x, p.z} : vec2{p.x, p.y}; }
Tile* tile(const int c[3], int face) {
    for (auto& t : S.t) if (t.face == face && !memcmp(t.c, c, sizeof t.c)) { t.used = S.clock; return &t; }
    Tile n{}; if (int(S.t.size()) >= MOST) { size_t k = 0; for (size_t i = 1; i < S.t.size(); i++) if (S.t[i].used < S.t[k].used) k = i; n = S.t[k]; S.t.erase(S.t.begin() + long(k)); }      // the one that nobody has worked on for longest
    else { glGenTextures(1, &n.tex); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, n.tex); int lv = 0; for (int s = PX; s > 0; s /= 2, lv++) glTexImage2D(GL_TEXTURE_2D, lv, GL_RGBA8, s, s, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); glGenFramebuffers(1, &n.fbo); glBindFramebuffer(GL_FRAMEBUFFER, n.fbo); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, n.tex, 0); }
    memcpy(n.c, c, sizeof n.c); n.face = face; n.dry = n.wetFor = n.rained = 0; n.chalked = false; n.stale = true; n.used = S.clock; glBindFramebuffer(GL_FRAMEBUFFER, n.fbo); glViewport(0, 0, PX, PX); glClearColor(0, 0, 0, 0); glClear(GL_COLOR_BUFFER_BIT); S.t.push_back(n); return &S.t.back();
}
void paint(const Stroke& s) {
    const int f = faceOf(s.n), deep = f / 2; const float wide = s.r * 1.5f + .01f; const vec3 lo{std::min(s.a.x, s.b.x) - OFF.x, std::min(s.a.y, s.b.y) - OFF.y, std::min(s.a.z, s.b.z) - OFF.z}, hi{std::max(s.a.x, s.b.x) - OFF.x, std::max(s.a.y, s.b.y) - OFF.y, std::max(s.a.z, s.b.z) - OFF.z}; int a[3], b[3]; const float L[3] = {lo.x, lo.y, lo.z}, H[3] = {hi.x, hi.y, hi.z}; for (int k = 0; k < 3; k++) { const float e = k == deep ? .03f : wide; a[k] = int(std::floor((L[k] - e) / SIDE)); b[k] = int(std::floor((H[k] + e) / SIDE)); } if ((b[0] - a[0] + 1) * (b[1] - a[1] + 1) * (b[2] - a[2] + 1) > 12) return;
    const auto u = [](const char* n) { return glGetUniformLocation(S.pPaint, n); };
    for (int x = a[0]; x <= b[0]; x++) for (int y = a[1]; y <= b[1]; y++) for (int z = a[2]; z <= b[2]; z++) {
        const int c[3] = {x, y, z}; Tile& t = *tile(c, f); const vec3 o = OFF + vec3{x * SIDE, y * SIDE, z * SIDE}; const vec2 p = flat(s.a - o, f), q = flat(s.b - o, f); const float k = PX / SIDE; const int x0 = std::max(0, int((std::min(p.x, q.x) - wide) * k)), y0 = std::max(0, int((std::min(p.y, q.y) - wide) * k)), x1 = std::min(PX, int((std::max(p.x, q.x) + wide) * k) + 2), y1 = std::min(PX, int((std::max(p.y, q.y) + wide) * k) + 2); if (x1 <= x0 || y1 <= y0) continue;
        glUseProgram(S.pPaint); glBindFramebuffer(GL_FRAMEBUFFER, t.fbo); glViewport(0, 0, PX, PX); glEnable(GL_SCISSOR_TEST); glScissor(x0, y0, x1 - x0, y1 - y0); glEnable(GL_BLEND); glUniform4f(u("uLine"), p.x, p.y, q.x, q.y); const vec2 far = flat(o, f); glUniform4f(u("uHow"), s.r, SIDE / PX, std::fmod(far.x, 64.f), std::fmod(far.y, 64.f)); glBlendFunc(GL_ONE, GL_ONE);
        if (s.much > 0) { t.chalked = true; glUniform4f(u("uWhat"), 0, 0, s.much, (s.colour + .5f) / 8); glBlendEquation(GL_MAX); glColorMask(0, 0, 1, 0); glDrawArrays(GL_TRIANGLES, 0, 3); glColorMask(0, 0, 0, 1); glDisable(GL_BLEND); glUniform1f(u("uSwap"), 1); glDrawArrays(GL_TRIANGLES, 0, 3); glUniform1f(u("uSwap"), 0); }
        else { glUniform4f(u("uWhat"), s.clean, s.wet, 0, 0); glBlendEquation(GL_MAX); glColorMask(1, 1, 0, 0); glDrawArrays(GL_TRIANGLES, 0, 3); if (s.clean > 0) { glUniform1f(u("uSwap"), 2); glBlendEquation(GL_MIN); glColorMask(0, 0, 1, 0); glDrawArrays(GL_TRIANGLES, 0, 3); glUniform1f(u("uSwap"), 0); } if (s.wet > 0) { if (t.wetFor <= 0) t.dry = 0; t.wetFor = 90; } }
        glBlendEquation(GL_FUNC_ADD); glDisable(GL_BLEND); glDisable(GL_SCISSOR_TEST); glColorMask(1, 1, 1, 1); t.stale = true; gMeter.draws++; }
}
void dry(Tile& t) {      // water goes away evenly, a film in a good minute
    const float n = std::floor(t.dry * 255 / 75); if (n < 1) return; t.dry -= n * 75 / 255; glUseProgram(S.pPaint); const auto u = [](const char* q) { return glGetUniformLocation(S.pPaint, q); }; glBindFramebuffer(GL_FRAMEBUFFER, t.fbo); glViewport(0, 0, PX, PX); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE); glBlendEquation(GL_FUNC_REVERSE_SUBTRACT); glUniform4f(u("uWhat"), 0, std::min(1.f, n / 255), 0, 0); glUniform1f(u("uSwap"), 3); glDrawArrays(GL_TRIANGLES, 0, 3); glUniform1f(u("uSwap"), 0); glBlendEquation(GL_FUNC_ADD); glDisable(GL_BLEND); t.stale = true;
}
void rainedOn(Tile& t) {      // rain takes chalk away, a shower in some five minutes; the undersides of things stay dry
    const float n = std::floor(t.rained * 255 / 300); if (n < 1) return; t.rained -= n * 300 / 255; glUseProgram(S.pPaint); const auto u = [](const char* q) { return glGetUniformLocation(S.pPaint, q); }; glBindFramebuffer(GL_FRAMEBUFFER, t.fbo); glViewport(0, 0, PX, PX); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE); glBlendEquation(GL_FUNC_REVERSE_SUBTRACT); glColorMask(0, 0, 1, 0); glUniform4f(u("uWhat"), 0, 0, std::min(1.f, n / 255), 0); glUniform1f(u("uSwap"), 3); glDrawArrays(GL_TRIANGLES, 0, 3); glUniform1f(u("uSwap"), 0); glColorMask(1, 1, 1, 1); glBlendEquation(GL_FUNC_ADD); glDisable(GL_BLEND); t.stale = true;
}
}
void wash(vec3 a, vec3 b, vec3 n, float r, float clean, float wet) { if (S.q.size() < 4000) S.q.push_back({a, b, n, r, clean, wet, 0, 0}); }
void chalk(vec3 a, vec3 b, vec3 n, float r, float much, int colour) { if (S.q.size() < 4000) S.q.push_back({a, b, n, r, 0, 0, much, colour & 7}); }
void forget() { S.q.clear(); for (auto& t : S.t) { glDeleteTextures(1, &t.tex); glDeleteFramebuffers(1, &t.fbo); } S.t.clear(); }
int tiles() { return int(S.t.size()); }
void draw(Renderer& r, const Camera& cam, float dt) {
    if (S.q.empty() && S.t.empty()) return; S.clock++; if (!S.pPaint) { S.pPaint = artProgram(r, "fs.vert", "washing.frag", ""); S.pDraw = artProgram(r, "washed.vert", "washed.frag", ""); } glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glBindVertexArray(WashArt::vao(r));
    for (auto& s : S.q) paint(s); S.q.clear(); for (auto& t : S.t) { if (t.wetFor > 0) { t.wetFor -= dt; t.dry += dt; } if (t.chalked && t.face != 5) t.rained += dt * std::min(1.f, weatherNow().rain / 6) * (t.face == 4 ? 1.f : .35f); } if (!S.t.empty()) for (int k = 0; k < 2; k++) { Tile& t = S.t[S.turn++ % S.t.size()]; if (t.wetFor > 0) dry(t); if (t.chalked) rainedOn(t); }      // two of them a picture
    const int w = WashArt::w(r), h = WashArt::h(r); const unsigned g[2] = {WashArt::g(r, 0), WashArt::g(r, 1)}; std::vector<const Tile*> show; for (auto& t : S.t) { if (t.stale) { glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, t.tex); glGenerateMipmap(GL_TEXTURE_2D); t.stale = false; } const vec3 m = OFF + vec3{(t.c[0] + .5f) * SIDE, (t.c[1] + .5f) * SIDE, (t.c[2] + .5f) * SIDE}, d = m - cam.p; const vec3 f{std::cos(cam.yaw) * std::cos(cam.pitch), std::sin(cam.yaw) * std::cos(cam.pitch), std::sin(cam.pitch)}; if (dot(d, f) > -1.8f && length(d) < 160) show.push_back(&t); }
    if (show.empty()) { glEnable(GL_DEPTH_TEST); return; }
    if (S.w != w || S.h != h) { if (S.copy[0]) { glDeleteTextures(2, S.copy); glDeleteFramebuffers(2, S.fCopy); } glGenTextures(2, S.copy); glGenFramebuffers(2, S.fCopy); glActiveTexture(GL_TEXTURE0); for (int k = 0; k < 2; k++) { glBindTexture(GL_TEXTURE_2D, S.copy[k]); if (k) glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB10_A2, w, h, 0, GL_RGBA, GL_UNSIGNED_INT_2_10_10_10_REV, nullptr); else glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); for (GLenum e : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, e, GL_NEAREST); glBindFramebuffer(GL_FRAMEBUFFER, S.fCopy[k]); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, S.copy[k], 0); } S.w = w; S.h = h; }
    static GLuint from[2] = {0, 0}; if (S.g[0] != g[0] || S.g[1] != g[1] || !S.fOut) { if (!S.fOut) { glGenFramebuffers(1, &S.fOut); glGenFramebuffers(2, from); } for (int k = 0; k < 2; k++) { glBindFramebuffer(GL_FRAMEBUFFER, from[k]); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, g[k], 0); } glBindFramebuffer(GL_FRAMEBUFFER, S.fOut); for (int k = 0; k < 2; k++) glFramebufferTexture2D(GL_FRAMEBUFFER, GLenum(GL_COLOR_ATTACHMENT0 + k), GL_TEXTURE_2D, g[k], 0); const GLenum b[2] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT0 + 1}; glDrawBuffers(2, b); S.g[0] = g[0]; S.g[1] = g[1]; }
    for (int k = 0; k < 2; k++) { glBindFramebuffer(GL_READ_FRAMEBUFFER, from[k]); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, S.fCopy[k]); glBlitFramebuffer(0, 0, w, h, 0, 0, w, h, GL_COLOR_BUFFER_BIT, GL_NEAREST); }
    glBindFramebuffer(GL_FRAMEBUFFER, S.fOut); glViewport(0, 0, w, h); glUseProgram(S.pDraw); const auto u = [](const char* n) { return glGetUniformLocation(S.pDraw, n); }; const GLuint in[4] = {S.copy[0], S.copy[1], WashArt::g(r, 2), WashArt::g(r, 3)}; static const char* N[4] = {"uG0", "uG1", "uG2", "uDepth"}; for (int k = 0; k < 4; k++) { glActiveTexture(GLenum(GL_TEXTURE0 + k)); glBindTexture(GL_TEXTURE_2D, in[k]); glUniform1i(u(N[k]), k); } glUniform1i(u("uTile"), 4); glActiveTexture(GL_TEXTURE4); glEnable(GL_CULL_FACE); glCullFace(GL_FRONT);      // the far sides of each cube: they are there also when one stands inside it
    for (auto* t : show) { glBindTexture(GL_TEXTURE_2D, t->tex); glUniform4f(u("uCell"), OFF.x + t->c[0] * SIDE, OFF.y + t->c[1] * SIDE, OFF.z + t->c[2] * SIDE, SIDE); glUniform1i(u("uFace"), t->face); glDrawArrays(GL_TRIANGLES, 0, 36); gMeter.draws++; }
    glCullFace(GL_BACK); glDisable(GL_CULL_FACE); glActiveTexture(GL_TEXTURE0); glEnable(GL_DEPTH_TEST);
}
}
