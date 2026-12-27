// Footprints in snow. Every print is kept in a list; three layers of a texture that wraps round the eye (5 mm, 2 cm and 8 cm a texel, 10, 41 and 164 m wide) hold their relief, made here in tiles of 64 x 64 when a tile comes into reach, when somebody treads into it and while new snow fills it.
// A texel says which share of the snow is pressed down there (1: all that a foot can press, below 0: the rim that is pushed up); shaders/prints.glsl makes heights of it, so a print never goes through the ground however thick the snow lies.
#include "prints.h"
#include "gl.h"
#include "moment.h"
#include "world.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <unordered_map>
namespace {
const int T = 64, L = 3; const size_t MOST = 24576; const float TEXEL[L] = {.005f, .02f, .08f}, REACH = .62f, SQUARE = .60f; const double KEEP = 1. / 420;      // a print snows in within seven minutes of heavy snow
struct Print { float x, y, yaw, drag, to; double born; float press; uint8_t foot, sole; uint16_t seed; bool on; };
struct Slot { int x, y; double made; bool blank, dirty; };
std::vector<Print> all; size_t next = 0, count = 0; std::unordered_map<uint64_t, std::vector<uint32_t>> at_; std::vector<Slot> slot[L]; double fallen = 0; int N = 2048, cx[L], cy[L]; bool fresh = false, maskOld = true; int mx = 1 << 20, my = 0; vec4 gFall{0, 0, 0, 0}; vec3 gEye; GLuint vbo = 0;
struct { std::vector<uint16_t> z; std::vector<uint8_t> t; int w = 0, h = 0; vec4 r; } lawn;
uint64_t key(int i, int j) { return uint64_t(uint32_t(i)) << 32 | uint32_t(j); } int cell(float v) { return int(std::floor(v)); }
float fr(float v) { return v - std::floor(v); }
float vn(float x, float y) {      // vnoise of frame.glsl, number for number: feet stand on the snow that the card draws
    const float i = std::floor(x), j = std::floor(y); float u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); auto h = [](float a, float b) { const float d = a * (a + 2 * b + 66.66f) + b * 33.33f; a += d; return fr((a + b + d) * a); };
    const float a0 = fr(i * .1031f), a1 = fr((i + 1) * .1031f), b0 = fr(j * .1031f), b1 = fr((j + 1) * .1031f); return mixf(mixf(h(a0, b0), h(a1, b0), u), mixf(h(a0, b1), h(a1, b1), u), v);
}
float hs(uint32_t a, uint32_t b) { uint32_t n = a * 374761393u + b * 668265263u; n = (n ^ (n >> 13)) * 1274126177u; return float((n ^ (n >> 16)) & 0xffff) / 65535.f; }
float noise(float x, float y, uint32_t s) { const float i = std::floor(x), j = std::floor(y); const float u = x - i, v = y - j; const uint32_t a = uint32_t(int(i)) + s * 7919u, b = uint32_t(int(j)) + s * 104729u; return mixf(mixf(hs(a, b), hs(a + 1, b), u), mixf(hs(a, b + 1), hs(a + 1, b + 1), u), v); }
// at() of lying.vert: height of the ground, and how thick the snow lies on it
bool lies(float x, float y, float& z, float& t) {
    if (lawn.t.empty() || gFall.w < .06f || weatherNow().depth < .06f) return false; float g = 0, k = 0; const auto tap = [&](float px, float py) { const float u = (px - lawn.r.x) * lawn.r.z * lawn.w - .5f, v = (py - lawn.r.y) * lawn.r.w * lawn.h - .5f; const int i = int(std::floor(u)), j = int(std::floor(v)); for (int q = 0; q < 4; q++) { const int a = std::clamp(i + (q & 1), 0, lawn.w - 1), b = std::clamp(j + (q >> 1), 0, lawn.h - 1); const size_t e = size_t(b) * size_t(lawn.w) + size_t(a); const float w = .25f * (q & 1 ? u - i : 1 - u + i) * (q >> 1 ? v - j : 1 - v + j); g += w * (lawn.z[e] * .002f - 30); k += w * lawn.t[e] * .02f; } };
    if (x < lawn.r.x || y < lawn.r.y || (x - lawn.r.x) * lawn.r.z > 1 || (y - lawn.r.y) * lawn.r.w > 1) return false; const float o = .27f; tap(x + o, y + o); tap(x - o, y - o); tap(x + o, y - o); tap(x - o, y + o); if (k <= 0) return false;
    const float lump = (vn(x * .33f + 5, y * .33f + 5) - .5f) * .34f + (vn(x * .83f, y * .83f) - .5f) * .14f, bank = std::max(k - 1, 0.f) * (1 - .75f * clampf(gFall.y, 0, 1)), chunk = 1 + 1.1f * (vn(x * 1.9f + 31, y * 1.9f + 31) - .5f) + .7f * (vn(x * 4.3f + 2, y * 4.3f + 2) - .5f);
    z = g; t = gFall.w * (std::min(k, 1.f) * (1 + lump) + bank * chunk); return true;
}
float pressed(float t) { return .75f * std::min(t, .16f); }      // PRESS of prints.glsl
// ---- the shape of a print, in its own metres: u from heel to toe, v outwards ----
float limb(float u, float v, const float* a, const float* b) { const float dx = b[0] - a[0], dy = b[1] - a[1], t = clampf(((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy), 0, 1), x = u - a[0] - dx * t, y = v - a[1] - dy * t; return std::sqrt(x * x + y * y) - mixf(a[2], b[2], t); }
float outline(float u, float v) { static const float P[4][3] = {{-.098f, -.004f, .041f}, {-.030f, -.007f, .034f}, {.038f, .006f, .056f}, {.094f, -.002f, .046f}}; return std::min({limb(u, v, P[0], P[1]), limb(u, v, P[1], P[2]), limb(u, v, P[2], P[3])}); }
float tread(int sole, float u, float v) {      // 1 where the sole has a groove
    const float a = sole == 1 ? std::sin(u * 420) : sole == 2 ? std::sin(u * 330) * std::sin(v * 330) * 1.6f : sole == 3 ? -1.f : std::sin((u - .55f * std::fabs(v)) * 350); return smoothstep(-.1f, .6f, a) * (std::fabs(u + .035f) < .028f ? .3f : 1.f);
}
float crumbs(float u, float v, float d, uint32_t seed) {      // low round lumps of 1.5 to 3.5 cm that broke off the edge, fewer the farther from it
    const float C = .038f; const int a = int(std::floor(u / C)), b = int(std::floor(v / C)); float best = 0; for (int j = b - 1; j <= b + 1; j++) for (int i = a - 1; i <= a + 1; i++) { const uint32_t k = uint32_t(i + 64) * 131u + uint32_t(j + 64) + seed * 977u; if (hs(k, 21) > .40f * smoothstep(.055f, .012f, d)) continue; const float R = .008f + .010f * hs(k, 22) * hs(k, 23), x = u - (i + .25f + .5f * hs(k, 24)) * C, y = v - (j + .25f + .5f * hs(k, 25)) * C, q = (x * x + y * y) / (R * R); if (q < 1) best = std::max(best, (1 - q) * R * 46); } return best;
}
const uint8_t GROOVE = 255;      // Print::sole of a groove; drag: half its length, to: half its width
float groove(const Print& p, float u, float v, float wide, float age) {      // pressed flat, with a low soft rim; one piece runs into the next without a seam, for only the way across counts and the ends reach over
    const float d = std::fabs(v) - p.to + .004f * (noise(u * 30 + p.seed, v * 30, 7) - .5f) * 2, w = std::max(.010f + .04f * age, wide), e = std::fabs(u) - p.drag; if (e > .02f || d > .05f) return 0; const float keep = 1 - smoothstep(.15f, 1, age);
    return (smoothstep(.45f * w, -.55f * w, d) * p.press - smoothstep(-.002f, .010f, d) * smoothstep(.030f, .010f, d) * .30f * p.press * (1 - age)) * keep;
}
float relief(const Print& p, float x, float y, float wide, float age) {
    if (p.sole == GROOVE) { const float c = std::cos(p.yaw), s = std::sin(p.yaw), dx = x - p.x, dy = y - p.y; return groove(p, dx * c + dy * s, -dx * s + dy * c, wide, age); }
    const float c = std::cos(p.yaw), s = std::sin(p.yaw), dx = x - p.x, dy = y - p.y, u = dx * c + dy * s; float v = -dx * s + dy * c; const float vl = v; if (p.foot) v = -v; const float far = std::max(std::fabs(u) - .14f, std::fabs(v) - .06f); if (far > (p.drag > 0 ? p.drag + .08f : .10f)) return 0; const float edge = outline(u, v); if (edge > .082f && (p.drag <= 0 || u < .08f)) return 0;      // most of the box round a shoe is empty
    const float n1 = noise(u * 55, vl * 55, p.seed), n2 = noise(u * 130, vl * 130, p.seed + 1u), n3 = noise(u * 24, vl * 24, p.seed + 2u), d = edge + (.009f * (n3 - .5f) + .006f * (n1 - .5f) + .005f * (n2 - .5f)) * (1 + 2 * age), w = std::max(.013f + .05f * age, wide); const float keep = 1 - smoothstep(.15f, 1, age);
    float in = smoothstep(.45f * w, -.55f * w, d); const float flat = .93f + .06f * smoothstep(.05f, .0f, std::fabs(u - .045f)) + .06f * smoothstep(-.05f, -.09f, u) + .10f * smoothstep(.06f, .12f, u) - .05f * smoothstep(.03f, .0f, std::fabs(u + .035f)); float h = in * p.press * flat * keep; if (wide < .03f && age < .5f) h -= .07f * tread(p.sole, u + .003f * (n1 - .5f), v + .003f * (n2 - .5f)) * (.35f + .65f * smoothstep(.25f, .6f, n3)) * smoothstep(-.004f, -.010f, d) * (1 - 2 * age); if (d < 0) h += (.05f * (n1 - .5f) + .04f * (n2 - .5f)) * in * keep;
    // what is pushed aside: a low rim, higher in some places, and crumbs that broke off the edge
    const float ring = smoothstep(-.002f, .010f, d) * smoothstep(.034f, .012f, d), crumb = d > 0 && d < .06f && wide < .03f ? crumbs(u, vl, d, p.seed) : 0; h -= (ring * (.10f + .75f * smoothstep(.35f, .85f, n3) + .25f * (n2 - .5f)) + crumb) * p.press * keep * (1 - age);
    if (p.drag > 0) { const float a = p.to - p.yaw, ca = std::cos(a), sa = std::sin(a), gu = u - .100f, gv = vl, e = gu * ca + gv * sa, q = std::fabs(-gu * sa + gv * ca), t = e / p.drag; if (t > 0 && t < 1.15f) { const float g = smoothstep(mixf(.040f, .016f, std::min(t, 1.f)) + .016f * (n3 - .5f) + .008f * (n1 - .5f), .004f, q) * (1 - smoothstep(.0f, 1.1f, t)) * (.50f + .25f * (n3 - .5f) + .18f * (n2 - .5f)) * keep; if (g > .02f) h = std::max(h, g) ; } }      // the toe is drawn out of deep snow, not lifted straight up
    return h;
}
float combine(float a, float b) { return a > 0 && b > 0 ? std::max(a, b) : a > 0 ? a + b * .3f * (a < .2f) : b > 0 ? b : std::min(a, b); }
template <class F> void near(float x0, float y0, float x1, float y1, float r, F&& f) { for (int j = cell(y0 - r); j <= cell(y1 + r); j++) for (int i = cell(x0 - r); i <= cell(x1 + r); i++) { auto it = at_.find(key(i, j)); if (it != at_.end()) for (uint32_t k : it->second) f(all[k]); } }
float reach(const Print& p) { return .24f + (p.drag > 0 ? p.drag : 0); }
bool make(int l, const Slot& s, std::vector<float>& px) {      // false: nothing there
    const float h = TEXEL[l], x0 = s.x * T * h, y0 = s.y * T * h, side = T * h; bool any = false; const int sub = l == 0 ? 1 : l == 1 ? 2 : 3;
    near(x0, y0, x0 + side, y0 + side, REACH, [&](const Print& p) {
        const float r = reach(p); const int i0 = std::max(0, int((p.x - r - x0) / h) - 1), i1 = std::min(T - 1, int((p.x + r - x0) / h) + 1), j0 = std::max(0, int((p.y - r - y0) / h) - 1), j1 = std::min(T - 1, int((p.y + r - y0) / h) + 1); if (i0 > i1 || j0 > j1) return; const float age = clampf(float((fallen - p.born)), 0, 1); if (age >= 1) return;
        if (!any) { any = true; std::fill(px.begin(), px.end(), 0.f); }
        for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) { float a = 0; for (int q = 0; q < sub * sub; q++) a += relief(p, x0 + (i + (q % sub + .5f) / sub) * h, y0 + (j + (q / sub + .5f) / sub) * h, l ? h / sub : 0, age); a /= float(sub * sub); if (a != 0) { float& o = px[size_t(j * T + i)]; o = combine(o, a); } } });
    return any;
}
void touch(const Print& p) { const float r = reach(p) + .03f; for (int l = 0; l < L; l++) { if (slot[l].empty()) continue; const float side = T * TEXEL[l]; const int n = N / T; for (int j = cell((p.y - r) / side); j <= cell((p.y + r) / side); j++) for (int i = cell((p.x - r) / side); i <= cell((p.x + r) / side); i++) { Slot& s = slot[l][size_t((j & (n - 1)) * n + (i & (n - 1)))]; if (s.x == i && s.y == j) s.dirty = true; } } fresh = maskOld = true; }
void drop(uint32_t k) { Print& p = all[k]; if (!p.on) return; auto it = at_.find(key(cell(p.x), cell(p.y))); if (it != at_.end()) { auto& v = it->second; v.erase(std::remove(v.begin(), v.end(), k), v.end()); if (v.empty()) at_.erase(it); } p.on = false; count--; }
void forget() { if (!count) return; for (uint32_t k = 0; k < all.size(); k++) if (all[k].on) { touch(all[k]); drop(k); } all.clear(); at_.clear(); next = 0; count = 0; }
}
namespace prints {
unsigned tex = 0, mask = 0, vao = 0; int cells = 0; static int wiped = 0; vec4 at{0, 0, 0, 0}, side{0, 0, 0, 0}; bool any() { return tex && at.w > 0; }
void ground(const std::vector<float>& t, int w, int h, vec4 r) { lawn.w = w; lawn.h = h; lawn.r = r; const size_t n = size_t(w) * size_t(h); lawn.z.resize(n); lawn.t.resize(n); for (size_t k = 0; k < n; k++) { lawn.z[k] = uint16_t(clampf((t[k * 2] + 30) * 500 + .5f, 0, 65535)); lawn.t[k] = uint8_t(clampf(t[k * 2 + 1] * 50 + .5f, 0, 255)); } }
void step(vec3 eye, vec4 fall, bool web, double now, bool whole) {
    static double last = 0; const float dt = clampf(float(now - last), 0, .1f); last = now; gFall = fall; gEye = eye; if (fall.w < .003f) forget(); fallen += dt * weatherNow().snow / 4 * KEEP; if (!tex && fall.w < .003f) return;
    if (!tex) {
        N = web ? 1024 : 2048; glGenTextures(1, &tex); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D_ARRAY, tex); glTexImage3D(GL_TEXTURE_2D_ARRAY, 0, GL_R16F, N, N, L, 0, GL_RED, GL_FLOAT, nullptr);
        for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D_ARRAY, p, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D_ARRAY, p, GL_REPEAT);
        glGenTextures(1, &mask); glBindTexture(GL_TEXTURE_2D, mask); glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, 64, 64, 0, GL_RED, GL_UNSIGNED_BYTE, nullptr); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
        glGenVertexArrays(1, &vao); glBindVertexArray(vao); glGenBuffers(1, &vbo); glBindBuffer(GL_ARRAY_BUFFER, vbo); glEnableVertexAttribArray(0); glVertexAttribPointer(0, 2, GL_FLOAT, 0, 8, nullptr); glVertexAttribDivisor(0, 1); glBindVertexArray(0);
        for (int l = 0; l < L; l++) { slot[l].assign(size_t(N / T) * size_t(N / T), {1 << 20, 0, 0, true, false}); cx[l] = 1 << 20; } side = {1 / (N * TEXEL[0]), 1 / (N * TEXEL[1]), 1 / (N * TEXEL[2]), 0}; fresh = true;
    }
    if (wiped < N * L) { static std::vector<float> none; none.assign(size_t(N) * T, 0.f); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D_ARRAY, tex); do { glTexSubImage3D(GL_TEXTURE_2D_ARRAY, 0, 0, wiped % N, wiped / N, N, T, 1, GL_RED, GL_FLOAT, none.data()); wiped += T; } while (whole && wiped < N * L); if (wiped < N * L) return; none = {}; }      // emptied strip by strip while the first flakes lie (a second and a half), so that the first step costs nothing
    if (!count && at.w <= 0) return;
    // tiles: what lies round the eye now
    static std::vector<float> px(size_t(T * T)); static const std::vector<float> none(size_t(T * T), 0.f); const auto began = std::chrono::steady_clock::now(); const auto time = [&] { return whole || std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - began).count() < .5; }; int again = whole ? 1 << 20 : 4; bool left = false, some = false; const int n = N / T; glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D_ARRAY, tex); const bool falling = weatherNow().snow > .01f;
    for (int l = 0; l < L; l++) {
        const float w = T * TEXEL[l]; const int ex = cell(eye.x / w + .5f), ey = cell(eye.y / w + .5f); const bool moved = ex != cx[l] || ey != cy[l]; if (!moved && !fresh && !falling) continue; cx[l] = ex; cy[l] = ey;
        for (int j = ey - n / 2; j < ey + n / 2; j++) for (int i = ex - n / 2; i < ex + n / 2; i++) {
            Slot& s = slot[l][size_t((j & (n - 1)) * n + (i & (n - 1)))]; const bool wrong = s.x != i || s.y != j; if (!wrong && !s.dirty && (s.blank || again <= 0 || fallen - s.made < .02)) continue; if (!wrong && !s.dirty) again--;
            Slot to{i, j, fallen, true, false}; const bool now_ = time(), there = now_ && make(l, to, px); if (!now_) { left = true; if (!wrong) continue; /* half a millisecond a frame: the shoe still stands on a new print */ if (s.blank) continue; to.dirty = true; } to.blank = !there; if (there || !s.blank) { glTexSubImage3D(GL_TEXTURE_2D_ARRAY, 0, (i & (n - 1)) * T, (j & (n - 1)) * T, l, T, T, 1, GL_RED, GL_FLOAT, there ? px.data() : none.data()); } s = to; }
    }
    fresh = left; if (falling && count) { static uint32_t k = 0; for (int q = 0; q < 64 && !all.empty(); q++) { k = (k + 1) % uint32_t(all.size()); if (all[k].on && fallen - all[k].born >= 1) { touch(all[k]); drop(k); } } }
    // squares of 60 cm in the near net of lying.vert that have a print in or near them: they are drawn by themselves, with depth
    const int gx = cell(eye.x / SQUARE), gy = cell(eye.y / SQUARE); if (maskOld || gx != mx || gy != my) { maskOld = false; mx = gx; my = gy; std::vector<uint8_t> m(64 * 64, 0); std::vector<vec2> c; const float R = 32 * SQUARE; if (fall.w >= .06f) near(eye.x - R, eye.y - R, eye.x + R, eye.y + R, 0, [&](const Print& p) { const float r = reach(p) + .34f; for (int j = cell((p.y - r) / SQUARE); j <= cell((p.y + r) / SQUARE); j++) for (int i = cell((p.x - r) / SQUARE); i <= cell((p.x + r) / SQUARE); i++) { if (i < gx - 32 || i >= gx + 32 || j < gy - 32 || j >= gy + 32) continue; uint8_t& o = m[size_t((j & 63) * 64 + (i & 63))]; if (!o) { o = 255; c.push_back({float(i), float(j)}); } } });
        cells = int(c.size()); glBindBuffer(GL_ARRAY_BUFFER, vbo); if (cells) glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(c.size() * 8), c.data(), GL_STREAM_DRAW); glBindBuffer(GL_ARRAY_BUFFER, 0); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glBindTexture(GL_TEXTURE_2D, mask); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, 64, 64, GL_RED, GL_UNSIGNED_BYTE, m.data()); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); }
    for (auto& s : slot) for (auto& q : s) some |= !q.blank; at = {eye.x, eye.y, N * .5f, count || some ? 1.f : 0.f};
}
}
float snowUnder(float x, float y, float g) { float z, t; if (!lies(x, y, z, t) || t < .012f || std::fabs(z - g) > .30f) return 0; return clampf(z + t - pressed(t) - g, 0, .32f); }
float snowSink(float x, float y, float g) { float z, t; if (!lies(x, y, z, t) || t < .012f || std::fabs(z - g) > .30f) return 0; return pressed(t); }
int snowStep(vec3 p, float yaw, int foot, float weight) {
    if (weatherNow().cover < .05f || length(vec2{p.x - gEye.x, p.y - gEye.y}) > 90) return -1; if (all.empty()) all.reserve(1024); uint32_t k; if (all.size() < MOST) { k = uint32_t(all.size()); all.push_back({}); } else { k = uint32_t(next++ % MOST); if (all[k].on) { touch(all[k]); drop(k); } }
    static uint32_t made = 0; made++; Print& q = all[k]; q = {p.x, p.y, yaw, 0, yaw, fallen, .86f + .14f * clampf(weight, .3f, 1.8f) + .05f * (hs(made, 5) - .5f), uint8_t(foot & 1), uint8_t(foot >> 1 & 3), uint16_t(made * 40503u >> 4), true}; at_[key(cell(p.x), cell(p.y))].push_back(k); count++; touch(q); return int(k);
}
void snowGroove(vec3 p, float yaw, float len, float wide) { const int k = snowStep(p, yaw, 0, 1); if (k < 0) return; Print& q = all[size_t(k)]; q.sole = GROOVE; q.drag = std::min(len * .5f + .01f, .36f); q.to = wide * .5f; q.press = .80f; touch(q); }
void snowLift(int k, float to) { if (k < 0 || size_t(k) >= all.size() || !all[size_t(k)].on) return; Print& p = all[size_t(k)]; float z, t; if (!lies(p.x, p.y, z, t) || t < .05f) return; p.drag = (.06f + .16f * hs(p.seed, 9)) * smoothstep(.04f, .10f, t); p.to = to + .16f * (hs(p.seed, 10) - .5f); touch(p); }
bool trailLine(const std::string& l, const World& w) {
    if (l.rfind("trail", 0)) return false; if (l == "trail off") { forget(); return true; } float x, y, yaw; int n = 0; char how[16] = "walk"; if (sscanf(l.c_str(), "trail %f %f %f %d %15s", &x, &y, &yaw, &n, how) < 4) { fprintf(stderr, "trail x y yaw steps [walk|run|jump], or trail off\n"); return true; }
    if (weatherNow().cover < .05f) fprintf(stderr, "trail: no snow lies; a view in snow has to come before it\n"); gEye = {x, y, w.groundZ(x, y) + 1.65f}; const float a = yaw * PI / 180, c = std::cos(a), s = std::sin(a); const bool run = !strcmp(how, "run"), jump = !strcmp(how, "jump"); int was = -1;
    for (int k = 0; k < n; k++) { const float u = (jump ? k / 2 * 1.6f : run ? 1.25f * k : .72f * k) + .04f * (hs(uint32_t(k), 3) - .5f), v = (k & 1 ? -1 : 1) * (run ? .06f : .095f) + .03f * (hs(uint32_t(k), 4) - .5f); const vec3 p{x + c * u - s * v, y + s * u + c * v, 0}; const int q = snowStep({p.x, p.y, w.groundZ(p.x, p.y)}, a + (k & 1 ? -.10f : .10f) + .08f * (hs(uint32_t(k), 5) - .5f), k & 1, jump ? 1.5f : run ? 1.25f : 1.f); if (k + 1 < n || jump) snowLift(was, a); was = q; }
    return true;
}
