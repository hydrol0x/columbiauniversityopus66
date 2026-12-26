// Hair for heads of players' own. A head of hair was made for one skull; here every corner of it keeps its height over the skull and gets the other skull under it. Both skulls are maps of how far the skin lies from the middle of the head, by direction.
#include "headhair.h"
#include <algorithm>
#include <cmath>
static const float LOW = -.52f, TOP = PI / 2;      // of the map, radians
void SkullMap::make(const vec3* at, size_t, const uint32_t* tri, size_t n, vec3 eye) {
    middle = eye + vec3{-.085f, 0, .015f}; middle.y = 0; float s[W * H] = {0}, w[W * H] = {0};
    for (size_t k = 0; k + 2 < n; k += 3) for (int a = 0; a <= 4; a++) for (int b = 0; a + b <= 4; b++) { const vec3 p = (at[tri[k]] * float(a) + at[tri[k + 1]] * float(b) + at[tri[k + 2]] * float(4 - a - b)) * .25f, q = p - middle; const float l = length(q); if (std::fabs(p.y) > .079f && q.z < .02f) continue; /* the ears */ const float e = std::asin(clampf(q.z / std::max(l, 1e-6f), -1, 1)); if (e < LOW) continue;
        const int j = std::min(H - 1, int((e - LOW) / (TOP - LOW) * H)), i = std::min(W - 1, int((std::atan2(q.y, q.x) / (2 * PI) + .5f) * W)); s[j * W + i] += l; w[j * W + i]++; }
    for (int k = 0; k < W * H; k++) r[k] = w[k] > 0 ? s[k] / w[k] : 0;
    for (int t = 0; t < 40; t++) { bool gap = false; float o[W * H]; std::copy(r, r + W * H, o); for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) if (o[j * W + i] <= 0) { float a = 0; int c = 0; for (int d = 0; d < 4; d++) { const int x = (i + (d == 0) - (d == 1) + W) % W, y = j + (d == 2) - (d == 3); if (y >= 0 && y < H && o[y * W + x] > 0) a += o[y * W + x], c++; } if (c) r[j * W + i] = a / float(c); else gap = true; } if (!gap) break; }
    for (int t = 0; t < 2; t++) { float o[W * H]; std::copy(r, r + W * H, o); for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { const auto g = [&](int x, int y) { return o[std::clamp(y, 0, H - 1) * W + (x + W) % W]; }; r[j * W + i] = .4f * g(i, j) + .15f * (g(i + 1, j) + g(i - 1, j) + g(i, j + 1) + g(i, j - 1)); } }
}
float SkullMap::in(vec3 q, vec3& dir) const {      // how far the skin lies that way; dir: that way, but not lower than the map goes
    const float l = std::max(length(q), 1e-6f), e = std::max(LOW + .03f, std::asin(clampf(q.z / l, -1, 1))), a = std::atan2(q.y, q.x); dir = {std::cos(e) * std::cos(a), std::cos(e) * std::sin(a), std::sin(e)};
    const float x = (a / (2 * PI) + .5f) * W - .5f, y = clampf((e - LOW) / (TOP - LOW) * H - .5f, 0, H - 1.001f); const int i = int(std::floor(x)), j = int(y); const float u = x - float(i), v = y - float(j); const auto g = [&](int p, int q) { return r[std::min(q, H - 1) * W + (p + W) % W]; }; return mixf(mixf(g(i, j), g(i + 1, j), u), mixf(g(i, j + 1), g(i + 1, j + 1), u), v);
}
void hairLay(const HairStock& h, const SkullMap& from, const SkullMap& to, vec3 off, const HairFit& f, std::vector<HairCorner>& v, std::vector<uint32_t>& i, uint32_t first[4]) {
    v.clear(); i.clear(); for (int r = 0; r < 3; r++) { first[r] = uint32_t(i.size()); const uint32_t base = uint32_t(v.size()); for (uint32_t k : h.i[r]) i.push_back(base + k);
        for (HairCorner c : h.v[r]) { vec3 q = vec3{c.p[0], c.p[1], c.p[2]} - from.middle, d; const float a = from.in(q, d); vec3 e; const float b = to.in(q, e), over = std::max(0.f, dot(q, d) - a), low = smoothstep(-.03f, -.09f, q.z); q = q + d * (b - a + over * (f.puff - 1) * (1 - low) + f.lift); if (q.z < -.05f) q.z = -.05f + (q.z + .05f) * f.down; const vec3 p = to.middle + q + off; c.p[0] = p.x; c.p[1] = p.y; c.p[2] = p.z; v.push_back(c); } }
    first[3] = uint32_t(i.size());
}
