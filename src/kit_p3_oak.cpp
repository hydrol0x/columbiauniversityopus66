// see kit_p3_oak.h
#include "kit_p3_oak.h"
namespace p3 {
using namespace tc;
namespace {
void mark(MeshBuilder& m, size_t v0, int part, int ao = 255) { for (size_t k = v0; k < m.v.size(); k++) { m.v[k].ex[3] = uint8_t(part); m.v[k].ex[2] = uint8_t(ao); } }
Tint shade(Tint t, float f) { const float r = clampf(t.r * f, 0, 255); return {uint8_t(r), uint8_t(clampf(uint8_t(r) * float(t.g) / std::max(1, int(t.r)) + .5f, 0, 255)), uint8_t(clampf(t.b * f, 0, 255))}; }      // keeps green to red as it is
float topAt(const Op& o, float x, int S) { auto h = headPts(o, S); x -= o.a; for (size_t i = 0; i + 1 < h.size(); i++) if (x <= h[i + 1].x) return mixf(h[i].y, h[i + 1].y, clampf((x - h[i].x) / std::max(1e-4f, h[i + 1].x - h[i].x), 0, 1)); return h.back().y; }
// a row of openings in a framed leaf: uprights between them, a bead that runs round each, and what lies in it
struct Row { float z0, z1; int n; bool glass, pointed; };
void row(MeshBuilder& m, dk::Kit& k, float a, float b, const Row& q, int l) {
    const float mw = .046f, cw = (b - a - mw * (q.n - 1)) / q.n; const int S = l == 0 ? 10 : 4; std::vector<Op> o; for (int i = 0; i < q.n; i++) { const float c = a + i * (cw + mw) + cw / 2, r = q.pointed ? cw * .42f : 0; o.push_back({c, q.z0, q.z1 - r, cw / 2, q.pointed ? 2 : 0, r}); }
    size_t v0 = m.v.size(); m.tint = k.t; wallS(m, a, b, q.z0, q.z1, o, k.mat, 0, S); mark(m, v0, dk::UP);
    for (auto& p : o) {
        const auto ol = outline(p, S); const float y = q.glass ? .0205f : .0150f; v0 = m.v.size(); m.tint = k.t;
        if (l == 0) { loft(m, ol, true, {{0, 0}, {.0015f, .0040f}, {.0052f, .0046f}, {.0092f, .0066f}, {.0122f, .0104f}, {.0135f, y}}, k.mat); mark(m, v0, dk::UP, 200); } else if (l == 1) { loft(m, ol, true, {{0, 0}, {.012f, y}}, k.mat); mark(m, v0, dk::UP, 200); }
        if (q.glass) continue;
        const float d = l ? .012f : .0135f, x0 = p.a - p.hw + d, x1 = p.a + p.hw - d, z0 = q.z0 + d, z1 = q.z1 - d;
        if (l == 0) k.rim(x0, x1, z0, z1, {{0, y, 140}, {.006f, y + .0005f, 170}, {.0066f, y - .0030f}, {.030f, .0062f, 230, dk::ARRIS}, {.0305f, .0040f}, {.032f, .0036f}}); const float e = l == 0 ? .032f : 0; k.face(x0 + e, x1 - e, z0 + e, z1 - e, l == 0 ? .0036f : l == 1 ? y : .004f, dk::UP, l == 0 ? 255 : 225);
    }
}
// strap hinge of wrought iron: a flat bar over most of the leaf, tapering, studs, and pairs of C-scrolls; s: the way it runs from the hinge
void strap(MeshBuilder& m, float x, float z, float len, float s, int l) {
    m.tint = {34, 33, 32}; const Mat I = M_IRON; auto bx = [&](float a, float b, float z0, float z1, float y) { m.box({std::min(a, b), -y, z0}, {std::max(a, b), 0, z1}, I, 8); };
    bx(x, x + s * len, z - .022f, z + .022f, .008f); if (l > 1) return; m.cyl({x - s * .004f, -.010f, z - .055f}, {x - s * .004f, -.010f, z + .055f}, .013f, .013f, l ? 6 : 12, I);
    for (int q = 0; q < 2; q++) { const float c = x + s * len * (q ? .93f : .30f), R = q ? .058f : .050f; for (float u : {-1.f, 1.f}) { std::vector<vec3> p; const int N = l ? 6 : 14; for (int k = 0; k <= N; k++) { const float t = float(k) / N, a = -.5f * PI + t * 1.62f * PI, r = R * (1 - .50f * t); p.push_back({c + (q ? -s : s) * (r * std::cos(a) - R * .1f), -.006f, z + u * (.022f + R + r * std::sin(a))}); } m.tube(p, .0075f, l ? 4 : 6, I); if (!l) m.sphere(p.back(), {.012f, .009f, .012f}, 6, I); } }
    if (!l) for (int k = 0; k < 6; k++) m.sphere({x + s * len * (.06f + .168f * k), -.009f, z}, {.011f, .008f, .011f}, 6, I);
}
void build(MeshBuilder& m, const Oak& s, int l) {
    dk::Kit k{m, l, M_WOOD, s.oak}; const int S = l == 0 ? 24 : l == 1 ? 12 : 6; const Op A{0, 0, s.zs, s.w / 2, s.k, s.r}; const float C = s.casing; size_t v0;
    // casing along jambs and arch, with its return to the stone
    { auto ol = outline(A, S); std::vector<vec2> p(ol.begin() + 1, ol.end()); p.push_back(ol[0]); m.tint = shade(s.oak, .90f); v0 = m.v.size(); loft(m, p, false, l == 0 ? std::vector<vec2>{{-.03f, .02f}, {-.03f, -.066f}, {.0f, -.070f}, {.012f, -.070f}, {.016f, -.058f}, {.030f, -.050f}, {.046f, -.054f}, {.054f, -.044f}, {.058f, -.030f}, {C - .010f, -.024f}, {C - .004f, -.012f}, {C, .004f}} : l == 1 ? std::vector<vec2>{{-.03f, .02f}, {-.03f, -.07f}, {.03f, -.055f}, {.058f, -.03f}, {C, .004f}} : std::vector<vec2>{{-.03f, -.06f}, {C, .004f}}, M_WOOD); mark(m, v0, dk::UP, 235); }
    const float ri = s.r * (1 - 2 * C / s.w); const Op I{0, 0, s.zs, s.w / 2 - C, s.k, ri}; const bool arched = s.lh <= 0; const float X = arched ? I.hw : s.lw / 2, gap = l > 1 ? 0 : .003f; const float zt = s.zs + ri; const bool over = !arched && s.lh < zt - .12f;      // room for a head over the leaves
    // boards between casing and leaves, up to the transom
    if (!arched && I.hw > X + .004f) for (int e = -1; e <= 1; e += 2) k.face(std::min(e * X, e * I.hw), std::max(e * X, e * I.hw), 0, std::min(s.lh, s.zs), 0, dk::UP, 225);
    if (over) {
        // transom: a moulded beam
        const float b0 = s.lh, b1 = s.lh + .15f, hx = I.hw + .01f; if (l < 2) k.level(-hx, hx, b0, {{0, .02f, 120}, {.001f, -.030f}, {.012f, -.034f}, {.040f, -.034f, 255, dk::ARRIS}, {.044f, -.028f}, {.090f, -.028f}, {.096f, -.040f}, {.118f, -.052f}, {.130f, -.052f, 255, dk::ARRIS}, {.134f, -.046f}, {.150f, .012f}}); else k.face(-hx, hx, b0, b1, -.034f, dk::LIE);
        for (int e = -1; e <= 1; e += 2) if (l < 2) k.face(e * hx - .001f, e * hx + .001f, b0, b1, -.02f, dk::UP);
        // head: a sunk field, uprights, and cusped arches between them
        std::vector<vec2> f; { const int N = 32 / (l + 1); const float hw = I.hw; std::vector<vec2> up; for (int i = 0; i <= N; i++) { const float x = -hw + 2 * hw * i / N, z = std::max(b1, topAt(I, x, S)); up.push_back({x, z}); } f.push_back({-hw, b1}); f.push_back({hw, b1}); for (size_t i = up.size(); i-- > 0;) if (up[i].y > b1 + .002f) f.push_back(up[i]); }
        if (!s.glazed) { v0 = m.v.size(); m.tint = shade(s.oak, .72f); fill(m, f, .030f, M_WOOD); mark(m, v0, dk::UP, 200); }
        const int n = std::max(1, s.head); const float dx = 2 * I.hw / n; m.tint = s.oak; for (int i = 0; i < n; i++) { const float c = -I.hw + dx * (i + .5f), q = dx / 2, zc = std::min(topAt(I, c - q * .8f, S), topAt(I, c + q * .8f, S)); v0 = m.v.size();
            if (i) { const float x = c - q, t = topAt(I, x, S); if (t > b1 + .02f) m.box({x - .017f, -.012f, b1}, {x + .017f, .030f, t}, M_WOOD, 8 | 16 | 32); }
            const float zh = zc - q * 1.05f; if (zh > b1 + .02f && s.head > 1 && l < 2) { rib(m, {{c - q, zh - q * .1f}, {c - q * .86f, zh + q * .42f}, {c - q * .45f, zh + q * .82f}, {c, zh + q * 1.10f}, {c + q * .45f, zh + q * .82f}, {c + q * .86f, zh + q * .42f}, {c + q, zh - q * .1f}}, .013f, -.006f, .030f, M_WOOD, true); if (l == 0) for (int e = -1; e <= 1; e += 2) rib(m, {{c + e * q * .93f, zh + q * .10f}, {c + e * q * .52f, zh + q * .26f}, {c + e * q * .56f, zh + q * .66f}}, .008f, 0, .030f, M_WOOD, true);
                // the triangles over the little arches are solid
                const float zz = topAt(I, c, S); if (zz > zh + q * 1.1f) { std::vector<vec2> g{{c - q, zh}, {c - q * .45f, zh + q * .82f}, {c, zh + q * 1.10f}, {c + q * .45f, zh + q * .82f}, {c + q, zh}, {c + q, std::max(zh + .01f, topAt(I, c + q, S))}, {c, zz}, {c - q, std::max(zh + .01f, topAt(I, c - q, S))}}; m.tint = shade(s.oak, .9f); fill(m, g, .012f, M_WOOD); m.tint = s.oak; } }
            mark(m, v0, dk::UP, 235); }
    }
    // the leaves
    const float H = arched ? s.zs : s.lh, zf = l > 1 ? 0 : .014f; const float brass = s.iron ? 0.f : 1.f;
    for (int q = 0; q < s.leaves; q++) {
        const bool two = s.leaves == 2; const float sd = q ? 1.f : -1.f, x0 = two ? (q ? gap / 2 : -X + gap) : -X + gap, x1 = two ? (q ? X - gap : -gap / 2) : X - gap, P = std::min(.115f, (x1 - x0) * .13f), a = x0 + P, b = x1 - P, z0 = zf, z1 = H - gap, e = l ? 0.f : .0022f; k.t = s.oak;
        if (arched) { if (l < 2) { v0 = m.v.size(); m.tint = shade(s.oak, .6f); const float xm = q ? x0 : x1; if (two) m.quad({xm, .03f, z0}, {xm, 0, z0}, {xm, 0, H}, {xm, .03f, H}, M_WOOD); mark(m, v0, dk::UP, 120); } } else if (l == 0) k.rim(x0, x1, z0, z1, {{0, .030f, 120}, {0, .0022f, 255, dk::ARRIS}, {.0008f, .0006f, 255, dk::ARRIS}, {.0022f, 0}}); else if (l == 1) k.rim(x0, x1, z0, z1, {{0, .022f, 170}, {0, 0}});
        if (arched) {      // a leaf with half of the arch for its head: a tall light, or panels, between stiles that follow it
            auto top = [&](float x) { return topAt(I, x, S) - gap; }; std::vector<float> br; for (auto& v : headPts(I, S)) br.push_back(v.x); const float xo = q ? x1 : x0, zo = std::min(top(a), top(b)) - .13f, cw = b - a; std::vector<Op> o{{(a + b) / 2, z0 + .24f, .74f, cw / 2, 0, 0}, {(a + b) / 2, .87f, zo - cw * .42f, cw / 2, 3, cw * .42f}}; (void)xo; if (s.leaf == PANELS) o[1].k = 2;
            // cut into two storeys of wall, since a wall has one opening above another only in rows
            v0 = m.v.size(); m.tint = s.oak; wallS(m, x0, x1, z0, .805f, {o[0]}, M_WOOD, 0, S); std::vector<Op> hi{o[1]}; if (s.leaf == TALL) { const float mw = .045f, h2 = (cw - mw) / 4; hi = {{a + h2, .87f, zo - h2 * 1.5f, h2, 3, h2 * 1.5f}, {b - h2, .87f, zo - h2 * 1.5f, h2, 3, h2 * 1.5f}}; } wallTo(m, x0, x1, .805f, top, br, hi, M_WOOD, 0, S); o.resize(1); for (auto& p : hi) o.push_back(p); mark(m, v0, dk::UP);
            for (int i = 0; i < int(o.size()); i++) { const auto ol = outline(o[size_t(i)], S); const bool glass = i && s.leaf == TALL; const float y = glass ? .0205f : .015f; v0 = m.v.size(); if (l < 2) loft(m, ol, true, l ? std::vector<vec2>{{0, 0}, {.014f, y}} : std::vector<vec2>{{0, 0}, {.0015f, .0040f}, {.0060f, .0046f}, {.0110f, .0070f}, {.0145f, .0110f}, {.016f, y}}, M_WOOD); if (!glass) { m.tint = shade(s.oak, .92f); fill(m, l < 2 ? offs(ol, true, .012f) : ol, l < 2 ? y : .002f, M_WOOD); m.tint = s.oak; } mark(m, v0, dk::UP, 205); }
        }
        const float free = two ? (q ? x0 : x1) : x1, hung = two ? (q ? x1 : x0) : x0, in = two ? sd : -1.f;      // edge that opens, edge that hangs, and the way from the one to the other
        if (arched) { if (l == 0) { v0 = m.v.size(); m.tint = {9, 9, 9}; loft(m, [&] { auto hd = headPts(I, S); return hd; }(), false, {{-.006f, .020f}, {.006f, .020f}}, M_DARK); mark(m, v0, 0, 60); } }
        else if (s.leaf == STRAP) {      // boards with a V in every joint
            const int n = l > 1 ? 1 : 7; const float dx = (x1 - x0 - 2 * e) / n; const float wx = (x0 + x1) / 2, ww = .135f, wz = 1.52f, wh = .185f; for (int i = 0; i < n; i++) { const float u = x0 + e + dx * i, v = u + dx, g = l || n == 1 ? 0 : .0042f; k.t = shade(s.oak, .93f + .035f * float((i * 5 + q * 3) % 5)); auto pc = [&](float za, float zb) { if (zb > za) k.face(u + (i ? g : 0), v - (i + 1 < n ? g : 0), za, zb, 0, dk::UP); }; if (v > wx - ww && u < wx + ww && l < 2) { pc(z0 + e, wz - wh); pc(wz + wh, z1 - e); if (u < wx - ww) k.face(u + g, wx - ww, wz - wh, wz + wh, 0, dk::UP); if (v > wx + ww) k.face(wx + ww, v - g, wz - wh, wz + wh, 0, dk::UP); } else pc(z0 + e, z1 - e); if (i && g > 0) for (int side = 0; side < 2; side++) { v0 = m.v.size(); m.tint = shade(s.oak, .55f); const float xa = side ? u : u - g, xb = side ? u + g : u; auto seg = [&](float za, float zb) { m.quad({xa, side ? .0065f : 0, za}, {xb, side ? 0 : .0065f, za}, {xb, side ? 0 : .0065f, zb}, {xa, side ? .0065f : 0, zb}, M_WOOD); }; if (u > wx - ww && u < wx + ww) { seg(z0 + e, wz - wh); seg(wz + wh, z1 - e); } else seg(z0 + e, z1 - e); mark(m, v0, dk::UP, 120); } }
            k.t = s.oak; if (l < 2) { k.rim(wx - ww - .030f, wx + ww + .030f, wz - wh - .030f, wz + wh + .030f, {{0, 0}, {.002f, -.016f}, {.012f, -.020f, 255, dk::ARRIS}, {.030f, -.008f}, {.031f, .0205f, 170}}); m.box({wx - ww - .05f, -.034f, wz - wh - .052f}, {wx + ww + .05f, 0, wz - wh - .028f}, M_WOOD, 8); m.tint = {44, 44, 44}; for (int i = 1; i < 2; i++) m.box({wx - .004f, .012f, wz - wh}, {wx + .004f, .020f, wz + wh}, M_PAINT, 8 | 48); for (int i = 1; i < 3; i++) { const float z = wz - wh + 2 * wh * i / 3; m.box({wx - ww, .012f, z - .004f}, {wx + ww, .020f, z + .004f}, M_PAINT, 11); } }
            for (float z : {.42f, 1.13f, H - .26f}) strap(m, hung, z, (x1 - x0) * .90f, -sd * (two ? 1.f : -1.f), l);
        } else {
            const float f0 = z0 + .20f; std::vector<Row> R; if (s.leaf == LIGHTS) R = {{f0 + .08f, H * .485f, 3, false, false}, {H * .485f + .085f, H * .60f, 3, false, false}, {H * .60f + .085f, H - .16f, 3, true, true}}; else if (s.leaf == TALL) R = {{f0 + .05f, .74f, 1, false, false}, {.86f, H - .14f, 1, true, true}}; else if (s.leaf == SQUARES) { const int n = 4; const float g = (H - .16f - f0) / n; for (int i = 0; i < n; i++) R.push_back({f0 + g * i + .02f, f0 + g * (i + 1) - .15f, 2, false, false}); } else if (s.leaf == GRID) { const int n = 6; const float g = (H - .13f - f0) / n; for (int i = 0; i < n; i++) R.push_back({f0 + g * i, f0 + g * (i + 1) - .046f, 3, true, false}); } else R = {{f0 + .05f, H * .46f, 2, false, false}, {H * .46f + .10f, H - .15f, 2, false, false}};
            k.face(x0 + e, a, z0 + e, z1 - e, 0, dk::UP); k.face(b, x1 - e, z0 + e, z1 - e, 0, dk::UP); float z = z0 + e; for (auto& r : R) { k.face(a, b, z, r.z0, 0, dk::LIE); if (l == 0) for (float x : {a, b}) { k.t = shade(s.oak, .5f); k.face(x - .0006f, x + .0006f, z, r.z0, -.0003f, dk::UP, 150); k.t = s.oak; } row(m, k, a, b, r, l); z = r.z1; } k.face(a, b, z, z1 - e, 0, dk::LIE);
        }
        // what is handled, trodden on and hung
        const size_t w0 = m.v.size(); if (l < 2) { const float xh = free + in * std::min(P * .5f + .012f, .07f); if (brass > 0) { dw::push(m, xh, .036f, .94f, 1.36f, 0, l); dw::pull(m, xh, 1.02f, 1.27f, -.003f, l, .0105f, .055f); if (!l) dw::lock(m, xh, 1.425f, 0); } else if (!two || q) { m.tint = {36, 35, 34}; m.box({xh - .04f, -.006f, .90f}, {xh + .04f, 0, 1.20f}, M_IRON, 8); std::vector<vec3> p; for (int i = 0; i <= 12; i++) { const float t = 2 * PI * i / 12; p.push_back({xh + .052f * std::sin(t), -.022f - .008f * (1 - std::cos(t)), 1.045f + .058f * std::cos(t)}); } m.tube(p, .0085f, l ? 4 : 8, M_IRON); m.sphere({xh, -.014f, 1.11f}, {.017f, .015f, .017f}, 8, M_IRON); if (!l) dw::lock(m, xh, .95f, -.006f, .012f); }
            if (s.leaf != STRAP) { dw::kick(m, x0 + .015f, x1 - .015f, zf + .010f, zf + .19f, 0, l, -sd); if (l == 0) for (float z : {.27f, H * .5f, H - .25f}) dw::hinge(m, hung, z, -.0015f, .115f); } }
        for (size_t i = w0; i < m.v.size(); i++) if (Vtx& v = m.v[i]; dw::worn(v)) v.c[2] = uint8_t(v.c[2] * .5f);
    }
    if (l < 2) { k.dark(-.02f, .02f, 0, H, .0195f); k.dark(-X, X, 0, zf + .02f, .0215f); if (!arched) k.dark(-X, X, H - .02f, H + .02f, .0215f); for (float x : {-X, X}) k.dark(x - .012f, x + .012f, 0, H, .0215f); }
    if (l == 0 && s.leaves == 2) { k.t = s.oak; k.upright(.0065f, zf + .012f, arched ? zt - .03f : H - .006f, {{-.019f, .0002f, 200}, {-.019f, -.0060f}, {-.0155f, -.0100f}, {-.008f, -.0118f}, {.008f, -.0118f}, {.0155f, -.0100f}, {.019f, -.0060f}, {.019f, .0002f}}); }
    if (l < 2) { m.tint = dw::tone(.40f); const float Y[6][2] = {{-.080f, 0}, {-.076f, .005f}, {-.050f, .011f}, {.030f, .0125f}, {.05f, .010f}, {.06f, 0}}; for (int i = 0; i < 5; i++) m.quad({-I.hw, Y[i][0], Y[i][1]}, {I.hw, Y[i][0], Y[i][1]}, {I.hw, Y[i + 1][0], Y[i + 1][1]}, {-I.hw, Y[i + 1][0], Y[i + 1][1]}, M_BRONZE); }      // saddle
}
}  // namespace
void oak(World& w, const Oak& s, vec3 p, float yaw) {
    int id = w.proto(s.name); if (id < 0) { Proto P; P.name = s.name; P.nlod = 3; P.dist[0] = 13; P.dist[1] = 45; P.dist[2] = 900; P.collide = true; P.radius = s.zs + s.r + s.w * .5f; for (int l = 0; l < 3; l++) { MeshBuilder m; build(m, s, l); for (auto& v : m.v) v.u = v.v = 0; P.lod[l].v = std::move(m.v); P.lod[l].i = std::move(m.i); } id = w.addProto(std::move(P)); }
    w.put(id, p, yaw); const float c = std::cos(yaw), n = std::sin(yaw); auto pane = [&](float x0, float x1, float z0, float z1, float y) { const float x = (x0 + x1) / 2; hallPane(w, {p.x + x * c - y * n, p.y + x * n + y * c, p.z + (z0 + z1) / 2}, yaw, (x1 - x0) / 2, (z1 - z0) / 2, s.seed); };
    for (int q = 0; q < s.leaves; q++) { const bool arched = s.lh <= 0; const float LW = arched ? s.w - 2 * s.casing : s.lw, W = LW / s.leaves, x0 = -LW / 2 + W * q, P = std::min(.115f, W * .13f), a = x0 + P, b = x0 + W - P, H = s.lh; if (arched) { if (s.leaf == TALL) { const float C = s.casing, hw = s.w / 2 - C; const Op I{0, 0, s.zs, hw, s.k, s.r * (1 - 2 * C / s.w)}; pane(a, b, .87f, std::min(topAt(I, a, 24), topAt(I, b, 24)) - .133f, .0218f); } } else if (s.leaf == LIGHTS) pane(a, b, H * .60f + .085f, H - .16f, .0218f); else if (s.leaf == TALL) pane(a, b, .86f, H - .14f, .0218f); else if (s.leaf == GRID) pane(a, b, .214f, H - .17f, .0218f); else if (s.leaf == STRAP) pane(x0 + W / 2 - .135f, x0 + W / 2 + .135f, 1.335f, 1.705f, .0218f); }
    if (s.glazed && s.lh > 0 && s.lh < s.zs + s.r - .3f) { const float b1 = s.lh + .15f, C = s.casing, hw = s.w / 2 - C, r = s.r * (1 - 2 * C / s.w); const Op I{0, 0, s.zs, hw, s.k, r}; const int N = std::max(3, s.head); for (int i = 0; i < N; i++) { const float u = -hw + 2 * hw * i / N, v = u + 2 * hw / N, t = std::max(topAt(I, u, 24), topAt(I, v, 24)); if (t > b1 + .05f) pane(u, v, b1, std::min(t, s.zs + r), .031f); } }      // behind the tracery; the corners that stand over the arch lie in the stone
}
}  // namespace p3
