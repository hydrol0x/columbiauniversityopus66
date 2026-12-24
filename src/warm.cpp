// The first start on a machine: compiling the programs for all classes of materials (matclass.cpp) can take a minute. So walking begins with the one program that knows every material, and a second context, which shares textures,
// buffers and programs with the window, compiles the others beside it. Drivers finish a program only when it first draws, so each draws one triangle there that no pixel can pass, into a small picture of the same formats. Each is
// put to use when it is ready, a few frames apart. The programs that every picture needs are made the same way while the world is being built (warmFirst); meanwhile this thread draws only the picture of the start, and sends nothing before warmWait(). Both ways draw the same picture. At later starts the programs come from the driver's cache or ours (progFile in render.cpp), and all this is over in a moment.
#include "load.h"
#include "matclass.h"
#include "render.h"
#include "warm.h"
#ifndef __EMSCRIPTEN__
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <atomic>
#include <mutex>
struct Attr { GLint on, size, type, norm, stride, buf; void* at; };
struct Warmer { GLFWwindow* win = nullptr; std::thread th; std::mutex m; std::vector<std::pair<int, Renderer::Prog>> done; std::atomic<bool> stop{false}, over{false}; std::vector<int> want; Attr attr[8]; GLuint index = 0; int left = 0, wait = 0; double t0 = 0; std::thread first; };
static Warmer* job = nullptr; void vtxLayout();      // render.cpp
static void spread(GLuint id) { GLint n = 0; glGetProgramiv(id, GL_ACTIVE_UNIFORMS, &n); int unit = 0; for (GLint k = 0; k < n; k++) { char nm[96]; GLsizei l = 0; GLint size = 0; GLenum type = 0; glGetActiveUniform(id, GLuint(k), sizeof nm, &l, &size, &type, nm); const bool plain = (type >= GL_FLOAT_VEC2 && type <= GL_FLOAT_MAT4) || type == GL_FLOAT || type == GL_INT || type == GL_UNSIGNED_INT || (type >= 0x8DC6 && type <= 0x8DC8); if (plain) continue; const GLint at = glGetUniformLocation(id, nm); if (at >= 0) glUniform1i(at, unit++); } }      // two kinds of texture may not share a unit
void warmBegin(Renderer& r, GLFWwindow* win) {
    if (!r.split || getenv("NOLATER")) return; glfwWindowHint(GLFW_VISIBLE, 0); GLFWwindow* w = glfwCreateWindow(16, 16, "", nullptr, win); glfwWindowHint(GLFW_VISIBLE, 1); if (!w) return;      // then all are compiled before the first picture, as in the speed test
    job = new Warmer; job->win = w; r.late = true; r.warmFirst();
}
// What every picture needs. There is no world yet: a triangle at the origin, laid out like the still world's or a placed model's, stands in for it.
void Renderer::warmFirst() {
    programs(true); programsOn = true; glFinish(); load::busyBeside(true); job->first = std::thread([this] {
        const double t0 = nowSeconds(); glfwMakeContextCurrent(job->win); programs(false); for (int k = 0; k < NBAND; k++) pStill[NCLASS - 1][k] = compileStill(NCLASS - 1, k); const double t1 = nowSeconds();
        GLuint va[2], b[3], t[4], fb[2]; glGenVertexArrays(2, va); glGenBuffers(3, b); glGenTextures(4, t); glGenFramebuffers(2, fb); const std::vector<uint8_t> none(65536, 0); glBindBuffer(GL_UNIFORM_BUFFER, b[0]); glBufferData(GL_UNIFORM_BUFFER, 65536, none.data(), GL_STATIC_DRAW); glBindBufferBase(GL_UNIFORM_BUFFER, 0, b[0]);
        for (int k = 0; k < 2; k++) { glBindVertexArray(va[k]); glBindBuffer(GL_ARRAY_BUFFER, b[1]); glBufferData(GL_ARRAY_BUFFER, 4096, none.data(), GL_STATIC_DRAW); vtxLayout(); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[2]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, 64, none.data(), GL_STATIC_DRAW); if (!k) { glEnableVertexAttribArray(5); glVertexAttribPointer(5, 4, GL_UNSIGNED_SHORT, 1, 8, (void*)0); } else for (GLuint a = 5; a < 9; a++) { glEnableVertexAttribArray(a); glVertexAttribDivisor(a, 1); glVertexAttribPointer(a, 4, a < 7 ? GL_FLOAT : GL_UNSIGNED_BYTE, a > 6, 40, (void*)size_t(a == 5 ? 0 : a == 6 ? 16 : a == 7 ? 32 : 36)); } }
        const GLenum in[4] = {GL_RGBA8, GL_RGB10_A2, GL_RGBA16F, GL_DEPTH_COMPONENT32F}, f[4] = {GL_RGBA, GL_RGBA, GL_RGBA, GL_DEPTH_COMPONENT}, ty[4] = {GL_UNSIGNED_BYTE, GL_UNSIGNED_INT_2_10_10_10_REV, GL_HALF_FLOAT, GL_FLOAT}, out[3] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT0 + 1, GL_COLOR_ATTACHMENT0 + 2}, off = GL_NONE;
        glBindFramebuffer(GL_FRAMEBUFFER, fb[0]); for (int k = 0; k < 4; k++) { glBindTexture(GL_TEXTURE_2D, t[k]); glTexImage2D(GL_TEXTURE_2D, 0, GLint(in[k]), 16, 16, 0, f[k], ty[k], nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glFramebufferTexture2D(GL_FRAMEBUFFER, k < 3 ? out[k] : GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, t[k], 0); } glDrawBuffers(3, out);
        glBindFramebuffer(GL_FRAMEBUFFER, fb[1]); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, t[3], 0); glDrawBuffers(1, &off); glViewport(0, 0, 16, 16); glEnable(GL_DEPTH_TEST); glDepthFunc(GL_NEVER); glDisable(GL_CULL_FACE); glBindTexture(GL_TEXTURE_2D, 0);
        auto draw = [&](const Prog& p, bool placed, bool shadow) { if (job->stop) return; glBindFramebuffer(GL_FRAMEBUFFER, fb[shadow]); glBindVertexArray(va[placed]); glUseProgram(p.id); spread(p.id); if (placed) glDrawElementsInstanced(GL_TRIANGLES, 3, GL_UNSIGNED_INT, nullptr, 1); else glDrawElements(GL_TRIANGLES, 3, GL_UNSIGNED_INT, nullptr); while (glGetError()) {} glFinish(); };
        draw(pShS, false, true); for (int k = 0; k < 4; k++) draw(pShI[k], true, true); /* the quick ones first: they show whether the driver lets others in meanwhile */ for (int k = 0; k < NBAND; k++) draw(pStill[NCLASS - 1][k], false, false); for (int k = 0; k < 4; k++) draw(pInst[0][k], true, false); load::busyBeside(false);
        glUseProgram(0); glBindFramebuffer(GL_FRAMEBUFFER, 0); glDeleteFramebuffers(2, fb); glDeleteTextures(4, t); glBindVertexArray(0); glDeleteVertexArrays(2, va); glDeleteBuffers(3, b); glFinish(); glfwMakeContextCurrent(nullptr); fprintf(stderr, "programs for every picture: made in %.2fs, ready to draw in %.2fs, beside the start\n", t1 - t0, nowSeconds() - t1); });
}
void warmWait() { if (job && job->first.joinable()) load::away([] { job->first.join(); }); }
void Renderer::warmLater() {      // called once the general programs stand: the rest goes to the other thread
    if (!job) return; warmWait(); job->want = stillWanted(); job->left = int(job->want.size()); job->t0 = nowSeconds(); glBindVertexArray(vaoS); GLint b = 0; glGetIntegerv(GL_ELEMENT_ARRAY_BUFFER_BINDING, &b); job->index = GLuint(b);
    for (GLuint k = 0; k < 8; k++) { Attr& a = job->attr[k]; glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_ENABLED, &a.on); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_SIZE, &a.size); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_TYPE, &a.type); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_NORMALIZED, &a.norm); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_STRIDE, &a.stride); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_BUFFER_BINDING, &a.buf); glGetVertexAttribPointerv(k, GL_VERTEX_ATTRIB_ARRAY_POINTER, &a.at); }
    glFinish(); const GLuint frame = ubo; job->th = std::thread([this, frame] {
        glfwMakeContextCurrent(job->win); GLuint va = 0, fb = 0, t[4]; glGenVertexArrays(1, &va); glBindVertexArray(va); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, job->index); for (GLuint k = 0; k < 8; k++) { const Attr& a = job->attr[k]; if (!a.on) continue; glBindBuffer(GL_ARRAY_BUFFER, GLuint(a.buf)); glEnableVertexAttribArray(k); glVertexAttribPointer(k, a.size, GLenum(a.type), GLboolean(a.norm), a.stride, a.at); }
        const GLenum in[4] = {GL_RGBA8, GL_RGB10_A2, GL_RGBA16F, GL_DEPTH_COMPONENT32F}, f[4] = {GL_RGBA, GL_RGBA, GL_RGBA, GL_DEPTH_COMPONENT}, ty[4] = {GL_UNSIGNED_BYTE, GL_UNSIGNED_INT_2_10_10_10_REV, GL_HALF_FLOAT, GL_FLOAT}, out[3] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT0 + 1, GL_COLOR_ATTACHMENT0 + 2};
        glGenFramebuffers(1, &fb); glBindFramebuffer(GL_FRAMEBUFFER, fb); glGenTextures(4, t); for (int k = 0; k < 4; k++) { glBindTexture(GL_TEXTURE_2D, t[k]); glTexImage2D(GL_TEXTURE_2D, 0, GLint(in[k]), 16, 16, 0, f[k], ty[k], nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glFramebufferTexture2D(GL_FRAMEBUFFER, k < 3 ? out[k] : GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, t[k], 0); } glDrawBuffers(3, out); glViewport(0, 0, 16, 16);
        glEnable(GL_DEPTH_TEST); glDepthFunc(GL_NEVER); glDisable(GL_CULL_FACE); glBindBufferBase(GL_UNIFORM_BUFFER, 0, frame);
        for (int id : job->want) { if (job->stop) break; Prog p = compileStill(id / NBAND, id % NBAND); glUseProgram(p.id);
            spread(p.id);
            glDrawElements(GL_TRIANGLES, 3, GL_UNSIGNED_INT, nullptr); glWell("programs"); glFinish(); p.loc.clear(); std::lock_guard<std::mutex> l(job->m); job->done.push_back({id, p}); }
        glUseProgram(0); glBindFramebuffer(GL_FRAMEBUFFER, 0); glDeleteFramebuffers(1, &fb); glDeleteTextures(4, t); glDeleteVertexArrays(1, &va); glFinish(); glfwMakeContextCurrent(nullptr); job->over = true; });
}
void Renderer::warmTake() {      // once a frame
    if (!job || !job->th.joinable() || --job->wait > 0) return; std::pair<int, Prog> got{-1, {}}; { std::lock_guard<std::mutex> l(job->m); if (!job->done.empty()) { got = job->done.front(); job->done.erase(job->done.begin()); } }
    if (got.first >= 0) { pStill[got.first / NBAND][got.first % NBAND] = got.second; job->wait = 6; if (!--job->left) { late = false; fprintf(stderr, "all %zu programs for classes of materials in use after %.1fs\n", job->want.size(), nowSeconds() - job->t0); } } else if (job->over) warmEnd();
}
void warmEnd() { if (!job) return; job->stop = true; if (job->first.joinable()) job->first.join(); if (job->th.joinable()) job->th.join(); glfwDestroyWindow(job->win); delete job; job = nullptr; }
#else
void warmBegin(Renderer&, GLFWwindow*) {} void warmEnd() {} void warmWait() {} void Renderer::warmFirst() {} void Renderer::warmLater() {} void Renderer::warmTake() {}
#endif
