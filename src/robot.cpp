// The tester that walks everywhere. Floods the whole map with the player's own movement rules (0.6 m grid, several levels per
// spot so that Revson Plaza and the avenue below it are both covered), then looks for ground you can enter but never leave,
// and for paved ground nobody can reach. Prints one line per place, worst first.
#include "robot.h"
#include <cstring>
#include <thread>
#include <unordered_map>
namespace {
const float C = .6f, X0 = -560, Y0 = -640; const int W = int(1000 / .6f), H = int(1290 / .6f);
struct Node { float z; int cell; int to[4]; float x, y; };         // x, y: where the walker really stands in the cell, so that nobody hops through a thin wall
}
int robotFlood(World& w, const RobotMove& mv, const std::vector<vec2>& starts, const std::string& csv) {
    std::vector<Node> N; std::vector<std::vector<int>> at(size_t(W) * H); auto cellOf = [&](vec2 p) { int i = int((p.x - X0) / C), j = int((p.y - Y0) / C); return i < 0 || j < 0 || i >= W || j >= H ? -1 : j * W + i; };
    auto centre = [&](int c) { return vec2{X0 + (c % W + .5f) * C, Y0 + (c / W + .5f) * C}; };
    auto node = [&](int c, float z, vec2 p) { for (int k : at[c]) if (std::fabs(N[k].z - z) < .35f) return k; N.push_back({z, c, {-1, -1, -1, -1}, p.x, p.y}); at[c].push_back(int(N.size()) - 1); return int(N.size()) - 1; };
    std::vector<int> front; for (vec2 s : starts) { int c = cellOf(s); if (c < 0) continue; vec2 q = centre(c); float z = mv.floor({q.x, q.y, w.groundZ(q.x, q.y)}, .55f, 60); size_t n0 = N.size(); int k = node(c, z, q); if (N.size() > n0) front.push_back(k); }
    const int DX[4] = {1, 0, -1, 0}, DY[4] = {0, 1, 0, -1}; const int T = 4; double t0 = nowSeconds(); const int seeds = int(front.size());
    while (!front.empty()) {                                     // breadth first, one ring at a time, rings shared between threads
        std::vector<vec3> res(front.size() * 4); std::vector<std::thread> th; for (int t = 0; t < T; t++) th.emplace_back([&, t] { for (size_t i = t; i < front.size(); i += T) for (int d = 0; d < 4; d++) {
            const Node& n = N[front[i]]; vec2 a{n.x, n.y}; int ci = n.cell % W + DX[d], cj = n.cell / W + DY[d]; vec3 r{0, 0, -1e9f}; if (ci >= 0 && cj >= 0 && ci < W && cj < H) { vec2 b = centre(cj * W + ci); vec3 p{a.x, a.y, n.z}; bool ok = true;
                for (int s = 0; s < 8 && ok; s++) { vec2 e{b.x - p.x, b.y - p.y}; float L = length(e); if (L < .06f) break; vec3 q = mv.slide(p, vec3{e.x / L, e.y / L, 0} * std::min(.12f, L)); float g = mv.floor(q, .55f, 60); if (g > p.z + .42f || g < -1e8f) { ok = false; break; } q.z = g; p = q; }
                if (ok && cellOf({p.x, p.y}) == cj * W + ci) r = p; } res[i * 4 + d] = r; } });
        for (auto& x : th) x.join(); std::vector<int> next; for (size_t i = 0; i < front.size(); i++) for (int d = 0; d < 4; d++) { vec3 r = res[i * 4 + d]; if (r.z < -1e8f) continue; int c = N[front[i]].cell, ci = c % W + DX[d], cj = c / W + DY[d]; size_t n0 = N.size(); int k = node(cj * W + ci, r.z, {r.x, r.y}); if (N.size() > n0) next.push_back(k); N[front[i]].to[d] = k; } front.swap(next);
    }
    // backwards from the start: what can return
    std::vector<std::vector<int>> from(N.size()); for (size_t k = 0; k < N.size(); k++) for (int t : N[k].to) if (t >= 0) from[t].push_back(int(k));
    std::vector<char> home(N.size(), 0); std::vector<int> q{0}; home[0] = 1; for (size_t i = 0; i < q.size(); i++) for (int k : from[q[i]]) if (!home[k]) { home[k] = 1; q.push_back(k); } (void)seeds;
    struct Spot { float area, x, y, z, drop; const char* what; }; std::vector<Spot> S; std::vector<char> seen(N.size(), 0);
    for (size_t k = 0; k < N.size(); k++) if (!home[k] && !seen[k]) { std::vector<int> g{int(k)}; seen[k] = 1; double sx = 0, sy = 0, sz = 0; for (size_t i = 0; i < g.size(); i++) { vec2 c = centre(N[g[i]].cell); sx += c.x; sy += c.y; sz += N[g[i]].z; auto add = [&](int t) { if (t >= 0 && !home[t] && !seen[t]) { seen[t] = 1; g.push_back(t); } }; for (int t : N[g[i]].to) add(t); for (int t : from[g[i]]) add(t); }
            float n = float(g.size()), dr = 0; vec2 e{float(sx / n), float(sy / n)}; float z = float(sz / n); for (int i : g) for (int f : from[i]) if (home[f]) { dr = std::max(dr, N[f].z - N[i].z); } int best = g[0]; float bd = 1e9f; for (int i : g) { vec2 c = centre(N[i].cell); float d = length(c - e); if (d < bd) { bd = d; best = i; } } vec2 c = centre(N[best].cell); if (n > 2) S.push_back({n * C * C, c.x, c.y, z, dr, "trap"}); }
    size_t traps = S.size(); // paved ground that is never reached
    { std::vector<char> pav(size_t(W) * H, 0); for (auto& kv : w.ground) { const std::string& n = kv.first; if (n != "brick" && n != "hex" && n != "granite" && n != "limestone" && n != "sidewalk" && n != "concrete" && n != "bluestone" && n != "parkpath" && n != "lawn" && n != "pupinpav" && n != "gravel") continue; for (auto& t : kv.second) { vec2 lo{std::min({t.a.x, t.b.x, t.c.x}), std::min({t.a.y, t.b.y, t.c.y})}, hi{std::max({t.a.x, t.b.x, t.c.x}), std::max({t.a.y, t.b.y, t.c.y})}; for (int j = std::max(0, int((lo.y - Y0) / C)); j <= std::min(H - 1, int((hi.y - Y0) / C)); j++) for (int i = std::max(0, int((lo.x - X0) / C)); i <= std::min(W - 1, int((hi.x - X0) / C)); i++) { vec2 p = centre(j * W + i); auto cr = [](vec3 a, vec3 b, vec2 p) { return (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x); }; float a = cr(t.a, t.b, p), b = cr(t.b, t.c, p), c = cr(t.c, t.a, p); if ((a >= 0 && b >= 0 && c >= 0) || (a <= 0 && b <= 0 && c <= 0)) pav[size_t(j) * W + i] = 1; } } }
      for (size_t c = 0; c < pav.size(); c++) if (pav[c] && (!at[c].empty() || roofAt(centre(int(c)), -1) > -1e8f)) pav[c] = 0;
      for (size_t c0 = 0; c0 < pav.size(); c0++) if (pav[c0]) { std::vector<int> g{int(c0)}; pav[c0] = 0; double sx = 0, sy = 0; for (size_t i = 0; i < g.size(); i++) { vec2 c = centre(g[i]); sx += c.x; sy += c.y; for (int d = 0; d < 4; d++) { int ci = g[i] % W + DX[d], cj = g[i] / W + DY[d]; if (ci < 0 || cj < 0 || ci >= W || cj >= H) continue; int c2 = cj * W + ci; if (pav[c2]) { pav[c2] = 0; g.push_back(c2); } } } if (g.size() < 24) continue; vec2 e{float(sx / g.size()), float(sy / g.size())}; int best = g[0]; float bd = 1e9f; for (int i : g) { float d = length(centre(i) - e); if (d < bd) { bd = d; best = i; } } vec2 c = centre(best); S.push_back({g.size() * C * C, c.x, c.y, w.groundZ(c.x, c.y), 0, "unreached"}); } }
    { std::vector<char> in(N.size(), 0); for (size_t k = 0; k < N.size(); k++) { vec2 p{N[k].x, N[k].y}; in[k] = roofAt(p, -1) > N[k].z + 3 && !overDeck(p.x, p.y); }      // under a surveyed roof: porches are fine, rooms mean a wall without collision
      for (size_t k0 = 0; k0 < N.size(); k0++) if (in[k0]) { std::vector<int> g{int(k0)}; in[k0] = 0; for (size_t i = 0; i < g.size(); i++) for (int t : N[g[i]].to) if (t >= 0 && in[t]) { in[t] = 0; g.push_back(t); } if (g.size() < 60) continue; double sx = 0, sy = 0; for (int i : g) { sx += N[i].x; sy += N[i].y; } vec2 e{float(sx / g.size()), float(sy / g.size())}; int b = g[0]; for (int i : g) if (length(vec2{N[i].x - e.x, N[i].y - e.y}) < length(vec2{N[b].x - e.x, N[b].y - e.y})) b = i; S.push_back({g.size() * C * C, N[b].x, N[b].y, N[b].z, 0, "indoors"}); } }
    std::sort(S.begin(), S.end(), [](const Spot& a, const Spot& b) { int c = strcmp(a.what, b.what); return c ? c < 0 : a.area > b.area; });
    printf("robot: %zu places reached (%.0f square metres) in %.0fs; %zu traps, %zu other places to look at\n", N.size(), N.size() * C * C, nowSeconds() - t0, traps, S.size() - traps); int k = 0; for (auto& s : S) { if (k++ < 150) printf("%-10s %7.1f m2 at (%.1f, %.1f, %.1f)%s\n", s.what, s.area, s.x, s.y, s.z, s.drop > .1f ? (", drops in by " + std::to_string(s.drop).substr(0, 4) + " m").c_str() : ""); }
    if (!csv.empty()) if (FILE* f = fopen(csv.c_str(), "w")) { for (size_t i = 0; i < N.size(); i++) { vec2 c = centre(N[i].cell); fprintf(f, "%.1f,%.1f,%.2f,%d\n", c.x, c.y, N[i].z, int(home[i])); } fclose(f); }
    return int(traps);
}
