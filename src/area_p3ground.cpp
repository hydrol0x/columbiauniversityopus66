// Pavements round the seminaries and Teachers College, 120th to 123rd Street: the strip between the city's sidewalk polygon and the walls was "yard", a sheet without a joint, so that the joints of the flags stopped in the air 10 to 30 cm
// inside it (docs/flags/P3.md no. 8). In life the flags run through to the wall or to the kerb of the fence (photographs of 120th Street, Claremont Avenue and Broadway, 2022 to 2026).
#include "union_kit.h"
void p3Ground(World& w) {
    auto& Y = w.ground["yard"]; auto& S = w.ground["sidewalk"]; const vec4 R[] = {{-125, 225.5f, 124, 236.2f}, {-125, 225.5f, -117.2f, 296}, {118.6f, 225.5f, 124, 376.5f} /* Whittier Hall and on to 123rd Street */, {-125, 287.5f, 124, 296.5f}, {-125, 303.5f, 124, 313.5f}, {-103, 361, 124, 376.5f}, {-125, 361, -103, 372}, {-58, 385, 124, 397.5f}, {-103, 446, 124, 457}, {-232, 224, -155.5f, 233}, {-232, 224, -221.5f, 374}, {-166, 224, -155.5f, 374}, {-232, 365.5f, -155.5f, 376}, {-249, 300, -243, 372} /* McGiffert Hall, up to its fence */};
    size_t n = 0; for (const vec4& r : R) { std::vector<SurfTri> in, out, near; for (auto& t : Y) { const float x0 = std::min({t.a.x, t.b.x, t.c.x}), x1 = std::max({t.a.x, t.b.x, t.c.x}), y0 = std::min({t.a.y, t.b.y, t.c.y}), y1 = std::max({t.a.y, t.b.y, t.c.y}); (x1 < r.x || x0 > r.z || y1 < r.y || y0 > r.w ? out : near).push_back(t); }
        un::cutTris(near, {1, 0}, r.x); un::cutTris(near, {1, 0}, r.z); un::cutTris(near, {0, 1}, r.y); un::cutTris(near, {0, 1}, r.w); for (auto& t : near) { const float x = (t.a.x + t.b.x + t.c.x) / 3, y = (t.a.y + t.b.y + t.c.y) / 3; (x > r.x && x < r.z && y > r.y && y < r.w ? in : out).push_back(t); } n += in.size(); S.insert(S.end(), in.begin(), in.end()); Y.swap(out); }
    fprintf(stderr, "pavements 120th to 123rd Street: %zu triangles from yard to flags\n", n);
}
namespace {
// small things that use parts made by other files, after all of those
void late(World& w) {
    if (w.proto("cl_toter") < 0) { fprintf(stderr, "p3: no cans\n"); return; }
    static const Tint T[] = {{62, 64, 66}, {44, 74, 128}, {58, 60, 62}, {40, 68, 50}}; for (int k = 0; k < 5; k++) { const vec2 p{-1.1f + .80f * k, 289.7f + .10f * float(k % 2)}; w.put("cl_toter", {p.x, p.y, w.groundZ(p.x, p.y)}, PI + .10f * float(k % 3 - 1), 0, 0, T[k % 4]); }      // court between Macy and Grace Dodge on 121st Street
}
Own reg({}, late, 2);
}
