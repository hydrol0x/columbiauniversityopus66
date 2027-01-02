#pragma once
// Numbers for the card that are made anew for every picture and mostly come out as before.
#include "gl.h"
#include <cstdint>
#include <cstring>
#include <vector>
inline bool sameWords(const void* a, const void* b, size_t n) { const uint32_t *x = static_cast<const uint32_t*>(a), *y = static_cast<const uint32_t*>(b); uint32_t d = 0; for (size_t k = 0; k < n; k++) d |= x[k] ^ y[k]; return !d; }      // a browser's memcmp goes byte by byte
// A picture of four floats a texel whose rows are bones (people, birds, dogs): three of them by turns, so that none is filled while the card still reads it, and into each go only the rows that are not as they lie there
struct TurningRows {
    GLuint tex[3] = {0, 0, 0}; std::vector<float> has[3]; int turn = 0;
    void send(GLuint& now /* the first of the three; from then on the one to read */, const std::vector<float>& t, int wide, int n, int most, const uint8_t* read = nullptr /* of each row: does anybody read it? */) {
        const size_t W = size_t(wide) * 4; auto same = [&](int k) { return (read && !read[k]) || sameWords(&has[turn][size_t(k) * W], &t[size_t(k) * W], W); }; if (!tex[0]) { tex[0] = now; for (auto& h : has) h.resize(size_t(most) * W), memset(h.data(), 255, h.size() * 4); /* like no row */ } bool still = true; for (int k = 0; k < n && still; k++) still = same(k); if (still) return;
        turn = (turn + 1) % 3; if (!tex[turn]) { glGenTextures(1, &tex[turn]); glBindTexture(GL_TEXTURE_2D, tex[turn]); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32F, wide, most, 0, GL_RGBA, GL_FLOAT, nullptr); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE); }
        now = tex[turn]; glBindTexture(GL_TEXTURE_2D, now); for (int k = 0, e, q; k < n; k = e) { e = k + 1; if (same(k)) continue; for (q = e; q < n && q < e + 3; q++) if (!same(q)) e = q + 1; /* two rows that stay go along: one call less */ glTexSubImage2D(GL_TEXTURE_2D, 0, 0, k, wide, e - k, GL_RGBA, GL_FLOAT, &t[size_t(k) * W]); memcpy(&has[turn][size_t(k) * W], &t[size_t(k) * W], size_t(e - k) * W * 4); } }
};
