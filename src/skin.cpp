// Light under the skin of whoever stands near with a head of face.cpp: shaders/light.frag keeps the diffuse light of skin apart, two passes of shaders/scatter.frag spread it by millimetres.
// For comparing: NOSCATTER=1 leaves all of it out, a line "skin .01 0" in a list of pictures (a share of the true way) shades the same but spreads nothing.
#include "render.h"
#include <cmath>
#include <cstdlib>
bool Renderer::skinNear() {
    static const bool off = getenv("NOSCATTER") != nullptr; const bool on = skin.near && !off && !web /* there light.frag has one picture to write to: browsers on Windows make a program a second time when it is used with two */; skin.near = false; if (!on) return false;
    if (!skin.p.id) skin.p = build("fs.vert", "scatter.frag");
    if (skin.light.w != rw || skin.light.h != rh) {      // made when the first face comes near
        for (Tex* t : {&skin.light, &skin.half}) { if (t->id) glDeleteTextures(1, &t->id); *t = target(GL_RGBA16F, rw, rh, GL_RGBA, GL_HALF_FLOAT, true); owned.pop_back(); }
        if (!skin.fb) glGenFramebuffers(1, &skin.fb), glGenFramebuffers(1, &skin.fHalf);
        const GLenum b[2] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT0 + 1}; glBindFramebuffer(GL_FRAMEBUFFER, skin.fHalf); glFramebufferTexture2D(GL_FRAMEBUFFER, b[0], GL_TEXTURE_2D, skin.half.id, 0); glDrawBuffers(1, b); glBindFramebuffer(GL_FRAMEBUFFER, skin.fb); glFramebufferTexture2D(GL_FRAMEBUFFER, b[1], GL_TEXTURE_2D, skin.light.id, 0); glDrawBuffers(2, b); }
    glBindFramebuffer(GL_FRAMEBUFFER, skin.fb); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, lit.id, 0); return true;
}
void Renderer::scatter() {
    // how far light gets under skin, as measured (Jensen and others 2001: some 3 mm in red, 1 in green, half a one in blue) in the shape Christensen and Burley fitted to it (2015): exp(-r / d) + exp(-r / 3d) over r. K: that, seen along one line; the samples lie closer in the middle, and each stands for its own piece of the way
    static vec4 K[13]; static float made = -1; if (made != skinTry[0]) {
        made = skinTry[0]; const float d[3] = {.80f, .27f, .135f}, end = 12; auto at = [&](float i) { return end * i * i / 144; };
        auto line = [&](float x, int c) { float s = 0; for (int k = 0; k < 160; k++) { const float y = 26 * (float(k) + .5f) * (float(k) + .5f) / 25600, r = std::sqrt(x * x + y * y); s += (std::exp(-r / d[c]) + std::exp(-r / (3 * d[c]))) / r * 52 * (float(k) + .5f) / 25600; } return s; };
        auto sum = [&](float a, float b, int c) { float s = 0; for (int k = 0; k < 24; k++) s += line(a + (b - a) * (float(k) + .5f) / 24, c) * (b - a) / 24; return s; }; vec3 w[13], all{0, 0, 0};
        for (int i = 0; i < 13; i++) { const float a = i ? at(float(i) - .5f) : 0, b = at(float(i) + .5f); w[i] = vec3{sum(a, b, 0), sum(a, b, 1), sum(a, b, 2)} * (i ? 1.f : 2.f); all = all + w[i] * (i ? 2.f : 1.f); }
        for (int i = 0; i < 13; i++) K[i] = {w[i].x / all.x, w[i].y / all.y, w[i].z / all.z, at(float(i)) * made}; }
    Prog& p = skin.p; glUseProgram(p.id); glUniform4fv(p.u("uK"), 13, &K[0].x); const int* q = skin.box; glUniform4f(p.u("uBox"), float(q[0]) / float(rw), float(q[1]) / float(rh), float(q[2]) / float(rw), float(q[3]) / float(rh)); bind(1, GL_TEXTURE_2D, g0.id, p, "uG0"); bind(2, GL_TEXTURE_2D, g1.id, p, "uG1"); glEnable(GL_SCISSOR_TEST); glScissor(q[0], q[1], q[2] - q[0], q[3] - q[1]);
    bind(0, GL_TEXTURE_2D, skin.light.id, p, "uTex"); glUniform2f(p.u("uDir"), 1, 0); glUniform1f(p.u("uLast"), 0); pass(p, skin.fHalf, rw, rh);
    glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE); bind(0, GL_TEXTURE_2D, skin.half.id, p, "uTex"); glUniform2f(p.u("uDir"), 0, 1); glUniform1f(p.u("uLast"), 1); pass(p, fLit, rw, rh); glDisable(GL_BLEND); glDisable(GL_SCISSOR_TEST);
}
