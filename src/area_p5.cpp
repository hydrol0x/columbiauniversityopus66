// Pavements east of Amsterdam Avenue, 118th to 122nd Street: between the pavement of the survey and the house fronts lies a strip a hand to two metres wide that belongs to the lots. It was laid as "yard", a pinkish slab with
// a grid of joints of its own that never meets that of the pavement. In life one concrete runs up to the wall (photographs of 2008 to 2016), so it becomes pavement; the light courts keep their own floor.
#include "campus.h"
#include <algorithm>
#include "kit_p5_ground.h"
void p5Pavement(World& w) {
    const std::vector<std::string> F{"yard", "concrete"}; auto on = [&](float x0, float y0, float x1, float y1) { p5::turn(w, F, "sidewalk", {x0, y0, x1, y1}); };
    on(147.5f, 66.0f, 284.0f, 70.3f); on(148.0f, 130.9f, 284.0f, 136.5f); on(148.0f, 146.0f, 284.0f, 149.7f); on(148.0f, 198.4f, 278.0f, 203.0f); on(148.0f, 224.0f, 273.5f, 229.5f); on(148.0f, 291.6f, 268.5f, 296.0f); on(148.0f, 305.0f, 262.0f, 309.7f); on(148.0f, 367.3f, 215.0f, 372.0f); on(148.0f, 384.0f, 281.0f, 397.5f);      // 118th to 122nd Street, both sides
    on(145.5f, 68.0f, 149.5f, 111.5f); on(145.5f, 124.8f, 149.5f, 372.0f);      // Amsterdam Avenue (the gatehouse at 119th Street has its own yard)
    // round the walls of the gatehouse's yards at 119th Street and from its gate to the steps lay lawn and hexagons of a park; there is concrete (photographs of 2009, 2012, 2015 and 2016)
    for (const vec4& r : {vec4{147.0f, 91.8f, 149.45f, 132.6f}, vec4{149.45f, 130.2f, 166.6f, 132.6f}, vec4{153.55f, 124.3f, 156.15f, 130.2f}}) p5::turn(w, {"parkgrass", "parkpath", "lawn", "hex", "yard", "concrete", "ivy"}, "sidewalk", r);
    // dropped kerb at the gatehouse, 119th Street: the top of the stone and the pavement behind it were cut into long fans that ran straight on over the dip, up to 8 cm too high. Both are laid again between the old corners:
    // the stone between its two edges, the pavement level with the old one as far as 1.4 m from the kerb and from there as a ramp down to it, its flanks running out at both ends
    if (auto cu = w.ground.find("curb"), sw = w.ground.find("sidewalk"); cu != w.ground.end() && sw != w.ground.end()) {
        std::vector<vec3> O{{144.20f, 135.78f, 35.91f}, {144.47f, 135.82f, 35.88f}, {144.74f, 135.83f, 35.87f}, {145.54f, 135.82f, 35.85f}, {147.55f, 135.79f, 35.98f}, {148.00f, 135.79f, 36.03f}}, I{{144.00f, 135.54f, 35.93f}, {144.06f, 135.57f, 35.94f}, {144.15f, 135.59f, 35.93f}, {144.23f, 135.60f, 35.92f}, {144.49f, 135.64f, 35.90f}, {144.74f, 135.65f, 35.88f}, {145.54f, 135.64f, 35.86f}, {147.55f, 135.62f, 35.99f}, {148.00f, 135.61f, 36.04f}}, E{{144.0f, 132.0f, 36.03f}, {148.0f, 132.0f, 36.10f}};
        auto part = [](std::vector<SurfTri>& g, float y0, float y1, float x0) { std::vector<SurfTri> got; auto in = [&](vec3 p) { return p.x > x0 && p.x < 148.02f && p.y > y0 && p.y < y1; }; g.erase(std::remove_if(g.begin(), g.end(), [&](const SurfTri& t) { const bool hit = in(t.a) && in(t.b) && in(t.c); if (hit) got.push_back(t); return hit; }), g.end()); return got; };
        const std::vector<SurfTri> stone = part(cu->second, 135.5f, 135.9f, 144.19f), walk = part(sw->second, 131.98f, 135.7f, 143.985f); auto weld = [&](std::vector<vec3>& P) { for (auto& p : P) { float best = .02f; vec3 to = p; for (auto* v : {&stone, &walk}) for (auto& t : *v) for (const vec3& q : {t.a, t.b, t.c}) if (const float d = length(q - p); d < best) { best = d; to = q; } p = to; } }; weld(O); weld(I); weld(E);      // the table is rounded to a centimetre; the corners of the neighbours count
        if (!stone.empty()) for (size_t k = 0; k + 1 < O.size(); k++) { const vec3 &a = I[k + 3], &b = I[k + 4]; cu->second.push_back({a, b, O[k + 1]}); cu->second.push_back({a, O[k + 1], O[k]}); }
        if (!walk.empty()) { auto old = [&](float x) { const float f = (x - E[0].x) / (E[1].x - E[0].x), y = 134.2f; auto side = [&](vec3 a, vec3 c) { return mixf(a.z, c.z, (y - a.y) / (c.y - a.y)); }; return vec3{x, y, mixf(side(E[0], I.front()), side(E[1], I.back()), f)}; }; auto far = [&](float x) { return mix(E[0], E[1], (x - E[0].x) / (E[1].x - E[0].x)); }; auto& g = sw->second; auto four = [&](vec3 a, vec3 b, vec3 c, vec3 d) { g.push_back({a, b, c}); g.push_back({a, c, d}); };
            for (size_t k = 0; k + 1 < I.size(); k++) { const vec3 a = old(I[k].x), b = old(I[k + 1].x); four(far(a.x), far(b.x), b, a); four(a, b, I[k + 1], I[k]); } }
    }
    on(148.0f, 289.4f, 188.0f, 291.7f);      // Plimpton Hall: its wall stands two metres further back than its neighbours
    on(147.0f, -8.5f, 149.4f, 24.0f);      // along Casa Italiana
    on(207.3f, 183.6f, 212.6f, 198.5f); on(222.8f, 183.6f, 227.7f, 198.5f); on(159.5f, 187.7f, 165.1f, 198.5f); on(175.4f, 187.6f, 181.3f, 198.5f);      // open courts of 414 and 434 West 120th Street
    // Morningside Drive: the line of the fronts, bending west from 120th Street
    static const vec2 L[] = {{282.3f, 66.0f}, {282.3f, 149.5f}, {280.2f, 170.2f}, {277.7f, 187.8f}, {276.2f, 198.7f}, {272.6f, 229.0f}, {268.2f, 260.5f}, {264.0f, 291.8f}, {261.2f, 309.4f}, {259.4f, 317.0f}, {254.0f, 329.0f}, {246.5f, 340.0f}, {236.5f, 350.5f}, {224.0f, 358.6f}, {210.3f, 364.6f}};
    for (size_t k = 0; k + 1 < sizeof L / sizeof L[0]; k++) { const vec2 a = L[k], b = L[k + 1]; const int n = std::max(1, int(std::max(std::fabs(b.y - a.y) / 3.f, std::fabs(b.x - a.x) / .8f) + .5f)); for (int q = 0; q < n; q++) { const vec2 p = a + (b - a) * (float(q) / n), e = a + (b - a) * (float(q + 1) / n); on(std::min(p.x, e.x) - .1f, p.y, 300.f, e.y); } }
}
