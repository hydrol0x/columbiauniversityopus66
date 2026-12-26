// Hair of one's own and the clothes of the bodies. The file gives hair as it hangs without clothes. Of every piece of clothing two maps are kept, how far it reaches ahead and behind over each place of the plane of the shoulders; what hangs inside
// is moved ahead or behind until it lies on the cloth, each lock as a whole to one side. And of every cap a map by direction from the head: hair and scalp under it are drawn in, so that a cap made for the body's own skull holds any other.
#include "ownwear.h"
#include "person.h"
#include <algorithm>
#include <cmath>
#include <map>
#include <numeric>
namespace {
const int W = 24, H = 36; const float Y0 = -.24f, Z0 = .88f, C = .02f; const float NONE = -9;
struct Sheet { int build = 0, kind = 0; std::vector<float> ahead, behind; std::vector<float> cap; };      // ahead: greatest x; behind: least x, turned round
const int CW = 64, CH = 32; std::map<int, Sheet> gSheet; vec3 capMiddle(vec3 head) { return head + vec3{.012f, 0, .075f}; }
}
void wearKeep(int part, int build, int kind, const std::vector<vec3>& t) {
    Sheet s; s.build = build; s.kind = kind; if (kind == 2) s.cap.assign(size_t(CW * CH), 0); else s.ahead.assign(size_t(W * H), NONE), s.behind = s.ahead; const vec3 m = capMiddle(personRestOf(build, PB_HEAD)); bool any = false;
    for (size_t k = 0; k + 2 < t.size(); k += 3) { const int n = kind == 2 ? 6 : std::clamp(int(std::max({length(t[k + 1] - t[k]), length(t[k + 2] - t[k]), length(t[k + 2] - t[k + 1])}) / (C * .5f)) + 1, 1, 24); for (int a = 0; a <= n; a++) for (int b = 0; a + b <= n; b++) { const vec3 p = (t[k] * float(a) + t[k + 1] * float(b) + t[k + 2] * float(n - a - b)) * (1.f / float(n));
        if (kind == 2) { const vec3 q = p - m; const float l = length(q); if (l < .02f) continue; const int i = std::min(CW - 1, int((std::atan2(q.y, q.x) / (2 * PI) + .5f) * CW)), j = std::min(CH - 1, int((std::asin(clampf(q.z / l, -1, 1)) / PI + .5f) * CH)); float& o = s.cap[size_t(j * CW + i)]; o = o > 0 ? std::min(o, l) : l; any = true; }
        else { const int i = int(std::floor((p.y - Y0) / C)), j = int(std::floor((p.z - Z0) / C)); if (i < 0 || j < 0 || i >= W || j >= H) continue; float &u = s.ahead[size_t(j * W + i)], &v = s.behind[size_t(j * W + i)]; u = std::max(u, p.x); v = std::max(v, -p.x); any = true; } } }
    if (any) gSheet[part] = std::move(s);
}
uint32_t wearKey(const PersonDraw& d) { uint32_t h = 2166136261u; for (uint32_t v : {uint32_t(d.build), uint32_t(d.outfit), uint32_t(d.capOn), uint32_t(d.hood), uint32_t(d.vest), uint32_t(d.coat), uint32_t(d.jacket), uint32_t(d.scarf), uint32_t(d.sling), uint32_t(d.bag), uint32_t(d.style), uint32_t(d.over), uint32_t(d.low)}) h = (h ^ v) * 16777619u; return h; }
static float over(const std::vector<float>& m, float y, float z) {      // between four places; those with nothing do not count
    const float u = (y - Y0) / C - .5f, v = (z - Z0) / C - .5f; const int i = int(std::floor(u)), j = int(std::floor(v)); float s = 0, w = 0; for (int q = 0; q < 4; q++) { const int a = i + (q & 1), b = j + (q >> 1); if (a < 0 || b < 0 || a >= W || b >= H) continue; const float x = m[size_t(b * W + a)]; if (x <= NONE) continue; const float g = (q & 1 ? u - float(i) : 1 - u + float(i)) * (q >> 1 ? v - float(j) : 1 - v + float(j)) + 1e-4f; s += x * g; w += g; } return w > .02f ? s / w : NONE;
}
static void smoothen(std::vector<float>& m) { std::vector<float> o = m; for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { float s = 0, w = 0; for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) { const int x = i + a, y = j + b; if (x < 0 || y < 0 || x >= W || y >= H || o[size_t(y * W + x)] <= NONE) continue; const float g = float((2 - std::abs(a)) * (2 - std::abs(b))); s += o[size_t(y * W + x)] * g; w += g; } if (w > 0 && o[size_t(j * W + i)] > NONE) m[size_t(j * W + i)] = std::max(o[size_t(j * W + i)] - .004f, s / w); } }
void wearOver(const PersonDraw& d, vec3 bone, std::vector<head::Skin>& skin, const std::vector<uint8_t>& kinds, std::vector<head::Free>& v, const std::vector<uint32_t>& ix, uint32_t beard, int flags) {
    std::vector<float> ahead(size_t(W * H), NONE), behind = ahead, cap; for (auto& e : gSheet) { const Sheet& s = e.second; if (s.build != d.build || !personWears(e.first, d)) continue;
        if (s.kind == 2) { if (cap.empty()) cap = s.cap; else for (size_t k = 0; k < cap.size(); k++) if (s.cap[k] > 0) cap[k] = cap[k] > 0 ? std::min(cap[k], s.cap[k]) : s.cap[k]; } else for (size_t k = 0; k < ahead.size(); k++) { ahead[k] = std::max(ahead[k], s.ahead[k]); if (s.kind == 0) behind[k] = std::max(behind[k], s.behind[k]); } }
    if (!cap.empty() && !(flags & head::COVERS)) {      // the inside of the cap; between its edge and the bare head it lets go over a few degrees
        const vec3 m = capMiddle(bone); const auto look = [&](vec3 q, float& r) { const float l = std::max(length(q), 1e-6f), x = (std::atan2(q.y, q.x) / (2 * PI) + .5f) * CW - .5f, y = (std::asin(clampf(q.z / l, -1, 1)) / PI + .5f) * CH - .5f; const int i = int(std::floor(x)), j = int(std::floor(y)); float s = 0, w = 0, all = 0; for (int b = -1; b <= 2; b++) for (int a = -1; a <= 2; a++) { const float g = std::max(0.f, 1.6f - std::fabs(float(i + a) - x)) * std::max(0.f, 1.6f - std::fabs(float(j + b) - y)); if (j + b < 0 || j + b >= CH) continue; const float c = cap[size_t((j + b) * CW + (i + a + CW) % CW)]; all += g; if (c > 0) s += c * g, w += g; } r = w > 0 ? s / w : 0; return all > 0 ? w / all : 0.f; };
        const auto draw = [&](float* p, float room) { const vec3 q = vec3{p[0], p[1], p[2]} - m; float r; const float k = smoothstep(.35f, .75f, look(q, r)), l = length(q), to = r - room; if (k <= 0 || l <= to) return; const vec3 a = m + q * (mixf(l, to, k) / l); p[0] = a.x; p[1] = a.y; p[2] = a.z; };
        for (size_t k = 0; k < skin.size(); k++) if (kinds[k] == 0) draw(skin[k].p, .008f); std::vector<uint8_t> is(v.size(), 0); for (uint32_t k = 0; k < beard && k < ix.size(); k++) is[ix[k]] = 1; for (size_t k = 0; k < v.size(); k++) if (is[k]) draw(v[k].p, .0035f); }
    smoothen(ahead); smoothen(behind); if (v.empty()) return;
    // locks: corners that hang together by triangles
    std::vector<uint32_t> up(v.size()); std::iota(up.begin(), up.end(), 0u); const auto root = [&](uint32_t a) { while (up[a] != a) a = up[a] = up[up[a]]; return a; }; for (size_t k = 0; k + 2 < ix.size() && k < beard; k += 3) for (int e = 1; e < 3; e++) { const uint32_t a = root(ix[k]), b = root(ix[k + size_t(e)]); if (a != b) up[b] = a; }
    std::vector<float> side(v.size(), 0), many(v.size(), 0); struct At { float a, b; }; std::vector<At> at(v.size(), {NONE, NONE}); for (size_t k = 0; k < v.size(); k++) { const head::Free& c = v[k]; if (c.what > 1 || c.p[2] > 1.56f || c.p[2] < Z0 || std::fabs(c.p[1]) > .235f) continue; at[k] = {over(ahead, c.p[1], c.p[2]), over(behind, c.p[1], c.p[2])}; if (at[k].a <= NONE || at[k].b <= NONE) continue; const uint32_t r = root(uint32_t(k)); side[r] += c.p[0] - (at[k].a - at[k].b) * .5f; many[r]++; }
    for (size_t k = 0; k < v.size(); k++) { if (at[k].a <= NONE || at[k].b <= NONE) continue; head::Free& c = v[k]; const uint32_t r = root(uint32_t(k)); const float mid = (at[k].a - at[k].b) * .5f; const bool front = c.what == 1 ? side[r] > 0 : c.p[0] > mid; const float in = smoothstep(1.56f, 1.50f, c.p[2]), lies = .005f + .010f * (float(c.open) / 255);
        if (front) { const float to = at[k].a + lies; if (c.p[0] < to) c.p[0] = mixf(c.p[0], to + .15f * std::max(0.f, c.p[0] - mid), in); } else { const float to = -at[k].b - lies; if (c.p[0] > to) c.p[0] = mixf(c.p[0], to - .15f * std::max(0.f, mid - c.p[0]), in); } }
}
