// Flags: flat cloth that hangs from its upper corner in folds and is lifted by the wind of the weather (gbuffer.vert, flagAt). Places and sizes from the owner's film of September: 20 to 24 (green and
// red by South Lawn), 472 (three blue ones by John Jay), 550, 1706 and 1920 (the two tall poles: how far they hang down is the diagonal of the cloth).
#include "campus.h"
#include <functional>
namespace {
// Cloth of l by h metres, its upper corner at the pole in the origin: x along the fly, z downwards. Colour by row and column; both sides are drawn. ex[3] = 237 tells the shader.
struct Cloth { MeshBuilder& b; float l, h; void mark(size_t v0, float side) { for (size_t i = v0; i < b.v.size(); i++) { auto& v = b.v[i]; v.n = packN({0, side, 0}); v.u = 1; v.v = 0; v.ex[0] = 128; v.ex[1] = 0; v.ex[2] = 255; v.ex[3] = 237; } }
    void quad(float x0, float x1, float v0, float v1, Tint t) { b.tint = t; const vec3 A{x0, 0, -v1}, B{x1, 0, -v1}, C{x1, 0, -v0}, D{x0, 0, -v0}; size_t k = b.v.size(); b.quad(B, A, D, C, M_FABRIC); mark(k, 1); k = b.v.size(); b.quad(A, B, C, D, M_FABRIC); mark(k, -1); }
    void sheet(int nx, int ny, const std::function<Tint(int, int)>& f) { for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) quad(l * i / nx, l * (i + 1) / nx, h * j / ny, h * (j + 1) / ny, f(i, j)); }
    void star(float x, float v, float r, Tint t) { b.tint = t; for (float s : {1.f, -1.f}) for (int k = 0; k < 5; k++) { const float a = k * 2 * PI / 5, d = PI / 5; auto p = [&](float an, float q) { return vec3{x + q * std::sin(an), .003f * s, -v + q * std::cos(an)}; }; size_t i = b.v.size(); const vec3 o = p(0, 0), m = p(a - d, r * .4f), tip = p(a, r), n = p(a + d, r * .4f);
        if (s > 0) { b.tri(o, m, tip, M_FABRIC); b.tri(o, tip, n, M_FABRIC); } else { b.tri(o, tip, m, M_FABRIC); b.tri(o, n, tip, M_FABRIC); } mark(i, s); } } };
int cloth(World& w, const char* name, float l, float h, int nx, int ny, const std::function<Tint(int, int, int, int)>& f, bool stars = false) {
    Proto P; P.name = name; P.nlod = 3; P.dist[0] = 45; P.dist[1] = 130; P.dist[2] = 900; P.radius = std::sqrt(l * l + h * h) + .3f;
    for (int k = 0; k < 3; k++) { MeshBuilder b; Cloth c{b, l, h}; const int mx = k == 0 ? nx * 2 : k == 1 ? nx : nx / 2, my = k == 0 && !stars ? ny * 2 : k == 2 && !stars ? ny / 2 : ny; c.sheet(mx, my, [&](int i, int j) { return f(i, j, mx, my); });
        if (stars && k < 2) for (int r = 0; r < 9; r++) for (int q = 0; q < (r & 1 ? 5 : 6); q++) c.star(l * .4f * (2 * q + 1 + (r & 1)) / 12, h * 7 / 13 * (r + 1) / 10, h * .0308f, {236, 236, 232});
        P.lod[k] = b; }
    return w.addProto(std::move(P));
}
void build(World& w) {
    if (getenv("NOFLAGS")) return;      // for timing
    const Tint red{168, 28, 44}, white{226, 224, 218}, navy{34, 40, 84}, blue{84, 131, 184}, seam{74, 118, 168};
    const int us = cloth(w, "flag_us", 3.66f, 2.44f, 20, 13, [&](int i, int j, int mx, int) { return j < 7 && i * 5 < mx * 2 ? navy : j & 1 ? white : red; }, true), uss = cloth(w, "flag_us_s", 1.52f, .91f, 20, 13, [&](int i, int j, int mx, int) { return j < 7 && i * 5 < mx * 2 ? navy : j & 1 ? white : red; });
    auto plain = [&](Tint t, Tint edge) { return [t, edge](int i, int j, int mx, int my) { (void)j; (void)my; return i == mx - 1 ? edge : t; }; };
    const int cu = cloth(w, "flag_blue_l", 3.66f, 2.44f, 18, 12, plain(blue, seam)), cs = cloth(w, "flag_blue", 2.44f, 1.52f, 16, 10, plain(blue, seam)), gr = cloth(w, "flag_green", 1.52f, .91f, 14, 8, plain({26, 88, 58}, {22, 76, 50})), rd = cloth(w, "flag_red", 1.52f, .91f, 14, 8, plain({168, 32, 38}, {148, 26, 32})), nv = cloth(w, "flag_navy", 1.52f, .91f, 14, 8, plain({34, 58, 110}, {28, 50, 96}));
    const int wh = cloth(w, "flag_white", 1.52f, 1.02f, 24, 16, [](int i, int j, int mx, int my) { const float x = (i + .5f) / mx * 1.5f - .72f, y = (j + .5f) / my - .5f, r = std::sqrt(x * x + y * y); return (r < .30f && r > .215f) || (std::fabs(x) < .10f && y > -.12f && y < .16f) ? Tint{150, 158, 168} : Tint{232, 232, 230}; });      // a pale emblem on white
    // pole's radius up there, height of the cloth's upper edge over the ground
    if (getenv("TALLPOLES")) { w.put(us, {-41.5f, -46.3f, w.groundZ(-41.5f, -46.3f) + 23.1f}, 0, .16f, 0, {}, 1, .21f); w.put(cu, {41.5f, -46.4f, w.groundZ(41.5f, -46.4f) + 23.1f}, 0, .16f, 0, {}, 1, .67f); }
    struct At { int id; float x, y, r, up, seed; }; for (auto& a : {At{uss, -37.45f, -41.f, .05f, 10.75f, .21f}, At{gr, 39.8f, -129.95f, .07f, 7.35f, .13f}, At{rd, 53.6f, -145.8f, .07f, 7.35f, .82f}, At{rd, -40.3f, -136.2f, .07f, 7.35f, .37f}, At{nv, -52.45f, -144.05f, .07f, 7.2f, .44f}, At{wh, -49.7f, -20.7f, .07f, 7.35f, .61f}}) w.put(a.id, {a.x, a.y, w.groundZ(a.x, a.y) + a.up}, 0, a.r, 0, {}, 1, a.seed);
    w.put(cs, {36.0f, 158.0f, w.groundZ(36, 158) + 5.62f}, 0, .062f, 0, {}, 1, .58f);      // before Fairchild, let down to half the pole (drone2 350)
    int k = 0; for (float y : {-162.5f, -166.55f, -170.4f}) w.put(cs, {k == 1 ? 50.75f : 50.7f, y, 47.62f}, 0, .075f, 0, {}, 1, .09f + .31f * float(k)), k++;
}
}  // namespace
static Own reg({}, build, 1);
