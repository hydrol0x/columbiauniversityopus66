// Pavements round the seminaries and Teachers College, 120th to 123rd Street: the strip between the city's sidewalk polygon and the walls was "yard", a sheet without a joint, so that the joints of the flags stopped in the air 10 to 30 cm
// inside it (docs/flags/P3.md no. 8). In life the flags run through to the wall or to the kerb of the fence (photographs of 120th Street, Claremont Avenue and Broadway, 2022 to 2026).
#include "union_kit.h"
#include "metaldoor.h"
void p3Ground(World& w) {
    auto& Y = w.ground["yard"]; auto& S = w.ground["sidewalk"]; const vec4 R[] = {{-125, 225.5f, 124, 236.2f}, {-125, 225.5f, -117.2f, 296}, {118.6f, 225.5f, 124, 376.5f} /* Whittier Hall and on to 123rd Street */, {-62, 236, -46, 243} /* recess behind the guards' booth */, {-88, 243, 90, 288} /* inner courts of Teachers College */, {-125, 287.5f, 124, 296.5f}, {-125, 303.5f, 124, 313.5f}, {-103, 361, 124, 376.5f}, {-125, 361, -103, 372}, {-125, 372, -106, 457}, {-58, 385, 124, 397.5f}, {-103, 446, 124, 457}, {-232, 224, -155.5f, 233}, {-232, 224, -221.5f, 374}, {-166, 224, -155.5f, 374}, {-232, 365.5f, -155.5f, 376}, {-249, 300, -243, 372} /* McGiffert Hall, up to its fence */};
    size_t n = 0; for (const vec4& r : R) { std::vector<SurfTri> in, out, near; for (auto& t : Y) { const float x0 = std::min({t.a.x, t.b.x, t.c.x}), x1 = std::max({t.a.x, t.b.x, t.c.x}), y0 = std::min({t.a.y, t.b.y, t.c.y}), y1 = std::max({t.a.y, t.b.y, t.c.y}); (x1 < r.x || x0 > r.z || y1 < r.y || y0 > r.w ? out : near).push_back(t); }
        un::cutTris(near, {1, 0}, r.x); un::cutTris(near, {1, 0}, r.z); un::cutTris(near, {0, 1}, r.y); un::cutTris(near, {0, 1}, r.w); for (auto& t : near) { const float x = (t.a.x + t.b.x + t.c.x) / 3, y = (t.a.y + t.b.y + t.c.y) / 3; (x > r.x && x < r.z && y > r.y && y < r.w ? in : out).push_back(t); } n += in.size(); S.insert(S.end(), in.begin(), in.end()); Y.swap(out); }
    // court of Bancroft Hall (b_bancroft.cpp): level, a step up from the sloping street, under flags of its own
    for (auto* G : {&Y, &S}) for (const vec4& r : {vec4{34.6f, 310.2f, 50.9f, 314.4f}, vec4{32.5f, 314.4f, 52.9f, 319.4f}}) { std::vector<SurfTri> in, out; for (auto& t : *G) { const float x0 = std::min({t.a.x, t.b.x, t.c.x}), x1 = std::max({t.a.x, t.b.x, t.c.x}), y0 = std::min({t.a.y, t.b.y, t.c.y}), y1 = std::max({t.a.y, t.b.y, t.c.y}); (x1 < r.x || x0 > r.z || y1 < r.y || y0 > r.w ? out : in).push_back(t); } un::cutTris(in, {1, 0}, r.x); un::cutTris(in, {1, 0}, r.z); un::cutTris(in, {0, 1}, r.y); un::cutTris(in, {0, 1}, r.w); for (auto& t : in) { const float x = (t.a.x + t.b.x + t.c.x) / 3, y = (t.a.y + t.b.y + t.c.y) / 3; if (x > r.x && x < r.z && y > r.y && y < r.w) for (vec3* v : {&t.a, &t.b, &t.c}) v->z = 32.38f; out.push_back(t); } G->swap(out); }
    fprintf(stderr, "pavements 120th to 123rd Street: %zu triangles from yard to flags\n", n);
}
namespace {
// small things that use parts made by other files, after all of those
void late(World& w) {
    if (w.proto("cl_toter") < 0) { fprintf(stderr, "p3: no cans\n"); return; }
    static const Tint T[] = {{62, 64, 66}, {44, 74, 128}, {58, 60, 62}, {40, 68, 50}}; for (int k = 0; k < 5; k++) { const vec2 p{-1.1f + .80f * k, 289.7f + .10f * float(k % 2)}; w.put("cl_toter", {p.x, p.y, w.groundZ(p.x, p.y)}, PI + .10f * float(k % 3 - 1), 0, 0, T[k % 4]); }      // court between Macy and Grace Dodge on 121st Street
}
Own reg({}, late, 2);
// low block in the west court of Teachers College (survey: 12.2 by 9.7 m, 7.4 m high). No photograph found: a plain brick service house of the time of the college, guess
void service(World& w) {
    using namespace un; if (Building* h = hero(w, 1089233)) h->hero = true; auto& b = w.st; const float x0 = -81.4f, x1 = -69.25f, y0 = 256.65f, y1 = 266.35f, zr = 39.5f; { GW g; g.L = {.95f}; g.R = {{0, 1.45f}}; g.jamb = .03f; g.top = .22f; g.bot = .12f; g.tooth = 0; g.sash = 1; g.sillOut = .05f; g.st = {214, 204, 184}; g.fr = {60, 54, 48}; g.rev = .22f; g.yf = 0; g.d0 = 45; g.d1 = 130; gwin(w, "p3_sv", g); } Look L; L.m = M_BRICK_RED; L.t = {236, 206, 178}; L.st = {196, 186, 168}; L.seed = 9233; L.rev = .24f; const float z0 = 33.6f, zd = 34.98f;
    struct Sd { int s; float pl, a, b; }; for (const Sd& q : {Sd{0, y0, x0, x1}, Sd{1, x1, y0, y1}, Sd{2, y1, x0, x1}, Sd{3, x0, y0, y1}}) { tc::Fr F(w, q.s, q.pl); const float L0 = q.b - q.a; const int n = q.s % 2 ? 3 : 4; std::vector<WI> lo, up; const float dp = L0 / n; for (int k = 0; k < n; k++) { const float a = q.a + dp * (k + .5f); if (!(q.s == 0 && k == 1)) lo.push_back({"p3_sv", a, zd + .75f}); up.push_back({"p3_sv", a, zd + 2.86f}); }
        const float ad = q.a + dp * 1.5f; storey(F, L, q.a, q.b, z0, zd + 2.72f, lo, 0, q.s == 0 ? std::vector<Op>{Op{ad, zd, zd + 2.12f, .52f}} : std::vector<Op>{}); storey(F, L, q.a, q.b, zd + 2.72f, zr, up);
        if (q.s == 0) { F.box(ad - .66f, ad + .66f, -.10f, .30f, zd - .4f, zd, M_GRANITE, {180, 178, 176}, 0); F.box(ad - .66f, ad + .66f, -.03f, .10f, zd + 2.12f, zd + 2.34f, M_LIMESTONE, {214, 204, 184}, 0); md::Spec d; d.name = "p3_svdoor"; d.w = 1.04f; d.h = 2.12f; d.leaves = 1; d.stile = .09f; d.frame = .05f; d.tint = d.trim = {70, 76, 72}; d.closer = true; md::put(w, d, F.at(ad, .20f, zd + .01f), F.yaw); }
        F.box(q.a, q.b, -.05f, .02f, zd + 2.56f, zd + 2.68f, M_LIMESTONE, {214, 204, 184}, 0); F.box(q.a - .06f, q.b + .06f, -.06f, .34f, zr, zr + .12f, M_LIMESTONE, {206, 198, 182}, 0); }
    b.frame({0, 0, 0}); b.tint = {150, 148, 144}; b.quad({x0, y0, zr - .9f}, {x1, y0, zr - .9f}, {x1, y1, zr - .9f}, {x0, y1, zr - .9f}, M_CITYROOF); b.tint = {};
}
Own rs({1089233}, service);
}
