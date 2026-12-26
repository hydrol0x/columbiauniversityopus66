// See headmath.h. Kept apart from everything else on purpose: tools/person/own/headmath.sh compiles this one file (with stb.cpp for JPEG and deflate) for the page.
#include "headmath.h"
#include "owncurve.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <map>
#define STBI_ONLY_JPEG
#include "stb_image.h"
namespace head {
static const float STEP = 5e-5f;      // of all places in the file: .05 mm
static V3 operator+(V3 a, V3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static V3 operator-(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static V3 operator*(V3 a, float s) { return {a.x * s, a.y * s, a.z * s}; }
static float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static V3 unit(V3 a) { const float l = std::sqrt(dot(a, a)); return l > 1e-12f ? a * (1 / l) : V3{0, 0, 1}; }
static float clamp(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static float smooth(float a, float b, float x) { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
static float mix(float a, float b, float k) { return a + (b - a) * k; }
static V3 un(uint32_t n) { const auto f = [&](int s) { const int v = int(n >> s & 1023); return float(v > 511 ? v - 1024 : v) / 511.f; }; return unit({f(0), f(10), f(20)}); }
static uint32_t pack(V3 a) { const auto f = [](float v) { return uint32_t(int(std::lround(clamp(v, -1, 1) * 511)) & 1023); }; return f(a.x) | f(a.y) << 10 | f(a.z) << 20; }
static V3 unoct(int8_t a, int8_t b) { V3 n{float(a) / 127, float(b) / 127, 0}; n.z = 1 - std::fabs(n.x) - std::fabs(n.y); if (n.z < 0) { const float x = n.x; n.x = (1 - std::fabs(n.y)) * (x < 0 ? -1.f : 1.f); n.y = (1 - std::fabs(x)) * (n.y < 0 ? -1.f : 1.f); } return unit(n); }
template <class T> static T take(const uint8_t*& p) { T t; memcpy(&t, p, sizeof t); p += sizeof t; return t; }
bool inflate(const uint8_t* p, size_t n, std::vector<uint8_t>& out, size_t most) {      // zlib, as CompressionStream("deflate") writes it; never more than most
    out.resize(most); const int k = n < 1u << 28 && most < 1u << 28 ? stbi_zlib_decode_buffer((char*)out.data(), int(most), (const char*)p, int(n)) : -1; if (k < 0) { out.clear(); return false; } out.resize(size_t(k)); return true;
}
static bool jpeg(const uint8_t* p, size_t n, int ways, int most, int& size, std::vector<uint8_t>& px) {
    int w = 0, h = 0, c = 0; if (n < 4 || n > 1u << 24 || !stbi_info_from_memory(p, int(n), &w, &h, &c) || w != h || w > most || w < 16 || (w & (w - 1))) return false;
    uint8_t* a = stbi_load_from_memory(p, int(n), &w, &h, &c, ways); if (!a) return false; size = w; px.assign(a, a + size_t(w) * size_t(h) * size_t(ways)); stbi_image_free(a); return true;
}
static const float* linear() { static float t[256]; static const bool made = [] { for (int k = 0; k < 256; k++) { const float s = float(k) / 255; t[k] = s < .04045f ? s / 12.92f : std::pow((s + .055f) / 1.055f, 2.4f); } return true; }(); (void)made; return t; }

// ---- the mean head
static void slopes(const Mean& m, const std::vector<V3>& at, std::vector<V3>& out) {      // of the finest range; corners in one place have one slope
    std::vector<V3> s(m.distinct); for (uint32_t k = 0; k < m.r[0].solid; k += 3) { const uint32_t a = m.i[k], b = m.i[k + 1], c = m.i[k + 2]; const V3 n = cross(at[b] - at[a], at[c] - at[a]); for (uint32_t q : {a, b, c}) s[m.whole[q]] = s[m.whole[q]] + n; }
    out.resize(at.size()); for (size_t k = 0; k < at.size(); k++) out[k] = unit(s[m.whole[k]]);
}
bool Mean::read(const uint8_t* file, size_t n) {
    std::vector<uint8_t> a, raw; if (n < 16) return false; uint32_t total, wide; memcpy(&total, file, 4); memcpy(&wide, file + 4, 4); if (!memcmp(file, "FACE", 4)) raw.assign(file, file + n); else {      // packed as tools/person/pack.py does it: lines of so many bytes, the difference to the one before, column by column
        if (total > 1u << 24 || wide < 1 || wide > 256 || total % wide || !inflate(file + 8, n - 8, a, total) || a.size() != total) return false;
        raw.resize(total); const size_t rows = total / wide; for (size_t c = 0; c < wide; c++) { uint8_t s = 0; for (size_t r = 0; r < rows; r++) raw[r * wide + c] = s = uint8_t(s + a[c * rows + r]); } }
    if (raw.size() < 120 || memcmp(raw.data(), "FACE\2\0\0\0", 8)) return false;
    const uint8_t *p = raw.data() + 8, *end = raw.data() + raw.size(); const auto room = [&](size_t k) { return size_t(end - p) >= k; }; for (auto& q : pivot) q = take<V3>(p); for (uint32_t k = take<uint32_t>(p); k; k--) { if (!room(1)) return false; const size_t l = take<uint8_t>(p); if (!room(l + 80)) return false; name.emplace_back((const char*)p, (const char*)p + l); p += l; } p += 60;
    for (auto& q : r) { if (!room(16)) return false; q.base = uint32_t(v.size()); q.first = uint32_t(i.size()); q.corners = take<uint32_t>(p); q.count = take<uint32_t>(p); q.solid = take<uint32_t>(p); q.shapes = take<uint32_t>(p); const size_t shape = size_t(q.shapes) * q.corners * 8; if (q.corners > 65535 || q.count > 400000 || q.shapes > 64 || !room(q.corners * sizeof(MeanCorner) + q.count * 4 + shape * 2)) return false;
        v.resize(q.base + q.corners); memcpy(&v[q.base], p, q.corners * sizeof(MeanCorner)); p += q.corners * sizeof(MeanCorner); for (uint32_t k = 0; k < q.count; k++) i.push_back(q.base + take<uint32_t>(p)); q.shape.resize(shape); if (shape) memcpy(q.shape.data(), p, shape * 2); p += shape * 2; }
    std::map<std::array<int, 4>, uint32_t> at, any; const auto key = [](const MeanCorner& c, bool kind) { return std::array<int, 4>{int(std::lround(c.p[0] * 1e6)), int(std::lround(c.p[1] * 1e6)), int(std::lround(c.p[2] * 1e6)), kind ? c.x[0] : 0}; };
    const uint32_t m = r[0].corners; whole.resize(m); for (uint32_t k = 0; k < m; k++) { whole[k] = at.emplace(key(v[k], true), uint32_t(at.size())).first->second; any.emplace(key(v[k], false), k); } distinct = uint32_t(at.size());
    for (int l = 0; l < 3; l++) { from[l].resize(r[l].corners); for (uint32_t k = 0; k < r[l].corners; k++) { const MeanCorner& c = v[r[l].base + k]; if (!l) { from[l][k] = k; continue; } auto f = any.find(key(c, false)); if (f != any.end()) { from[l][k] = f->second; continue; }
        float best = 1e9f; for (uint32_t q = 0; q < m; q++) if (v[q].x[0] == c.x[0]) { const float x = v[q].p[0] - c.p[0], y = v[q].p[1] - c.p[1], z = v[q].p[2] - c.p[2], d = x * x + y * y + z * z; if (d < best) best = d, from[l][k] = q; } } }      // lashes of the middle range are cards of their own: they go with the nearest of the finest
    n0.resize(v.size()); t0.resize(v.size()); for (size_t k = 0; k < v.size(); k++) n0[k] = un(v[k].n), t0[k] = un(v[k].t); std::vector<V3> q; for (uint32_t k = 0; k < m; k++) q.push_back({v[k].p[0], v[k].p[1], v[k].p[2]}); slopes(*this, q, c0); return true;
}
int Mean::shape(const char* n) const { for (size_t k = 0; k < name.size(); k++) if (name[k].size() == strlen(n) && !memcmp(name[k].data(), n, name[k].size())) return int(k); return -1; }

// ---- the file
struct Cut { const uint8_t* p = nullptr; size_t n = 0; };
static Cut part(const uint8_t* f, size_t n, const char* what) {
    const int many = f[6] | f[7] << 8; for (int k = 0; k < many; k++) { const uint8_t* e = f + 8 + k * 12; uint32_t o, l; memcpy(&o, e + 4, 4); memcpy(&l, e + 8, 4); if (!memcmp(e, what, 4)) return o <= n && l <= n - o ? Cut{f + o, l} : Cut{}; } return {};
}
// planes of bytes: all the first bytes of every corner, then all the second ones; what differs little from the corner before is written as that difference
struct Planes { const uint8_t* p; size_t n; size_t at = 0; template <class T> T get(size_t k) const { uint8_t b[sizeof(T)]; for (size_t q = 0; q < sizeof(T); q++) b[q] = p[at + q * n + k]; T t; memcpy(&t, b, sizeof t); return t; } template <class T> void next() { at += sizeof(T) * n; } };
static const size_t FREE = 21;      // bytes a corner: place 6, slope 2, strand 2, place in the picture 4, corner of the skull 2, what 1, openness 1, tint 3
static Err freeRead(const Mean& m, const Head& h, Cut c, FreePart& f, bool pictures) {
    if (c.n < 32) return CUT_SHORT; const uint8_t* p = c.p; const uint8_t form = take<uint8_t>(p); if (form != 1 && form != 2) return OK; f.flags = take<uint8_t>(p); f.kind = take<uint8_t>(p); f.metal = float(take<uint8_t>(p)) / 255; for (float& t : f.tint) t = linear()[take<uint8_t>(p)]; f.lens[3] = float(take<uint8_t>(p)) / 255; for (int k = 0; k < 3; k++) f.lens[k] = linear()[take<uint8_t>(p)]; p++;
    const uint32_t raw = take<uint32_t>(p), packed = take<uint32_t>(p), colour = take<uint32_t>(p), cover = take<uint32_t>(p); p += 4; if (raw > 4u << 20) return TOO_MUCH; if (size_t(packed) + colour + cover > c.n - 32) return CUT_SHORT; std::vector<uint8_t> b; if (!inflate(p, packed, b, raw) || b.size() != raw) return CUT_SHORT; if (form == 2) { if (!grownRead(b.data(), b.size(), f.locks)) return CUT_SHORT; if (pictures) f.pic = strandSheet(); return OK; } if (raw < 24) return CUT_SHORT;
    const uint8_t* q = b.data(); uint32_t n[6]; memcpy(n, q, 24); q += 24; size_t need = 24; for (int r = 0; r < 3; r++) { if (n[r * 2] > 65535 || n[r * 2 + 1] > 66000 + 3 || n[r * 2 + 1] % 3) return TOO_MUCH; need += n[r * 2] * FREE + n[r * 2 + 1] * 2; } if (need > raw) return CUT_SHORT;
    for (int r = 0; r < 3; r++) { const size_t k = n[r * 2], e = n[r * 2 + 1]; f.v[r].resize(k); Planes s{q, k}; int16_t x = 0, y = 0, z = 0; for (size_t j = 0; j < k; j++) { Planes a = s; x = int16_t(x + a.get<int16_t>(j)); a.next<int16_t>(); y = int16_t(y + a.get<int16_t>(j)); a.next<int16_t>(); z = int16_t(z + a.get<int16_t>(j)); Free& o = f.v[r][j]; o.p[0] = float(x) * STEP; o.p[1] = float(y) * STEP; o.p[2] = 1.6f + float(z) * STEP; } for (int j = 0; j < 3; j++) s.next<int16_t>();
        for (int way = 0; way < 2; way++) { for (size_t j = 0; j < k; j++) { Planes a = s; const int8_t u = a.get<int8_t>(j); a.next<int8_t>(); const int8_t w = a.get<int8_t>(j); (way ? f.v[r][j].t : f.v[r][j].n) = pack(unoct(u, w)); } s.next<int8_t>(); s.next<int8_t>(); }
        for (int way = 0; way < 2; way++) { uint16_t u = 0; for (size_t j = 0; j < k; j++) f.v[r][j].uv[way] = u = uint16_t(u + s.get<uint16_t>(j)); s.next<uint16_t>(); }
        std::vector<uint16_t> on(k); { uint16_t u = 0; for (size_t j = 0; j < k; j++) { on[j] = u = uint16_t(u + s.get<uint16_t>(j)); if (u >= m.r[0].corners) return TOO_MUCH; } s.next<uint16_t>(); } for (size_t j = 0; j < k; j++) f.v[r][j].what = s.get<uint8_t>(j); s.next<uint8_t>(); for (size_t j = 0; j < k; j++) f.v[r][j].open = s.get<uint8_t>(j); s.next<uint8_t>(); for (int c = 0; c < 3; c++) { uint8_t u = 0; for (size_t j = 0; j < k; j++) f.v[r][j].tint[c] = u = uint8_t(u + s.get<uint8_t>(j)); s.next<uint8_t>(); } for (size_t j = 0; j < k; j++) f.v[r][j].tint[3] = 0; q += k * FREE;
        // what moves a corner: its place on the skull does as long as it lies near it; what hangs below the jaw goes over to neck and chest, the lower the more, and swings the more, the farther it is from where it grows
        for (size_t j = 0; j < k; j++) { Free& o = f.v[r][j]; const V3 at{o.p[0], o.p[1], o.p[2]}, root = h.at[on[j]]; const float away = std::sqrt(dot(at - root, at - root)), low = (f.flags & STIFF) || o.what > 1 ? 0.f : smooth(1.55f, 1.475f, at.z), chest = smooth(1.525f, 1.435f, at.z) * low; o.w[2] = uint8_t(std::lround(255 * chest)); o.w[1] = uint8_t(std::lround(255 * (low - chest) * .6f)); o.w[0] = uint8_t(255 - o.w[1] - o.w[2]);
            o.loose = f.flags & STIFF || o.what > 1 ? 0 : uint8_t(std::lround(255 * smooth(.03f, .30f, away))); o.deep = 0; o.more = 0; }
        f.i[r].resize(e); const Planes i{q, e}; uint16_t u = 0; for (size_t j = 0; j < e; j++) { u = uint16_t(u + i.get<uint16_t>(j)); if (u >= k) return TOO_MUCH; f.i[r][j] = u; } q += e * 2; }
    if (pictures && colour) { std::vector<uint8_t> a; int s = 0, t = 0; if (!jpeg(p + packed, colour, 4, 1024, s, f.pic.px)) return BAD_PICTURE; f.pic.size = s; if (cover) { if (!jpeg(p + packed + colour, cover, 1, 1024, t, a)) return BAD_PICTURE; for (int y = 0; y < s; y++) for (int x = 0; x < s; x++) f.pic.px[size_t(y * s + x) * 4 + 3] = a[size_t(y * t / s) * size_t(t) + size_t(x * t / s)]; } }
    return OK;
}
Err read(const Mean& m, const uint8_t* f, size_t n, Head& h, bool pictures) {
    if (n < 8 || memcmp(f, "HEAD", 4) || f[4] != 2) return NOT_A_HEAD; h = Head(); h.body = f[5] & 7; if (8 + size_t(f[6] | f[7] << 8) * 12 > n) return CUT_SHORT; const uint32_t c = m.r[0].corners;
    { const Cut q = part(f, n, "MOVE"); std::vector<uint8_t> b; if (!q.p || !inflate(q.p, q.n, b, size_t(c) * 6) || b.size() != size_t(c) * 6) return NO_CORNERS; const Planes s{b.data(), c}; h.at.resize(c); int16_t d[3] = {0, 0, 0}; for (uint32_t k = 0; k < c; k++) { Planes a = s; for (int16_t& e : d) e = int16_t(e + a.get<int16_t>(k)), a.next<int16_t>(); h.at[k] = V3{m.v[k].p[0], m.v[k].p[1], m.v[k].p[2]} + V3{float(d[0]), float(d[1]), float(d[2])} * STEP; if (std::abs(d[0]) > 1600 || std::abs(d[1]) > 1600 || std::abs(d[2]) > 1600) return TOO_MUCH; } }
    { const Cut q = part(f, n, "TONE"); static const uint8_t USUAL[18] = {198, 150, 126, 52, 42, 35, 58, 46, 38, 62, 46, 35, 92, 70, 50, 190, 142, 118}; const bool there = q.p && q.n >= 44; const uint8_t* t = there ? q.p : USUAL; for (int k = 0; k < 6; k++) h.tone[k] = {linear()[t[k * 3]], linear()[t[k * 3 + 1]], linear()[t[k * 3 + 2]]};
      if (there) memcpy(h.pivot, q.p + 20, 24); else for (int e = 0; e < 2; e++) { V3 s; int w = 0; for (uint32_t k = 0; k < c; k++) if (m.v[k].x[0] == 1 && (m.v[k].p[1] > 0) == (e == 0)) s = s + h.at[k] - V3{m.v[k].p[0], m.v[k].p[1], m.v[k].p[2]}, w++; h.pivot[e] = m.pivot[e] + s * (1.f / float(std::max(1, w))); } }
    { static const int UP[2] = {490, 3367}, LOW[2] = {503, 3380}; for (int k = 0; k < 2; k++) h.lid[k] = clamp((h.at[size_t(UP[k])].z - h.at[size_t(LOW[k])].z) / std::max(1e-4f, m.v[size_t(UP[k])].p[2] - m.v[size_t(LOW[k])].p[2]), .3f, 2.f); }      // how wide the eyes stand open, against the mean head: so much farther the lids go
    { const Cut q = part(f, n, "OPEN"); std::vector<uint8_t> b; if (q.p && inflate(q.p, q.n, b, size_t(c) * 2) && b.size() == size_t(c) * 2) { h.open.resize(b.size()); for (size_t w = 0; w < 2; w++) for (uint32_t k = 0; k < c; k++) h.open[k * 2 + w] = uint8_t(m.v[k].x[1 + w] + b[w * c + k]); } }
    {   // the shapes of the finest range for this head: the lids go as much farther as its eyes stand open, then what the file says, then no closed lid may lie inside the ball it slides over
        h.own = m.r[0].shape; const int blink[2] = {m.shape("eyeBlinkLeft"), m.shape("eyeBlinkRight")}; const auto at = [&](int s, uint32_t k) { return &h.own[(size_t(s) * c + k) * 8]; }; const auto to = [](float v) { return int16_t(std::lround(clamp(v, -32000, 32000))); };
        for (int e = 0; e < 2; e++) if (blink[e] >= 0) for (uint32_t k = 0; k < c; k++) for (int a = 0; a < 3; a++) { int16_t& o = at(blink[e], k)[a]; o = to(float(o) * h.lid[e]); }
        const Cut q = part(f, n, "LIDS"); std::vector<uint8_t> b; if (q.p && inflate(q.p, q.n, b, 1u << 18) && b.size() > 1) { const uint8_t *p = b.data() + 1, *end = b.data() + b.size();
            for (int k = b[0]; k && end - p >= 4; k--) { const uint32_t s = take<uint8_t>(p); const float step = float(take<uint8_t>(p)) * 5.f /* .01 mm in steps of 2 micrometres */; const size_t w = take<uint16_t>(p); if (size_t(end - p) < w * 5 || s >= m.r[0].shapes) return TOO_MUCH; for (size_t j = 0; j < w; j++) { uint16_t e; memcpy(&e, p + j * 2, 2); if (e >= c) return TOO_MUCH; for (size_t a = 0; a < 3; a++) { int16_t& o = at(int(s), e)[a]; o = to(float(o) + step * float(int8_t(p[w * 2 + j * 3 + a]))); } } p += w * 5; } }
        for (int e = 0; e < 2; e++) if (blink[e] >= 0) { const V3 mid = h.pivot[e]; std::vector<V3> d; std::vector<float> r; for (uint32_t k = 0; k < c; k++) if (m.v[k].x[0] == 1 && (m.v[k].p[1] > 0) == (e == 0)) { const V3 o = h.at[k] - mid; const float l = std::sqrt(dot(o, o)); if (l > 1e-4f) d.push_back(o * (1 / l)), r.push_back(l); }
            for (uint32_t k = 0; k < c; k++) { int16_t* o = at(blink[e], k); if ((m.v[k].x[0] != 0 && m.v[k].x[0] != 2) || std::abs(o[0]) + std::abs(o[1]) + std::abs(o[2]) < 25) continue; const V3 p = h.at[k] + V3{float(o[0]), float(o[1]), float(o[2])} * 2e-6f - mid; const float l = std::sqrt(dot(p, p)); if (l > .022f || l < 1e-4f || p.x < 0) continue;
                float near = -2, ball = 0; for (size_t j = 0; j < d.size(); j++) if (const float g = dot(d[j], p) / l; g > near) near = g, ball = r[j]; const float want = ball + (m.v[k].x[0] == 2 ? .0008f : .00055f); if (near < .97f || l >= want) continue; const V3 x = p * (want / l) - p; o[0] = to(float(o[0]) + x.x * 5e5f); o[1] = to(float(o[1]) + x.y * 5e5f); o[2] = to(float(o[2]) + x.z * 5e5f); } } }
    if (const Cut q = part(f, n, "KIND"); q.p && q.n >= 8 && q.p[0] == 1) h.ready = q.p[1], h.beard = q.p[3], h.tall = float(q.p[4]) / 100, h.wide = float(q.p[5]) / 100, h.form = q.p[6], h.glasses = q.p[7];
    if (pictures) { const Cut q = part(f, n, "COLR"), g = part(f, n, "FOLD"), t = part(f, n, "THIN"); if (!q.p) return NO_COLOUR; if (!jpeg(q.p, q.n, 4, 2048, h.colour.size, h.colour.px)) return BAD_PICTURE;
        if (t.p) { std::vector<uint8_t> a; int s = 0; if (!jpeg(t.p, t.n, 1, 1024, s, a)) return BAD_PICTURE; const int w = h.colour.size; for (int y = 0; y < w; y++) for (int x = 0; x < w; x++) { const float u = clamp((float(x) + .5f) * float(s) / float(w) - .5f, 0, float(s) - 1.001f), v = clamp((float(y) + .5f) * float(s) / float(w) - .5f, 0, float(s) - 1.001f); const int i = int(u), j = int(v); const float a_ = u - float(i), b_ = v - float(j); const uint8_t* e = &a[size_t(j) * size_t(s) + size_t(i)]; h.colour.px[size_t(y * w + x) * 4 + 3] = uint8_t((float(e[0]) * (1 - a_) + float(e[1]) * a_) * (1 - b_) + (float(e[s]) * (1 - a_) + float(e[s + 1]) * a_) * b_ + .5f); } }
        if (g.p) { if (!jpeg(g.p, g.n, 4, 1024, h.fold.size, h.fold.px)) return BAD_PICTURE; } else h.fold.size = 16, h.fold.px.assign(16 * 16 * 4, 128); for (size_t k = 0; k < h.fold.px.size(); k += 4) { uint8_t* e = &h.fold.px[k]; const uint8_t nx = e[0], r = e[2]; e[0] = r; e[3] = nx; } }      // as face.frag reads it: gloss in red, the slope across in alpha
    for (const auto& w : {std::pair<const char*, FreePart*>{"HAIR", &h.hair}, {"BEAR", &h.chin}, {"GLAS", &h.glass}}) if (const Cut q = part(f, n, w.first); q.p) if (const Err e = freeRead(m, h, q, *w.second, pictures)) { *w.second = FreePart(); return e; }
    h.glass.flags |= STIFF; return OK;
}

// ---- corners
void corners(const Mean& m, const Head& h, std::vector<Skin>& out) {
    std::vector<V3> c1; slopes(m, h.at, c1); out.resize(m.v.size());
    for (int r = 0; r < 3; r++) for (uint32_t k = 0; k < m.r[r].corners; k++) {
        const size_t e = m.r[r].base + k; const MeanCorner& c = m.v[e]; const uint32_t f = m.from[r][k]; V3 p = h.at[f] + V3{c.p[0] - m.v[f].p[0], c.p[1] - m.v[f].p[1], c.p[2] - m.v[f].p[2]};
        // the slopes in side A's file are finer than those worked out of the corners: they are turned as the latter turn from the mean head to this one
        const V3 a = m.c0[f], b = c1[f], x = cross(a, b); const float d = dot(a, b); const auto turn = [&](V3 q) { return d < -.9f ? q : q * d + cross(x, q) + x * (dot(x, q) / (1 + d)); }; const bool card = c.x[0] == 2 || c.x[0] == 3; Skin& o = out[e]; o.n = card ? c.n : pack(unit(turn(m.n0[e]))); o.t = card ? c.t : pack(unit(turn(m.t0[e])));
        o.p[0] = p.x; o.p[1] = p.y; o.p[2] = p.z; memcpy(o.x, c.x, 4); if (h.open.size() >= size_t(m.r[0].corners) * 2 && !card) memcpy(o.x + 1, &h.open[size_t(f) * 2], 2); }
}
void stand(const Mean& m, const V3* go, uint32_t base, Skin* v, size_t n) {
    for (size_t k = 0; k < n; k++) { const MeanCorner& c = m.v[base + k]; V3 s; float w = 0; for (int q = 0; q < 4; q++) if (c.w[q]) s = s + (c.b[q] < 44 ? go[c.b[q]] : go[5]) * float(c.w[q]), w += float(c.w[q]); s = c.x[0] == 1 ? go[5] : s * (1 / std::max(w, 1.f)); v[k].p[0] += s.x; v[k].p[1] += s.y; v[k].p[2] += s.z; }
}
void stand(const V3* go, Free* v, size_t n) { for (size_t k = 0; k < n; k++) { Free& c = v[k]; const V3 d = go[5] * (float(c.w[0]) / 255) + go[4] * (float(c.w[1]) / 255) + go[3] * (float(c.w[2]) / 255); c.p[0] += d.x; c.p[1] += d.y; c.p[2] += d.z; } }

// ---- pictures
std::vector<uint8_t> half(const std::vector<uint8_t>& a, int s, bool light) {
    static uint8_t code[4097]; static const bool made = [] { for (int k = 0; k <= 4096; k++) { const float l = float(k) / 4096; code[k] = uint8_t((l < .0031308f ? l * 12.92f : 1.055f * std::pow(l, 1 / 2.4f) - .055f) * 255 + .5f); } return true; }(); (void)made; const float* lin = linear();
    const size_t h = size_t(s / 2), n = size_t(s) * 4; std::vector<uint8_t> b(h * h * 4); for (size_t y = 0; y < h; y++) for (size_t x = 0; x < h; x++) for (size_t c = 0; c < 4; c++) { const uint8_t* p = &a[y * 2 * n + x * 8 + c]; b[(y * h + x) * 4 + c] = !light || c == 3 ? uint8_t((p[0] + p[4] + p[n] + p[n + 4] + 2) / 4) : code[size_t((lin[p[0]] + lin[p[4]] + lin[p[n]] + lin[p[n + 4]]) * 1024 + .5f)]; } return b;
}
static void block(const uint8_t* px /* 16 x 4 */, uint8_t* out, bool fine) {
    int lo = 255, hi = 0; for (int k = 0; k < 16; k++) lo = std::min<int>(lo, px[k * 4 + 3]), hi = std::max<int>(hi, px[k * 4 + 3]); uint64_t a = 0; out[0] = uint8_t(hi); out[1] = uint8_t(lo);
    if (hi > lo) for (int k = 0; k < 16; k++) { const int q = ((hi - px[k * 4 + 3]) * 14 + (hi - lo)) / ((hi - lo) * 2); a |= uint64_t(q == 0 ? 0 : q >= 7 ? 1 : q + 1) << (k * 3); } for (int k = 0; k < 6; k++) out[2 + k] = uint8_t(a >> (k * 8));
    float m[3] = {0, 0, 0}, v[6] = {0, 0, 0, 0, 0, 0}; for (int k = 0; k < 16; k++) for (int c = 0; c < 3; c++) m[c] += float(px[k * 4 + c]) / 16; for (int k = 0; k < 16; k++) { const float r = float(px[k * 4]) - m[0], g = float(px[k * 4 + 1]) - m[1], b = float(px[k * 4 + 2]) - m[2]; v[0] += r * r; v[1] += r * g; v[2] += r * b; v[3] += g * g; v[4] += g * b; v[5] += b * b; }
    float d[3] = {.6f, .7f, .4f}; for (int t = 0; t < 4; t++) { const float x = d[0] * v[0] + d[1] * v[1] + d[2] * v[2], y = d[0] * v[1] + d[1] * v[3] + d[2] * v[4], z = d[0] * v[2] + d[1] * v[4] + d[2] * v[5], l = std::max({std::fabs(x), std::fabs(y), std::fabs(z)}); if (l < 1e-6f) break; d[0] = x / l; d[1] = y / l; d[2] = z / l; }
    const float dd = std::max(1e-6f, d[0] * d[0] + d[1] * d[1] + d[2] * d[2]); float t0 = 1e9f, t1 = -1e9f; for (int k = 0; k < 16; k++) { float t = 0; for (int c = 0; c < 3; c++) t += (float(px[k * 4 + c]) - m[c]) * d[c]; t /= dd; t0 = std::min(t0, t); t1 = std::max(t1, t); }
    const auto to565 = [](const float* c) { return uint16_t(int(clamp(c[0] * 31 / 255 + .5f, 0, 31)) << 11 | int(clamp(c[1] * 63 / 255 + .5f, 0, 63)) << 5 | int(clamp(c[2] * 31 / 255 + .5f, 0, 31))); }; const auto from565 = [](uint16_t q, float* c) { const int r = q >> 11, g = q >> 5 & 63, b = q & 31; c[0] = float(r << 3 | r >> 2); c[1] = float(g << 2 | g >> 4); c[2] = float(b << 3 | b >> 2); };
    float A[3], B[3]; const float in = (t1 - t0) / 32; for (int c = 0; c < 3; c++) A[c] = m[c] + d[c] * (t1 - in), B[c] = m[c] + d[c] * (t0 + in); uint16_t bestA = 0, bestB = 0; uint32_t bestI = 0; float best = 1e18f;
    for (int turn = 0; turn < (fine ? 3 : 1); turn++) { uint16_t a5 = to565(A), b5 = to565(B); if (a5 < b5) std::swap(a5, b5); float p[4][3]; from565(a5, p[0]); from565(b5, p[1]); for (int c = 0; c < 3; c++) p[2][c] = (2 * p[0][c] + p[1][c]) / 3, p[3][c] = (p[0][c] + 2 * p[1][c]) / 3; uint32_t ix = 0; float err = 0, aa = 0, ab = 0, bb = 0, ax[3] = {0, 0, 0}, bx[3] = {0, 0, 0};
        for (int k = 0; k < 16; k++) { float e = 1e18f; int w = 0; if (a5 != b5) for (int q = 0; q < 4; q++) { float s = 0; for (int c = 0; c < 3; c++) { const float z = float(px[k * 4 + c]) - p[q][c]; s += z * z; } if (s < e) e = s, w = q; } else { e = 0; for (int c = 0; c < 3; c++) { const float z = float(px[k * 4 + c]) - p[0][c]; e += z * z; } } err += e; ix |= uint32_t(w) << (k * 2); static const float W[4] = {1, 0, 2.f / 3, 1.f / 3}; const float u = W[w], o = 1 - u; aa += u * u; ab += u * o; bb += o * o; for (int c = 0; c < 3; c++) ax[c] += u * float(px[k * 4 + c]), bx[c] += o * float(px[k * 4 + c]); }
        if (err < best) best = err, bestA = a5, bestB = b5, bestI = ix; const float det = aa * bb - ab * ab; if (det < 1e-3f) break; for (int c = 0; c < 3; c++) A[c] = (ax[c] * bb - bx[c] * ab) / det, B[c] = (bx[c] * aa - ax[c] * ab) / det; }
    memcpy(out + 8, &bestA, 2); memcpy(out + 10, &bestB, 2); memcpy(out + 12, &bestI, 4);
}
void bc3(const uint8_t* rgba, int w, int h, uint8_t* out, bool fine) { for (int y = 0; y < h; y += 4) for (int x = 0; x < w; x += 4) { uint8_t px[64]; for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) memcpy(px + (j * 4 + i) * 4, rgba + size_t(std::min(y + j, h - 1) * w + std::min(x + i, w - 1)) * 4, 4); block(px, out, fine); out += 16; } }
Levels levels(const Pic& p, int size, bool light, bool bc, bool cover) {
    Levels L; L.bc = bc; if (!p.size) return L; std::vector<uint8_t> a = p.px; int s = p.size; float want = 0; if (cover) { for (size_t k = 3; k < a.size(); k += 4) want += a[k] > 110; want /= float(a.size() / 4); } while (s > size) a = half(a, s, light), s /= 2; L.size = s;
    for (;; s /= 2) { std::vector<uint8_t> b = a; if (cover && s < p.size && want > .001f) { float lo = .5f, hi = 4; for (int t = 0; t < 8; t++) { const float g = (lo + hi) / 2; size_t n = 0; for (size_t k = 3; k < a.size(); k += 4) n += float(a[k]) * g > 110; (float(n) / float(a.size() / 4) < want ? lo : hi) = g; } for (size_t k = 3; k < b.size(); k += 4) b[k] = uint8_t(std::min(255.f, float(b[k]) * lo)); }
        if (bc) { std::vector<uint8_t> c(size_t((s + 3) / 4) * size_t((s + 3) / 4) * 16); bc3(b.data(), s, s, c.data(), s <= 512); L.l.push_back(std::move(c)); } else L.l.push_back(std::move(b)); if (s == 1) break; a = half(a, s, light); }
    return L;
}

// ---- all of it for the card
// The colours in the file are those of a picture on a screen. What a surface must have so that the campus shows that picture: src/owncurve.h
V3 turnedBack(V3 c) {
    const auto code = [](float x) { x = clamp(x, 0, 1); return x < .0031308f ? x * 12.92f : 1.055f * std::pow(x, 1 / 2.4f) - .055f; }; const auto by = [](const float* m, V3 v) { return V3{m[0] * v.x + m[1] * v.y + m[2] * v.z, m[3] * v.x + m[4] * v.y + m[5] * v.z, m[6] * v.x + m[7] * v.y + m[8] * v.z}; }; const V3 p = by(TO_CURVE, {code(c.x), code(c.y), code(c.z)}); const float l = p.x * .2126f + p.y * .7152f + p.z * .0722f; V3 o{1, 1, 1};
    for (const float* k : {CURVES[0], CURVES[1]}) { const auto un = [&](float x) { const float v = clamp((x - l) / k[2] + l, 1e-4f, .985f); return .18f * std::pow(v * k[1] / (1 - v), 1 / k[0]); }; const V3 q = by(FROM_CURVE, {un(p.x), un(p.y), un(p.z)}); o = {o.x * std::sqrt(std::max(q.x / k[3], 1e-4f)), o.y * std::sqrt(std::max(q.y / k[3], 1e-4f)), o.z * std::sqrt(std::max(q.z / k[3], 1e-4f))}; }
    const float top = std::max(c.x, std::max(c.y, c.z)), k = 1 - .60f * smooth(.25f, .60f, top) - .40f * smooth(.62f, .85f, top) /* near white the curve is flat, and turned round so steep that a flush became an orange patch */; const auto part = [&](float to, float was) { was = std::max(was, 1e-4f); return was * std::pow(to / was, k); }; o = {part(o.x, c.x), part(o.y, c.y), part(o.z, c.z)};
    const float most = std::max(o.x, std::max(o.y, o.z)); return most > .85f ? o * (.85f / most) : o;      // no skin gives back more
}
float turnedBy(V3 t) {      // how much lighter turnedBack() has made the colour that came out as t
    const auto lum = [](V3 q) { return q.x * .2126f + q.y * .7152f + q.z * .0722f; }; V3 c = t; for (int n = 0; n < 12; n++) { const V3 b = turnedBack(c); c = {clamp(c.x * std::sqrt(t.x / b.x), 1e-4f, 1), clamp(c.y * std::sqrt(t.y / b.y), 1e-4f, 1), clamp(c.z * std::sqrt(t.z / b.z), 1e-4f, 1)}; } return lum(t) / std::max(lum(c), 1e-4f);
}
void turnBack(Pic& p) {      // a whole picture, by a table of 33 steps a channel
    const int N = 33; static const std::vector<uint8_t> T = [] { std::vector<uint8_t> t(size_t(N * N * N) * 3); const auto light = [](int k) { const float v = float(k) / (N - 1); return v < .04045f ? v / 12.92f : std::pow((v + .055f) / 1.055f, 2.4f); }; const auto code = [](float x) { return uint8_t(std::lround(255 * (x < .0031308f ? x * 12.92f : 1.055f * std::pow(x, 1 / 2.4f) - .055f))); }; for (int r = 0; r < N; r++) for (int g = 0; g < N; g++) for (int b = 0; b < N; b++) { const V3 o = turnedBack({light(r), light(g), light(b)}); uint8_t* q = &t[size_t((r * N + g) * N + b) * 3]; q[0] = code(o.x); q[1] = code(o.y); q[2] = code(o.z); } return t; }();
    for (size_t k = 0; k + 3 < p.px.size(); k += 4) { int at[3], f[3]; for (int e = 0; e < 3; e++) { const int v = p.px[k + size_t(e)] * (N - 1); at[e] = std::min(v / 255, N - 2); f[e] = v - at[e] * 255; } int s[3] = {0, 0, 0}; for (int c = 0; c < 8; c++) { const int w = ((c & 4 ? f[0] : 255 - f[0]) * (c & 2 ? f[1] : 255 - f[1]) + 127) / 255 * (c & 1 ? f[2] : 255 - f[2]); const uint8_t* q = &T[size_t(((at[0] + (c >> 2)) * N + at[1] + (c >> 1 & 1)) * N + at[2] + (c & 1)) * 3]; for (int e = 0; e < 3; e++) s[e] += w * q[e]; } for (int e = 0; e < 3; e++) p.px[k + size_t(e)] = uint8_t(std::min(255, (s[e] + 32512) / 65025)); }
}
// Single hairs, which come last of all corners; each is bound to a corner of the lock it leaves (Cooked::tie), so that clothes move both
struct Laid { std::vector<Free> v; std::vector<uint32_t> tie; };
static void insideNose(const Mean& m, std::vector<Skin>& s) {      // the nostrils of the mean head are shallow and end in skin that the sun shines on like a cheek: their ground, by its openness (skin outside has 157 and more), becomes a hole that no light reaches (kind 255, so that the way there from skin, 0, passes the other kinds in no time: src/owneyes.h)
    const float ez = (m.pivot[0].z + m.pivot[1].z) * .5f, ex = m.pivot[0].x; for (int r = 0; r < 3; r++) for (uint32_t k = 0; k < m.r[r].corners; k++) { const size_t at = m.r[r].base + k; if (at >= s.size()) break; const MeanCorner& c = m.v[at]; const float z = c.p[2] - ez, y = std::fabs(c.p[1]); if (c.x[0] || c.x[1] > 135 || z < -.0535f || z > -.040f || y < .0025f || y > .0125f || c.p[0] < ex + .018f) continue; Skin& q = s[at]; q.x[0] = 255; q.x[1] = q.x[2] = 0; }
}
void cook(const Mean& m, const Head& h, bool near, bool bc, int most, Cooked& o) {
    const bool rich = most & RICH; most &= RICH - 1; o = Cooked(); const int small = bc ? 256 : 128; o.near = near; o.body = h.body; o.ready = h.ready; o.form = h.form; o.beard = h.beard; o.flags = h.hair.flags; for (int k = 0; k < 2; k++) o.pivot[k] = h.pivot[k], o.lid[k] = h.lid[k]; for (int k = 0; k < 6; k++) o.tone[k] = h.tone[k]; o.metal = h.glass.metal; o.tint = {h.glass.tint[0], h.glass.tint[1], h.glass.tint[2]}; memcpy(o.lens, h.glass.lens, sizeof o.lens);
    { std::vector<Skin> s; corners(m, h, s); insideNose(m, s); if (near) o.skin.assign(s.begin(), s.begin() + m.r[0].corners); else o.skin.assign(s.begin() + m.r[1].base, s.end()); } if (near) o.shape.assign(h.own.begin(), h.own.begin() + std::min(h.own.size(), size_t(m.r[0].corners) * 16));      // the two blinks, which come first; the others are those of the mean head
    for (int k : {0, 5}) o.tone[k] = turnedBack(h.tone[k]); { Pic skin = h.colour; turnBack(skin); o.colour = levels(skin, near ? most : small, true, bc); } o.fold = levels(h.fold, near ? (bc ? 512 : 256) : small / 2, false, bc);
    const FreePart* part[3] = {&h.hair, &h.chin, &h.glass}; int side = 0; for (int k = 0; k < 2; k++) side = std::max(side, std::min(part[k]->pic.size, near ? most : small));
    const bool shared = !h.hair.locks.empty() && !h.chin.locks.empty(); for (int k = 0; k < (shared ? 1 : 2); k++) if (part[k]->on() && side) { Pic p = part[k]->pic; if (!p.size) p.size = 16, p.px.assign(1024, 255); while (p.size < side) { Pic q; q.size = p.size * 2; q.px.resize(size_t(q.size) * size_t(q.size) * 4); for (int y = 0; y < q.size; y++) for (int x = 0; x < q.size; x++) memcpy(&q.px[size_t(y * q.size + x) * 4], &p.px[size_t(y / 2 * p.size + x / 2) * 4], 4); p = std::move(q); } Levels l = levels(p, side, true, bc, true); if (!o.layers) o.hair = std::move(l); else for (auto& a : l.l) o.hair.l.push_back(std::move(a)); o.layers++; }
    Laid laid; uint32_t corners_ = 0; if (near) for (const FreePart* q : part) corners_ += uint32_t(q->v[0].size());
    const bool two = h.hair.on() && h.hair.pic.size && !shared; std::vector<Grown> locks[2]; for (int k = 0; k < 2; k++) { locks[k] = part[k]->locks; for (Grown& g : locks[k]) for (V3& c : g.c) c = turnedBack(c); }      Dressed grown[2]; if (near) for (int k = 0; k < 2; k++) if (!locks[k].empty()) dressHair(locks[k], k, 0, (rich ? 56000 : 22000) * (k ? 4 : h.chin.locks.empty() ? 10 : 6) / 10, (h.pivot[0] + h.pivot[1]) * .5f, part[k]->flags, grown[k]), corners_ += uint32_t(grown[k].v.size());
    for (int r = near ? 0 : 1, n = 0; r < (near ? 1 : 3); r++, n++) for (int k = 0; k < 4; k++) {      // hair, beard, frame, lenses
        o.at[n][k] = uint32_t(o.i.size()); const FreePart& f = *part[std::min(k, 2)]; const uint32_t base = uint32_t(o.v.size()); if (k < 2 && !f.locks.empty()) { Dressed far, &g = near ? grown[k] : far; if (!near) dressHair(locks[k], k, r, k ? 3 : h.chin.locks.empty() ? 10 : 7 /* tenths of what the range may have */, (h.pivot[0] + h.pivot[1]) * .5f, f.flags, far); for (Free c : g.v) c.more = k == 1 && two ? 1 : 0, o.v.push_back(c); for (uint32_t e : g.i) o.i.push_back(base + e); const uint32_t hb = corners_ + uint32_t(laid.v.size()); for (Free c : g.hv) c.more = k == 1 && two ? 1 : 0, laid.v.push_back(c); for (uint32_t e : g.tie) laid.tie.push_back(base + e); for (uint32_t e : g.hi) o.i.push_back(hb + e); o.at[n][k + 1] = uint32_t(o.i.size()); continue; } if (k < 3) for (Free c : f.v[r]) { c.more = k == 1 && two ? 1 : 0; o.v.push_back(c); }
        const uint32_t from = k == 3 ? base - uint32_t(f.v[r].size()) : base; for (size_t t = 0; t + 2 < f.i[r].size(); t += 3) if (k < 2 || (f.v[r][f.i[r][t]].what == 3) == (k == 3)) for (size_t e = 0; e < 3; e++) o.i.push_back(from + f.i[r][t + e]);
        o.at[n][k + 1] = uint32_t(o.i.size()); }
    o.v.insert(o.v.end(), laid.v.begin(), laid.v.end()); o.tie = std::move(laid.tie);
}
template <class T> static void lay(std::vector<uint8_t>& b, const std::vector<T>& v) { const uint32_t n = uint32_t(v.size()); const size_t at = b.size(); b.resize(at + 4 + n * sizeof(T) + 3 & ~size_t(3)); memcpy(&b[at], &n, 4); if (n) memcpy(&b[at + 4], v.data(), n * sizeof(T)); }
template <class T> static bool lift(const uint8_t*& p, const uint8_t* end, std::vector<T>& v) { uint32_t n; if (end - p < 4) return false; memcpy(&n, p, 4); const size_t all = (4 + size_t(n) * sizeof(T) + 3) & ~size_t(3); if (size_t(end - p) < all) return false; v.resize(n); if (n) memcpy(v.data(), p + 4, n * sizeof(T)); p += all; return true; }
std::vector<uint8_t> Cooked::bytes() const {
    std::vector<uint8_t> b{'C', 'O', 'O', 'K'}; const std::vector<int> n{near, body, ready, form, beard, flags, layers, colour.size, colour.bc, int(colour.l.size()), fold.size, fold.bc, int(fold.l.size()), hair.size, hair.bc, int(hair.l.size())}; lay(b, n); std::vector<float> f; for (const V3& q : {pivot[0], pivot[1], tone[0], tone[1], tone[2], tone[3], tone[4], tone[5], tint}) f.insert(f.end(), {q.x, q.y, q.z}); f.insert(f.end(), {lid[0], lid[1], metal, lens[0], lens[1], lens[2], lens[3]}); lay(b, f);
    lay(b, std::vector<uint32_t>(&at[0][0], &at[0][0] + 10)); lay(b, skin); lay(b, shape); lay(b, v); lay(b, i); for (const Levels* l : {&colour, &fold, &hair}) for (auto& q : l->l) lay(b, q); lay(b, tie); return b;
}
bool Cooked::from(const uint8_t* p, size_t size) {
    if (size < 8 || memcmp(p, "COOK", 4)) return false; const uint8_t* end = p + size; p += 4; std::vector<int> n; std::vector<float> f; std::vector<uint32_t> a; if (!lift(p, end, n) || n.size() != 16 || !lift(p, end, f) || f.size() != 34 || !lift(p, end, a) || a.size() != 10 || !lift(p, end, skin) || !lift(p, end, shape) || !lift(p, end, v) || !lift(p, end, i)) return false;
    near = n[0]; body = n[1]; ready = n[2]; form = n[3]; beard = n[4]; flags = n[5]; layers = n[6]; int k = 0; for (V3* q : {&pivot[0], &pivot[1], &tone[0], &tone[1], &tone[2], &tone[3], &tone[4], &tone[5], &tint}) *q = {f[size_t(k)], f[size_t(k + 1)], f[size_t(k + 2)]}, k += 3; lid[0] = f[27]; lid[1] = f[28]; metal = f[29]; memcpy(lens, &f[30], 16); memcpy(at, a.data(), 40);
    k = 7; for (Levels* l : {&colour, &fold, &hair}) { l->size = n[size_t(k)]; l->bc = n[size_t(k + 1)]; l->l.resize(size_t(std::min(64, std::max(0, n[size_t(k + 2)])))); k += 3; for (auto& q : l->l) if (!lift(p, end, q)) return false; } return lift(p, end, tie);
}
}
