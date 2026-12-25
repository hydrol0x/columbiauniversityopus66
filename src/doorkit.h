// One well made door, from which the entrances of the campus take their leaves: stiles and rails with an arris, mouldings mitred round every pane and panel, bars with a section, a rebated meeting stile under an
// astragal, a frame with its stop, a saddle on the floor, hinges and the brass of doorware.h. A door is an instanced part with three levels, so it costs next to nothing from across a lawn.
// It stands in its own frame: x across, z up from the floor, the street on the side of -y, y = 0 the face of the leaves. The origin lies on the floor where the leaves meet, or at the lock edge of a single leaf:
// shaders/doors.glsl finds the place of the hands and the splashes of the mop from there. ex[3] tells it what a face is: UP a member that stands, LIE one that lies, ARRIS an edge, which wears first.
#pragma once
#include "doorware.h"
#include "rooms.h"
namespace dk {
enum : uint8_t { UP = 240, LIE = 241, ARRIS = 242 };
enum Fill { PANE /* a hall behind it, rooms.cpp */, DIMPANE /* the same, dark by day */, HOLE /* the builder has a room of his own there */, RAISED, SUNK };
enum Ware { NONE, PULL /* plate, pull and cylinder */, PLATE /* plate alone */, LEVER, RAIL /* a bar across */, LONG /* a long upright bar */ };
struct Row { float z0, z1; Fill k = PANE; int nx = 1, nz = 1, cols = 1; };      // clear openings from the foot up, heights over the floor
struct Spec {
    std::string name; float w = 1.8f, h = 2.3f; int leaves = 2, hand = 1 /* a single leaf: +1 its hinges are at +x */; std::vector<Row> rows /* none: a flush leaf */; float stile = .115f, frame = .07f /* how broad, 0: none */, fy = .035f /* how far it stands out before the leaves */, fd = .10f /* and back */;
    float light = 0 /* a fixed light over a rail of the frame */, bar = .09f; int lights = 1; Fill lk = PANE; Mat mat = M_PAINT; Tint tint{40, 38, 37}, trim{0, 0, 0} /* 0: the frame as the leaves */; Ware ware = PULL; bool steel = false, foot = true /* the saddle */, astragal = true; float kick = 0; int hinges = 3; float hz = 1.10f /* the hand */, seed = .31f, polish = .50f /* 0: brass as hands and shoes leave it, 1: rubbed bright every morning */;
    float off() const { return leaves == 2 ? 0 : hand * w / 2; }      // from the middle of the opening to the origin, against x
};
struct Pt { float o, y; uint8_t ao = 255, part = 0; };      // o: inwards from the rectangle, y: depth; ao and part belong to the face that begins here
struct Kit {
    MeshBuilder& m; int l; Mat mat; Tint t;
    void mark(size_t v0, int part, int ao = 255) { for (size_t k = v0; k < m.v.size(); k++) { m.v[k].ex[3] = uint8_t(part); m.v[k].ex[2] = uint8_t(ao); } }
    void face(float x0, float x1, float z0, float z1, float y, int part, int ao = 255) { if (x1 - x0 < 1e-4f || z1 - z0 < 1e-4f) return; const size_t v0 = m.v.size(); m.tint = t; m.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, mat); mark(v0, part, ao); }
    void dark(float x0, float x1, float z0, float z1, float y) { const size_t v0 = m.v.size(); m.tint = {9, 9, 9}; m.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, M_DARK); mark(v0, 0, 60); }
    // a strip between two lines with its own normals at either
    void strip(vec3 a, vec3 b, vec3 c, vec3 d, vec3 na, vec3 nb, int part, int ao) { const size_t v0 = m.v.size(); m.tint = t; const uint32_t i0 = m.vert(a, na, 0, 0, mat), i1 = m.vert(b, na, 0, 0, mat), i2 = m.vert(c, nb, 0, 0, mat), i3 = m.vert(d, nb, 0, 0, mat); m.i.insert(m.i.end(), {i0, i1, i2, i0, i2, i3}); mark(v0, part, ao); }
    static std::vector<std::pair<vec2, vec2>> normals(const std::vector<Pt>& p) {      // of every face at its two ends: soft where the profile bends gently
        std::vector<vec2> f; for (size_t k = 0; k + 1 < p.size(); k++) f.push_back(normalize(vec2{p[k + 1].y - p[k].y, -(p[k + 1].o - p[k].o)})); std::vector<std::pair<vec2, vec2>> r;
        for (size_t k = 0; k < f.size(); k++) { vec2 a = f[k], b = f[k]; if (k && dot(f[k - 1], f[k]) > .55f) a = normalize(f[k - 1] + f[k]); if (k + 1 < f.size() && dot(f[k + 1], f[k]) > .55f) b = normalize(f[k + 1] + f[k]); r.push_back({a, b}); } return r;
    }
    // a profile carried round a rectangle with mitred corners. sides: 1 left 2 right 4 foot 8 head
    void rim(float x0, float x1, float z0, float z1, const std::vector<Pt>& p, int sides = 15) {
        const auto n = normals(p); auto X0 = [&](float o) { return x0 + (sides & 1 ? o : 0); }; auto X1 = [&](float o) { return x1 - (sides & 2 ? o : 0); }; auto Z0 = [&](float o) { return z0 + (sides & 4 ? o : 0); }; auto Z1 = [&](float o) { return z1 - (sides & 8 ? o : 0); };
        for (size_t k = 0; k + 1 < p.size(); k++) { const Pt a = p[k], b = p[k + 1]; const vec2 u = n[k].first, v = n[k].second; const int up = a.part ? a.part : UP, li = a.part ? a.part : LIE;
            if (sides & 4) strip({X0(a.o), a.y, Z0(a.o)}, {X1(a.o), a.y, Z0(a.o)}, {X1(b.o), b.y, Z0(b.o)}, {X0(b.o), b.y, Z0(b.o)}, {0, u.y, u.x}, {0, v.y, v.x}, li, a.ao);
            if (sides & 8) strip({X1(a.o), a.y, Z1(a.o)}, {X0(a.o), a.y, Z1(a.o)}, {X0(b.o), b.y, Z1(b.o)}, {X1(b.o), b.y, Z1(b.o)}, {0, u.y, -u.x}, {0, v.y, -v.x}, li, a.ao);
            if (sides & 1) strip({X0(a.o), a.y, Z1(a.o)}, {X0(a.o), a.y, Z0(a.o)}, {X0(b.o), b.y, Z0(b.o)}, {X0(b.o), b.y, Z1(b.o)}, {u.x, u.y, 0}, {v.x, v.y, 0}, up, a.ao);
            if (sides & 2) strip({X1(a.o), a.y, Z0(a.o)}, {X1(a.o), a.y, Z1(a.o)}, {X1(b.o), b.y, Z1(b.o)}, {X1(b.o), b.y, Z0(b.o)}, {-u.x, u.y, 0}, {-v.x, v.y, 0}, up, a.ao); }
    }
    // a section run straight: along z at x, or along x at z. Its points go from left to right (upright) or from below upwards
    void upright(float x, float z0, float z1, const std::vector<Pt>& p) { const auto n = normals(p); for (size_t k = 0; k + 1 < p.size(); k++) { const Pt a = p[k], b = p[k + 1]; const vec2 u = n[k].first, v = n[k].second; strip({x + a.o, a.y, z1}, {x + a.o, a.y, z0}, {x + b.o, b.y, z0}, {x + b.o, b.y, z1}, {u.x, u.y, 0}, {v.x, v.y, 0}, a.part ? a.part : UP, a.ao); } }
    void level(float x0, float x1, float z, const std::vector<Pt>& p, float back = 0) { const auto n = normals(p); for (size_t k = 0; k + 1 < p.size(); k++) { const Pt a = p[k], b = p[k + 1]; const vec2 u = n[k].first, v = n[k].second; strip({x0, a.y + back, z + a.o}, {x1, a.y + back, z + a.o}, {x1, b.y + back, z + b.o}, {x0, b.y + back, z + b.o}, {0, u.y, u.x}, {0, v.y, v.x}, a.part ? a.part : LIE, a.ao); } }
    std::vector<Pt> barSection(float h = .012f) const { if (l > 1) return {{-h, -.0004f}, {h, -.0004f}}; if (l) return {{-h, .020f, 190}, {-h * .42f, .004f}, {h * .42f, .004f}, {h, .020f}}; return {{-h, .0205f, 170}, {-h * .96f, .0135f}, {-h * .72f, .0085f}, {-h * .42f, .0060f, 255, ARRIS}, {-h * .36f, .0042f}, {h * .36f, .0042f, 255, ARRIS}, {h * .42f, .0060f}, {h * .72f, .0085f}, {h * .96f, .0135f, 170}, {h, .0205f}}; }
    // the moulding round a pane, and its bars
    void glazed(float a, float c, float z0, float z1, int nx, int nz) {
        if (l == 0) rim(a, c, z0, z1, {{0, 0, 255, ARRIS}, {.0012f, .0012f}, {.0015f, .0042f, 210}, {.0050f, .0046f}, {.0078f, .0062f}, {.0102f, .0092f}, {.0114f, .0135f, 170}, {.0118f, .0205f}}); else if (l == 1) rim(a, c, z0, z1, {{0, 0, 225}, {.011f, .0205f}});
        if (l == 0) { const Tint q = t; const Mat f = mat; t = {20, 20, 20}; mat = M_PAINT; rim(a + .0118f, c - .0118f, z0 + .0118f, z1 - .0118f, {{0, .0204f, 120}, {.0024f, .0212f, 90}, {.0032f, .0226f}}); t = q; mat = f; for (int e = 0; e < 4; e++) { const float A = a - .02f, B = c + .02f, Z0 = z0 - .02f, Z1 = z1 + .02f, g = .031f; dark(e == 1 ? B - g : A, e == 0 ? A + g : B, e == 3 ? Z1 - g : Z0, e == 2 ? Z0 + g : Z1, .0216f); } }      // behind it all a dark rebate, so that no light stands in the joints. The line of putty or rubber on the glass
        const auto s = barSection(); for (int k = 1; k < nx; k++) upright(mixf(a, c, float(k) / nx), z0 + (l ? 0 : .010f), z1 - (l ? 0 : .010f), s); for (int k = 1; k < nz; k++) level(a + (l ? 0 : .010f), c - (l ? 0 : .010f), mixf(z0, z1, float(k) / nz), s, l > 1 ? .0002f : .0005f);
    }
    void panel(float a, float c, float z0, float z1, bool raised) {
        if (l > 1) { face(a, c, z0, z1, 0, UP, 235); return; }
        if (l == 1) { if (raised) { rim(a, c, z0, z1, {{0, 0, 190}, {.014f, .0145f, 190}, {.020f, .0125f}, {.055f, .003f}}); face(a + .055f, c - .055f, z0 + .055f, z1 - .055f, .003f, UP); } else { rim(a, c, z0, z1, {{0, 0, 190}, {.014f, .013f}}); face(a + .014f, c - .014f, z0 + .014f, z1 - .014f, .013f, UP, 240); } return; }
        std::vector<Pt> s{{0, 0, 255, ARRIS}, {.0012f, .0012f}, {.0015f, .0040f, 200}, {.0050f, .0044f}, {.0090f, .0062f}, {.0122f, .0100f, 180}, {.0135f, .0145f, 130}, {.0200f, .0150f, 150}}; float o = .0200f, y = .0150f;
        if (raised) { const float w = std::min(.050f, .22f * std::min(c - a, z1 - z0)); for (Pt q : {Pt{.0206f, .0118f}, Pt{.0206f + w, .0062f, 230, ARRIS}, Pt{.0212f + w, .0034f}, Pt{.0230f + w, .0030f}}) s.push_back(q); o = .0230f + w; y = .0030f; } else s.back().ao = 200; rim(a, c, z0, z1, s); face(a + o, c - o, z0 + o, z1 - o, y, UP, raised ? 255 : 225);
    }
};
inline void steelOf(MeshBuilder& m, size_t v0) { for (size_t k = v0; k < m.v.size(); k++) { Vtx& v = m.v[k]; if (!dw::worn(v)) continue; const float b = 1 - v.c[2] / 120.f; v.mat = M_ALU; v.ex[3] = 243; v.c[0] = uint8_t(150 + 46 * b); v.c[1] = uint8_t(151 + 46 * b); v.c[2] = uint8_t(152 + 46 * b); } }
// lever on a long plate with its cylinder over it; s: which way the lever points
inline void lever(MeshBuilder& m, float x, float z, float s, int l) {
    if (l) { m.tint = dw::tone(.5f); m.box({x - .024f, -.004f, z - .12f}, {x + .024f, 0, z + .13f}, M_BRONZE, 8); m.box({std::min(x, x + s * .12f), -.058f, z - .009f}, {std::max(x, x + s * .12f), -.044f, z + .009f}, M_BRONZE); return; }
    dw::plate(m, x - .024f, x + .024f, z - .12f, z + .13f, 0, .0045f, 3, 7, [&](float, float q) { const float v = (q - z) / .06f; return .15f + .6f * std::exp(-v * v); }); dw::screws(m, {{x, z - .108f}, {x, z + .118f}}, -.0045f); const size_t v0 = m.v.size(); m.tint = dw::tone(.5f); m.cyl({x, -.004f, z}, {x, -.012f, z}, .0165f, .0150f, 18, M_BRONZE);
    std::vector<vec3> p{{x, -.010f, z}, {x, -.036f, z}, {x + s * .004f, -.047f, z}, {x + s * .014f, -.053f, z}}; for (int k = 1; k <= 6; k++) p.push_back({x + s * (.014f + .105f * k / 6), -.053f + .006f * (k / 6.f) * (k / 6.f), z - .003f * std::sin(PI * k / 6)}); m.tube(p, .0088f, 12, M_BRONZE); m.sphere(p.back(), {.0088f, .0088f, .0088f}, 10, M_BRONZE); dw::paint(m, v0, [&](vec3 q) { return clampf(.20f + (q.x - x) * s / .12f, .20f, .72f); }); dw::lock(m, x, z + .075f, -.0045f, .0125f);
}
// the bar that is pushed or pulled, on two brackets
inline void across(MeshBuilder& m, float x0, float x1, float z, int l) {
    m.tint = dw::tone(.7f); if (l) { m.box({x0, -.068f, z - .012f}, {x1, -.048f, z + .012f}, M_BRONZE); return; } const size_t v0 = m.v.size(); m.cyl({x0 + .012f, -.058f, z}, {x1 - .012f, -.058f, z}, .0125f, .0125f, 14, M_BRONZE); for (float x : {x0 + .012f, x1 - .012f}) { const float e = x < (x0 + x1) / 2 ? -1.f : 1.f; m.sphere({x + e * .002f, -.058f, z}, {.0135f, .0135f, .0135f}, 10, M_BRONZE); m.cyl({x - e * .03f, 0, z}, {x - e * .03f, -.005f, z}, .022f, .021f, 18, M_BRONZE); m.cyl({x - e * .03f, -.005f, z}, {x - e * .03f, -.056f, z}, .0085f, .0085f, 10, M_BRONZE); }
    dw::paint(m, v0, [&](vec3 q) { const float u = (q.x - (x0 + x1) / 2) / (x1 - x0) * 2.2f; return clampf(-(q.y + .030f) / .03f, 0, 1) * (.35f + .65f * std::exp(-u * u)) + .08f; });
}
inline void build(MeshBuilder& m, const Spec& s, int l) {
    Kit k{m, l, s.mat, s.tint}; const Tint tr = s.trim.r + s.trim.g + s.trim.b ? s.trim : s.tint; const float c = s.off(), X0 = c - s.w / 2, X1 = c + s.w / 2, gap = l > 1 ? 0 : .003f, zf = l > 1 ? 0 : s.foot ? .015f : .008f, H = s.h, F = s.frame; const size_t v00 = m.v.size(); (void)v00;
    auto frame = [&](float x0, float x1, float z0, float z1, int sides) {      // round a leaf or a fixed light: front, a quirk and a small ovolo towards the opening, the reveal down to the stop, and the dark joint before it
        const float y = -s.fy; if (l > 1) { k.rim(x0, x1, z0, z1, {{0, y}, {F, y, 200}, {F, .0005f}}, sides); return; } if (l) { k.rim(x0, x1, z0, z1, {{0, y}, {F - .012f, y, 230}, {F, y + .012f, 200}, {F, .021f, 60}, {F + .012f, .021f}}, sides); return; }
        k.rim(x0, x1, z0, z1, {{.0025f, y}, {F - .0185f, y, 255, ARRIS}, {F - .0175f, y + .001f, 200}, {F - .0170f, y + .0040f, 200}, {F - .0130f, y + .0042f}, {F - .0070f, y + .0060f}, {F - .0030f, y + .0098f}, {F - .0010f, y + .0150f, 215}, {F, y + .0165f, 200}, {F, .0010f, 110}, {F, .021f, 40}, {F + .014f, .021f}}, sides);
    };
    if (F > 0) { k.t = tr; const float Z1 = H + F + (s.light > 0 ? s.light + s.bar : 0); if (l < 2) k.rim(X0 - F, X1 + F, 0, Z1, {{0, s.fd, 215}, {0, -s.fy + .0025f, 255, ARRIS}, {.0025f, -s.fy}}, 11); else k.rim(X0 - F, X1 + F, 0, Z1, {{0, s.fd}, {0, -s.fy}}, 11);
        if (s.light > 0) { const float zb = H, zl = H + s.bar; frame(X0 - F, X1 + F, zl - F, Z1, 11); { const float e = l ? 0.f : .0025f; const std::vector<Pt> q = l > 1 ? std::vector<Pt>{{0, .001f}, {0, -s.fy - .012f}, {s.bar, -s.fy - .012f}, {s.bar, .02f}} : std::vector<Pt>{{0, .021f, 120}, {0, -s.fy + .006f, 200}, {.006f, -s.fy}, {s.bar * .55f, -s.fy, 210}, {s.bar * .55f + e, -s.fy - .012f}, {s.bar * .72f, -s.fy - .020f}, {s.bar * .92f, -s.fy - .022f, 255, ARRIS}, {s.bar * .92f + e, -s.fy - .020f}, {s.bar, -s.fy + .004f}, {s.bar, .0205f}}; k.level(X0, X1, zb, q); }
            const float dx = s.w / s.lights; for (int i = 0; i < s.lights; i++) { const float a = X0 + dx * i + (i ? .018f : 0), b = X0 + dx * (i + 1) - (i + 1 < s.lights ? .018f : 0); k.glazed(a, b, zl, zl + s.light, 1, 1); if (i) k.upright(X0 + dx * i, zl, zl + s.light, l > 1 ? std::vector<Pt>{{-.018f, 0}, {.018f, 0}} : std::vector<Pt>{{-.018f, 0}, {-.0165f, -.006f}, {.0165f, -.006f}, {.018f, 0}}); }
            // the uprights of the leaves' own opening
            frame(X0 - F, X1 + F, 0, H + F, 3); if (l < 2) { Kit d{m, l, s.mat, tr}; d.face(X0, X1, H - .014f, H + .002f, .021f, LIE, 40); }
        } else frame(X0 - F, X1 + F, 0, H + F, 11); k.t = s.tint; }
    const float P = s.rows.empty() ? s.w / s.leaves / 2 : s.stile; for (int q = 0; q < s.leaves; q++) {
        const float sd = s.leaves == 2 ? (q ? 1.f : -1.f) : float(s.hand); const float x0 = s.leaves == 2 ? (q ? gap / 2 : X0 + gap) : X0 + gap, x1 = s.leaves == 2 ? (q ? X1 - gap : -gap / 2) : X1 - gap, z0 = zf, z1 = H - gap, e = l ? 0.f : .0022f; k.t = s.tint;
        if (l == 0) k.rim(x0, x1, z0, z1, {{0, .030f, 120}, {0, .0022f, 255, ARRIS}, {.0008f, .0006f, 255, ARRIS}, {.0022f, 0}}); else if (l == 1) k.rim(x0, x1, z0, z1, {{0, .022f, 170}, {0, 0}});
        k.face(x0 + e, x0 + P, z0 + e, z1 - e, 0, UP); k.face(x1 - P, x1 - e, z0 + e, z1 - e, 0, UP); const float a = x0 + P, b = x1 - P; float z = z0 + e; auto railTo = [&](float to) { if (b - a < .02f) return; k.face(a, b, z, to, 0, LIE); if (l == 0) for (float x : {a, b}) { const Tint was = k.t; k.t = {uint8_t(was.r * .62f), uint8_t(was.g * .62f), uint8_t(was.b * .62f)}; k.face(x - .0006f, x + .0006f, z, to, -.0003f, UP, 150); k.t = was; } };
        for (const Row& r : s.rows) { railTo(r.z0); const float mw = .085f, cw = (b - a - mw * (r.cols - 1)) / r.cols; for (int i = 0; i < r.cols; i++) { const float u = a + i * (cw + mw), v = u + cw; if (i) k.face(u - mw, u, r.z0, r.z1, 0, UP); if (r.k == RAISED || r.k == SUNK) k.panel(u, v, r.z0, r.z1, r.k == RAISED); else k.glazed(u, v, r.z0, r.z1, r.nx, r.nz); } z = r.z1; } railTo(z1 - e);
        const size_t w0 = m.v.size(); const float xl = s.leaves == 2 ? sd * gap / 2 : (s.hand > 0 ? x0 : x1), xh = xl + sd * (std::min(P * .5f, .068f) + (s.leaves == 2 && s.astragal ? .006f : 0)), hw = std::min(.036f, s.stile * .32f);
        if (l < 2) { if (s.ware == PULL) { dw::push(m, xh, hw, s.hz - .22f, s.hz + .22f, 0, l); dw::pull(m, xh, s.hz - .145f, s.hz + .145f, -.003f, l, .0105f, .060f); if (l == 0) dw::lock(m, xh, s.hz + .285f, 0); } else if (s.ware == PLATE) { dw::push(m, xh, hw * 1.15f, s.hz - .16f, s.hz + .16f, 0, l); if (l == 0) dw::lock(m, xh, s.hz + .23f, 0); } else if (s.ware == LEVER) { if (q == s.leaves - 1) lever(m, xh, s.hz - .06f, sd, l); }
            else if (s.ware == RAIL) across(m, x0 + .06f, x1 - .06f, s.hz - .06f, l); else if (s.ware == LONG) { dw::pull(m, xh, s.hz - .22f, s.hz + .22f, 0, l, .0125f, .066f); if (l == 0) dw::lock(m, xh, s.hz + .30f, 0); }
            if (s.kick > 0) dw::kick(m, x0 + .022f, x1 - .022f, zf + .012f, zf + .012f + s.kick, 0, l, -sd); if (l == 0) for (int i = 0; i < s.hinges; i++) dw::hinge(m, s.leaves == 2 ? (q ? x1 : x0) : (s.hand > 0 ? x1 : x0), i == 0 ? .26f : i == s.hinges - 1 ? H - .24f : mixf(.26f, H - .24f, float(i) / (s.hinges - 1)), -.0015f, .115f); }
        if (l < 2 && s.foot) { m.tint = s.steel ? Tint{150, 151, 152} : dw::tone(.22f); m.box({x0 + .001f, -.0035f, zf - .001f}, {x1 - .001f, .001f, zf + .011f}, s.steel ? M_ALU : M_BRONZE, 8); if (s.steel) for (size_t i = m.v.size() - 20; i < m.v.size(); i++) m.v[i].ex[3] = 243; }      // the shoe that wipes over the saddle
        if (s.steel) steelOf(m, w0); else for (size_t i = w0; i < m.v.size(); i++) if (Vtx& v = m.v[i]; dw::worn(v)) v.c[2] = uint8_t(v.c[2] * (1 - s.polish));
    }
    if (l < 2) { if (s.leaves == 2) k.dark(-.02f, .02f, 0, H, .0195f); k.dark(X0, X1, 0, zf + .02f, .0215f); if (F <= 0) { k.dark(X0 - .02f, X1 + .02f, H - .016f, H + .03f, .0215f); k.dark(X0 - .02f, X0 + .012f, 0, H, .0215f); k.dark(X1 - .012f, X1 + .02f, 0, H, .0215f); } }      // nothing shines through the joints: the leaves are rebated
    if (l == 0 && s.leaves == 2 && s.astragal) { const float r = .015f; k.t = s.tint; k.upright(.0065f, zf + .012f, H - .006f, {{-r, .0002f, 200}, {-r, -.0050f}, {-r * .82f, -.0078f}, {-r * .45f, -.0092f}, {r * .45f, -.0092f}, {r * .82f, -.0078f}, {r, -.0050f}, {r, .0002f}}); } else if (l == 1 && s.leaves == 2 && s.astragal) k.upright(.0065f, zf + .012f, H - .006f, {{-.015f, 0}, {-.011f, -.009f}, {.011f, -.009f}, {.015f, 0}});
    if (s.foot && l < 2) { const size_t v0 = m.v.size(); m.tint = s.steel ? Tint{150, 150, 148} : dw::tone(.45f); const Mat q = s.steel ? M_ALU : M_BRONZE; const float a = X0 - (F > 0 ? .002f : 0), b = X1 + (F > 0 ? .002f : 0); const float Y[7][2] = {{-.074f, 0}, {-.071f, .004f}, {-.050f, .010f}, {-.012f, .0125f}, {.030f, .0125f}, {.050f, .010f}, {.060f, 0}}; for (int i = 0; i < 6; i++) m.quad({a, Y[i][0], Y[i][1]}, {b, Y[i][0], Y[i][1]}, {b, Y[i + 1][0], Y[i + 1][1]}, {a, Y[i + 1][0], Y[i + 1][1]}, q);
        if (l == 0) { m.tint = s.steel ? Tint{70, 70, 70} : dw::tone(.05f); for (int i = 0; i < 4; i++) { const float y = -.044f + .009f * i, z = .0116f + .0009f * i; m.quad({a, y, z}, {b, y, z}, {b, y + .0022f, z + .0002f}, {a, y + .0022f, z + .0002f}, q); } } (void)v0; }
}
inline int proto(World& w, const Spec& s, const std::function<void(MeshBuilder&, int)>& more = {}) {
    if (const int id = w.proto(s.name); id >= 0) return id; Proto P; P.name = s.name; P.nlod = 3; P.dist[0] = 11; P.dist[1] = 42; P.dist[2] = 900; P.collide = true; P.radius = .5f * std::sqrt(s.w * s.w + (s.h + s.light) * (s.h + s.light)) + .9f;
    for (int l = 0; l < 3; l++) { MeshBuilder m; build(m, s, l); if (more) more(m, l); for (auto& v : m.v) v.u = v.v = 0; P.lod[l].v = std::move(m.v); P.lod[l].i = std::move(m.i); } return w.addProto(std::move(P));
}
// p: the floor in the middle of the opening, on the face of the leaves
inline void put(World& w, const Spec& s, vec3 p, float yaw, const std::function<void(MeshBuilder&, int)>& more = {}) {
    const int id = proto(w, s, more); const float c = std::cos(yaw), n = std::sin(yaw), o = s.off(); w.put(id, {p.x - o * c, p.y - o * n, p.z}, yaw);
    auto pane = [&](Fill k, float x0, float x1, float z0, float z1) { if (k != PANE && k != DIMPANE) return; const float x = (x0 + x1) / 2, y = .0218f; hallPane(w, {p.x + x * c - y * n, p.y + x * n + y * c, p.z + (z0 + z1) / 2}, yaw, (x1 - x0) / 2, (z1 - z0) / 2, s.seed); };
    for (int q = 0; q < s.leaves; q++) { const float W = s.w / s.leaves, x0 = -s.w / 2 + W * q, a = x0 + s.stile, b = x0 + W - s.stile; for (const Row& r : s.rows) { const float mw = .085f, cw = (b - a - mw * (r.cols - 1)) / r.cols; for (int i = 0; i < r.cols; i++) pane(r.k, a + i * (cw + mw), a + i * (cw + mw) + cw, r.z0, r.z1); } }
    if (s.light > 0) { const float dx = s.w / s.lights; for (int i = 0; i < s.lights; i++) pane(s.lk, -s.w / 2 + dx * i, -s.w / 2 + dx * (i + 1), s.h + s.bar, s.h + s.bar + s.light); }
}
}  // namespace dk
