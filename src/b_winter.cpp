// Winter dressing on the day of the walking tour, 27 December 2021: white frost blankets pegged over the upper lawns (seconds 316 to 436 and 910 to 1228) and black plastic film
// stretched round the hedges on the side of the walks, against the salt (300 to 412, 744, 1336 to 1456). Shown with the burlap of b_tourday.cpp.
#include "campus.h"
static const float COVER[][4] = {{43.3f, -14, 60.5f, 14}, {-14, 43, 13.5f, 60.5f}, {-85.5f, 17, -44, 63.3f}, {55, -59.3f, 86, -45}, {59.5f, -43.5f, 95, -16}, {-55.3f, -14, -44, 14.6f}, {-85.6f, -43.4f, -53.2f, -15.4f}, {-84.5f, -59.6f, -56.4f, -44.6f}};
bool frostCover(float x, float y) { for (auto& r : COVER) if (x > r[0] && y > r[1] && x < r[2] && y < r[3]) return true; return false; }
static float n2(float x, float y, uint32_t s) { int i = int(std::floor(x)), j = int(std::floor(y)); float u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); auto h = [&](int a, int b) { uint32_t q = uint32_t(a) * 374761393u + uint32_t(b) * 668265263u + s * 2246822519u; q = (q ^ (q >> 13)) * 1274126177u; return float((q ^ (q >> 16)) & 0xffff) / 65535.f - .5f; }; return mixf(mixf(h(i, j), h(i + 1, j), u), mixf(h(i, j + 1), h(i + 1, j + 1), u), v); }
static void add(World& w, const std::string& name, MeshBuilder* m, int nlod, vec3 o, float d0) {
    Proto p; p.name = name; p.nlod = nlod; p.dist[0] = nlod > 1 ? d0 : 1e9f; p.dist[1] = p.dist[2] = 1e9f; p.radius = 0; p.day = true; for (int l = 0; l < nlod; l++) { p.lod[l] = m[l]; for (auto& v : p.lod[l].v) p.radius = std::max(p.radius, length(v.p)); } w.addProto(std::move(p)); w.put(name, o);
}
static void blankets(World& w) {
    auto& T = w.ground["lawn"]; int k = 0; for (auto& r : COVER) {
        vec3 o{(r[0] + r[2]) / 2, (r[1] + r[3]) / 2, 46.5f}; MeshBuilder m; std::map<std::pair<int, int>, uint32_t> at;
        auto H = [](vec2 q) { return .030f * n2(q.x * .55f, q.y * .55f, 1) + .020f * n2(q.x * 1.7f + q.y * .6f, q.y * 1.3f, 2) + .010f * n2(q.x * 4.3f, q.y * 3.7f + q.x, 3); };
        auto V = [&](vec3 p) { auto key = std::make_pair(int(std::lround(p.x * 200)), int(std::lround(p.y * 200))); auto it = at.find(key); if (it != at.end()) return it->second; vec2 q{p.x, p.y}; float e = .12f, gx = (H({q.x + e, q.y}) - H({q.x - e, q.y})) / (2 * e), gy = (H({q.x, q.y + e}) - H({q.x, q.y - e})) / (2 * e); int g = int(236 + 26 * n2(q.x * .23f, q.y * .23f, 5) + 16 * n2(q.x * 1.1f, q.y * 1.1f, 6)); m.tint = {uint8_t(g), uint8_t(g), uint8_t(std::min(255, g + 3))}; return at[key] = m.vert({p.x - o.x, p.y - o.y, p.z - o.z + .050f + H(q)}, normalize(vec3{-gx, -gy, 1}), p.x, p.y, M_FROST); };
        std::function<void(vec3, vec3, vec3)> split = [&](vec3 a, vec3 b, vec3 c) { float ab = length(b - a), bc = length(c - b), ca = length(a - c); if (std::max({ab, bc, ca}) < .75f) { const vec3 h = (a + b + c) * (1 / 3.f); if (h.x > 90.3f && h.y > -19.9f && h.y < -10) return; uint32_t i = V(a), j = V(b), l = V(c); if (i != j && j != l && l != i) m.i.insert(m.i.end(), {i, j, l}); return; } if (ab >= bc && ab >= ca) { vec3 h = (a + b) * .5f; split(a, h, c); split(h, b, c); } else if (bc >= ca) { vec3 h = (b + c) * .5f; split(a, b, h); split(a, h, c); } else { vec3 h = (c + a) * .5f; split(a, b, h); split(h, b, c); } };
        // each piece of lawn is cut at the edge of the sheet: chosen by its middle alone, the border would run in teeth
        auto cut = [](std::vector<vec3>& p, int ax, float lim, float sg) { std::vector<vec3> o2; for (size_t i = 0; i < p.size(); i++) { vec3 a = p[i], b = p[(i + 1) % p.size()]; float da = ((ax ? a.y : a.x) - lim) * sg, db = ((ax ? b.y : b.x) - lim) * sg; if (da >= 0) o2.push_back(a); if ((da > 0 && db < 0) || (da < 0 && db > 0)) o2.push_back(a + (b - a) * (da / (da - db))); } p.swap(o2); };
        for (auto& t : T) { if (std::max({t.a.x, t.b.x, t.c.x}) <= r[0] || std::min({t.a.x, t.b.x, t.c.x}) >= r[2] || std::max({t.a.y, t.b.y, t.c.y}) <= r[1] || std::min({t.a.y, t.b.y, t.c.y}) >= r[3]) continue; std::vector<vec3> p{t.a, t.b, t.c}; if (cross(t.b - t.a, t.c - t.a).z < 0) std::swap(p[1], p[2]);
            cut(p, 0, r[0], 1); cut(p, 0, r[2], -1); cut(p, 1, r[1], 1); cut(p, 1, r[3], -1); for (size_t i = 1; i + 1 < p.size(); i++) if (length(cross(p[i] - p[0], p[i + 1] - p[0])) > 1e-4f) split(p[0], p[i], p[i + 1]); }
        if (!m.i.empty()) add(w, "frost_" + std::to_string(k++), &m, 1, o, 0);
    }
}
struct Kinds {      // is a spot paved?
    static const int GX = 170, GY = 260; const World& w; std::vector<std::vector<const SurfTri*>> g; Kinds(const World& w) : w(w), g(size_t(GX) * GY) {
        for (auto& q : w.ground) { bool soft = false; for (const char* s : {"lawn", "ivy", "mulch", "gravel", "leafbed", "litter", "bed"}) soft |= q.first.find(s) != std::string::npos; if (soft) continue; for (auto& t : q.second) { int i0 = int((std::min({t.a.x, t.b.x, t.c.x}) + 170) / 2), i1 = int((std::max({t.a.x, t.b.x, t.c.x}) + 170) / 2), j0 = int((std::min({t.a.y, t.b.y, t.c.y}) + 280) / 2), j1 = int((std::max({t.a.y, t.b.y, t.c.y}) + 280) / 2); for (int j = std::max(0, j0); j <= std::min(GY - 1, j1); j++) for (int i = std::max(0, i0); i <= std::min(GX - 1, i1); i++) g[size_t(j) * GX + i].push_back(&t); } } }
    bool paved(vec2 p) const { int i = int((p.x + 170) / 2), j = int((p.y + 280) / 2); if (i < 0 || j < 0 || i >= GX || j >= GY) return false; for (auto* t : g[size_t(j) * GX + i]) { auto s = [&](vec3 a, vec3 b) { return (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x); }; float a = s(t->a, t->b), b = s(t->b, t->c), c = s(t->c, t->a); if ((a >= 0 && b >= 0 && c >= 0) || (a <= 0 && b <= 0 && c <= 0)) return true; } return false; }
};
// one stretch of film along pts (the walk on the right hand), at most about 9 m long; s0 is the running length, so that folds carry on from piece to piece
static void film(World& w, const std::vector<vec2>& pts, float h, float s0, int id) {
    vec3 o{pts[0].x, pts[0].y, w.groundZ(pts[0].x, pts[0].y)}; std::vector<float> S{0}; for (size_t k = 1; k < pts.size(); k++) S.push_back(S.back() + length(pts[k] - pts[k - 1])); const float L = S.back(); MeshBuilder m[2];
    auto at = [&](float s, vec2& n) { size_t k = 0; while (k + 2 < S.size() && s > S[k + 1]) k++; vec2 d = normalize(pts[k + 1] - pts[k]); n = {d.y, -d.x}; return pts[k] + d * (s - S[k]); };
    const float ST = 2.2f; auto top = [&](float g) { float f = g / ST; f -= std::floor(f); return .755f * h - .075f * std::pow(std::sin(PI * f), .7f) * (.7f + n2(std::floor(g / ST), 3, 12)) + .035f * n2(g * 1.9f, 7, 11) + .016f * n2(g * 6.3f, 2, 19); };      // the edge sags from stake to stake
    auto P = [&](float s, float v) { vec2 n, q = at(s, n); float g = s + s0, f = g / ST, z = top(g) * v; f -= std::floor(f); const float slack = std::sin(PI * f), belly = std::sin(PI * std::min(1.f, v * .85f + .12f));
        float o1 = .055f * slack * belly * (.7f + n2(g * .6f, 5, 13)) + .045f * n2(g * 1.6f + z * .5f, z * 2.1f, 14) * belly + .018f * n2(g * 3.7f + z * 3, z * 5 - g, 15) + .007f * n2(g * 8 + z * 9, z * 14 - g * 3, 16) + (v > .9f ? .10f * (v - .9f) * (n2(g * 2.6f, 9, 18) * 3 + .6f) : 0);
        float gz = w.groundZ(q.x + n.x * .02f, q.y + n.y * .02f); if (std::fabs(gz - o.z) > 1.f) gz = o.z; q = q + n * (.012f + std::max(-.01f, o1) * (v < .02f ? .5f : 1.f)); return vec3{q.x - o.x, q.y - o.y, gz - o.z - .015f + z}; };
    for (int l = 0; l < 2; l++) { int nu = std::max(1, int(L / (l ? .4f : .085f))), nv = l ? 4 : 12; m[l].tint = {255, 255, 255}; for (int i = 0; i <= nu; i++) for (int j = 0; j <= nv; j++) { float s = L * i / nu, v = float(j) / nv, e = .02f; vec3 p = P(s, v), du = P(std::min(L, s + e), v) - P(std::max(0.f, s - e), v), dv = P(s, std::min(1.f, v + e)) - P(s, std::max(0.f, v - e)); m[l].vert(p, normalize(cross(du, dv)), s + s0, .72f * v, M_PLASTIC); }
        for (int i = 0; i < nu; i++) for (int j = 0; j < nv; j++) { uint32_t a = uint32_t(i * (nv + 1) + j), b = a + uint32_t(nv) + 1; m[l].i.insert(m[l].i.end(), {a, b, b + 1, a, b + 1, a + 1}); } }
    for (float g = (std::floor(s0 / ST) + 1) * ST; g < s0 + L; g += ST) { vec3 t = P(g - s0, 1); vec2 n; at(g - s0, n); float up = .012f + .035f * std::max(0.f, n2(g, 1, 17) + .3f); m[0].tint = {uint8_t(206 + 30 * n2(g, 5, 21)), 186, 156}; m[0].box({t.x - n.x * .016f - .010f, t.y - n.y * .016f - .010f, t.z - .06f}, {t.x - n.x * .016f + .010f, t.y - n.y * .016f + .010f, t.z + up}, M_FABRIC, 16); }
    add(w, "film_" + std::to_string(id), m, 2, o, 30);
}
static void skirts(World& w) {
    Kinds K(w); auto& HG = w.feat["hedges"]; int id = 0;
    for (size_t k = 0; k < HG.size(); k++) {
        std::vector<vec2> p; auto& a = HG[k]["p"]; for (size_t q = 0; q < a.size(); q++) p.push_back({a[q][0].f(), a[q][1].f()}); float wd = HG[k]["w"].f(1), h = HG[k]["h"].f(1); float total = 0; for (size_t q = 1; q < p.size(); q++) total += length(p[q] - p[q - 1]); if (p.size() < 2 || h < .72f || total < 4.5f) continue;
        vec2 c{0, 0}; for (auto& q : p) c = c + q * (1.f / p.size()); bool upper = c.x > -46 && c.x < 101 && c.y > -60 && c.y < 62, south = c.x > 41 && c.x < 77 && c.y > -212 && c.y < -140, field = std::fabs(c.x) < 46 && c.y < -127 && c.y > -206; if (!upper && !south && !(field && c.x > 0)) continue; if (c.x > -16 && c.x < 15 && c.y > 42.5f && c.y < 62) continue;       // none round Curl's lawn (372)
        bool ring = length(p.front() - p.back()) < .05f; if (ring) p.pop_back(); const int N = int(p.size()), E = ring ? N : N - 1; auto at = [&](int i) { return p[size_t(((i % N) + N) % N)]; };
        for (int side = -1; side <= 1; side += 2) {
            std::vector<char> on(size_t(E), 0); for (int e = 0; e < E; e++) { vec2 A = at(e), B = at(e + 1), d = normalize(B - A), n{d.y * side, -d.x * side}; float L = length(B - A); int hit = 0, all = 0; for (float s = std::min(.4f, L * .5f); s < L; s += .6f, all++) { bool pv = false; for (float o : {.45f, .85f, 1.3f}) pv |= K.paved(A + d * s + n * (wd / 2 + o)); hit += pv; } on[size_t(e)] = all && hit * 10 >= all * 7; }
            const float off = wd / 2 + .05f; auto corner = [&](int i) { bool has0 = ring || i > 0, has1 = ring || i < N - 1; vec2 d0 = has0 ? normalize(at(i) - at(i - 1)) : normalize(at(i + 1) - at(i)), d1 = has1 ? normalize(at(i + 1) - at(i)) : d0; vec2 n0{d0.y * side, -d0.x * side}, n1{d1.y * side, -d1.x * side}; vec2 b = n0 + n1; float s = 2 / std::max(.6f, dot(b, b)); return at(i) + b * (off * s); };
            int start = 0; if (ring) while (start < E && on[size_t(start)]) start++; if (start == E) start = 0; const bool full = ring && std::all_of(on.begin(), on.end(), [](char c) { return c; });
            for (int q = 0; q < E;) {
                int e = (start + q) % E; if (!on[size_t(e)]) { q++; continue; } std::vector<vec2> R; bool freeA = !ring && e == 0; if (freeA) { vec2 d = normalize(at(1) - at(0)), n{d.y * side, -d.x * side}; R.push_back(at(0) - d * .05f - n * (wd * .35f)); R.push_back(at(0) - d * .05f + n * off); } else R.push_back(corner(e)); int r = 0; while (q < E && on[size_t((e + r) % E)] && r < E) { int i = e + r + 1; if (!ring && i == N - 1) { vec2 d = normalize(at(i) - at(i - 1)), n{d.y * side, -d.x * side}; R.push_back(at(i) + d * .05f + n * off); R.push_back(at(i) + d * .05f - n * (wd * .35f)); } else R.push_back(corner(i)); r++; q++; }
                (void)full; if (side < 0) std::reverse(R.begin(), R.end());
                std::vector<vec2> piece{R[0]}; float run = 0, len = 0, s0 = 0; for (size_t i = 1; i < R.size(); i++) { vec2 A = R[i - 1], B = R[i]; float L = length(B - A), t = 0; if (L < .02f) continue; vec2 d = normalize(B - A); while (L - t > 9.f - len + 1.5f) { float g = 9.f - len; if (g > .3f) { t += g; piece.push_back(A + d * t); run += g; } film(w, piece, h, s0, id++); s0 = run; piece = {A + d * t}; len = 0; } piece.push_back(B); len += L - t; run += L - t; } if (piece.size() > 1) film(w, piece, h, s0, id++);
            }
        }
    }
    fprintf(stderr, "winter: %d lengths of film round the hedges\n", id);
}
static void build(World& w) { blankets(w); skirts(w); }
static Own reg({}, build, 2);
