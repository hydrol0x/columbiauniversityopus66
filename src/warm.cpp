// The first start on a machine: compiling the programs for all classes of materials (matclass.cpp) can take a minute. So walking begins with the one program that knows every material, and a second context, which shares textures,
// buffers and programs with the window, compiles the others beside it. Drivers finish a program only when it first draws, so each draws one triangle there that no pixel can pass, into a small picture of the same formats. Each is
// put to use when it is ready, a few frames apart. Both ways draw the same picture. At later starts the programs come from the driver's cache or ours (progFile in render.cpp), and all this is over in a moment.
#include "matclass.h"
#include "render.h"
#include "warm.h"
#ifndef __EMSCRIPTEN__
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <atomic>
#include <mutex>
struct Attr { GLint on, size, type, norm, stride, buf; void* at; };
struct Warmer { GLFWwindow* win = nullptr; std::thread th; std::mutex m; std::vector<std::pair<int, Renderer::Prog>> done; std::atomic<bool> stop{false}, over{false}; std::vector<int> want; Attr attr[8]; GLuint index = 0; int left = 0, wait = 0; double t0 = 0; };
static Warmer* job = nullptr;
void warmBegin(Renderer& r, GLFWwindow* win) {
    if (!r.split || getenv("NOLATER")) return; glfwWindowHint(GLFW_VISIBLE, 0); GLFWwindow* w = glfwCreateWindow(16, 16, "", nullptr, win); glfwWindowHint(GLFW_VISIBLE, 1); if (!w) return;      // then all are compiled before the first picture, as in the speed test
    job = new Warmer; job->win = w; r.late = true;
}
void Renderer::warmLater() {      // called once the general programs stand: the rest goes to the other thread
    if (!job) return; job->want = stillWanted(); job->left = int(job->want.size()); job->t0 = nowSeconds(); glBindVertexArray(vaoS); GLint b = 0; glGetIntegerv(GL_ELEMENT_ARRAY_BUFFER_BINDING, &b); job->index = GLuint(b);
    for (GLuint k = 0; k < 8; k++) { Attr& a = job->attr[k]; glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_ENABLED, &a.on); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_SIZE, &a.size); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_TYPE, &a.type); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_NORMALIZED, &a.norm); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_STRIDE, &a.stride); glGetVertexAttribiv(k, GL_VERTEX_ATTRIB_ARRAY_BUFFER_BINDING, &a.buf); glGetVertexAttribPointerv(k, GL_VERTEX_ATTRIB_ARRAY_POINTER, &a.at); }
    glFinish(); const GLuint frame = ubo; job->th = std::thread([this, frame] {
        glfwMakeContextCurrent(job->win); GLuint va = 0, fb = 0, t[4]; glGenVertexArrays(1, &va); glBindVertexArray(va); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, job->index); for (GLuint k = 0; k < 8; k++) { const Attr& a = job->attr[k]; if (!a.on) continue; glBindBuffer(GL_ARRAY_BUFFER, GLuint(a.buf)); glEnableVertexAttribArray(k); glVertexAttribPointer(k, a.size, GLenum(a.type), GLboolean(a.norm), a.stride, a.at); }
        const GLenum in[4] = {GL_RGBA8, GL_RGB10_A2, GL_RGBA16F, GL_DEPTH_COMPONENT32F}, f[4] = {GL_RGBA, GL_RGBA, GL_RGBA, GL_DEPTH_COMPONENT}, ty[4] = {GL_UNSIGNED_BYTE, GL_UNSIGNED_INT_2_10_10_10_REV, GL_HALF_FLOAT, GL_FLOAT}, out[3] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT0 + 1, GL_COLOR_ATTACHMENT0 + 2};
        glGenFramebuffers(1, &fb); glBindFramebuffer(GL_FRAMEBUFFER, fb); glGenTextures(4, t); for (int k = 0; k < 4; k++) { glBindTexture(GL_TEXTURE_2D, t[k]); glTexImage2D(GL_TEXTURE_2D, 0, GLint(in[k]), 16, 16, 0, f[k], ty[k], nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glFramebufferTexture2D(GL_FRAMEBUFFER, k < 3 ? out[k] : GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, t[k], 0); } glDrawBuffers(3, out); glViewport(0, 0, 16, 16);
        glEnable(GL_DEPTH_TEST); glDepthFunc(GL_NEVER); glDisable(GL_CULL_FACE); glBindBufferBase(GL_UNIFORM_BUFFER, 0, frame);
        for (int id : job->want) { if (job->stop) break; Prog p = compileStill(id / NBAND, id % NBAND); glUseProgram(p.id);
            GLint n = 0; glGetProgramiv(p.id, GL_ACTIVE_UNIFORMS, &n); int unit = 0; for (GLint k = 0; k < n; k++) { char nm[96]; GLsizei l = 0; GLint size = 0; GLenum type = 0; glGetActiveUniform(p.id, GLuint(k), sizeof nm, &l, &size, &type, nm); const bool plain = (type >= GL_FLOAT_VEC2 && type <= GL_FLOAT_MAT4) || type == GL_FLOAT || type == GL_INT || type == GL_UNSIGNED_INT || (type >= 0x8DC6 && type <= 0x8DC8); if (plain) continue; const GLint at = glGetUniformLocation(p.id, nm); if (at >= 0) glUniform1i(at, unit++); }      // two kinds of texture may not share a unit
            glDrawElements(GL_TRIANGLES, 3, GL_UNSIGNED_INT, nullptr); glWell("programs"); glFinish(); p.loc.clear(); std::lock_guard<std::mutex> l(job->m); job->done.push_back({id, p}); }
        glUseProgram(0); glBindFramebuffer(GL_FRAMEBUFFER, 0); glDeleteFramebuffers(1, &fb); glDeleteTextures(4, t); glDeleteVertexArrays(1, &va); glFinish(); glfwMakeContextCurrent(nullptr); job->over = true; });
}
void Renderer::warmTake() {      // once a frame
    if (!job || !job->th.joinable() || --job->wait > 0) return; std::pair<int, Prog> got{-1, {}}; { std::lock_guard<std::mutex> l(job->m); if (!job->done.empty()) { got = job->done.front(); job->done.erase(job->done.begin()); } }
    if (got.first >= 0) { pStill[got.first / NBAND][got.first % NBAND] = got.second; job->wait = 6; if (!--job->left) { late = false; fprintf(stderr, "all %zu programs for classes of materials in use after %.1fs\n", job->want.size(), nowSeconds() - job->t0); } } else if (job->over) warmEnd();
}
void warmEnd() { if (!job) return; job->stop = true; if (job->th.joinable()) job->th.join(); glfwDestroyWindow(job->win); delete job; job = nullptr; }
#else
// In a browser there is one context, but the driver works beside the page: two programs at a time are handed to it and taken when it says that they are done.
bool stillMaking(unsigned id);      // render.cpp
struct Warmer { std::vector<int> want; std::vector<std::pair<int, Renderer::Prog>> making; }; static Warmer job;
void warmBegin(Renderer&, GLFWwindow*) {} void warmEnd() {} void Renderer::warmLater() { job.want = stillWanted(); job.making.clear(); }
void Renderer::warmTake() {
    compiled(); for (size_t k = 0; k < job.making.size(); k++) if (!stillMaking(job.making[k].second.id)) { pStill[job.making[k].first / NBAND][job.making[k].first % NBAND] = job.making[k].second; job.making.erase(job.making.begin() + long(k)); break; }
    while (job.making.size() < 2 && !job.want.empty()) { const int id = job.want.back(); job.want.pop_back(); job.making.push_back({id, compileStill(id / NBAND, id % NBAND)}); } if (job.making.empty()) late = false, fprintf(stderr, "programs for classes of materials in use\n");
}
#endif
