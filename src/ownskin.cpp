// Light under the skin of whoever stands near with a head of their own: side A's src/skin.cpp for browsers. Nothing of light.frag's plain program changes; round the faces a second small program (skinlight.glsl) lights skin and eyes anew into one target
// of whole numbers, and two passes of ownscatter.frag spread what went into the skin and lay it over the picture. No program here draws into two targets: Direct3D would have it made twice.
#include "render.h"
#include "quality.h"
#include <cmath>
#include <cstdlib>
bool stillMaking(unsigned id);      // render.cpp
struct OwnArt { using Prog = Renderer::Prog; };
static OwnArt::Prog gLight, gFirst, gLast, gSoft;
void Renderer::skinMake() { if (tierNow() < 1 || gLight.id) return; gLight = build("fs.vert", "light.frag", "#define SKIN\n"), gFirst = build("fs.vert", "ownscatter.frag", "#define FIRST\n"), gLast = build("fs.vert", "ownscatter.frag"), gSoft = build("fs.vert", "ownsoft.frag"); }
bool Renderer::skinNear() {
    static const bool off = getenv("NOSCATTER") != nullptr; skin.close = skin.near && !off; const bool on = (skin.close || skin.hair) && tierNow() > 0; skin.near = false; if (!on) return false;
    skinMake(); for (const Prog* p : {&gLight, &gFirst, &gLast, &gSoft}) if (stillMaking(p->id)) { compiled(); return false; }      // until then the plain light has to do
    if (skin.mix.w != rw || skin.mix.h != rh) {      // made when the first face comes near
        for (Tex* t : {&skin.mix, &skin.half}) if (t->id) glDeleteTextures(1, &t->id); skin.mix = target(GL_RGBA32UI, rw, rh, GL_RGBA_INTEGER, GL_UNSIGNED_INT, false); owned.pop_back(); skin.half = target(GL_RGBA16F, rw, rh, GL_RGBA, GL_HALF_FLOAT, true); owned.pop_back();
        for (int k = 0; k < 2; k++) { GLuint& f = k ? skin.fHalf : skin.fMix; if (!f) glGenFramebuffers(1, &f); glBindFramebuffer(GL_FRAMEBUFFER, f); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, (k ? skin.half : skin.mix).id, 0); const GLenum b = GL_COLOR_ATTACHMENT0; glDrawBuffers(1, &b); } bound = false; }
    return true;
}
void Renderer::scatter() {
    // how far light gets under skin, as measured (Jensen and others 2001: some 3 mm in red, 1 in green, half a one in blue) in the shape Christensen and Burley fitted to it (2015): exp(-r / d) + exp(-r / 3d) over r. K: that, seen along one line; the samples lie closer in the middle, and each stands for its own piece of the way
    static vec4 K[13]; static int taps = 0; const int n = tierNow() < 2 ? 8 : 13; if (taps != n) {
        taps = n; const float d[3] = {.80f, .27f, .135f}, end = 12; auto at = [&](float i) { return end * i * i / float((n - 1) * (n - 1)); };
        auto line = [&](float x, int c) { float s = 0; for (int k = 0; k < 160; k++) { const float y = 26 * (float(k) + .5f) * (float(k) + .5f) / 25600, r = std::sqrt(x * x + y * y); s += (std::exp(-r / d[c]) + std::exp(-r / (3 * d[c]))) / r * 52 * (float(k) + .5f) / 25600; } return s; };
        auto sum = [&](float a, float b, int c) { float s = 0; for (int k = 0; k < 24; k++) s += line(a + (b - a) * (float(k) + .5f) / 24, c) * (b - a) / 24; return s; }; vec3 w[13], all{0, 0, 0};
        for (int i = 0; i < n; i++) { const float a = i ? at(float(i) - .5f) : 0, b = at(float(i) + .5f); w[i] = vec3{sum(a, b, 0), sum(a, b, 1), sum(a, b, 2)} * (i ? 1.f : 2.f); all = all + w[i] * (i ? 2.f : 1.f); }
        for (int i = 0; i < 13; i++) K[i] = i < n ? vec4{w[i].x / all.x, w[i].y / all.y, w[i].z / all.z, at(float(i))} : vec4{0, 0, 0, 0}; }
    glEnable(GL_SCISSOR_TEST); if (skin.close) { const int* q = skin.box; glScissor(q[0], q[1], q[2] - q[0], q[3] - q[1]);
    { Prog& p = gLight; glUseProgram(p.id); int u = 0; bind(u++, GL_TEXTURE_2D, g0.id, p, "uG0"); bind(u++, GL_TEXTURE_2D, g1.id, p, "uG1"); bind(u++, GL_TEXTURE_2D, g2.id, p, "uG2"); bind(u++, GL_TEXTURE_2D, depth.id, p, "uDepth"); bind(u++, GL_TEXTURE_2D, aoB.id, p, "uAO"); bind(u++, GL_TEXTURE_2D, texLights, p, "uLights"); bind(u++, GL_TEXTURE_2D_ARRAY, shadowTex, p, "uSM"); bind(u++, GL_TEXTURE_2D, texLG, p, "uLG"); const char* vn[6] = {"uS0", "uB0", "uD0", "uS1", "uB1", "uD1"}; for (int k = 0; k < 6; k++) bind(u++, GL_TEXTURE_3D, vol[k], p, vn[k]); bind(u++, GL_TEXTURE_2D, day.on ? day.tex() : texSky, p, "uSky");
      glUniform1f(p.u("uSkin"), 6); glBindFramebuffer(GL_FRAMEBUFFER, skin.fMix); const GLuint z[4] = {0, 0, 0, 0}; glClearBufferuiv(GL_COLOR, 0, z); pass(p, skin.fMix, rw, rh); }
    for (int k = 0; k < 2; k++) { Prog& p = k ? gLast : gFirst; glUseProgram(p.id); glUniform4fv(p.u("uK"), 13, &K[0].x); glUniform4f(p.u("uBox"), float(q[0]) / float(rw), float(q[1]) / float(rh), float(q[2]) / float(rw), float(q[3]) / float(rh)); bind(0, GL_TEXTURE_2D, skin.mix.id, p, "uMix"); bind(1, GL_TEXTURE_2D, g1.id, p, "uG1"); if (k) bind(2, GL_TEXTURE_2D, skin.half.id, p, "uTex"), bind(3, GL_TEXTURE_2D, g0.id, p, "uG0"); glUniform2f(p.u("uDir"), k ? 0.f : 1.f, k ? 1.f : 0.f);
        if (k) glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); pass(p, k ? fLit : skin.fHalf, rw, rh); }
    }
    if (skin.hair) { const int* q = skin.soft; glScissor(q[0], q[1], q[2] - q[0], q[3] - q[1]);      // strands that cover a pixel in part
        glBindFramebuffer(GL_READ_FRAMEBUFFER, fLit); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, skin.fHalf); glBlitFramebuffer(q[0], q[1], q[2], q[3], q[0], q[1], q[2], q[3], GL_COLOR_BUFFER_BIT, GL_NEAREST); Prog& p = gSoft; glUseProgram(p.id); bind(0, GL_TEXTURE_2D, skin.half.id, p, "uTex"); bind(1, GL_TEXTURE_2D, g2.id, p, "uG2"); glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); pass(p, fLit, rw, rh); }
    glDisable(GL_BLEND); glDisable(GL_SCISSOR_TEST); skin.hair = false; if (skin.close) headsLens();
}
