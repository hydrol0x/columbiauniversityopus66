// The first start on a machine: compiling the programs for all classes of materials (matclass.cpp) can take a minute. So walking begins with the one program that knows every material, and a second context, which shares textures,
// buffers and programs with the window, compiles the others beside it. Drivers finish a program only when it first draws, so each draws one triangle there that no pixel can pass, into a small picture of the same formats. Each is
// put to use when it is ready, a few frames apart. The programs that every picture needs are made the same way while the world is being built (warmFirst); meanwhile this thread draws only the picture of the start, and sends nothing before warmWait(). Both ways draw the same picture. At later starts the programs come from the driver's cache or ours (progFile in render.cpp), and all this is over in a moment.
#include "load.h"
#include "distant.h"
#include <algorithm>
#include <array>
#include "matclass.h"
#include "person.h"
#include "render.h"
#include "warm.h"
#ifndef __EMSCRIPTEN__
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <atomic>
#include <map>
#include <mutex>
#include <thread>
struct Attr { GLint on, size, type, norm, stride, buf; void* at; };
struct Ask { std::string vs, fs, def; }; struct Warmer { std::vector<GLFWwindow*> win; std::vector<std::thread> first, th; std::mutex m; std::vector<Ask> ask; std::map<std::string, Renderer::Prog> made; std::atomic<int> next{0}, ready{0}, at{0}, busy{0}; std::vector<std::pair<int, Renderer::Prog>> done; std::atomic<bool> stop{false}; std::vector<int> want; Attr attr[8]; GLuint index = 0; int left = 0, wait = 0; double t0 = 0; };
static const int LIGHT0 = NCLASS * NBAND;      // numbers from here on: the programs of lightFor()
static Warmer* job = nullptr; static std::vector<Ask>* list = nullptr; void vtxLayout(); void progDrawn(GLuint id, double s); void progTable(const char* when);      // render.cpp
// Each kind of texture gets a unit of its own, with a small empty picture of that kind on it: a Mac draws in software, and says so in the terminal, when whole numbers are read from a unit that has none.
struct Blank { GLuint t[4] = {0, 0, 0, 0};
    void make() { glGenTextures(4, t); const uint32_t none[4] = {0, 0, 0, 0}; const GLenum kind[4] = {GL_TEXTURE_2D, GL_TEXTURE_2D, GL_TEXTURE_2D_ARRAY, GL_TEXTURE_3D}; glActiveTexture(GL_TEXTURE0);
        for (int k = 0; k < 4; k++) { glBindTexture(kind[k], t[k]); if (k < 2) glTexImage2D(kind[k], 0, k ? GL_R32UI : GL_RGBA8, 1, 1, 0, k ? GL_RED_INTEGER : GL_RGBA, k ? GL_UNSIGNED_INT : GL_UNSIGNED_BYTE, none); else glTexImage3D(kind[k], 0, GL_RGBA8, 1, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, none); glTexParameteri(kind[k], GL_TEXTURE_MIN_FILTER, GL_NEAREST); glTexParameteri(kind[k], GL_TEXTURE_MAG_FILTER, GL_NEAREST); glBindTexture(kind[k], 0); } }
    void on(int unit, GLenum type) const { const bool whole = type == GL_UNSIGNED_INT_SAMPLER_2D, layers = type == GL_SAMPLER_2D_ARRAY, deep = type == GL_SAMPLER_3D; glActiveTexture(GL_TEXTURE0 + GLenum(unit)); glBindTexture(layers ? GL_TEXTURE_2D_ARRAY : deep ? GL_TEXTURE_3D : GL_TEXTURE_2D, t[whole ? 1 : layers ? 2 : deep ? 3 : 0]); glActiveTexture(GL_TEXTURE0); }
    void drop() { glDeleteTextures(4, t); } };
static void spread(GLuint id, const Blank* blank) { GLint n = 0; glGetProgramiv(id, GL_ACTIVE_UNIFORMS, &n); int unit = 0; for (GLint k = 0; k < n; k++) { char nm[96]; GLsizei l = 0; GLint size = 0; GLenum type = 0; glGetActiveUniform(id, GLuint(k), sizeof nm, &l, &size, &type, nm); const bool plain = (type >= GL_FLOAT_VEC2 && type <= GL_FLOAT_MAT4) || type == GL_FLOAT || type == GL_INT || type == GL_UNSIGNED_INT || (type >= 0x8DC6 && type <= 0x8DC8); if (plain) continue; const GLint at = glGetUniformLocation(id, nm); if (at < 0) continue; if (blank) { blank->on(unit, type); glUniform1i(at, unit++); } else for (GLint e = 0; e < size; e++) glUniform1i(at + e, 0); } }      // two kinds of texture may not share a unit. Without blanks: all back to unit 0, as after linking. Whoever draws names only the textures there are (without baked light, for one, those of the bake are left out); what stayed on a unit of ours met another kind of texture there, and the driver then refused the whole picture: a white sky over black ground
// A program that takes whole numbers for its corners must be given whole numbers, else its pipeline is not built.
static void feed(GLuint id) { GLint n = 0; glGetProgramiv(id, GL_ACTIVE_ATTRIBUTES, &n); for (GLint k = 0; k < n; k++) { char nm[96]; GLsizei l = 0; GLint size = 0; GLenum type = 0; glGetActiveAttrib(id, GLuint(k), sizeof nm, &l, &size, &type, nm); const GLint at = glGetAttribLocation(id, nm); if (at < 0) continue; const bool whole = type == GL_UNSIGNED_INT || (type >= 0x8DC6 && type <= 0x8DC8); glEnableVertexAttribArray(GLuint(at)); if (whole) glVertexAttribIPointer(GLuint(at), type == GL_UNSIGNED_INT ? 1 : int(type - 0x8DC6) + 2, GL_UNSIGNED_INT, 16, (void*)0); else glVertexAttribPointer(GLuint(at), 4, GL_FLOAT, 0, 16, (void*)0); } }
// WARMERS=3: three contexts side by side make the programs, each on a thread of its own. One is the rule: whether a driver really works on several at once, and stands it, has only been seen on Linux.
void warmBegin(Renderer& r, GLFWwindow* win) {
    if (!r.split || getenv("NOLATER")) return; const char* e = getenv("WARMERS"); const int n = std::clamp(e ? atoi(e) : 1, 1, 6); std::vector<GLFWwindow*> all; glfwWindowHint(GLFW_VISIBLE, 0); for (int k = 0; k < n; k++) if (GLFWwindow* w = glfwCreateWindow(16, 16, "", nullptr, win)) all.push_back(w); glfwWindowHint(GLFW_VISIBLE, 1); if (all.empty()) return;      // then all are compiled before the first picture, as in the speed test
    job = new Warmer; job->win = all; r.late = true; r.warmFirst();
}
// build() asks here first. While the list is being made: put on it, nothing is compiled. Later: is it there already?
bool warmMade(const char* vs, const char* fs, const std::string& def, Renderer::Prog& p) {
    if (list) { list->push_back({vs, fs, def}); return true; } if (!job) return false; std::lock_guard<std::mutex> l(job->m); auto i = job->made.find(std::string(vs) + " " + fs + " " + def); if (i == job->made.end()) return false; p = i->second; job->made.erase(i); return true;
}
void insidePrograms(Renderer& r);      // inside.cpp
// What the first picture needs. There is no world yet: a triangle at the origin, laid out like the still world's or a placed model's, stands in for it. For the still world this is one program, the one that knows every material and every
// distance; those for single materials and for what is far away follow while one walks (warmLater). What is missing from this list is made where it is asked for, as ever, but then the picture of the start stands still meanwhile.
static const char* const MORE[][3] = {{"grass.vert", "grass.frag", ""}, {"cover.vert", "cover.frag", ""}, {"print.vert", "print.frag", ""}, {"bird.vert", "bird.frag", ""}, {"bird.vert", "bird.frag", "#define SHADOW\n"}, {"aloft.vert", "aloft.frag", ""}, {"core.vert", "core.frag", ""}, {"skyline.vert", "skyline.frag", "#define SURFACE\n"}, {"skyline.vert", "skytree.frag", "#define SURFACE\n#define TREES\n"}, {"fs.vert", "air.frag", ""}, {"fs.vert", "clouds.frag", ""}};
static bool gReady = false; bool progsAhead(); void progsAsk(bool on);      // render.cpp
void warmReady(Renderer& r) { if (!progsAhead()) return; gReady = true; r.warmFirst(); gReady = false; }
void Renderer::warmFirst() {
    if (gReady) {      // first what every picture draws with, then the still world, then who and what one meets later
        progsAsk(true); for (int k = 0, n = programs(-1); k < n; k++) programs(k); for (auto& m : MORE) build(m[0], m[1], m[2]); for (int id : stillWanted()) compileStill(id / NBAND, id % NBAND); Distant::programs(*this); for (const char* d : {"", "#define SHADOW\n"}) build("person.vert", "person.frag", faceWindow() + d);
        for (const char* d : {"", "#define SHADOW\n", "#define SHADOW\n#define HAIR\n"}) build("face.vert", "face.frag", d); build("hairs.vert", "hairs.frag", "#define CARDS\n"); build("gbuffer.vert", "carglass.frag", "#define INST\n#define CARPANE\n#define KIND 3\n"); insidePrograms(*this); progsAsk(false); return; }
    programs(true); programsOn = true; list = &job->ask; pStill[NCLASS - 1][0] = compileStill(NCLASS - 1, 0); programs(false);
    for (auto& m : MORE) build(m[0], m[1], m[2]); for (const char* d : {"", "#define SHADOW\n"}) build("person.vert", "person.frag", faceWindow() + d); insidePrograms(*this); list = nullptr; glFinish(); load::busyBeside(true); job->busy = int(job->win.size()); const double t0 = nowSeconds();
    for (GLFWwindow* w : job->win) job->first.emplace_back([this, w, t0] {
        glfwMakeContextCurrent(w); GLuint va[3], b[3], t[4], fb[3]; Blank blank; blank.make(); glGenVertexArrays(3, va); glGenBuffers(3, b); glGenTextures(4, t); glGenFramebuffers(3, fb); const std::vector<uint8_t> none(65536, 0); glBindBuffer(GL_UNIFORM_BUFFER, b[0]); glBufferData(GL_UNIFORM_BUFFER, 65536, none.data(), GL_STATIC_DRAW); glBindBufferBase(GL_UNIFORM_BUFFER, 0, b[0]);
        for (int k = 0; k < 2; k++) { glBindVertexArray(va[k]); glBindBuffer(GL_ARRAY_BUFFER, b[1]); glBufferData(GL_ARRAY_BUFFER, 4096, none.data(), GL_STATIC_DRAW); vtxLayout(); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[2]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, 64, none.data(), GL_STATIC_DRAW); if (!k) { glEnableVertexAttribArray(5); glVertexAttribPointer(5, 4, GL_UNSIGNED_SHORT, 1, 8, (void*)0); } else for (GLuint a = 5; a < 9; a++) { glEnableVertexAttribArray(a); glVertexAttribDivisor(a, 1); glVertexAttribPointer(a, 4, a < 7 ? GL_FLOAT : GL_UNSIGNED_BYTE, a > 6, 40, (void*)size_t(a == 5 ? 0 : a == 6 ? 16 : a == 7 ? 32 : 36)); } }
        const GLenum in[4] = {GL_RGBA8, GL_RGB10_A2, GL_RGBA16F, GL_DEPTH_COMPONENT32F}, f[4] = {GL_RGBA, GL_RGBA, GL_RGBA, GL_DEPTH_COMPONENT}, ty[4] = {GL_UNSIGNED_BYTE, GL_UNSIGNED_INT_2_10_10_10_REV, GL_HALF_FLOAT, GL_FLOAT}, out[3] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT0 + 1, GL_COLOR_ATTACHMENT0 + 2}, off = GL_NONE;
        glBindFramebuffer(GL_FRAMEBUFFER, fb[0]); for (int k = 0; k < 4; k++) { glBindTexture(GL_TEXTURE_2D, t[k]); glTexImage2D(GL_TEXTURE_2D, 0, GLint(in[k]), 16, 16, 0, f[k], ty[k], nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glFramebufferTexture2D(GL_FRAMEBUFFER, k < 3 ? out[k] : GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, t[k], 0); } glDrawBuffers(3, out);
        glBindFramebuffer(GL_FRAMEBUFFER, fb[1]); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, t[3], 0); glDrawBuffers(1, &off); glBindFramebuffer(GL_FRAMEBUFFER, fb[2]); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t[2], 0); glDrawBuffers(1, out); glViewport(0, 0, 16, 16); glEnable(GL_DEPTH_TEST); glDepthFunc(GL_NEVER); glDisable(GL_CULL_FACE); glBindTexture(GL_TEXTURE_2D, 0);
        for (int k; !job->stop && (k = job->next++) < int(job->ask.size());) {
            const Ask& a = job->ask[size_t(k)]; Prog p = make(a.vs.c_str(), a.fs.c_str(), a.def); const double was = nowSeconds(); const bool shadow = a.def.find("SHADOW") != std::string::npos, placed = a.def.find("INST") != std::string::npos, whole = a.vs == "fs.vert"; glBindFramebuffer(GL_FRAMEBUFFER, fb[whole ? 2 : shadow]); const bool still = a.vs == "gbuffer.vert" || a.vs == "shadow.vert"; glBindVertexArray(va[still ? int(placed) : 2]); glUseProgram(p.id); spread(p.id, &blank); if (!still) { glBindBuffer(GL_ARRAY_BUFFER, b[1]); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[2]); feed(p.id); }
            if (placed) glDrawElementsInstanced(GL_TRIANGLES, 3, GL_UNSIGNED_INT, nullptr, 1); else glDrawElements(GL_TRIANGLES, 3, GL_UNSIGNED_INT, nullptr); while (glGetError()) {} spread(p.id, nullptr); glFinish(); progDrawn(p.id, nowSeconds() - was); p.loc.clear(); { std::lock_guard<std::mutex> l(job->m); job->made[a.vs + " " + a.fs + " " + a.def] = p; } job->ready++; }
        glUseProgram(0); glBindFramebuffer(GL_FRAMEBUFFER, 0); glDeleteFramebuffers(3, fb); glDeleteTextures(4, t); glBindVertexArray(0); glDeleteVertexArrays(3, va); blank.drop(); glDeleteBuffers(3, b); glFinish(); glfwMakeContextCurrent(nullptr); if (!--job->busy) { load::busyBeside(false); fprintf(stderr, "%d programs for the first picture: made and drawn with in %.2fs, beside the start\n", int(job->ready), nowSeconds() - t0); } });
}
void warmWait() {
    if (!job || job->first.empty()) return; static char words[80]; snprintf(words, sizeof words, "Preparing the light"); load::Step now(words);
    load::away([] { while (job->busy) { snprintf(words, sizeof words, "Preparing the light, program %d of %d", std::min(int(job->ready) + 1, int(job->ask.size())), int(job->ask.size())); std::this_thread::sleep_for(std::chrono::milliseconds(40)); } for (auto& t : job->first) t.join(); }); job->first.clear();
}
void Renderer::warmLater() {      // called once the general programs stand: the rest goes to the other thread
    if (!job) return; warmWait(); job->want = stillWanted(); std::stable_sort(job->want.begin(), job->want.end(), [](int a, int b) { auto turn = [](int id) { return id % NBAND == 0 ? 0 : id == NCLASS * NBAND - 1 ? 1 : 2; }; return turn(a) < turn(b); });      /* near by first, then what draws all that is far, then the middle distance */ if (pLightWho.id) for (int k : F.misc.z > 0 ? std::array<int, 3>{0, 1, 2} : F.sunCol.w > 0 ? std::array<int, 3>{2, 1, 0} : std::array<int, 3>{2, 0, 1}) if (!pHour[k].id) job->want.insert(job->want.begin(), LIGHT0 + k);      /* the light of this hour before all */ job->left = int(job->want.size()); job->t0 = nowSeconds(); glBindVertexArray(vaoS); GLint b = 0; glGetIntegerv(GL_ELEMENT_ARRAY_BUFFER_BINDING, &b); job->index = GLuint(b);
    for (GLuint k = 0; k < 8; k++) { Attr& a = job->attr[k]; glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_ENABLED, &a.on); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_SIZE, &a.size); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_TYPE, &a.type); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_NORMALIZED, &a.norm); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_STRIDE, &a.stride); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_BUFFER_BINDING, &a.buf); glGetVertexAttribPointerv(k, GL_VERTEX_ATTRIB_ARRAY_POINTER, &a.at); }
    glFinish(); const GLuint frame = ubo; job->busy = int(job->win.size()); for (GLFWwindow* w : job->win) job->th.emplace_back([this, frame, w] {
        glfwMakeContextCurrent(w); GLuint va = 0, bare = 0, fb = 0, one = 0, t[4]; Blank blank; blank.make(); glGenVertexArrays(1, &bare); glGenVertexArrays(1, &va); glBindVertexArray(va); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, job->index); for (GLuint k = 0; k < 8; k++) { const Attr& a = job->attr[k]; if (!a.on) continue; glBindBuffer(GL_ARRAY_BUFFER, GLuint(a.buf)); glEnableVertexAttribArray(k); glVertexAttribPointer(k, a.size, GLenum(a.type), GLboolean(a.norm), a.stride, a.at); }
        const GLenum in[4] = {GL_RGBA8, GL_RGB10_A2, GL_RGBA16F, GL_DEPTH_COMPONENT32F}, f[4] = {GL_RGBA, GL_RGBA, GL_RGBA, GL_DEPTH_COMPONENT}, ty[4] = {GL_UNSIGNED_BYTE, GL_UNSIGNED_INT_2_10_10_10_REV, GL_HALF_FLOAT, GL_FLOAT}, out[3] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT0 + 1, GL_COLOR_ATTACHMENT0 + 2};
        glGenFramebuffers(1, &fb); glBindFramebuffer(GL_FRAMEBUFFER, fb); glGenTextures(4, t); for (int k = 0; k < 4; k++) { glBindTexture(GL_TEXTURE_2D, t[k]); glTexImage2D(GL_TEXTURE_2D, 0, GLint(in[k]), 16, 16, 0, f[k], ty[k], nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glFramebufferTexture2D(GL_FRAMEBUFFER, k < 3 ? out[k] : GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, t[k], 0); } glDrawBuffers(3, out); glGenFramebuffers(1, &one); glBindFramebuffer(GL_FRAMEBUFFER, one); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t[2], 0); glDrawBuffers(1, out); glViewport(0, 0, 16, 16);
        glEnable(GL_DEPTH_TEST); glDepthFunc(GL_NEVER); glDisable(GL_CULL_FACE); glBindBufferBase(GL_UNIFORM_BUFFER, 0, frame);
        for (int k; !job->stop && (k = job->at++) < int(job->want.size());) { const int id = job->want[size_t(k)]; const bool light = id >= LIGHT0; Prog p = light ? lightAt(id - LIGHT0) : compileStill(id / NBAND, id % NBAND); const double was = nowSeconds(); glUseProgram(p.id); glBindFramebuffer(GL_FRAMEBUFFER, light ? one : fb); glBindVertexArray(light ? bare : va);
            spread(p.id, &blank);
            if (light) glDrawArrays(GL_TRIANGLES, 0, 3); else glDrawElements(GL_TRIANGLES, 3, GL_UNSIGNED_INT, nullptr); glWell("programs"); spread(p.id, nullptr); glFinish(); progDrawn(p.id, nowSeconds() - was); p.loc.clear(); std::lock_guard<std::mutex> l(job->m); job->done.push_back({id, p}); }
        glUseProgram(0); glBindFramebuffer(GL_FRAMEBUFFER, 0); glDeleteFramebuffers(1, &fb); glDeleteFramebuffers(1, &one); glDeleteTextures(4, t); blank.drop(); glDeleteVertexArrays(1, &va); glDeleteVertexArrays(1, &bare); glFinish(); glfwMakeContextCurrent(nullptr); job->busy--; });
}
void Renderer::warmTake() {      // once a frame
    if (!job || job->th.empty() || --job->wait > 0) return; std::pair<int, Prog> got{-1, {}}; { std::lock_guard<std::mutex> l(job->m); if (!job->done.empty()) { got = job->done.front(); job->done.erase(job->done.begin()); } }
    if (got.first >= 0) { (got.first >= LIGHT0 ? pHour[got.first - LIGHT0] : pStill[got.first / NBAND][got.first % NBAND]) = got.second; job->wait = 6; if (!--job->left) { late = false; fprintf(stderr, "all %zu programs for classes of materials in use after %.1fs\n", job->want.size(), nowSeconds() - job->t0); progTable("after the last class of materials"); } } else if (!job->busy && !job->left) warmEnd();
}
int warmLeft() { return 0; } int warmMaking() { return 0; }
void warmEnd() { if (!job) return; job->stop = true; for (auto& t : job->first) t.join(); for (auto& t : job->th) t.join(); for (auto* w : job->win) glfwDestroyWindow(w); delete job; job = nullptr; }
#else
// In a browser there is one context, but the driver works beside the page: two programs at a time are handed to it and taken when it says that they are done. It begins while the world is still being put together (Cook::rest, web_step), so that hardly any is left when one walks.
bool stillMaking(unsigned id);      // render.cpp
struct Warmer { std::vector<int> want; std::vector<std::pair<int, Renderer::Prog>> making; bool begun = false; }; static Warmer job;
int warmLeft() { return job.begun ? int(job.want.size() + job.making.size()) : 0; } int warmMaking() { return int(job.making.size()); }
bool warmMade(const char*, const char*, const std::string&, Renderer::Prog&) { return false; }
void warmBegin(Renderer&, GLFWwindow*) {} void warmEnd() {} void warmWait() {} void Renderer::warmFirst() {} void Renderer::warmLater() { job.want = stillWanted(); job.making.clear(); job.begun = true; }
void Renderer::warmTake() {
    if (!job.begun) return; compiled(); for (size_t k = 0; k < job.making.size(); k++) if (!stillMaking(job.making[k].second.id)) { pStill[job.making[k].first / NBAND][job.making[k].first % NBAND] = job.making[k].second; job.making.erase(job.making.begin() + long(k)); break; }
    while (job.making.size() < 2 && !job.want.empty()) { const int id = job.want.back(); job.want.pop_back(); job.making.push_back({id, compileStill(id / NBAND, id % NBAND)}); } if (job.making.empty()) late = false, fprintf(stderr, "programs for classes of materials in use\n");
}
#endif
