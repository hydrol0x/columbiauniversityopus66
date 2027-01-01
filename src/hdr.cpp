// The picture with highlights above paper white: the switch, the curve's knee, the way from the renderer's context to the floating-point one, and the tests. See docs/HDR.md.
#include "hdr.h"
#include "render.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include "stb_image_write.h"
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
static bool gAsk = false, gOpen = false, gBad = false, gNone = false /* the screen has none, or not now */, gTell = false, gDrawn = false; static float gLimit = 6, gPeak = 1, gWait = 0, gSince = 0; static HdrScreen gScreen; static std::string gWhy;
static GLuint gTex = 0, gFbo = 0, gProg = 0, gVao = 0; static int gW = 0, gH = 0; static bool gProved = false;
static bool linearWay() { static const bool l = getenv("HDRLINEAR") != nullptr; return l; }      // the other way to tell macOS what the numbers mean (docs/HDR.md), should the first look wrong

// ---- the curve ----------------------------------------------------------------------
// Where the camera's curve is left (post.frag). Its upper end presses all bright things together under paper white, because an ordinary screen ends there. With room above, they need not be pressed: from the knee on, light
// grows as steeply as the curve arrives (no edge shows), then steeper, then flattens towards the brightest that the screen has. Under an open sky and at night (lift 1) the knee lies at half of paper white, just under
// stone in the sun, and everything darker than that stays exactly as it is. By day under a closed deck (lift 0) the curve is kept up to paper white itself and left gently: a whole white sky must not blind.
HdrKnee hdrKnee(float slope, float half, float shoulder, float peak, float lift) {
    static const float want = getenv("HDRKNEE") ? float(atof(getenv("HDRKNEE"))) : .5f, more = getenv("HDRLIFT") ? float(atof(getenv("HDRLIFT"))) : 2.2f;
    auto v = [&](float c) { const float y = std::pow(c / .18f, slope); return y * (1 + shoulder * y * y * y) / (y + half); }; auto light = [&](float c) { return std::pow((std::min(v(c), 1.f) + .055f) / 1.055f, 2.4f); };
    const float to = mixf(1, want, lift); float lo = .18f, hi = 2.6f; if (light(hi) >= to) for (int k = 0; k < 40; k++) { const float m = (lo + hi) / 2; (light(m) < to ? lo : hi) = m; } else lo = hi;
    HdrKnee K; K.at = lo; K.light = light(lo); const float a = lo * .995f; K.steep = std::min((K.light - light(a)) / (lo - a) * lo / K.light, mixf(.42f, 9, lift)); K.peak = std::max(peak, K.light * 1.02f); K.lift = lift * more; return K;
}

// ---- the switch ---------------------------------------------------------------------
void hdrAsk(bool on) { if (on != gAsk) { gAsk = on; gTell = true; gBad = gNone = false; gWait = 0; gSince = 0; gDrawn = false; } }
bool hdrAsked() { return gAsk; }
bool hdrShown() { return gOpen && gAsk; }
float hdrPeak() { return gAsk && gFbo && !gBad ? gPeak : 1; }
void hdrSetLimit(float m) { gLimit = std::max(1.5f, std::min(8.f, m)); }
float hdrLimit() { return gLimit; }
std::string hdrStatus() {
    if (!gAsk) return "HDR off"; if (gBad) return "HDR: " + gWhy; if (!gOpen) return "HDR"; char b[96]; snprintf(b, sizeof b, "HDR on: highlights up to %.1f times paper white", gPeak); return b;
}
bool hdrNews(std::string& line) { if (!gTell || (gAsk && !gOpen && !gBad) || (gOpen && gSince < 1.5f)) return false; gTell = false; line = hdrStatus(); fprintf(stderr, "%s\n", line.c_str()); return true; }
static void fail(const std::string& why) { gBad = true; gWhy = why; fprintf(stderr, "HDR: %s; the picture stays as it was\n", why.c_str()); }
static void drop() { if (gFbo) { glDeleteFramebuffers(1, &gFbo); glDeleteTextures(1, &gTex); gFbo = gTex = 0; } gW = gH = 0; }

// HDRTRY=90: a test without hands: the switch is thrown every 90 frames, the window changes its size on the way, and the time per frame is told for each stretch.
static void rehearse(GLFWwindow* w, int W, int H) {
    static const int n = getenv("HDRTRY") ? std::max(20, atoi(getenv("HDRTRY"))) : 0; if (!n) return; static int k = 0, part = 0; static double t0 = 0; if (k == 0) glfwSwapInterval(0); if (k == 10) { glFinish(); t0 = glfwGetTime(); } if (++k < n) return;
    glFinish(); printf("%d x %d, %s: %.3f ms a frame, GL error %x\n", W, H, hdrShown() ? hdrStatus().c_str() : "ordinary picture", (glfwGetTime() - t0) * 1000 / (n - 10), glGetError()); fflush(stdout); k = 0; part++; if (part == 4) glfwSetWindowSize(w, W * 3 / 4, H * 3 / 4); if (part == 8) glfwSetWindowShouldClose(w, 1); if (part != 4) hdrAsk(!hdrAsked());
}
GLuint hdrBegin(GLFWwindow* w, int W, int H, float dt) {
    rehearse(w, W, H);
    if (!gAsk || (gBad && !gNone)) return 0; gWait -= dt; if (gOpen) gSince += dt;
    if (gWait <= 0) { gWait = 1; gScreen = hdrsys::screen(w); const bool none = gScreen.most < 1.05; if (none && !gNone) fail(gScreen.why); if (!none && gNone) gBad = false; gNone = none; }      // the window may be moved to another screen and back
    if (gBad) return 0;
    // The system gives the room for highlights only once a picture asks for it, and then little by little: until it does, the picture reaches a little above white.
    const float want = std::min(gLimit, std::max(float(gScreen.now), std::min(float(gScreen.most), 1.3f))); gPeak = gOpen ? gPeak + (want - gPeak) * (1 - std::exp(-dt * 1.8f)) : std::min(want, 1.3f);
    if (W != gW || H != gH || !gFbo) {
        drop(); gW = W; gH = H; glGenTextures(1, &gTex); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, gTex); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA16F, W, H, 0, GL_RGBA, GL_HALF_FLOAT, nullptr); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, 0);
        glGenFramebuffers(1, &gFbo); glBindFramebuffer(GL_FRAMEBUFFER, gFbo); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, gTex, 0); const bool ok = glCheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE; glBindFramebuffer(GL_FRAMEBUFFER, 0); if (!ok) { drop(); fail("no floating-point picture"); return 0; }
    }
    gDrawn = true; return gFbo;
}

// ---- on to the screen ---------------------------------------------------------------
// The floating-point context shares textures with the renderer's, but neither vertex arrays nor framebuffers, so it has a small program of its own.
static GLuint compile() {
    const char* vs = "void main() { gl_Position = vec4(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1., 1., 1.); }\n";
    const char* fs = "layout(location = 0) out vec4 o; uniform sampler2D uTex; uniform int uLinear;\nvoid main() { vec3 c = texelFetch(uTex, ivec2(gl_FragCoord.xy), 0).rgb; if (uLinear > 0) c = mix(c / 12.92, pow((c + .055) / 1.055, vec3(2.4)), step(.04045, c)); o = vec4(c, 1.); }\n";
    GLuint p = glCreateProgram(); for (int k = 0; k < 2; k++) { const char* t[2] = {GLSL_HEADER, k ? fs : vs}; GLuint s = glCreateShader(k ? GL_FRAGMENT_SHADER : GL_VERTEX_SHADER); glShaderSource(s, 2, t, nullptr); glCompileShader(s); glAttachShader(p, s); glDeleteShader(s); } glLinkProgram(p); GLint ok = 0; glGetProgramiv(p, GL_LINK_STATUS, &ok); return ok ? p : 0;
}
// The first picture is checked before it is shown: does the new surface keep numbers above 1, and does the picture arrive in it whole?
static bool proven(int W, int H, std::string& why) {
    for (int k = 0; k < 64 && glGetError(); k++) {} glClearColor(2.5f, .5f, 0, 1); glClear(GL_COLOR_BUFFER_BIT); glClearColor(0, 0, 0, 0); float q[4] = {0, 0, 0, 0}; glReadPixels(W / 2, H / 2, 1, 1, GL_RGBA, GL_FLOAT, q); if (std::fabs(q[0] - 2.5f) > .02f || std::fabs(q[1] - .5f) > .01f) { why = "the window's surface does not keep numbers above 1"; return false; }
    if (!gProg) gProg = compile(); if (!gVao) glGenVertexArrays(1, &gVao); if (!gProg || !gVao || glGetError()) { why = "the second context does not draw"; return false; } return true;
}
static void draw(int W, int H, GLuint tex, bool linear) { glDisable(GL_BLEND); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDisable(GL_SCISSOR_TEST); glViewport(0, 0, W, H); glUseProgram(gProg); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, tex); glUniform1i(glGetUniformLocation(gProg, "uTex"), 0); glUniform1i(glGetUniformLocation(gProg, "uLinear"), linear); glBindVertexArray(gVao); glDrawArrays(GL_TRIANGLES, 0, 3); }
static void forget() { gProg = gVao = 0; gProved = false; }      // they go with their context
// sixteen places of the picture, as made and as it stands in the window
static bool arrived(int W, int H, const float* src, bool linear) { for (int k = 0; k < 16; k++) { float q[4]; glReadPixels(W * (2 * (k % 4) + 1) / 8, H * (2 * (k / 4) + 1) / 8, 1, 1, GL_RGBA, GL_FLOAT, q); for (int i = 0; i < 3; i++) { float s = src[k * 4 + i]; if (linear) s = s > .04045f ? std::pow((s + .055f) / 1.055f, 2.4f) : s / 12.92f; if (!(std::fabs(q[i] - s) < .02f + .02f * s)) return false; } } return glGetError() == 0; }
void hdrShow(GLFWwindow* w) {
    if (!gDrawn || !gFbo || gBad || !gAsk) { glfwSwapBuffers(w); if (gOpen && (!gAsk || gBad)) { hdrsys::close(w); gOpen = false; forget(); } if (gFbo && (!gAsk || gBad)) drop(); return; }      // the ordinary picture is in place before the other one is taken away
    gDrawn = false; std::string why; const bool first = !gProved; float src[64];
    if (first) { glBindFramebuffer(GL_FRAMEBUFFER, gFbo); for (int k = 0; k < 16; k++) glReadPixels(gW * (2 * (k % 4) + 1) / 8, gH * (2 * (k / 4) + 1) / 8, 1, 1, GL_RGBA, GL_FLOAT, src + k * 4); }
    glBindFramebuffer(GL_FRAMEBUFFER, 0); if (!gOpen) { if (!hdrsys::open(w, linearWay(), why)) { fail(why); drop(); return; } gOpen = true; gSince = 0; }
    glFlush(); bool ok = hdrsys::enter(w, gW, gH); if (!ok) why = "the second context is gone";
    if (ok && first) ok = proven(gW, gH, why); if (ok) draw(gW, gH, gTex, linearWay()); if (ok && first) { ok = arrived(gW, gH, src, linearWay()); if (!ok) why = "the picture does not reach the window"; gProved = ok; }
    hdrsys::leave(w, ok); if (!ok) { hdrsys::close(w); gOpen = false; forget(); fail(why); drop(); }
}

// ---- tests --------------------------------------------------------------------------
// Light from the encoded numbers; false colours by multiples of paper white: grey below 1, then blue, cyan, green, yellow, orange, red, white.
static void dump(const std::string& out, int W, int H, float peak) {
    std::vector<float> t(size_t(W) * H * 4), l(size_t(W) * H * 3); glReadPixels(0, 0, W, H, GL_RGBA, GL_FLOAT, t.data()); std::vector<uint8_t> m(l.size()); static const float st[7] = {1, 1.25f, 1.6f, 2, 3, 4, 5.5f}; static const uint8_t col[7][3] = {{40, 70, 200}, {40, 190, 210}, {60, 200, 70}, {240, 225, 60}, {250, 140, 30}, {230, 30, 30}, {255, 255, 255}}; double over = 0, sum = 0, most = 0;
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { const float* q = &t[(size_t(H - 1 - y) * W + x) * 4]; float* d = &l[(size_t(y) * W + x) * 3]; for (int i = 0; i < 3; i++) d[i] = q[i] > .04045f ? std::pow((q[i] + .055f) / 1.055f, 2.4f) : q[i] / 12.92f; const float b = std::max(d[0], std::max(d[1], d[2])), Y = .2126f * d[0] + .7152f * d[1] + .0722f * d[2]; sum += Y; most = std::max(most, double(b)); over += b > 1; uint8_t* p = &m[(size_t(y) * W + x) * 3]; int k = -1; while (k < 6 && b > st[k + 1]) k++; for (int i = 0; i < 3; i++) p[i] = k < 0 ? uint8_t(std::min(1.f, .2126f * q[0] + .7152f * q[1] + .0722f * q[2]) * 200) : col[k][i]; }
    stbi_write_hdr((out + ".hdr").c_str(), W, H, 3, l.data()); stbi_write_jpg((out + "_map.jpg").c_str(), W, H, 3, m.data(), 92); printf("%s: peak %.1f; above paper white %.2f %% of the picture; mean light %.3f, brightest %.2f times paper white\n", out.c_str(), peak, 100 * over / (double(W) * H), sum / (double(W) * H), most); fflush(stdout);
}

void hdrTest(Renderer& r, const Camera& cam, const std::string& out) {
    const int W = r.W, H = r.H; const size_t n = size_t(W) * H * 4; std::vector<float> peaks{0}; for (const char* p = getenv("HDRSHOT"); p && *p; p = strchr(p, ',') ? strchr(p, ',') + 1 : "") peaks.push_back(float(atof(p)));
    std::vector<GLuint> t(peaks.size()), f(t.size()); glGenTextures(int(t.size()), t.data()); glGenFramebuffers(int(f.size()), f.data()); for (size_t k = 0; k < t.size(); k++) { glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, t[k]); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32F, W, H, 0, GL_RGBA, GL_FLOAT, nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, 0); glBindFramebuffer(GL_FRAMEBUFFER, f[k]); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t[k], 0); r.hdrToo.push_back({peaks[k], f[k]}); }
    r.frame(cam, .016f, 0); r.hdrToo.clear(); std::vector<float> a(n), b(n);
    for (size_t k = 0; k < t.size(); k++) { glBindFramebuffer(GL_FRAMEBUFFER, f[k]); if (!k) { glReadPixels(0, 0, W, H, GL_RGBA, GL_FLOAT, a.data()); continue; } char s[16]; snprintf(s, sizeof s, "_%.1f", peaks[k]); dump(out + s, W, H, peaks[k]); glReadPixels(0, 0, W, H, GL_RGBA, GL_FLOAT, b.data());
        double d = 0, jump = 0, drop = 0; size_t under = 0, changed = 0; for (size_t i = 0; i < n; i += 4) { const float m = std::max(a[i], std::max(a[i + 1], a[i + 2])), M = std::max(b[i], std::max(b[i + 1], b[i + 2])); if (m < 1 && M < 1) { float e = 0; for (int c = 0; c < 3; c++) e = std::max(e, std::fabs(a[i + c] - b[i + c])); under++; changed += e > .5f / 255; d = std::max(d, double(e)); } if (m < .995f) jump = std::max(jump, double(M - m)); drop = std::max(drop, double(m - M)); }
        printf("   against the ordinary picture: %.1f %% of the pixels are below white in both, %.3f %% of those differ by more than half a step of 8 bits (at most %.1f steps); largest rise of any pixel that was not white before: %.1f steps, largest fall of any: %.1f\n", 100. * under / (W * H), 100. * changed / std::max<size_t>(1, under), d * 255, jump * 255, drop * 255); }
    glBindFramebuffer(GL_FRAMEBUFFER, 0); glDeleteFramebuffers(int(f.size()), f.data()); glDeleteTextures(int(t.size()), t.data());
}

// morningside --hdr-info: what the screens say, and for some seconds a picture in which anybody can see whether light above white arrives.
int hdrInfo() {
    if (!glfwInit()) { printf("could not start the window system\n"); return 1; } glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 4); glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 1); glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE); glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, 1); glfwWindowHint(GLFW_DEPTH_BITS, 0); glfwWindowHint(GLFW_STENCIL_BITS, 0);
    GLFWwindow* w = glfwCreateWindow(960, 540, "Columbia University: test of the screen (about 12 seconds)", nullptr, nullptr); if (!w) { printf("no OpenGL 4.1 context\n"); return 1; } glfwMakeContextCurrent(w); if (!glLoad((void* (*)(const char*))glfwGetProcAddress)) return 1; glfwSwapInterval(1);
    printf("---- morningside --hdr-info: please copy everything from here ----\nGLFW %s\nOpenGL %s, %s\n%s\n", glfwGetVersionString(), glGetString(GL_VERSION), glGetString(GL_RENDERER), hdrsys::describe(w).c_str());
    for (int way = 0; way < 2; way++) { const char* name = way ? "B, light in extended linear Display P3" : "A, the window's own colours"; int W = 0, H = 0; glfwPollEvents(); glfwGetFramebufferSize(w, &W, &H); std::string why; glBindFramebuffer(GL_FRAMEBUFFER, 0); glfwSwapBuffers(w); if (!hdrsys::open(w, way, why)) { printf("way %s: not possible, %s\n", name, why.c_str()); continue; }
        bool ok = hdrsys::enter(w, W, H) && proven(W, H, why); printf("way %s: %s\n", name, ok ? "the surface keeps numbers above 1" : why.c_str()); GLuint t = 0; double t0 = glfwGetTime(), said = -1;
        if (ok) glGenTextures(1, &t); int tw = 0, th = 0;
        while (ok && glfwGetTime() - t0 < 6 && !glfwWindowShouldClose(w)) {
            if (tw != W || th != H) {      // four fields on grey, numbers as in the picture of the campus: paper white, 1.5, 2.5 and 4 times as bright; under them a ramp from black to 4 times white
                tw = W; th = H; std::vector<float> p(size_t(W) * H * 4, 1); auto enc = [](float l) { return l > .0031308f ? 1.055f * std::pow(l, 1 / 2.4f) - .055f : l * 12.92f; }; static const float lit[4] = {1, 1.5f, 2.5f, 4};
                for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { const float u = (x + .5f) / W, v = (y + .5f) / H; float l = .18f; const int k = int(u * 4); if (v > .35f && v < .85f && std::fabs(u * 4 - k - .5f) < .36f) l = lit[k]; if (v > .08f && v < .22f) l = u * 4; float* q = &p[(size_t(y) * W + x) * 4]; q[0] = q[1] = q[2] = enc(l); }
                glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA16F, W, H, 0, GL_RGBA, GL_FLOAT, p.data()); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, 0); }
            draw(W, H, t, way); hdrsys::leave(w, true); glfwPollEvents(); const double now = glfwGetTime() - t0; if (now - said >= 1) { said = now; const HdrScreen s = hdrsys::screen(w); printf("   after %.0f s: room for highlights %.2f times paper white (at most %.2f)\n", now, s.now, s.most); fflush(stdout); }
            glfwGetFramebufferSize(w, &W, &H); if (W < 8 || H < 8 || !hdrsys::enter(w, W, H)) { ok = false; break; } }
        hdrsys::leave(w, false); hdrsys::close(w); forget(); }
    printf("Look at the window: four squares. If the second, third and fourth are each brighter than the first, HDR works in that way (first A for six seconds, then B). If all four look the same white, it does not.\nThe left square and the grey should look the same in A and in B.\n---- to here ----\n"); glfwDestroyWindow(w); glfwTerminate(); return 0;
}

#ifndef HDR_MAC
// No other system of ours offers this through GLFW: HDR cannot be switched on. HDRFAKE=3 pretends a screen three times as bright as white, for trying the code (into a floating-point picture that nobody sees).
namespace hdrsys {
static GLFWwindow* fake = nullptr; static double most() { static const double m = getenv("HDRFAKE") ? atof(getenv("HDRFAKE")) : 1; return m; }
HdrScreen screen(GLFWwindow*) { HdrScreen s; s.name = "screen"; s.why = "only on a Mac whose screen can show it"; s.most = most(); s.now = fake ? most() : 1; return s; }
bool open(GLFWwindow* w, bool, std::string& why) {
    if (most() <= 1) { why = "only on macOS"; return false; } int W, H; glfwGetFramebufferSize(w, &W, &H); glfwWindowHint(GLFW_VISIBLE, 0); fake = glfwCreateWindow(W, H, "", nullptr, w); if (!fake) { why = "no second context"; return false; }
    glfwMakeContextCurrent(fake); GLuint t, f; glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA16F, W, H, 0, GL_RGBA, GL_HALF_FLOAT, nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, 0); glGenFramebuffers(1, &f); glBindFramebuffer(GL_FRAMEBUFFER, f); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t, 0); glfwMakeContextCurrent(w); return true;
}
void close(GLFWwindow* w) { if (fake) glfwDestroyWindow(fake); fake = nullptr; glfwMakeContextCurrent(w); }
bool enter(GLFWwindow*, int, int) { if (!fake) return false; glfwMakeContextCurrent(fake); return true; }
void leave(GLFWwindow* w, bool) { glfwMakeContextCurrent(w); }
std::string describe(GLFWwindow*) { return "HDR is only made for macOS; here the ordinary picture is all there is."; }
}
#endif
