// The start as the player sees it. The world is made anew at every start, and that takes a while. Until the first frame of the walk stands, the window shows a picture of the place, drawn by this program, with a line that says what
// is being done. The rules behind it:
//   - Everything that has to do with the window, and all OpenGL, stays on the first thread: macOS wants it so for the window, and one context on one thread is the way in which no driver has surprises.
//   - Long work that needs neither (building, sorting, unpacking) goes to threads of its own, while the first thread draws the picture and listens to the window (away).
//   - OpenGL work is cut into pieces, with a pump() between them. One piece, a large program that the driver has never seen, can still take a second at the very first start.
#include "load.h"
#include "warm.h"
#include "gl.h"
#include "core.h"
#include "meter.h"
#include <ctime>
#include <mutex>
#include <thread>
static const double kBorn = nowSeconds(); static const std::thread::id kFirst = std::this_thread::get_id();      // before main()
void progTable(const char* when);      // render.cpp
namespace load {
double began() { return kBorn; }
bool table = false;
static double wholeSeconds() {      // what all threads have worked
#ifdef CLOCK_PROCESS_CPUTIME_ID
    timespec t; if (!clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &t)) return double(t.tv_sec) + double(t.tv_nsec) * 1e-9;
#endif
    return double(std::clock()) / CLOCKS_PER_SEC;
}
struct Note { std::string words; int depth, thread; double t0, t1, own, all; };
static std::mutex gM; static std::vector<Note> gNotes; static thread_local int tDepth = 0, tNo = -1; static int gThreads = 0; static bool gEnded = false;
static thread_local const char* tWords = ""; const char* words() { return tWords; }
Step::Step(const char* words) : id(-1), was(tWords) {
    tWords = words;
    std::lock_guard<std::mutex> l(gM); if (gEnded) return; if (tNo < 0) tNo = std::this_thread::get_id() == kFirst ? 0 : ++gThreads; id = int(gNotes.size()); gNotes.push_back({words, tDepth++, tNo, nowSeconds(), 0, cpuSeconds(), wholeSeconds()});
}
Step::~Step() { tWords = was; if (id < 0) return; std::lock_guard<std::mutex> l(gM); Note& n = gNotes[size_t(id)]; n.t1 = nowSeconds(); n.own = cpuSeconds() - n.own; n.all = wholeSeconds() - n.all; tDepth--; }
static double gFirstPicture = 0, gWorked = 0; struct Gap { double at, wall, own; std::string words; }; static std::vector<Gap> gGaps;      // longer times in which the window got no answer
std::string startTable() {
    std::lock_guard<std::mutex> l(gM); char b[240]; const double now = nowSeconds(); snprintf(b, sizeof b, "%-44s %7s %7s %8s %8s %8s\n", "step of the start (seconds)", "begins", "takes", "itself", "all", "threads"); std::string o = b;
    for (auto& n : gNotes) { const bool on = n.t1 <= 0; const double t = std::max(1e-6, (on ? now : n.t1) - n.t0); if (t < .005) continue; const std::string w = std::string(size_t(n.depth) * 2, ' ') + n.words + (n.thread ? " *" : "") + (on ? " ..." : ""); if (on) snprintf(b, sizeof b, "%-44.44s %7.2f %7.2f\n", w.c_str(), n.t0 - kBorn, t); else snprintf(b, sizeof b, "%-44.44s %7.2f %7.2f %8.2f %8.2f %8.1f\n", w.c_str(), n.t0 - kBorn, t, n.own, n.all, n.all / t); o += b; }
    snprintf(b, sizeof b, "itself: work of the step's own thread; all: of the whole program meanwhile, beside it too;\nthreads: how many worked on average, of %d; *: ran beside the first thread.\n", processors()); o += b; if (gFirstPicture > 0) { snprintf(b, sizeof b, "First picture after %.2f s, %.1f s of processor time.\n", gFirstPicture - kBorn, gWorked); o += b; } if (!gGaps.empty()) { o += "The window waited longer than a third of a second for an answer:\n"; for (auto& q : gGaps) { snprintf(b, sizeof b, "  at %.2f for %.2f s (%.2f s of work) in: %s\n", q.at - kBorn, q.wall, q.own, q.words.c_str()); o += b; } } return o;
}
static void say(double to) { gFirstPicture = to; gWorked = wholeSeconds(); fprintf(stderr, "first picture %.1f s after the start\n", to - kBorn); if (table) { printf("\n%s\n", startTable().c_str()); fflush(stdout); progTable("at the first picture"); } }
}
#ifdef __EMSCRIPTEN__
namespace load { void screen(GLFWwindow*, Pen) {} void pump() {} void away(const std::function<void()>& f) { f(); } void sideBySide(const std::vector<std::function<void()>>& f) { for (auto& g : f) g(); } void beside(const std::function<void()>& f, const std::function<void()>& g) { f(); g(); } void busyBeside(bool) {} bool driverLocks() { return false; } void done() {} void over(int, int, float, unsigned) {} }
#else
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <atomic>
#include <cstdlib>
#include <thread>
#ifndef _WIN32
#include <pthread.h>
#endif
#include "stb_image.h"
std::string cacheDir();      // render.cpp
void progTable(const char* when);      // render.cpp
namespace load {
static GLboolean (*isOn)(GLenum) = nullptr; static void (*getBits)(GLenum, GLboolean*) = nullptr;      // gl.h has no other use for them
static GLFWwindow* gWin = nullptr; static Pen gPen = nullptr; static std::thread::id gFirst; static double gLast = 0, gHeard = 0, gLastOwn = 0; static float gShown = 0, gFade = 1; static GLuint gProg = 0, gVao = 0, gVbo = 0, gPic = 0, gFont = 0; static float gAspect = 1.6f; static bool gGone = false;
// How long each step takes, for the line that fills: as at the last start that went the same way (one builds the world, one finds it kept), and the very first time as measured once; on another computer the seconds differ, but hardly which step is long.
struct Guess { std::string words; double t; }; static std::vector<Guess> gGuess[2]; static const char* const FOUND = "Fetching the world of last time";      // 0 built, 1 found
struct Usual { const char* words; double t; bool build; }; static const Usual USUAL[] = {
    {"Reading the maps", 13, true}, {"Cutting windows and doors", 2, true}, {"Fetching statues and lanterns", 3, true}, {"Laying the ground", 4, true}, {"Raising the halls", 2, true}, {"Paving the streets", 1, true}, {"Raising the city", 10, true}, {"Drawing the horizon", 1, true}, {"Setting out lamps and benches", 6, true}, {"Planting trees", 9, true}, {"Planting beds and courts", 5, true}, {"Closing gaps and roofs", 1, true}, {"Sweeping leaves into corners", 9, true}, {"Cutting joints in the stone", 4, true}, {"Setting everything in place", 4, true},
    {"Opening the doors", 7, false}, {"Making walls solid", 2, false}, {"Listening to the street", .2, false}, {"Counting the leaves", .2, false}, {"Preparing the light", 5, false}, {"Weathering brick and stone", 2, false}, {"Rounding the corners of the stones", 1.5, false}, {"Laying the paving", 1, false}, {"Carrying in statues and trees", 1, false}, {"Sowing the lawns", .5, false}, {"Drawing the edges of the paths", .5, false}, {"Spreading dust and dry leaves", 2, false}, {"Looking round corners", .5, false}, {"Polishing the windows", .3, false}, {"Carrying in the buildings", 5, false}, {"Opening the gate", 2, false}
};
static std::string guessFile() { return cacheDir().empty() ? "" : cacheDir() + "/start.txt"; }
static void readGuess() {
    std::vector<uint8_t> d; if (!guessFile().empty() && readFile(guessFile(), d)) { const std::string s(d.begin(), d.end()); size_t p = 0; while (p < s.size()) { size_t e = s.find('\n', p); if (e == std::string::npos) e = s.size(); double t = 0; int at = 0; const std::string l = s.substr(p, e - p); p = e + 1; if (sscanf(l.c_str(), "%lf %n", &t, &at) < 1 || !(t > 0 && t < 1000) || at >= int(l.size())) continue; const bool kept = l[size_t(at)] == '~'; gGuess[kept].push_back({l.substr(size_t(at) + kept), t}); } }
    if (gGuess[0].empty()) for (auto& u : USUAL) gGuess[0].push_back({u.words, u.t});
    if (gGuess[1].empty()) { for (auto& g : gGuess[0]) { bool build = false; for (auto& u : USUAL) build |= u.build && g.words == u.words; if (!build) gGuess[1].push_back(g); } gGuess[1].push_back({FOUND, 4}); }
}
static bool found() { for (auto& n : gNotes) if (n.words == FOUND) return true; return false; }
static void keepGuess() {
    if (guessFile().empty()) return; const std::string to = guessFile() + ".part"; FILE* f = fopen(to.c_str(), "w"); if (!f) return; const bool kept = found(); for (auto& n : gNotes) if (!n.depth && n.t1 - n.t0 > .01) fprintf(f, "%.3f %s%s\n", n.t1 - n.t0, kept ? "~" : "", n.words.c_str());
    for (auto& g : gGuess[!kept]) fprintf(f, "%.3f %s%s\n", g.t, kept ? "" : "~", g.words.c_str()); fclose(f); std::remove(guessFile().c_str()); if (std::rename(to.c_str(), guessFile().c_str())) std::remove(to.c_str());      // what this start was not stays as it is known
}
static float progress(std::string& words) {
    std::lock_guard<std::mutex> l(gM); const double now = nowSeconds(); const auto& G = gGuess[found()]; double sum = 0, all = .01, took = 1, should = 1; for (auto& g : G) all += g.t; std::vector<uint8_t> used(G.size(), 0);
    for (int round = 0; round < 2; round++) { std::fill(used.begin(), used.end(), uint8_t(0)); for (auto& n : gNotes) { if (n.t1 <= 0) words = n.words; if (n.depth) continue; double g = 0; for (size_t k = 0; k < G.size(); k++) if (!used[k] && G[k].words == n.words) { g = G[k].t; used[k] = 1; break; } if (!round) { if (n.t1 > 0 && g > 0) took += n.t1 - n.t0, should += g; continue; }
        sum += n.t1 > 0 ? g : g * (1 - std::exp(-1.6 * (now - n.t0) / std::max(g * std::max(.2, std::min(6., took / should)), .01))); } }      // a step under way goes at the pace that this computer has shown so far
    static double last = 0; const float dt = float(std::min(.1, now - last)), p = float(std::min(.99, sum / all)); last = now; return gShown = std::max(gShown, gShown + (p - gShown) * (1 - std::exp(-dt / .35f)));      // a step that ends early lets the line run on, not jump
}
static GLuint shader(GLenum kind, const char* s) { GLuint h = glCreateShader(kind); glShaderSource(h, 1, &s, nullptr); glCompileShader(h); return h; }
static GLuint picture(const char* file, int want, float* aspect) {
    std::vector<uint8_t> d; int w = 0, h = 0, n = 0; uint8_t* px = readFile(assetPath(file), d) ? stbi_load_from_memory(d.data(), int(d.size()), &w, &h, &n, want) : nullptr; const uint8_t none[4] = {20, 22, 26, 255}; GLuint t; glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    if (!px) w = h = 1; glTexImage2D(GL_TEXTURE_2D, 0, want == 1 ? GL_R8 : GL_RGBA8, w, h, 0, want == 1 ? GL_RED : GL_RGBA, GL_UNSIGNED_BYTE, px ? px : none); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); glGenerateMipmap(GL_TEXTURE_2D); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
    if (aspect && px) *aspect = float(w) / float(h); if (px) stbi_image_free(px); return t;
}
// pictures of w x h pixels into the bound framebuffer; alpha: how much of what is under it goes; dim: how dark the picture
static void draw(int w, int h, float alpha, float letters, const std::string& words, float part) {
    // what the program was in the middle of comes back afterwards
    GLint prog, vao, buf, unit, tex, vp[4], bs, bd, bsa, bda; glGetIntegerv(GL_CURRENT_PROGRAM, &prog); glGetIntegerv(GL_VERTEX_ARRAY_BINDING, &vao); glGetIntegerv(GL_ARRAY_BUFFER_BINDING, &buf); glGetIntegerv(GL_ACTIVE_TEXTURE, &unit); glGetIntegerv(GL_VIEWPORT, vp); glGetIntegerv(GL_BLEND_SRC_RGB, &bs); glGetIntegerv(GL_BLEND_DST_RGB, &bd); glGetIntegerv(GL_BLEND_SRC_ALPHA, &bsa); glGetIntegerv(GL_BLEND_DST_ALPHA, &bda);
    const GLenum caps[] = {GL_BLEND, GL_DEPTH_TEST, GL_CULL_FACE, GL_SCISSOR_TEST, GL_POLYGON_OFFSET_FILL}; GLboolean on[5], mask[4]; for (int k = 0; k < 5; k++) { on[k] = isOn(caps[k]); glDisable(caps[k]); } getBits(GL_COLOR_WRITEMASK, mask); glColorMask(1, 1, 1, 1);
    glActiveTexture(GL_TEXTURE0); glGetIntegerv(GL_TEXTURE_BINDING_2D, &tex); glViewport(0, 0, w, h); glEnable(GL_BLEND); glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE); glUseProgram(gProg); glBindVertexArray(gVao); glBindBuffer(GL_ARRAY_BUFFER, gVbo);
    auto send = [&](const std::vector<float>& v, GLuint t, int what) { glBindTexture(GL_TEXTURE_2D, t); glUniform1i(glGetUniformLocation(gProg, "what"), what); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(v.size() * 4), v.data(), GL_STREAM_DRAW); glDrawArrays(GL_TRIANGLES, 0, GLsizei(v.size() / 8)); };
    glUniform2f(glGetUniformLocation(gProg, "size"), float(w), float(h)); std::vector<float> v; auto rect = [&](float x0, float y0, float x1, float y1, float u0, float v0, float u1, float v1, const float* c) { const float q[6][4] = {{x0, y0, u0, v0}, {x1, y0, u1, v0}, {x1, y1, u1, v1}, {x0, y0, u0, v0}, {x1, y1, u1, v1}, {x0, y1, u0, v1}}; for (auto& r : q) v.insert(v.end(), {r[0], r[1], r[2], r[3], c[0], c[1], c[2], c[3]}); };
    const float W = float(w), H = float(h), a = W / H, cu = a < gAspect ? a / gAspect / 2 : .5f, cv = a > gAspect ? gAspect / a / 2 : .5f, white[4] = {1, 1, 1, alpha}; rect(0, 0, W, H, .5f - cu, .5f - cv, .5f + cu, .5f + cv, white); send(v, gPic, 0); v.clear();
    if (letters > 0 && gPen) {
        const float k = std::max(.7f, H / 900), x = 64 * k, y = H - 150 * k, X = std::min(W - 2 * x, 420 * k), t[4] = {1, 1, 1, .95f * letters}, s[4] = {1, 1, 1, .72f * letters}, line[4] = {1, 1, 1, .22f * letters}, full[4] = {1, 1, 1, .85f * letters};
        gPen(v, x, y, 44 * k, "Columbia University", t, false); gPen(v, x, y + 58 * k, 17 * k, words, s, false); rect(x, y + 92 * k, x + X, y + 94 * k, -1, -1, -1, -1, line); rect(x, y + 92 * k, x + X * part, y + 94 * k, -1, -1, -1, -1, full); send(v, gFont, 1);
    }
    glBindTexture(GL_TEXTURE_2D, GLuint(tex)); glActiveTexture(GLenum(unit)); for (int k = 0; k < 5; k++) if (on[k]) glEnable(caps[k]); else glDisable(caps[k]); glColorMask(mask[0], mask[1], mask[2], mask[3]); glBlendFuncSeparate(GLenum(bs), GLenum(bd), GLenum(bsa), GLenum(bda)); glViewport(vp[0], vp[1], vp[2], vp[3]); glBindBuffer(GL_ARRAY_BUFFER, GLuint(buf)); glBindVertexArray(GLuint(vao)); glUseProgram(GLuint(prog));
}
static std::atomic<bool> gBeside{false}; static bool gLocks = false; void busyBeside(bool on) { gBeside = on; } bool driverLocks() { return gLocks && gBeside; }
static void show() {
    if (const double now = nowSeconds(); gHeard > 0 && now - gHeard > .33) { std::lock_guard<std::mutex> l(gM); const Note* n = nullptr; for (auto& q : gNotes) if (q.t1 <= 0 || q.t1 > gHeard) { n = &q; if (q.t1 <= 0) break; } gGaps.push_back({gHeard, now - gHeard, cpuSeconds() - gLastOwn, n ? n->words : ""}); }
    glfwPollEvents(); gHeard = nowSeconds(); gLastOwn = cpuSeconds(); if (glfwWindowShouldClose(gWin) || glfwGetKey(gWin, GLFW_KEY_ESCAPE) == GLFW_PRESS) { glfwHideWindow(gWin); glfwPollEvents(); std::_Exit(0); }      // others may still be at work: nothing is taken down, and files are only ever put in place when they are whole
    const bool beside = gBeside; if (beside && gLocks) { gLast = nowSeconds(); return; }
    int w, h; glfwGetFramebufferSize(gWin, &w, &h); if (w < 8 || h < 8) return; GLint fb; glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING, &fb); GLint rb; glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING, &rb); glBindFramebuffer(GL_FRAMEBUFFER, 0);
    std::string words; const float p = progress(words); draw(w, h, 1, 1, words, p); if (static const char* e = getenv("LOADSHOTS"); e) { static int n = 0; std::vector<uint8_t> px(size_t(w) * size_t(h) * 3); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, w, h, GL_RGB, GL_UNSIGNED_BYTE, px.data()); if (FILE* f = n % 40 ? nullptr : fopen((std::string(e) + "/load" + std::to_string(n / 40) + ".ppm").c_str(), "wb")) { fprintf(f, "P6 %d %d 255\n", w, h); for (int y = h - 1; y >= 0; y--) fwrite(&px[size_t(y) * size_t(w) * 3], 1, size_t(w) * 3, f); fclose(f); } n++; }      // tests
    glfwSwapBuffers(gWin); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, GLuint(fb)); glBindFramebuffer(GL_READ_FRAMEBUFFER, GLuint(rb)); gLast = nowSeconds(); if (beside && gLast - gHeard > .15) gLocks = true;
}
void screen(GLFWwindow* w, Pen pen) {
    gWin = w; gPen = pen; gFirst = std::this_thread::get_id(); readGuess(); glfwSwapInterval(0); isOn = reinterpret_cast<GLboolean (*)(GLenum)>(glfwGetProcAddress("glIsEnabled")); getBits = reinterpret_cast<void (*)(GLenum, GLboolean*)>(glfwGetProcAddress("glGetBooleanv")); if (!isOn || !getBits) { gWin = nullptr; glfwShowWindow(w); return; }
    const GLuint a = shader(GL_VERTEX_SHADER, "#version 410 core\nlayout(location = 0) in vec4 a; layout(location = 1) in vec4 c; out vec2 uv; out vec4 col; out vec2 at; uniform vec2 size; void main() { uv = a.zw; col = c; at = a.xy / size; gl_Position = vec4(at.x * 2. - 1., 1. - at.y * 2., 0., 1.); }"),
        b = shader(GL_FRAGMENT_SHADER, "#version 410 core\nin vec2 uv; in vec4 col; in vec2 at; layout(location = 0) out vec4 o; uniform sampler2D pic; uniform int what; void main() { if (what == 1) { o = vec4(col.rgb, col.a * (uv.x < 0. ? 1. : texture(pic, uv).r)); return; } float shade = .78 - .46 * smoothstep(.5, 1., at.y); o = vec4(texture(pic, uv).rgb * shade, col.a); }");      // darker towards the foot, where the words stand
    gProg = glCreateProgram(); glAttachShader(gProg, a); glAttachShader(gProg, b); glLinkProgram(gProg); glDeleteShader(a); glDeleteShader(b); GLint ok = 0; glGetProgramiv(gProg, GL_LINK_STATUS, &ok); if (!ok) { fprintf(stderr, "no loading picture\n"); gWin = nullptr; glfwShowWindow(w); return; }
    glGenVertexArrays(1, &gVao); glBindVertexArray(gVao); glGenBuffers(1, &gVbo); glBindBuffer(GL_ARRAY_BUFFER, gVbo); glEnableVertexAttribArray(0); glVertexAttribPointer(0, 4, GL_FLOAT, 0, 32, (void*)0); glEnableVertexAttribArray(1); glVertexAttribPointer(1, 4, GL_FLOAT, 0, 32, (void*)16); glBindVertexArray(0);
    gPic = picture("assets/ui/loading.jpg", 4, &gAspect); gFont = picture("assets/ui/font.png", 1, nullptr); show(); glfwShowWindow(w); show(); fprintf(stderr, "loading picture after %.2f s\n", nowSeconds() - kBorn);
}
void pump() { if (gWarmTold && std::this_thread::get_id() == kFirst) gWarmTold(-1, 0); if (!gWin || gGone || std::this_thread::get_id() != gFirst || nowSeconds() - gLast < .06) return; show(); }
// A thread with a stack as large as the first one's, and larger: macOS gives others half a megabyte, too little for some of the builders.
struct Thread { std::function<void()> f; std::atomic<bool> over{false};
#ifndef _WIN32
    pthread_t id; bool made = false; static void* go(void* q) { Thread* t = static_cast<Thread*>(q); t->f(); t->over = true; if (gWin) glfwPostEmptyEvent(); return nullptr; }
    void start() { pthread_attr_t a; pthread_attr_init(&a); pthread_attr_setstacksize(&a, size_t(64) << 20); made = !pthread_create(&id, &a, go, this); pthread_attr_destroy(&a); if (!made) go(this); } void join() { if (made) pthread_join(id, nullptr); }
#else
    std::thread th; void start() { th = std::thread([this] { f(); over = true; if (gWin) glfwPostEmptyEvent(); }); } void join() { if (th.joinable()) th.join(); }
#endif
};
void sideBySide(const std::vector<std::function<void()>>& f) {
    if (f.empty()) return; std::vector<std::unique_ptr<Thread>> t; const bool here = !gWin || gGone || std::this_thread::get_id() != gFirst; for (size_t k = here ? 1 : 0; k < f.size(); k++) { t.emplace_back(new Thread); t.back()->f = f[k]; t.back()->start(); } if (here) f[0]();
    else for (;;) { bool all = true; for (auto& x : t) all &= x->over.load(); if (all) break; if (nowSeconds() - gLast > .033) show(); glfwWaitEventsTimeout(.02); } for (auto& x : t) x->join();
}
void beside(const std::function<void()>& f, const std::function<void()>& g) { if (!gWin || gGone) { f(); g(); return; } Thread t; t.f = f; t.start(); g(); while (!t.over.load()) { if (nowSeconds() - gLast > .033) show(); glfwWaitEventsTimeout(.02); } t.join(); }
void away(const std::function<void()>& f) { if (!gWin || gGone || std::this_thread::get_id() != gFirst) f(); else sideBySide({f}); }
void done() {
    if (gEnded) return; if (gWin) glFinish(); const double t = nowSeconds(); { std::lock_guard<std::mutex> l(gM); gEnded = true; } if (gWin) { gGone = true; keepGuess(); } say(t);
}
void over(int w, int h, float dt, unsigned fbo) {
    if (!gWin || gFade <= 0) return; glBindFramebuffer(GL_FRAMEBUFFER, fbo); const float a = smoothstep(0, 1, gFade); draw(w, h, a, std::max(0.f, gFade * 2 - 1), "", 1); gFade -= std::min(dt, .034f) / .9f; if (gFade <= 0) { glDeleteTextures(1, &gPic); glDeleteTextures(1, &gFont); glDeleteBuffers(1, &gVbo); glDeleteVertexArrays(1, &gVao); glDeleteProgram(gProg); if (getenv("STARTONLY")) glfwSetWindowShouldClose(gWin, 1); /* tests */ }
}
}
#endif
