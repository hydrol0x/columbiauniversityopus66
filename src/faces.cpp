// Faces of players: a picture made from a photograph (web/avatar.js) lies over that of the head, and a small map moves the skin under it. docs/ONLINE.md says what is in such a file.
#include "render.h"
#include "gl.h"
#include "look.h"
#include "person.h"
#include "stb_image.h"
#include <array>
#include <cmath>
#include <cstdlib>
#include <cstring>
// the places of the head as it was made, under each cell of the map: how the skin turns when it is moved follows from them. corners: three to a triangle, each with its place in the picture and in space
void faceGround(std::vector<vec3>& out, const std::vector<std::array<float, 5>>& c) {
    const int N = Renderer::SHAPE; out.assign(size_t(N) * N, {0, 0, -1});
    for (size_t t = 0; t + 2 < c.size(); t += 3) {
        float x[3], y[3]; for (int k = 0; k < 3; k++) { x[k] = (c[t + k][0] - FACE_U) / FACE_S * N - .5f; y[k] = (c[t + k][1] - FACE_V) / FACE_S * N - .5f; }
        const float det = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0]); if (std::fabs(det) < 1e-12f) continue;
        for (int j = std::max(0, int(std::ceil(std::min({y[0], y[1], y[2]})))); j <= std::min(N - 1, int(std::floor(std::max({y[0], y[1], y[2]})))); j++) for (int i = std::max(0, int(std::ceil(std::min({x[0], x[1], x[2]})))); i <= std::min(N - 1, int(std::floor(std::max({x[0], x[1], x[2]})))); i++) {
            const float u = ((i - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (j - y[0])) / det, v = ((x[1] - x[0]) * (j - y[0]) - (i - x[0]) * (y[1] - y[0])) / det; if (u < 0 || v < 0 || u + v > 1) continue;
            const auto q = [&](size_t a) { return c[t][a] * (1 - u - v) + c[t + 1][a] * u + c[t + 2][a] * v; }; out[size_t(j) * N + size_t(i)] = {q(2), q(3), q(4)}; }
    }
}
static std::vector<bool> pictured; bool facePictured(int slot) { return slot >= 0 && slot < int(pictured.size()) && pictured[size_t(slot)]; }
void Renderer::setFace(int slot, const uint8_t* rgba, const int8_t* shape) {
    auto& f = folk; if (!f.on || slot < 0 || slot >= faceSlots || !rgba) return; if (pictured.size() <= size_t(slot)) pictured.resize(size_t(slot) + 1); pictured[size_t(slot)] = rgba[3] > 127; int levels = 1; while (FACE >> levels) levels++;
    if (!f.face) {      // nobody had one until now
        glGenTextures(1, &f.face); glBindTexture(GL_TEXTURE_2D_ARRAY, f.face); for (int l = 0; l < levels; l++) glTexImage3D(GL_TEXTURE_2D_ARRAY, l, 0x8C43 /* sRGB8_A8 */, FACE >> l, FACE >> l, faceSlots, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr);
        glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_LEVEL, levels - 1); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        glGenTextures(1, &f.shape); glBindTexture(GL_TEXTURE_2D_ARRAY, f.shape); const std::vector<int8_t> none(size_t(SHAPE) * SHAPE * 8 * size_t(faceSlots), 0); glTexImage3D(GL_TEXTURE_2D_ARRAY, 0, 0x8F97 /* RGBA8_SNORM */, SHAPE, SHAPE, faceSlots * 2, 0, GL_RGBA, GL_BYTE, none.data());
        glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_LEVEL, 0); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        for (GLuint t : {f.face, f.shape}) { glBindTexture(GL_TEXTURE_2D_ARRAY, t); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); }
    }
    // The smaller pictures are made here: the card would make those of all slots anew. Light is what is averaged, not its code.
    static const std::array<float, 256> lin = [] { std::array<float, 256> t; for (int k = 0; k < 256; k++) { const float s = float(k) / 255; t[size_t(k)] = s < .04045f ? s / 12.92f : std::pow((s + .055f) / 1.055f, 2.4f); } return t; }();
    static const std::array<uint8_t, 4097> code = [] { std::array<uint8_t, 4097> t; for (int k = 0; k <= 4096; k++) { const float l = float(k) / 4096; t[size_t(k)] = uint8_t((l < .0031308f ? l * 12.92f : 1.055f * std::pow(l, 1 / 2.4f) - .055f) * 255 + .5f); } return t; }();
    glBindTexture(GL_TEXTURE_2D_ARRAY, f.face); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); std::vector<uint8_t> a(rgba, rgba + size_t(FACE) * FACE * 4), b;
    for (int l = 0, s = FACE; l < levels; l++, s /= 2) {
        glTexSubImage3D(GL_TEXTURE_2D_ARRAY, l, 0, 0, slot, s, s, 1, GL_RGBA, GL_UNSIGNED_BYTE, a.data()); if (s == 1) break;
        const size_t h = size_t(s / 2), n = size_t(s) * 4; b.resize(h * h * 4); for (size_t y = 0; y < h; y++) for (size_t x = 0; x < h; x++) for (size_t c = 0; c < 4; c++) { const uint8_t* p = &a[y * 2 * n + x * 8 + c]; b[(y * h + x) * 4 + c] = c == 3 ? uint8_t((p[0] + p[4] + p[n] + p[n + 4] + 2) / 4) : code[size_t((lin[p[0]] + lin[p[4]] + lin[p[n]] + lin[p[n + 4]]) * 1024 + .5f)]; } a.swap(b);
    }
    const int N = SHAPE; std::vector<int8_t> m(size_t(N) * N * 4, 0), t = m;
    if (shape) for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) {
        const size_t k = size_t(j) * N + size_t(i); for (size_t c = 0; c < 3; c++) m[k * 4 + c] = std::max<int8_t>(shape[k * 3 + c], -127);
        if (i < 1 || j < 1 || i > N - 2 || j > N - 2) continue; const size_t q[4] = {k + 1, k - 1, k + size_t(N), k - size_t(N)}; bool all = true; for (size_t e : q) all &= f.skin.size() > e && f.skin[e].z > 0; if (!all) continue;
        const auto by = [&](size_t e) { return vec3{float(shape[e * 3]), float(shape[e * 3 + 1]), float(shape[e * 3 + 2])} * (.03f / 127); }; const vec3 u = f.skin[q[0]] - f.skin[q[1]], v = f.skin[q[2]] - f.skin[q[3]], n0 = cross(u, v), n1 = cross(u + by(q[0]) - by(q[1]), v + by(q[2]) - by(q[3]));
        const float l0 = length(n0), l1 = length(n1); if (l0 < 1e-9f || l1 < 1e-9f) continue; vec3 d = n1 * (1 / l1) - n0 * (1 / l0); const vec3 out = f.skin[k] - vec3{0, 0, 1.62f}; if (dot(n0, out) < 0) d = d * -1.f; const float w[3] = {d.x, d.y, d.z}; for (size_t c = 0; c < 3; c++) t[k * 4 + c] = int8_t(std::lround(clampf(w[c] * .5f, -1, 1) * 127));
    }
    glBindTexture(GL_TEXTURE_2D_ARRAY, f.shape); glTexSubImage3D(GL_TEXTURE_2D_ARRAY, 0, 0, 0, slot * 2, N, N, 1, GL_RGBA, GL_BYTE, m.data()); glTexSubImage3D(GL_TEXTURE_2D_ARRAY, 0, 0, 0, slot * 2 + 1, N, N, 1, GL_RGBA, GL_BYTE, t.data()); glBindTexture(GL_TEXTURE_2D_ARRAY, 0);
}
// In a list of --shots, for the last person named:  smile .6   the corners of the mouth up and out, the cheeks and the lower lids after them, as for a photographer; the picture of the head stays as it is (alpha 0 in that of the face)  |  look {"body":1,...}  |  photo FILE   a face as docs/ONLINE.md describes it (the word "face" is that of the heads in face.cpp), "photo off" takes it away again
bool faceLine(const std::string& l, Renderer& r) {
    static int slot = 0; if (float k = 0; sscanf(l.c_str(), "smile %f", &k) == 1 && !r.people.empty()) {
        const int N = Renderer::SHAPE; std::vector<int8_t> m(size_t(N) * N * 3, 0); const std::vector<uint8_t> none(size_t(Renderer::FACE) * Renderer::FACE * 4, 0);
        for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { const float u = FACE_U + FACE_S * (i + .5f) / N, v = FACE_V + FACE_S * (j + .5f) / N - .498f, a = std::fabs(v), side = v < 0 ? 1.f : -1.f; const auto at = [&](float u0, float a0, float ru, float ra) { const float x = (u - u0) / ru, y = (a - a0) / ra; return std::exp(-x * x - y * y); };
            const float c = at(.712f, .047f, .030f, .026f), q = at(.640f, .078f, .036f, .036f), lid = at(.538f, .068f, .014f, .032f), lip = at(.712f, 0, .022f, .028f); const float mm[3] = {-2.6f * c + 2.2f * q - 1.0f * lip, side * (3.0f * c + .8f * q), 3.8f * c + 2.6f * q + .9f * lid - .3f * lip}; for (int e = 0; e < 3; e++) m[(size_t(j) * N + size_t(i)) * 3 + size_t(e)] = int8_t(std::lround(clampf(mm[e] * k * 127 / 30, -127, 127))); }
        r.setFace(slot, none.data(), m.data()); r.people.back().photo = slot; slot = (slot + 1) % r.faceSlots; return true; }
    const bool look = l.rfind("look ", 0) == 0; if (!look && l.rfind("photo ", 0)) return false; if (r.people.empty()) { fprintf(stderr, "%s: nobody is there\n", l.substr(0, l.find(' ')).c_str()); return true; } PersonDraw& d = r.people.back(); const std::string what = l.substr(look ? 5 : 6);
    if (look) { const int was = d.build; if (!lookDraw(what, d)) fprintf(stderr, "not a look: %s\n", what.c_str()); else if (!personAgain(d) && d.build != was) fprintf(stderr, "look: STOP, body %d on the bones of body %d: this person line cannot be posed anew; name the body behind its season, as winter%d\n", int(d.build), was, int(d.build)), exit(2); return true; }
    if (what == "off") { d.photo = -1; return true; }
    std::vector<uint8_t> f; uint32_t n = 0; if (readFile(what, f) && f.size() > 12 && !memcmp(f.data(), "FACE", 4)) memcpy(&n, &f[8], 4); const size_t S = size_t(Renderer::SHAPE) * Renderer::SHAPE * 3; if (!n || n > f.size() || f.size() < 12 + size_t(n) + S) { fprintf(stderr, "not a face: %s\n", what.c_str()); return true; }
    int w = 0, h = 0, c = 0; uint8_t* px = stbi_load_from_memory(&f[12], int(n), &w, &h, &c, 4); if (px && w == Renderer::FACE && h == w) { r.setFace(slot, px, (const int8_t*)&f[12 + n]); d.photo = slot; slot = (slot + 1) % r.faceSlots; } else fprintf(stderr, "no picture in %s\n", what.c_str()); stbi_image_free(px); return true;
}
