// Light under the skin of whoever stands near with a head of face.cpp: shaders/light.frag keeps the diffuse light of skin apart, two passes of shaders/scatter.frag spread it by millimetres.
// For comparing: NOSCATTER=1 leaves all of it out, SCATTER=0.01 (a share of the true way) shades the same but spreads nothing.
#include "render.h"
#include <cmath>
#include <cstdlib>
bool Renderer::skinNear() {
    static const bool off = getenv("NOSCATTER") != nullptr; const bool on = skin.near && !off; skin.near = false; if (!on) return false;
    if (!skin.p.id) skin.p = build("fs.vert", "scatter.frag");
    if (skin.light.w != rw || skin.light.h != rh) {      // made when the first face comes near
        for (Tex* t : {&skin.light, &skin.half}) { if (t->id) glDeleteTextures(1, &t->id); *t = target(GL_RGBA16F, rw, rh, GL_RGBA, GL_HALF_FLOAT, true); owned.pop_back(); }
        if (!skin.fb) glGenFramebuffers(1, &skin.fb), glGenFramebuffers(1, &skin.fHalf);
        const GLenum b[2] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT0 + 1}; glBindFramebuffer(GL_FRAMEBUFFER, skin.fHalf); glFramebufferTexture2D(GL_FRAMEBUFFER, b[0], GL_TEXTURE_2D, skin.half.id, 0); glDrawBuffers(1, b); glBindFramebuffer(GL_FRAMEBUFFER, skin.fb); glFramebufferTexture2D(GL_FRAMEBUFFER, b[1], GL_TEXTURE_2D, skin.light.id, 0); glDrawBuffers(2, b); }
    glBindFramebuffer(GL_FRAMEBUFFER, skin.fb); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, lit.id, 0); return true;
}
void Renderer::scatter() {
    // one skin as six Gaussians (d'Eon and Luebke, GPU Gems 3, chapter 14): variance in square millimetres, shares of red, green and blue. Seen along one line each stays a Gaussian; the samples lie closer in the middle, and each stands for its own piece of the way
    static vec4 K[13]; static bool made = false; if (!made) {
        made = true; const float g[6][4] = {{.0064f, .233f, .455f, .649f}, {.0484f, .100f, .336f, .344f}, {.187f, .118f, .198f, 0}, {.567f, .113f, .007f, .007f}, {1.99f, .358f, .004f, 0}, {7.41f, .078f, 0, 0}};
        const float wide = getenv("SCATTER") ? float(atof(getenv("SCATTER"))) : 1.f, end = 8; auto at = [&](float i) { return end * i * i / 144; }; auto sum = [&](float a, float b, int c) { float s = 0; for (auto& q : g) s += q[c + 1] * .5f * (std::erf(b / std::sqrt(2 * q[0])) - std::erf(a / std::sqrt(2 * q[0]))); return s; }; float all[3]; for (int c = 0; c < 3; c++) all[c] = 2 * sum(0, at(12.5f), c);
        for (int i = 0; i < 13; i++) { const float a = i ? at(float(i) - .5f) : -at(.5f), b = at(float(i) + .5f); K[i] = {sum(a, b, 0) / all[0], sum(a, b, 1) / all[1], sum(a, b, 2) / all[2], at(float(i)) * wide}; } }
    Prog& p = skin.p; glUseProgram(p.id); glUniform4fv(p.u("uK"), 13, &K[0].x); const int* q = skin.box; glUniform4f(p.u("uBox"), float(q[0]) / float(rw), float(q[1]) / float(rh), float(q[2]) / float(rw), float(q[3]) / float(rh)); bind(1, GL_TEXTURE_2D, g0.id, p, "uG0"); glEnable(GL_SCISSOR_TEST); glScissor(q[0], q[1], q[2] - q[0], q[3] - q[1]);
    bind(0, GL_TEXTURE_2D, skin.light.id, p, "uTex"); glUniform2f(p.u("uDir"), 1, 0); glUniform1f(p.u("uLast"), 0); pass(p, skin.fHalf, rw, rh);
    glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE); bind(0, GL_TEXTURE_2D, skin.half.id, p, "uTex"); glUniform2f(p.u("uDir"), 0, 1); glUniform1f(p.u("uLast"), 1); pass(p, fLit, rw, rh); glDisable(GL_BLEND); glDisable(GL_SCISSOR_TEST);
}
