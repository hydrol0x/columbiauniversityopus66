// Cloth for scarves.py: a rectangle of small masses (small steps, position based) over a body given as distances on a grid, with friction and with itself as an obstacle, led by hands that hold single places for a while.
//   drape BODY JOB OUT     BODY: i32 nx ny nz, f32 origin[3], cell, then the distances (x fastest). JOB: text, see main. OUT: f32 positions
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>
struct V { float x = 0, y = 0, z = 0; };
static V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; } static V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; } static V operator*(V a, float s) { return {a.x * s, a.y * s, a.z * s}; }
static float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; } static float len(V a) { return std::sqrt(dot(a, a)); }
struct Body { int n[3]; float o[3], h; std::vector<float> d;
    float at(V p) const { float q[3] = {(p.x - o[0]) / h, (p.y - o[1]) / h, (p.z - o[2]) / h}; int i[3]; for (int k = 0; k < 3; k++) { if (q[k] < 0 || q[k] >= float(n[k] - 1)) return .03f; i[k] = int(q[k]); q[k] -= float(i[k]); } const float* a = &d[size_t(i[0]) + size_t(n[0]) * (size_t(i[1]) + size_t(n[1]) * size_t(i[2]))]; const size_t Y = size_t(n[0]), Z = Y * size_t(n[1]);
        const auto L = [](float u, float v, float t) { return u + (v - u) * t; }; return L(L(L(a[0], a[1], q[0]), L(a[Y], a[Y + 1], q[0]), q[1]), L(L(a[Z], a[Z + 1], q[0]), L(a[Z + Y], a[Z + Y + 1], q[0]), q[1]), q[2]); }
    V up(V p) const { const float e = h * .7f; V g{at({p.x + e, p.y, p.z}) - at({p.x - e, p.y, p.z}), at({p.x, p.y + e, p.z}) - at({p.x, p.y - e, p.z}), at({p.x, p.y, p.z + e}) - at({p.x, p.y, p.z - e})}; const float l = len(g); return l > 1e-6f ? g * (1 / l) : V{0, 0, 1}; } };
struct Hand { int k; std::vector<std::pair<float, V>> way; float from, to; };
struct Tie { uint32_t a, b; float l, give; };
int main(int argc, char** argv) {
    if (argc < 4) return 2; Body B; { std::ifstream f(argv[1], std::ios::binary); f.read(reinterpret_cast<char*>(B.n), 12); f.read(reinterpret_cast<char*>(B.o), 12); f.read(reinterpret_cast<char*>(&B.h), 4); B.d.resize(size_t(B.n[0]) * size_t(B.n[1]) * size_t(B.n[2])); f.read(reinterpret_cast<char*>(B.d.data()), std::streamsize(B.d.size() * 4)); if (!f) return 3; }
    int nu = 0, nv = 0; float s = .007f, T = 3, bend = 1, slide = .05f, rub = .5f, dry = 0, dt = 1 / 1200.f, thick = .0055f, cling = 0; std::vector<V> x; std::vector<float> along, down; std::vector<Hand> hands; std::vector<std::vector<int>> snaps; std::ifstream f(argv[2]); std::string l;
    while (std::getline(f, l)) { std::istringstream q(l); std::string w; q >> w; if (w == "size") q >> nu >> nv >> s; else if (w == "time") q >> T; else if (w == "bend") q >> bend; else if (w == "cling") q >> cling;      /* towards the body below the neck, metres per second squared */
         else if (w == "rub") q >> slide >> rub >> dry;      /* how well it holds on the body while it is laid, afterwards, and from when */
         else if (w == "from") { std::string p; q >> p; x.resize(size_t(nu) * size_t(nv)); std::ifstream g(p, std::ios::binary); g.read(reinterpret_cast<char*>(x.data()), std::streamsize(x.size() * 12)); if (!g) return 4; }
        else if (w == "rest") { std::string p; q >> p; along.resize(x.size()); down = along; std::ifstream g(p, std::ios::binary); g.read(reinterpret_cast<char*>(along.data()), std::streamsize(along.size() * 4)); g.read(reinterpret_cast<char*>(down.data()), std::streamsize(down.size() * 4)); if (!g) return 6; }      /* how long each thread is from its place to the next along and down, where the cloth is not cut straight */
        else if (w == "hand") { Hand h; int i, j; q >> i >> j >> h.from >> h.to; h.k = i * nv + j; float t; V p; while (q >> t >> p.x >> p.y >> p.z) h.way.push_back({t, p}); hands.push_back(h); } }
    const size_t N = x.size(); std::vector<V> was = x, v(N); std::vector<float> m(N, 1); std::vector<Tie> ties; const auto K = [&](int i, int j) { return uint32_t(i * nv + j); };
    const auto tie = [&](int di, int dj, float give) { const float len_ = s * std::sqrt(float(di * di + dj * dj)); for (int c = 0; c < 2; c++) for (int i = 0; i < nu; i++) for (int j = 0; j < nv; j++) { if ((di ? i / std::abs(di) : j / std::abs(dj)) % 2 != c) continue; const int a = i + di, b = j + dj; if (a < 0 || a >= nu || b < 0 || b >= nv) continue; float L = len_; if (!along.empty()) { float u = 0, w = 0; for (int e = 0; e < std::abs(di); e++) u += along[K(std::min(i, a) + e, j)]; for (int e = 0; e < std::abs(dj); e++) w += down[K(i, std::min(j, b) + e)]; L = std::sqrt(u * u + w * w); } ties.push_back({K(i, j), K(a, b), L, give}); } };
    tie(1, 0, 0); tie(0, 1, 0); tie(1, 1, 2e-6f); tie(1, -1, 2e-6f); tie(2, 0, 4e-5f / bend); tie(0, 2, 4e-5f / bend); tie(4, 0, 3e-4f / bend); tie(0, 4, 3e-4f / bend);      // threads hardly stretch, a square goes askew easily, and it bends more easily still; metres per newton for a mass of one
    std::vector<uint32_t> pa, pb; const int steps = int(T / dt); const float cap = thick * .35f; std::vector<float> at(N, 0);
    for (int n = 0; n < steps; n++) { const float t = float(n) * dt;
        for (auto& h : hands) m[size_t(h.k)] = 1; for (auto& h : hands) if (t >= h.from && t < h.to) m[size_t(h.k)] = 0;
        for (size_t k = 0; k < N; k++) { if (m[k] == 0) { was[k] = x[k]; continue; } v[k].z -= 9.81f * dt; if (cling > 0 && x[k].z < 1.50f && at[k] < .055f) { const float d_ = B.at(x[k]); if (d_ > .004f && d_ < .055f) v[k] = v[k] - B.up(x[k]) * (cling * dt); } v[k] = v[k] * (1 - 4.f * dt); V d = v[k] * dt; const float q = len(d); if (q > cap) d = d * (cap / q); was[k] = x[k]; x[k] = x[k] + d; }
        for (auto& h : hands) if (t >= h.from && t < h.to) { size_t i = 0; while (i + 1 < h.way.size() && h.way[i + 1].first <= t) i++; V to = h.way[i].second; if (i + 1 < h.way.size()) { float a = std::max(0.f, (t - h.way[i].first) / (h.way[i + 1].first - h.way[i].first)); a = a * a * (3 - 2 * a); to = to + (h.way[i + 1].second - to) * a; } V d = to - x[size_t(h.k)]; const float q = len(d); if (q > cap) d = d * (cap / q); x[size_t(h.k)] = x[size_t(h.k)] + d; }
        if (n % 5 == 0) { pa.clear(); pb.clear(); const float r = thick * 1.8f; const int M = 1 << 16; static std::vector<int> head, next; head.assign(size_t(M), -1); next.resize(N); const auto C = [&](float a) { return int(std::floor(a / r)); }; const auto H = [&](int a, int b, int c) { return size_t((uint32_t(a) * 73856093u ^ uint32_t(b) * 19349663u ^ uint32_t(c) * 83492791u) & uint32_t(M - 1)); };
            for (size_t k = 0; k < N; k++) { const int a = C(x[k].x), b = C(x[k].y), c = C(x[k].z); size_t seen[27]; int ns = 0; for (int e = 0; e < 27; e++) { const size_t g = H(a + e % 3 - 1, b + e / 3 % 3 - 1, c + e / 9 - 1); bool had = false; for (int z = 0; z < ns; z++) had |= seen[z] == g; if (had) continue; seen[ns++] = g; for (int j = head[g]; j >= 0; j = next[size_t(j)]) { const int di = std::abs(int(k) / nv - j / nv), dj = std::abs(int(k) % nv - j % nv); if (di <= 1 && dj <= 1) continue; const V d = x[k] - x[size_t(j)]; if (dot(d, d) < r * r) pa.push_back(uint32_t(k)), pb.push_back(uint32_t(j)); } } const size_t g = H(a, b, c); next[k] = head[g]; head[g] = int(k); } }
        for (auto& q : ties) { const float w = m[q.a] + m[q.b]; if (w == 0) continue; const V d = x[q.b] - x[q.a]; const float L = len(d); if (L < 1e-9f) continue; const float e = (L - q.l) / (L * (w + q.give / (dt * dt) * 1e-3f)); x[q.a] = x[q.a] + d * (e * m[q.a]); x[q.b] = x[q.b] - d * (e * m[q.b]); }
        for (size_t k = 0; k < pa.size(); k++) { const uint32_t a = pa[k], b = pb[k]; const float w = m[a] + m[b]; if (w == 0) continue; const V d = x[b] - x[a]; const float L = len(d); if (L >= thick || L < 1e-9f) continue; const V c = d * ((L - thick) / (L * w)); x[a] = x[a] + c * m[a]; x[b] = x[b] - c * m[b]; const V slip = ((x[b] - was[b]) - (x[a] - was[a])) * (.25f / w); x[a] = x[a] + slip * m[a]; x[b] = x[b] - slip * m[b]; }
        for (size_t k = 0; k < N; k++) { if (m[k] == 0) continue; if ((at[k] -= 3 * cap) > .012f) continue; const float d = at[k] = B.at(x[k]); if (d < .0035f) { const V g = B.up(x[k]); const float in = .0035f - d; x[k] = x[k] + g * std::min(in, .004f); V go = x[k] - was[k]; go = go - g * dot(go, g); const float q = len(go), hold = (t < dry ? slide : rub) * in + 1e-6f; x[k] = x[k] - go * (q > hold ? hold / q : 1.f); } }
        for (size_t k = 0; k < N; k++) v[k] = (x[k] - was[k]) * (1 / dt);
    }
    std::ofstream o(argv[3], std::ios::binary); o.write(reinterpret_cast<const char*>(x.data()), std::streamsize(N * 12)); return o ? 0 : 5;
}
