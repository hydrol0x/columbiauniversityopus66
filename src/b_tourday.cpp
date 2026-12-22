// What stood on campus on the day of the walking tour, 27 December 2021: the framed tent on Low Plaza, the two peaked tents on South Field and burlap over the low box
// along the diagonal walks. Positions are triangulated from the footage. Shown with the overcast (tour) light only; T switches it on or off in any light.
#include "campus.h"
static const Tint VINYL{250, 251, 252}, STRAP{120, 118, 112};
static void day(World& w, const char* name, MeshBuilder (*f)(int), int nlod, float d0, float d1) {
    Proto p; p.name = name; p.nlod = nlod; p.dist[0] = d0; p.dist[1] = d1; p.dist[2] = 1e9f; if (nlod < 3) p.dist[nlod - 1] = 1e9f; p.radius = 0; p.day = true;
    for (int l = 0; l < nlod; l++) { p.lod[l] = f(l); for (auto& v : p.lod[l].v) p.radius = std::max(p.radius, length(v.p)); } w.addProto(std::move(p));
}
// 40 by 100 foot frame tent: hipped vinyl roof over aluminium rafters, walls of clear panes with white glazing bars, a ballast block in a white cover at every leg
static const float TL = 15.24f, TW = 6.1f, TE = 2.5f, TR = 4.95f;
static MeshBuilder frameTent(int lod) {
    MeshBuilder m; m.tint = VINYL; const int bays = 10, ends = 3; const float bx = 2 * TL / bays, by = 2 * TW / ends;
    auto roofZ = [&](float x, float y) { float d = std::min(TL - std::fabs(x), TW - std::fabs(y)); return TE + (TR - TE) * std::min(1.f, d / TW); };
    auto sag = [&](float x, float y, bool side) { float t = side ? (x + TL) / bx : (y + TW) / by; t -= std::floor(t); float d = std::min(TL - std::fabs(x), TW - std::fabs(y)) / TW; return roofZ(x, y) - .22f * t * (1 - t) * 4 * d * (1 - d) * 1.6f; };
    int sx = lod == 0 ? 6 : lod == 1 ? 3 : 1, sd = lod == 0 ? 6 : lod == 1 ? 3 : 1;
    for (int s = -1; s <= 1; s += 2) {           // long slopes, then the hips; both narrow towards the ridge
        for (int i = 0; i < bays * sx; i++) for (int j = 0; j < sd; j++) { auto P = [&](float a, float b) { float d = b * TW, x0 = -TL + d, x1 = TL - d, x = mixf(x0, x1, a); float xs = -TL + 2 * TL * a; (void)xs; vec3 q{x, s * (TW - d), 0}; q.z = sag(q.x, q.y, true); return q; }; float a0 = float(i) / (bays * sx), a1 = float(i + 1) / (bays * sx), b0 = float(j) / sd, b1 = float(j + 1) / sd; if (s < 0) m.quad(P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1), M_FABRIC); else m.quad(P(a1, b0), P(a0, b0), P(a0, b1), P(a1, b1), M_FABRIC); }
        for (int i = 0; i < ends * sx; i++) for (int j = 0; j < sd; j++) { auto P = [&](float a, float b) { float d = b * TW, y = mixf(-TW + d, TW - d, a); vec3 q{s * (TL - d), y, 0}; q.z = sag(q.x, q.y, false); return q; }; float a0 = float(i) / (ends * sx), a1 = float(i + 1) / (ends * sx), b0 = float(j) / sd, b1 = float(j + 1) / sd; if (s > 0) m.quad(P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1), M_FABRIC); else m.quad(P(a1, b0), P(a0, b0), P(a0, b1), P(a1, b1), M_FABRIC); }
    }
    vec3 o{0, 0, 0}; for (int side = 0; side < 4; side++) {
        const float half = side & 1 ? TW : TL, off = side & 1 ? TL : TW; const int n = side & 1 ? ends : bays; m.frame(o, side * PI / 2); const float b = 2 * half / n;
        m.tint = VINYL; m.box({-half - .02f, -off - .03f, TE - .27f}, {half + .02f, -off, TE + .015f}, M_FABRIC, 8 | 32);           // valance
        const int nw = side & 1 ? 2 * n : n; const float b0 = b; for (int k = 0; k < nw; k++) {                  // the ends have two taller windows between legs, the long sides one
            const float b = side & 1 ? b0 / 2 : b0, c = -half + (k + .5f) * b, hw = side & 1 ? .70f : .82f, w0 = c - hw, w1 = c + hw, z0 = side & 1 ? .36f : .55f, z1 = side & 1 ? 2.14f : 2.12f; m.tint = VINYL; float y = -off + .04f;
            m.quad({c - b / 2, y, 0}, {w0, y, 0}, {w0, y, TE}, {c - b / 2, y, TE}, M_FABRIC); m.quad({w1, y, 0}, {c + b / 2, y, 0}, {c + b / 2, y, TE}, {w1, y, TE}, M_FABRIC); m.quad({w0, y, 0}, {w1, y, 0}, {w1, y, z0}, {w0, y, z0}, M_FABRIC); m.quad({w0, y, z1}, {w1, y, z1}, {w1, y, TE}, {w0, y, TE}, M_FABRIC);
            m.tint = {}; m.quad({w0, y + .02f, z0}, {w1, y + .02f, z0}, {w1, y + .02f, z1}, {w0, y + .02f, z1}, M_GLASS); m.tint = VINYL;
            if (lod < 2) { for (int i = 1; i < 4; i++) { float x = mixf(w0, w1, i / 4.f); m.quad({x - .016f, y + .012f, z0}, {x + .016f, y + .012f, z0}, {x + .016f, y + .012f, z1}, {x - .016f, y + .012f, z1}, M_FABRIC); } for (int i = 1; i < 5; i++) { float z = mixf(z0, z1, i / 5.f); m.quad({w0, y + .010f, z - .016f}, {w1, y + .010f, z - .016f}, {w1, y + .010f, z + .016f}, {w0, y + .010f, z + .016f}, M_FABRIC); } }
        }
        if (lod < 2) for (int k = 0; k <= n; k++) for (int s = -1; s <= 1; s += 2) { if ((k == 0 && s < 0) || (k == n && s > 0)) continue; float x = -half + k * b; m.tint = {226, 229, 234}; vec3 A{x, -off - .015f, TE - .26f}, B{x + s * .42f, -off - .015f, TE - .26f}, C{x, -off - .015f, TE - .72f}; if (s > 0) m.tri(A, C, B, M_FABRIC); else m.tri(A, B, C, M_FABRIC); }        // corner gussets under the eave
        for (int k = 0; k <= n; k++) { float x = -half + k * b; if (k == n) continue; m.tint = {214, 216, 220}; m.cyl({x, -off - .02f, 0}, {x, -off - .02f, TE}, .035f, .035f, lod ? 5 : 10, M_FABRIC, false);
            if (side == 2 && (k == 4 || k == 5)) continue; m.tint = {240, 241, 243}; float r = .46f; m.box({x - r, -off - 1.12f, 0}, {x + r, -off - .16f, .56f}, M_FABRIC, 16); if (!lod) { m.box({x - r - .012f, -off - 1.13f, .50f}, {x + r + .012f, -off - .15f, .575f}, M_FABRIC, 16); m.tint = STRAP; m.cyl({x, -off - .62f, .57f}, {x, -off - .05f, TE - .28f}, .012f, .012f, 4, M_FABRIC, false); m.tint = {60, 60, 62}; m.box({x - .03f, -off - .52f, .80f}, {x + .03f, -off - .46f, 1.0f}, M_ALU); } }
    }
    m.frame(o); return m;
}
// 40 by 80 foot pole tent: four centre poles hold the cloth in tall peaks, the rim hangs on short side poles and guy ropes
static const float PL = 12.2f, PW = 6.1f, PE = 2.15f, PP = 6.1f; static const int PN = 4;
static float poleZ(float x, float y) {
    float e = std::max(std::fabs(x) / PL, std::fabs(y) / PW), m = 0, sp = 2 * PL / PN; for (int k = 0; k < PN; k++) { float cx = -PL + sp * (k + .5f), dx = (x - cx) / (sp * .5f), dy = y / PW, r = std::sqrt(dx * dx + dy * dy); float t = std::max(0.f, 1 - r); m = std::max(m, .62f * t * t + .38f * t * t * t * t); }
    float body = (1 - std::fabs(y) / PW), ends = clampf((1 - std::fabs(x) / PL) * 2.4f, 0, 1); float ridge = 1.75f * std::pow(std::max(0.f, body), 1.12f) * ends; float z = PE + std::max(ridge, 0.f) + (PP - PE - 1.75f) * m; int side = std::fabs(x) / PL > std::fabs(y) / PW; float along = side ? y : x, st = side ? 2 * PW / 4 : 2 * PL / 8, f = along / st + 100; f -= std::floor(f); return z - (e > .93f ? .10f * 4 * f * (1 - f) * (e - .93f) / .07f : 0);
}
static MeshBuilder poleTent(int lod) {
    MeshBuilder m; m.tint = VINYL; const int nx = lod == 0 ? 96 : lod == 1 ? 48 : 24, ny = lod == 0 ? 40 : lod == 1 ? 20 : 8; auto P = [&](int i, int j) { float x = -PL + 2 * PL * i / nx, y = -PW + 2 * PW * j / ny; return vec3{x, y, poleZ(x, y)}; };
    auto N = [&](vec3 p) { float h = .12f; return normalize(vec3{poleZ(p.x - h, p.y) - poleZ(p.x + h, p.y), poleZ(p.x, p.y - h) - poleZ(p.x, p.y + h), 2 * h}); };
    std::vector<uint32_t> id(size_t(nx + 1) * (ny + 1)); for (int s = 0; s < 2; s++) { for (int j = 0; j <= ny; j++) for (int i = 0; i <= nx; i++) { vec3 p = P(i, j), n = N(p); if (s) { p.z -= .01f; n = n * -1.f; } id[size_t(j) * (nx + 1) + i] = m.vert(p, n, p.x, p.y, M_FABRIC); } for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) { uint32_t a = id[size_t(j) * (nx + 1) + i], b = a + 1, c = a + nx + 2, d = a + nx + 1; const uint32_t f[2][6] = {{a, b, c, a, c, d}, {a, c, b, a, d, c}}; m.i.insert(m.i.end(), f[s], f[s] + 6); } if (lod == 2) break; }
    for (int side = 0; side < 4; side++) { const float half = side & 1 ? PW : PL, off = side & 1 ? PL : PW; const int n = side & 1 ? 4 : 8; m.frame({0, 0, 0}, side * PI / 2); int cuts = lod == 0 ? n * 6 : n * 2; for (int k = 0; k < cuts; k++) { auto z = [&](int q) { float x = -half + 2 * half * q / cuts; float wx = side == 0 ? x : side == 1 ? off : side == 2 ? -x : -off, wy = side == 0 ? -off : side == 1 ? x : side == 2 ? off : -x; return poleZ(wx, wy); }; float x0 = -half + 2 * half * k / cuts, x1 = -half + 2 * half * (k + 1) / cuts; m.tint = VINYL; vec3 a{x0, -off, z(k) - .24f}, b{x1, -off, z(k + 1) - .24f}, c{x1, -off, z(k + 1)}, d{x0, -off, z(k)}; m.quad(a, b, c, d, M_FABRIC); m.quad(b, a, d, c, M_FABRIC); }
        for (int k = 0; k <= n; k++) { float x = -half + 2 * half * k / n; m.tint = {214, 216, 220}; if (k < n) m.cyl({x, -off + .03f, 0}, {x, -off + .03f, PE}, .035f, .035f, lod ? 4 : 8, M_FABRIC, false); if (lod < 2) { m.tint = STRAP; m.cyl({x, -off - .02f, PE}, {x, -off - 1.9f, 0}, .010f, .010f, 3, M_FABRIC, false); m.tint = {}; if (!lod) m.cyl({x, -off - 1.9f, -.1f}, {x, -off - 1.98f, .28f}, .016f, .016f, 6, M_IRON); } } }
    m.frame({0, 0, 0}); m.tint = {}; for (int k = 0; k < PN; k++) { float x = -PL + 2 * PL * (k + .5f) / PN; m.cyl({x, 0, 0}, {x, 0, poleZ(x, 0) + .12f}, .05f, .045f, lod ? 5 : 10, M_ALU, true); } m.tint = {}; return m;
}
// low box hedge under burlap, laced with twine: about 2.6 m long, knee high
static MeshBuilder burlap(int lod) {
    MeshBuilder m; const Tint B{206, 178, 132}; m.tint = B; const int nu = lod ? 14 : 44, nv = lod ? 6 : 16; Rng r(77); float ph[6]; for (float& p : ph) p = r.range(0, 6.28f); const float L = 1.32f, W = .42f, H = .52f;
    auto P = [&](float a, float b) { float x = -L + 2 * L * a, end = std::pow(std::max(0.f, 1 - std::pow(std::fabs(x / L), 5.f)), .4f), t = PI * b; float lump = 1 + .10f * std::sin(x * 4.1f + ph[0]) + .06f * std::sin(x * 9.3f + ph[1] + t) + .03f * std::sin(x * 21 + ph[2] + 3 * t); float ty = std::cos(t), tz = std::pow(std::max(0.f, std::sin(t)), .62f); float twine = 0; for (float c : {-.72f, -.05f, .66f}) twine = std::max(twine, std::exp(-std::pow((x - c) / .05f, 2.f))); float k = lump * (1 - .10f * twine); return vec3{x + .02f * std::sin(t * 7 + ph[3]), -ty * W * (.35f + .65f * end) * k, H * tz * (.45f + .55f * end) * k}; };
    std::vector<uint32_t> id; for (int j = 0; j <= nv; j++) for (int i = 0; i <= nu; i++) { float a = float(i) / nu, b = float(j) / nv, e = .01f; vec3 p = P(a, b), du = P(std::min(1.f, a + e), b) - P(std::max(0.f, a - e), b), dv = P(a, std::min(1.f, b + e)) - P(a, std::max(0.f, b - e)); vec3 n = cross(du, dv); n = length(n) > 1e-7f ? normalize(n) : vec3{a < .5f ? -1.f : 1.f, 0, 0}; id.push_back(m.vert(p, n, p.x, p.z + p.y, M_BURLAP)); }
    for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { uint32_t a = id[size_t(j) * (nu + 1) + i], b = id[size_t(j) * (nu + 1) + i + 1], c = id[size_t(j + 1) * (nu + 1) + i + 1], d = id[size_t(j + 1) * (nu + 1) + i]; for (uint32_t q : {a, b, c, a, c, d}) m.i.push_back(q); }
    m.tint = {150, 120, 80}; if (!lod) for (float c : {-.72f, -.05f, .66f}) { std::vector<vec3> t; for (int j = 0; j <= 14; j++) t.push_back(P((c + L) / (2 * L), j / 14.f) * 1.012f); m.tube(t, .008f, 4, M_FABRIC); } return m;
}
static void block(World& w, float x0, float y0, float x1, float y1) { w.dayBox.push_back({x0, y0, x1, y1}); }
static void build(World& w) {
    day(w, "tent_frame", frameTent, 3, 45, 130); day(w, "tent_pole", poleTent, 3, 45, 130); day(w, "burlap_box", burlap, 2, 22, 0);
    const vec2 c{-.5f, -70.2f}; w.put("tent_frame", {c.x, c.y, w.groundZ(c.x, c.y)}); block(w, c.x - TL - 1.1f, c.y - TW - 1.1f, c.x + TL + 1.1f, c.y + TW + 1.1f);
    for (vec2 p : {vec2{58.5f, -165.5f}, vec2{-59.9f, -169.7f}}) { w.put("tent_pole", {p.x, p.y, w.groundZ(p.x, p.y)}, PI / 2); for (int k = 0; k < PN; k++) { float y = p.y - PL + 2 * PL * (k + .5f) / PN; block(w, p.x - .07f, y - .07f, p.x + .07f, y + .07f); } }
    auto& P = w.feat["points"]; for (size_t k = 0; k < P.size(); k++) if (P[k]["k"].s == "burlap") { float x = P[k]["x"].f(), y = P[k]["y"].f(), h = P[k]["h"].f() * PI / 180; w.put("burlap_box", {x, y, w.groundZ(x, y) - .01f}, h, 0, 0, {}, .92f + .16f * float((k * 7) % 5) / 4); }
}
static Own reg({}, build, 1);
