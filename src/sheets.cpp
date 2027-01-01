// See sheets.h.
#include "sheets.h"
#include "lists.h"
#include "meter.h"
#include "quality.h"
#include "render.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#ifdef __EMSCRIPTEN__
#define GL_GLEXT_PROTOTYPES
#define WEBGL_GLEXT_PROTOTYPES
#include <webgl/webgl1_ext.h>
#endif
namespace sheets {
struct Run { vec3 lo, hi; uint32_t first, n; }; struct Sheet { std::vector<Run> run; size_t all = 0; std::vector<vec3> p; std::vector<uint32_t> i; size_t gotI = 0; }; static Sheet S[MANY];
static const uint32_t LEAST = 64 * 3, MOST = 1024 * 3; static const float WIDE = 24;      // a stretch ends where the next triangle would make it wider than a front of some windows, but few are shorter than 64 triangles: each is a box to ask and may be a call
template <class At> static void make(Which k, const std::vector<uint32_t>& i, size_t corners, At at) {
    Sheet& s = S[k]; s.run.clear(); s.all = 0; Run r{}; r.n = 0;
    for (size_t t = 0; t + 2 < i.size(); t += 3) {
        if (i[t] >= corners || i[t + 1] >= corners || i[t + 2] >= corners) { s.run.clear(); return; }
        const vec3 a = at(i[t]), b = at(i[t + 1]), c = at(i[t + 2]), lo = vmin(a, vmin(b, c)), hi = vmax(a, vmax(b, c)), L = r.n ? vmin(r.lo, lo) : lo, H = r.n ? vmax(r.hi, hi) : hi;
        if (r.n && (r.n >= MOST || (r.n >= LEAST && std::max(H.x - L.x, std::max(H.y - L.y, H.z - L.z)) > WIDE))) { s.run.push_back(r); r = {lo, hi, uint32_t(t), 3}; } else r.lo = L, r.hi = H, r.n += 3; }
    if (r.n) s.run.push_back(r);
    s.all = i.size(); static const char* name[MANY] = {"stains", "clear glass"}; fprintf(stderr, "%s: %zu triangles in %zu stretches\n", name[k], s.all / 3, s.run.size());
}
void cut(Which k, const Mesh& m) { make(k, m.i, m.v.size(), [&](uint32_t c) { return m.v[c].p; }); }
void corners(Which k, size_t from, const Vtx* v, size_t n) { auto& p = S[k].p; if (p.size() < from + n) p.resize(from + n, {1e9f, 1e9f, 1e9f}); for (size_t j = 0; j < n; j++) p[from + j] = v[j].p; }
void triangles(Which k, size_t from, size_t all, const uint32_t* i, size_t n) {
    Sheet& s = S[k]; if (!from) s.i.assign(all, 0), s.gotI = 0; if (from + n > s.i.size()) return; std::copy(i, i + n, s.i.begin() + std::ptrdiff_t(from)); s.gotI += n;
}
static void whenWhole(Which k) {      // the corners may come after the triangles that name them; at the first picture both are there, or the vertex array would not be
    Sheet& s = S[k]; if (s.i.empty() || s.gotI < s.i.size()) return; make(k, s.i, s.p.size(), [&](uint32_t c) { return s.p[c]; }); std::vector<vec3>().swap(s.p); std::vector<uint32_t>().swap(s.i); s.gotI = 0;
}
void draw(Renderer& r, Which k, int n, const vec4 pl[6], vec3 eye, float reach) {
    whenWhole(k); Sheet& s = S[k]; static const bool off[MANY] = {getenv("NOSTAINCUT") != nullptr, getenv("NOGLASSCUT") != nullptr}; if (off[k] || s.run.empty() || s.all != size_t(n)) { glDrawElements(GL_TRIANGLES, n, GL_UNSIGNED_INT, nullptr); gMeter.draws++; gMeter.tris += n / 3; return; }
    static std::vector<GLsizei> many; static std::vector<const void*> at; many.clear(); at.clear(); uint32_t end = 0; long tris = 0;
    for (auto& q : s.run) {
        const float d = boxDist(eye, q.lo, q.hi); if (d > reach) continue; const float m = .05f + d * .002f; const vec3 e{m, m, m}, lo = q.lo - e, hi = q.hi + e;      // the picture is shifted by parts of a pixel from frame to frame
        if (!seen(pl, lo, hi) || (r.occOn && r.occ.hidden(lo, hi))) continue;
        if (!many.empty() && end == q.first) many.back() += GLsizei(q.n); else at.push_back((const void*)(size_t(q.first) * 4)), many.push_back(GLsizei(q.n));
        end = q.first + q.n; tris += q.n / 3; }
    gMeter.draws += long(many.size()); gMeter.tris += tris; if (many.empty()) return;
#ifdef __EMSCRIPTEN__
    if (gCan.multi && many.size() > 1) glMultiDrawElementsWEBGL(GL_TRIANGLES, many.data(), GL_UNSIGNED_INT, at.data(), GLsizei(many.size())); else for (size_t j = 0; j < many.size(); j++) glDrawElements(GL_TRIANGLES, many[j], GL_UNSIGNED_INT, at[j]);
#else
    glMultiDrawElements(GL_TRIANGLES, many.data(), GL_UNSIGNED_INT, at.data(), GLsizei(many.size()));
#endif
}
}
