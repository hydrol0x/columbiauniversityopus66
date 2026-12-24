// Is the picture broken? A wholly black one, or numbers that are none (NaN, infinite) in the light and in the exposure, which is handed on from frame to frame: one such number there keeps every later picture black.
#include "render.h"
#include "meter.h"
#include <cmath>
#include <cstdio>
std::string pictureFault(Renderer& r) {      // straight after frame(), while the finished picture can still be read; empty: nothing wrong
    GLint was = 0; glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING, &was); std::vector<uint8_t> px(size_t(r.W) * r.H * 4); glReadPixels(0, 0, r.W, r.H, GL_RGBA, GL_UNSIGNED_BYTE, px.data()); size_t lit = 0; for (size_t k = 0; k < px.size(); k += 4) lit += px[k] > 3 || px[k + 1] > 3 || px[k + 2] > 3;
    auto bad = [](const std::vector<float>& f) { size_t n = 0; for (size_t k = 0; k < f.size(); k += 4) n += !(std::isfinite(f[k]) && std::isfinite(f[k + 1]) && std::isfinite(f[k + 2])); return n; };
    std::vector<float> l(size_t(r.rw) * r.rh * 4), h(size_t(r.hw) * r.hh * 4), e(8); glBindFramebuffer(GL_READ_FRAMEBUFFER, r.fLit); glReadPixels(0, 0, r.rw, r.rh, GL_RGBA, GL_FLOAT, l.data()); glBindFramebuffer(GL_READ_FRAMEBUFFER, r.fHist[r.hi]); glReadPixels(0, 0, r.hw, r.hh, GL_RGBA, GL_FLOAT, h.data());
    for (int k = 0; k < 2; k++) { glBindFramebuffer(GL_READ_FRAMEBUFFER, r.fLumA[k]); glReadPixels(0, 0, 1, 1, GL_RGBA, GL_FLOAT, &e[size_t(k) * 4]); } glBindFramebuffer(GL_READ_FRAMEBUFFER, GLuint(was)); const size_t nl = bad(l), nh = bad(h); const bool ne = !std::isfinite(e[0]) || !std::isfinite(e[4]), black = lit * 1000 < size_t(r.W) * r.H;
    if (!nl && !nh && !ne && !black) return ""; char b[200]; snprintf(b, sizeof b, "%s%zu pixels are no numbers in the light, %zu after the putting together, exposure %s", black ? "WHOLLY BLACK; " : "", nl, nh, ne ? "IS NO NUMBER" : "in order"); return b;
}
