// Kent Hall with the Starr East Asian Library (McKim, Mead & White 1910), BIN 1082159: the brick hall north of College Walk at Amsterdam Avenue.
// Bay edges and storey levels were solved from the reference walk (seconds 260, 924, 1024, 1028, 1204, 1228, 1232) and, for the College Walk
// side that trees hide in the walk, from a c. 1916 bird's-eye photograph (Library of Congress) fitted to the same corners.
//   belt 45.50 | ledge 46.45 | plinth cap 47.50 | main floor to 54.50 | sill course 54.97 | second floor 55.05-57.85 | flat arches 58.20-59.50 | string course to 60.20 |
//   third floor in stone frames 60.20-63.30 | sill course 64.00-64.50 | attic 64.62-65.92 | flat arches 66.00-66.95 | cornice, copper gutter to 68.35, ridge 71.8
// Every bay is a brick panel between rusticated piers. South: 3 + 1 + 5 + 1 + 3 bays, the five behind six engaged Ionic columns. North: 3 + 1 bays either side of a free portico
// of four columns. Ends: 3 bays, the middle one a Venetian window.
#include "campus.h"
namespace {
const float X0 = 55.1f, X1 = 117.7f, Y0 = -88.88f, Y1 = -72.1f, L = X1 - X0, D = Y1 - Y0, HL = L / 2, HD = D / 2, XC = (X0 + X1) / 2;
const float ZP = 47.50f, ZA = 54.50f, ZB = 54.97f, ZC = 58.20f, ZS = 59.50f, ZT = 60.20f, ZF = 64.00f, ZG = 64.50f, ZH = 66.00f, ZCOR = 66.95f, ZEAVE = 68.30f;
const float RS = .44f, RN = .19f, TC = 13.77f;                           // the middle of the south and north sides stands back behind the pavilions, which end at TC
const float BAY[3] = {28.10f, 22.55f, 17.13f}, EDGE[6] = {29.90f, 26.30f, 25.00f, 20.10f, 18.92f, 15.35f}, SP = 4.36f;      // bay centres and edges from the middle; column spacing
const float PED = .56f, ZL = 46.42f;                                     // podium in front of the wall; landing of the portico
const Tint ST{228, 220, 212}, ST2{217, 209, 201}, STD{204, 195, 188}, STX{118, 110, 106}, STN{132, 116, 106}, GRB{255, 226, 206}, BK{255, 250, 236}, SA{196, 196, 188}, SAG{150, 152, 142}, DK{40, 40, 38}, CU{250, 226, 204}, BLK{26, 26, 28}, WINE{66, 26, 26}, BRASS{190, 150, 84};
const Mat LM = M_LIMESTONE;
enum { NOB = 8 };                                                        // boxes never show the side that is in the wall
std::vector<float> joints(float z0, float z1) {                          // courses of the rusticated piers: joints of the photograph, .52 m apart, .45 beside the flat arches
    static const std::vector<float> J = [] { std::vector<float> j; for (int k = 0; k < 19; k++) j.push_back(48.24f + .52f * k); for (float z : {58.05f, 58.50f, 58.95f, 59.50f}) j.push_back(z); for (int k = 0; k < 7; k++) j.push_back(60.40f + .52f * k); for (float z : {64.0f, 64.5f, 65.06f, 65.54f, 66.02f, 66.48f}) j.push_back(z); return j; }();
    std::vector<float> r{z0}; for (float z : J) if (z > z0 + .12f && z < z1 - .12f) r.push_back(z); r.push_back(z1); return r;
}
// ---- parts ---------------------------------------------------------------------------
struct Part { MeshBuilder k[3]; int n = 3; };
// Parts are built at real size round the middle of their opening; hw and hh only tell the room shader how large the window is.
void reg3(World& w, const char* name, Part& p, float d0, float d1, float d2, float rad, bool shadow = true, bool collide = false) {
    Proto q; q.name = name; q.nlod = p.n; q.dist[0] = d0; q.dist[1] = d1; q.dist[2] = d2; q.radius = rad; q.shadow = shadow; q.collide = collide;
    for (int l = 0; l < p.n; l++) { for (auto& v : p.k[l].v) { v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = 0; } q.lod[l].v = p.k[l].v; q.lod[l].i = p.k[l].i; } w.addProto(std::move(q));
}
void sash(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int l, Tint t, float zm = -99, float fr = .055f) {   // one double-hung pair; y = outer face of the frame, zm the meeting rail
    if (zm < z0) zm = (z0 + z1) / 2; b.tint = {}; float g = y + .05f;
    if (l == 2) { b.quad({x0, g, z0}, {x1, g, z0}, {x1, g, z1}, {x0, g, z1}, M_GLASS); b.tint = t; b.quad({x0, y, zm - .04f}, {x1, y, zm - .04f}, {x1, y, zm + .04f}, {x0, y, zm + .04f}, M_SASH); for (float x : {x0, x1 - fr}) b.quad({x, y, z0}, {x + fr, y, z0}, {x + fr, y, z1}, {x, y, z1}, M_SASH); b.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z0 + fr}, {x0, y, z0 + fr}, M_SASH); b.tint = {}; return; }
    b.quad({x0, g, zm}, {x1, g, zm}, {x1, g, z1}, {x0, g, z1}, M_GLASS); b.quad({x0, g + .045f, z0}, {x1, g + .045f, z0}, {x1, g + .045f, zm}, {x0, g + .045f, zm}, M_GLASS); b.tint = t;
    b.box({x0, y, z0}, {x0 + fr, y + .1f, z1}, M_SASH, NOB | 16 | 32 | 1); b.box({x1 - fr, y, z0}, {x1, y + .1f, z1}, M_SASH, NOB | 16 | 32 | 2); b.box({x0, y, z0}, {x1, y + .1f, z0 + fr * 1.3f}, M_SASH, NOB | 16 | 1 | 2); b.box({x0, y, z1 - fr}, {x1, y + .1f, z1}, M_SASH, NOB | 32 | 1 | 2);
    float s = .045f, a = x0 + fr, c = x1 - fr; b.box({a, y + .025f, zm - .03f}, {c, y + .07f, zm + .03f}, M_SASH, NOB | 1 | 2);
    if (l == 0) for (int u = 0; u < 2; u++) { float yy = y + (u ? .025f : .07f), q0 = u ? zm : z0 + fr, q1 = u ? z1 - fr : zm; b.box({a, yy, q0}, {a + s, yy + .03f, q1}, M_SASH, NOB | 1 | 16 | 32); b.box({c - s, yy, q0}, {c, yy + .03f, q1}, M_SASH, NOB | 2 | 16 | 32); if (!u) b.box({a, yy, q0}, {c, yy + .03f, q0 + s * 1.5f}, M_SASH, NOB | 1 | 2 | 16); }
    b.tint = {};
}
struct Ring { float r, zs, y; };                                        // surface lofted between rings that run up one jamb, round the arch and down the other: radius, springing, depth; outer ring first
void archLoft(MeshBuilder& b, const std::vector<Ring>& R, float zb, int S, Mat m, float a0 = 0, float a1 = PI, bool jambs = true) {
    for (size_t q = 0; q + 1 < R.size(); q++) {
        Ring A = R[q], B = R[q + 1]; float dr = B.r - A.r, dy = B.y - A.y, len = std::sqrt(dr * dr + dy * dy); if (len < 1e-5f) continue; float nr = -dy / len, ny = dr / len; uint32_t base = uint32_t(b.v.size()); int n = 0;
        auto pt = [&](float ca, float sa, bool foot) { for (int e = 0; e < 2; e++) { const Ring& G = e ? B : A; b.vert({ca * G.r, G.y, foot ? zb : G.zs + sa * G.r}, {ca * nr, ny, sa * nr}, 0, 0, m); } n++; };
        if (jambs) pt(1, 0, true); for (int s = 0; s <= S; s++) { float a = a0 + (a1 - a0) * s / S; pt(std::cos(a), std::sin(a), false); } if (jambs) pt(-1, 0, true);
        for (int s = 0; s + 1 < n; s++) { uint32_t o = base + s * 2; for (auto t : {std::array<uint32_t, 3>{o, o + 1, o + 2}, std::array<uint32_t, 3>{o + 2, o + 1, o + 3}}) { vec3 p0 = b.v[t[0]].p, p1 = b.v[t[1]].p, p2 = b.v[t[2]].p, nn = unpackN(b.v[t[0]].n) + unpackN(b.v[t[1]].n) + unpackN(b.v[t[2]].n); if (dot(cross(p1 - p0, p2 - p0), nn) < 0) std::swap(t[1], t[2]); b.i.insert(b.i.end(), {t[0], t[1], t[2]}); } }
    }
}
void slabPoly(MeshBuilder& b, const std::vector<vec2>& p, float y0, float y1, Mat m) {      // flat stone with vertical front y0 and edges running back to y1; p counter-clockwise from the front
    std::vector<vec3> f; for (auto& q : p) f.push_back({q.x, y0, q.y}); b.poly(f, m); for (size_t k = 0; k < p.size(); k++) { vec2 a = p[k], c = p[(k + 1) % p.size()]; b.quad({a.x, y1, a.y}, {c.x, y1, c.y}, {c.x, y0, c.y}, {a.x, y0, a.y}, m); }
}
// flat arch: wedge stones fanning out from a point below, clipped to the panel x0..x1, z0..z1, with open joints; the key stands forward
void flatArch(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int n, float R, Tint t, Tint tk, float pr = .07f, float keyUp = 0) {
    const float xc = (x0 + x1) / 2, zc = z0 - R; auto clip = [](std::vector<vec2> p, int ax, float v, bool lo) { std::vector<vec2> r; for (size_t k = 0; k < p.size(); k++) { vec2 a = p[k], c = p[(k + 1) % p.size()]; float da = (ax ? a.y : a.x) - v, dc = (ax ? c.y : c.x) - v; if (!lo) da = -da, dc = -dc; if (da >= 0) r.push_back(a); if (da * dc < 0) r.push_back(a + (c - a) * (da / (da - dc))); } return r; };
    b.tint = STX; b.quad({x0, y - .004f, z0}, {x1, y - .004f, z0}, {x1, y - .004f, z1}, {x0, y - .004f, z1}, LM);
    for (int k = 0; k < n; k++) {
        float g = .011f, a = x0 + (x1 - x0) * k / n + (k ? g : 0), c = x0 + (x1 - x0) * (k + 1) / n - (k + 1 < n ? g : 0), f = (z1 + 3 - zc) / R; bool key = k == n / 2; auto up = [&](float x) { return xc + (x - xc) * f; };
        std::vector<vec2> p{{a, z0}, {c, z0}, {k + 1 == n ? x1 + 9 : up(c), z1 + 3}, {k == 0 ? x0 - 9 : up(a), z1 + 3}}; p = clip(p, 0, x0, true); p = clip(p, 0, x1, false); p = clip(p, 1, z1 + (key ? keyUp : 0), false); if (p.size() < 3) continue;
        b.tint = key ? tk : (k * 5 + int(std::fabs(x0) * 3)) % 4 == 0 ? ST2 : ST; slabPoly(b, p, y - pr - (key ? .05f : 0), y, LM);
    }
    b.tint = {}; (void)t;
}
void arcStone(MeshBuilder& b, float zs, float r0, float r1, float a0, float a1, float y0, float y1, int S) {      // voussoir of a round arch centred on x = 0
    for (int s = 0; s < S; s++) { float a = a0 + (a1 - a0) * s / S, c = a0 + (a1 - a0) * (s + 1) / S; auto P = [&](float r, float t, float y) { return vec3{r * std::cos(t), y, zs + r * std::sin(t)}; }; b.quad(P(r0, c, y0), P(r0, a, y0), P(r1, a, y0), P(r1, c, y0), LM); b.quad(P(r1, c, y0), P(r1, a, y0), P(r1, a, y1), P(r1, c, y1), LM); }
    for (int e = 0; e < 2; e++) { float a = e ? a1 : a0; vec3 A{r0 * std::cos(a), y0, zs + r0 * std::sin(a)}, B{r1 * std::cos(a), y0, zs + r1 * std::sin(a)}, U{0, y1 - y0, 0}; if (e) b.quad(A, B, B + U, A + U, LM); else b.quad(B, A, A + U, B + U, LM); }
}
void jambStones(MeshBuilder& b, float xi, float xo, float z0, float z1, float zc, int s, float y) {      // toothed outer edge of a window surround: a block to each course, open joints between
    auto J = joints(z0 + zc, z1 + zc); for (size_t k = 0; k + 1 < J.size(); k++) { float a = J[k] - zc + (k ? .022f : 0), c = J[k + 1] - zc - (k + 2 < J.size() ? .022f : 0), p = s > 0 ? xi : -xo, q = s > 0 ? xo : -xi; b.box({p, y - .075f, a}, {q, y + .02f, c}, LM, NOB); }
}
// Great round-arched window: smooth splayed stone frame, toothed blocks round it, transom at the springing, fanlight, two pairs of sashes. Heights relative to zc.
const float ZW = 47.50f;                                                 // stone sills stand on the plinth cap; the glass starts .28 higher
void archWindow(World& w, const char* name, float Ro, float r, float crown, bool stones, float rev = .46f) {
    Part P; const float zc = 50.5f, z0 = ZW - zc, zs = crown - r - zc, zi = z0 + .26f, y1 = rev;
    for (int l = 0; l < 3; l++) {
        MeshBuilder& b = P.k[l]; int S = l == 0 ? 20 : l == 1 ? 12 : 8; b.tint = ST; float rm = r + .27f, yg = y1 - .09f;
        if (l < 2) archLoft(b, {{rm, zs, .02f}, {rm, zs, -.05f}, {rm - .03f, zs, -.07f}, {r + .06f, zs, -.07f}, {r + .02f, zs, -.05f}, {r, zs, -.02f}, {r, zs, y1}}, z0, S, LM); else archLoft(b, {{Ro, zs, .02f}, {Ro, zs, -.07f}, {r, zs, -.07f}, {r, zs, y1}}, z0, S, LM);
        if (l < 2 && stones) {
            b.tint = STX; archLoft(b, {{Ro - .02f, zs, .0f}, {Ro - .02f, zs, -.012f}, {rm - .01f, zs, -.012f}}, z0, S, LM); b.tint = ST; for (int s = -1; s <= 1; s += 2) jambStones(b, rm + .004f, Ro, z0, zs, zc, s, 0);
            const int N = 11; for (int k = 0; k < N; k++) { float g = .014f, a = PI * k / N + g, c = PI * (k + 1) / N - g; b.tint = k % 4 == 1 ? STD : ST; arcStone(b, zs, rm + .004f, Ro, a, c, -.075f, .02f, l ? 1 : 2); } }
        b.tint = ST; b.box({-r - .0f, -.02f, z0}, {r + .0f, y1 + .1f, zi - .05f}, LM, NOB | 1 | 2 | 32); b.box({-r, .04f, zi - .05f}, {r, y1 + .1f, zi}, LM, NOB | 1 | 2 | 32);
        const float mu = .075f, zt = zs - .22f; b.tint = SAG; b.box({-r, yg - .06f, zt}, {r, y1 + .1f, zt + .22f}, M_SASH, NOB | 1 | 2); if (l < 2) b.box({-r, yg - .11f, zt + .15f}, {r, yg, zt + .20f}, M_SASH, NOB | 1 | 2); b.tint = SA; b.box({-mu, yg - .05f, zi}, {mu, y1 + .1f, zt}, M_SASH, NOB | 16 | 32);
        for (int s = -1; s <= 1; s += 2) sash(b, s < 0 ? -r : mu, s < 0 ? -mu : r, zi, zt, yg - .02f, l, SA, 50.0f - zc);
        { b.tint = {}; std::vector<vec3> p; for (int s = 0; s <= S; s++) { float a = PI * s / S; p.push_back({r * std::cos(a), yg + .06f, zs + r * std::sin(a)}); } b.poly(p, M_GLASS); b.tint = SA;
          if (l < 2) { archLoft(b, {{r, zs, yg}, {r - .06f, zs, yg}, {r - .06f, zs, yg + .06f}}, zs, S, M_SASH, 0, PI, false); archLoft(b, {{.30f, zs, yg + .015f}, {.255f, zs, yg + .015f}}, zs, 8, M_SASH, 0, PI, false); for (int k = 1; k < 8; k++) { float a = PI * k / 8; vec3 d{std::cos(a), 0, std::sin(a)}, u{-std::sin(a) * .016f, 0, std::cos(a) * .016f}, A{0, yg + .02f, zs}; vec3 p0 = A + d * .28f, p1 = A + d * (r - .05f); b.quad(p0 + u, p0 - u, p1 - u, p1 + u, M_SASH); } } }
        b.tint = {};
    }
    reg3(w, name, P, 34, 110, 1e9f, 4.2f);
}
struct Win { int n = 1; float mull = .3f; float sur = 0, lint = 0, shelf = 0; Tint t = SA; float rev = .22f; bool grid = false, ear = false; };
void flatWindow(World& w, const char* name, float W, float H, const Win& o) {            // W x H opening with n sash pairs; optional moulded stone frame with a shelf cornice
    Part P; float hw = W / 2, hh = H / 2; Mat m = LM;
    for (int l = 0; l < 3; l++) {
        MeshBuilder& b = P.k[l]; float pw = (W - o.mull * (o.n - 1)) / o.n; for (int k = 0; k < o.n; k++) { float x = -hw + k * (pw + o.mull); sash(b, x, x + pw, -hh, hh, o.rev - .1f, l, o.t); if (k) { b.tint = o.t; b.box({x - o.mull, o.rev - .14f, -hh}, {x, o.rev, hh}, M_SASH, NOB | 16 | 32); } } b.tint = ST;
        if (o.sur > 0) { float s = o.sur, t = hh + o.lint; for (int e = -1; e <= 1; e += 2) { float a = e < 0 ? -hw - s : hw, c = a + s, in = e < 0 ? c : a; b.box({a, -.05f, -hh}, {c, .02f, t}, m, NOB | 16 | 32); if (l < 2) { b.box({std::min(in, in + e * .09f), -.085f, -hh}, {std::max(in, in + e * .09f), -.04f, hh + .09f}, m, NOB | 16); float ou = e < 0 ? a : c - .08f; b.box({ou, -.10f, -hh}, {ou + .08f, -.04f, t}, m, NOB | 16 | 32); b.box({in - (e < 0 ? 0 : .02f), -.05f, -hh}, {in + (e < 0 ? .02f : 0), o.rev - .08f, hh}, m, NOB | 16 | 32 | 4); } }
            b.box({-hw, -.05f, hh}, {hw, .02f, t}, m, NOB | 32 | 1 | 2); if (l < 2) { b.box({-hw, -.085f, hh}, {hw, -.04f, hh + .09f}, m, NOB | 1 | 2); b.box({-hw - s, -.10f, t - .08f}, {hw + s, -.04f, t}, m, NOB); if (o.ear) slabPoly(b, {{-.34f, t - .01f}, {.34f, t - .01f}, {.24f, t + .07f}, {-.24f, t + .07f}}, -.10f, .02f, m); } }
        if (o.shelf > 0) { float t = hh + o.lint, s = hw + o.sur; b.tint = STD; b.box({-s - .02f, -.15f, t}, {s + .02f, .02f, t + o.shelf * .35f}, m, NOB); b.tint = STX; b.box({-s - .13f, -.36f, t + o.shelf * .35f}, {s + .13f, .02f, t + o.shelf * .8f}, m, NOB); if (l < 2) b.box({-s - .08f, -.30f, t + o.shelf * .8f}, {s + .08f, .02f, t + o.shelf}, m, NOB); }
        if (o.grid && l < 2) { b.tint = {}; float y = -.02f; for (int k = 0; k <= 7; k++) { float x = -hw + .03f + (W - .06f) * k / 7; b.box({x - .011f, y, -hh}, {x + .011f, y + .022f, hh}, M_IRON, NOB | 16 | 32); } for (int k = 0; k <= 5; k++) { float z = -hh + .03f + (H - .06f) * k / 5; b.box({-hw, y, z - .012f}, {hw, y + .022f, z + .012f}, M_IRON, NOB | 1 | 2); } }
        b.tint = {};
    }
    reg3(w, name, P, 30, 105, 1e9f, std::max(hw + o.sur, hh + o.lint) + .6f);
}
// Main-floor window with a square head: smooth stone margin, toothed blocks, a flat arch of wedge stones on top
void rectWindow(World& w, const char* name, float W, float sur, float zTop, float lint) {
    Part P; const float zc = 49.6f, z0 = ZW - zc, zi = z0 + .26f, z1 = zTop - zc, hw = W / 2, rev = .40f, yg = rev - .09f, in = std::min(.24f, sur * .5f);
    for (int l = 0; l < 3; l++) {
        MeshBuilder& b = P.k[l]; b.tint = ST;
        for (int s = -1; s <= 1; s += 2) { float a = s < 0 ? -hw - (l < 2 ? in : sur) : hw, c = s < 0 ? -hw : hw + (l < 2 ? in : sur); b.box({a, -.06f, z0}, {c, .02f, z1}, LM, NOB | 32 | 16); float x = s * hw; if (s < 0) b.quad({x, -.06f, z0}, {x, rev, z0}, {x, rev, z1}, {x, -.06f, z1}, LM); else b.quad({x, rev, z0}, {x, -.06f, z0}, {x, -.06f, z1}, {x, rev, z1}, LM); if (l < 2) { b.tint = STX; float p = s < 0 ? -hw - sur + .02f : hw + in, q = s < 0 ? -hw - in : hw + sur - .02f; b.quad({p, -.012f, z0}, {q, -.012f, z0}, {q, -.012f, z1}, {p, -.012f, z1}, LM); b.tint = ST; jambStones(b, hw + in + .004f, hw + sur, z0, z1, zc, s, 0); } }
        if (l < 2) flatArch(b, -hw - sur, hw + sur, z1, z1 + lint, 0, 9, W * .75f, ST, ST, .07f, .06f); else b.box({-hw - sur, -.07f, z1}, {hw + sur, .02f, z1 + lint}, LM, NOB); b.tint = ST; b.quad({-hw, rev, z1}, {hw, rev, z1}, {hw, -.07f, z1}, {-hw, -.07f, z1}, LM);
        b.box({-hw, -.02f, z0}, {hw, rev + .1f, zi - .05f}, LM, NOB | 1 | 2 | 32); b.box({-hw, .04f, zi - .05f}, {hw, rev + .1f, zi}, LM, NOB | 1 | 2 | 32);
        sash(b, -hw, hw, zi, z1, yg - .02f, l, SA, 50.0f - zc); if (l < 2) { b.tint = SA; b.box({-.022f, yg + .0f, zi}, {.022f, yg + .06f, z1}, M_SASH, NOB | 16 | 32); } b.tint = {};
    }
    reg3(w, name, P, 34, 110, 1e9f, 3.4f);
}
void parts(World& w) {
    archWindow(w, "kt_arch", 1.79f, 1.15f, 53.50f, true); archWindow(w, "kt_archd", 1.72f, 1.06f, 53.42f, true);
    rectWindow(w, "kt_rect", 1.60f, .59f, 51.56f, .60f); rectWindow(w, "kt_rectn", 1.24f, .39f, 51.56f, .60f);
    { Win o; flatWindow(w, "kt_2", 1.58f, 2.8f, o); flatWindow(w, "kt_2b", 1.85f, 2.8f, o); flatWindow(w, "kt_2d", 1.15f, 2.8f, o); }
    { Win o; o.sur = .44f; o.lint = .60f; o.ear = true; flatWindow(w, "kt_3", 1.47f, 3.1f, o); o.ear = false; o.shelf = .32f; o.sur = .56f; flatWindow(w, "kt_3b", 1.47f, 3.1f, o); Win n; flatWindow(w, "kt_3d", 1.24f, 3.0f, n); }
    { Win o; flatWindow(w, "kt_4", 1.42f, 1.30f, o); flatWindow(w, "kt_4d", 1.18f, 1.30f, o); Win p; p.sur = .42f; p.lint = .36f; flatWindow(w, "kt_3p", 1.42f, 1.55f, p); }
    { Win o; o.t = SAG; o.rev = .34f; flatWindow(w, "kt_side", .86f, 4.10f, o); }
    { Win o; o.n = 2; o.mull = .07f; o.t = DK; o.rev = .30f; o.grid = true; flatWindow(w, "kt_base", 1.30f, 2.25f, o); }
    { Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; b.tint = ST; float r = .075f; std::vector<vec2> p{{r * .8f, 0}, {r * .8f, .05f}, {r * .5f, .08f}, {r * 1.05f, .20f}, {r * .95f, .27f}, {r * .45f, .45f}, {r * .8f, .51f}, {r * .8f, .56f}}; if (l) p = {{r * .7f, 0}, {r, .22f}, {r * .5f, .44f}, {r * .8f, .56f}}; b.lathe(p, l ? 5 : 10, {0, 0, 0}, LM, PI, 2 * PI); } reg3(w, "kt_baluster", P, 40, 1e9f, 0, .7f, false); }
    {   // plain sheet of glass sized by the instance, for doors: its seed can be chosen, static glass picks its own blinds
        Proto q; q.name = "kt_pane"; q.nlod = 1; q.dist[0] = 1e9f; q.radius = 1.6f; q.shadow = false; MeshBuilder b; b.quad({-1, 0, -1}, {1, 0, -1}, {1, 0, 1}, {-1, 0, 1}, M_GLASS); const float U[4] = {-1, 1, 1, -1}, V[4] = {-1, -1, 1, 1}; for (int k = 0; k < 4; k++) { b.v[k].p = {0, 0, 0}; b.v[k].u = U[k]; b.v[k].v = V[k]; } q.lod[0].v = b.v; q.lod[0].i = b.i; w.addProto(std::move(q)); }
}
// the glass shader picks blinds from a hash of the seed; this finds a seed that leaves a pane bare and dark (lit < 0) or bare and lit
float bare(int k, int lit = -1) { auto h11 = [](float p) { p = p * .1031f - std::floor(p * .1031f); p *= p + 33.33f; p *= p + p; return p - std::floor(p); }; float s = .11f + .0137f * k; for (int i = 0; i < 60000; i++, s += .01713f) { s -= std::floor(s); float b = h11((s * 911 + 1) * 2.17f), r = h11((s * 911 + 1) * 1.93f); if (b > .62f && b < .84f && (lit < 0 ? r < .35f : r > .95f)) break; } return s; }
// ---- walls ---------------------------------------------------------------------------
void tag(MeshBuilder& b, size_t v0, float ch, float z0) { float ph = z0 / ch - std::floor(z0 / ch); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = uint8_t(clampf(ch * 100, 1, 255)); b.v[i].ex[1] = uint8_t(ph * 255); } }     // ashlar: course height and phase for the wall shader
struct Fc { Face f; World& w; MeshBuilder& b;
    void in(Tint t = {}) { b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = t; }
    void put(const char* n, float x, float y, float z, float W = 0, float H = 0, Tint t = {}, float seed = -1, float s = 1) { w.put(n, fp(f, x, y, z), f.yaw, W / 2, H / 2, t, s, seed); }
    void wall(float x0, float x1, float z0, float z1, std::vector<Opening> op, float rev, Mat m, Tint t, float y = 0, float ch = 0, float cz = 0) { std::sort(op.begin(), op.end(), [](const Opening& a, const Opening& c) { return a.x < c.x; }); in(t); size_t v0 = b.v.size(); b.wall(x0, x1, z0, z1, op, rev, m, y); if (ch > 0) tag(b, v0, ch, cz); }
    void box(vec3 a, vec3 c, Mat m, Tint t, int skip = NOB) { if (a.x > c.x) std::swap(a.x, c.x); in(t); b.box(a, c, m, skip); }
};
const float CH = .89f, CZ = 42.62f;                                      // base courses
Opening op(float x, float z0, float z1, float W, bool arch = false) { Opening o; o.x = x; o.z0 = z0; o.z1 = z1; o.hw = W / 2; o.arch = arch; return o; }
void pier(Fc& F, float x0, float x1, float z0, float z1, float y, float back, float pr = .075f) {      // rusticated pier: one block to a course over a dark ground
    if (x0 > x1) std::swap(x0, x1); F.box({x0 + .02f, y - .018f, z0}, {x1 - .02f, back, z1}, LM, STX, NOB | 16 | 32); auto J = joints(z0, z1); for (size_t k = 0; k + 1 < J.size(); k++) { bool band = std::fabs(J[k] - ZF) < .02f || std::fabs(J[k + 1] - ZB) < .06f; F.box({x0, y - pr - (band ? .012f : 0), J[k] + (k ? .022f : 0)}, {x1, back, J[k + 1] - (k + 2 < J.size() ? .022f : 0)}, LM, (k * 7 + int(std::fabs(x0) * 5)) % 6 == 0 ? ST2 : ST); }
}
void corner(World& w, vec2 c, float sx, float sy, float lx, float ly) {  // the same round a corner; sx, sy point into the building
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); auto bx = [&](float o, float z0, float z1, float ex, Tint t, int sk) { vec2 a = c - vec2{sx * o, sy * o}, d = c + vec2{sx * (lx + ex), sy * (ly + ex)}; b.tint = t; b.box({std::min(a.x, d.x), std::min(a.y, d.y), z0}, {std::max(a.x, d.x), std::max(a.y, d.y), z1}, LM, sk); };
    for (int e = 0; e < 2; e++) { float z0 = e ? ZT : ZP, z1 = e ? ZCOR : ZS; bx(.018f, z0, z1, -.02f, STX, 16 | 32); auto J = joints(z0, z1); for (size_t k = 0; k + 1 < J.size(); k++) bx(.075f, J[k] + (k ? .022f : 0), J[k + 1] - (k + 2 < J.size() ? .022f : 0), 0, (k * 7 + int(c.x)) % 6 == 0 ? ST2 : ST, 0); }
}
void tablet(Fc& F, float x, float W, float z0, float z1, float y) {      // stone tablet with a raised middle in a sunk brick frame
    float a = W / 2; F.in(ST); slabPoly(F.b, {{x - a, z0}, {x + a, z0}, {x + a, z1 - .10f}, {x + a * .45f, z1 - .10f}, {x + a * .30f, z1}, {x - a * .30f, z1}, {x - a * .45f, z1 - .10f}, {x - a, z1 - .10f}}, y - .06f, y + .02f, LM);
}
void brickFrame(Fc& F, float x, float W, float z0, float z1, float y) { const float t = .11f, a = W / 2; for (int s = -1; s <= 1; s += 2) F.box({x + s * a - t / 2, y - .035f, z0}, {x + s * a + t / 2, y + .01f, z1}, M_BRICK_HALL, BK); for (float z : {z0, z1 - t}) F.box({x - a, y - .035f, z}, {x + a, y + .01f, z + t}, M_BRICK_HALL, BK); }
void bands(Fc& F, float x0, float x1, float y, bool arch, int n = 11, bool up = true) {      // stone courses of one bay: sill course, flat arch over the second floor, attic sill, flat arch under the cornice
    F.box({x0, y - .07f, ZA}, {x1, y + .25f, ZB}, LM, ST); F.box({x0, y - .10f, ZB - .07f}, {x1, y + .25f, ZB + .02f}, LM, ST); F.in(); if (arch) flatArch(F.b, std::min(x0, x1), std::max(x0, x1), ZC, ZS, y, n, std::fabs(x1 - x0) * .55f, ST, STN); else { size_t v0 = F.b.v.size(); F.box({x0, y - .06f, ZC}, {x1, y + .02f, ZS}, LM, ST); tag(F.b, v0, .65f, ZC); }
    if (!up) return; F.box({x0, y - .07f, ZF}, {x1, y + .25f, ZG}, LM, ST); F.box({x0, y - .10f, ZG - .06f}, {x1, y + .25f, ZG + .02f}, LM, ST); F.in(); flatArch(F.b, std::min(x0, x1), std::max(x0, x1), ZH, ZCOR, y, n, std::fabs(x1 - x0) * .55f, STD, STD);
}
void upperPair(Fc& F, float x, float y, const char* two, float W2, const char* three, float W3, const char* four, float W4) { F.put(two, x, y, 56.45f, W2, 2.8f); F.put(three, x, y, 61.75f, W3, 3.1f); F.put(four, x, y, 65.27f, W4, 1.30f); }
void pavilion(Fc& F, float s) {                                          // three bays at one end of a long side: tablet window, arch, tablet window
    auto X = [&](float t) { return HL + s * t; }; std::vector<Opening> G, B, C, Q; for (int k = 0; k < 3; k++) { float x = X(BAY[k]); bool m = k == 1; G.push_back(m ? op(x, ZW, 53.50f, 2.32f, true) : op(x, ZW, 51.56f, 1.60f)); B.push_back(op(x, 55.05f, 57.85f, m ? 1.85f : 1.58f)); C.push_back(op(x, ZT, 63.30f, 1.47f)); Q.push_back(op(x, 64.62f, 65.92f, 1.42f)); }
    float a = std::min(X(30.2f), X(TC)), c = std::max(X(30.2f), X(TC)); F.wall(a, c, ZP, ZA + .2f, G, 0, M_BRICK_HALL, BK); F.wall(a, c, ZA + .2f, ZS, B, .24f, M_BRICK_HALL, BK); F.wall(a, c, ZS, ZF + .2f, C, .24f, M_BRICK_HALL, BK); F.wall(a, c, ZF + .2f, ZCOR + .3f, Q, .24f, M_BRICK_HALL, BK);
    for (int k = 0; k < 3; k++) { float x = X(BAY[k]); bool m = k == 1; bands(F, X(EDGE[2 * k]), X(EDGE[2 * k + 1]), 0, true, m ? 15 : 11); if (m) { F.put("kt_arch", x, 0, 50.5f, 1.05f, 4.3f); F.put("kt_key", x, -.03f, 53.86f); upperPair(F, x, 0, "kt_2b", 1.85f, "kt_3b", 1.47f, "kt_4", 1.42f); } else { F.put("kt_rect", x, 0, 49.6f, 1.6f, 3.8f); tablet(F, x, 1.86f, 53.02f, 54.05f, 0); brickFrame(F, x, 2.62f, 52.62f, 54.40f, 0); upperPair(F, x, 0, "kt_2", 1.58f, "kt_3", 1.47f, "kt_4", 1.42f); } }
    for (int e = 0; e < 2; e++) { float z0 = e ? ZT : ZP, z1 = e ? ZCOR : ZS; pier(F, X(EDGE[1]), X(EDGE[2]), z0, z1, 0, .02f); pier(F, X(EDGE[3]), X(EDGE[4]), z0, z1, 0, .02f); pier(F, X(EDGE[5]), X(TC), z0, z1, 0, .5f); }
}
void endFront(Fc& F) {                                                   // west and east ends: Venetian window between blank bays with tablets
    const float a = 4.08f, o = 6.98f, c = 2.85f, m = (a + o) / 2; std::vector<Opening> G{op(HD, ZW, 53.50f, 2.32f, true)}, B, C, Q; for (float x : {-m, 0.f, m}) { B.push_back(op(HD + x, 55.05f, 57.85f, x ? 1.50f : 1.58f)); C.push_back(op(HD + x, ZT, 63.30f, 1.47f)); Q.push_back(op(HD + x, 64.62f, 65.92f, 1.42f)); }
    G.push_back(op(HD - 2.32f, 47.85f, 51.95f, .86f)); G.push_back(op(HD + 2.32f, 47.85f, 51.95f, .86f)); F.wall(1.2f, D - 1.2f, ZP, ZA + .2f, G, .0f, M_BRICK_HALL, BK); F.wall(1.2f, D - 1.2f, ZA + .2f, ZS, B, .24f, M_BRICK_HALL, BK); F.wall(1.2f, D - 1.2f, ZS, ZF + .2f, C, .24f, M_BRICK_HALL, BK); F.wall(1.2f, D - 1.2f, ZF + .2f, ZCOR + .3f, Q, .24f, M_BRICK_HALL, BK);
    for (int s = -1; s <= 1; s += 2) { float x = HD + s * m; bands(F, HD + s * a, HD + s * o, 0, true, 9); tablet(F, x, 1.62f, 53.02f, 53.98f, 0); brickFrame(F, x, 2.15f, 47.95f, 52.55f, 0); upperPair(F, x, 0, "kt_2", 1.50f, "kt_3", 1.47f, "kt_4", 1.42f); for (int e = 0; e < 2; e++) pier(F, HD + s * c, HD + s * a, e ? ZT : ZP, e ? ZCOR : ZS, 0, .02f);
        float q = HD + s * 2.32f; F.wall(q - .53f, q + .53f, ZP, 51.95f, {op(q, 47.85f, 51.95f, .86f)}, .34f, LM, ST, -.05f); F.put("kt_side", q, 0, 49.9f, .86f, 4.1f); F.box({HD + s * 1.70f, -.10f, 51.95f}, {HD + s * c, .3f, 52.42f}, LM, ST); F.box({HD + s * 1.70f, -.15f, 52.32f}, {HD + s * c, .1f, 52.46f}, LM, ST); }
    bands(F, HD - c, HD + c, 0, true, 15); F.put("kt_arch", HD, 0, 50.5f, 1.05f, 4.3f); F.put("kt_key", HD, -.03f, 53.86f); upperPair(F, HD, 0, "kt_2", 1.58f, "kt_3b", 1.47f, "kt_4", 1.42f);
}
void southMiddle(Fc& F) {                                                // seven bays standing back, five of them behind the engaged columns
    const float R = RS, xs[7] = {-12.62f, -2 * SP, -SP, 0, SP, 2 * SP, 12.62f}; std::vector<Opening> G, B, C, Q;
    for (int k = 0; k < 7; k++) { float x = HL + xs[k]; bool e = k == 0 || k == 6; G.push_back(k == 3 ? op(x, ZW, 53.50f, 2.32f, true) : op(x, ZW, 51.56f, e ? 1.24f : 1.60f)); B.push_back(op(x, 55.05f, 57.85f, e ? 1.15f : 1.58f)); C.push_back(op(x, ZT, 63.30f, e ? 1.24f : 1.47f)); Q.push_back(op(x, 64.62f, 65.92f, e ? 1.18f : 1.42f)); }
    float a = HL - TC, c = HL + TC; F.wall(a, c, ZP, ZA + .2f, G, 0, M_BRICK_HALL, BK, R); F.wall(a, c, ZA + .2f, ZS, B, .24f, M_BRICK_HALL, BK, R); F.wall(a, c, ZS, ZF + .2f, C, .24f, M_BRICK_HALL, BK, R); F.wall(a, c, ZF + .2f, ZCOR + .3f, Q, .24f, M_BRICK_HALL, BK, R);
    for (int k = 0; k < 7; k++) { float x = HL + xs[k]; bool e = k == 0 || k == 6; if (k == 3) { F.put("kt_arch", x, R, 50.5f, 1.05f, 4.3f); F.put("kt_key", x, R - .03f, 53.86f); } else { F.put(e ? "kt_rectn" : "kt_rect", x, R, 49.6f, e ? 1.24f : 1.6f, 3.8f); tablet(F, x, e ? 1.45f : 1.86f, 53.02f, 54.0f, R); if (!e) brickFrame(F, x, 2.62f, 52.62f, 54.40f, R); } upperPair(F, x, R, e ? "kt_2d" : "kt_2", e ? 1.15f : 1.58f, e ? "kt_3d" : "kt_3", 1.3f, e ? "kt_4d" : "kt_4", 1.3f); }
    std::vector<vec2> st{{-TC, -13.62f}, {-11.52f, -10.24f}, {-1.5f * SP - .55f, -1.5f * SP + .55f}, {-.5f * SP - .55f, -.5f * SP + .55f}}; for (int s = -1; s <= 1; s += 2) { for (size_t k = 0; k < st.size(); k++) for (int e = 0; e < 2; e++) pier(F, HL + s * st[k].x, HL + s * st[k].y, e ? ZT : ZP, e ? ZCOR : ZS, R, R + .02f); bands(F, HL + s * 13.62f, HL + s * 11.52f, R, false, 7); for (int k = 0; k < 2; k++) bands(F, HL + s * (k ? 1.5f * SP - .55f : 10.24f), HL + s * (k ? .5f * SP + .55f : 1.5f * SP + .55f), R, true, 11); } bands(F, HL - .5f * SP + .55f, HL + .5f * SP - .55f, R, true, 11);
    // columns on a continuous dado, entablature level with the string course
    const float hx = 2.5f * SP + .56f, zc = 47.46f; F.wall(HL - hx - .36f, HL + hx + .36f, 46.5f, zc - .16f, {}, 0, LM, ST, -.86f, .82f, 46.46f); for (int s = -1; s <= 1; s += 2) F.box({HL + s * (hx + .36f), -.86f, 46.5f}, {HL + s * (hx + .30f), 0, zc - .1f}, LM, ST); F.box({HL - hx - .40f, -.92f, zc - .16f}, {HL + hx + .40f, R + .02f, zc}, LM, ST); F.box({HL - hx - .40f, -.91f, 46.45f}, {HL + hx + .40f, 0, 46.62f}, LM, ST);
    for (int k = 0; k < 6; k++) F.put("kt_column", HL + (k - 2.5f) * SP, 0, zc, 0, 0, ST);
    Path e = facePath(F.f, {{HL - hx, R + .1f}, {HL - hx, -.50f}, {HL + hx, -.50f}, {HL + hx, R + .1f}}); e.closed = false; MeshBuilder& b = F.b; b.frame({0, 0, 0}); b.tint = ST; b.sweep(e.p, false, {{0, 0}, {0, .20f}, {.03f, .21f}, {.03f, .40f}, {.08f, .44f}, {.08f, .50f}, {.0f, .51f}, {.0f, 1.10f}, {.05f, 1.14f}, {.05f, 1.22f}, {.14f, 1.26f}, {.14f, 1.38f}, {.22f, 1.42f}, {.24f, 1.50f}}, 58.12f, LM); b.tint = STN; b.sweep(e.p, false, {{.24f, 1.50f}, {.62f, 1.52f}, {.62f, 1.72f}, {.66f, 1.74f}, {.74f, 1.92f}, {.74f, 1.98f}, {0, 2.12f}}, 58.12f, LM); along(e, .30f, .10f, [&](vec2 q, float yaw) { F.w.put("dentil", {q.x, q.y, 59.40f}, yaw, 0, 0, STD, 1.0f); });
    F.in(STD); b.quad({HL - hx, R, 58.13f}, {HL + hx, R, 58.13f}, {HL + hx, -.50f, 58.13f}, {HL - hx, -.50f, 58.13f}, LM);
}
void blindBalustrade(Fc& F, float x, float W, float y, bool bal) {        // little balcony front under a main-floor window: end blocks, half balusters, moulded cap
    const float z0 = 46.52f, a = W / 2, p = y - .30f, in = a - .36f; F.box({x - a, p, z0}, {x + a, y + .05f, 46.74f}, LM, ST, NOB | 32); for (int e = -1; e <= 1; e += 2) F.box({x + e * in, p, 46.74f}, {x + e * a, y + .05f, 47.34f}, LM, ST, NOB | 16 | 32); if (bal) { F.in(STX); F.b.quad({x - in, y - .11f, 46.74f}, {x + in, y - .11f, 46.74f}, {x + in, y - .11f, 47.34f}, {x - in, y - .11f, 47.34f}, M_DARK); int n = int(2 * in / .20f); for (int k = 0; k < n; k++) F.put("kt_baluster", x - in + 2 * in * (k + .5f) / n, y - .13f, 46.76f); } else F.box({x - in, p + .05f, 46.74f}, {x + in, y + .05f, 47.34f}, LM, ST);
    F.box({x - a - .05f, p - .05f, 47.32f}, {x + a + .05f, y + .2f, 47.44f}, LM, ST); F.box({x - a - .09f, p - .09f, 47.42f}, {x + a + .09f, y + .2f, ZP + .02f}, LM, ST);
}
// ---- mouldings that run round the building ---------------------------------------------------------------------------
Path outline(float e = 0) {                                              // plan with the set-back middles, counter-clockwise from the south-west corner
    const float a = XC - TC, c = XC + TC; Path p; p.p = {{X0, Y0}, {a, Y0}, {a, Y0 + RS}, {c, Y0 + RS}, {c, Y0}, {X1, Y0}, {X1, Y1}, {c, Y1}, {c, Y1 - RN}, {a, Y1 - RN}, {a, Y1}, {X0, Y1}}; (void)e; return p;
}
void upperTrim(World& w, const Path& p) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = ST; b.sweep(p.p, true, {{0, 0}, {.09f, .02f}, {.09f, .10f}, {.14f, .13f}}, ZS, LM); b.tint = STN; b.sweep(p.p, true, {{.14f, .13f}, {.36f, .17f}, {.36f, .34f}, {.42f, .42f}, {.45f, .52f}, {.45f, .57f}, {0, .72f}}, ZS, LM);
    b.tint = STD; b.sweep(p.p, true, {{0, -.02f}, {.09f, 0}, {.11f, .06f}, {.11f, .10f}, {.24f, .13f}, {.88f, .15f}, {.88f, .33f}, {.93f, .38f}, {.96f, .56f}}, ZCOR, LM);
    b.tint = CU; b.sweep(p.p, true, {{.96f, .55f}, {1.01f, .57f}, {1.02f, .70f}, {1.06f, .78f}, {1.10f, .92f}, {1.12f, 1.08f}, {1.17f, 1.13f}, {1.20f, 1.30f}, {1.22f, 1.36f}, {1.14f, 1.40f}, {.78f, 1.34f}}, ZCOR, M_COPPER); b.tint = {}; crestRow(w, p, ZCOR + 1.35f, .46f, .72f, "antefix_copper", CU, 1.11f);
}
void podium(World& w) {                                                  // base, belt and plinth: they stand forward on the three street sides, the north side meets the terrace
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); const float P = PED; std::vector<vec2> u{{X0, Y1}, {X0, Y0}, {X1, Y0}, {X1, Y1}};
    b.tint = ST; b.sweep(u, false, {{P - .04f, .44f}, {P - .04f, .92f}, {P + .03f, .95f}, {P + .03f, 1.02f}, {.10f, 1.07f}, {.10f, 1.86f}, {.14f, 1.90f}, {.17f, 1.93f}, {.17f, 2.0f}, {0, 2.01f}}, 45.50f, LM); b.tint = STN; b.sweep(u, false, {{P - .02f, -.12f}, {P + .05f, -.06f}, {P + .16f, 0}, {P + .28f, .07f}, {P + .32f, .18f}, {P + .28f, .30f}}, 45.50f, LM); b.tint = ST; b.sweep(u, false, {{P + .28f, .30f}, {P + .16f, .38f}, {P - .04f, .44f}}, 45.50f, LM);
    for (int e = 0; e < 2; e++) { float x = e ? X1 : X0, s = e ? 1.f : -1.f; b.tint = ST; vec3 A{x, Y1, 39.4f}, B{x + s * P, Y1, 39.4f}, U{0, 0, 7.1f}; if (e) b.quad(B, A, A + U, B + U, LM); else b.quad(A, B, B + U, A + U, LM); }
    // terrace side: smooth plinth, ledge, bluestone course and granite kerb; it stops at the steps
    for (int s = -1; s <= 1; s += 2) { float x0 = XC + s * (HL + .02f), x1 = XC + s * 8.30f; std::vector<vec2> q = s > 0 ? std::vector<vec2>{{x0, Y1}, {XC + TC, Y1}, {XC + TC, Y1 - RN}, {x1, Y1 - RN}} : std::vector<vec2>{{x1, Y1 - RN}, {XC - TC, Y1 - RN}, {XC - TC, Y1}, {x0, Y1}};
        b.tint = ST; b.sweep(q, false, {{.10f, 1.05f}, {.10f, 1.86f}, {.14f, 1.90f}, {.17f, 1.93f}, {.17f, 2.0f}, {0, 2.01f}}, 45.50f, LM); b.sweep(q, false, {{.14f, .93f}, {.34f, .95f}, {.36f, 1.0f}, {.34f, 1.07f}, {.10f, 1.12f}}, 45.50f, LM); b.tint = {}; b.sweep(q, false, {{.20f, .60f}, {.20f, .94f}}, 45.50f, M_BLUESTONE); b.tint = GRB; b.sweep(q, false, {{.42f, -.9f}, {.42f, .60f}, {.36f, .64f}, {.18f, .66f}}, 45.50f, M_GRANITE); }
    b.tint = {};
}
// ---- the portico, doors and street-level things ------------------------------------------------------
const float YP = -2.70f, PX = 1.5f * SP, HC = .50f;                      // column axis, outer columns, half width of the beam
void line(MeshBuilder& b, vec2 a, vec2 c, float y, float t = .028f) { vec2 d = normalize(c - a), n{-d.y * t / 2, d.x * t / 2}; vec3 p[4] = {{a.x - n.x, y, a.y - n.y}, {c.x - n.x, y, c.y - n.y}, {c.x + n.x, y, c.y + n.y}, {a.x + n.x, y, a.y + n.y}}; vec3 q = cross(p[1] - p[0], p[2] - p[0]); if (q.y < 0) b.quad(p[0], p[1], p[2], p[3], LM); else b.quad(p[3], p[2], p[1], p[0], LM); }
// a pair of glazed doors with brass plates; notices: bit 1 blue sheet on the left leaf, 2 white over green on the right
void doorPair(Fc& F, float x, float hw, float z0, float z1, float y, int seed, int notices, bool lit) {
    MeshBuilder& b = F.b; F.in(WINE); const float st = .12f, zl = z0 + 1.02f; b.box({x - hw - .10f, y - .02f, z0}, {x - hw, y + .12f, z1 + .10f}, M_WOOD, NOB); b.box({x + hw, y - .02f, z0}, {x + hw + .10f, y + .12f, z1 + .10f}, M_WOOD, NOB); b.box({x - hw - .10f, y - .04f, z1}, {x + hw + .10f, y + .12f, z1 + .14f}, M_WOOD, NOB);
    for (int e = -1; e <= 1; e += 2) { float a = e < 0 ? x - hw : x + .006f, c = e < 0 ? x - .006f : x + hw; F.in(WINE); b.box({a, y, z0 + .01f}, {a + st, y + .06f, z1}, M_WOOD, NOB | 16 | 32); b.box({c - st, y, z0 + .01f}, {c, y + .06f, z1}, M_WOOD, NOB | 16 | 32); b.box({a, y, z1 - .16f}, {c, y + .06f, z1}, M_WOOD, NOB | 1 | 2 | 32); b.box({a, y, z0 + .84f}, {c, y + .06f, zl}, M_WOOD, NOB | 1 | 2); b.box({a, y, z0 + .01f}, {c, y + .06f, z0 + .30f}, M_WOOD, NOB | 1 | 2 | 16); b.quad({a + st, y + .035f, z0 + .3f}, {c - st, y + .035f, z0 + .3f}, {c - st, y + .035f, z0 + .84f}, {a + st, y + .035f, z0 + .84f}, M_WOOD);
        F.put("kt_pane", (a + c) / 2, y + .04f, (zl + z1 - .16f) / 2, c - a - 2 * st, z1 - .16f - zl, {}, bare(seed + e, lit ? 1 : -1)); F.in(BRASS); b.box({a + .02f, y - .012f, z0 + .02f}, {c - .02f, y + .01f, z0 + .22f}, M_BRONZE, NOB); float h = e < 0 ? c - .075f : a + .075f; b.box({h - .03f, y - .015f, z0 + .88f}, {h + .03f, y + .01f, z0 + 1.34f}, M_BRONZE, NOB); b.tube({{h, y - .02f, z0 + .95f}, {h, y - .07f, z0 + .98f}, {h, y - .07f, z0 + 1.24f}, {h, y - .02f, z0 + 1.27f}}, .012f, 5, M_BRONZE); F.in({170, 160, 140}); b.box({a + .1f, y - .03f, zl - .10f}, {c - .1f, y - .01f, zl - .07f}, M_ALU, 0);
        float m = (a + c) / 2; auto sheet = [&](float w, float q0, float q1, Tint t, float d = 0) { F.in(t); b.quad({m - w / 2, y + .034f - d, q0}, {m + w / 2, y + .034f - d, q0}, {m + w / 2, y + .034f - d, q1}, {m - w / 2, y + .034f - d, q1}, M_SIGN); };
        if ((notices & 1) && e < 0) { sheet(.24f, z0 + 1.62f, z0 + 2.0f, {236, 238, 240}); sheet(.22f, z0 + 1.78f, z0 + 1.98f, {44, 84, 140}, .003f); } if ((notices & 2) && e > 0) { sheet(.22f, z0 + 1.62f, z0 + 1.98f, {232, 236, 240}); sheet(.19f, z0 + 1.88f, z0 + 1.95f, {70, 110, 160}, .003f); sheet(.24f, z0 + 1.32f, z0 + 1.58f, {92, 196, 70}); sheet(.10f, z0 + 1.38f, z0 + 1.51f, {210, 60, 50}, .003f); } }
    F.in();
}
void tallGlass(Fc& F, float x, float hw, float z0, float z1, float y, int seed, Tint t, int nz = 2) {     // big panes over the doors, two across
    MeshBuilder& b = F.b; for (int i = 0; i < 2; i++) for (int k = 0; k < nz; k++) { float a = x - hw + i * hw, h = (z1 - z0) / nz; F.put("kt_pane", a + hw / 2, y + .05f, z0 + h * (k + .5f), hw, h, {}, bare(seed + i * 5 + k)); } F.in(t); for (float q : {-hw, 0.f, hw}) b.box({x + q - .035f, y, z0}, {x + q + .035f, y + .08f, z1}, M_PAINT, NOB | 16 | 32); for (int k = 0; k <= nz; k++) { float z = z0 + (z1 - z0) * k / nz; b.box({x - hw, y - .005f, z - .035f}, {x + hw, y + .08f, z + .035f}, M_PAINT, NOB); } F.in();
}
void glint(Fc& F, float x, float y, float z, bool bar) {                   // the lobby lights seen through the glass
    F.in({255, 236, 200}); if (bar) { F.b.box({x - .34f, y - .004f, z - .022f}, {x + .34f, y, z + .022f}, M_LAMPGLOW, NOB); return; } for (int k = 0; k < 9; k++) { float a = 2 * PI * k / 9; F.b.sphere({x + .17f * std::cos(a), y, z + .055f * std::sin(a) + .02f * (k % 3)}, {.030f, .008f, .034f}, 6, M_LAMPGLOW); } F.b.tint = {90, 74, 50}; F.b.box({x - .19f, y - .003f, z - .05f}, {x + .19f, y, z - .035f}, M_PAINT, NOB); F.b.box({x - .01f, y - .003f, z}, {x + .01f, y, z + .55f}, M_PAINT, NOB); F.in();
}
void gates(Fc& F, float x, float hw, float y, float turn) { for (int s = -1; s <= 1; s += 2) { vec3 p = fp(F.f, x + s * hw, y, ZL + .04f); F.w.put("kt_gate", p, F.f.yaw - PI / 2 + s * turn, 0, 0, {60, 62, 66}); } }
void northFront(Fc& F) {
    MeshBuilder& b = F.b; World& w = F.w; const float R = RN, XM = HL; auto X = [&](float t) { return XM + t; };
    // arch bays with paired windows either side of the portico
    for (int s = -1; s <= 1; s += 2) { float x = X(s * 10.42f), a = std::min(X(s * TC), X(s * 7.0f)), c = std::max(X(s * TC), X(s * 7.0f)); std::vector<Opening> G{op(x, ZW, 53.42f, 2.14f, true)}, B, C, Q; for (float d : {-.97f, .97f}) { B.push_back(op(x + d, 55.05f, 57.85f, 1.15f)); C.push_back(op(x + d, ZT, 63.2f, 1.24f)); Q.push_back(op(x + d, 64.62f, 65.92f, 1.18f)); }
        F.wall(a, c, ZP, ZA + .2f, G, 0, M_BRICK_HALL, BK, R); F.wall(a, c, ZA + .2f, ZS, B, .24f, M_BRICK_HALL, BK, R); F.wall(a, c, ZS, ZF + .2f, C, .24f, M_BRICK_HALL, BK, R); F.wall(a, c, ZF + .2f, ZCOR + .3f, Q, .24f, M_BRICK_HALL, BK, R);
        F.put("kt_archd", x, R, 50.5f, .96f, 4.3f); F.put("kt_key", x, R - .03f, 53.80f, 0, 0, {}, -1, .9f); for (float d : {-.97f, .97f}) { F.put("kt_2d", x + d, R, 56.45f, 1.15f, 2.8f); F.put("kt_3d", x + d, R, 61.7f, 1.24f, 3.0f); F.put("kt_4d", x + d, R, 65.27f, 1.18f, 1.3f); }
        F.box({x - 1.92f, R - .10f, 63.34f}, {x + 1.92f, R + .02f, 63.50f}, LM, ST); F.box({x - 2.0f, R - .20f, 63.50f}, {x + 2.0f, R + .02f, 63.68f}, LM, ST); bands(F, X(s * 13.30f), X(s * 7.62f), R, false, 15);
        for (int e = 0; e < 2; e++) { float z0 = e ? ZT : ZP, z1 = e ? ZCOR : ZS; pier(F, X(s * TC), X(s * 13.30f), z0, z1, R, R + .02f); pier(F, X(s * 7.62f), X(s * 7.02f), z0, z1, R, R + .02f); } }
    // wall behind the columns
    { std::vector<Opening> G{op(X(-SP), ZL, 51.72f, 1.96f), op(X(0), ZL, 53.92f, 2.64f, true), op(X(SP), ZL, 51.72f, 1.96f)}, B, C, Q; for (int k = -1; k <= 1; k++) { B.push_back(op(X(k * SP), 55.05f, 57.85f, 1.58f)); C.push_back(op(X(k * SP), 61.65f, 63.2f, 1.42f)); Q.push_back(op(X(k * SP), 64.62f, 65.92f, 1.42f)); }
      const float o = 7.05f, c = .5f * SP - .55f; F.wall(X(-o), X(-c), ZL - .3f, ZA + .2f, {G[0]}, .5f, M_BRICK_HALL, BK, R); F.wall(X(c), X(o), ZL - .3f, ZA + .2f, {G[2]}, .5f, M_BRICK_HALL, BK, R); F.wall(X(-c), X(c), ZL - .3f, ZA, {G[1]}, .62f, LM, ST, R - .05f); F.wall(X(-o), X(o), ZA + .2f, ZS, B, .24f, M_BRICK_HALL, BK, R); F.wall(X(-o), X(o), ZS, ZF + .2f, C, .24f, M_BRICK_HALL, BK, R); F.wall(X(-o), X(o), ZF + .2f, ZCOR + .3f, Q, .24f, M_BRICK_HALL, BK, R); }
    for (int s = -1; s <= 1; s += 2) {
        float x = X(s * SP); F.put("kt_2", x, R, 56.45f, 1.58f, 2.8f); F.put("kt_3p", x, R, 62.425f, 1.42f, 1.55f); F.put("kt_4", x, R, 65.27f, 1.42f, 1.3f); tablet(F, x, 1.88f, 53.22f, 54.12f, R); brickFrame(F, x, 2.55f, 52.86f, 54.42f, R); F.box({x - 1.65f, R - .07f, ZA}, {x + 1.65f, R + .25f, ZB}, LM, ST); F.box({x - 1.65f, R - .10f, ZB - .07f}, {x + 1.65f, R + .25f, ZB + .02f}, LM, ST);
        for (int e = -1; e <= 1; e += 2) { F.in(ST); b.frame({F.f.o.x, F.f.o.y, 0}, F.f.yaw); auto J = joints(ZL, 51.72f); for (size_t k = 0; k + 1 < J.size(); k++) F.box({x + e * .98f, R - .075f, J[k] + (k ? .022f : 0)}, {x + e * 1.44f, R + .1f, J[k + 1] - (k + 2 < J.size() ? .022f : 0)}, LM, k % 4 == 1 ? ST2 : ST); F.box({x + e * .985f, R - .018f, ZL}, {x + e * 1.42f, R + .05f, 51.72f}, LM, STX); }
        F.in(); flatArch(b, x - 1.44f, x + 1.44f, 51.72f, 52.42f, R, 9, 1.5f, ST, ST, .075f, .08f);
        pier(F, X(s * (.5f * SP - .55f)), X(s * (.5f * SP + .55f)), ZL, 58.75f, R, R + .02f); pier(F, X(s * (.5f * SP - .55f)), X(s * (.5f * SP + .55f)), 60.9f, ZCOR, R, R + .02f); F.box({X(s * 5.95f), R - .07f, 60.8f}, {X(s * 7.04f), R + .02f, ZCOR}, LM, ST); 
        for (int k = 0; k < 1; k++) { F.in(); flatArch(b, x - 1.62f, x + 1.62f, ZH, ZCOR, R, 11, 1.8f, STD, STD); F.box({x - 1.62f, R - .07f, ZF}, {x + 1.62f, R + .25f, ZG}, LM, ST); }
        // side wall of the porch: quoins, a strip of brick, then the smooth pier that answers the end column
        float a = X(s * 6.06f), c = X(s * 7.02f); { auto J = joints(ZL, 58.12f); for (size_t k = 0; k + 1 < J.size(); k++) F.box({a, -.27f, J[k] + (k ? .022f : 0)}, {c + s * .075f, R, J[k + 1] - (k + 2 < J.size() ? .022f : 0)}, LM, k % 5 == 2 ? ST2 : ST, 0); F.box({a, -.26f, ZL}, {c + s * .018f, R, 58.12f}, LM, STX, 0); F.box({a, -.78f, ZL}, {c, -.26f, 58.12f}, M_BRICK_HALL, BK, 0); F.box({a - s * .02f, -.78f, ZA}, {c + s * .06f, -.26f, ZB}, LM, ST, 0); F.box({X(s * 6.03f), -1.72f, ZL}, {X(s * 7.05f), -.74f, 58.12f}, LM, ST, 0); F.box({X(s * 5.95f), -1.80f, ZL}, {X(s * 7.13f), -.70f, 47.30f}, LM, ST, 0); F.box({X(s * 5.98f), -1.78f, 47.30f}, {X(s * 7.10f), -.71f, 47.46f}, LM, STD, 0); F.box({X(s * 5.97f), -1.78f, 57.72f}, {X(s * 7.11f), -.70f, 58.12f}, LM, ST, 0); } }
    { F.in(); flatArch(b, X(-1.63f), X(1.63f), ZH, ZCOR, R, 11, 1.8f, STD, STD); F.box({X(-1.63f), R - .07f, ZF}, {X(1.63f), R + .25f, ZG}, LM, ST); F.put("kt_2", X(0), R, 56.45f, 1.58f, 2.8f); F.put("kt_3p", X(0), R, 62.425f, 1.42f, 1.55f); F.put("kt_4", X(0), R, 65.27f, 1.42f, 1.3f); }
    // middle doorway: joints bend from the courses into the arch, key under a lettered course
    { const float y = R - .054f, r = 1.32f, zs = 52.60f, o = .5f * SP - .55f; F.in({96, 88, 84}); for (int s = -1; s <= 1; s += 2) { for (float z = 46.94f; z < 52.5f; z += .52f) line(b, {X(s * r), z}, {X(s * o), z}, y); const float A[3] = {.16f, .52f, 1.0f}, Z[3] = {52.92f, 53.44f, 53.96f}; for (int k = 0; k < 3; k++) { float q = std::min((Z[k] - zs) / std::sin(A[k]), (o - .02f) / std::cos(A[k])); vec2 c{X(0), zs}, d{s * std::cos(A[k]), std::sin(A[k])}, e = c + d * q; line(b, c + d * r, e, y); if (q * std::cos(A[k]) < o - .05f) line(b, e, {X(s * o), Z[k]}, y); } line(b, {X(s * .21f), zs + 1.31f}, {X(s * .27f), ZA}, y); }
      F.box({X(-o), R - .10f, ZA}, {X(o), R + .02f, ZB}, LM, ST); F.box({X(-o), R - .13f, ZB - .07f}, {X(o), R + .25f, ZB + .02f}, LM, ST); F.put("kt_key", X(0), R - .05f, 53.88f, 0, 0, {}, -1, .94f); text3d(w, "txt_kt_ius", fp(F.f, X(0), R - .102f, 54.70f), F.f.yaw, W0);
      F.in(ST); archLoft(b, {{r + .10f, zs, R - .05f}, {r + .10f, zs, R - .085f}, {r + .02f, zs, R - .085f}, {r - .02f, zs, R - .02f}}, ZL, 20, LM); }
    {   // what fills it: dark iron frame, grille in the lunette, tall panes, doors, side panels of cast work
        const float y = R + .42f; F.in({52, 48, 48}); std::vector<vec3> p{{X(-1.33f), y + .10f, ZL}, {X(1.33f), y + .10f, ZL}}; for (int k = 0; k <= 16; k++) { float a = PI * k / 16; p.push_back({X(1.33f * std::cos(a)), y + .10f, 52.6f + 1.33f * std::sin(a)}); } b.poly(p, M_PAINT); F.put("kt_fan", X(0), y + .04f, 52.42f, 0, 0, {110, 112, 116}); F.box({X(-1.32f), y - .06f, 52.28f}, {X(1.32f), y + .1f, 52.46f}, M_PAINT, {70, 64, 62}); F.box({X(-.13f), y - .22f, 52.42f}, {X(.13f), y - .04f, 52.60f}, M_ALU, {190, 192, 196}, 0);
        for (int s = -1; s <= 1; s += 2) { F.box({X(s * .86f), y - .02f, ZL}, {X(s * 1.32f), y + .1f, 52.3f}, M_PAINT, {58, 50, 48}); for (int k = 0; k < 7; k++) { float z = ZL + .25f + k * .82f; F.box({X(s * .93f), y - .045f, z}, {X(s * 1.25f), y - .01f, z + .68f}, M_PAINT, {40, 34, 34}); F.in({88, 78, 70}); b.sphere({X(s * 1.09f), y - .05f, z + .34f}, {.10f, .02f, .10f}, 8, M_BRONZE); for (float d : {-.20f, .20f}) b.sphere({X(s * 1.09f), y - .05f, z + .34f + d}, {.055f, .015f, .08f}, 6, M_BRONZE); } }
        tallGlass(F, X(0), .82f, 49.22f, 52.26f, y, 31, {58, 50, 52}); doorPair(F, X(0), .76f, ZL + .01f, 49.02f, y, 17, 3, false); glint(F, X(-.18f), y + .03f, 49.72f, false); gates(F, X(0), 1.24f, R - .02f, .22f); }
    for (int s = -1; s <= 1; s += 2) {   // side bays: doors behind open gates to the east (local -x), a fixed grille to the west
        float x = X(s * SP), y = R + .40f; if (s < 0) { tallGlass(F, x, .92f, 49.22f, 51.70f, y, 47, {54, 46, 48}); doorPair(F, x, .84f, ZL + .01f, 49.02f, y, 23, 0, true); glint(F, x + .35f, y + .03f, 49.62f, true); gates(F, x, .92f, R - .02f, .30f); }
        else { for (int k = 0; k < 2; k++) for (int q = 0; q < 4; q++) F.put("kt_pane", x + (k ? .49f : -.49f), y, ZL + 1.325f * (q + .5f), .98f, 1.325f, {}, bare(60 + k * 4 + q)); F.in({62, 60, 62}); for (int k = 0; k <= 4; k++) b.box({x - .98f, y - .06f, ZL + 1.325f * k - .03f}, {x + .98f, y - .01f, ZL + 1.325f * k + .03f}, M_IRON, NOB); for (int k = 0; k <= 8; k++) { float q = -.96f + 1.92f * k / 8, t = k % 4 ? .010f : .030f; b.box({x + q - t, y - .09f, ZL}, {x + q + t, y - .05f, 51.72f}, M_IRON, NOB | 16 | 32); } for (int q = 0; q < 4; q++) for (float d : {-.49f, .49f}) { std::vector<vec3> r; for (int k = 0; k <= 14; k++) { float a = 2 * PI * k / 14; r.push_back({x + d + .20f * std::cos(a), y - .08f, ZL + 1.325f * (q + .5f) + .20f * std::sin(a)}); } b.tube(r, .011f, 4, M_IRON); } F.in(); } }
    // columns on pedestals, beams, ceiling, entablature
    for (int k = 0; k < 4; k++) { float x = X((k - 1.5f) * SP); auto q = [&](float r, float z0, float z1, Tint t) { F.box({x - r, YP - r, z0}, {x + r, YP + r, z1}, LM, t, 32); }; q(.88f, ZL - .1f, 47.12f, ST); q(.90f, 47.12f, 47.18f, STD); q(.95f, 47.18f, 47.29f, ST); q(.85f, 47.29f, 47.47f, ST); F.put("kt_column", x, YP, 47.46f, 0, 0, ST); }
    { const float hx = PX + HC, z = 58.12f, yi = YP + HC, yf = YP - HC, ce = 58.78f; F.in(STD); auto sof = [&](float x0, float y0, float x1, float y1, float zz) { b.quad({X(x0), y1, zz}, {X(x1), y1, zz}, {X(x1), y0, zz}, {X(x0), y0, zz}, LM); }; sof(-hx, yf, hx, yi, z); sof(-hx, yi, -hx + 2 * HC, R, z); sof(hx - 2 * HC, yi, hx, R, z); F.in({186, 176, 170}); sof(-hx + 2 * HC, yi, hx - 2 * HC, R, ce); F.in(STD); b.quad({X(hx - 2 * HC), yi, z}, {X(-hx + 2 * HC), yi, z}, {X(-hx + 2 * HC), yi, ce}, {X(hx - 2 * HC), yi, ce}, LM); b.quad({X(-hx + 2 * HC), yi, z}, {X(-hx + 2 * HC), R, z}, {X(-hx + 2 * HC), R, ce}, {X(-hx + 2 * HC), yi, ce}, LM); b.quad({X(hx - 2 * HC), R, z}, {X(hx - 2 * HC), yi, z}, {X(hx - 2 * HC), yi, ce}, {X(hx - 2 * HC), R, ce}, LM);
      for (int k = 0; k < 2; k++) F.box({X((k - .5f) * SP - .42f), yi - .02f, 58.42f}, {X((k - .5f) * SP + .42f), R, ce}, LM, STD, 0); F.box({X(-hx + 2 * HC), R - .16f, 58.40f}, {X(hx - 2 * HC), R + .02f, ce}, LM, STD);
      Path e = facePath(F.f, {{X(-hx), R + .05f}, {X(-hx), yf}, {X(hx), yf}, {X(hx), R + .05f}}); e.closed = false; b.frame({0, 0, 0}); b.tint = ST; b.sweep(e.p, false, {{0, 0}, {0, .22f}, {.03f, .23f}, {.03f, .42f}, {.09f, .47f}, {.09f, .53f}, {0, .54f}, {0, 1.42f}, {.05f, 1.46f}, {.05f, 1.53f}, {.13f, 1.58f}, {.13f, 1.76f}, {.22f, 1.80f}, {.24f, 1.86f}}, z, LM); b.tint = STN; b.sweep(e.p, false, {{.24f, 1.86f}, {.70f, 1.88f}, {.70f, 2.14f}, {.75f, 2.18f}, {.80f, 2.32f}, {.88f, 2.44f}, {.88f, 2.56f}}, z, LM); b.tint = {104, 96, 92}; b.sweep(e.p, false, {{.88f, 2.56f}, {.90f, 2.60f}, {.86f, 2.66f}, {0, 2.74f}}, z, M_COPPERDARK); along(e, .33f, .12f, [&](vec2 q, float yaw) { w.put("dentil", {q.x, q.y, z + 1.60f}, yaw, 0, 0, STD, 1.25f); });
      F.in({128, 122, 118}); b.quad({X(-hx), yf, z + 2.73f}, {X(hx), yf, z + 2.73f}, {X(hx), R, z + 2.76f}, {X(-hx), R, z + 2.76f}, M_ROOFTAR); text3d(w, "txt_kt_name", fp(F.f, X(0), yf - .002f, z + .98f), F.f.yaw, W0); }
    // landing and three risers, which end against the platform of the ramp east of the second column (world x 89.4)
    { const float xe = X1 - 89.42f, xw = X(PX + .92f), y0 = YP - .88f; F.box({X(-PX - 1.0f), y0 - .06f, 45.2f}, {xw, R + .5f, ZL}, M_GRANITE, GRB, NOB | 16); for (int k = 0; k < 3; k++) F.box({xe, y0 - .34f - .44f * k, 45.2f}, {xw + .08f + .32f * k, R, ZL - .01f - .15f * k}, M_GRANITE, k ? GRB : Tint{250, 224, 206}, NOB | 16); }
    {   // book drop of the library behind the railing: white steel box, disc with a reading figure, slot
        const float x = X1 - 90.38f, y = -3.60f, z = ZL, a = .47f; F.box({x - a, y - .38f, z + .04f}, {x + a, y + .38f, z + 1.78f}, M_PAINT, {226, 228, 226}, 16 | 32); F.in({226, 228, 226}); slabPoly(b, {{x - a, z + 1.78f}, {x + a, z + 1.78f}, {x + a - .05f, z + 1.86f}, {x - a + .05f, z + 1.86f}}, y - .36f, y + .36f, M_PAINT); F.box({x - a + .03f, y - .36f, z}, {x + a - .03f, y + .36f, z + .05f}, M_PAINT, BLK, 0); const float yf = y - .385f, zd = z + .98f; F.in(BLK); std::vector<vec3> d; for (int k = 0; k < 24; k++) { float q = 2 * PI * k / 24; d.push_back({x + .235f * std::cos(q), yf, zd + .235f * std::sin(q)}); } b.poly(d, M_PAINT); F.in({232, 234, 232}); auto P = [&](std::vector<vec2> v) { std::vector<vec3> t; for (auto& q : v) t.push_back({x + q.x, yf - .004f, zd + q.y}); b.poly(t, M_PAINT); };
        P({{-.05f, -.17f}, {.0f, -.17f}, {.0f, -.03f}, {.10f, -.03f}, {.10f, .02f}, {-.05f, .02f}}); P({{-.12f, -.12f}, {-.06f, -.12f}, {-.06f, .06f}, {-.12f, .06f}}); P({{.03f, .0f}, {.13f, .05f}, {.12f, .10f}, {.02f, .05f}}); std::vector<vec2> h; for (int k = 0; k < 10; k++) { float q = 2 * PI * k / 10; h.push_back({-.07f + .045f * std::cos(q), .125f + .045f * std::sin(q)}); } P(h); text3d(w, "txt_kt_return", fp(F.f, x, yf - .001f, zd), F.f.yaw, W0); F.box({x - .30f, yf - .01f, z + 1.48f}, {x + .30f, y, z + 1.60f}, M_PAINT, {60, 62, 64}, 0); }
    {   // railing on the platform of the ramp
        F.in(BLK); const float xa = X1 - 93.8f, xb = X1 - 89.62f, y = Y1 + 66.88f; std::vector<vec3> p{{xa, y, ZL + .16f}, {xb, y, ZL + .16f}, {xb, y + 1.2f, ZL + .16f}}; b.railing(p, .88f, M_IRON, 1.45f, 2); F.box({xa, y - .17f, ZL - .1f}, {xb + .02f, y + .17f, ZL + .16f}, LM, ST, 32); F.box({xb - .32f, y - .17f, ZL - .1f}, {xb + .02f, y + 1.3f, ZL + .16f}, LM, ST, 32);
        // corner between ramp and wall: a railing with a gate, and the kerb of a sunken window well beyond it
        auto gz = [&](float lx, float ly) { return w.groundZ(X1 - lx, Y1 - ly); }; float q = X1 - 98.3f, u = X1 - 95.35f; F.in(BLK); std::vector<vec3> r{{q, -3.12f, gz(q, -3.f)}, {q, -.44f, gz(q, -.9f)}}; b.railing(r, .92f, M_IRON, 1.0f, 2); float g = gz(u, -2.f); F.box({u - .30f, -3.2f, g - .2f}, {u, -.42f, g + .10f}, LM, ST, 32); F.in({30, 30, 32}); b.quad({X1 - 93.75f, -.3f, g + .03f}, {u, -.3f, g + .03f}, {u, -3.2f, g + .03f}, {X1 - 93.75f, -3.2f, g + .03f}, M_DARK); b.tint = {}; }
    // floodlights on the piers east of the portico, a pair of lamps high at the north-west corner
    for (float x : {117.0f, 112.15f, 106.0f, 101.0f}) { float q = X1 - x; bool in = x < XC + TC; float y = (in ? R : 0) - .075f; F.box({q - .15f, y - .30f, 51.62f}, {q + .15f, y - .06f, 51.80f}, M_PAINT, {58, 56, 54}, 0); F.box({q - .04f, y - .1f, 51.6f}, {q + .04f, y, 51.7f}, M_IRON, BLK, 0); }
    for (float d : {.25f, .75f}) F.box({L - d - .09f, -.32f, 59.05f}, {L - d + .09f, -.06f, 59.2f}, M_PAINT, {214, 214, 208}, 0);
}
void streetDoor(Fc& F, float x, float W, float g, float zt, float y, int seed, bool wide) {       // dark door leaves with a transom in a deep square opening of the base
    const float hw = W / 2, yd = y + .42f, zd = std::min(g + 2.35f, zt - .35f); F.box({x - hw, y - .05f, g - .6f}, {x + hw, yd + .2f, g + .04f}, M_GRANITE, GRB, NOB | 16); F.box({x - hw, yd - .02f, zd}, {x + hw, yd + .1f, zd + .12f}, M_PAINT, {44, 32, 30}); for (int s = -1; s <= 1; s += 2) F.box({x + s * (hw - .08f), yd - .02f, g}, {x + s * hw, yd + .1f, zt}, M_PAINT, {44, 32, 30}); F.put("kt_pane", x, yd + .05f, (zd + zt) / 2 + .06f, W - .16f, zt - zd - .12f, {}, bare(seed + 9, wide ? 1 : -1));
    int n = wide ? 2 : 1; float lw = (W - .16f) / n; for (int k = 0; k < n; k++) { float a = x - hw + .08f + lw * k, c = a + lw; F.box({a + .005f, yd, g + .05f}, {c - .005f, yd + .06f, zd}, M_WOOD, {58, 30, 28}); F.put("kt_pane", (a + c) / 2, yd - .006f, g + 1.60f, lw - .28f, 1.05f, {}, bare(seed + k, wide ? 1 : -1)); F.box({a + .08f, yd - .015f, g + .08f}, {c - .08f, yd, g + .30f}, M_BRONZE, BRASS); }
}
void southBase(Fc& F) {                                                  // College Walk level: barred windows, two doors, poster cases by the west corner
    const float y = -PED, xs[13] = {-28.1f, -22.55f, -17.13f, -12.62f, -2 * SP, -SP, 0, SP, 2 * SP, 12.62f, 17.13f, 22.55f, 28.1f}; World& w = F.w; std::vector<Opening> o; auto gz = [&](float x) { return w.groundZ(X0 + x, Y0 - PED - .5f); };
    for (int k = 0; k < 13; k++) { float x = HL + xs[k]; if (k == 1 || k == 3) { float W = k == 1 ? 1.75f : 1.15f; o.push_back(op(x, 39.41f, 45.08f, W)); } else o.push_back(op(x, 42.84f, 45.09f, 1.30f)); }
    F.wall(-PED, L + PED, 39.4f, 45.52f, o, .45f, LM, STD, y, CH, CZ); for (int k = 0; k < 13; k++) { float x = HL + xs[k]; if (k == 1 || k == 3) streetDoor(F, x, k == 1 ? 1.75f : 1.15f, gz(x), 45.08f, y, 70 + k, k == 1); else F.put("kt_base", x, y, 43.965f, 1.3f, 2.25f, {}, bare(90 + k)); }
    { MeshBuilder& b = F.b; float x0 = HL + xs[1] + 1.15f, x1 = x0 + 3.6f; for (float q : {-.95f}) { std::vector<vec3> p; for (int k = 0; k <= 3; k++) { float x = x0 + (x1 - x0) * k / 3; p.push_back({x, y + q, gz(x)}); } F.in(BLK); b.railing(p, .95f, M_IRON, 1.2f, 1); } }
    for (int k = 0; k < 2; k++) {   // poster cases: black frame with a lit strip along the top
        float a = HL - 31.35f + k * 1.24f, c = a + 1.14f, z0 = 42.55f, z1 = 44.72f; F.box({a, y - .14f, z0}, {a + .09f, y, z1}, M_PAINT, BLK); F.box({c - .09f, y - .14f, z0}, {c, y, z1}, M_PAINT, BLK); F.box({a, y - .14f, z0}, {c, y, z0 + .10f}, M_PAINT, BLK); F.box({a, y - .16f, z1 - .06f}, {c, y, z1}, M_PAINT, BLK); auto q = [&](float u0, float u1, float v0, float v1, Tint t, float d) { F.in(t); F.b.quad({mixf(a + .09f, c - .09f, u0), y - .05f - d, mixf(z0 + .1f, z1 - .06f, v0)}, {mixf(a + .09f, c - .09f, u1), y - .05f - d, mixf(z0 + .1f, z1 - .06f, v0)}, {mixf(a + .09f, c - .09f, u1), y - .05f - d, mixf(z0 + .1f, z1 - .06f, v1)}, {mixf(a + .09f, c - .09f, u0), y - .05f - d, mixf(z0 + .1f, z1 - .06f, v1)}, M_SIGN); };
        q(0, 1, .90f, 1, {244, 242, 236}, 0); if (k == 0) { q(0, 1, 0, .90f, {150, 96, 120}, 0); q(0, 1, 0, .42f, {96, 138, 150}, .003f); q(.12f, .88f, .55f, .82f, {120, 40, 66}, .003f); } else { q(0, 1, 0, .90f, {150, 164, 186}, 0); q(.1f, .9f, .12f, .60f, {186, 198, 212}, .003f); q(.1f, .62f, .68f, .82f, {60, 66, 96}, .003f); } light(w, fp(F.f, (a + c) / 2, y - .55f, 44.3f), {.9f, .92f, 1.f}, 110, 3); }
    { F.in(); vec3 p{.25f, y - .02f, 45.05f}; F.box({p.x - .12f, y - .34f, 44.98f}, {p.x + .12f, y - .10f, 45.16f}, M_PAINT, BLK, 0); F.box({p.x - .03f, y - .12f, 45.02f}, {p.x + .03f, y, 45.10f}, M_IRON, BLK, 0); }
}
}   // namespace
static void build(World& w) {
    Building* bl = hero(w, 1082159); if (!bl) return; bl->hero = true; parts(w); MeshBuilder& b = w.st; Path all = outline(), box = rectPath(X0, Y0, X1, Y1);
    Fc S{{{X0, Y0, 0}, 0, L}, w, b}, E{{{X1, Y0, 0}, PI / 2, D}, w, b}, N{{{X1, Y1, 0}, PI, L}, w, b}, W{{{X0, Y1, 0}, -PI / 2, D}, w, b};
    for (Fc* F : {&S, &N}) { pavilion(*F, -1); pavilion(*F, 1); } southMiddle(S); northFront(N); endFront(E); endFront(W);
    for (int e = 0; e < 4; e++) corner(w, {e & 1 ? X1 : X0, e & 2 ? Y1 : Y0}, e & 1 ? -1.f : 1.f, e & 2 ? -1.f : 1.f, 1.40f, 1.40f);
    podium(w); southBase(S); for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 3; k++) blindBalustrade(S, HL + s * BAY[k], k == 1 ? 3.6f : 2.9f, -.10f, true);
    for (Fc* F : {&E, &W}) { std::vector<Opening> o; bool e = F == &E; if (e) for (float x : {HD - 5.53f, HD, HD + 5.53f}) o.push_back(op(x, 42.84f, 45.09f, 1.30f)); F->wall(e ? -PED : 0, e ? D : D + PED, 39.4f, 45.52f, o, .3f, LM, STD, -PED, CH, CZ); int k = 0; for (auto& q : o) F->put("kt_base", q.x, -PED, 43.965f, 1.3f, 2.25f, {}, bare(120 + k++)); }
    upperTrim(w, all);
    // roof: low hipped copper, four brick stacks on the slopes, two flat lights beside the south-west one, small hatches
    hipRoof(w, box, ZEAVE - .02f, 1.0f, HD - .02f, 3.50f, M_COPPER, M_COPPER, CU, CU);
    for (vec2 c : {vec2{70.2f, -76.0f}, vec2{101.9f, -76.3f}, vec2{70.2f, -85.4f}, vec2{101.9f, -85.4f}}) { boxW(w, {c.x - .62f, c.y - .92f, 69.0f}, {c.x + .62f, c.y + .92f, 74.0f}, M_BRICK_HALL, BK, 16); boxW(w, {c.x - .72f, c.y - 1.02f, 74.0f}, {c.x + .72f, c.y + 1.02f, 74.32f}, LM, STX); }
    for (float x : {65.7f, 71.4f}) { boxW(w, {x, -83.6f, 70.6f}, {x + 3.6f, -81.2f, 72.10f}, M_COPPERDARK, {120, 130, 124}, 16); boxW(w, {x - .08f, -83.7f, 72.10f}, {x + 3.68f, -81.1f, 72.22f}, M_COPPERDARK, {60, 70, 66}); }
    b.frame({0, 0, 0}); b.tint = {};
    { const vec2 o[] = {{X0 - .1f, Y0 - PED - .02f}, {X1 + .1f, Y0 - PED - .02f}, {X1 + PED, Y1}, {XC + 7.0f, Y1}, {XC + 7.0f, Y1 - RN - .3f}, {XC - 7.0f, Y1 - RN - .3f}, {XC - 7.0f, Y1}, {X0 - PED, Y1}}; for (int k = 0; k < 8; k++) { vec2 a = o[k], c = o[(k + 1) % 8]; vec3 A{a.x, a.y, 39}, C{c.x, c.y, 39}, U{0, 0, 11}; for (vec3 q : {A, C, C + U, A, C + U, A + U}) w.colTri.push_back(q); } }      // closes the openings for the walker
}
static Own reg({1082159}, build);
