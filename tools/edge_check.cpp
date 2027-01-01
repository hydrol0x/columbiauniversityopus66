// Edges of the ground where people walk: slits, wedges, ledges, splinters. Ten seconds, without the engine. (The ends of runs of kerb: --stone and tools/ends_check.py)
//   STONEDUMP=/dev/shm/ground.bin ./build/morningside --fresh --city 0 --stone /dev/null        (once: the built world near the ground)
//   g++ -O2 -std=c++17 -fopenmp -Isrc -Ithird_party tools/edge_check.cpp -o /tmp/edge_check && /tmp/edge_check /dev/shm/ground.bin > list.txt
// The world is looked at from straight above in cells of 2.5 cm: what a sole would stand on, up to 60 cm over the ground. Then, along both axes:
//   slit     a groove 2.5 to 10 cm broad, more than 2 cm deep, between two tops that lie level: a joint that was never closed, a wedge between two pieces
//   ledge    two pavings, neither of them a kerb or a step, that meet with a difference of 1.2 to 14 cm
//   ridge    something 2.5 to 7 cm broad that stands 1 to 15 cm above the ground on both sides and is longer than 20 cm: a splinter of a stone, a floor that came through
//   hole     nothing at all below, less than 1.5 m across
// Under a ceiling the line ends with "(covered)" and is not counted in the sums at the head.
// One line for each place: kind, x, y, z, length (m), depth or height (cm), made by | beside.   -b x0 y0 x1 y1: only there
#include "world.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
static const float C = .025f; static const int N = 480, PAD = 8;      // tiles of 12 m
struct Cell { float z = -1e9f; uint32_t t = ~0u; };
struct Find { std::string kind; float x, y, z, len, dz; std::string a, b; bool in = false; };
static bool green(int m) { switch (m) { case M_LEAF: case M_IVY: case M_LITTER: case M_LAWN: case M_HEDGE: case M_LEAFBED: case M_MULCH: case M_SOIL: case M_GRAVEL: case M_WATER: case M_FWATER: case M_ROADPAINT: return true; default: return false; } }
static bool paved(int m) { switch (m) { case M_HERRINGBONE: case M_HEX: case M_ASPHALT: case M_SIDEWALK: case M_PAVER: case M_BLUESTONE: case M_DECKBRICK: case M_SETT: case M_TANPAVER: case M_HEXPALE: case M_STACKBRICK: case M_SLAB: case M_ASPHBLOCK: case M_AGGREGATE: case M_PLAZABRICK: case M_CONCRETE: return true; default: return false; } }
int main(int argc, char** argv) {
    float X0 = -130, Y0 = -268, X1 = 128, Y1 = 206; for (int i = 2; i + 4 < argc; i++) if (!strcmp(argv[i], "-b")) { X0 = float(atof(argv[i + 1])); Y0 = float(atof(argv[i + 2])); X1 = float(atof(argv[i + 3])); Y1 = float(atof(argv[i + 4])); }
    FILE* f = fopen(argv[1], "rb"); if (!f) return 1; uint32_t n[2]; if (fread(n, 4, 2, f) != 2) return 1; std::vector<Vtx> V(n[0]); std::vector<uint32_t> I(n[1]), S(n[1] / 3); std::vector<float> G(1400 * 1520);
    if (fread(V.data(), 32, V.size(), f) != V.size() || fread(I.data(), 4, I.size(), f) != I.size() || fread(S.data(), 4, S.size(), f) != S.size() || fread(G.data(), 4, G.size(), f) != G.size()) return 1; fclose(f);
    std::map<uint32_t, std::string> names; { std::ifstream in(std::string(argv[1]) + ".names"); std::string l; while (std::getline(in, l)) { size_t p = l.find(' '); names[uint32_t(atoi(l.c_str()))] = l.substr(p + 1); } }
    auto ground = [&](float x, float y) { const int i = std::min(1399, std::max(0, int((x + 350) * 2 + .5f))), j = std::min(1519, std::max(0, int((y + 425) * 2 + .5f))); return G[size_t(j) * 1400 + size_t(i)]; };
    const float TL = N * C; const int TX = int(std::ceil((X1 - X0) / TL)), TY = int(std::ceil((Y1 - Y0) / TL)); std::vector<std::vector<uint32_t>> bin(size_t(TX * TY));
    for (size_t t = 0; t < S.size(); t++) { const vec3 a = V[I[t * 3]].p, b = V[I[t * 3 + 1]].p, c = V[I[t * 3 + 2]].p; const float x0 = std::min({a.x, b.x, c.x}) - .3f, x1 = std::max({a.x, b.x, c.x}) + .3f, y0 = std::min({a.y, b.y, c.y}) - .3f, y1 = std::max({a.y, b.y, c.y}) + .3f; const float A = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x); if (std::fabs(A) < 1e-9f) continue;
        for (int j = std::max(0, int((y0 - Y0) / TL)); j <= std::min(TY - 1, int((y1 - Y0) / TL)); j++) for (int i = std::max(0, int((x0 - X0) / TL)); i <= std::min(TX - 1, int((x1 - X0) / TL)); i++) if (x1 > X0 && y1 > Y0) bin[size_t(j * TX + i)].push_back(uint32_t(t)); }
    std::vector<std::vector<Find>> out(bin.size()); const int W = N + 2 * PAD;
#pragma omp parallel for schedule(dynamic)
    for (int T = 0; T < TX * TY; T++) { std::vector<Cell> g(size_t(W) * W); std::vector<uint8_t> roof(size_t(W) * W), lid(size_t(W) * W); const float ox = X0 + (T % TX) * TL - PAD * C, oy = Y0 + (T / TX) * TL - PAD * C;
        std::vector<float> gr(size_t(W) * W); for (int y = 0; y < W; y++) for (int x = 0; x < W; x++) gr[size_t(y * W + x)] = ground(ox + (x + .5f) * C, oy + (y + .5f) * C);
        for (uint32_t t : bin[size_t(T)]) { const vec3 a = V[I[t * 3]].p, b = V[I[t * 3 + 1]].p, c = V[I[t * 3 + 2]].p; const float D = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x), e = 2e-4f; const int m = V[I[t * 3]].mat; if (m == M_LEAF || m == M_IVY || m == M_LITTER || m == M_GLASS) continue;
            const int x0 = std::max(0, int((std::min({a.x, b.x, c.x}) - ox) / C - .5f)), x1 = std::min(W - 1, int((std::max({a.x, b.x, c.x}) - ox) / C + .5f)), y0 = std::max(0, int((std::min({a.y, b.y, c.y}) - oy) / C - .5f)), y1 = std::min(W - 1, int((std::max({a.y, b.y, c.y}) - oy) / C + .5f));
            const bool wide = std::fabs(cross(b - a, c - a).z) > .98f * length(cross(b - a, c - a)) && length(b - a) > .6f && length(c - a) > .6f && !green(m); const float lx = e / std::max(1e-3f, std::fabs(D));
            for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) { const float px = ox + (x + .5f) * C, py = oy + (y + .5f) * C; const float u = ((b.x - px) * (c.y - py) - (b.y - py) * (c.x - px)) / D, v = ((c.x - px) * (a.y - py) - (c.y - py) * (a.x - px)) / D, w = 1 - u - v; if (u < -lx || v < -lx || w < -lx) continue;
                const float z = u * a.z + v * b.z + w * c.z; const size_t k = size_t(y * W + x); if (z > gr[k] + .6f) { if (z < gr[k] + 2) roof[k] = 1; else if (wide && z < gr[k] + 5.5f) lid[k] = 1; continue; } if (z > g[k].z) g[k] = {z, t}; } }
        std::vector<uint8_t> mark(size_t(W) * W); std::vector<float> deep(size_t(W) * W); auto mat = [&](size_t k) { return g[k].t == ~0u ? -1 : int(V[I[g[k].t * 3]].mat); };
        for (int ax = 0; ax < 2; ax++) { const int s = ax ? W : 1; for (int y = PAD; y < W - PAD; y++) for (int x = PAD; x < W - PAD; x++) { const size_t k = size_t(y * W + x); if (roof[k]) continue; const float z = g[k].z; if (z < -1e8f) { mark[k] = 4; deep[k] = 1; continue; }
                // slit and ridge: to the next higher (lower) cell on both sides
                for (int up = 0; up < 2; up++) { const float sg = up ? -1.f : 1.f, least = up ? .010f : .020f; const int most = up ? 3 : 4; int l = 0, r = 0; for (int q = 1; q <= most && !l; q++) if (sg * (g[k - size_t(q * s)].z - z) > least) l = q; if (!l) continue; for (int q = 1; q <= most && !r; q++) if (sg * (g[k + size_t(q * s)].z - z) > least) r = q; if (!r || l + r - 1 > most) continue;
                    const size_t a = k - size_t(l * s), b = k + size_t(r * s); if (roof[a] || roof[b] || g[a].z < -1e8f || g[b].z < -1e8f) continue; const float za = g[a].z, zb = g[b].z; if (std::fabs(za - zb) > .035f) continue; if (green(mat(a)) && green(mat(b))) continue; if (green(mat(a)) || green(mat(b))) if (up || std::fabs(za - z) < .05f) continue; if (up && green(mat(k))) continue;
                    const float d = sg * ((up ? std::max(za, zb) : std::min(za, zb)) - z); if (up && d > .15f) continue; if (d > deep[k]) { deep[k] = d; mark[k] = up ? 3 : 1; } }
                // ledge
                const size_t b = k + size_t(s), a2 = k - size_t(2 * s), b2 = k + size_t(3 * s); if (!mark[k] && !roof[b] && g[b].z > -1e8f) { const float d = std::fabs(g[b].z - z); if (d > .012f && d < .14f && paved(mat(k)) && paved(mat(b)) && std::fabs(g[a2].z - z) < .008f && std::fabs(g[b2].z - g[b].z) < .008f) { mark[k] = 2; deep[k] = d; } } } }
        std::vector<int> st; static const char* K[] = {"", "slit", "ledge", "ridge", "hole"};
        for (int y = PAD; y < W - PAD; y++) for (int x = PAD; x < W - PAD; x++) { const size_t k0 = size_t(y * W + x); const int m = mark[k0]; if (!m) continue; int c = 0, x0 = x, x1 = x, y0 = y, y1 = y; float d = 0; size_t best = k0; st = {int(k0)}; mark[k0] = 0; while (!st.empty()) { const int k = st.back(); st.pop_back(); c++; const int px = k % W, py = k / W; x0 = std::min(x0, px); x1 = std::max(x1, px); y0 = std::min(y0, py); y1 = std::max(y1, py); if (deep[size_t(k)] > d) { d = deep[size_t(k)]; best = size_t(k); }
                for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++) { const int qx = px + dx, qy = py + dy; if (qx < PAD || qy < PAD || qx >= W - PAD || qy >= W - PAD) continue; const size_t q = size_t(qy * W + qx); if (mark[q] == m) { mark[q] = 0; st.push_back(int(q)); } } }
            const float len = std::hypot(float(x1 - x0 + 1), float(y1 - y0 + 1)) * C; if (len < (m == 4 ? .05f : m == 1 ? .10f : .20f) || c < 3 || (m == 4 && (len > 1.5f || x0 == PAD || y0 == PAD || x1 == W - PAD - 1 || y1 == W - PAD - 1))) continue;
            auto who = [&](size_t k) { if (g[k].t == ~0u) return std::string("nothing"); return names[S[g[k].t]] + "[" + std::to_string(mat(k)) + "]"; }; std::string b; float hi = -1; for (int dy = -4; dy <= 4; dy++) for (int dx = -4; dx <= 4; dx++) { const size_t q = best + size_t(dy * W + dx); const float e = std::fabs(g[q].z - g[best].z); if (e > hi && e < 1e3f) { hi = e; b = who(q); } }
            const int bx = int(best) % W, by = int(best) / W; out[size_t(T)].push_back({K[m], ox + (bx + .5f) * C, oy + (by + .5f) * C, g[best].z, len, d * 100, who(best), b, lid[best] > 0}); } }
    std::vector<Find> F; for (auto& o : out) F.insert(F.end(), o.begin(), o.end());
    std::map<std::string, std::pair<int, float>> sum; for (auto& q : F) if (!q.in) { auto& s = sum[q.kind + "  " + q.a + " | " + q.b]; s.first++; s.second += q.len; }
    std::vector<std::pair<float, std::string>> top; for (auto& s : sum) { char b[60]; snprintf(b, sizeof b, "# %4d %7.1f m  ", s.second.first, double(s.second.second)); top.push_back({-s.second.second, b + s.first}); } std::sort(top.begin(), top.end()); for (auto& t : top) printf("%s\n", t.second.c_str());
    std::sort(F.begin(), F.end(), [](const Find& a, const Find& b) { return a.kind != b.kind ? a.kind < b.kind : a.len * std::min(a.dz, 6.f) > b.len * std::min(b.dz, 6.f); }); for (auto& q : F) printf("%s %.2f %.2f %.2f %.2f %.1f %s | %s%s\n", q.kind.c_str(), q.x, q.y, q.z, q.len, q.dz, q.a.c_str(), q.b.c_str(), q.in ? " (covered)" : "");
    fprintf(stderr, "%zu places\n", F.size()); return 0;
}
