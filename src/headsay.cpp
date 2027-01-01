// HEADTEST=1 morningside FILE.head: what the engine's reader (headmath.cpp) finds in the file of a player's own head, as a table. web/ownhead/test/say.mjs prints the same table from the page's reader: the two texts have to be equal
// (tests/ownhead/say.sh). Places are given in the steps of the file, colours as sRGB, slopes in the 1/127 of the octahedron, so that no arithmetic of either side shows.
#include "headmath.h"
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iterator>
using namespace head;
static int code(float l) { return int(std::lround((l < .0031308f ? l * 12.92f : 1.055f * std::pow(l, 1 / 2.4f) - .055f) * 255)); }
static int step(float m, double mid = 0) { return int(std::lround((double(m) - mid) / 5e-5)); }
struct Sum { long long all = 0, order = 0, k = 0; void add(long long v) { all += v; order += v * (k++ % 97 + 1); } };      // the second one changes when two change places
static void say(const char* what, const Sum& s) { printf("  %s %lld %lld\n", what, s.all, s.order); }
static void oct(uint32_t n, int o[2]) { double v[3], l = 0; for (int k = 0; k < 3; k++) { const int q = int(n >> (k * 10) & 1023); v[k] = q > 511 ? q - 1024 : q; l += std::fabs(v[k]); } double x = v[0] / l, y = v[1] / l; if (v[2] < 0) { const double q = x; x = (1 - std::fabs(y)) * (q < 0 ? -1 : 1); y = (1 - std::fabs(q)) * (y < 0 ? -1 : 1); } o[0] = int(std::lround(x * 127)); o[1] = int(std::lround(y * 127)); }
static void corner(const char* which, const Free& f) { int n[2], t[2]; oct(f.n, n); oct(f.t, t); printf("  %s: %d %d %d | %d %d | %d %d | %d %d | %d %d | %d %d %d\n", which, step(f.p[0]), step(f.p[1]), step(f.p[2], 1.6), n[0], n[1], t[0], t[1], f.uv[0], f.uv[1], f.what, f.open, f.tint[0], f.tint[1], f.tint[2]); }
static std::vector<uint8_t> load(const char* p) { std::ifstream f(p, std::ios::binary); return {std::istreambuf_iterator<char>(f), {}}; }
int headSay(const char* file, const char* mean) {
    Mean m; const auto a = load(mean), b = load(file); if (!m.read(a.data(), a.size())) { fprintf(stderr, "%s: not the mean head\n", mean); return 2; } Head h; if (const Err e = read(m, b.data(), b.size(), h)) { fprintf(stderr, "%s: refused, %d\n", file, int(e)); return 1; }
    printf("body %d\nready %d form %d beard %d glasses %d height %.2f width %.2f\n", h.body, h.ready, h.form, h.beard, h.glasses, double(h.tall), double(h.wide)); static const char* const TONE[6] = {"skin", "hair", "brow", "rim", "iris", "limbs"}; for (int k = 0; k < 6; k++) printf("%s %d %d %d\n", TONE[k], code(h.tone[k].x), code(h.tone[k].y), code(h.tone[k].z));
    for (const V3& p : h.pivot) printf("eye %.5f %.5f %.5f\n", double(p.x), double(p.y), double(p.z)); const uint32_t c = m.r[0].corners; for (uint32_t k : {0u, 490u, 503u, 5339u, c - 1}) printf("corner %u: %.4f %.4f %.4f\n", k, double(h.at[k].x), double(h.at[k].y), double(h.at[k].z));
    { Sum s[3]; for (uint32_t k = 0; k < c; k++) s[0].add(step(h.at[k].x, m.v[k].p[0])), s[1].add(step(h.at[k].y, m.v[k].p[1])), s[2].add(step(h.at[k].z, m.v[k].p[2])); say("moves x", s[0]); say("moves y", s[1]); say("moves z", s[2]); } if (h.open.empty()) printf("openness of the mean head\n"); else { Sum s[2]; for (uint32_t k = 0; k < c * 2; k++) s[k & 1].add(h.open[k]); say("open", s[0]); say("thick", s[1]); }
    printf("eyes open %.3f %.3f\n", double(h.lid[0]), double(h.lid[1])); for (uint32_t e = 2; e < m.r[0].shapes; e++) { Sum s; for (size_t k = 0; k < size_t(c); k++) for (size_t x = 0; x < 3; x++) { const size_t q = (e * c + k) * 8 + x; s.add(h.own[q] - m.r[0].shape[q]); } printf("shape %u, added:", e); say("", s); }      // the two blinks are worked on further by the engine: web/ownhead/test/file.mjs looks at them
    printf("colour %d, folds %d\n", h.colour.size, h.fold.size);
    for (const auto& w : {std::pair<const char*, const FreePart*>{"HAIR", &h.hair}, {"BEAR", &h.chin}, {"GLAS", &h.glass}}) { const FreePart& f = *w.second; if (!f.on()) { printf("%s none\n", w.first); continue; }
        if (!f.locks.empty()) { size_t T = 0; Sum p[3], t[5], c[3]; const auto was = [](float l) { return int(std::lround(255 * (l <= .0031308f ? l * 12.92f : 1.055f * std::pow(l, 1 / 2.4f) - .055f))); }; for (const Grown& g : f.locks) { T += g.p.size(); t[0].add(g.type); t[1].add(int(g.p.size())); t[2].add(int(std::lround(g.wide / .2e-3f))); t[3].add(int(std::lround(g.amp / .1e-3f))); t[4].add(int(std::lround(g.wave / .5e-3f))); for (size_t k = 0; k < g.p.size(); k++) { p[0].add(step(g.p[k].x)); p[1].add(step(g.p[k].y)); p[2].add(step(g.p[k].z, 1.6)); c[0].add(was(g.c[k].x)); c[1].add(was(g.c[k].y)); c[2].add(was(g.c[k].z)); } }
            printf("%s flags %d kind %d strands %zu points %zu\n", w.first, f.flags, f.kind, f.locks.size(), T); const char *n[3] = {"x", "y", "z"}, *m[5] = {"type", "many", "wide", "bend", "wave"}, *q[3] = {"red", "green", "blue"}; for (int k = 0; k < 3; k++) say(n[k], p[k]); for (int k = 0; k < 5; k++) say(m[k], t[k]); for (int k = 0; k < 3; k++) say(q[k], c[k]); continue; }
        printf("%s flags %d kind %d metal %d frame %d %d %d lens %d %d %d %d picture %d\n", w.first, f.flags & (w.second == &h.glass ? ~STIFF : 255) /* the engine sets it itself */, f.kind, int(std::lround(f.metal * 255)), code(f.tint[0]), code(f.tint[1]), code(f.tint[2]), code(f.lens[0]), code(f.lens[1]), code(f.lens[2]), int(std::lround(f.lens[3] * 255)), f.pic.size);
        for (int r = 0; r < 3; r++) { const auto& v = f.v[r]; printf(" range %d: %zu corners, %zu triangles\n", r, v.size(), f.i[r].size() / 3); if (v.empty()) continue; corner("first", v.front()); corner("last", v.back()); Sum p[3], n, t, u, q, what, open, tint, tri; double loose = 0;
            for (const Free& o : v) { p[0].add(step(o.p[0])); p[1].add(step(o.p[1])); p[2].add(step(o.p[2], 1.6)); int x[2]; oct(o.n, x); n.add(x[0]); n.add(x[1]); oct(o.t, x); t.add(x[0]); t.add(x[1]); u.add(o.uv[0]); q.add(o.uv[1]); what.add(o.what); open.add(o.open); for (int k = 0; k < 3; k++) tint.add(o.tint[k]); loose += o.loose; } for (uint16_t k : f.i[r]) tri.add(k);
            say("x", p[0]); say("y", p[1]); say("z", p[2]); say("slope", n); say("strand", t); say("u", u); say("v", q); say("what", what); say("open", open); say("tint", tint); say("triangles", tri); printf("  swings %.1f\n", loose / double(v.size())); } }      // how far each may swing goes by its distance from the corner of the skull that it grows from
    return 0;
}
#ifdef HEADSAY      // by itself, without the engine
int main(int n, char** a) { return n < 3 ? (fprintf(stderr, "say FILE.head face.bin\n"), 2) : headSay(a[1], a[2]); }
#endif
