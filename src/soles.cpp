#include "soles.h"
#include "gl.h"
#include "meter.h"
#include "person.h"
#include "render.h"
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <vector>
// heel and ball of the foot on the sole of one shoe, in the world, off the bones as they are now
static void sole(const PersonDraw& d, int k, vec3& heel, vec3& ball) {
    const float over = d.height * d.wide, c = std::cos(d.yaw), n = std::sin(d.yaw); for (int e = 0; e < 2; e++) { const int b = (k ? 36 : 32) + e /* the foot and its front part: THIGH in person.cpp, and two on */; const float* m = d.now.m[b]; vec3 p = personRestOf(d.build, b); p.z = 0; if (!e) p.x -= .062f;
        const vec3 q{(m[0] * p.x + m[1] * p.y + m[2] * p.z + m[3]) * over, (m[4] * p.x + m[5] * p.y + m[6] * p.z + m[7]) * over, (m[8] * p.x + m[9] * p.y + m[10] * p.z + m[11]) * d.height}; (e ? ball : heel) = d.at + vec3{q.x * c - q.y * n, q.x * n + q.y * c, q.z}; }
}
// One draw for all: a box for each shoe within 25 m. What stands there (the nearest first when there are too many) is read off the bones, so a lifted foot loses its crack by itself
void Soles::all(Renderer& r, const Camera* seen) {      // seen: nullptr: only the program
    static Renderer::Prog p; if (!p.id) p = r.build("sole.vert", "sole.frag"); if (!seen) return; const Camera& cam = *seen;
    static const bool off = getenv("NOSOLES"); if (off || r.idPass || r.people.empty() || !personBuilds()) return; struct Shoe { float a[4], b[4]; }; static std::vector<Shoe> l; l.clear(); static std::vector<std::pair<float, uint32_t>> near; near.clear(); const vec3 fw = cam.dir();
    for (size_t k = 0; k < r.people.size(); k++) { const vec3 d = r.people[k].at - cam.p; const float far = length(d); if (far < 25 && dot(d, fw) > -2.f) near.push_back({far, uint32_t(k)}); } if (near.empty()) return; std::sort(near.begin(), near.end()); if (near.size() > 100) near.resize(100);
    for (auto& n : near) { const PersonDraw& d = r.people[n.second]; for (int k = 0; k < 2; k++) { vec3 h, b; sole(d, k, h, b); const float up = std::min(h.z, b.z) - d.at.z; h = h - cam.p; b = b - cam.p; l.push_back({{h.x, h.y, h.z, d.height * d.wide}, {b.x, b.y, b.z, std::min(up, .5f)}}); } } if (l.empty()) return;
    static GLuint vao = 0, vbo = 0; if (!r.madeYet(p)) return; if (!vao) { glGenVertexArrays(1, &vao); glGenBuffers(1, &vbo); glBindVertexArray(vao); glBindBuffer(GL_ARRAY_BUFFER, vbo); for (GLuint k = 0; k < 2; k++) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, 4, GL_FLOAT, 0, sizeof(Shoe), (void*)(size_t(k) * 16)); glVertexAttribDivisor(k, 1); } }
    glUseProgram(p.id); r.bind(0, GL_TEXTURE_2D, r.depth.id, p, "uDepth"); glBindFramebuffer(GL_FRAMEBUFFER, r.fAOB); glViewport(0, 0, r.ao.w, r.ao.h); glDisable(GL_DEPTH_TEST); glEnable(GL_CULL_FACE); glCullFace(GL_FRONT); glEnable(GL_BLEND); glBlendFunc(GL_ZERO, GL_SRC_COLOR); glBindVertexArray(vao); glBindBuffer(GL_ARRAY_BUFFER, vbo);
    glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(l.size() * sizeof(Shoe)), l.data(), GL_STREAM_DRAW); glDrawArraysInstanced(GL_TRIANGLES, 0, 36, GLsizei(l.size())); gMeter.draws++; gMeter.tris += long(l.size()) * 12; glDisable(GL_BLEND); glCullFace(GL_BACK); glDisable(GL_CULL_FACE); glBindVertexArray(0);
}
