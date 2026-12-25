#pragma once
#include "campus.h"
// a line measured at a few points, bent smoothly through them: n pieces for each of its stretches (coping stones cut to a curve have no corners)
inline std::vector<vec2> smoothLine(const std::vector<vec2>& p, int n) {
    std::vector<vec2> o; const int m = int(p.size()); auto P = [&](int k) { return k < 0 ? p[0] * 2.f - p[1] : k >= m ? p[size_t(m - 1)] * 2.f - p[size_t(m - 2)] : p[size_t(k)]; };
    for (int k = 0; k + 1 < m; k++) for (int e = 0; e < n; e++) { const float s = e / float(n); const vec2 a = P(k - 1), b = P(k), c = P(k + 1), d = P(k + 2); o.push_back((b * 2.f + (c - a) * s + (a * 2.f - b * 5.f + c * 4.f - d) * (s * s) + (b * 3.f - a - c * 3.f + d) * (s * s * s)) * .5f); }
    o.push_back(p.back()); return o;
}
