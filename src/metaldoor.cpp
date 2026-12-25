#include "metaldoor.h"
namespace md {
using dk::Kit; using dk::Pt; using dk::ARRIS;
void paint(MeshBuilder& m, size_t v0, Tint t) { for (size_t k = v0; k < m.v.size(); k++) { Vtx& v = m.v[k]; v.mat = M_PAINT; v.c[0] = t.r; v.c[1] = t.g; v.c[2] = t.b; v.ex[2] = 255; v.ex[3] = 232; } }
void clearPane(World& w, vec3 p, float yaw, float x0, float x1, float z0, float z1, float y, Tint t) { MeshBuilder& g = w.gl; g.frame(p, yaw); g.tint = t; g.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, M_GLASS); g.tint = {}; g.frame({0, 0, 0}); }
// glazing bead, gasket and the same again behind the pane
static void glazed(Kit& k, float a, float c, float z0, float z1, int nx, int nz, float T) {
    const Tint q = k.t, G{17, 17, 18}; const float yg = T * .5f;
    if (k.l > 1) return; if (k.l == 1) { k.rim(a, c, z0, z1, {{0, 0, 235}, {.010f, .005f, 190}, {.014f, yg}}); return; }
    k.rim(a, c, z0, z1, {{0, 0, 255, ARRIS}, {.0009f, .0010f}, {.0010f, .0030f, 110}, {.0026f, .0032f, 160}, {.0030f, .0022f, 255, ARRIS}, {.0040f, .0016f}, {.0120f, .0056f, 255, ARRIS}, {.0136f, .0072f, 215}, {.0136f, yg - .003f}});
    k.t = G; k.rim(a + .0136f, c - .0136f, z0 + .0136f, z1 - .0136f, {{0, yg - .0065f}, {.0022f, yg - .0055f}, {.0052f, yg - .0030f}, {.0058f, yg}}); k.rim(a + .0136f, c - .0136f, z0 + .0136f, z1 - .0136f, {{.0058f, yg + .002f}, {.0010f, yg + .008f}, {0, yg + .008f}}); k.t = q;
    k.rim(a, c, z0, z1, {{.0136f, yg + .003f, 150}, {.0136f, T - .006f, 215}, {.0110f, T - .003f}, {0, T}});
    for (int i = 1; i < nx; i++) k.upright(mixf(a, c, float(i) / nx), z0 + .012f, z1 - .012f, {{-.012f, yg}, {-.012f, .008f}, {-.009f, .0055f, 255, ARRIS}, {.009f, .0055f}, {.012f, .008f}, {.012f, yg}}); for (int i = 1; i < nz; i++) k.level(a + .012f, c - .012f, mixf(z0, z1, float(i) / nz), {{-.012f, yg}, {-.012f, .008f}, {-.009f, .0055f, 255, ARRIS}, {.009f, .0055f}, {.012f, .008f}, {.012f, yg}});
}
static void louvred(Kit& k, float a, float c, float z0, float z1) {      // folded blades in a frame of angle
    if (k.l > 1) { k.face(a, c, z0, z1, 0, dk::LIE, 120); return; } k.rim(a - .018f, c + .018f, z0 - .018f, z1 + .018f, {{0, 0}, {0, -.005f, 255, ARRIS}, {.018f, -.005f}, {.018f, .024f, 90}}); k.dark(a, c, z0, z1, .026f);
    const int n = std::max(2, int((z1 - z0) / .034f + .5f)); const float P = (z1 - z0) / n; for (int i = 0; i < n; i++) k.level(a, c, z0 + P * i, k.l ? std::vector<Pt>{{.006f, -.001f}, {P * .95f, .020f, 120}} : std::vector<Pt>{{.004f, .004f, 150}, {.004f, -.003f, 255, ARRIS}, {.007f, -.003f}, {P * .92f, .018f, 90}, {P, .018f, 60}});
    if (!k.l) { k.m.tint = {150, 150, 148}; for (float x : {a - .009f, c + .009f}) for (float z : {z0 + .02f, (z0 + z1) / 2, z1 - .02f}) screw(k.m, x, -.005f, z, .0032f, {150, 150, 148}, 0, .0014f); }
}
void header(MeshBuilder& m, int l, float x0, float x1, float z0, float z1, float y0, float y1, Tint t, float eye) {
    Kit k{m, l, M_PAINT, t}; const size_t v0 = m.v.size(); const float r = .006f; std::vector<Pt> p; const float zc = mixf(z0, z1, .36f);
    if (l) p = {{0, y1}, {0, y0}, {z1 - z0, y0}, {z1 - z0, y1}}; else p = {{0, y1, 170}, {0, y0 + r, 235}, {r * .3f, y0 + r * .3f, 255, ARRIS}, {r, y0}, {zc - z0 - .0035f, y0, 255}, {zc - z0 - .003f, y0 + .004f, 60}, {zc - z0 + .003f, y0 + .004f, 60}, {zc - z0 + .0035f, y0, 255}, {z1 - z0 - r, y0}, {z1 - z0 - r * .3f, y0 + r * .3f, 255, ARRIS}, {z1 - z0, y0 + r}, {z1 - z0, y1}};
    k.level(x0, x1, z0, p); if (l < 2) for (float x : {x0, x1}) { const float s = x == x0 ? -1.f : 1.f; m.tint = t; const vec3 A{x, y1, z0}, B{x, y0, z0}, C{x, y0, z1}, D{x, y1, z1}; if (s < 0) m.quad(A, B, C, D, M_PAINT); else m.quad(B, A, D, C, M_PAINT); } (void)v0;
    if (l < 2) {      // the eye: a rounded black case, a red-brown lens, a lamp no larger than a pin
        m.tint = {20, 20, 22}; rbox(m, {eye - .125f, y0 - .042f, z0 + .020f}, {eye + .125f, y0 + .002f, z0 + .078f}, .012f, M_PAINT, l, 8); if (!l) { m.tint = {48, 14, 16}; rbox(m, {eye - .062f, y0 - .0455f, z0 + .028f}, {eye + .062f, y0 - .040f, z0 + .056f}, .004f, M_PAINT, 0, 8); m.tint = {210, 60, 44}; m.cyl({eye + .095f, y0 - .0418f, z0 + .046f}, {eye + .095f, y0 - .0434f, z0 + .046f}, .0025f, .0025f, 8, M_PAINT); }
    }
}
static void inside(MeshBuilder& m, const Spec& s, float x0, float x1, float sd, float T) {      // what one sees of the far side through the glass
    if (s.panic) { const float z = s.hz - .10f, a = x0 + .035f, b = x1 - .035f; m.tint = {168, 170, 170}; rbox(m, {a, T, z - .030f}, {b, T + .030f, z + .030f}, .004f, M_ALU, 0); m.tint = {120, 122, 122}; rbox(m, {sd > 0 ? a + .02f : mixf(a, b, .32f), T + .022f, z - .022f}, {sd > 0 ? mixf(a, b, .68f) : b - .02f, T + .055f, z + .022f}, .008f, M_ALU, 0); for (float x : {a, b}) { m.tint = {60, 61, 62}; rbox(m, {x - .028f, T, z - .036f}, {x + .028f, T + .048f, z + .036f}, .006f, M_PAINT, 0); } }
    if (s.closer) { const float z = s.h - s.stile * .5f - .01f, h = sd > 0 ? x1 : x0; m.tint = {128, 126, 120}; rbox(m, {std::min(h - sd * .08f, h - sd * .35f), T, z - .032f}, {std::max(h - sd * .08f, h - sd * .35f), T + .052f, z + .028f}, .008f, M_PAINT, 0); m.tint = {116, 114, 110}; m.tube({{h - sd * .14f, T + .026f, z + .040f}, {h - sd * .40f, T + .16f, z + .044f}, {h - sd * .20f, T + .012f, z + .060f}}, .0065f, 6, M_PAINT); }
}
void build(MeshBuilder& m, const Spec& s, int l) {
    const size_t vv = m.v.size(); const Tint tr = s.trim.r + s.trim.g + s.trim.b ? s.trim : s.tint; Kit k{m, l, M_PAINT, tr}; const float c = s.off(), X0 = c - s.w / 2, X1 = c + s.w / 2, gap = l > 1 ? 0 : .004f, zf = l > 1 ? 0 : s.saddle ? .015f : .009f, H = s.h, F = s.frame, T = s.thick;
    auto ring = [&](float x0, float x1, float z0, float z1, int sides, bool stop) { const float y = -s.fy;
        if (l > 1) k.rim(x0, x1, z0, z1, {{0, y}, {F, y, 210}, {F, .001f}}, sides); else if (l) k.rim(x0, x1, z0, z1, {{0, y}, {F, y, 230}, {F, T, 120}}, sides); else k.rim(x0, x1, z0, z1, stop ? std::vector<Pt>{{.0015f, y}, {F - .0015f, y, 255, ARRIS}, {F, y + .0015f, 225}, {F, T + .003f, 110}, {F + .012f, T + .003f}} : std::vector<Pt>{{.0015f, y}, {F - .0015f, y, 255, ARRIS}, {F, y + .0015f, 225}, {F, T}}, sides); };
    if (F > 0) { const float Z1 = H + F + (s.light > 0 ? s.light + s.bar : 0); if (l < 2) k.rim(X0 - F, X1 + F, 0, Z1, {{0, s.fd, 215}, {0, -s.fy + .0015f, 255, ARRIS}, {.0015f, -s.fy}}, 11); else k.rim(X0 - F, X1 + F, 0, Z1, {{0, s.fd}, {0, -s.fy}}, 11);
        if (l == 0) { const Tint q = k.t; k.t = {uint8_t(q.r * .62f), uint8_t(q.g * .62f), uint8_t(q.b * .60f)}; for (float x : {X0, X1}) k.face(x - .0005f, x + .0005f, Z1 - F, Z1, -s.fy - .0003f, dk::UP, 150); k.t = {128, 122, 112}; for (float x : {X0 - F, X1 + F}) k.face(x - .0045f, x + .0045f, 0, Z1, -s.fy + .012f, dk::UP, 200); k.t = q; }      // where head meets jamb; the bead of sealant to the wall
        if (s.light > 0) { ring(X0 - F, X1 + F, 0, H + F, 3, true); ring(X0 - F, X1 + F, H + s.bar - F, Z1, 11, false); const float e = l ? 0 : .0015f; k.level(X0, X1, H, l > 1 ? std::vector<Pt>{{0, .001f}, {0, -s.fy}, {s.bar, -s.fy}, {s.bar, .02f}} : std::vector<Pt>{{0, T, 110}, {0, -s.fy + e, 255, ARRIS}, {e, -s.fy}, {s.bar - e, -s.fy, 255, ARRIS}, {s.bar, -s.fy + e}, {s.bar, T}});
            const float dx = s.w / s.lights; for (int i = 0; i < s.lights; i++) { const float a = X0 + dx * i + (i ? .02f : 0), b = X0 + dx * (i + 1) - (i + 1 < s.lights ? .02f : 0); if (s.lk == dk::SUNK) k.face(a, b, H + s.bar, H + s.bar + s.light, .004f, dk::LIE, 230); else glazed(k, a, b, H + s.bar, H + s.bar + s.light, 1, 1, T); if (i) k.upright(X0 + dx * i, H + s.bar, H + s.bar + s.light, {{-.02f, T}, {-.02f, -s.fy + e, 255, ARRIS}, {-.02f + e, -s.fy}, {.02f - e, -s.fy, 255, ARRIS}, {.02f, -s.fy + e}, {.02f, T}}); }
        } else ring(X0 - F, X1 + F, 0, H + F, 11, true); }
    if (s.drip && l < 2) { k.t = tr; k.level(X0 - F - .03f, X1 + F + .03f, H + F + .012f, {{0, -s.fy}, {-.012f, -s.fy - .036f, 255, ARRIS}, {-.010f, -s.fy - .038f}, {.022f, -s.fy - .001f}, {.034f, -s.fy}}); }
    const bool flush = s.rows.empty(); const float P = flush ? s.w / s.leaves / 2 : s.stile;
    for (int q = 0; q < s.leaves; q++) {
        const float sd = s.leaves == 2 ? (q ? 1.f : -1.f) : float(s.hand), x0 = s.leaves == 2 ? (q ? gap / 2 : X0 + gap) : X0 + gap, x1 = s.leaves == 2 ? (q ? X1 - gap : -gap / 2) : X1 - gap, z0 = zf, z1 = H - gap, e = l ? 0.f : .0016f; k.t = s.tint;
        if (l == 0) k.rim(x0, x1, z0, z1, {{0, T, 110}, {0, .0016f, 255, ARRIS}, {.0005f, .0005f, 255, ARRIS}, {.0016f, 0}}); else if (l == 1) k.rim(x0, x1, z0, z1, {{0, T, 150}, {0, 0}});
        const float a = x0 + P, b = x1 - P; float z = z0 + e; const float lz0 = z0 + .20f, lz1 = z0 + .62f, la = x0 + .14f, lb = x1 - .14f;
        if (flush && s.louvre && l < 2) { k.face(x0 + e, x1 - e, z0 + e, lz0, 0, dk::UP); k.face(x0 + e, x1 - e, lz1, z1 - e, 0, dk::UP); k.face(x0 + e, la, lz0, lz1, 0, dk::UP); k.face(lb, x1 - e, lz0, lz1, 0, dk::UP); louvred(k, la, lb, lz0, lz1); }
        else if (flush) k.face(x0 + e, x1 - e, z0 + e, z1 - e, 0, dk::UP); else { k.face(x0 + e, a, z0 + e, z1 - e, 0, dk::UP); k.face(b, x1 - e, z0 + e, z1 - e, 0, dk::UP); }
        if (!flush) { auto back = [&](float u, float v, float p, float r) { if (l == 0) { const size_t v0 = m.v.size(); m.tint = s.tint; m.quad({v, T, p}, {u, T, p}, {u, T, r}, {v, T, r}, M_PAINT); k.mark(v0, dk::UP); } }; back(x0, a, z0, z1); back(b, x1, z0, z1);
            auto railTo = [&](float to) { k.face(a, b, z, to, 0, dk::LIE); back(a, b, z, to); if (l == 0) for (float x : {a, b}) { const Tint was = k.t; k.t = {uint8_t(was.r * .60f), uint8_t(was.g * .60f), uint8_t(was.b * .58f)}; k.face(x - .0005f, x + .0005f, z, to, -.0003f, dk::UP, 150); k.t = was; } };
            for (const dk::Row& r : s.rows) { railTo(r.z0); if (r.k == dk::SUNK) k.panel(a, b, r.z0, r.z1, false); else glazed(k, a, b, r.z0, r.z1, r.nx, r.nz, T); z = r.z1; } railTo(z1 - e); }
        else if (l == 0) { m.tint = s.tint; m.quad({x1, T, z0}, {x0, T, z0}, {x0, T, z1}, {x1, T, z1}, M_PAINT); }
        const size_t w0 = m.v.size(); const float xl = s.leaves == 2 ? sd * gap / 2 : (s.hand > 0 ? x0 : x1), xh = xl + sd * (flush ? .068f : std::min(P * .5f, .062f));
        if (l < 2 && !s.slide) { if (s.ware == PULL) { dw::pull(m, xh, s.hz - .125f, s.hz + .125f, 0, l, .0110f, .056f); if (l == 0) dw::lock(m, xh, s.hz + .21f, 0); } else if (s.ware == LONG) { dw::pull(m, xh, s.hz - .23f, s.hz + .26f, 0, l, .0135f, .064f); if (l == 0) dw::lock(m, xh, s.hz - .34f, 0); }
            else if (s.ware == LEVER) { if (q == s.leaves - 1) dk::lever(m, xh, s.hz - .06f, sd, l); } else if (s.ware == PLATE) { dw::push(m, xh, std::min(.036f, P * .4f), s.hz - .20f, s.hz + .20f, 0, l); dw::pull(m, xh, s.hz - .11f, s.hz + .11f, -.003f, l, .0095f, .050f); if (l == 0) dw::lock(m, xh, s.hz + .27f, 0); } else if (s.ware == KNOB && q == s.leaves - 1 && l == 0) { m.tint = dw::tone(.6f); m.cyl({xh, 0, s.hz}, {xh, -.010f, s.hz}, .032f, .030f, 18, M_BRONZE); m.cyl({xh, -.01f, s.hz}, {xh, -.035f, s.hz}, .013f, .015f, 14, M_BRONZE); m.sphere({xh, -.052f, s.hz}, {.027f, .021f, .027f}, 14, M_BRONZE); dw::lock(m, xh, s.hz + .14f, 0); }
            if (s.kick > 0) dw::kick(m, x0 + .022f, x1 - .022f, zf + .012f, zf + .012f + s.kick, 0, l, -sd); if (l == 0) for (int i = 0; i < s.hinges; i++) dw::hinge(m, s.leaves == 2 ? (q ? x1 : x0) : (s.hand > 0 ? x1 : x0), i == 0 ? .26f : i == s.hinges - 1 ? H - .20f : mixf(.26f, H - .20f, float(i) / (s.hinges - 1)), -.0015f, .115f); }
        else if (l == 0 && s.slide) dw::lock(m, xh, zf + .10f, 0);
        for (size_t i = w0; i < m.v.size(); i++) if (s.black && dw::worn(m.v[i])) { Vtx& v = m.v[i]; const float b2 = 1 - v.c[2] / 120.f; v.mat = M_PAINT; v.ex[3] = 232; v.c[0] = v.c[1] = uint8_t(22 + 10 * b2); v.c[2] = uint8_t(23 + 10 * b2); } if (!s.black) dk::steelOf(m, w0);
        if (l == 0) { m.tint = {20, 20, 21}; m.box({x0 + .004f, T * .35f, s.saddle ? .0110f : .001f}, {x1 - .004f, T * .62f, zf + .003f}, M_RUBBER, 16 | 32); if (!flush || s.closer) { if (!flush) inside(m, s, x0, x1, sd, T); } }      // the sweep on the saddle
    }
    if (l < 2 && s.leaves == 2) { k.t = {24, 24, 25}; if (flush) k.upright(0, zf, H - .004f, {{-.020f, T}, {-.020f, -.0006f}, {.020f, -.0006f}, {.020f, T}}); else k.upright(0, zf, H - .004f, {{-.003f, .006f, 120}, {.003f, .006f}}); if (flush) for (size_t i = m.v.size(); i-- > vv;) { if (m.v[i].c[0] != 24 || m.v[i].c[2] != 25) break; m.v[i].c[0] = s.tint.r; m.v[i].c[1] = s.tint.g; m.v[i].c[2] = s.tint.b; } }      // the brush in the slit; a pair of steel leaves has a strip of sheet over it
    if (l < 2 && flush) k.dark(X0, X1, 0, H, T + .001f);
    for (size_t i = vv; i < m.v.size(); i++) { Vtx& v = m.v[i]; if (v.mat == M_PAINT && v.ex[3] >= 240 && v.ex[3] <= 242) v.ex[3] = uint8_t(v.ex[3] - 8); }
    if (s.saddle && l < 2) { m.tint = {150, 150, 146}; const float a = X0 - (F > 0 ? .002f : 0), b = X1 + (F > 0 ? .002f : 0); const float Y[7][2] = {{-.066f, 0}, {-.063f, .004f}, {-.046f, .0095f}, {-.012f, .012f}, {T + .010f, .012f}, {T + .030f, .0095f}, {T + .044f, 0}}; for (int i = 0; i < 6; i++) m.quad({a, Y[i][0], Y[i][1]}, {b, Y[i][0], Y[i][1]}, {b, Y[i + 1][0], Y[i + 1][1]}, {a, Y[i + 1][0], Y[i + 1][1]}, M_ALU);
        if (l == 0) { m.tint = {66, 66, 66}; for (int i = 0; i < 5; i++) { const float y = -.040f + .008f * i, z = .0112f + .0006f * i; m.quad({a, y, z}, {b, y, z}, {b, y + .0025f, z + .0002f}, {a, y + .0025f, z + .0002f}, M_ALU); } } }
    m.tint = {};
}
int proto(World& w, const Spec& s, const std::function<void(MeshBuilder&, int)>& more) {
    if (const int id = w.proto(s.name); id >= 0) return id; Proto P; P.name = s.name; P.nlod = 3; P.dist[0] = 9; P.dist[1] = 38; P.dist[2] = 900; P.collide = true; P.radius = .5f * std::sqrt(s.w * s.w + (s.h + s.light) * (s.h + s.light)) + .9f;
    for (int l = 0; l < 3; l++) { MeshBuilder m; build(m, s, l); if (more) more(m, l); for (auto& v : m.v) v.u = v.v = 0; P.lod[l].v = std::move(m.v); P.lod[l].i = std::move(m.i); } return w.addProto(std::move(P));
}
void put(World& w, const Spec& s, vec3 p, float yaw, const std::function<void(MeshBuilder&, int)>& more) {
    const int id = proto(w, s, more); const float c = std::cos(yaw), n = std::sin(yaw), o = s.off(), yg = s.thick * .5f + .001f; w.put(id, {p.x - o * c, p.y - o * n, p.z}, yaw);
    auto pane = [&](dk::Fill k, float x0, float x1, float z0, float z1) { if (k == dk::HOLE) { clearPane(w, p, yaw, x0 + .010f, x1 - .010f, z0 + .010f, z1 - .010f, yg, s.glass); return; } if (k != dk::PANE && k != dk::DIMPANE) return; const float x = (x0 + x1) / 2; hallPane(w, {p.x + x * c - yg * n, p.y + x * n + yg * c, p.z + (z0 + z1) / 2}, yaw, (x1 - x0) / 2, (z1 - z0) / 2, s.seed); };
    for (int q = 0; q < s.leaves; q++) { const float W = s.w / s.leaves, x0 = -s.w / 2 + W * q; for (const dk::Row& r : s.rows) pane(r.k, x0 + s.stile + .002f, x0 + W - s.stile - .002f, r.z0, r.z1); }
    if (s.light > 0) { const float dx = s.w / s.lights; for (int i = 0; i < s.lights; i++) pane(s.lk, -s.w / 2 + dx * i + (i ? .02f : 0), -s.w / 2 + dx * (i + 1) - (i + 1 < s.lights ? .02f : 0), s.h + s.bar, s.h + s.bar + s.light); }
}
}  // namespace md
