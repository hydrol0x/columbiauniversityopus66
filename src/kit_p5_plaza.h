// Upright tiles of East Campus, 4 by 8 inches, joint over joint: M_QUARRY with its sheet laid 1.25 times smaller. A few patches of that sheet are pointed again in a dark mortar (gbuffer.frag, QUARRY), as at Fairchild;
// no photograph of East Campus shows any, so its walls take rows of the sheet that are free of them.
#pragma once
#include "world.h"
namespace p5 {
inline float sheetHash(float x, float y) { auto f = [](float a) { return a - std::floor(a); }; float a = f(x * .1031f), b = f(y * .1031f), c = a; const float d = a * (b + 33.33f) + b * (c + 33.33f) + c * (a + 33.33f); a += d; b += d; c += d; return f((a + b) * c); }      // hash12 of frame.glsl
// rows to add to a stretch of tiles, u0 to u1 metres along the wall and rows r0 to r1 of it, so that none of its joints is a dark one
inline int clearRows(float u0, float u1, int r0, int r1) {
    const int a = int(std::floor((std::floor(u0 / .1016f) - 1) / 6)), b = int(std::floor((std::floor(u1 / .1016f) + 4) / 6)); int best = 0, least = 1 << 30;
    for (int d = 0; d < 1500; d++) { const int c = int(std::floor((r0 + d - 1) / 5.f)), e = int(std::floor((r1 + d + 3) / 5.f)); int n = 0; for (int j = c; j <= e; j++) for (int i = a; i <= b; i++) n += sheetHash(i + 41.f, j + 41.f) > .969f; if (n < least) { least = n; best = d; if (!n) break; } }
    return best;
}
}  // namespace p5
