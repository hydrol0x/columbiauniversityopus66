// More pictures of the same head, turned to the left and the right: they give the skin of cheeks and temples which the first one sees slantwise or not at all. Every picture is laid onto the same sheet by its own shape and camera, so nothing has to be found again; light and tone come from the first
#include "head.h"
#include "light.h"
struct Side { Img l /* log, the light taken out */, w /* how well it is seen */, cs /* how squarely */; }; static Vec<Side> aside;
void sidesNone() { aside.clear(); }
int sidesMany() { return (int)aside.size(); }
void sideKeep(const Img& l, const Img& w, const Img& cs) { if (aside.size() < 4) aside.push_back({l, w, cs}); }
void sidesJoin(Img& l, Img& w, Img cs) {
    const int S = l.w; const size_t n = l.n(); for (auto& [x, v, vs] : aside) {
        // how the two differ where both see the same skin: as a whole, and slowly from place to place
        Vec<float> d[3]; Img both(S, S), D(S, S, 3); for (size_t i = 0; i < n; i++) { float b = both.a[i] = std::min(w.a[i], v.a[i]) * (float)smooth(.45, .65, std::min(cs.a[i], vs.a[i])); if (b > .3f) for (int k = 0; k < 3; k++) { D.a[i * 3 + k] = l.a[i * 3 + k] - x.a[i * 3 + k]; if (b > .6f && i % 5 == 0) d[k].push_back(D.a[i * 3 + k]); } } if (d[0].size() < 800) { tell("side: too little seen by both, %d", (int)d[0].size()); continue; }
        float m[3]; for (int k = 0; k < 3; k++) m[k] = (float)middle(d[k]); if (std::max({std::abs(m[0]), std::abs(m[1]), std::abs(m[2])}) > 1.6f) { tell("side: another light altogether"); continue; }
        const int q = 4; Img b4 = resize(both, S / q, S / q); for (size_t i = 0; i < n; i++) for (int k = 0; k < 3; k++) D.a[i * 3 + k] = both.a[i] > .3f ? clamp(D.a[i * 3 + k] - m[k], -.5f, .5f) * both.a[i] : 0; Img slow = gauss(resize(D, S / q, S / q), S * .03 / q), sw = gauss(b4, S * .03 / q); for (size_t i = 0; i < sw.n(); i++) for (int k = 0; k < 3; k++) slow.a[i * 3 + k] /= std::max(sw.a[i], .02f); slow = resize(slow, S, S);
        double more = 0; for (size_t i = 0; i < n; i++) { float turn = (float)smooth(-.06, .22, vs.a[i] - cs.a[i]) /* whoever looks at it more squarely */, a = w.a[i] * (1 - turn * v.a[i]), b = v.a[i] * (1 - a); if (b <= 0) continue; more += std::max(0.f, a + b - w.a[i]); cs.a[i] = std::max(cs.a[i], vs.a[i] * v.a[i]); for (int k = 0; k < 3; k++) l.a[i * 3 + k] = (l.a[i * 3 + k] * a + (x.a[i * 3 + k] + m[k] + slow.a[i * 3 + k]) * b) / (a + b); w.a[i] = a + b; } tell("side: %.0f of a thousand of the sheet more, off by %.2f %.2f %.2f", more / n * 1000, m[0], m[1], m[2]);
    }
}
