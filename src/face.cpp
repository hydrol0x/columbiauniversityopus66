// Heads made out of Google's GNM Head (tools/person/gnm.py): three ranges, expressions, skin and eyes, one file and three pictures for each of the people in assets/person/face/people.txt; and the light that spreads under skin near by (shaders/scatter.frag).
#include <algorithm>
#include <cstring>
#include <sstream>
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
struct Head { std::string who; vec3 pivot[2]; vec3 skin, hair, brow, iris[2]; Reach r[3]; std::vector<uint8_t> raw, wig; size_t rest = 0; bool haired = false; vec3 root, tip; float grey = 0 /* share of white strands */; Reach h[3]; };      // colours: linear light; wig, h, root, tip: its hair in cards (tools/person/hair.py), if it has any
struct { bool tried = false, ok = false; std::vector<std::string> name /* of the expressions, the same for all */; std::vector<Head> head /* first the model itself, for tests, then the people */; FaceArt::Prog p, sh, hs; GLuint vao = 0, col = 0, nrm = 0, own = 0, fine = 0, strand = 0; } FC;
template <class T> T take(const uint8_t*& p) { T t; memcpy(&t, p, sizeof t); p += sizeof t; return t; }
}
static bool readFaces() {
    if (FC.tried) return !FC.head.empty();
    FC.tried = true; std::vector<std::string> who{"face"}; { std::istringstream f(readText(assetPath("assets/person/face/people.txt"))); for (std::string n; f >> n;) who.push_back(n); }
    for (auto& n : who) {
        Head h; h.who = n; auto& raw = h.raw; if (!packRead(assetPath("assets/person/face/" + n + ".bin"), raw) || raw.size() < 64 || memcmp(raw.data(), "FACE\2\0\0\0", 8)) { fprintf(stderr, "no face: %s\n", n.c_str()); if (FC.head.empty()) return false; continue; }
        const uint8_t* p = raw.data() + 8; for (auto& q : h.pivot) q = take<vec3>(p); std::vector<std::string> e; for (uint32_t k = take<uint32_t>(p); k; k--) { const int l = take<uint8_t>(p); e.emplace_back((const char*)p, size_t(l)); p += l; } for (vec3* q : {&h.skin, &h.hair, &h.brow, &h.iris[0], &h.iris[1]}) *q = take<vec3>(p);
        if (FC.head.empty()) FC.name = e; else if (e != FC.name) { fprintf(stderr, "face %s has other expressions\n", n.c_str()); continue; } h.rest = size_t(p - raw.data());
        if (&n != &who[0] && packRead(assetPath("assets/person/face/" + n + "_hair.bin"), h.wig) && h.wig.size() > 64 && !memcmp(h.wig.data(), "HAIR\1\0\0\0", 8)) { const uint8_t* q = h.wig.data() + 8; h.root = take<vec3>(q); h.tip = take<vec3>(q); h.grey = take<float>(q); h.haired = true; } FC.head.push_back(std::move(h)); }
    return true;
}
int faceShape(const char* n) { readFaces(); for (size_t k = 0; k < FC.name.size(); k++) if (FC.name[k] == n) return int(k); return -1; }
int faceOf(const char* who, vec3* skin) { readFaces(); for (size_t k = 1; k < FC.head.size(); k++) if (FC.head[k].who == who) { if (skin) *skin = FC.head[k].skin; return int(k) + 1; } return 0; }
void Renderer::loadFaces() {
    static bool once = false; if (once || !readFaces()) return; once = true;
    std::vector<Corner> v; std::vector<uint32_t> i; std::vector<std::string> c, n; for (auto& h : FC.head) { const uint8_t* p = h.raw.data() + h.rest; if (&h != &FC.head[0]) c.push_back(assetPath("assets/person/face/" + h.who + "_c.jpg")), n.push_back(assetPath("assets/person/face/" + h.who + "_n.jpg")); for (auto& r : h.r) {
        r.base = uint32_t(v.size()); r.first = uint32_t(i.size()); r.corners = take<uint32_t>(p); r.count = take<uint32_t>(p); r.solid = take<uint32_t>(p); r.shapes = take<uint32_t>(p); r.tex = 0; v.resize(r.base + r.corners); memcpy(&v[r.base], p, r.corners * sizeof(Corner)); p += r.corners * sizeof(Corner); for (uint32_t k = 0; k < r.count; k++) i.push_back(r.base + take<uint32_t>(p));
        if (r.shapes) { const size_t m = size_t(r.shapes) * r.corners * 2; const int y = int((m + 2047) / 2048); std::vector<int16_t> t(size_t(y) * 2048 * 4); memcpy(t.data(), p, m * 8); p += m * 8; glGenTextures(1, &r.tex); glBindTexture(GL_TEXTURE_2D, r.tex); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA16I, 2048, y, 0, GL_RGBA_INTEGER, GL_SHORT, t.data()); for (GLenum q : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, q, GL_NEAREST); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, q, GL_CLAMP_TO_EDGE); } }
        if (h.haired) { const uint8_t* q = h.wig.data() + 36; for (int l = 0; l < 3; l++) { Reach& r = h.h[l]; r.base = uint32_t(v.size()); r.first = uint32_t(i.size()); r.corners = take<uint32_t>(q); r.count = r.solid = take<uint32_t>(q); const uint32_t s = take<uint32_t>(q); r.shapes = 0; r.tex = 0; v.resize(r.base + r.corners); memcpy(&v[r.base], q, r.corners * sizeof(Corner)); q += r.corners * sizeof(Corner); for (uint32_t k = 0; k < r.count; k++) i.push_back(r.base + take<uint32_t>(q));
            for (uint32_t k = 0; k < s && k < h.r[l].corners; k++) { Corner& c_ = v[h.r[l].base + k]; if (!c_.x[0]) c_.x[1] = uint8_t(c_.x[1] * q[k] / 255); } q += (s + 3) & ~3u; }      /* and the skin gets the shade of the hair over it */ std::vector<uint8_t>().swap(h.wig); }
        std::vector<uint8_t>().swap(h.raw); }
    { const int q = web && texSize < 1024 ? 2 : 1; const std::string at = "assets/person/face/"; if (!c.empty()) loadArray(FC.col, c, 2048 / q, bc, 0), loadArray(FC.own, n, 1024 / q, bc, 1); loadArray(FC.nrm, {assetPath(at + "skin_n.jpg")}, 4096 / q, bc, 1); loadArray(FC.fine, {assetPath(at + "fine_0eye_n.jpg"), assetPath(at + "fine_1hair_n.jpg")}, 1024 / q, bc, 1); bool any = false; for (auto& h : FC.head) any |= h.haired; if (any) loadArray(FC.strand, {assetPath(at + "hair_s.png")}, 2048 / q, bc, 1); }      // of their own size whatever the rest of the world has: there are few of them and they are looked at from near by
    FC.p = build("face.vert", "face.frag"); FC.sh = build("face.vert", "face.frag", "#define SHADOW\n"); FC.hs = build("face.vert", "face.frag", "#define SHADOW\n#define HAIR\n");
    glGenVertexArrays(1, &FC.vao); glBindVertexArray(FC.vao); GLuint b[2]; glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(v.size() * sizeof(Corner)), v.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(i.size() * 4), i.data(), GL_STATIC_DRAW);
    const auto at = [](GLuint k, int n, GLenum t, bool nm, size_t o) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, n, t, nm, sizeof(Corner), (void*)o); }; at(0, 3, GL_FLOAT, 0, 0); at(1, 4, GL_INT_2_10_10_10_REV, 1, 12); at(2, 4, GL_INT_2_10_10_10_REV, 1, 16); at(3, 2, GL_UNSIGNED_SHORT, 1, 20); at(4, 4, GL_UNSIGNED_BYTE, 0, 24); at(5, 4, GL_UNSIGNED_BYTE, 1, 28); at(6, 4, GL_UNSIGNED_BYTE, 0, 32); glBindVertexArray(0); FC.ok = true;
}
// range: which of the three meshes, and four times that of the hair, -1 not at all; a head at a time, there are few with one of their own
void Renderer::drawFaces(Prog& p, const std::function<int(const PersonDraw&)>& range, bool shadow) {
    bool any = false; for (int k = 0; k < folk.n && !any; k++) any = people[size_t(k)].face && range(people[size_t(k)]) >= 0; if (!any || !FC.ok) return;
    glUseProgram(p.id); glBindVertexArray(FC.vao); bind(0, GL_TEXTURE_2D, folk.bones, p, "uBones"); if (!shadow) bind(2, GL_TEXTURE_2D_ARRAY, FC.col, p, "uSkinC"), bind(3, GL_TEXTURE_2D_ARRAY, FC.nrm, p, "uSkinN"), bind(4, GL_TEXTURE_2D_ARRAY, FC.fine, p, "uFine"), bind(5, GL_TEXTURE_2D_ARRAY, FC.own, p, "uOwn"); if (!shadow || &p == &FC.hs) bind(6, GL_TEXTURE_2D_ARRAY, FC.strand ? FC.strand : FC.fine, p, "uStrand"); glDisable(GL_CULL_FACE);
    for (int k = 0; k < folk.n; k++) { const PersonDraw& d = people[size_t(k)]; const int both = d.face ? range(d) : -1, l = both & 3, lh = both >> 2; if (both < 0 || (!shadow && d.noHead)) continue; const size_t who = size_t((d.face & 127) - 1); if (who >= FC.head.size()) continue; const Head& H = FC.head[who]; const bool grey = d.face > 127 || !who; if (&p == &FC.hs && (!H.haired || grey)) continue; const Reach& r = &p == &FC.hs ? H.h[lh] : H.r[l]; glUniform3fv(p.u("uPivot"), 2, &H.pivot[0].x); vec4 mien[8]; for (auto& q : mien) q = {0, 0, 0, 0}; int n = 0; if (r.shapes) for (int q = 0; q < int(r.shapes) && n < 8; q++) if (d.mien[q] != 0) mien[n++] = {float(q), d.mien[q], 0, 0};
        bind(1, GL_TEXTURE_2D, r.tex ? r.tex : H.r[0].tex, p, "uShapes"); glUniform1i(p.u("uRow"), k); glUniform1i(p.u("uBase"), int(r.base)); glUniform1i(p.u("uCount"), int(r.corners)); glUniform4fv(p.u("uMien"), 8, &mien[0].x); glUniform2f(p.u("uGaze"), d.gaze.x, d.gaze.y);
        if (!shadow) { glUniform1i(p.u("uTone"), grey ? -1 : int(who) - 1); glUniform3fv(p.u("uIris"), 2, &H.iris[0].x); glUniform1f(p.u("uPupil"), 3.f - 1.25f * clampf(F.sunDir.z * 6 + 1, 0, 1)); glUniform3f(p.u("uHair"), H.hair.x, H.hair.y, H.hair.z); glUniform3f(p.u("uBrow"), H.brow.x, H.brow.y, H.brow.z); }
        const uint32_t count = shadow ? r.solid : r.count; glDrawElements(GL_TRIANGLES, GLsizei(count), GL_UNSIGNED_INT, (void*)(size_t(r.first) * 4)); gMeter.draws++; gMeter.tris += long(count / 3); stats[1]++; stats[2] += int(count / 3); if (gPeopleCost.on) { gPeopleCost.draws += !shadow; (shadow ? gPeopleCost.casts : gPeopleCost.tris) += int(count / 3); }
        if (!shadow && H.haired && !grey && !d.capOn) { const Reach& w = H.h[lh]; glUniform1i(p.u("uBase"), int(w.base)); glUniform1i(p.u("uCount"), int(w.corners)); const vec4 none[8] = {}; glUniform4fv(p.u("uMien"), 8, &none[0].x); glUniform3fv(p.u("uRoot"), 1, &H.root.x); glUniform3fv(p.u("uTip"), 1, &H.tip.x); glUniform1f(p.u("uGrey"), H.grey); glDrawElements(GL_TRIANGLES, GLsizei(w.count), GL_UNSIGNED_INT, (void*)(size_t(w.first) * 4)); gMeter.draws++; gMeter.tris += long(w.count / 3); stats[1]++; stats[2] += int(w.count / 3); if (gPeopleCost.on) gPeopleCost.draws++, gPeopleCost.tris += int(w.count / 3); } }
    glEnable(GL_CULL_FACE); glBindVertexArray(0);
}
static const float HAIR_NEAR = 1.6f, HAIR_MID = 6;      // metres, at a field of view of 55 degrees: from there on the hair is drawn in its second and third mesh
void Renderer::seeFaces(const Camera& cam) {
    bool any = false; for (auto& d : people) any |= d.face > 0; if (!any) return; loadFaces(); const float k = std::tan(cam.fov * PI / 360) / .52f;
    int* b = skin.box; b[0] = rw; b[1] = rh; b[2] = b[3] = 0;      // where in the picture light is spread under the skin: round everybody near who has such a head
    for (auto& d : people) if (d.face > 1 && d.face < 128 && length(d.at + vec3{0, 0, 1.6f * d.height} - cam.p) < 6.5f) { bool behind = false; float q[4] = {1, 1, -1, -1}; for (int k_ = 0; k_ < 8; k_++) { const vec4 c = F.vp * vec4{d.at.x + (k_ & 1 ? .6f : -.6f), d.at.y + (k_ & 2 ? .6f : -.6f), d.at.z + (k_ & 4 ? 2.f : -.1f) * d.height, 1}; if (c.w < .05f) { behind = true; break; } q[0] = std::min(q[0], c.x / c.w); q[1] = std::min(q[1], c.y / c.w); q[2] = std::max(q[2], c.x / c.w); q[3] = std::max(q[3], c.y / c.w); }
        if (behind) q[0] = q[1] = -1, q[2] = q[3] = 1; b[0] = std::min(b[0], int((clampf(q[0], -1, 1) * .5f + .5f) * float(rw))); b[1] = std::min(b[1], int((clampf(q[1], -1, 1) * .5f + .5f) * float(rh))); b[2] = std::max(b[2], int((clampf(q[2], -1, 1) * .5f + .5f) * float(rw) + 1)); b[3] = std::max(b[3], int((clampf(q[3], -1, 1) * .5f + .5f) * float(rh) + 1)); }
    b[2] = std::min(b[2], rw); b[3] = std::min(b[3], rh); skin.near = b[2] > b[0] && b[3] > b[1];
    drawFaces(FC.p, [&](const PersonDraw& d) { const float z = length(d.at + vec3{0, 0, 1.6f * d.height} - cam.p) * k; return (z < 2.4f ? 0 : z < 8 ? 1 : 2) + 4 * (z < HAIR_NEAR ? 0 : z < HAIR_MID ? 1 : 2); }, false);
}
void Renderer::castFaces(const mat4& m, int map) { if (!FC.ok) return; glUseProgram(FC.sh.id); glUniformMatrix4fv(FC.sh.u("uLVP"), 1, 0, m.m); const auto range = [&](const PersonDraw&) { return map ? 10 : 5; }; drawFaces(FC.sh, range, true); if (FC.strand) { glUseProgram(FC.hs.id); glUniformMatrix4fv(FC.hs.u("uLVP"), 1, 0, m.m); drawFaces(FC.hs, range, true); } }
