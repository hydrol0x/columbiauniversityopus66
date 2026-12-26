// Hung sashes whose lower half has been pushed up: by a hand's breadth (bk_open0), a little (bk_open1), or as far as it goes (bk_open2); behind the gap a fly screen.
// The apartment houses (area_blocks.cpp) and the halls of 1896 (hall1896.h) share them.
#include "ninekit.h"
void openSashes(World& w) {
    if (w.proto("bk_open0") >= 0) return;
    for (int hi = 0; hi < 3; hi++) part(w, hi == 2 ? "bk_open2" : hi ? "bk_open1" : "bk_open0", 3, 30, 95, 520, [hi](Kit& k, int l) { k.useInst = 1; const float fr = .055f, r = hi == 2 ? .82f : hi ? .38f : .15f, y0 = -.05f; int sk = l ? 15 : 0; for (float s : {-1.f, 1.f}) k.bx({s, s < 0 ? 0 : -fr}, {s, s < 0 ? fr : 0}, {-1, 0}, {1, 0}, y0, .06f, M_SASH, sk); k.bx({-1, 0}, {1, 0}, {1, -fr}, {1, 0}, y0, .06f, M_SASH, sk); k.bx({-1, 0}, {1, 0}, {-1, 0}, {-1, .05f}, y0, .06f, M_SASH, sk); k.bx({-1, 0}, {1, 0}, {0, -.025f}, {0, .025f}, -.02f, .05f, M_SASH, sk); k.bx({-1, 0}, {1, 0}, {-1 + r, 0}, {-1 + r, .065f}, -.005f, .05f, M_SASH, sk); if (l < 2) k.bx({-1, 0}, {1, 0}, {r, -.03f}, {r, .02f}, .02f, .05f, M_SASH, l ? 15 : 0); k.useInst = 0;
        k.q4({{-1, 0}, 0, {0, 0}}, {{1, 0}, 0, {0, 0}}, {{1, 0}, 0, {1, 0}}, {{-1, 0}, 0, {1, 0}}, {0, -1, 0}, M_GLASS); k.q4({{-1, 0}, .035f, {-1 + r, 0}}, {{1, 0}, .035f, {-1 + r, 0}}, {{1, 0}, .035f, {0, 0}}, {{-1, 0}, .035f, {0, 0}}, {0, -1, 0}, M_GLASS); k.q4({{-1, 0}, .055f, {-1, 0}}, {{1, 0}, .055f, {-1, 0}}, {{1, 0}, .055f, {-1 + r, 0}}, {{-1, 0}, .055f, {-1 + r, 0}}, {0, -1, 0}, M_DARK); });
}
