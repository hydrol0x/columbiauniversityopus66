// More pictures of the same head, turned to the left and the right: they give the skin of cheeks and temples which the first one sees slantwise or not at all. Every picture is laid onto the same sheet by its own shape and camera, so nothing has to be found again; light and tone come from the first
#include "head.h"
#include "light.h"
struct Side { Img l /* log, the light taken out */, w /* how well it is seen */, cs /* how squarely */; }; static Vec<Side> aside; static Vec<int> how;      // for each: 0 used, 1 hardly any skin seen by both, 2 another light altogether, 3 not the same face
Vec<SideShape>& sideShapes() { static Vec<SideShape> v; return v; }
void sidesNone() { aside.clear(); sideShapes().clear(); }
int sidesMany() { return (int)aside.size(); } int sidesHow(int i) { return i >= 0 && i < (int)how.size() ? how[i] : -1; }
void sideKeep(const Img& l, const Img& w, const Img& cs) { if (aside.size() < 4) aside.push_back({l, w, cs}); }
void sidesJoin(Img& l, Img& w, Img cs) {
    const int S = l.w; const size_t n = l.n(); how.clear(); for (auto& [x, v, vs] : aside) {
        // how the two differ where both see the same skin: as a whole, and slowly from place to place
        Vec<float> d[3]; Img both(S, S), D(S, S, 3); for (size_t i = 0; i < n; i++) { float b = both.a[i] = std::min(w.a[i], v.a[i]) * (float)smooth(.45, .65, std::min(cs.a[i], vs.a[i])); if (b > .3f) for (int k = 0; k < 3; k++) { D.a[i * 3 + k] = l.a[i * 3 + k] - x.a[i * 3 + k]; if (b > .6f && i % 5 == 0) d[k].push_back(D.a[i * 3 + k]); } } if (d[0].size() < 800) { tell("side: too little seen by both, %d", (int)d[0].size()); how.push_back(1); continue; }
        double like = 0; float m[3]; for (int k = 0; k < 3; k++) m[k] = (float)middle(d[k]); if (std::max({std::abs(m[0]), std::abs(m[1]), std::abs(m[2])}) > 1.6f) { tell("side: another light altogether"); how.push_back(2); continue; }
        // the same person? wrinkles, brows, moles lie at the same places then; on anybody else only roughly
        { const int h = S / 2; Img a1(S, S), a2(S, S); for (size_t i = 0; i < n; i++) if (w.a[i] + v.a[i] > 0) a1.a[i] = (l.a[i * 3] + l.a[i * 3 + 1] + l.a[i * 3 + 2]) / 3, a2.a[i] = (x.a[i * 3] + x.a[i * 3 + 1] + x.a[i * 3 + 2]) / 3; Img m1 = resize(both, h, h); auto band = [&](const Img& a) { Img g = resize(a, h, h), c = gauss(g, 1.2), b = gauss(g, 9); for (size_t i = 0; i < c.n(); i++) c.a[i] -= b.a[i]; return c; }; a1 = band(a1); a2 = band(a2);
            double aa = 0, bb = 0, ab = 0; for (size_t i = 0; i < m1.n(); i++) if (m1.a[i] > .5f) { double p = clamp(a1.a[i], -.5f, .5f), q = clamp(a2.a[i], -.5f, .5f); aa += p * p; bb += q * q; ab += p * q; } like = ab / std::sqrt(std::max(1e-9, aa * bb)) - .5 * (std::max({m[0], m[1], m[2]}) - std::min({m[0], m[1], m[2]})); tell("side: alike %.2f", like); }
        if (like < .49) { how.push_back(3); continue; } how.push_back(0);      // on eight rendered heads, two turns each: the same .45 to .79 (one of 16 refused), others below .49
        const int q = 4; Img b4 = resize(both, S / q, S / q); for (size_t i = 0; i < n; i++) for (int k = 0; k < 3; k++) D.a[i * 3 + k] = both.a[i] > .3f ? clamp(D.a[i * 3 + k] - m[k], -.5f, .5f) * both.a[i] : 0; Img slow = gauss(resize(D, S / q, S / q), S * .03 / q), sw = gauss(b4, S * .03 / q); for (size_t i = 0; i < sw.n(); i++) for (int k = 0; k < 3; k++) slow.a[i * 3 + k] /= std::max(sw.a[i], .02f); slow = resize(slow, S, S);
        double more = 0; for (size_t i = 0; i < n; i++) { float turn = (float)smooth(-.06, .22, vs.a[i] - cs.a[i]) /* whoever looks at it more squarely */, a = w.a[i] * (1 - turn * v.a[i]), b = v.a[i] * (1 - a); if (b <= 0) continue; more += std::max(0.f, a + b - w.a[i]); cs.a[i] = std::max(cs.a[i], vs.a[i] * v.a[i]); for (int k = 0; k < 3; k++) l.a[i * 3 + k] = (l.a[i * 3 + k] * a + (x.a[i * 3 + k] + m[k] + slow.a[i * 3 + k]) * b) / (a + b); w.a[i] = a + b; } tell("side: %.0f of a thousand of the sheet more, off by %.2f %.2f %.2f", more / n * 1000, m[0], m[1], m[2]);
    }
}
