// Light under the skin of whoever stands near with a head of their own: side A's src/skin.cpp for browsers. Nothing of light.frag's plain program changes; round the faces a second small program (skinlight.glsl) lights skin and eyes anew into one target
// of whole numbers, and two passes of ownscatter.frag spread what went into the skin and lay it over the picture. No program here draws into two targets: Direct3D would have it made twice.
#include "render.h"
#include "quality.h"
#include <cmath>
#include <cstdlib>
#include <algorithm>
#include <string>
bool stillMaking(unsigned id);      // render.cpp
struct OwnArt { using Prog = Renderer::Prog; };
static OwnArt::Prog gCrowd, gLight, gFirst, gLast, gSoft;
void Renderer::ownSkinMake() { static std::string made; const std::string more = lightDef(); /* it reads the same shadow maps as the light of the picture, so it is told the same of them: how deep each is, and whether there are two of the near ones */ if (tierNow() < 1 || (gLight.id && made == more)) return; const bool again = gLight.id; made = more; gLight.loc.clear(); gLight = build("fs.vert", "light.frag", "#define SKIN\n" + more, gLight.id); if (!again) gFirst = build("fs.vert", "ownscatter.frag", "#define FIRST\n"), gLast = build("fs.vert", "ownscatter.frag"), gSoft = build("fs.vert", "ownsoft.frag"); }
// In browsers the heads of the crowd (face.cpp) get their light here as well, side A has looked at it (docs/crowdlight): skin and eyes by the same program to 6 m, their hair by one of its own to 12. It is asked for when the first of them comes that near and never waited for: until then, and farther off, light.frag lights both as those of person.frag
static const float CARDS = 12; float gCrowdLight = 1; bool gCrowdLit = false; static bool alone = false;      // alone: no player with a head of their own is near, whose light must stay
void Renderer::crowdNear() {
    static const bool on = web || getenv("CROWDLIGHT"); gCrowdLit = ownSkin.cards = false; alone = !ownSkin.near; if (!on || tierNow() < 1 || gCrowdLight <= 0) return; gCrowdLit = skin.near; if (skin.near) { int *a = ownSkin.box, *b = skin.box; for (int k = 0; k < 4; k++) a[k] = !ownSkin.near ? b[k] : k < 2 ? std::min(a[k], b[k]) : std::max(a[k], b[k]); ownSkin.near = true; skin.near = false; }
    int* b = ownSkin.crowd; b[0] = rw; b[1] = rh; b[2] = b[3] = 0; for (auto& d : people) if (d.face > 1 && d.face < 128 && !d.noHead && length(d.at + vec3{0, 0, 1.6f * d.height} - vec3{F.cam.x, F.cam.y, F.cam.z}) < CARDS + .5f) {      // head and what hangs from it
        float q[4] = {1, 1, -1, -1}; bool behind = false; for (int k = 0; k < 8; k++) { const vec4 c = F.vp * vec4{d.at.x + (k & 1 ? .4f : -.4f), d.at.y + (k & 2 ? .4f : -.4f), d.at.z + (k & 4 ? 2.f : 1.1f) * d.height, 1}; if (c.w < .05f) { behind = true; break; } q[0] = std::min(q[0], c.x / c.w); q[1] = std::min(q[1], c.y / c.w); q[2] = std::max(q[2], c.x / c.w); q[3] = std::max(q[3], c.y / c.w); }
        if (behind) { if (length(d.at - vec3{F.cam.x, F.cam.y, d.at.z}) > 1.5f) continue; q[0] = q[1] = -1, q[2] = q[3] = 1; } if (q[0] >= 1 || q[1] >= 1 || q[2] <= -1 || q[3] <= -1) continue; const float side[2] = {float(rw), float(rh)}; for (int k = 0; k < 2; k++) b[k] = std::min(b[k], int((clampf(q[k], -1, 1) * .5f + .5f) * side[k])), b[k + 2] = std::min(int(side[k]), std::max(b[k + 2], int((clampf(q[k + 2], -1, 1) * .5f + .5f) * side[k] + 1))); }
    ownSkin.cards = b[2] > b[0] && b[3] > b[1]; if (!ownSkin.cards) return; static std::string made; if (const std::string more = lightDef(); !gCrowd.id || made != more) { gCrowd.loc.clear(); gCrowd = build("fs.vert", "light.frag", "#define SKIN\n#define CROWD\n" + more, gCrowd.id); made = more; } if (stillMaking(gCrowd.id)) { compiled(); ownSkin.cards = false; return; } gCrowdLit = true;
    int* a = ownSkin.box; if (!ownSkin.near) for (int k = 0; k < 4; k++) a[k] = b[k]; else for (int k = 0; k < 2; k++) a[k] = std::min(a[k], b[k]), a[k + 2] = std::max(a[k + 2], b[k + 2]);
}
bool Renderer::ownNear() {
    crowdNear();
    static const bool off = getenv("NOSCATTER") != nullptr; ownSkin.close = (ownSkin.near || ownSkin.cards) && !off; const bool on = (ownSkin.close || ownSkin.hair) && tierNow() > 0; ownSkin.near = false; if (!on) return false;
    ownSkinMake(); for (const Prog* p : {&gLight, &gFirst, &gLast, &gSoft}) if (stillMaking(p->id)) { compiled(); return false; }      // until then the plain light has to do
    // targets as large as the box round the faces, in steps, and not of the whole picture; smaller again when less has been enough for some seconds
    const int *c = ownSkin.box, *z = ownSkin.soft; int w = 64, h = 64; if (ownSkin.close) w = std::max(w, c[2] - c[0]), h = std::max(h, c[3] - c[1]); if (ownSkin.hair) w = std::max(w, z[2] - z[0]), h = std::max(h, z[3] - z[1]); w = std::min(rw, (w + 127) / 128 * 128); h = std::min(rh, (h + 127) / 128 * 128); static int spare = 0; const Tex& m = ownSkin.mix; const bool fits = m.id && m.w >= w && m.h >= h && m.w <= rw && m.h <= rh; spare = fits && size_t(w) * size_t(h) * 2 < size_t(m.w) * size_t(m.h) ? spare + 1 : 0;
    if (!fits || spare > 300) {
        if (spare <= 300 && m.id) w = std::min(rw, std::max(w, m.w)), h = std::min(rh, std::max(h, m.h)); spare = 0;
        for (Tex* t : {&ownSkin.mix, &ownSkin.half}) if (t->id) glDeleteTextures(1, &t->id); ownSkin.mix = target(GL_RGBA32UI, w, h, GL_RGBA_INTEGER, GL_UNSIGNED_INT, false); owned.pop_back(); ownSkin.half = target(GL_RGBA16F, w, h, GL_RGBA, GL_HALF_FLOAT, true); owned.pop_back();
        for (int k = 0; k < 2; k++) { GLuint& f = k ? ownSkin.fHalf : ownSkin.fMix; if (!f) glGenFramebuffers(1, &f); glBindFramebuffer(GL_FRAMEBUFFER, f); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, (k ? ownSkin.half : ownSkin.mix).id, 0); const GLenum b = GL_COLOR_ATTACHMENT0; glDrawBuffers(1, &b); } bound = false; }
    return true;
}
void Renderer::ownScatter() {
    // how far light gets under skin, as measured (Jensen and others 2001: some 3 mm in red, 1 in green, half a one in blue) in the shape Christensen and Burley fitted to it (2015): exp(-r / d) + exp(-r / 3d) over r. K: that, seen along one line; the samples lie closer in the middle, and each stands for its own piece of the way
    static vec4 K[13]; static int taps = 0; const int n = tierNow() < 2 ? 8 : 13; if (taps != n) {
        taps = n; const float d[3] = {.80f, .27f, .135f}, end = 12; auto at = [&](float i) { return end * i * i / float((n - 1) * (n - 1)); };
        auto line = [&](float x, int c) { float s = 0; for (int k = 0; k < 160; k++) { const float y = 26 * (float(k) + .5f) * (float(k) + .5f) / 25600, r = std::sqrt(x * x + y * y); s += (std::exp(-r / d[c]) + std::exp(-r / (3 * d[c]))) / r * 52 * (float(k) + .5f) / 25600; } return s; };
        auto sum = [&](float a, float b, int c) { float s = 0; for (int k = 0; k < 24; k++) s += line(a + (b - a) * (float(k) + .5f) / 24, c) * (b - a) / 24; return s; }; vec3 w[13], all{0, 0, 0};
        for (int i = 0; i < n; i++) { const float a = i ? at(float(i) - .5f) : 0, b = at(float(i) + .5f); w[i] = vec3{sum(a, b, 0), sum(a, b, 1), sum(a, b, 2)} * (i ? 1.f : 2.f); all = all + w[i] * (i ? 2.f : 1.f); }
        for (int i = 0; i < 13; i++) K[i] = i < n ? vec4{w[i].x / all.x, w[i].y / all.y, w[i].z / all.z, at(float(i))} : vec4{0, 0, 0, 0}; }
    glEnable(GL_SCISSOR_TEST); if (ownSkin.close) { const int* q = ownSkin.box; const auto small = [&](GLuint f) { glBindFramebuffer(GL_FRAMEBUFFER, f); glViewport(-q[0], -q[1], rw, rh); glScissor(0, 0, q[2] - q[0], q[3] - q[1]); glBindVertexArray(vaoE); glDrawArrays(GL_TRIANGLES, 0, 3); };
    for (int turn = 0; turn < 2; turn++) { if (turn && !ownSkin.cards) break; Prog& p = turn ? gCrowd : gLight; glUseProgram(p.id); int u = 0; bind(u++, GL_TEXTURE_2D, g0.id, p, "uG0"); bind(u++, GL_TEXTURE_2D, g1.id, p, "uG1"); bind(u++, GL_TEXTURE_2D, g2.id, p, "uG2"); bind(u++, GL_TEXTURE_2D, depth.id, p, "uDepth"); bind(u++, GL_TEXTURE_2D, aoB.id, p, "uAO"); bind(u++, GL_TEXTURE_2D, texLights, p, "uLights"); bind(u++, GL_TEXTURE_2D_ARRAY, shadowTex, p, "uSM"); bind(u++, GL_TEXTURE_2D, texLG, p, "uLG"); const char* vn[6] = {"uS0", "uB0", "uD0", "uS1", "uB1", "uD1"}; for (int k = 0; k < 6; k++) bind(u++, GL_TEXTURE_3D, vol[k], p, vn[k]); bind(u++, GL_TEXTURE_2D, day.on ? day.tex() : texSky, p, "uSky");
      glUniform1f(p.u("uSkin"), turn ? CARDS : 6); glUniform1f(p.u("uLess"), turn || alone ? 1 - gCrowdLight : 0.f); glUniform2f(p.u("uAt"), float(q[0]), float(q[1])); if (!turn) { glDisable(GL_SCISSOR_TEST); glBindFramebuffer(GL_FRAMEBUFFER, ownSkin.fMix); const GLuint z[4] = {0, 0, 0, 0}; glClearBufferuiv(GL_COLOR, 0, z); glEnable(GL_SCISSOR_TEST); } small(ownSkin.fMix); }
    for (int k = 0; k < 2; k++) { Prog& p = k ? gLast : gFirst; glUseProgram(p.id); glUniform4fv(p.u("uK"), 13, &K[0].x); glUniform4f(p.u("uBox"), float(q[0]) / float(rw), float(q[1]) / float(rh), float(q[2]) / float(rw), float(q[3]) / float(rh)); bind(0, GL_TEXTURE_2D, ownSkin.mix.id, p, "uMix"); bind(1, GL_TEXTURE_2D, g1.id, p, "uG1"); if (k) bind(2, GL_TEXTURE_2D, ownSkin.half.id, p, "uTex"), bind(3, GL_TEXTURE_2D, g0.id, p, "uG0"); glUniform2f(p.u("uDir"), k ? 0.f : 1.f, k ? 1.f : 0.f);
        if (k) glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); glUniform2f(p.u("uAt"), k ? 0.f : float(q[0]), k ? 0.f : float(q[1])); glUniform2f(p.u("uOff"), float(q[0]), float(q[1])); if (k) { glScissor(q[0], q[1], q[2] - q[0], q[3] - q[1]); pass(p, fLit, rw, rh); } else small(ownSkin.fHalf); }
    }
    if (ownSkin.hair) { const int* q = ownSkin.soft; glScissor(q[0], q[1], q[2] - q[0], q[3] - q[1]);      // strands that cover a pixel in part
        glBindFramebuffer(GL_READ_FRAMEBUFFER, fLit); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, ownSkin.fHalf); glDisable(GL_SCISSOR_TEST); glBlitFramebuffer(q[0], q[1], q[2], q[3], 0, 0, q[2] - q[0], q[3] - q[1], GL_COLOR_BUFFER_BIT, GL_NEAREST); Prog& p = gSoft; glUseProgram(p.id); bind(0, GL_TEXTURE_2D, ownSkin.half.id, p, "uTex"); bind(1, GL_TEXTURE_2D, g2.id, p, "uG2"); glUniform2f(p.u("uOff"), float(q[0]), float(q[1])); glEnable(GL_SCISSOR_TEST); glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); pass(p, fLit, rw, rh); }
    glDisable(GL_BLEND); glDisable(GL_SCISSOR_TEST); ownSkin.hair = false; if (ownSkin.close) headsLens();
}
