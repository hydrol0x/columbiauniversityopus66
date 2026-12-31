// The houses are hollow: walls, panes, roofs, and nothing within. Through a gap beside a pane one saw the back of the far wall, and where that wall was left out as
// hidden (occlude.cpp) one saw the sky. So a dark core stands in every house, just where the hiding takes the house for solid: a metre inside its walls and a little under
// its roof. What is left out for a house then stands behind something that is there. CORERED=1 paints the cores in a glaring colour: where that shows, a place one can look into counts as solid.
#include "cores.h"
#include "inside.h"
#include "lists.h"
#include "meter.h"
namespace {
struct CV { float x, y, z, n; };
struct Piece { uint32_t first = 0, count = 0; vec3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f}; };
struct Set { std::vector<Piece> pc; } set[2];      // for an eye under a roof, for one outside
GLuint vao = 0;
const int BLOCK = 160; const float FAR = 250;      // farther off a crack is less than a pixel
}
void Cores::load(const Occluder& o) {
    if (o.h.empty()) return; const int W = Occluder::GW, H = Occluder::GH; const float X = Occluder::OX, Y = Occluder::OY; std::vector<CV> v; std::vector<uint32_t> ix; std::vector<uint8_t> rooms(size_t(W) * H, 0); for (auto& p : inside::plans()) for (int j = std::max(0, int(p.all.lo.y - Y) - 1); j <= std::min(H - 1, int(p.all.hi.y - Y) + 1); j++) for (int i = std::max(0, int(p.all.lo.x - X) - 1); i <= std::min(W - 1, int(p.all.hi.x - X) + 1); i++) rooms[size_t(j) * W + i] = 1;      /* where one can walk in there are true rooms */
    for (auto& p : inside::plans()) for (auto& G : p.gate) if (G.kind != 'o' && G.a == inside::OUT) for (float y = 0; y > -3; y -= .5f) for (float x = -G.w / 2 - .5f; x < G.w / 2 + 1; x += .5f) { const vec3 q = G.to(x, y, 0); const int i = int(q.x - X), j = int(q.y - Y); if (i >= 0 && j >= 0 && i < W && j < H) rooms[size_t(j) * W + i] = 1; }      /* nor before their doors and windows: under the portico of Kent Hall a strip counted as solid, and whoever looked out saw a dark wall in place of the campus */ const double t0 = nowSeconds();
    for (int s = 0; s < 2; s++) { const std::vector<float>& f = s ? o.out : o.h; if (f.empty()) continue; auto at = [&](int i, int j) { return rooms[size_t(j) * W + i] ? -1e9f : f[size_t(j) * W + i]; }; auto floorAt = [&](int i, int j) { return o.land[size_t(j / 3) * size_t(W / 3) + size_t(i / 3)] - 4; };
        for (int bj = 1; bj < H - 1; bj += BLOCK) for (int bi = 1; bi < W - 1; bi += BLOCK) { Piece P; P.first = uint32_t(ix.size()); const int ei = std::min(W - 1, bi + BLOCK), ej = std::min(H - 1, bj + BLOCK);
            for (int side = 0; side < 4; side++) { const int dx = side == 0 ? 1 : side == 1 ? -1 : 0, dy = side == 2 ? 1 : side == 3 ? -1 : 0; const bool alongY = side < 2; const int a0 = alongY ? bi : bj, a1 = alongY ? ei : ej, b0 = alongY ? bj : bi, b1 = alongY ? ej : ei;
                for (int a = a0; a < a1; a++) { int from = -1; float top = 0, foot = 0; auto end = [&](int b) { if (from < 0) return; const float c = float(a + (dx + dy > 0)); vec3 p[4]; for (int k = 0; k < 4; k++) { const float t = float(k == 0 || k == 3 ? from : b), z = k < 2 ? foot : top; p[k] = alongY ? vec3{X + c, Y + t, z} : vec3{X + t, Y + c, z}; P.lo = vmin(P.lo, p[k]); P.hi = vmax(P.hi, p[k]); }
                        const uint32_t n = uint32_t(v.size()); for (auto& q : p) v.push_back({q.x, q.y, q.z, float(side)}); for (uint32_t k : {0u, 1u, 2u, 0u, 2u, 3u}) ix.push_back(n + k); from = -1; };
                    for (int b = b0; b < b1; b++) { const int i = alongY ? a : b, j = alongY ? b : a; const float z = at(i, j); if (z < -1e8f) { end(b); continue; } const float q = at(i + dx, j + dy), lo = std::max(q, floorAt(i, j)); if (lo >= z) { end(b); continue; }
                        if (from >= 0 && (std::fabs(z - top) > .02f || (lo != foot && (q > -1e8f || foot > lo)))) end(b); if (from < 0) from = b, top = z, foot = lo; }
                    end(b1); } }
            P.count = uint32_t(ix.size()) - P.first; if (P.count) set[s].pc.push_back(P); } }
    if (ix.empty()) return; GLuint b[2]; glGenVertexArrays(1, &vao); glBindVertexArray(vao); glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(v.size() * sizeof(CV)), v.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(ix.size() * 4), ix.data(), GL_STATIC_DRAW); glEnableVertexAttribArray(0); glVertexAttribPointer(0, 4, GL_FLOAT, 0, sizeof(CV), nullptr); glBindVertexArray(0);
    fprintf(stderr, "cores: %zu tris in %zu + %zu pieces, %.1f MB, %.2fs\n", ix.size() / 3, set[0].pc.size(), set[1].pc.size(), double(v.size() * sizeof(CV) + ix.size() * 4) * 1e-6, nowSeconds() - t0);
}
void Cores::draw(Renderer& r, const vec4 pl[6]) {
    if (!vao || !r.occOn || !r.occ.stands) return; static const bool off = getenv("NOCORES"), red = getenv("CORERED"); if (off) return;
    static Renderer::Runs runs, both; static int at = -1; static uint32_t n = 0; const bool same = r.twice(at); if (same) runs = both; else runs.clear(), n = 0; if (!same) for (auto& p : set[r.occ.outside].pc) if (boxDist(r.occ.eye, p.lo, p.hi) < FAR && seen(pl, p.lo, p.hi) && !r.occ.hidden(p.lo, p.hi)) runs.add(Renderer::Range{p.first, p.count, p.lo, p.hi}), n += p.count; static const bool say = getenv("SKYSTATS"); if (say) fprintf(stderr, "cores: %u tris in %zu pieces\n", n / 3, runs.n.size()); if (r.pair.on && !same) both = runs; if (!n) return;
    static Renderer::Prog prog[2]; Renderer::Prog& p = prog[r.idPass]; if (!p.id) p = r.build("core.vert", "core.frag", r.idPass ? "#define MATID\n" : red ? "#define RED\n" : ""); glUseProgram(p.id); glBindVertexArray(vao); glDisable(GL_CULL_FACE); r.drawRuns(runs); glEnable(GL_CULL_FACE); r.stats[0] += int(n / 3);
}
