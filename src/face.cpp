// Heads made out of Google's GNM Head (tools/person/gnm.py): three ranges, expressions, skin and eyes; and the light that spreads under skin near by (shaders/scatter.frag).
#include <algorithm>
#include <cstring>
#include "gl.h"
#include "load.h"
#include "meter.h"
#include "person.h"
#include "render.h"
bool packRead(const std::string& path, std::vector<uint8_t>& raw); void loadArray(GLuint& tex, const std::vector<std::string>& files, int size, bool bc, int kind);
struct FaceArt { using Prog = Renderer::Prog; };
namespace {
struct Corner { float p[3]; uint32_t n, t; uint16_t uv[2]; uint8_t b[4], w[4], x[4]; };
struct Reach { uint32_t base, corners, first, count, solid /* the rest are cards of hair */, shapes; GLuint tex; };
struct { bool tried = false, ok = false; std::vector<std::string> name; vec3 pivot[2]; Reach r[3]; FaceArt::Prog p, sh; GLuint vao = 0, col = 0, nrm = 0, fine = 0; std::vector<uint8_t> raw; const uint8_t* rest = nullptr; } FC;
template <class T> T take(const uint8_t*& p) { T t; memcpy(&t, p, sizeof t); p += sizeof t; return t; }
}
static bool readFaces() {
    if (FC.tried) return FC.rest != nullptr;
    FC.tried = true; auto& raw = FC.raw; if (!packRead(assetPath("assets/person/face/face.bin"), raw) || raw.size() < 64 || memcmp(raw.data(), "FACE", 4)) { fprintf(stderr, "no faces: assets/person/face\n"); return false; }
    const uint8_t* p = raw.data() + 8; for (auto& q : FC.pivot) q = take<vec3>(p); for (uint32_t k = take<uint32_t>(p); k; k--) { const int l = take<uint8_t>(p); FC.name.emplace_back((const char*)p, size_t(l)); p += l; } FC.rest = p; return true;
}
int faceShape(const char* n) { readFaces(); for (size_t k = 0; k < FC.name.size(); k++) if (FC.name[k] == n) return int(k); return -1; }
void Renderer::loadFaces() {
    static bool once = false; if (once || !readFaces()) return; once = true; const uint8_t* p = FC.rest;
    std::vector<Corner> v; std::vector<uint32_t> i; for (auto& r : FC.r) {
        r.base = uint32_t(v.size()); r.first = uint32_t(i.size()); r.corners = take<uint32_t>(p); r.count = take<uint32_t>(p); r.solid = take<uint32_t>(p); r.shapes = take<uint32_t>(p); r.tex = 0; v.resize(r.base + r.corners); memcpy(&v[r.base], p, r.corners * sizeof(Corner)); p += r.corners * sizeof(Corner); for (uint32_t k = 0; k < r.count; k++) i.push_back(r.base + take<uint32_t>(p));
        if (r.shapes) { const size_t n = size_t(r.shapes) * r.corners * 2; const int h = int((n + 2047) / 2048); std::vector<int16_t> t(size_t(h) * 2048 * 4); memcpy(t.data(), p, n * 8); p += n * 8; glGenTextures(1, &r.tex); glBindTexture(GL_TEXTURE_2D, r.tex); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA16I, 2048, h, 0, GL_RGBA_INTEGER, GL_SHORT, t.data()); for (GLenum q : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, q, GL_NEAREST); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, q, GL_CLAMP_TO_EDGE); } }
    { const auto of = [](std::initializer_list<const char*> l) { std::vector<std::string> v_; for (auto q : l) v_.push_back(assetPath(std::string("assets/person/face/") + q)); return v_; }; loadArray(FC.col, of({"skin_light_c.jpg", "skin_olive_c.jpg", "skin_brown_c.jpg", "skin_dark_c.jpg"}), std::min(2048, texSize * 2), bc, 0); loadArray(FC.nrm, of({"skin_n.jpg"}), std::min(4096, texSize * 4), bc, 1); loadArray(FC.fine, of({"fine_0eye_n.jpg", "fine_1hair_n.jpg"}), std::min(1024, texSize), bc, 1); }
    FC.p = build("face.vert", "face.frag"); FC.sh = build("face.vert", "face.frag", "#define SHADOW\n");
    glGenVertexArrays(1, &FC.vao); glBindVertexArray(FC.vao); GLuint b[2]; glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(v.size() * sizeof(Corner)), v.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(i.size() * 4), i.data(), GL_STATIC_DRAW);
    const auto at = [](GLuint k, int n, GLenum t, bool nm, size_t o) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, n, t, nm, sizeof(Corner), (void*)o); }; at(0, 3, GL_FLOAT, 0, 0); at(1, 4, GL_INT_2_10_10_10_REV, 1, 12); at(2, 4, GL_INT_2_10_10_10_REV, 1, 16); at(3, 2, GL_UNSIGNED_SHORT, 1, 20); at(4, 4, GL_UNSIGNED_BYTE, 0, 24); at(5, 4, GL_UNSIGNED_BYTE, 1, 28); at(6, 4, GL_UNSIGNED_BYTE, 0, 32); glBindVertexArray(0); FC.ok = true; std::vector<uint8_t>().swap(FC.raw);
}
// range: which of the three meshes, -1 not at all; a head at a time, there are few with one of their own
void Renderer::drawFaces(Prog& p, const std::function<int(const PersonDraw&)>& range, bool shadow) {
    bool any = false; for (int k = 0; k < folk.n && !any; k++) any = people[size_t(k)].face && range(people[size_t(k)]) >= 0; if (!any || !FC.ok) return;
    glUseProgram(p.id); glBindVertexArray(FC.vao); bind(0, GL_TEXTURE_2D, folk.bones, p, "uBones"); if (!shadow) bind(2, GL_TEXTURE_2D_ARRAY, FC.col, p, "uSkinC"), bind(3, GL_TEXTURE_2D_ARRAY, FC.nrm, p, "uSkinN"), bind(4, GL_TEXTURE_2D_ARRAY, FC.fine, p, "uFine"); glUniform3fv(p.u("uPivot"), 2, &FC.pivot[0].x); glDisable(GL_CULL_FACE);
    for (int k = 0; k < folk.n; k++) { const PersonDraw& d = people[size_t(k)]; const int l = d.face ? range(d) : -1; if (l < 0 || (!shadow && d.noHead)) continue; const Reach& r = FC.r[l]; vec4 mien[8]; for (auto& q : mien) q = {0, 0, 0, 0}; int n = 0; if (r.shapes) for (int q = 0; q < int(r.shapes) && n < 8; q++) if (d.mien[q] != 0) mien[n++] = {float(q), d.mien[q], 0, 0};
        bind(1, GL_TEXTURE_2D, r.tex ? r.tex : FC.r[0].tex, p, "uShapes"); glUniform1i(p.u("uRow"), k); glUniform1i(p.u("uBase"), int(r.base)); glUniform1i(p.u("uCount"), int(r.corners)); glUniform4fv(p.u("uMien"), 8, &mien[0].x); glUniform2f(p.u("uGaze"), d.gaze.x, d.gaze.y - .07f);
        if (!shadow) { glUniform1i(p.u("uTone"), d.face == 9 ? 9 : d.face - 1); const bool deep = d.face == 3 || d.face == 4; const vec3 iris[2] = {deep ? vec3{.055f, .026f, .012f} : vec3{.125f, .058f, .024f}, deep ? vec3{.085f, .040f, .017f} : vec3{.24f, .125f, .048f}}; glUniform3fv(p.u("uIris"), 2, &iris[0].x); glUniform1f(p.u("uPupil"), 3.f - 1.25f * clampf(F.sunDir.z * 6 + 1, 0, 1)); const vec3 h = d.face >= 2 && d.face != 9 ? vec3{.012f, .010f, .009f} : vec3{.030f, .021f, .016f}; glUniform3f(p.u("uHair"), h.x, h.y, h.z); const vec3 w = d.face >= 2 && d.face != 9 ? h * 1.5f : vec3{.085f, .055f, .036f}; glUniform3f(p.u("uBrow"), w.x, w.y, w.z); }
        const uint32_t count = shadow ? r.solid : r.count; glDrawElements(GL_TRIANGLES, GLsizei(count), GL_UNSIGNED_INT, (void*)(size_t(r.first) * 4)); gMeter.draws++; gMeter.tris += long(count / 3); stats[1]++; stats[2] += int(count / 3); if (gPeopleCost.on) { gPeopleCost.draws += !shadow; (shadow ? gPeopleCost.casts : gPeopleCost.tris) += int(count / 3); } }
    glEnable(GL_CULL_FACE); glBindVertexArray(0);
}
void Renderer::seeFaces(const Camera& cam) {
    bool any = false; for (auto& d : people) any |= d.face > 0; if (!any) return; loadFaces(); const float k = std::tan(cam.fov * PI / 360) / .52f;
    int* b = skin.box; b[0] = rw; b[1] = rh; b[2] = b[3] = 0;      // where in the picture light is spread under the skin: round everybody near who has such a head
    for (auto& d : people) if (d.face && d.face != 9 && length(d.at + vec3{0, 0, 1.6f * d.height} - cam.p) < 6.5f) { bool behind = false; float q[4] = {1, 1, -1, -1}; for (int k_ = 0; k_ < 8; k_++) { const vec4 c = F.vp * vec4{d.at.x + (k_ & 1 ? .6f : -.6f), d.at.y + (k_ & 2 ? .6f : -.6f), d.at.z + (k_ & 4 ? 2.f : -.1f) * d.height, 1}; if (c.w < .05f) { behind = true; break; } q[0] = std::min(q[0], c.x / c.w); q[1] = std::min(q[1], c.y / c.w); q[2] = std::max(q[2], c.x / c.w); q[3] = std::max(q[3], c.y / c.w); }
        if (behind) q[0] = q[1] = -1, q[2] = q[3] = 1; b[0] = std::min(b[0], int((clampf(q[0], -1, 1) * .5f + .5f) * float(rw))); b[1] = std::min(b[1], int((clampf(q[1], -1, 1) * .5f + .5f) * float(rh))); b[2] = std::max(b[2], int((clampf(q[2], -1, 1) * .5f + .5f) * float(rw) + 1)); b[3] = std::max(b[3], int((clampf(q[3], -1, 1) * .5f + .5f) * float(rh) + 1)); }
    b[2] = std::min(b[2], rw); b[3] = std::min(b[3], rh); skin.near = b[2] > b[0] && b[3] > b[1];
    drawFaces(FC.p, [&](const PersonDraw& d) { const float z = length(d.at + vec3{0, 0, 1.6f * d.height} - cam.p) * k; return z < 2.4f ? 0 : z < 8 ? 1 : 2; }, false);
}
void Renderer::castFaces(const mat4& m, int map) { if (!FC.ok) return; glUseProgram(FC.sh.id); glUniformMatrix4fv(FC.sh.u("uLVP"), 1, 0, m.m); drawFaces(FC.sh, [&](const PersonDraw&) { return map ? 2 : 1; }, true); }
