// How the brick walks are laid: which way the herringbone runs in each walk, and where its edges are. The zigzag rows go along the walk and are cut against a border: a course
// set across between two along the kerb (4K film 300, 328, 344, 1252, 1726, 1874); one along it on College Walk (photograph vrg 21926), two on Low Plaza (vrg 15841), none against the steps (190).
// North of Schermerhorn and Mathematics and in the court by John Jay the bricks lie flat, 102 x 203 mm, in herringbone (464, 480, 712, 744, 798) or running bond (550, 570, 692, 1442, 1508, 1580).
// The shader needs the two nearest edges exactly, so each half-metre cell holds two straight lines rather than a distance.
#include "world.h"
#include <unordered_map>
namespace {
struct Seg { vec2 a, b; float th; int cls; int ph = 0; };      // ph: where the bricks of the border stand on an edge that is one of the facets of a curve (0: straight, they count from the origin)
// places laid otherwise: x0, y0, x1, y1, pattern (1 herringbone with rows along x, 2 along y, 3 running bond along x, 4 along y; of bricks laid flat: 5 herringbone, rows along y, 6 running bond along x, 7 along y, 8 running bond across the walk: 550, 558)
const float PLACES[][5] = {{-64, -147, -50.5f, -139.5f, 2}, {-120, 52, 112, 128, 5}, {-120, 128, 112, 214, 8}, {70, -236, 100, -154, 6}, {-39, 52, 38, 66.6f, 1}, {57.01f, -9.5f, 63.5f, 8.5f, 2}};       // by the south-west beds (1882); the north of the campus; the court by John Jay; the walk before Uris Hall (kid 1264, 1274); before the chapel's steps (1130)
int border(vec2 p) { return p.y > 59 && p.y < 66 && std::fabs(p.x) < 27 ? 3 : p.y > 52 || (p.x > 70 && p.x < 100 && p.y > -236 && p.y < -154) ? 1 : p.y > -93.5f && p.y < -88 && std::fabs(p.x) < 46 ? 0 : p.y > -122 && p.y < -88 ? 1 : 3; }      // courses along the kerb; 3: one along, one across, one along
// The walk before Low, from the film of early autumn (616 to 640, 1716 to 1784), measured from the kerbs and the middle of the steps: panels of herringbone between bands of one brick along, one across, one along.
// x of the middle, half the width, from y to y; 0 a band on either side, 1 a closed frame of the same band, 2 a closed frame of three courses along, 3 bands along x at y and y; last the way the herringbone runs there (1 rows along x, 2 along y)
const float PANELS[][6] = {{-.5f, 3.13f, -49.3f, -43, 0, 1}, {-.5f, 2.17f, -47.96f, -44.34f, 1, 1}, {-14.45f, 1.84f, -49.3f, -43, 0, 1}, {-14.45f, .985f, -48, -44.3f, 2, 1}, {13.45f, 1.84f, -49.3f, -43, 0, 1}, {13.45f, .985f, -48, -44.3f, 2, 1}, {-25.2f, 2.31f, -49.3f, -43, 0, 1}, {-25.2f, 1.26f, -49.3f, -43, 0, 1}, {25, 2.31f, -49.3f, -43, 0, 1}, {25, 1.26f, -49.3f, -43, 0, 1},
    {0, 15.26f, 59.9f, 65.3f, 0, 1}, {0, 14.37f, 59.9f, 65.3f, 0, 1},      // before Uris: a pair at either end of the lawn (1224, 1266, 1268)
    {50.2f, 5.23f, -2.5f, 1.8f, 1, 1}, {50.2f, 6.25f, -3.5f, 2.8f, 0, 1}, {60.17f, 2.17f, -5.85f, 5.25f, 1, 2}, {60.17f, 3.3f, -6.85f, 6.25f, 3, 2}};      // the walk to the chapel and the ground before its steps (1078, 1088, 1098, 1130, 1140)
bool inside(const SurfTri& t, vec2 p, float z) {
    vec2 a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, c{t.c.x, t.c.y}; float A = cross(b - a, c - a); if (std::fabs(A) < 1e-7f) return false; float u = cross(b - p, c - p) / A, v = cross(c - p, a - p) / A, q = 1 - u - v;
    return u > -1e-3f && v > -1e-3f && q > -1e-3f && std::fabs(u * t.a.z + v * t.b.z + q * t.c.z - z) < .12f;
}
// The outline rounds its corners in facets of a few centimetres. The courses do not follow those: they run on to a mitre and are cut to the round of the kerb.
void mitre(std::vector<Seg>& S) {
    std::unordered_map<uint64_t, int> at; auto K = [](vec2 p, int i, int j) { return uint64_t(uint32_t(int(std::floor(p.x * 50)) + i + 50000)) << 32 | uint32_t(int(std::floor(p.y * 50)) + j + 50000); }; for (size_t k = 0; k < S.size(); k++) at[K(S[k].a, 0, 0)] = int(k);
    auto next = [&](int k) { for (int c = 0; c < 9; c++) { auto it = at.find(K(S[size_t(k)].b, c % 3 - 1, c / 3 - 1)); if (it != at.end() && it->second != k && S[size_t(it->second)].cls == S[size_t(k)].cls && length(S[size_t(it->second)].a - S[size_t(k)].b) < .02f) return it->second; } return -1; }; auto len = [&](int k) { return length(S[size_t(k)].b - S[size_t(k)].a); };
    std::vector<uint8_t> gone(S.size(), 0); for (int k = 0; k < int(S.size()); k++) { if (gone[size_t(k)] || len(k) < .45f) continue; std::vector<int> c; float total = 0; int n = next(k); while (n >= 0 && n != k && len(n) < .32f && total < 1.f && c.size() < 12) { c.push_back(n); total += len(n); n = next(n); }
        if (c.empty() || n < 0 || n == k || total >= 1.f || len(n) < .45f || gone[size_t(n)]) continue; auto &s = S[size_t(k)], &t = S[size_t(n)]; if (std::fabs(std::remainder(t.th - s.th, 2 * PI)) < .25f) continue;
        const vec2 u = normalize(s.b - s.a), v = normalize(t.b - t.a); const float den = cross(u, v); if (std::fabs(den) < .2f) continue; const vec2 X = s.a + u * (cross(t.a - s.a, v) / den); if (length(X - s.b) > .6f || length(X - t.a) > .6f || dot(X - s.a, u) < .2f || dot(t.b - X, v) < .2f) continue; s.b = X; t.a = X; for (int q : c) gone[size_t(q)] = 1; }
    // a step of a hand's breadth between two edges in line is no edge of its own
    for (int k = 0; k < int(S.size()); k++) { const int m = gone[size_t(k)] || len(k) < .3f ? -1 : next(k), n = m >= 0 && !gone[size_t(m)] && len(m) < .16f ? next(m) : -1; if (n >= 0 && n != k && len(n) > .3f && std::fabs(std::remainder(S[size_t(n)].th - S[size_t(k)].th, 2 * PI)) < .12f && std::fabs(std::remainder(S[size_t(m)].th - S[size_t(k)].th, 2 * PI)) > .5f) gone[size_t(m)] = 1; }
    size_t o = 0; for (size_t k = 0; k < S.size(); k++) if (!gone[k]) S[o++] = S[k]; S.resize(o);
}
// Where the direction changes the border between the two is ragged at first, for it follows cells and slanted beds. A mason sets one straight band across the mouth of the walk: every ragged
// piece becomes one line along its longer way, where the paving is narrowest. True corners, with a long run either way, stay.
void straighten(const std::vector<uint8_t>& cls, std::vector<uint8_t>& zone, int W, int H) {
    auto at = [&](int x, int y) { return x < 0 || y < 0 || x >= W || y >= H ? 0 : int(zone[size_t(y) * W + x]); }; auto cut = [&](int x, int y, int x2, int y2) { const int a = at(x, y), b = at(x2, y2); return a && b && a < 3 && b < 3 && a != b && cls[size_t(y) * W + x] == cls[size_t(y2) * W + x2]; };
    for (int pass = 0; pass < 4; pass++) {
        // nodes: corners of cells; an edge goes up (between x - 1 and x) or to the right (between y - 1 and y)
        const int NW = W + 1; std::vector<uint8_t> seen(size_t(NW) * (H + 1), 0); auto up = [&](int x, int y) { return y < H && cut(x - 1, y, x, y); }; auto right = [&](int x, int y) { return x < W && cut(x, y - 1, x, y); }; int changed = 0;
        for (int sy = 0; sy <= H; sy++) for (int sx = 0; sx <= W; sx++) { if (seen[size_t(sy) * NW + sx] || !(up(sx, sy) || right(sx, sy))) continue; std::vector<std::pair<int, int>> st{{sx, sy}}, E[2]; seen[size_t(sy) * NW + sx] = 1; int x0 = sx, x1 = sx, y0 = sy, y1 = sy;
            while (!st.empty()) { auto [x, y] = st.back(); st.pop_back(); x0 = std::min(x0, x); x1 = std::max(x1, x); y0 = std::min(y0, y); y1 = std::max(y1, y); auto go = [&](int a, int b) { if (!seen[size_t(b) * NW + a]) { seen[size_t(b) * NW + a] = 1; st.push_back({a, b}); } }; if (up(x, y)) { E[0].push_back({x, y}); go(x, y + 1); } if (y > 0 && up(x, y - 1)) go(x, y - 1); if (right(x, y)) { E[1].push_back({x, y}); go(x + 1, y); } if (x > 0 && right(x - 1, y)) go(x - 1, y); }
            if (E[0].empty() || E[1].empty()) continue; const int k = E[0].size() >= E[1].size() ? 0 : 1;      // 0: the line stands, 1: it lies
            int longest = 0; for (auto& e : E[1 - k]) { int n = 0; while (k ? up(e.first, e.second + n) : right(e.first + n, e.second)) n++; longest = std::max(longest, n); } if (longest > 7) continue;
            // the narrowest place for it, and which way lies on its low side
            const int lo = k ? y0 : x0, hi = k ? y1 : x1, mid = ((k ? x0 + x1 : y0 + y1)) / 2; int best = 1 << 30, c = lo, side = 0; for (auto& e : E[k]) side += (k ? at(e.first, e.second - 1) : at(e.first - 1, e.second)) == 1 ? 1 : -1;
            for (int q = lo; q <= hi; q++) { int n = 0; for (auto& e : E[k]) n += (k ? e.second : e.first) == q; int wide = 0; for (int d = -1; d <= 1; d += 2) for (int t = d < 0 ? mid - 1 : mid; wide < 400; t += d) { if (k ? !(at(t, q) && at(t, q - 1)) : !(at(q, t) && at(q - 1, t))) break; wide++; } if (!wide) continue; const int cost = wide * 4 - n; if (cost < best) { best = cost; c = q; } }
            // kept only where it leaves less border than there was: an island, or a piece with borders on two sides, is no mouth of a walk
            const int ax = x0 - (k ? 2 : 0), bx = x1 + (k ? 2 : 0), ay = y0 - (k ? 0 : 2), by = y1 + (k ? 0 : 2); auto border = [&] { int n = 0; for (int y = ay; y <= by; y++) for (int x = ax; x <= bx; x++) n += (x >= 0 && y >= 0 && x <= W && y <= H) ? int(up(x, y)) + int(right(x, y)) : 0; return n; };
            const int was = border(); std::vector<std::pair<size_t, uint8_t>> old; for (int y = ay; y < by; y++) for (int x = ax; x < bx; x++) { const int z = at(x, y); if (!z || z > 2) continue; const uint8_t to = ((k ? y : x) < c) == (side > 0) ? 1 : 2; if (z != to) { old.push_back({size_t(y) * W + x, uint8_t(z)}); zone[size_t(y) * W + x] = to; } }
            if (border() < was) changed += int(old.size()); else for (auto& q : old) zone[q.first] = q.second; }
        if (!changed) break;
    }
}
}
void pavingMap(const World& w, PaveMap& m) {
    m.x0 = -205; m.y0 = -275; m.s = .5f; m.W = 880; m.H = 980; const int W = m.W, H = m.H; m.t.assign(size_t(W) * H * 4, 0); std::vector<Seg> seg; std::vector<uint8_t> cls(size_t(W) * H, 0); static const char* NM[] = {"brick", "deckbrick", "tanpaver"};
    for (int c = 0; c < 3; c++) {
        auto it = w.ground.find(NM[c]); if (it == w.ground.end()) continue; std::vector<SurfTri> T = it->second; const size_t own = T.size(); if (auto b = w.ground.find("edgeband"); c == 0 && b != w.ground.end()) T.insert(T.end(), b->second.begin(), b->second.end());      /* bands across the walks and courses round the drains (area_edging.cpp): the paving goes on there, no border */ const float G = 2; const int GW = int(W * m.s / G) + 1, GH = int(H * m.s / G) + 1; std::vector<std::vector<int>> grid(size_t(GW) * GH); auto cell = [&](float v, float o, int n) { return std::clamp(int((v - o) / G), 0, n - 1); };
        for (size_t k = 0; k < T.size(); k++) {
            auto& t = T[k]; float x0 = std::min({t.a.x, t.b.x, t.c.x}), x1 = std::max({t.a.x, t.b.x, t.c.x}), y0 = std::min({t.a.y, t.b.y, t.c.y}), y1 = std::max({t.a.y, t.b.y, t.c.y}); if (x1 < m.x0 || y1 < m.y0 || x0 > m.x0 + W * m.s || y0 > m.y0 + H * m.s) continue;
            for (int j = cell(y0, m.y0, GH); j <= cell(y1, m.y0, GH); j++) for (int i = cell(x0, m.x0, GW); i <= cell(x1, m.x0, GW); i++) grid[size_t(j) * GW + i].push_back(int(k));
            for (int j = std::max(0, int((y0 - m.y0) / m.s - .5f)); j <= std::min(H - 1, int((y1 - m.y0) / m.s)); j++) for (int i = std::max(0, int((x0 - m.x0) / m.s - .5f)); i <= std::min(W - 1, int((x1 - m.x0) / m.s)); i++) { SurfTri f = t; f.a.z = f.b.z = f.c.z = 0; if (inside(f, {m.x0 + (i + .5f) * m.s, m.y0 + (j + .5f) * m.s}, 0)) cls[size_t(j) * W + i] = uint8_t(c + 1); }
        }
        auto covered = [&](vec2 p, float z) { if (p.x < m.x0 || p.y < m.y0) return true; for (int k : grid[size_t(cell(p.y, m.y0, GH)) * GW + cell(p.x, m.x0, GW)]) if (inside(T[size_t(k)], p, z)) return true; return false; };
        // edges that only one triangle has, where nothing of the same paving goes on beyond
        auto key = [](vec3 p) { return uint64_t(uint32_t(int(std::lround(p.x * 200)) + 500000)) << 32 | uint32_t(int(std::lround(p.y * 200)) + 500000); }; struct H2 { size_t operator()(const std::pair<uint64_t, uint64_t>& p) const { return size_t(p.first * 0x9E3779B97F4A7C15ull ^ (p.second + 0x7F4A7C15) * 0xC2B2AE3D27D4EB4Full); } }; std::unordered_map<std::pair<uint64_t, uint64_t>, int, H2> cnt;
        for (size_t n = 0; n < own; n++) { auto& t = T[n]; const vec3 q[3] = {t.a, t.b, t.c}; for (int k = 0; k < 3; k++) { uint64_t a = key(q[k]), b = key(q[(k + 1) % 3]); cnt[{std::min(a, b), std::max(a, b)}]++; } }
        for (size_t nt = 0; nt < own; nt++) { auto& t = T[nt];
            const vec3 q[3] = {t.a, t.b, t.c}; float sg = cross(vec2{t.b.x - t.a.x, t.b.y - t.a.y}, vec2{t.c.x - t.a.x, t.c.y - t.a.y}) < 0 ? -1.f : 1.f;
            for (int k = 0; k < 3; k++) {
                vec3 A = q[k], B = q[(k + 1) % 3]; uint64_t ka = key(A), kb = key(B); if (cnt[{std::min(ka, kb), std::max(ka, kb)}] != 1) continue; if (sg < 0) std::swap(A, B); vec2 a{A.x, A.y}, b{B.x, B.y}, d = b - a; float L = length(d); if (L < .02f) continue; d = d * (1 / L); vec2 out{d.y, -d.x};      // the paving lies to the left of a -> b
                int n = std::max(1, int(L / .2f)), from = -1; for (int i = 0; i <= n; i++) { bool open = false; if (i < n) { float u = (i + .5f) / n; open = !covered(a + d * (L * u) + out * .035f, mixf(A.z, B.z, u)) && !covered(a + d * (L * u) + out * .006f, mixf(A.z, B.z, u)) /* a seam that runs close beside an edge */; } if (open && from < 0) from = i; if (!open && from >= 0) { float th = std::atan2(d.y, d.x), q4 = std::round(th / (PI / 2)) * (PI / 2); if (std::fabs(th - q4) < .012f) th = q4; seg.push_back({a + d * (L * from / n), a + d * (L * i / n), th, c + 1}); from = -1; } }
            }
        }
    }
    // which way a walk goes: the longer of the two runs through each cell; scraps join their neighbour
    std::vector<uint8_t> zone(cls.size(), 0); std::vector<int> rx(cls.size(), 0); for (int j = 0; j < H; j++) for (int i = 0; i < W;) { int c = cls[size_t(j) * W + i], e = i; while (e < W && cls[size_t(j) * W + e] == c) e++; for (int q = i; q < e; q++) rx[size_t(j) * W + q] = e - i; i = e; }
    for (int i = 0; i < W; i++) for (int j = 0; j < H;) { int c = cls[size_t(j) * W + i], e = j; while (e < H && cls[size_t(e) * W + i] == c) e++; for (int q = j; q < e; q++) if (c) zone[size_t(q) * W + i] = e - j > rx[size_t(q) * W + i] ? 2 : 1; j = e; }
    auto places = [&](bool late) { for (auto& z : PLACES) if ((z[4] == 8) == late) for (int j = std::max(0, int((z[1] - m.y0) / m.s)); j < std::min(H, int((z[3] - m.y0) / m.s)); j++) for (int i = std::max(0, int((z[0] - m.x0) / m.s)); i < std::min(W, int((z[2] - m.x0) / m.s)); i++) if (auto& o = zone[size_t(j) * W + i]; cls[size_t(j) * W + i]) o = uint8_t(z[4] < 8 ? z[4] : 8 - std::clamp<int>(o, 1, 2)); }; places(false);
    for (int it = 0; it < 3; it++) { std::vector<uint8_t> z2 = zone; for (int j = 1; j < H - 1; j++) for (int i = 1; i < W - 1; i++) { size_t k = size_t(j) * W + i; if (!zone[k] || zone[k] > 2) continue; int n = 0, a = 0; for (int d : {-1, 1, -W, W, -W - 1, -W + 1, W - 1, W + 1}) if (cls[k + d] == cls[k] && zone[k + d] < 3) { n++; a += zone[k + d] != zone[k]; } if (a * 3 > n * 2) z2[k] = uint8_t(3 - zone[k]); } zone.swap(z2); }
    { std::vector<int> stack, part; std::vector<uint8_t> seen(cls.size(), 0); for (size_t k0 = 0; k0 < cls.size(); k0++) if (zone[k0] && zone[k0] < 3 && !seen[k0]) {
        part.clear(); stack.push_back(int(k0)); seen[k0] = 1; int touch = 0; while (!stack.empty()) { int k = stack.back(); stack.pop_back(); part.push_back(k); int i = k % W, j = k / W; for (int d = 0; d < 4; d++) { int x = i + (d == 0) - (d == 1), y = j + (d == 2) - (d == 3); if (x < 0 || y < 0 || x >= W || y >= H) continue; int q = y * W + x; if (cls[size_t(q)] != cls[k0]) continue; if (zone[size_t(q)] == zone[k0]) { if (!seen[size_t(q)]) { seen[size_t(q)] = 1; stack.push_back(q); } } else touch++; } }
        if (part.size() < 70 && touch * 3 > int(std::sqrt(float(part.size())) * 4)) for (int k : part) zone[size_t(k)] = uint8_t(3 - zone[size_t(k)]); } }
    places(true);
    straighten(cls, zone, W, H);
    mitre(seg);
    // where two directions meet, a band divides them, on the side of the rows along y
    const size_t kerbs = seg.size(); auto other = [&](int i, int j, int di, int dj) { int x = i + di, y = j + dj; if (x < 0 || y < 0 || x >= W || y >= H) return false; size_t k = size_t(j) * W + i, q = size_t(y) * W + x; return zone[k] == 2 && cls[q] == cls[k] && zone[q] != 2; };
    for (int s = -1; s <= 1; s += 2) { for (int i = 0; i < W; i++) for (int j = 0; j < H; j++) if (other(i, j, s, 0)) { int e = j; while (e < H && other(i, e, s, 0)) e++; float x = m.x0 + (i + (s > 0)) * m.s, ya = m.y0 + j * m.s, yb = m.y0 + e * m.s; seg.push_back(s > 0 ? Seg{{x, ya}, {x, yb}, PI / 2, 9} : Seg{{x, yb}, {x, ya}, -PI / 2, 9}); j = e; }
        for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) if (other(i, j, 0, s)) { int e = i; while (e < W && other(e, j, 0, s)) e++; float y = m.y0 + (j + (s > 0)) * m.s, xa = m.x0 + i * m.s, xb = m.x0 + e * m.s; seg.push_back(s > 0 ? Seg{{xb, y}, {xa, y}, PI, 9} : Seg{{xa, y}, {xb, y}, 0, 9}); i = e; } }
    for (auto& b : PANELS) { const float l = b[0] - b[1], r = b[0] + b[1]; const int c = b[4] == 2 ? 11 : 10, z = int(b[5]); if (b[4] < 3) { seg.push_back({{l, b[3]}, {l, b[2]}, -PI / 2, c, z}); seg.push_back({{r, b[2]}, {r, b[3]}, PI / 2, c, z}); } if (b[4] > 0) { seg.push_back({{l, b[2]}, {r, b[2]}, 0, c, z}); seg.push_back({{r, b[3]}, {l, b[3]}, PI, c, z}); } }
    // the two nearest lines of every cell
    struct Near { float d; int k; }; std::vector<Near> best(size_t(W) * H * 2, {1e9f, -1}); const float R = .72f;      /* half a cell across and the widest border */ const float U = 4092.f / (2 * PI); auto turn = [&](float th) { int q = int(std::lround((th < 0 ? th + 2 * PI : th) * U)); return q >= 4092 ? q - 4092 : q; }; auto dir = [&](int q) { float a = q / U; vec2 d{std::cos(a), std::sin(a)}; for (float* f : {&d.x, &d.y}) if (std::fabs(*f) < 1e-4f) *f = 0; return d; };
    auto off = [&](const Seg& s, vec2 p) { vec2 d = dir(turn(s.th)); return cross(d, p - (s.a + s.b) * .5f); };      // distance of p from the line, positive on the paving
    {   // along a curve the bricks are counted from facet to facet, so that the courses run through; what is left over at the end is shared out among the facets
        const float T = 7 * .0590f; std::unordered_map<uint64_t, int> at; auto K = [](vec2 p, int i, int j) { return uint64_t(uint32_t(int(std::floor(p.x * 50)) + i + 50000)) << 32 | uint32_t(int(std::floor(p.y * 50)) + j + 50000); }; for (size_t k = 0; k < kerbs; k++) at[K(seg[k].a, 0, 0)] = int(k);
        std::vector<int> next(kerbs, -1), prev(kerbs, -1); for (size_t k = 0; k < kerbs; k++) for (int c = 0; c < 9 && next[k] < 0; c++) { auto it = at.find(K(seg[k].b, c % 3 - 1, c / 3 - 1)); if (it == at.end() || it->second == int(k)) continue; auto& t = seg[size_t(it->second)]; if (t.cls != seg[k].cls || length(t.a - seg[k].b) > .02f || std::fabs(std::remainder(t.th - seg[k].th, 2 * PI)) > .5f || prev[size_t(it->second)] >= 0) continue; next[k] = it->second; prev[size_t(it->second)] = int(k); }
        auto bend = [&](int a, int b) { return std::fabs(std::remainder(seg[size_t(a)].th - seg[size_t(b)].th, 2 * PI)); }; auto len = [&](int k) { return length(seg[size_t(k)].b - seg[size_t(k)].a); };
        auto facet = [&](int k) { const float L = len(k); return L < 4.5f && ((next[size_t(k)] >= 0 && bend(k, next[size_t(k)]) > .006f) || (prev[size_t(k)] >= 0 && bend(k, prev[size_t(k)]) > .006f)); }; std::vector<uint8_t> done(kerbs, 0); auto dq = [&](int k) { return dir(turn(seg[size_t(k)].th)); };
        for (int pass = 0; pass < 2; pass++) for (size_t k0 = 0; k0 < kerbs; k0++) { if (done[k0] || !facet(int(k0)) || (!pass && prev[k0] >= 0 && facet(prev[k0]))) continue; std::vector<int> c; for (int k = int(k0); k >= 0 && !done[size_t(k)] && facet(k); k = next[size_t(k)]) { done[size_t(k)] = 1; c.push_back(k); }
            float total = 0; for (int k : c) total += len(k); const int p = prev[size_t(c[0])], n = next[size_t(c.back())]; float u0 = p >= 0 && !facet(p) ? dot(seg[size_t(p)].b, dq(p)) : 0, gap = n >= 0 && !facet(n) ? std::remainder(dot(seg[size_t(n)].a, dq(n)) - u0 - total, T) : p >= 0 && facet(p) ? std::remainder(-total, T) : 0; const float k1 = std::fabs(gap) < .035f * total ? 1 + gap / total : 1; float u = u0;
            for (int k : c) { auto& s = seg[size_t(k)]; const float L = len(k) * k1, f = std::remainder(u + L / 2 - dot((s.a + s.b) * .5f, dq(k)), T), g = f < 0 ? f + T : f; s.ph = 1 + int(std::lround(g / T * 29)) % 29; u += L; } }
    }
    for (int k = 0; k < int(seg.size()); k++) {
        auto& s = seg[size_t(k)]; vec2 d = s.b - s.a; float L2 = std::max(dot(d, d), 1e-8f); for (int j = std::max(0, int((std::min(s.a.y, s.b.y) - R - m.y0) / m.s)); j <= std::min(H - 1, int((std::max(s.a.y, s.b.y) + R - m.y0) / m.s)); j++) for (int i = std::max(0, int((std::min(s.a.x, s.b.x) - R - m.x0) / m.s)); i <= std::min(W - 1, int((std::max(s.a.x, s.b.x) + R - m.x0) / m.s)); i++) {
            vec2 p{m.x0 + (i + .5f) * m.s, m.y0 + (j + .5f) * m.s}; vec2 e = p - (s.a + d * clampf(dot(p - s.a, d) / L2, 0, 1)); float D = length(e); if (D > R || (s.cls == 9 && (zone[size_t(j) * W + i] != 2 || D > .5f))) continue; Near* b = &best[(size_t(j) * W + i) * 2]; float o = off(s, p); if (s.cls > 9 && (zone[size_t(j) * W + i] != s.ph || o < -.255f || o > .58f || std::fabs(dot(p - (s.a + s.b) * .5f, d)) / std::sqrt(L2) > std::sqrt(L2) / 2 + .255f)) continue;
            auto same = [&](int q) { if (q < 0) return false; auto& z = seg[size_t(q)]; float t = std::fabs(std::remainder(z.th - s.th, 2 * PI)); return t < .03f && std::fabs(off(z, p) - o) < .06f; };
            if (same(b[0].k)) { if (D < b[0].d) b[0] = {D, k}; continue; } if (D < b[0].d) { if (!same(b[1].k) || true) b[1] = b[0]; b[0] = {D, k}; } else if (same(b[1].k)) { if (D < b[1].d) b[1] = {D, k}; } else if (D < b[1].d) b[1] = {D, k};
        }
    }
    for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) {
        size_t k = size_t(j) * W + i; vec2 p{m.x0 + (i + .5f) * m.s, m.y0 + (j + .5f) * m.s}; int zn = zone[k]; if (!zn) { int n[8] = {0}; for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) { int x = i + a, y = j + b; if (x >= 0 && y >= 0 && x < W && y < H) n[zone[size_t(y) * W + x]]++; } zn = 1; for (int q = 2; q < 8; q++) if (n[q] > n[zn]) zn = q; }
        uint16_t* o = &m.t[k * 4]; o[0] = o[2] = 65535;      // direction 12 bits (4095: none), place of the bricks 5 bits, distance 12 bits (mm), then the way the herringbone runs, or whether the corner points inwards and the kind of border
         o[1] = uint16_t(zn << 13); o[3] = uint16_t(border(p) << 14); auto put = [&](int q, int s) { auto& g = seg[size_t(s)]; const int ph = g.cls > 10 ? 30 : g.cls > 8 ? 31 : g.ph; o[q] = uint16_t(turn(g.th) | (ph & 15) << 12); o[q + 1] = uint16_t((o[q + 1] & 0xE000) | (ph >> 4) << 12 | std::clamp(int(std::lround((off(g, p) + 2) * 1000)), 0, 4095)); }; int a = best[k * 2].k, b = best[k * 2 + 1].k; if (a >= 0) put(0, a);
        if (a >= 0 && b >= 0) { put(2, b); auto &s = seg[size_t(a)], &t = seg[size_t(b)]; if ((s.cls > 8) != (t.cls > 8) || s.cls > 9) continue; vec2 far = length(t.a - s.a) + length(t.a - s.b) > length(t.b - s.a) + length(t.b - s.b) ? t.a : t.b; const vec2 m1 = far.x == t.a.x && far.y == t.a.y ? t.b : t.a; if (off(s, far) < -.01f && std::min(length(m1 - s.a), length(m1 - s.b)) < .05f) o[3] |= 1 << 13; }      // a corner that points into the paving
    }
}
// covers let into the brick, placed from the frames named (film seconds); level with the paving
void pavingCovers(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); auto plate = [&](float x, float y, float hx, float hy, Mat k, Tint t, float up) { m.tint = t; auto P = [&](float a, float b) { return vec3{x + a, y + b, w.groundZ(x + a, y + b) + up}; }; m.quad(P(-hx, -hy), P(hx, -hy), P(hx, hy), P(-hx, hy), k); };
    // steel and concrete plates of 40 cm: 144, 160, 1306
    for (vec2 p : {vec2{-5.9f, -115.6f}, vec2{-.1f, -119.6f}, vec2{41.6f, -115.7f}}) { plate(p.x, p.y, .215f, .215f, M_DARK, {}, .003f); plate(p.x, p.y, .205f, .205f, M_CONCRETE, p.y < -100 ? Tint{186, 204, 208} : Tint{250, 253, 255}, .005f); }
    // cast drains (those along the walk by Philosophy Hall: area_lowgrounds.cpp) behind the Broadway gate (2172) and by Hamilton (1360)
    for (vec4 p : {vec4{-114.6f, -109.5f, .25f, 0}, vec4{66.9f, -138.2f, .13f, 0}}) {
        plate(p.x, p.y, p.z, p.z, M_ASPHALT, {176, 160, 156}, .004f); int n = p.z > .2f ? 7 : 5; for (int k = 0; k < n; k++) { float x = p.x + p.z * (-.78f + 1.56f * k / (n - 1)); plate(x, p.y, p.z * .055f + .004f, p.z * .82f, M_DARK, {}, .006f); }
    }
    // three rows of pale setts along the plaza by the Law School, worn round, one gone here and there (1090, 1094, 1134)
    for (int r = 0; r < 6; r++) { float x = r < 3 ? 149.42f : 191.6f; for (int k = 0; x < (r < 3 ? 161.75f : 208.0f); k++) {      // 3 to 5: the same rows further east (drone 270)
        uint32_t h = uint32_t(k * 7919 + r * 104729) * 2654435761u; auto rnd = [&] { h ^= h << 13; h ^= h >> 17; h ^= h << 5; return (h >> 8 & 0xFFFF) / 65535.f; }; float l = .15f + .19f * rnd(), y = (r < 3 ? -25.70f : -25.88f) + .175f * r + .012f * (rnd() - .5f), hx = l * .5f - .009f - .006f * rnd(), hy = .076f - .008f * rnd(), cx = x + l * .5f, t = 172 + 56 * rnd(); bool gone = rnd() < .05f; x += l; if (gone) continue;
        float c[4]; for (float& q : c) q = .018f + .024f * rnd(); m.tint = {uint8_t(t), uint8_t(t * 1.01f), uint8_t(t * 1.01f)}; auto P = [&](float a, float b) { return vec3{cx + a, y + b, w.groundZ(cx + a, y + b) + .006f}; }; const float L = -hx + std::max(c[0], c[3]), R = hx - std::max(c[1], c[2]);
        m.quad(P(L, -hy), P(R, -hy), P(R, hy), P(L, hy), M_GRANITE); m.quad(P(-hx, -hy + c[0]), P(L, -hy), P(L, hy), P(-hx, hy - c[3]), M_GRANITE); m.quad(P(R, -hy), P(hx, -hy + c[1]), P(hx, hy - c[2]), P(R, hy), M_GRANITE); } }
    // broken pale slabs left in the asphalt between the setts and the plaza (1090, 1094)
    { uint32_t h = 88172645u; auto rnd = [&] { h ^= h << 13; h ^= h >> 17; h ^= h << 5; return (h >> 8 & 0xFFFF) / 65535.f; }; for (float x = 149.9f; x < 161.4f; x += .45f + .75f * rnd()) { float y = -24.94f + .16f * (rnd() - .5f), a = .17f + .13f * rnd(), b = .12f + .09f * rnd(), t = 128 + 44 * rnd(); vec2 q[6]; for (int k = 0; k < 6; k++) { float u = k * PI / 3 + .5f * (rnd() - .5f), s = .8f + .35f * rnd(); q[k] = {x + a * s * std::cos(u), y + b * s * std::sin(u)}; }
        m.tint = {uint8_t(t), uint8_t(t), uint8_t(t * 1.02f)}; auto P = [&](int k) { return vec3{q[k].x, q[k].y, w.groundZ(q[k].x, q[k].y) + .005f}; }; m.quad(P(0), P(1), P(2), P(3), M_CONCRETE); m.quad(P(0), P(3), P(4), P(5), M_CONCRETE); } }
    m.tint = {};
}
