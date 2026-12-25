#include "lettering.h"
#include "render.h"
#include "print.h"
struct Glyph { int face = 0, code = 0; float adv = 0; std::vector<vec2> v, lv; std::vector<vec3> gv; std::vector<vec2> gd; std::vector<uint16_t> t, e, lt, gt; };
struct Fount { float space = .4f; std::map<int, Glyph> g; std::map<std::pair<int, int>, float> kern; };
static const std::vector<Fount>& founts() {
    static std::vector<Fount> F; static bool done = false; if (done) return F; done = true; Reader r; if (!packRead(assetPath("assets/type/type.bin"), r.d)) { fprintf(stderr, "assets/type/type.bin missing: no lettering\n"); return F; }
    F.resize(r.get<uint32_t>()); auto q = [&] { return r.get<int16_t>() / 8192.f; };
    for (auto& f : F) { const int face = int(&f - F.data());
        f.space = r.get<float>(); uint32_t ng = r.get<uint32_t>(), nk = r.get<uint32_t>(); for (uint32_t k = 0; k < nk; k++) { int a = r.get<uint16_t>(), b = r.get<uint16_t>(); f.kern[{a, b}] = r.get<float>(); }
        for (uint32_t k = 0; k < ng; k++) {
            int c = r.get<uint16_t>(); Glyph& g = f.g[c]; g.face = face; g.code = c; g.adv = r.get<float>(); int n[7]; for (int& x : n) x = r.get<uint16_t>(); auto P = [&](std::vector<vec2>& v, int m) { v.resize(m); for (auto& p : v) { p.x = q(); p.y = q(); } }; auto I = [&](std::vector<uint16_t>& v, int m) { v.resize(m); for (auto& p : v) p = r.get<uint16_t>(); };
            P(g.v, n[0]); I(g.t, n[1] * 3); I(g.e, n[2] * 2); P(g.lv, n[3]); I(g.lt, n[4] * 3); g.gv.resize(n[5]); for (auto& p : g.gv) { p.x = q(); p.y = q(); p.z = q(); } I(g.gt, n[6] * 3); P(g.gd, n[6]);
        }
    }
    return F;
}
static int next(const char*& s) { unsigned char c = (unsigned char)*s++; if (c < 128) return c; int n = c >= 0xE0 ? 2 : 1, v = c & (n == 2 ? 15 : 31); while (n-- && *s) v = v << 6 | (*s++ & 63); return v; }
struct Set { std::vector<std::pair<const Glyph*, float>> g; std::vector<vec2> words; float w = 0, sx = 1; };       // glyph and pen position in metres; extent of each word
static Set compose(const char* s, const Type& t) {
    Set o; auto& F = founts(); if (size_t(t.face) >= F.size()) return o; auto& f = F[t.face]; o.sx = t.sx;
    auto run = [&](float track) { o.g.clear(); o.words.clear(); float x = 0, a = 0; int pv = 0; bool in = false; const char* p = s; while (*p) { int c = next(p); if (c == ' ') { if (in) o.words.push_back({a, x}); in = false; x += f.space + track; pv = 0; continue; } auto it = f.g.find(c); if (it == f.g.end()) continue; if (pv) { auto k = f.kern.find({pv, c}); if (k != f.kern.end()) x += k->second; } if (!in) a = x; in = true; o.g.push_back({&it->second, x}); x += it->second.adv + track; pv = c; } if (in) o.words.push_back({a, x}); return x - track; };
    float w = run(t.track); if (t.fit > 0 && o.g.size() > 1) { float want = t.fit / (t.cap * o.sx), slack = clampf((want - w) / (o.g.size() - 1), -.04f, .30f); w = run(t.track + slack); o.sx *= want / w; }
    float k = t.cap * o.sx; for (auto& g : o.g) g.second *= k; for (auto& q : o.words) q = q * k; o.w = w * k; return o;
}
float typeWidth(const char* s, const Type& t) { return compose(s, t).w; }
static uint32_t put(MeshBuilder& b, vec3 p, vec3 n, vec3 face, Mat m) { vec3 P = b.xf(p), N = b.xn(face); float u, v; if (std::fabs(N.z) > .72f) { u = P.x; v = P.y; } else { vec2 t = normalize(vec2{-N.y, N.x}); u = P.x * t.x + P.y * t.y; v = P.z; } return b.vert(p, n, u, v, m); }
static void glyph(MeshBuilder& b, const Glyph& g, vec3 o, vec3 r, vec3 u, vec3 n, const Type& t) {      // r and u scaled to one cap height
    if (printed(b, t)) { if (!t.lod) letter(b, g.face, g.code, o, r, u, t, gInkGloss); return; }
    b.tint = t.ink; const vec3 up = normalize(u), rt = normalize(r);
    if (t.cut == INCISED && t.lod == 0 && !g.gt.empty()) {
        for (size_t k = 0; k < g.gd.size(); k++) { vec2 d = g.gd[k]; vec3 N = normalize(n - (rt * d.x + up * d.y) * .95f); uint32_t q[3]; for (int j = 0; j < 3; j++) { vec3 p = g.gv[g.gt[k * 3 + j]]; q[j] = put(b, o + r * p.x + u * p.y, N, n, t.m); b.v.back().ex[2] = uint8_t(235 * std::max(.42f, 1 - p.z * 7.5f)); } b.i.insert(b.i.end(), {q[0], q[1], q[2]}); }
        return;
    }
    auto& V = t.lod ? g.lv : g.v; auto& T = t.lod ? g.lt : g.t; vec3 lift = t.cut == RAISED ? n * t.depth : vec3{0, 0, 0}; uint32_t base = uint32_t(b.v.size()); for (auto& p : V) { put(b, o + r * p.x + u * p.y + lift, n, n, t.m); if (t.cut == INCISED) b.v.back().ex[2] = 178; } for (uint16_t i : T) b.i.push_back(base + i);
    if (t.cut == RAISED && !t.lod) for (size_t k = 0; k + 1 < g.e.size(); k += 2) { vec3 A = o + r * g.v[g.e[k]].x + u * g.v[g.e[k]].y, B = o + r * g.v[g.e[k + 1]].x + u * g.v[g.e[k + 1]].y; b.quad(B, A, A + lift, B + lift, t.m); }
}
float type(MeshBuilder& b, const Spot& at, const char* s, const Type& t) {
    Set c = compose(s, t); vec3 r = normalize(at.r), u = normalize(at.u), n = normalize(at.n), o = at.o - r * (t.align < 0 ? 0 : t.align > 0 ? c.w : c.w / 2); Tint keep = b.tint;
    if (t.lod >= 2 && printed(b, t)) for (auto& q : c.words) { Coat k; k.t = t.ink; k.gloss = gInkGloss; k.lit = t.m == M_SIGN; k.far = t.cap * 900; float h = t.cap * .42f, w = q.y - q.x; Spot s; s.o = o + r * ((q.x + q.y) / 2) + u * (t.cap * .5f) + n * .001f; s.r = r; s.u = u; s.n = n; coat(b, s, w, h, k); }
    else if (t.lod >= 2) { Tint k = t.ink; if (t.cut == INCISED) k = {uint8_t(k.r * .86f), uint8_t(k.g * .86f), uint8_t(k.b * .86f)}; b.tint = k; vec3 l = n * (t.cut == RAISED ? t.depth : .002f); for (auto& q : c.words) { float h = t.cap * .42f, z = t.cap * .29f; b.quad(o + r * q.x + u * z + l, o + r * q.y + u * z + l, o + r * q.y + u * (z + h) + l, o + r * q.x + u * (z + h) + l, t.m); } }
    else for (auto& g : c.g) glyph(b, *g.first, o + r * g.second, r * (t.cap * c.sx), u * t.cap, n, t);
    b.tint = keep; return c.w;
}
void typeRing(MeshBuilder& b, const Spot& at, const char* s, const Type& t, float R, float mid, bool outward) {
    Set c = compose(s, t); vec3 r = normalize(at.r), u = normalize(at.u), n = normalize(at.n); Tint keep = b.tint; float d = outward ? -1.f : 1.f;
    for (auto& g : c.g) { float half = g.first->adv * t.cap * c.sx / 2, a = mid + d * (g.second + half - c.w / 2) / R; vec3 e = r * std::cos(a) + u * std::sin(a), k = (r * -std::sin(a) + u * std::cos(a)) * d, up = e * (outward ? 1.f : -1.f); glyph(b, *g.first, at.o + e * R - k * half, k * (t.cap * c.sx), up * t.cap, n, t); }
    b.tint = keep;
}
int signProto(World& w, const std::string& name, std::initializer_list<float> dist, const std::function<void(MeshBuilder&, int)>& draw, bool collide, bool shadow) {
    int id = w.proto(name); Proto fresh; Proto& p = id >= 0 ? w.protos[size_t(id)] : fresh; p.name = name; p.nlod = int(dist.size()); p.collide = collide; p.shadow = shadow; int k = 0; for (float d : dist) p.dist[k++] = d; float R = .1f;
    for (int l = 0; l < 3; l++) { MeshBuilder b; std::vector<Ink> none; if (l == 0) p.ink.clear(); b.ink = l ? &none : &p.ink; if (l < p.nlod) draw(b, l); for (auto& v : b.v) R = std::max(R, length(v.p)); p.lod[l].v = std::move(b.v); p.lod[l].i = std::move(b.i); } p.radius = R; return id >= 0 ? id : w.addProto(std::move(fresh));
}
void plate(MeshBuilder& b, float x0, float x1, float z0, float z1, float y0, float y1, Mat m, Tint t, float r) {
    Tint keep = b.tint; b.tint = t; std::vector<vec3> P; if (r <= 0) P = {{x0, y0, z0}, {x1, y0, z0}, {x1, y0, z1}, {x0, y0, z1}}; else for (int q = 0; q < 4; q++) for (int k = 0; k <= 3; k++) { float a = PI + (q + k / 3.f) * PI / 2; P.push_back({(q == 0 || q == 3 ? x0 + r : x1 - r) + r * std::cos(a), y0, (q < 2 ? z0 + r : z1 - r) + r * std::sin(a)}); }
    size_t n = P.size(); auto fan = [&](float y, bool back) { for (size_t k = 1; k + 1 < n; k++) { vec3 a = P[0], c = P[k], d = P[k + 1]; a.y = c.y = d.y = y; back ? b.tri(a, d, c, m) : b.tri(a, c, d, m); } }; fan(y0, false); if (y1 > y0) { fan(y1, true); for (size_t k = 0; k < n; k++) { vec3 a = P[k], c = P[(k + 1) % n], a1 = a, c1 = c; a1.y = c1.y = y1; b.quad(a1, c1, c, a, m); } } b.tint = keep;
}
