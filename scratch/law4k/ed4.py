p='src/b_law.cpp'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
r("if (A < 0) std::reverse(q.begin(), q.end()); std::vector<float> along{0};","""if (A < 0) std::reverse(q.begin(), q.end());
        // the survey's outline runs to a point at both ends; the films show them round
        { std::vector<float> t{0}; for (size_t k = 0; k < q.size(); k++) t.push_back(t.back() + length(q[(k + 1) % q.size()] - q[k])); const int n = 96; std::vector<vec2> r; size_t k = 0; for (int i = 0; i < n; i++) { const float s = t.back() * i / n; while (t[k + 1] < s) k++; r.push_back(q[k] + (q[(k + 1) % q.size()] - q[k]) * ((s - t[k]) / std::max(1e-4f, t[k + 1] - t[k]))); } auto span = [](const std::vector<vec2>& v) { vec2 a{1e9f, -1e9f}; for (auto& p : v) a = {std::min(a.x, p.y), std::max(a.y, p.y)}; return a; }; const vec2 a = span(r); for (int pass = 0; pass < 14; pass++) { std::vector<vec2> u = r; for (int i = 0; i < n; i++) r[size_t(i)] = (u[size_t((i + n - 1) % n)] + u[size_t(i)] * 2.f + u[size_t((i + 1) % n)]) * .25f; } const vec2 b = span(r); for (auto& p : r) p.y = mixf(a.x, a.y, (p.y - b.x) / (b.y - b.x)); q = r; }
        std::vector<float> along{0};""")
r("up * ((lane ? .05f : .20f) + .17f * smoothstep(.36f, .62f, n) * (1 - .7f * drip))","up * ((lane ? .05f : .11f) + .14f * smoothstep(.36f, .62f, n) * (1 - .7f * drip))")
open(p,'w').write(s)
