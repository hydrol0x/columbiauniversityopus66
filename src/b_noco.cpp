// Northwest Corner Building (Rafael Moneo, 2010), Broadway and West 120th Street, with its bridges to Pupin and Chandler.
// Levels and outlines come from the city's 2017 lidar; which bays are glazed, which way the diagonals run and how far the
// shades of the glass wall are drawn were read from the reference walk (502-526 s from the plaza, 2331 and 2348 s from Broadway).
//
// The whole box is one storey-high truss: storeys of 5.70 m between bays of 6.4 m. A bay with a brace in it is closed by an
// aluminium panel whose fins run parallel to the brace; a bay without one is glazed. Because of the fins a panel looks pale to
// someone who looks along them and dark to someone who looks across them.
#include "campus.h"
namespace {
const float XW = -117.95f, XE = -97.85f, XG = -97.20f, XL = -98.20f, YS = 139.4f, YN = 199.5f, YG = 138.75f, XC = -105.2f;      // walls; XG and YG: the glass wall stands proud of them; XL: lobby glazing under it
const float ZT = 104.4f, ZR = 105.35f, ZF = 47.05f, GH = 5.7f, S0 = 56.4f;                        // head of the top band, roof edge, campus level, storey, first floor line of the truss
const float PY[10] = {YS, 147.25f, 153.7f, 160.1f, 166.6f, 173.1f, 179.4f, 185.8f, 192.3f, YN}, PX[4] = {XW, -110.85f, -104.45f, XE};
const Tint ALU{216, 224, 234}, PANEL{156, 176, 203}, SHADE{80, 126, 122}, SHADES{120, 160, 170}, GRAN{206, 217, 203}, MUL{146, 176, 184}, W1{255, 255, 255};
const int NOB = 8;

struct Fr {     // one wall: x to the right seen from outside, y into the building
    World& w; MeshBuilder& m; vec2 o; float yaw, c, s;
    Fr(World& W, float x, float y, float a) : w(W), m(W.st), o{x, y}, yaw(a), c(std::cos(a)), s(std::sin(a)) {}
    vec3 at(float x, float y, float z) const { return {o.x + x * c - y * s, o.y + x * s + y * c, z}; }
    void on(Tint t = {}) { m.frame({o.x, o.y, 0}, yaw); m.tint = t; }
    void off() { m.tint = {}; m.frame({0, 0, 0}); }
    void box(float x0, float x1, float y0, float y1, float z0, float z1, Mat k, Tint t = {}, int skip = NOB) { on(t); m.box({x0, y0, z0}, {x1, y1, z1}, k, skip); off(); }
    void quad(float x0, float x1, float z0, float z1, float y, Mat k, Tint t = {}) { on(t); m.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, k); off(); }
    void put(const char* n, float x0, float x1, float z0, float z1, float y, Tint t, float seed = -1) { w.put(n, at((x0 + x1) / 2, y, (z0 + z1) / 2), yaw, (x1 - x0) / 2, (z1 - z0) / 2, t, 1, seed); }
    void clear(float x0, float x1, float z0, float z1, float y, Tint t = {222, 228, 234}) { MeshBuilder& g = w.gl; g.frame({o.x, o.y, 0}, yaw); g.tint = t; g.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, M_GLASS); g.tint = {}; g.frame({0, 0, 0}); vec3 A = at(x0, y, z0), B = at(x1, y, z0), U{0, 0, std::min(3.f, z1 - z0)}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q); }
    void bar(vec2 a, vec2 b, float hw, float y0, float y1, Mat k, Tint t) { vec2 d = normalize(b - a), n{-d.y * hw, d.x * hw}; vec3 P[4] = {{a.x - n.x, y0, a.y - n.y}, {b.x - n.x, y0, b.y - n.y}, {b.x + n.x, y0, b.y + n.y}, {a.x + n.x, y0, a.y + n.y}}, U{0, y1 - y0, 0}; on(t); m.quad(P[0], P[1], P[2], P[3], k); m.quad(P[0] + U, P[1] + U, P[1], P[0], k); m.quad(P[3], P[2], P[2] + U, P[3] + U, k); off(); }
};
// seeds for the room shader: a bare window with its lamps on
float litSeed(Rng& g) { auto h = [](float p) { auto fr = [](float x) { return x - std::floor(x); }; p = fr(p * .1031f); p *= p + 33.33f; p *= p + p; return fr(p); }; for (int k = 0; k < 400; k++) { float s = g.f(), e = s * 911 + 1, b = h(e * 2.17f); if (b > .57f && b < .88f && h(e * 1.93f) > .93f) return s; } return .3f; }

// ---- prototypes, stretched to the bay ------------------------------------------------------
void kit(World& w) {
    auto glass = [&](const char* n, int code) { Proto q; q.name = n; q.dist[0] = 1e9f; q.radius = 4; q.shadow = false; MeshBuilder b; b.quad({-1, 0, -1}, {1, 0, -1}, {1, 0, 1}, {-1, 0, 1}, M_GLASS); for (auto& v : b.v) { v.u = v.p.x; v.v = v.p.z; v.p = {}; v.ex[0] = 128; v.ex[1] = 0; v.ex[3] = uint8_t(code); } q.lod[0].v = b.v; q.lod[0].i = b.i; w.addProto(std::move(q)); };
    glass("nc_tint", 14); glass("nc_dim", 17); glass("nc_room", 19);       // what stands behind the pane is one colour (the tint), an unlit room, a room chosen by the seed
    const float HW = 3.2f, HH = 2.85f, L = std::sqrt(HW * HW + HH * HH), D = HW * HH / L;      // D: metres across the fins for a step of 1 in the stretched square
    for (int v = 0; v < 6; v++) {        // Z or N, and the far tone: 0 even, 1 mostly seen along the fins, 2 mostly seen across them
        const int dir = v & 1, tone = v / 2; Proto q; q.name = std::string("nc_brace_") + "ZN"[dir] + char('0' + tone); q.nlod = 2; q.dist[0] = 48; q.dist[1] = 1e9f; q.radius = 5; q.shadow = false; float sg = dir ? -1.f : 1.f;
        for (int l = 0; l < 2; l++) {
            Mesh& M = q.lod[l]; auto vert = [&](float u, float v, float y, vec3 n, uint8_t c) { Vtx t{}; t.p = {0, y, 0}; t.n = packN(n); t.u = u; t.v = v; t.c[0] = t.c[1] = t.c[2] = c; t.mat = M_SASH; t.ex[0] = 128; t.ex[1] = 255; t.ex[2] = 255; t.ex[3] = 0; M.v.push_back(t); };
            auto quad = [&](std::array<vec3, 4> p, vec3 n, uint8_t c) { uint32_t b = uint32_t(M.v.size()); for (auto& e : p) vert(e.x * sg, e.z, e.y, {n.x * sg, n.y, n.z}, c); if (dir) M.i.insert(M.i.end(), {b, b + 2, b + 1, b, b + 3, b + 2}); else M.i.insert(M.i.end(), {b, b + 1, b + 2, b, b + 2, b + 3}); };
            // strip of the square between v = u + t0 and v = u + t1, `y` in front of the panel, with its two flanks
            auto strip = [&](float t0, float t1, float y, uint8_t c, uint8_t cs) {
                auto lo = [](float t) { return std::max(-1.f, -1.f - t); }; auto hi = [](float t) { return std::min(1.f, 1.f - t); }; t0 = std::max(t0, -1.98f); t1 = std::min(t1, 1.98f); if (t0 >= t1) return; float a0 = lo(t0), a1 = hi(t0), b0 = lo(t1), b1 = hi(t1); vec3 n{-HH / L, 0, HW / L};
                quad({vec3{a0, y, a0 + t0}, vec3{a1, y, a1 + t0}, vec3{b1, y, b1 + t1}, vec3{b0, y, b0 + t1}}, {0, -1, 0}, c); quad({vec3{a0, 0, a0 + t0}, vec3{a1, 0, a1 + t0}, vec3{a1, y, a1 + t0}, vec3{a0, y, a0 + t0}}, n * -1.f, cs); quad({vec3{b0, y, b0 + t1}, vec3{b1, y, b1 + t1}, vec3{b1, 0, b1 + t1}, vec3{b0, 0, b0 + t1}}, n, cs); };
            quad({vec3{-1, 0, -1}, vec3{1, 0, -1}, vec3{1, 0, 1}, vec3{-1, 0, 1}}, {0, -1, 0}, l ? (tone == 0 ? 196 : tone == 1 ? 222 : 148) : 220); if (!l) for (float t = -1.93f; t < 1.95f; t += .26f / D) if (std::fabs(t) > .15f / D) strip(t - .016f / D, t + .016f / D, -.10f, 236, 226);
            strip(-.12f / D, .12f / D, -.15f, 255, 244);
        }
        w.addProto(std::move(q));
    }
}
// ---- one storey-high bay: from the ledge at S - 3.2 to the ledge at S + 2.5, with the floor line at S ----------
void brace(Fr& f, float x0, float x1, float z0, float z1, bool Z, char seen) {     // seen: which of the two directions the usual viewers of this wall look along (0: either)
    f.put(Z ? seen == 'Z' ? "nc_brace_Z1" : seen == 'N' ? "nc_brace_Z2" : "nc_brace_Z0" : seen == 'N' ? "nc_brace_N1" : seen == 'Z' ? "nc_brace_N2" : "nc_brace_N0", x0, x1, z0, z1, .04f, PANEL);
}
void bay(Fr& f, float x0, float x1, float S, char k, Rng& g, char seen) {
    const float a = S - 3.2f, b = S + 2.5f; x0 += .16f; x1 -= .16f;
    if (k == 'Z' || k == 'N') { brace(f, x0, x1, a + .06f, b - .06f, k == 'Z', seen); return; }
    if (k == 'L') {     // screen of the plant storeys
        const bool low = S < 98; f.quad(x0, x1, a, b, .30f, M_SASH, low ? Tint{74, 92, 124} : Tint{98, 120, 152}); int n = 12; for (int i = 0; i < n; i++) { float z = a + (b - a) * i / n, h = (b - a) / n; f.on(low ? Tint{96, 119, 158} : Tint{124, 150, 186}); f.m.quad({x0, -.02f, z + .03f}, {x1, -.02f, z + .03f}, {x1, .16f, z + h * .92f}, {x0, .16f, z + h * .92f}, M_SASH); f.off(); } return; }
    // glazed: the room behind, the black edge of the floor, the ceiling of the storey below with its lamps
    const bool warm = k == 'o', dusk = k == 'y'; float r = g.f(); Tint up{uint8_t(40 + 14 * r), uint8_t(38 + 10 * r), uint8_t(34 + 6 * r)}, dn{uint8_t(44 + 8 * r), uint8_t(48 + 6 * r), uint8_t(50 + 6 * r)}; const int n = std::max(3, int((x1 - x0) / 1.55f + .5f)); float p = (x1 - x0) / n;
    for (int i = 0; i < n; i++) { float u = x0 + p * i; float q = g.range(.86f, 1.06f); f.put("nc_tint", u, u + p, S - .02f, b - .16f, .06f, warm ? Tint{uint8_t(198 * q), uint8_t(142 * q), uint8_t(94 * q)} : dusk ? Tint{uint8_t(92 * q), uint8_t(82 * q), uint8_t(44 * q)} : up); f.put("nc_tint", u, u + p, a + .16f, S - .95f, .06f, dn, -1); f.put("nc_tint", u, u + p, S - .95f, S - .42f, .06f, {88, 94, 98}, -1); if (i) f.box(u - .015f, u + .015f, .02f, .07f, a + .1f, b - .1f, M_SASH, {74, 78, 84}, NOB | 16 | 32); }
    f.box(x0, x1, .0f, .10f, S - .42f, S - .02f, M_SASH, {26, 28, 34}); if (dusk || g.f() < .4f) { float u = x0 + (x1 - x0) * g.range(.2f, .7f); f.quad(u, u + 1.1f, S - .74f, S - .52f, .045f, M_SIGN, {255, 244, 226}); }
}
// a whole wall: rows from the top storey down, columns left to right
void truss(Fr& f, const std::vector<float>& x, const std::vector<std::string>& rows, uint64_t seed, char seen, bool slim = false) {
    Rng g(seed); int n = int(x.size()) - 1; auto at = [&](int r, int c) { return r < 0 || r >= int(rows.size()) ? ' ' : rows[size_t(r)][size_t(c)]; }; auto open = [](char k) { return k == 'w' || k == 'o' || k == 'y' || k == 'L'; };
    for (int r = 0; r < int(rows.size()); r++) for (int c = 0; c < n; c++) { char k = at(r, c); float S = S0 + GH * (8 - r); if (k == ' ') continue; bay(f, x[size_t(c)], x[size_t(c) + 1], S, k, g, seen);
        for (int e = 0; e < 2; e++) { char o = at(e ? r + 1 : r - 1, c); if (e && o != ' ') continue; float z = e ? S - 3.2f : S + 2.5f; bool big = open(k) || open(o) || (e && o == ' '); if (k == 'L' && o == 'L') { f.box(x[size_t(c)], x[size_t(c) + 1], -.06f, .1f, z - .08f, z + .08f, M_SASH, ALU); continue; } if (big) f.box(x[size_t(c)], x[size_t(c) + 1], -.34f, .1f, z - .17f, z + .15f, M_SASH, ALU); else f.box(x[size_t(c)], x[size_t(c) + 1], -.10f, .1f, z - .10f, z + .10f, M_SASH, ALU); } }
    for (int c = 0; c <= n; c++) for (int r = 0; r < int(rows.size()); r++) { char l = c ? at(r, c - 1) : ' ', q = c < n ? at(r, c) : ' '; if (l == ' ' && q == ' ') continue; float S = S0 + GH * (8 - r), h = l == 'L' && q == 'L' ? .07f : slim ? .12f : .19f, y = l == 'L' && q == 'L' ? -.05f : slim ? -.06f : -.17f, u = x[size_t(c)]; f.box(c ? u - h : u - .02f, c < n ? u + h : u + .02f, y, .2f, S - 3.2f, S + 2.5f, M_SASH, ALU, NOB | 16 | 32); }
}
// ---- the glass wall: 14 rows of panes, each with a shade drawn down to its own height (tenths of the pane left open)
const float TR[15] = {59.7f, 62.55f, 65.35f, 68.2f, 71.05f, 73.9f, 76.75f, 79.6f, 82.4f, 85.2f, 88.05f, 90.9f, 93.8f, 96.6f, 99.0f};
const char* OPEN[14] = {"302700490999055998968", "200630450404630353627", "000300000070033007900", "111000001111111002100", "000007770011077000700", "000888880110010001000", "363300000654054838880", "022110770002800000340", "777778810468280007440", "966621000000005501700", "668866122772000000670", "041321280800225423100", "000009800883005708760", "035662327340713371300"};
void glassWall(World& w) {
    Rng g(1210); auto panes = [&](Fr& f, float x0, float x1, int n, bool south) {
        const float p = (x1 - x0) / n; for (int r = 0; r < 14; r++) for (int k = 0; k < n; k++) { float a = x0 + p * k, b = a + p, z0 = TR[r], z1 = TR[r + 1], op = south ? (g.f() < .22f ? g.range(.1f, .5f) : 0.f) : (OPEN[r][k] - '0') / 10.f, z = z0 + .30f + op * (z1 - z0 - .30f); float t = g.range(.94f, 1.04f); Tint s = south ? SHADES : SHADE; s = {uint8_t(s.r * t), uint8_t(s.g * t), uint8_t(std::min(255.f, s.b * t))};
            if (op <= 0) f.put("nc_tint", a, b, z0, z1, 0, s); else { f.put("nc_tint", a, b, z0, z0 + .30f, 0, {42, 74, 80}); bool lit = g.f() < .012f; if (g.f() < .10f && op > .25f) f.quad(a + .5f * p, a + .5f * p + .34f, z - .16f, z - .08f, -.012f, M_SIGN, {255, 246, 230}); f.put(lit ? "nc_room" : "nc_dim", a, b, z0 + .30f, z, 0, W1, lit ? litSeed(g) : -1); if (z < z1 - .05f) f.put("nc_tint", a, b, z, z1, 0, s); } }
        for (int k = 0; k <= n; k++) { float x = x0 + p * k, h = k == 0 || k == n ? .06f : .025f; f.box(x - h, x + h, -.035f, .02f, TR[0], TR[14], M_SASH, MUL, NOB | 16 | 32); } for (int r = 1; r < 14; r++) f.box(x0, x1, -.03f, .02f, TR[r] - .03f, TR[r] + .03f, M_SASH, MUL, NOB | 1 | 2); };
    Fr e(w, XG, YG, PI / 2), s(w, XC, YG, 0); panes(e, 0, PY[5] - YG, 21, false); panes(s, 0, XG - XC, 5, true);
    // white edges: foot, head, north jamb and the return beside the glazed corner
    for (float z : {59.36f, 99.0f}) { e.box(-.05f, PY[5] - YG + .05f, -.05f, .75f, z, z + .34f, M_SASH, ALU, 0); s.box(-.05f, XG - XC + .05f, -.05f, .75f, z, z + .34f, M_SASH, ALU, 0); }
    e.box(PY[5] - YG, PY[5] - YG + .10f, -.03f, .7f, TR[0], TR[14], M_SASH, ALU, NOB); s.box(-.10f, 0, -.03f, .7f, TR[0], TR[14], M_SASH, ALU, NOB);
    boxW(w, {XC, YG + .1f, 59.30f}, {XG - .1f, YS + 6, 59.40f}, M_SASH, {190, 192, 194}, 32);
}
// ---- rooms behind clear glass: their vertices carry their own light (gbuffer.frag, ambient occlusion 0) --------------
struct Room {
    World& w; MeshBuilder& m; std::vector<vec4> lamps;     // position and strength
    explicit Room(World& W) : w(W), m(W.st) {}
    void light(size_t v0, float amb, float day, vec3 win) { for (size_t i = v0; i < m.v.size(); i++) { auto& v = m.v[i]; vec3 n = unpackN(v.n); float e = amb; for (vec4 l : lamps) { vec3 d = vec3{l.x, l.y, l.z} - v.p; float r2 = dot(d, d); if (r2 < 110) e += l.w * std::max(.12f, dot(d, n) / std::sqrt(r2 + .01f)) / (r2 + .7f); } float far = std::fabs(win.z > .5f ? v.p.y - win.y : v.p.x - win.x), dl = day * std::exp(-far * .22f); v.ex[0] = uint8_t(255 * std::sqrt(clampf(.40f * (1 - std::exp(-e)), 0, 1))); v.ex[1] = uint8_t(255 * std::sqrt(clampf(dl, 0, 1))); v.ex[2] = 0; v.ex[3] = 0; } }
    vec3 win; float amb = .02f, day = .3f;                  // where the daylight comes from: x (z = 0) or y (z = 1) of the glazing
    void quad(vec3 a, vec3 b, vec3 c, vec3 d, Mat k, Tint t, float cell = 2.f) { size_t v0 = m.v.size(); m.tint = t; int nu = std::max(1, int(length(b - a) / cell + .5f)), nv = std::max(1, int(length(d - a) / cell + .5f)); auto P = [&](int i, int j) { float u = float(i) / nu, q = float(j) / nv; return mix(mix(a, b, u), mix(d, c, u), q); }; for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) m.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), k); m.tint = {}; light(v0, amb, day, win); }
    void box(vec3 a, vec3 b, Mat k, Tint t, int skip = 0, float dy = -1) { size_t v0 = m.v.size(); m.tint = t; m.box(a, b, k, skip); m.tint = {}; light(v0, amb, dy < 0 ? day : dy, win); }
    void glow(vec3 a, vec3 b, Tint t = {255, 246, 228}) { size_t v0 = m.v.size(); m.tint = t; m.box(a, b, M_SASH, 32); m.tint = {}; for (size_t i = v0; i < m.v.size(); i++) { auto& v = m.v[i]; v.ex[0] = 255; v.ex[1] = 0; v.ex[2] = 0; v.ex[3] = 255; } }
    // shell seen from outside: floor, ceiling, back and end walls
    void shell(vec3 lo, vec3 hi, int openSide, Tint fl, Tint ce, Tint wa) {     // openSide: 0 -x, 1 +x, 3 +y
        quad({lo.x, lo.y, lo.z}, {hi.x, lo.y, lo.z}, {hi.x, hi.y, lo.z}, {lo.x, hi.y, lo.z}, M_CONCRETE, fl); quad({lo.x, hi.y, hi.z}, {hi.x, hi.y, hi.z}, {hi.x, lo.y, hi.z}, {lo.x, lo.y, hi.z}, M_SASH, ce);
        if (openSide != 0) quad({lo.x, lo.y, lo.z}, {lo.x, hi.y, lo.z}, {lo.x, hi.y, hi.z}, {lo.x, lo.y, hi.z}, M_SASH, wa); if (openSide != 1) quad({hi.x, hi.y, lo.z}, {hi.x, lo.y, lo.z}, {hi.x, lo.y, hi.z}, {hi.x, hi.y, hi.z}, M_SASH, wa);
        quad({hi.x, lo.y, lo.z}, {lo.x, lo.y, lo.z}, {lo.x, lo.y, hi.z}, {hi.x, lo.y, hi.z}, M_SASH, wa); if (openSide != 3) quad({lo.x, hi.y, lo.z}, {hi.x, hi.y, lo.z}, {hi.x, hi.y, hi.z}, {lo.x, hi.y, hi.z}, M_SASH, wa); }
};
void campusSide(World& w) {
    Fr e(w, XL, YS, PI / 2); auto Y = [](float y) { return y - YS; }; const float zb = 53.35f, zc = 54.25f, yL = 159.6f, yS = 143.9f, yP = 185.0f;
    // the storey of the open truss, under the glass wall
    { Room r(w); r.win = {XL, 0, 0}; r.day = .20f; for (float y = 148; y < 172; y += 3.2f) for (float x : {-100.2f, -103.4f}) r.lamps.push_back({x, y, 58.5f, .10f}); r.lamps.push_back({-100.0f, 172.0f, 56.6f, .7f}); r.shell({-106.4f, yS, zc}, {XL - .05f, PY[5], 59.3f}, 1, {104, 98, 102}, {132, 132, 142}, {112, 100, 108});
      for (float y : {147.2f, 153.7f, 160.1f, 166.6f}) r.box({-106.35f, y - .1f, zc}, {-106.1f, y + .1f, 59.3f}, M_SASH, {124, 114, 120}, 1); r.box({-104.6f, 156.5f, zc}, {-104.2f, 171, zc + 2.1f}, M_SASH, {96, 88, 92}, 16); r.box({-103.4f, 161.5f, zc}, {-101.0f, 165.4f, zc + 1.05f}, M_SASH, {70, 66, 70}, 16);
      for (auto& q : {vec3{-100.6f, 162.3f, 58.55f}, vec3{-100.6f, 168.4f, 58.45f}, vec3{-104.5f, 161.0f, 58.6f}, vec3{-104.5f, 169.5f, 58.5f}, vec3{-103.0f, 152.0f, 58.6f}, vec3{-103.0f, 147.8f, 58.6f}}) r.glow({q.x - .1f, q.y - .75f, q.z}, {q.x + .1f, q.y + .75f, q.z + .07f});
      // the steel itself, painted white
      Fr t(w, XL - .42f, YS, PI / 2); auto wht = [&](size_t v0) { r.light(v0, .03f, .62f, r.win); }; size_t v0 = w.st.v.size(); for (float y : {147.25f, 153.7f, 160.1f, 166.6f, 172.95f}) t.box(Y(y) - .17f, Y(y) + .17f, 0, .3f, zc, 59.36f, M_SASH, W1, NOB | 16 | 32); for (int k = 0; k < 4; k++) { float a = Y(PY[k + 1]), b = Y(PY[k + 2]); bool dn = k < 2; t.bar({a + .1f, dn ? 59.2f : zc + .05f}, {b - .1f, dn ? zc + .05f : 59.2f}, .15f, .02f, .28f, M_SASH, W1); } wht(v0);
      e.clear(Y(yS), Y(PY[5]), zc, 59.36f, 0); for (int k = 0; k <= 18; k++) { float x = Y(yS) + (PY[5] - yS) * k / 18; e.box(x - .03f, x + .03f, -.05f, .02f, zc, 59.36f, M_SASH, {150, 154, 158}, NOB | 16 | 32); }
      Fr s(w, -106.4f, yS, 0); s.clear(0, XL + 106.4f, zc, 59.36f, 0); for (int k = 0; k <= 5; k++) { float x = (XL + 106.4f) * k / 5; s.box(x - .03f, x + .03f, -.05f, .02f, zc, 59.36f, M_SASH, {150, 154, 158}, NOB | 16 | 32); }
      e.box(Y(yS) - .1f, Y(PY[5]), -.20f, .3f, zb, zc, M_SASH, ALU, NOB); s.box(-.0f, XL + 106.4f + .1f, -.20f, .3f, zb, zc, M_SASH, ALU, NOB); boxW(w, {-106.4f, yS, 53.0f}, {XL, yP, zb}, M_SASH, {130, 120, 116}, 32); }
    // campus level: teal louvred glass, then the entrance lobby running on to Pupin
    { for (int k = 0; k < 10; k++) { float a = Y(yS) + (yL - yS) * k / 10, b = a + (yL - yS) / 10; e.put("nc_tint", a, b, ZF + .35f, 50.1f, .10f, {38, 70, 80}); e.put("nc_tint", a, b, 50.1f, zb, .10f, {34, 58, 76}); e.box(a - .025f, a + .025f, .0f, .12f, ZF, zb, M_SASH, {150, 180, 188}, NOB | 16 | 32); } for (float z : {48.1f, 49.1f, 50.1f, 51.1f}) { e.on({150, 186, 196}); e.m.quad({Y(yS), -.16f, z - .16f}, {Y(yL), -.16f, z - .16f}, {Y(yL), .06f, z + .14f}, {Y(yS), .06f, z + .14f}, M_SASH); e.m.quad({Y(yL), -.16f, z - .16f}, {Y(yS), -.16f, z - .16f}, {Y(yS), .06f, z - .10f}, {Y(yL), .06f, z - .10f}, M_SASH); e.off(); } e.box(Y(yS), Y(yL), -.04f, .2f, ZF - .6f, ZF + .35f, M_GRANITE, {190, 186, 184});
      Room r(w); r.win = {XL, 0, 0}; r.day = .07f; r.amb = .008f; for (float y = 170; y < 184; y += 3) r.lamps.push_back({-99.6f, y, 52.3f, .34f}); for (float y : {162.f, 165.5f}) r.lamps.push_back({-101.5f, y, 52.0f, .05f}); r.shell({-106.4f, yL, ZF}, {XL - .02f, yP, 52.95f}, 1, {128, 120, 114}, {230, 128, 84}, {110, 94, 84});
      for (float y : {162.4f, 166.6f, 173.1f, 179.4f}) r.box({-101.3f, y - .22f, ZF}, {-100.86f, y + .22f, 52.95f}, M_SASH, {132, 130, 128}, 16 | 32); r.box({-105.2f, 171.0f, ZF}, {-103.6f, 177.0f, ZF + 1.1f}, M_SASH, {120, 84, 60}, 16); r.box({-106.35f, 168, ZF}, {-106.2f, 183, 50.2f}, M_WOOD, {230, 170, 120}, 16);
      for (float y = 169.2f; y < 183.5f; y += 2.1f) r.glow({-99.7f, y - .55f, 52.86f}, {-99.55f, y + .55f, 52.93f}, {255, 226, 178}); for (float y : {174.6f, 177.1f, 180.2f}) r.glow({-103.0f, y - .8f, 49.7f}, {-102.9f, y + .8f, 49.82f}, {255, 220, 160});
      // glazing: a transom at door height, narrow lights, two pairs of doors in white portals
      std::vector<float> door{163.0f, 168.55f}; for (float z0 : {ZF, 50.1f}) { e.clear(Y(yL), Y(yP), z0, z0 < 50 ? 50.1f : 53.0f, 0); } e.box(Y(yL), Y(yP), -.07f, .06f, 50.04f, 50.20f, M_SASH, {190, 194, 196}); e.box(Y(173.3f), Y(yP), -.05f, .05f, 49.06f, 49.14f, M_SASH, {190, 194, 196}); e.box(Y(yL), Y(yP), -.05f, .06f, ZF - .1f, ZF + .08f, M_SASH, {150, 152, 154});
      for (int k = 0; k <= 16; k++) { float y = yL + (yP - yL) * k / 16; bool in = false; for (float d : door) in |= std::fabs(y - d) < .7f; if (!in) e.box(Y(y) - .03f, Y(y) + .03f, -.06f, .05f, ZF, 53.0f, M_SASH, {176, 180, 182}, NOB | 16 | 32); }
      for (float d : door) { float x = Y(d); for (float q : {-.72f, .72f}) e.box(x + q - .10f, x + q + .10f, -.28f, .1f, ZF, 50.1f, M_SASH, W1, NOB | 16); e.box(x - .82f, x + .82f, -.28f, .1f, 49.88f, 50.12f, M_SASH, W1); e.box(x - .02f, x + .02f, -.05f, .04f, ZF, 49.9f, M_SASH, {80, 82, 84}); for (float q : {-.12f, .12f}) e.box(x + q - .015f, x + q + .015f, -.11f, -.07f, ZF + .8f, ZF + 1.5f, M_CHROME); light(w, e.at(x, -1.3f, 50.6f), {1.f, .84f, .62f}, 700, 9); }
      for (float y : {172.f, 178.f}) light(w, {-99.2f, y, 52.0f}, {1.f, .66f, .40f}, 500, 9); }
}
// sawn granite: courses that lean out towards their foot, so that each throws a line of shadow. Lower edge follows the pavement
void sawtooth(Fr& f, float x0, float x1, float z0, float z1, float course, Tint t) {
    int n = std::max(1, int((z1 - z0) / course + .5f)); float h = (z1 - z0) / n; f.on(t); for (int k = 0; k < n; k++) { float a = z0 + h * k, b = a + h; f.m.quad({x0, -.02f, a}, {x1, -.02f, a}, {x1, .13f, b}, {x0, .13f, b}, M_PINKGRANITE); f.m.quad({x1, -.02f, a}, {x0, -.02f, a}, {x0, .14f, a}, {x1, .14f, a}, M_PINKGRANITE); } f.off();
}
void streetSide(World& w) {
    Fr f(w, XW, YN, -PI / 2), n(w, XE, YN, PI); auto X = [](float y) { return YN - y; }; const float xs = X(PY[1]), xn = X(PY[6]), xe = X(193.0f), xS = YN - YS, zs = 44.15f, len = XE - XW;
    // Broadway. South pier, granite between the shopfront and the corner entrance
    sawtooth(f, xs, xS, 38.3f, 53.0f, .98f, GRAN); f.box(xs, xS, -.02f, .4f, 35.4f, 38.3f, M_PINKGRANITE, GRAN); f.box(xs - .05f, xS + .02f, -.22f, .3f, 52.95f, 53.25f, M_SASH, ALU, 0);
    sawtooth(f, xe, xn, 36.9f, 47.1f, .93f, GRAN); f.box(xe, xn, -.02f, .4f, 35.0f, 36.9f, M_PINKGRANITE, GRAN); f.box(0, xn, -.24f, .3f, 47.1f, 47.3f, M_SASH, ALU); sawtooth(f, xn, xs, 50.15f, 53.2f, 1.02f, GRAN);
    for (float x : {xs, xn}) f.box(x - .02f, x + .02f, .1f, 1.0f, 36, 53.2f, M_PINKGRANITE, GRAN, 0);
    // six rows of glass louvres over the shopfront
    { const float y = .45f; const int k0 = 20; for (int k = 0; k < k0; k++) { float a = xn + (xs - xn) * k / k0, b = xn + (xs - xn) * (k + 1) / k0; f.put("nc_tint", a, b, zs, 50.1f, y, {48, 80, 88}); if (k) f.box(a - .025f, a + .025f, y - .08f, y + .02f, zs, 50.1f, M_SASH, {120, 140, 146}, NOB | 16 | 32); } for (int k = 0; k <= 6; k++) { float z = zs + .985f * k; f.box(xn, xs, k ? y - .20f : y - .45f, y + .05f, z - .03f, z + (k ? .05f : .14f), M_SASH, k ? Tint{168, 184, 188} : ALU); } }
    // the shopfront: a pale room with a row of lamps along the glass
    { Room r(w); r.win = {XW + .5f, 0, 0}; r.day = .42f; const vec3 lo{XW + .5f, PY[1], 38.35f}, hi{-110.2f, PY[6], 43.95f}; for (float y = 149; y < 179; y += 3.1f) r.lamps.push_back({-116.4f, y, 43.1f, .5f}); r.shell(lo, hi, 0, {160, 154, 152}, {214, 210, 208}, {222, 208, 210});
      for (float y = 148.6f; y < 179; y += 1.55f) r.glow({-116.7f, y - .16f, 43.72f}, {-116.45f, y + .16f, 43.86f}); for (float y : {150.5f, 153.7f, 160.1f, 166.6f, 173.1f}) r.box({-114.4f, y - .22f, 38.35f}, {-113.96f, y + .22f, 43.95f}, M_SASH, {226, 220, 216}, 48); for (float y : {156.f, 163.f, 170.f, 176.f}) { r.box({-113.4f, y - 1.3f, 38.35f}, {-112.6f, y + 1.3f, 39.4f}, M_WOOD, {200, 150, 120}, 16); r.box({-110.5f, y - 1.5f, 39.3f}, {-110.25f, y + 1.5f, 41.4f}, M_SASH, {120, 96, 92}, 2); }
      f.clear(xn, xs, 38.35f, 44.05f, .5f, {232, 236, 240}); f.box(xn, xs, .30f, .9f, 35.6f, 38.38f, M_PINKGRANITE, GRAN); for (int k = 0; k <= 10; k++) { float x = xn + (xs - xn) * k / 10; f.box(x - .035f, x + .035f, .38f, .54f, 38.35f, 44.05f, M_SASH, {150, 154, 158}, NOB | 16 | 32); } f.box(xn, xs, .40f, .54f, 41.35f, 41.43f, M_SASH, {150, 154, 158}); }
    // corner entrance from 120th Street: glass on two sides, the stair up to the campus level along the back
    { Room r(w); r.win = {0, YN - .9f, 1}; r.day = .44f; const vec3 lo{XW + .5f, 189.6f, 36.25f}, hi{XE - .4f, YN - .9f, 43.6f}; for (float x = -115.5f; x < -98; x += 3.4f) for (float y : {192.f, 196.6f}) r.lamps.push_back({x, y, 42.9f, .34f}); r.shell(lo, hi, 3, {170, 166, 164}, {214, 210, 206}, {206, 194, 190});
      for (float x = -115.5f; x < -98; x += 3.4f) for (float y : {192.f, 196.6f}) r.glow({x - .55f, y - .09f, 43.42f}, {x + .55f, y + .09f, 43.52f}); const int st = 44; for (int k = 0; k < st; k++) { float x = -114.5f + .31f * k, z = 36.25f + .165f * k; r.box({x, 190.2f, z - .35f}, {x + .33f, 193.0f, z + .165f}, M_CONCRETE, {226, 220, 216}, 2); } r.box({-114.6f, 193.0f, 36.25f}, {-114.5f, 193.06f, 37.3f}, M_SASH, ALU);
      { size_t v0 = w.st.v.size(); Fr q(w, -114.5f, 193.05f, PI); q.on({200, 206, 210}); w.st.quad({0, 0, 36.4f}, {-13.6f, 0, 36.4f + 7.24f}, {-13.6f, 0, 36.4f + 8.2f}, {0, 0, 37.45f}, M_SASH); w.st.quad({-13.6f, 0, 36.4f + 7.24f}, {0, 0, 36.4f}, {0, 0, 37.45f}, {-13.6f, 0, 36.4f + 8.2f}, M_SASH); q.off(); r.light(v0, .03f, .3f, r.win); }
      for (float x : {PX[1], PX[2]}) r.box({x - .25f, 197.2f, 36.25f}, {x + .25f, 197.7f, 43.6f}, M_SASH, {224, 220, 214}, 48);
      n.clear(.3f, len - .5f, 36.25f, 43.6f, .75f, {232, 236, 240}); f.clear(.75f, xe, 36.25f, 43.6f, .5f, {232, 236, 240}); for (Fr* q : {&n, &f}) { const float y = q == &n ? .75f : .5f, A = q == &n ? 0.f : .75f, L = q == &n ? len - .5f : xe; int c = std::max(1, int((L - A) / 1.6f + .5f)); q->box(A - (A > 0 ? .5f : 0.f), L + (A > 0 ? 0.f : .5f), y - .5f, y + .1f, 39.94f, 40.10f, M_SASH, ALU); q->box(A, L, y - .06f, y + .05f, 36.0f, 36.33f, M_SASH, {120, 122, 126}); for (int k = 0; k <= c; k++) q->box(A + (L - A) * k / c - .035f, A + (L - A) * k / c + .035f, y - .09f, y + .05f, 36.1f, 43.65f, M_SASH, {160, 164, 168}, NOB | 16 | 32); }
      for (float x : {8.0f, 9.7f, 11.4f}) { for (float q : {-.78f, .78f}) n.box(x + q - .05f, x + q + .05f, .55f, .78f, 36.2f, 39.95f, M_SASH, {70, 72, 76}, NOB | 16); n.box(x - .02f, x + .02f, .62f, .78f, 36.2f, 39.95f, M_SASH, {70, 72, 76}, NOB | 16); for (float q : {-.13f, .13f}) n.box(x + q - .016f, x + q + .016f, .56f, .62f, 37.0f, 38.1f, M_CHROME); } }
    // granite above the corner entrance, then plain braced panels up to the first ledge of the truss
    sawtooth(n, 0, len, 43.65f, 46.4f, .92f, GRAN); sawtooth(f, 0, xe, 43.65f, 47.1f, .92f, GRAN); n.box(0, len, -.24f, .3f, 46.35f, 46.55f, M_SASH, ALU); boxW(w, {XW + .1f, 193.0f, 43.60f}, {XE - .1f, YN - .1f, 43.68f}, M_PINKGRANITE, GRAN, 32);
    { for (int k = 0; k < 3; k++) { brace(f, X(PY[9 - k]) + .16f, X(PY[8 - k]) - .16f, 47.32f, 53.05f, true, 'N'); brace(n, XE - PX[3 - k] + .16f, XE - PX[2 - k] - .16f, 46.58f, 53.05f, k == 1, 0); } for (int k = 0; k <= 3; k++) { float x = X(PY[9 - k]); f.box(x - (k ? .19f : .02f), x + .19f, -.17f, .2f, 47.3f, 53.1f, M_SASH, ALU, NOB | 16 | 32); x = XE - PX[3 - k]; n.box(x - (k ? .19f : .02f), x + (k < 3 ? .19f : .02f), -.17f, .2f, 46.5f, 53.1f, M_SASH, ALU, NOB | 16 | 32); } }
}
// ---- roof: plant behind a screen set back from the edge
void roof(World& w) {
    boxW(w, {XW + .3f, YS + .3f, 104.8f}, {XE - .3f, YN - .3f, 104.92f}, M_ROOFTAR); auto wall = [&](float x, float y, float yaw, float L, float z0, float z1, Tint t) { Fr f(w, x, y, yaw); f.quad(0, L, z0, z1, 0, M_SASH, t); int n = int((z1 - z0) / .55f); for (int k = 1; k <= n; k++) f.box(0, L, -.06f, .0f, z0 + (z1 - z0) * k / n - .10f, z0 + (z1 - z0) * k / n, M_SASH, {uint8_t(t.r + 26), uint8_t(t.g + 26), uint8_t(t.b + 26)}, NOB | 1 | 2); int p = int(L / 6.4f + .5f); for (int k = 0; k <= p; k++) f.box(L * k / p - .06f, L * k / p + .06f, -.09f, .02f, z0, z1, M_SASH, ALU, NOB | 16); };
    const float x0 = -115.2f, x1 = -101.2f, y0 = 142.0f, y1 = 196.5f, z0 = 104.9f, z1 = 109.3f; const Tint T{146, 154, 162}; wall(x0, y0, 0, x1 - x0, z0, z1, T); wall(x1, y0, PI / 2, y1 - y0, z0, z1, T); wall(x1, y1, PI, x1 - x0, z0, z1, T); wall(x0, y1, -PI / 2, y1 - y0, z0, z1, T);
    boxW(w, {x0 + .05f, y0 + .05f, z0}, {x1 - .05f, y0 + .15f, z1}, M_SASH, T, 4); boxW(w, {x0 + .05f, y1 - .15f, z0}, {x1 - .05f, y1 - .05f, z1}, M_SASH, T, 8); boxW(w, {x0 + .05f, y0, z0}, {x0 + .15f, y1, z1}, M_SASH, T, 1); boxW(w, {x1 - .15f, y0, z0}, {x1 - .05f, y1, z1}, M_SASH, T, 2);
    boxW(w, {-114.6f, 178.8f, z0}, {-101.8f, 186.4f, 109.25f}, M_SASH, {170, 174, 178}, 16); boxW(w, {-113.2f, 146.f, z0}, {-104.0f, 155.6f, 107.5f}, M_SASH, {168, 172, 174}, 16); boxW(w, {-113.6f, 158.f, z0}, {-108.4f, 173.f, 108.6f}, M_SASH, {176, 178, 180}, 16); boxW(w, {-106.8f, 158.f, z0}, {-102.6f, 176.f, 107.5f}, M_SASH, {160, 164, 168}, 16); boxW(w, {-113.f, 188.f, z0}, {-103.4f, 195.f, 107.9f}, M_SASH, {170, 172, 176}, 16);
    w.st.tint = {130, 134, 138}; for (float y : {160.4f, 165.5f, 170.6f}) w.st.lathe({{1.7f, 0}, {1.7f, 1.0f}, {1.5f, 1.0f}, {1.5f, .3f}, {0, .25f}}, 16, {-111.f, y, 108.6f}, M_SASH); for (float x : {-110.8f, -105.8f}) w.st.lathe({{1.6f, 0}, {1.6f, 1.2f}, {1.4f, 1.2f}, {1.4f, .4f}, {0, .3f}}, 16, {x, 192.f, 107.9f}, M_SASH); w.st.tint = {};
}
// ---- bridges to Chandler and Pupin, and the low wing on the delivery yard
void bridges(World& w) {
    auto glazed = [&](Fr f, float L, float z0, float z1, int n, const std::vector<float>& rails, Tint gl) { float p = L / n; for (int k = 0; k < n; k++) f.put("nc_tint", p * k, p * (k + 1), z0, z1, 0, gl); for (int k = 0; k <= n; k++) f.box(p * k - .03f, p * k + .03f, -.05f, .02f, z0, z1, M_SASH, MUL, NOB | 16 | 32); for (float z : rails) f.box(-.04f, L + .04f, -.10f, .03f, z - .05f, z + .05f, M_SASH, ALU, NOB); };
    // Chandler: one storey high up, the sky open beneath it; its west side runs askew
    { const float z0 = 69.0f, z1 = 74.0f, y0 = 134.45f; const vec2 a{-101.2f, y0}, b{-101.2f, YS + .3f}, c{-106.9f, YS + .3f}, d{-109.9f, y0}; Fr e(w, a.x, a.y, PI / 2); vec2 q = normalize(d - c); float L = length(d - c); Fr v(w, c.x, c.y, std::atan2(q.y, q.x));
      for (auto& f : {std::pair<Fr*, float>{&e, b.y - a.y}, std::pair<Fr*, float>{&v, L}}) { Fr& g = *f.first; const float l = f.second; glazed(g, l, z0 + 1.2f, z1 - .35f, 3, {z0 + 1.25f, z1 - 1.2f}, {52, 66, 76}); g.box(-.1f, l + .1f, -.08f, .3f, z1 - .4f, z1, M_SASH, ALU, 0); g.box(-.1f, l + .1f, -.10f, .3f, z0, z0 + .42f, M_SASH, ALU, 0); g.quad(0, l, z0 + .4f, z0 + 1.2f, .05f, M_SASH, {110, 118, 130}); g.box(0, l, -.05f, .1f, z0 + .78f, z0 + 1.12f, M_SASH, {204, 212, 222}, NOB); g.box(-.02f, .40f, -.07f, .2f, z0, z1, M_SASH, ALU, NOB); }
      for (float z : {z0 + .02f, z1 - .02f}) { std::vector<vec3> p{{a.x, a.y, z}, {b.x, b.y, z}, {c.x, c.y, z}, {d.x, d.y, z}}; if (z < 70) std::reverse(p.begin(), p.end()); w.st.tint = z < 70 ? Tint{150, 146, 146} : W1; w.st.poly(p, z < 70 ? M_SASH : M_ROOFTAR); w.st.tint = {}; } }
    // Pupin: a glazed stack with lines at every metre
    { const float x0 = XE, x1 = -91.45f, y0 = 185.0f, y1 = 193.3f, z0 = 53.0f, z1 = 74.75f; std::vector<float> R; for (float z = z0 + .95f; z < z1 - .5f; z += .95f) R.push_back(z); Fr n(w, x1, y1, PI), s(w, x0, y0, 0); glazed(n, x1 - x0, z0, z1, 4, R, {48, 78, 82}); glazed(s, x1 - x0, 65.3f, z1, 4, R, {48, 78, 82}); Fr t(w, x0, 182.4f, 0); std::vector<float> Q; for (float z : R) if (z < 65) Q.push_back(z); glazed(t, x1 - x0, z0, 65.3f, 4, Q, {48, 78, 82});
      boxW(w, {x0, y0 - .05f, z1}, {x1, y1 + .1f, z1 + .35f}, M_SASH, ALU, 16); boxW(w, {x0, 182.3f, 65.3f}, {x1, y0 + .1f, 65.5f}, M_SASH, ALU, 16); boxW(w, {x0, 182.4f, z0 - .3f}, {x1, y1, z0}, M_SASH, {180, 180, 180}, 0); boxW(w, {x0, y0 + .2f, 36.0f}, {x1, y0 + .6f, z0}, M_PINKGRANITE, GRAN, 16); }
    {     // low wing: concrete base in the yard, glazed room above it
        boxW(w, {-98.4f, 133.0f, 37.0f}, {-82.6f, 136.7f, 50.9f}, M_CONCRETE, {214, 208, 200}, 16); boxW(w, {-98.4f, 132.8f, 50.9f}, {-82.4f, 136.7f, 51.25f}, M_CONCRETE, {232, 230, 224}); boxW(w, {-98.4f, 136.4f, 52.35f}, {-84.6f, 140.7f, 52.85f}, M_CONCRETE, {232, 230, 224}); boxW(w, {-97.9f, 136.7f, 46.0f}, {-85.0f, 140.1f, 47.1f}, M_GRANITE, {180, 178, 174}, 16);
        Rng g(77); Fr n(w, -85.0f, 140.1f, PI), e(w, -85.0f, 136.7f, PI / 2); for (int k = 0; k < 7; k++) n.put("win_fixed2", 1.843f * k, 1.843f * (k + 1), 47.1f, 52.35f, .05f, {128, 132, 132}, k % 3 == 1 ? litSeed(g) : -1.f); for (int k = 0; k < 2; k++) e.put("win_fixed2", 1.7f * k, 1.7f * (k + 1), 47.1f, 52.35f, .05f, {128, 132, 132}); n.quad(0, 12.9f, 46.9f, 52.4f, .3f, M_DARK); e.quad(0, 3.4f, 46.9f, 52.4f, .3f, M_DARK); }
}
void build(World& w) {
    hero(w, 1084477)->hero = true; kit(w); const float L = YN - YS, W = XE - XW;
    const std::vector<float> xe{PY[0] - YS, PY[1] - YS, PY[2] - YS, PY[3] - YS, PY[4] - YS, PY[5] - YS, PY[6] - YS, PY[7] - YS, PY[8] - YS, L}, xs{0, PX[1] - XW, PX[2] - XW, W}; std::vector<float> xw, xn; for (int k = 9; k >= 0; k--) xw.push_back(YN - PY[k]); for (int k = 3; k >= 0; k--) xn.push_back(XE - PX[k]);
    Fr E(w, XE, YS, PI / 2), N(w, XE, YN, PI), V(w, XW, YN, -PI / 2), S(w, XW, YS, 0);
    // storeys from the top; Z and N are braced bays, the letter showing which way the diagonal runs; w glazed, o and y glazed with an orange or yellow light behind, L screen of the plant storeys
    truss(E, xe, {"wwwwwZNLL", "     wwLL", "     wNwN", "     wwww", "     wwNw", "     ZyNw", "     ZNNw", "     ZNNN", "     ZNNN"}, 11, 'Z');
    truss(V, xw, {"LLwNwwwww", "LLZNwwwwZ", "ZwwNwNwwZ", "wwwwNwwZZ", "wZwNwwwwo", "wwwwNwwZZ", "wwwNwNwZZ", "ZwwNNwZwZ", "ZZZNNNZZZ"}, 12, 'N', true);
    truss(N, xn, {"LLL", "LLL", "wZw", "wZw", "Nww", "wZw", "Nww", "wwN", "wZN"}, 13, 0);
    truss(S, xs, {"ZNZ", "Zw ", "oN ", "Zw ", "Zw ", "ZN ", "Zw ", "ZN ", "Zw "}, 14, 'Z');
    glassWall(w); campusSide(w); streetSide(w); roof(w); bridges(w);
    // fascia and coping
    for (auto& q : {std::pair<Fr*, float>{&E, L}, {&N, W}, {&V, L}, {&S, W}}) { q.first->box(-.25f, q.second + .25f, -.25f, .4f, ZT - .1f, ZT + .32f, M_SASH, ALU, 0); q.first->box(-.02f, q.second + .02f, -.02f, .4f, ZT + .32f, ZR, M_SASH, {196, 200, 206}, 0); }
    // masses behind the skins
    boxW(w, {XW + .35f, YS + .35f, 59.4f}, {XE - .35f, YN - .35f, 104.9f}, M_DARK, W1, 32); boxW(w, {XW + .6f, YS + .35f, 44.0f}, {-106.45f, YN - .35f, 59.4f}, M_DARK); boxW(w, {-106.45f, PY[5] + .1f, 53.4f}, {XE - .35f, YN - .35f, 59.4f}, M_DARK); boxW(w, {-106.45f, 185.05f, 44.0f}, {XE - .35f, YN - .35f, 53.4f}, M_DARK); boxW(w, {-110.1f, YS + .35f, 36.0f}, {XL - .1f, 189.5f, 46.9f}, M_DARK); boxW(w, {-106.45f, YS + .35f, 46.9f}, {-104.0f, 143.8f, 59.3f}, M_DARK);
    boxW(w, {XW + .0f, YS, 36.0f}, {-104.0f, YS + .3f, 53.2f}, M_PINKGRANITE, GRAN, 16); boxW(w, {-104.0f, YS, 36.0f}, {XL, YS + .3f, 47.0f}, M_PINKGRANITE, GRAN, 16); boxW(w, {-104.0f, YS, 46.6f}, {XL, 143.9f, ZF}, M_GRANITE, {190, 186, 184}, 16); boxW(w, {XE - .3f, YS, 36.0f}, {XE, YN, 46.6f}, M_PINKGRANITE, GRAN, 16 | 32); boxW(w, {XE - .3f, 185.0f, 46.6f}, {XE, YN, 53.2f}, M_PINKGRANITE, GRAN, 16);
}
Own reg({1084477}, build);
}
