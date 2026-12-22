// Dodge Hall with Miller Theatre (McKim, Mead & White 1924), BIN 1084457: the brick hall north of College Walk at Broadway.
// Bay spacing and every storey level were solved from the reference walk (seconds 46, 48, 160-192, 2120-2218); see the table below.
//   base granite to the belt 46.06 | pedestals with blind balusters to 48.10 | main floor arches to 54.7 | second floor 55.6-58.5 |
//   string course 59.55-60.45 | third floor in stone frames 60.6-64.75 | attic 64.95-67.2 | cornice 67.1, copper gutter to 68.6, ridge 72.0
// Long sides: 4 + 5 + 4 bays, the five in the middle faced in stone behind six fluted Doric columns. Ends: 3 bays.
#include "campus.h"
namespace {
const float X0 = -117.8f, X1 = -55.04f, Y0 = -88.85f, Y1 = -71.5f, L = X1 - X0, D = Y1 - Y0;
const float ZBELT = 46.06f, ZPED = 48.10f, ZSTR = 59.55f, ZCOR = 67.10f, ZEAVE = 68.50f;
const Tint ST{228, 220, 212}, STD{204, 195, 188}, STX{142, 134, 128}, GRB{255, 226, 206}, BK{255, 250, 236}, SA{150, 152, 142}, SAL{196, 194, 184}, DK{40, 40, 38}, CU{250, 226, 204}, NOIR{30, 28, 27};
const float BAY[13] = {-27.35f, -23.05f, -18.75f, -14.45f, -9.45f, -4.72f, 0, 4.72f, 9.45f, 14.45f, 18.75f, 23.05f, 27.35f}, COL[6] = {-11.82f, -7.08f, -2.36f, 2.36f, 7.08f, 11.82f};
const float CEN = 12.58f, CFWD = .55f, CREC = .60f, COLY = .20f;      // half width of the stone centre, its base in front of the wings, its wall behind them, column axis
// ---- parts ---------------------------------------------------------------------------
struct Part { MeshBuilder k[3]; int n = 3; };
// Parts are built at real size round the middle of their opening; hw and hh only tell the room shader how large the window is.
void reg3(World& w, const char* name, Part& p, float d0, float d1, float d2, float rad, bool shadow = true, bool collide = false) {
    Proto q; q.name = name; q.nlod = p.n; q.dist[0] = d0; q.dist[1] = d1; q.dist[2] = d2; q.radius = rad; q.shadow = shadow; q.collide = collide;
    for (int l = 0; l < p.n; l++) { for (auto& v : p.k[l].v) { v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = 0; } q.lod[l].v = p.k[l].v; q.lod[l].i = p.k[l].i; } w.addProto(std::move(q));
}
enum { NOB = 8 };                                                       // boxes never show the side that is in the wall
void sash(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int l, Tint t, Tint t2, float fr = .055f, bool top = true) {   // one double-hung sash pair; y = outer face of the frame
    float zm = (z0 + z1) / 2; b.tint = {}; float g = y + .05f;
    if (l == 2) { b.quad({x0, g, z0}, {x1, g, z0}, {x1, g, z1}, {x0, g, z1}, M_GLASS); b.tint = t2; b.quad({x0, y, zm - .04f}, {x1, y, zm - .04f}, {x1, y, zm + .04f}, {x0, y, zm + .04f}, M_SASH); b.tint = t; b.quad({x0, y, z0}, {x0 + fr, y, z0}, {x0 + fr, y, z1}, {x0, y, z1}, M_SASH); b.quad({x1 - fr, y, z0}, {x1, y, z0}, {x1, y, z1}, {x1 - fr, y, z1}, M_SASH); b.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z0 + fr}, {x0, y, z0 + fr}, M_SASH); b.tint = {}; return; }
    b.quad({x0, g, zm}, {x1, g, zm}, {x1, g, z1}, {x0, g, z1}, M_GLASS); b.quad({x0, g + .045f, z0}, {x1, g + .045f, z0}, {x1, g + .045f, zm}, {x0, g + .045f, zm}, M_GLASS); b.tint = t;
    b.box({x0, y, z0}, {x0 + fr, y + .1f, z1}, M_SASH, NOB | 16 | 32 | 1); b.box({x1 - fr, y, z0}, {x1, y + .1f, z1}, M_SASH, NOB | 16 | 32 | 2); b.box({x0, y, z0}, {x1, y + .1f, z0 + fr * 1.3f}, M_SASH, NOB | 16 | 1 | 2); if (top) b.box({x0, y, z1 - fr}, {x1, y + .1f, z1}, M_SASH, NOB | 32 | 1 | 2);
    b.tint = t2; float s = .045f, a = x0 + fr, c = x1 - fr; b.box({a, y + .025f, zm - .03f}, {c, y + .07f, zm + .03f}, M_SASH, NOB | 1 | 2);
    if (l == 0) for (int u = 0; u < 2; u++) { float yy = y + (u ? .025f : .07f), q0 = u ? zm : z0 + fr, q1 = u ? z1 - fr : zm; b.box({a, yy, q0}, {a + s, yy + .03f, q1}, M_SASH, NOB | 1 | 16 | 32); b.box({c - s, yy, q0}, {c, yy + .03f, q1}, M_SASH, NOB | 2 | 16 | 32); if (!u) b.box({a, yy, q0}, {c, yy + .03f, q0 + s * 1.5f}, M_SASH, NOB | 1 | 2 | 16); }
    b.tint = {};
}
// surface lofted between rings that run up one jamb, round the arch and down the other: r radius, zs springing, y depth; outer ring first
struct Ring { float r, zs, y; };
void archLoft(MeshBuilder& b, const std::vector<Ring>& R, float zb, int S, Mat m, float a0 = 0, float a1 = PI, bool jambs = true) {
    for (size_t q = 0; q + 1 < R.size(); q++) {
        Ring A = R[q], B = R[q + 1]; float dr = B.r - A.r, dy = B.y - A.y, len = std::sqrt(dr * dr + dy * dy); if (len < 1e-5f) continue; float nr = -dy / len, ny = dr / len; uint32_t base = uint32_t(b.v.size()); int n = 0;
        auto pt = [&](float ca, float sa, bool foot) { for (int e = 0; e < 2; e++) { const Ring& G = e ? B : A; b.vert({ca * G.r, G.y, foot ? zb : G.zs + sa * G.r}, {ca * nr, ny, sa * nr}, 0, 0, m); } n++; };
        if (jambs) pt(1, 0, true); for (int s = 0; s <= S; s++) { float a = a0 + (a1 - a0) * s / S; pt(std::cos(a), std::sin(a), false); } if (jambs) pt(-1, 0, true);
        for (int s = 0; s + 1 < n; s++) { uint32_t o = base + s * 2; for (auto t : {std::array<uint32_t, 3>{o, o + 1, o + 2}, std::array<uint32_t, 3>{o + 2, o + 1, o + 3}}) { vec3 p0 = b.v[t[0]].p, p1 = b.v[t[1]].p, p2 = b.v[t[2]].p, nn = unpackN(b.v[t[0]].n) + unpackN(b.v[t[1]].n) + unpackN(b.v[t[2]].n); if (dot(cross(p1 - p0, p2 - p0), nn) < 0) std::swap(t[1], t[2]); b.i.insert(b.i.end(), {t[0], t[1], t[2]}); } }
    }
}
void lunette(MeshBuilder& b, float x0, float x1, float r, float zs, float zb, float y, Mat m, int S) {     // glass between x0 and x1 under the arch
    std::vector<vec3> p{{x0, y, zb}, {x1, y, zb}}; for (int s = 0; s <= S; s++) { float x = x1 + (x0 - x1) * s / S; p.push_back({x, y, zs + std::sqrt(std::max(0.f, r * r - x * x))}); } b.poly(p, m);
}
// Main-floor window: deep splayed stone arch with rosettes, stone mullion and transom, four sashes below and above it. Heights relative to the sill.
void archWindow(World& w, const char* name, float R, float splay, float r) {
    Part P; const float zc = 2.9f, y1 = splay;
    for (int l = 0; l < 3; l++) {
        MeshBuilder& b = P.k[l]; b.frame({0, 0, -zc}); b.tint = ST; float zo = 6.62f - R, zi = 5.82f - r; int S = l == 0 ? 20 : l == 1 ? 12 : 8;
        if (l < 2) archLoft(b, {{R, zo, .02f}, {R, zo, -.07f}, {R - .05f, zo, -.105f}, {R - .13f, zo, -.105f}, {R - .15f, zo, -.05f}, {R - .19f, zo, -.03f}, {R - .19f, zo, .05f}, {r + .06f, zi + .02f, y1}, {r, zi, y1 + .02f}, {r, zi, y1 + .14f}}, 0, S, M_LIMESTONE);
        else archLoft(b, {{R, zo, .02f}, {R, zo, -.09f}, {R - .19f, zo, -.06f}, {r, zi, y1}, {r, zi, y1 + .12f}}, 0, S, M_LIMESTONE);
        float rm = (R - .19f + r + .06f) / 2, zm = (zo + zi) / 2, ym = (.05f + y1) / 2, hw = (R - .19f - r - .06f) / 2; vec3 nn; { float dr = -2 * hw, dy = y1 - .05f, q = std::sqrt(dr * dr + dy * dy); nn = {-dy / q, dr / q, 0}; }
        if (l < 2) for (int k = 0; k < 9; k++) {                       // sunk coffers with a rosette in each
            float a = PI * (k + .5f) / 9, da = .11f / rm * 1.15f; Ring A{rm + hw * .62f, zm, ym - (y1 - .05f) / 2 * .62f}, B{rm - hw * .62f, zm, ym + (y1 - .05f) / 2 * .62f}; for (Ring* g : {&A, &B}) { g->r += nn.x * .006f; g->y += nn.y * .006f; } b.tint = STX; archLoft(b, {A, B}, 0, 2, M_LIMESTONE, a - da, a + da, false);
            if (l == 0) { b.tint = STD; vec3 c{std::cos(a) * (rm + nn.x * .02f), ym + nn.y * .02f, zm + std::sin(a) * (rm + nn.x * .02f)}; b.sphere(c, {.075f, .06f, .075f}, 6, M_LIMESTONE); } }
        b.tint = ST; float mu = .15f, yg = y1 + .10f; b.box({-mu, y1 - .01f, 0}, {mu, yg + .1f, 5.82f - .02f}, M_LIMESTONE, NOB | 16 | 32);
        if (l < 2) { b.box({-r, y1 - .02f, 1.95f}, {r, yg + .1f, 2.88f}, M_LIMESTONE, NOB | 1 | 2); b.box({-r, y1 - .09f, 2.72f}, {r, y1, 2.88f}, M_LIMESTONE, NOB | 1 | 2); b.box({-r, y1 - .05f, 1.95f}, {r, y1, 2.05f}, M_LIMESTONE, NOB | 1 | 2); } else b.box({-r, y1 - .03f, 1.95f}, {r, yg + .1f, 2.88f}, M_LIMESTONE, NOB | 1 | 2);
        for (int s = -1; s <= 1; s += 2) {
            float x0 = s < 0 ? -r : mu, x1 = s < 0 ? -mu : r; sash(b, x0, x1, .02f, 1.95f, yg - .02f, l, SA, SA); b.tint = {}; float zt = 4.35f; lunette(b, x0, x1, r, zi, zt, yg + .03f, M_GLASS, l == 2 ? 4 : 8); b.quad({x0, yg + .08f, 2.88f}, {x1, yg + .08f, 2.88f}, {x1, yg + .08f, zt}, {x0, yg + .08f, zt}, M_GLASS); b.tint = SA;
            if (l < 2) { b.box({x0, yg - .02f, 2.88f}, {x1, yg + .1f, 2.96f}, M_SASH, NOB | 16 | 1 | 2); for (float x : {x0, x1 - .055f}) b.box({x, yg - .02f, 2.88f}, {x + .055f, yg + .1f, x == x0 ? (s < 0 ? zi : 5.7f) : (s < 0 ? 5.7f : zi)}, M_SASH, NOB | 16 | 32); }
            b.box({x0, yg - .01f, zt - .04f}, {x1, yg + .1f, zt + .04f}, M_SASH, NOB | 1 | 2);
        }
        if (l < 2) { b.tint = SA; archLoft(b, {{r, zi, yg - .02f}, {r - .055f, zi, yg - .02f}, {r - .055f, zi, yg + .05f}}, zi, S, M_SASH, 0, PI, false); }
        b.tint = {};
    }
    reg3(w, name, P, 34, 95, 1e9f, 3.6f);
}
struct Win { int n = 1; float mull = .3f; bool stone = true; float sur = 0, lint = 0, shelf = 0, sillH = 0, sillX = 0; Tint t = SA, t2 = SA; float rev = .22f; bool grid = false; };
void flatWindow(World& w, const char* name, float W, float H, const Win& o) {            // W x H opening with n sash pairs; optional stone frame, lintel, shelf cornice and sill
    Part P; float hw = W / 2, hh = H / 2;
    for (int l = 0; l < 3; l++) {
        MeshBuilder& b = P.k[l]; float pw = (W - o.mull * (o.n - 1)) / o.n;
        for (int k = 0; k < o.n; k++) { float x = -hw + k * (pw + o.mull); sash(b, x, x + pw, -hh, hh, o.rev - .1f, l, o.t, o.t2); if (k) { b.tint = o.stone ? ST : o.t; b.box({x - o.mull, o.rev - .17f, -hh}, {x, o.rev, hh}, o.stone ? M_LIMESTONE : M_SASH, NOB | 16 | 32); } }
        b.tint = ST; Mat m = M_LIMESTONE;
        if (o.sur > 0) { float s = o.sur, t = hh + o.lint; for (int e = -1; e <= 1; e += 2) { float a = e < 0 ? -hw - s : hw, c = a + s, in = e < 0 ? c : a; b.box({a, -.05f, -hh}, {c, .02f, t}, m, NOB | 16 | 32); if (l < 2) { b.box({std::min(in, in + e * .09f), -.085f, -hh}, {std::max(in, in + e * .09f), -.04f, hh + .09f}, m, NOB | 16); float ou = e < 0 ? a : c - .07f; b.box({ou, -.09f, -hh}, {ou + .07f, -.04f, t}, m, NOB | 16 | 32); } }
            b.box({-hw, -.05f, hh}, {hw, .02f, t}, m, NOB | 32 | 1 | 2); if (l < 2) { b.box({-hw, -.085f, hh}, {hw, -.04f, hh + .09f}, m, NOB | 1 | 2); b.tint = STD; b.box({-hw - s + .1f, -.075f, t - .1f}, {hw + s - .1f, -.04f, t}, m, NOB | 32); }
            if (l < 2) for (float x : {-hw, hw}) b.box({x - (x < 0 ? 0 : .02f), -.05f, -hh}, {x + (x < 0 ? .02f : 0), o.rev - .08f, hh}, m, NOB | 16 | 32 | 4); }
        if (o.shelf > 0) { float t = hh + o.lint, s = hw + o.sur; b.tint = STD; b.box({-s - .02f, -.13f, t}, {s + .02f, .02f, t + o.shelf * .35f}, m, NOB); b.tint = STX; b.box({-s - .12f, -.26f, t + o.shelf * .35f}, {s + .12f, .02f, t + o.shelf * .8f}, m, NOB); if (l < 2) b.box({-s - .08f, -.21f, t + o.shelf * .8f}, {s + .08f, .02f, t + o.shelf}, m, NOB); }
        if (o.sillH > 0) { b.tint = ST; b.box({-hw - o.sillX, -.13f, -hh - o.sillH}, {hw + o.sillX, o.rev, -hh}, m, NOB); }
        if (o.grid && l < 2) { b.tint = {}; float y = -.02f; for (int k = 0; k <= 7; k++) { float x = -hw + .03f + (W - .06f) * k / 7; b.box({x - .011f, y, -hh}, {x + .011f, y + .022f, hh}, M_IRON, NOB | 16 | 32); } for (int k = 0; k <= 8; k++) { float z = -hh + .03f + (H - .06f) * k / 8; b.box({-hw, y, z - .011f}, {hw, y + .022f, z + .011f}, M_IRON, NOB | 1 | 2); } }
        b.tint = {};
    }
    reg3(w, name, P, 30, 95, 1e9f, std::max(hw + o.sur, hh + o.lint) + .6f);
}
void parts(World& w) {
    archWindow(w, "dg_arch", 1.64f, .40f, 1.08f); archWindow(w, "dg_archc", 1.42f, .26f, 1.06f);
    { Win o; o.t = o.t2 = DK; o.rev = .30f; flatWindow(w, "dg_base", 1.36f, 1.84f, o); o.grid = true; flatWindow(w, "dg_grille", 1.44f, 1.84f, o); Win a; a.t = a.t2 = DK; a.rev = .30f; flatWindow(w, "dg_area", 1.36f, 1.55f, a); }
    { Win o; o.sillH = .24f; o.sillX = .38f; flatWindow(w, "dg_2", 1.45f, 2.9f, o); Win n; flatWindow(w, "dg_2n", 1.02f, 2.9f, n); }
    { Win o; o.sur = .45f; o.lint = .75f; o.shelf = .36f; flatWindow(w, "dg_3", 1.5f, 3.05f, o); o.n = 2; o.mull = .5f; flatWindow(w, "dg_3p", 2.65f, 3.05f, o); }
    { Win o; flatWindow(w, "dg_4", 1.4f, 2.25f, o); flatWindow(w, "dg_4n", 1.0f, 2.25f, o); }
    { Win o; o.n = 2; o.mull = .32f; o.sur = .22f; o.lint = .24f; o.sillH = .28f; o.sillX = .3f; flatWindow(w, "dg_c2p", 2.35f, 2.75f, o); o.n = 1; flatWindow(w, "dg_c2", 1.3f, 2.75f, o); }
    { Win o; o.n = 2; o.mull = .32f; flatWindow(w, "dg_c3p", 2.45f, 2.0f, o); flatWindow(w, "dg_c4p", 2.45f, 2.1f, o); o.n = 1; o.sur = .16f; o.lint = .3f; o.shelf = .2f; flatWindow(w, "dg_c3", 1.32f, 2.0f, o); }
    { Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; b.tint = ST; float r = .085f; std::vector<vec2> p{{r * .8f, 0}, {r * .8f, .06f}, {r * .5f, .1f}, {r * 1.05f, .27f}, {r * .95f, .36f}, {r * .45f, .62f}, {r * .8f, .69f}, {r * .8f, .76f}}; if (l) p = {{r * .7f, 0}, {r, .3f}, {r * .5f, .6f}, {r * .8f, .76f}}; b.lathe(p, l ? 5 : 10, {0, 0, 0}, M_LIMESTONE, PI, 2 * PI); } reg3(w, "dg_baluster", P, 40, 1e9f, 0, .8f, false); }
    {   // copper eyebrow dormer: half-round barrel running back into the slope, dark louvre in front
        Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; int S = l ? 8 : 18; b.tint = CU; archLoft(b, {{.80f, .30f, 2.6f}, {.80f, .30f, 0}, {.84f, .30f, -.04f}, {.84f, .30f, -.12f}, {.70f, .30f, -.12f}, {.62f, .30f, .02f}}, -.35f, S, M_COPPER); b.tint = {}; lunette(b, -.62f, .62f, .62f, .30f, -.35f, .01f, M_DARK, S); if (!l) { b.tint = CU; for (int k = 0; k < 7; k++) { float z = -.28f + k * .16f, h = std::sqrt(std::max(.02f, .38f - std::max(0.f, z - .3f) * std::max(0.f, z - .3f))); b.box({-h, -.03f, z}, {h, 0, z + .05f}, M_COPPER, NOB); } } } reg3(w, "dg_dormer", P, 60, 1e9f, 0, 2.6f); }
    {   // big iron torch lantern of the theatre door: bracket at the origin (wall), body .55 m out, crown of spikes
        Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; const float o = .52f; int S = 8; b.poly({{-.045f, 0, -.42f}, {-.045f, -.08f, -.36f}, {-.045f, -o - .1f, -.10f}, {-.045f, -o - .1f, .06f}, {-.045f, 0, .06f}}, M_IRON); b.poly({{.045f, 0, .06f}, {.045f, -o - .1f, .06f}, {.045f, -o - .1f, -.10f}, {.045f, -.08f, -.36f}, {.045f, 0, -.42f}}, M_IRON); b.quad({-.045f, -o - .1f, .06f}, {.045f, -o - .1f, .06f}, {.045f, 0, .06f}, {-.045f, 0, .06f}, M_IRON); b.quad({-.045f, 0, -.42f}, {.045f, 0, -.42f}, {.045f, -o - .1f, -.10f}, {-.045f, -o - .1f, -.10f}, M_IRON); b.box({-.09f, -.05f, -.48f}, {.09f, .02f, .10f}, M_IRON, NOB);
            vec3 c{0, -o, 0}; b.lathe({{.03f, -.16f}, {.09f, -.08f}, {.10f, .06f}, {.05f, .10f}, {.045f, .16f}}, S, c, M_IRON); if (!l) { b.lathe({{.055f, .16f}, {.095f, .46f}}, S, c, M_DARK, 0, 2 * PI, false); for (int k = 0; k < S; k++) { float a = k * PI / 4; b.cyl(c + vec3{.06f * std::cos(a), .06f * std::sin(a), .16f}, c + vec3{.105f * std::cos(a), .105f * std::sin(a), .47f}, .012f, .012f, 4, M_IRON, false); } } else b.lathe({{.06f, .16f}, {.105f, .46f}}, 6, c, M_IRON);
            b.lathe({{.10f, .46f}, {.17f, .48f}, {.18f, .56f}, {.145f, .60f}}, S, c, M_IRON, 0, 2 * PI, false); b.lathe({{.135f, .60f}, {.20f, 1.12f}}, S, c, M_LAMPGLOW, PI / 8, 2 * PI + PI / 8, false); for (int k = 0; k < S; k++) { float a = k * PI / 4 + PI / 8; b.cyl(c + vec3{.138f * std::cos(a), .138f * std::sin(a), .60f}, c + vec3{.206f * std::cos(a), .206f * std::sin(a), 1.13f}, .013f, .013f, 4, M_IRON, false); }
            b.lathe({{.20f, 1.10f}, {.27f, 1.12f}, {.28f, 1.17f}, {.24f, 1.20f}, {.22f, 1.27f}, {.12f, 1.33f}, {.03f, 1.36f}}, S, c, M_IRON, 0, 2 * PI, false); int n = 8; for (int k = 0; k < n; k++) { float a = 2 * PI * k / n; vec3 d{std::cos(a), std::sin(a), 0}; bool st = k % 2 == 0; std::vector<vec3> q; for (int j = 0; j <= (l ? 2 : 5); j++) { float t = j / (l ? 2.f : 5.f); q.push_back(c + d * (st ? .235f + .02f * t : .235f + .10f * t * t) + vec3{0, 0, 1.18f + (st ? .46f : .34f) * t}); } for (size_t j = 0; j + 1 < q.size(); j++) { float r0 = .019f * (1 - .8f * j / (q.size() - 1.f)), r1 = .019f * (1 - .8f * (j + 1) / (q.size() - 1.f)); b.cyl(q[j], q[j + 1], r0, r1, 4, M_IRON, false); } }
            if (!l) for (int k = 0; k < 16; k++) { float a = 2 * PI * k / 16; vec3 d{std::cos(a), std::sin(a), 0}; b.cyl(c + d * .262f + vec3{0, 0, 1.17f}, c + d * .272f + vec3{0, 0, 1.24f}, .016f, .003f, 4, M_IRON, false); } }
        reg3(w, "dg_torch", P, 35, 1e9f, 0, 1.8f); }
    {   // poster case: black frame, lit strip along the top, glass; the sheet inside is put in separately
        Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; b.tint = NOIR; const float a = .54f, h = .83f; b.box({-a, -.11f, -h}, {-a + .07f, 0, h}, M_PAINT, NOB); b.box({a - .07f, -.11f, -h}, {a, 0, h}, M_PAINT, NOB); b.box({-a, -.11f, -h}, {a, 0, -h + .08f}, M_PAINT, NOB); b.box({-a, -.13f, h - .05f}, {a, 0, h}, M_PAINT, NOB); b.tint = {255, 250, 236}; b.quad({-a + .07f, -.05f, h - .19f}, {a - .07f, -.05f, h - .19f}, {a - .07f, -.05f, h - .05f}, {-a + .07f, -.05f, h - .05f}, M_SIGN); } reg3(w, "dg_poster", P, 60, 1e9f, 0, 1.1f, false); }
}
// the glass shader picks blinds from a hash of the seed; this finds a seed that leaves the window bare and dark, as the base windows are in the walk
float bare(int k, int lit = 0) { auto h11 = [](float p) { p = p * .1031f - std::floor(p * .1031f); p *= p + 33.33f; p *= p + p; return p - std::floor(p); }; float s = .11f + .0137f * k; for (int i = 0; i < 60000; i++, s += .01713f) { s -= std::floor(s); float b = h11((s * 911 + 1) * 2.17f); float r = h11((s * 911 + 1) * 1.93f); if (b > .62f && b < .84f && (!lit || (lit < 0 ? r < .35f : r > .95f && (lit < 2 || (h11((s * 911 + 1) * 4.7f) < .3f && h11((s * 911 + 1) * 5.9f) > .8f && h11((s * 911 + 1) * 9.1f) > .5f))))) break; } return s; }
void pane(World& w) {                                                     // plain sheet of glass sized by the instance, for doors: its seed can be chosen, static glass picks its own blinds
    Proto q; q.name = "dg_pane"; q.nlod = 1; q.dist[0] = 1e9f; q.radius = 1.6f; q.shadow = false; MeshBuilder b; b.quad({-1, 0, -1}, {1, 0, -1}, {1, 0, 1}, {-1, 0, 1}, M_GLASS); const float U[4] = {-1, 1, 1, -1}, V[4] = {-1, -1, 1, 1}; for (int k = 0; k < 4; k++) { b.v[k].p = {0, 0, 0}; b.v[k].u = U[k]; b.v[k].v = V[k]; } q.lod[0].v = b.v; q.lod[0].i = b.i; w.addProto(std::move(q));
}
// ---- walls ---------------------------------------------------------------------------
void tag(MeshBuilder& b, size_t v0, float ch, float z0) { float ph = z0 / ch - std::floor(z0 / ch); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = uint8_t(clampf(ch * 100, 1, 255)); b.v[i].ex[1] = uint8_t(ph * 255); } }     // ashlar: course height and phase for the wall shader
struct Fc { Face f; World& w; MeshBuilder& b;
    void in(Tint t = {}) { b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = t; }
    void put(const char* n, float x, float y, float z, float W = 0, float H = 0, Tint t = {}, float seed = -1) { w.put(n, fp(f, x, y, z), f.yaw, W / 2, H / 2, t, 1, seed); }
    void wall(float x0, float x1, float z0, float z1, const std::vector<Opening>& op, float rev, Mat m, Tint t, float y = 0, float ch = 0, float cz = 0) { in(t); size_t v0 = b.v.size(); b.wall(x0, x1, z0, z1, op, rev, m, y); if (ch > 0) tag(b, v0, ch, cz); }
    void box(vec3 a, vec3 c, Mat m, Tint t, int skip = NOB) { in(t); b.box(a, c, m, skip); }
};
const float CH = .89f, CZ = 42.62f;                                      // base courses: joints at 42.62, 43.51, 44.40, 45.29
Opening op(float x, float z0, float z1, float W, bool arch = false) { Opening o; o.x = x; o.z0 = z0; o.z1 = z1; o.hw = W / 2; o.arch = arch; return o; }
void balusters(Fc& F, float x, float W, float y, float z0 = 47.14f) {    // sunk panel with half balusters
    F.in(STX); F.b.quad({x - W / 2, y - .005f, z0}, {x + W / 2, y - .005f, z0}, {x + W / 2, y - .005f, z0 + .78f}, {x - W / 2, y - .005f, z0 + .78f}, M_DARK); int n = int(W / .235f); for (int k = 0; k < n; k++) F.put("dg_baluster", x - W / 2 + W * (k + .5f) / n, y - .01f, z0 + .01f);
}
void pedestal(Fc& F, float x, float W, float y, bool bal) {              // projecting pedestal under a main-floor window, standing on the belt
    float z0 = 46.45f; F.in(ST); size_t v0 = F.b.v.size(); float p = y - .24f; if (bal) { float a = W / 2 - .34f; F.b.box({x - W / 2, p, z0}, {x + W / 2, y + .05f, 47.14f}, M_LIMESTONE, NOB | 16 | 32); for (int e = -1; e <= 1; e += 2) F.b.box({e < 0 ? x - W / 2 : x + a, p, 47.14f}, {e < 0 ? x - a : x + W / 2, y + .05f, 47.92f}, M_LIMESTONE, NOB | 16 | 32); F.b.quad({x - a, p, 47.14f}, {x + a, p, 47.14f}, {x + a, y - .02f, 47.14f}, {x - a, y - .02f, 47.14f}, M_LIMESTONE); } else { F.b.box({x - W / 2, p, z0}, {x + W / 2, y + .05f, 47.92f}, M_LIMESTONE, NOB | 16 | 32); }
    (void)v0; F.b.box({x - W / 2 - .05f, p - .06f, 47.92f}, {x + W / 2 + .05f, y + .4f, ZPED}, M_LIMESTONE, NOB); F.b.box({x - W / 2 - .04f, p - .05f, z0}, {x + W / 2 + .04f, y + .05f, z0 + .16f}, M_LIMESTONE, NOB | 16); if (bal) balusters(F, x, W - .68f, y);
}
void wing(Fc& F, float x0, float x1, const std::vector<float>& c, int kind, const std::function<int(int)>& bay) {   // brick bays from the belt to the cornice. bay(): 1 blind attic panel, 2 paired windows above, 4 blind balusters
    std::vector<Opening> A, B, C, Q; const float R = 1.60f;
    for (size_t k = 0; k < c.size(); k++) { int t = bay(int(k)); A.push_back(op(c[k], ZPED, 54.66f, 2 * R, true)); if (t & 2) { for (float s : {-.76f, .76f}) { B.push_back(op(c[k] + s, 55.6f, 58.5f, 1.02f)); Q.push_back(op(c[k] + s, 64.97f, 67.1f, 1.0f)); } C.push_back(op(c[k], 60.6f, 63.65f, 2.65f)); } else { B.push_back(op(c[k], 55.6f, 58.5f, 1.45f)); C.push_back(op(c[k], 60.6f, 63.65f, 1.5f)); if (!(t & 1)) Q.push_back(op(c[k], 64.97f, 67.1f, 1.4f)); } }
    F.wall(x0, x1, ZBELT + .3f, ZPED, {}, 0, M_LIMESTONE, ST, 0, .82f, 46.46f); F.wall(x0, x1, ZPED, 55.2f, A, 0, M_BRICK_HALL, BK); F.wall(x0, x1, 55.2f, 59.8f, B, .22f, M_BRICK_HALL, BK); F.wall(x0, x1, 59.8f, 64.8f, C, .22f, M_BRICK_HALL, BK); F.wall(x0, x1, 64.8f, ZCOR + .3f, Q, .22f, M_BRICK_HALL, BK);
    for (size_t k = 0; k < c.size(); k++) { int t = bay(int(k)); float x = c[k]; F.put("dg_arch", x, 0, 51.0f, 2.16f, 5.8f); pedestal(F, x, 3.36f, 0, t & 4);
        if (t & 2) { for (float s : {-.76f, .76f}) { F.put("dg_2n", x + s, 0, 57.05f, 1.02f, 2.9f); F.put("dg_4n", x + s, 0, 66.095f, 1.0f, 2.25f); } F.box({x - 1.66f, -.13f, 55.36f}, {x + 1.66f, .2f, 55.6f}, M_LIMESTONE, ST); F.put("dg_3p", x, 0, 62.125f, 2.65f, 3.05f); }
        else { F.put("dg_2", x, 0, 57.05f, 1.45f, 2.9f); F.put("dg_3", x, 0, 62.125f, 1.5f, 3.05f); if (t & 1) { F.box({x - .78f, -.05f, 64.75f}, {x + .78f, .02f, 67.15f}, M_LIMESTONE, STD); F.box({x - .6f, -.07f, 65.0f}, {x + .6f, -.04f, 66.95f}, M_LIMESTONE, ST); } else F.put("dg_4", x, 0, 66.095f, 1.4f, 2.25f); } }
}
void corner(World& w, vec2 c, float sx, float sy, float lx, float ly) {  // even rusticated pier round a corner; sx, sy point into the building
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); auto bx = [&](float o, float z0, float z1, float ex, Tint t, int sk) { vec2 a = c - vec2{sx * o, sy * o}, d = c + vec2{sx * (lx + ex), sy * (ly + ex)}; b.tint = t; b.box({std::min(a.x, d.x), std::min(a.y, d.y), z0}, {std::max(a.x, d.x), std::max(a.y, d.y), z1}, M_LIMESTONE, sk); };
    bx(.03f, 46.4f, ZCOR + .2f, -.03f, STX, 16 | 32); bx(.12f, 46.4f, 47.28f, .06f, ST, 16); bx(.10f, 47.30f, 48.08f, .04f, ST, 16);
    float z = 48.1f; auto run = [&](float z1) { int n = int((z1 - z) / .305f + .5f); float h = (z1 - z) / n; for (int k = 0; k < n; k++) bx(.075f, z + k * h + .024f, z + (k + 1) * h - .024f, 0, (k * 7 + int(c.x)) % 5 == 0 ? STD : ST, 0); z = z1; }; run(59.5f); z = 60.45f; run(ZCOR);
}
void column(World& w, vec3 p) { MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = ST; b.column(p, 10.6f, .74f, 0, M_LIMESTONE, true, 72); b.tint = {}; }
void centre(Fc& F, float xc, float s, bool south) {                      // five stone bays behind six columns; s mirrors the bays
    auto X = [&](float o) { return xc + s * o; }; const float a = xc - CEN, c = xc + CEN; std::vector<Opening> A, B, C, Q; float bo[5] = {-9.45f, -4.72f, 0, 4.72f, 9.45f};
    for (int k = 0; k < 5; k++) { bool wide = k % 2 == 0; A.push_back(op(X(bo[k]), ZPED, 54.66f, 2.76f, true)); B.push_back(op(X(bo[k]), 55.65f, 58.4f, wide ? 2.35f : 1.3f)); C.push_back(op(X(bo[k]), 61.2f, 63.2f, wide ? 2.45f : 1.32f)); if (wide) Q.push_back(op(X(bo[k]), 64.6f, 66.7f, 2.45f)); } if (s < 0) for (auto* v : {&A, &B, &C, &Q}) std::reverse(v->begin(), v->end());
    float r = CREC; F.wall(a + 1.35f, c - 1.35f, ZPED, 55.3f, A, 0, M_LIMESTONE, STD, r, .62f, 48.1f); F.wall(a + 1.35f, c - 1.35f, 55.3f, 58.8f, B, .22f, M_LIMESTONE, STD, r, .62f, 48.1f); F.wall(a, c, 61, 64.0f, C, .22f, M_LIMESTONE, ST, 0, .60f, 61); F.wall(a, c, 64.0f, ZCOR + .3f, Q, .22f, M_LIMESTONE, ST, 0, .60f, 61);
    for (float x : {a, c - 1.35f}) { F.in(ST); size_t v0 = F.b.v.size(); F.b.box({x, -.05f, ZPED}, {x + 1.35f, r, 58.8f}, M_LIMESTONE, NOB | 16 | 32); tag(F.b, v0, .62f, 48.1f); }      // antae beside the end columns
    float yb = -CFWD; F.wall(a, c, ZBELT + .3f, 47.92f, {}, 0, M_LIMESTONE, ST, yb + .06f, .82f, 46.46f); F.in(ST); F.b.quad({a, 0, ZBELT + .3f}, {a, yb + .06f, ZBELT + .3f}, {a, yb + .06f, 47.95f}, {a, 0, 47.95f}, M_LIMESTONE); F.b.quad({c, yb + .06f, ZBELT + .3f}, {c, 0, ZBELT + .3f}, {c, 0, 47.95f}, {c, yb + .06f, 47.95f}, M_LIMESTONE); F.box({a, yb, 47.92f}, {c, r + .1f, ZPED}, M_LIMESTONE, ST); F.box({a, yb + .02f, 46.45f}, {c, 0, 46.62f}, M_LIMESTONE, ST);
    for (int k = 0; k < 5; k++) { bool wide = k % 2 == 0; float x = X(bo[k]); F.put("dg_archc", x, r, 51.0f, 2.12f, 5.8f); F.put(wide ? "dg_c2p" : "dg_c2", x, r, 57.02f, wide ? 2.35f : 1.3f, 2.75f); F.put(wide ? "dg_c3p" : "dg_c3", x, 0, 62.2f, wide ? 2.45f : 1.32f, 2.0f);
        if (wide) { F.put("dg_c4p", x, 0, 65.65f, 2.45f, 2.1f); F.box({x - 1.42f, -.07f, 63.25f}, {x + 1.42f, .02f, 64.55f}, M_LIMESTONE, STX); F.box({x - 1.2f, -.09f, 63.45f}, {x + 1.2f, -.06f, 64.35f}, M_LIMESTONE, STD); } else { F.box({x - .8f, -.05f, 64.35f}, {x + .8f, .02f, 66.75f}, M_LIMESTONE, STD); F.box({x - .62f, -.07f, 64.55f}, {x + .62f, -.04f, 66.55f}, M_LIMESTONE, ST); }
        balusters(F, x, 2.7f, yb + .06f); }
    for (float o : COL) { column(F.w, fp(F.f, X(o), COLY, ZPED)); float x = X(o); F.box({x - .52f, -.16f, 61}, {x + .52f, .02f, ZCOR + .1f}, M_LIMESTONE, ST, NOB | 16 | 32); F.box({x - .60f, -.22f, 61}, {x + .60f, .02f, 61.4f}, M_LIMESTONE, ST); F.box({x - .60f, -.22f, 66.75f}, {x + .60f, .02f, ZCOR + .1f}, M_LIMESTONE, ST); }
    Path e = facePath(F.f, {{a - .13f, .1f}, {a - .13f, -.52f}, {c + .13f, -.52f}, {c + .13f, .1f}}); entablature(F.w, e, 58.7f, 2.30f, .72f, M_LIMESTONE, ST, CO_DENTIL); F.in(STD); F.b.quad({a - .13f, r, 58.72f}, {c + .13f, r, 58.72f}, {c + .13f, -.52f, 58.72f}, {a - .13f, -.52f, 58.72f}, M_LIMESTONE); F.b.quad({a - .8f, -1.26f, 61.0f}, {c + .8f, -1.26f, 61.0f}, {c + .8f, .02f, 61.12f}, {a - .8f, .02f, 61.12f}, M_COPPER);
}
void beltRun(World& w, const Path& p) {                                  // heavy torus over small steps; the weather side has gone dark
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = STD; b.sweep(p.p, p.closed, {{0, -.16f}, {.03f, -.16f}, {.03f, -.08f}, {.07f, -.07f}, {.07f, 0}, {.12f, .01f}}, ZBELT, M_LIMESTONE); b.tint = {132, 112, 102}; b.sweep(p.p, p.closed, {{.12f, .01f}, {.22f, .03f}, {.29f, .09f}, {.31f, .17f}}, ZBELT, M_LIMESTONE); b.tint = ST; b.sweep(p.p, p.closed, {{.31f, .17f}, {.29f, .26f}, {.22f, .33f}, {.20f, .36f}, {.20f, .42f}, {0, .45f}}, ZBELT, M_LIMESTONE); b.tint = {};
}
void upperTrim(World& w, const Path& p) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = ST; b.sweep(p.p, true, {{0, 0}, {.05f, 0}, {.05f, .20f}, {.09f, .22f}, {.09f, .38f}, {.13f, .42f}}, ZSTR, M_LIMESTONE); b.tint = {128, 112, 102}; b.sweep(p.p, true, {{.13f, .42f}, {.24f, .50f}, {.33f, .54f}, {.33f, .74f}, {.37f, .82f}, {.37f, .88f}, {0, .98f}}, ZSTR, M_LIMESTONE);
    b.tint = STD; b.sweep(p.p, true, {{0, 0}, {.10f, 0}, {.12f, .10f}, {.12f, .30f}, {.20f, .33f}, {.26f, .44f}, {.84f, .46f}, {.84f, .60f}, {.92f, .66f}}, ZCOR, M_LIMESTONE); along(p, .32f, .13f, [&](vec2 q, float yaw) { w.put("dentil", {q.x, q.y, ZCOR + .10f}, yaw, 0, 0, STD, 1.25f); });
    b.tint = CU; b.sweep(p.p, true, {{.92f, .64f}, {.98f, .66f}, {.99f, .80f}, {1.03f, .87f}, {1.07f, .98f}, {1.07f, 1.07f}, {1.12f, 1.10f}, {1.15f, 1.33f}, {1.18f, 1.38f}, {1.18f, 1.46f}, {1.10f, 1.50f}, {.76f, 1.44f}}, ZCOR, M_COPPER); b.tint = {}; crestRow(w, p, ZCOR + 1.46f, .46f, .85f, "antefix_copper", CU, 1.07f);
}

// ---- doors, lamps, posters, terrace ------------------------------------------------------
const Tint MAHOG{92, 38, 34}, WOODB{112, 74, 54}, BLK{26, 26, 28};
float segZ(float x, float hw, float zs, float za) { float h = za - zs, R = (hw * hw + h * h) / (2 * h); return za - R + std::sqrt(std::max(0.f, R * R - x * x)); }
// segmental-headed doorway in a wall that has a square opening up to za: spandrels, soffit, frame, fanlight and two glazed leaves
void segDoor(Fc& F, float x, float hw, float z0, float zs, float za, float rev, Mat m, Tint t, Tint wood, float y, float zt, bool solidLow, float glow, int lit) {
    MeshBuilder& b = F.b; const int S = 12; F.in(t); size_t v0 = b.v.size();
    for (int k = 0; k < S; k++) { float a = -hw + 2 * hw * k / S, c = -hw + 2 * hw * (k + 1) / S, za0 = segZ(a, hw, zs, za), za1 = segZ(c, hw, zs, za); b.quad({x + a, y, za0}, {x + c, y, za1}, {x + c, y, za + .002f}, {x + a, y, za + .002f}, m); b.quad({x + a, y + rev, za0}, {x + c, y + rev, za1}, {x + c, y, za1}, {x + a, y, za0}, m); } if (m == M_GRANITE) tag(b, v0, CH, CZ);
    float yd = y + rev - .16f; b.tint = wood; const float J = .09f; b.box({x - hw, yd, z0}, {x - hw + J, yd + .16f, zs + .12f}, M_WOOD, NOB | 1 | 32); b.box({x + hw - J, yd, z0}, {x + hw, yd + .16f, zs + .12f}, M_WOOD, NOB | 2 | 32); b.box({x - hw, yd - .02f, zt - .08f}, {x + hw, yd + .16f, zt + .08f}, M_WOOD, NOB | 1 | 2);
    for (int k = 0; k < S; k++) { float a = -hw + 2 * hw * k / S, c = -hw + 2 * hw * (k + 1) / S, za0 = segZ(a, hw, zs, za), za1 = segZ(c, hw, zs, za); b.quad({x + a, yd, za0 - .12f}, {x + c, yd, za1 - .12f}, {x + c, yd, za1}, {x + a, yd, za0}, M_WOOD); }     // arched head of the frame
    { b.tint = {}; std::vector<vec3> p{{x - hw + J, yd + .06f, zt + .08f}, {x + hw - J, yd + .06f, zt + .08f}}; for (int k = 0; k <= S; k++) { float q = (hw - J) * (1 - 2.f * k / S); p.push_back({x + q, yd + .06f, segZ(q, hw, zs, za) - .05f}); } if (glow > 0) b.tint = {58, 44, 30}; b.poly(p, glow > 0 ? M_PAINT : M_GLASS); if (glow > 0) { b.tint = {}; b.sphere({x - .12f, yd + .02f, zt + .36f}, {.17f, .04f, .09f}, 12, M_LAMPGLOW); } }
    for (int e = -1; e <= 1; e += 2) { float x0 = e < 0 ? x - hw + J : x + .008f, x1 = e < 0 ? x - .008f : x + hw - J, z1 = zt - .08f, d0 = yd + .03f, d1 = yd + .09f, st = .11f, zl = z0 + (solidLow ? 1.02f : .30f); b.tint = wood; b.box({x0, d0, z0 + .01f}, {x0 + st, d1, z1}, M_WOOD, NOB | 16 | 32); b.box({x1 - st, d0, z0 + .01f}, {x1, d1, z1}, M_WOOD, NOB | 16 | 32); b.box({x0, d0, z1 - .15f}, {x1, d1, z1}, M_WOOD, NOB | 1 | 2 | 32); b.box({x0, d0, z0 + .01f}, {x1, d1, z0 + .30f}, M_WOOD, NOB | 1 | 2 | 16); b.box({x0, d0, z0 + .96f}, {x1, d1, z0 + 1.10f}, M_WOOD, NOB | 1 | 2); if (solidLow) b.quad({x0 + st, d1 - .02f, z0 + .3f}, {x1 - st, d1 - .02f, z0 + .3f}, {x1 - st, d1 - .02f, z0 + .96f}, {x0 + st, d1 - .02f, z0 + .96f}, M_WOOD);
        { float pw = x1 - x0 - 2 * st, ph = z1 - .15f - zl; F.put("dg_pane", (x0 + x1) / 2, d1 - .02f, zl + ph / 2, pw, ph, {}, bare(int(x * 7) + e, lit)); if (lit > 0) F.w.commonRoom("dg_pane", 3, z0, 3.3f); } F.in(); b.box({x0 + .05f, d0 - .06f, z0 + 1.02f}, {x1 - .05f, d0 - .035f, z0 + 1.05f}, M_ALU, 0); }
    b.tint = {};
}
struct Sheet { float x, z; int a, b; };                                 // poster: place, two colours, layout
void poster(Fc& F, float x, float y, float z, Tint bg, Tint c2, Tint c3, int lay) {
    F.put("dg_poster", x, y, z); MeshBuilder& b = F.b; const float a = .465f, z0 = z - .75f, z1 = z + .64f, yy = y - .045f; auto q = [&](float u0, float u1, float v0, float v1, Tint t, float d) { F.in(t); b.quad({x - a + 2 * a * u0, yy - d, mixf(z0, z1, v0)}, {x - a + 2 * a * u1, yy - d, mixf(z0, z1, v0)}, {x - a + 2 * a * u1, yy - d, mixf(z0, z1, v1)}, {x - a + 2 * a * u0, yy - d, mixf(z0, z1, v1)}, M_PAINT); };
    q(0, 1, 0, 1, bg, 0); if (lay == 0) { q(0, 1, 0, .46f, c2, .004f); q(.5f, 1, .46f, 1, c3, .004f); } else if (lay == 1) { q(.08f, .92f, .30f, .74f, c2, .004f); q(.2f, .8f, .36f, .56f, c3, .007f); } else if (lay == 2) { q(0, 1, 0, .34f, c2, .004f); q(.12f, .7f, .42f, .78f, c3, .004f); } else if (lay == 3) { q(.5f, 1, .5f, 1, c2, .004f); q(0, .5f, 0, .5f, c3, .004f); }
    Tint w1 = bg.r + bg.g + bg.b > 520 ? Tint{70, 72, 78} : Tint{236, 236, 230}; for (int k = 0; k < 4; k++) q(.1f, .1f + .62f - .13f * float((k * 7 + lay) % 4), .90f - k * .045f, .918f - k * .045f, w1, .010f); for (int k = 0; k < 3; k++) q(.1f, .48f - .07f * float((k + lay) % 3), .10f + k * .04f, .115f + k * .04f, w1, .010f); b.tint = {};
}
void medallion(Fc& F, float x, float z) {                                // cast disc over the College Walk doors: rim, star of rays, boss
    MeshBuilder& b = F.b; F.in({92, 88, 86}); auto ring = [&](float r0, float y0, float r1, float y1) { const int S = 36; for (int k = 0; k < S; k++) { float a = 2 * PI * k / S, c = 2 * PI * (k + 1) / S; b.quad({x + r0 * std::cos(a), y0, z + r0 * std::sin(a)}, {x + r0 * std::cos(c), y0, z + r0 * std::sin(c)}, {x + r1 * std::cos(c), y1, z + r1 * std::sin(c)}, {x + r1 * std::cos(a), y1, z + r1 * std::sin(a)}, M_GRANITE); } };
    ring(.60f, 0, .60f, -.07f); ring(.60f, -.07f, .54f, -.09f); ring(.54f, -.09f, .50f, -.05f); ring(.50f, -.05f, .16f, -.04f); ring(.16f, -.04f, .14f, -.09f); ring(.14f, -.09f, 0, -.11f); for (int k = 0; k < 12; k++) { float a = k * PI / 6, c = a + PI / 24, d = a - PI / 24; vec3 t{x + .49f * std::cos(a), -.05f, z + .49f * std::sin(a)}, m{x + .17f * std::cos(a), -.085f, z + .17f * std::sin(a)}, l{x + .2f * std::cos(c), -.043f, z + .2f * std::sin(c)}, r{x + .2f * std::cos(d), -.043f, z + .2f * std::sin(d)}; b.tint = {128, 122, 116}; b.tri(m, t, l, M_GRANITE); b.tri(m, r, t, M_GRANITE); } b.tint = {};
}
void torch(Fc& F, float x, float y, float z, float s, float lm) { F.w.put("dg_torch", fp(F.f, x, y, z), F.f.yaw, 0, 0, {}, s); light(F.w, fp(F.f, x, y - .75f * s, z + .85f * s), WARM, lm, 3.6f); }
void southFront(Fc& F, float XM) {
    const Tint WH{232, 230, 222}, RD{176, 34, 52}, NV{36, 44, 92}, BL{60, 116, 150}, CY{120, 190, 206}, GN{70, 130, 74}, OR{206, 130, 60}, GY{120, 120, 112}, TL{40, 140, 128}, OL{112, 118, 82}, DKB{34, 36, 44}, YE{214, 186, 84}; struct Q { int b; float d; Tint a, c, e; int l; };
    const Q q[] = {{0, 1.45f, WH, CY, WH, 1}, {1, 2.15f, DKB, BL, YE, 0}, {2, 2.05f, GN, OL, WH, 2}, {3, 1.85f, GY, DKB, OL, 1}, {3, 3.42f, WH, GY, YE, 2}, {4, 1.65f, RD, RD, WH, 4}, {4, 3.05f, OL, TL, NV, 3}, {5, 1.65f, WH, GY, GY, 2}, {5, 3.05f, BL, CY, BL, 1}, {6, 1.65f, CY, OR, YE, 0}, {6, 3.0f, RD, WH, GN, 1}, {7, 1.65f, WH, GN, GY, 1}, {7, 3.05f, NV, CY, WH, 2}, {8, 1.65f, YE, OR, DKB, 0}, {8, 3.15f, WH, BL, GY, 2}, {9, 2.05f, CY, BL, RD, 2}, {10, 2.1f, WH, WH, GY, 1}, {11, 1.55f, WH, YE, GY, 2}, {11, 2.85f, CY, NV, WH, 1}, {12, 1.3f + .1f, BL, TL, CY, 0}};
    for (auto& p : q) { float x = XM + BAY[p.b] + p.d, y = std::fabs(x - XM) < CEN ? -CFWD + .12f : 0; poster(F, x, y, 42.33f, p.a, p.c, p.e, p.l); }
    for (int k : {2, 10}) { float x = XM + BAY[k], g = F.w.groundZ(X0 + x, Y0 - .7f); segDoor(F, x, .83f, g - .02f, 43.16f, 43.5f, .55f, M_GRANITE, GRB, {30, 26, 26}, 0, 42.75f, false, 0, -1); F.box({x - 1.0f, -.35f, g - .4f}, {x + 1.0f, .6f, g + .03f}, M_GRANITE, GRB, NOB | 16); medallion(F, x, 44.75f); for (float d : {-1.36f, 1.36f}) torch(F, x + d, 0, 42.95f, .74f, 300); }
    text3d(F.w, "txt_dg_dodge", fp(F.f, 2.05f, -.01f, 42.0f), F.f.yaw, BLK);
}
void northDoor(Fc& F, float x) {                                         // campus-level door in the middle bay. The walk never shows this side: placed by the accessibility notes, its form is a guess
    const float y = -CFWD - .28f, zf = 46.52f, g = F.w.groundZ(X0 + x, Y1 + 2.5f); const int n = std::max(1, int((zf - g) / .16f + .5f)); for (int k = 0; k < n; k++) F.box({x - 1.6f - k * .02f, y - 1.0f - k * .32f, g - .4f}, {x + 1.6f + k * .02f, 0, zf - k * (zf - g) / n}, M_GRANITE, GRB, NOB | 16);
    segDoor(F, x, .92f, zf + .01f, 48.98f, 49.0f, .30f, M_LIMESTONE, ST, {70, 48, 38}, y, 48.45f, true, 0, -1); for (float e : {-1.12f, 1.12f}) { F.box({x + e - .20f, y - .04f, zf}, {x + e + .20f, .4f, 49.0f}, M_LIMESTONE, ST); F.box({x + e - .23f, y - .07f, zf}, {x + e + .23f, .4f, zf + .22f}, M_LIMESTONE, STD); torch(F, x + e * 1.9f, -CFWD + .06f, 47.35f, .66f, 260); }
    F.box({x - 1.36f, y - .06f, 49.0f}, {x + 1.36f, .4f, 49.34f}, M_LIMESTONE, ST, 0); F.box({x - 1.48f, y - .20f, 49.34f}, {x + 1.48f, .4f, 49.48f}, M_LIMESTONE, ST, 0);
}
void theatre(Fc& F) {                                                    // Broadway front: door, name board, lanterns, display case, banner. x runs south from the north corner
    MeshBuilder& b = F.b; auto X = [&](float y) { return Y1 - y; }; const float xd = X(-79.95f), g = F.w.groundZ(X0 - .6f, -79.95f), y = 0;
    F.wall(0, D, 39.4f, 44.5f, {op(xd, 39.6f, 44.5f, 1.84f), op(X(-84.2f), 43.34f, 44.5f, 1.44f)}, .62f, M_GRANITE, GRB, 0, CH, CZ); F.wall(0, D, 44.5f, ZBELT + .05f, {op(X(-84.2f), 44.5f, 45.18f, 1.44f)}, .62f, M_GRANITE, GRB, 0, CH, CZ); F.put("dg_grille", X(-84.2f), 0, 44.26f, 1.44f, 1.84f);
    segDoor(F, xd, .92f, g + .02f, 44.2f, 44.5f, .62f, M_GRANITE, GRB, MAHOG, y, 43.52f, true, 1, 1); { F.in(); for (vec3 q : {vec3{.50f, 43.02f, .11f}, vec3{-.36f, 42.86f, .06f}}) F.b.sphere({xd + q.x, y + .62f - .10f, q.y}, {q.z, .012f, q.z * .42f}, 10, M_LAMPGLOW); } F.box({xd - .92f, 0, g - .4f}, {xd + .92f, .65f, g + .04f}, M_GRANITE, GRB, NOB | 16); light(F.w, fp(F.f, xd, .25f, 44.2f), {1.f, .62f, .30f}, 260, 3);
    F.box({xd - 1.0f, -.20f, 43.44f}, {xd + 1.0f, .05f, 43.90f}, M_PAINT, BLK, NOB); F.in({255, 252, 244}); b.quad({xd - .97f, -.205f, 43.60f}, {xd + .97f, -.205f, 43.60f}, {xd + .97f, -.205f, 43.87f}, {xd - .97f, -.205f, 43.87f}, M_SIGN); text3d(F.w, "txt_dg_miller", fp(F.f, xd, -.215f, 43.735f), F.f.yaw, BLK);
    F.in(); for (int k = 0; k < 4; k++) { float x = xd - .78f + k * .52f; b.cyl({x, -.08f, 43.435f}, {x, -.08f, 43.43f}, .05f, .05f, 10, M_LAMPGLOW); } light(F.w, fp(F.f, xd, -.15f, 43.3f), WARM, 500, 4); for (float d : {-1.46f, 1.46f}) torch(F, xd + d, 0, 43.12f, .94f, 200);
    // display case with the sign over it
    const float c0 = X(-85.33f), c1 = X(-88.43f), z0 = 41.15f, z1 = 43.32f; F.box({c0, -.16f, z0}, {c0 + .09f, 0, z1}, M_PAINT, BLK); F.box({c1 - .09f, -.16f, z0}, {c1, 0, z1}, M_PAINT, BLK); F.box({c0, -.16f, z0}, {c1, 0, z0 + .10f}, M_PAINT, BLK); F.box({c0, -.18f, z1 - .06f}, {c1, 0, z1}, M_PAINT, BLK); F.in(BLK); b.quad({c0, -.02f, z0}, {c1, -.02f, z0}, {c1, -.02f, z1}, {c0, -.02f, z1}, M_PAINT); float w3 = (c1 - c0 - .18f) / 3; for (int k = 0; k < 3; k++) { float a = c0 + .09f + k * w3, e = a + w3; if (k) F.box({a - .03f, -.15f, z0}, {a + .03f, 0, z1}, M_PAINT, BLK); auto q = [&](float u0, float u1, float v0, float v1, Tint t, float d) { F.in({uint8_t(t.r * .5f), uint8_t(t.g * .5f), uint8_t(t.b * .5f)}); b.quad({mixf(a + .05f, e - .05f, u0), -.05f - d, mixf(z0 + .12f, z1 - .32f, v0)}, {mixf(a + .05f, e - .05f, u1), -.05f - d, mixf(z0 + .12f, z1 - .32f, v0)}, {mixf(a + .05f, e - .05f, u1), -.05f - d, mixf(z0 + .12f, z1 - .32f, v1)}, {mixf(a + .05f, e - .05f, u0), -.05f - d, mixf(z0 + .12f, z1 - .32f, v1)}, M_SIGN); }; F.in(k == 1 ? Tint{250, 240, 120} : Tint{214, 200, 150}); b.quad({a + .04f, -.06f, z1 - .27f}, {e - .04f, -.06f, z1 - .27f}, {e - .04f, -.06f, z1 - .09f}, {a + .04f, -.06f, z1 - .09f}, M_SIGN);
        if (k == 0) { q(0, 1, 0, 1, {40, 44, 52}, 0); q(.1f, .9f, .55f, .95f, {90, 120, 130}, .003f); q(.2f, .8f, .1f, .4f, {150, 90, 140}, .003f); } else if (k == 1) { q(0, 1, 0, 1, {28, 28, 32}, 0); q(.15f, .6f, .72f, .92f, {200, 198, 190}, .003f); q(.2f, .85f, .3f, .55f, {70, 70, 76}, .003f); } else { q(0, 1, 0, 1, {96, 30, 140}, 0); q(.55f, 1, .2f, 1, {40, 150, 160}, .003f); q(.05f, .95f, .05f, .32f, {60, 120, 180}, .005f); q(.12f, .6f, .62f, .86f, {226, 150, 190}, .006f); } }
    light(F.w, fp(F.f, (c0 + c1) / 2, -1.0f, 42.6f), {.8f, .75f, 1.f}, 160, 4); text3d(F.w, "txt_dg_arts", fp(F.f, (c0 + c1) / 2 - .05f, -.012f, 43.66f), F.f.yaw, BLK);
    // banner on two poles
    { const float xb = X(-87.14f); F.in(); for (float z : {44.69f, 48.17f}) { b.cyl({xb, .02f, z}, {xb, -2.18f, z}, .035f, .03f, 8, M_ALU); b.sphere({xb, -2.22f, z}, {.06f, .06f, .06f}, 8, M_ALU); F.box({xb - .09f, -.03f, z - .14f}, {xb + .09f, .01f, z + .14f}, M_ALU, {}); } F.in({34, 92, 168}); b.quad({xb - .012f, -.82f, 44.92f}, {xb - .012f, -2.14f, 44.92f}, {xb - .012f, -2.14f, 48.14f}, {xb - .012f, -.82f, 48.14f}, M_FABRIC); b.quad({xb + .012f, -2.14f, 44.92f}, {xb + .012f, -.82f, 44.92f}, {xb + .012f, -.82f, 48.14f}, {xb + .012f, -2.14f, 48.14f}, M_FABRIC); F.box({xb - .02f, -2.16f, 44.88f}, {xb + .02f, -.80f, 44.93f}, M_ALU, {}, 0); for (int e = 0; e < 2; e++) text3d(F.w, "txt_dg_banner", fp(F.f, xb + (e ? .013f : -.013f), -1.48f, 46.53f), F.f.yaw + (e ? PI / 2 : -PI / 2), W0); b.tint = {}; }
}
void linkWall(World& w) {                                                // screen wall with two doorways between Dodge and Lewisohn on Broadway
    const float yn = -61.35f, xs = X0 + .22f, len = yn - Y1; Fc F{{{xs, yn, 0}, -PI / 2, len}, w, w.st}; MeshBuilder& b = w.st; const float d[2] = {yn + 65.75f, yn + 68.85f}; std::vector<Opening> o; for (float x : d) o.push_back(op(x, 39.6f, 44.70f, 2.0f));
    F.wall(0, len, 39.4f, 44.70f, o, .95f, M_GRANITE, GRB, 0, CH, CZ); F.wall(0, len, 44.70f, ZBELT + .05f, {}, 0, M_GRANITE, GRB, 0, CH, CZ); for (float x : d) { float g = w.groundZ(xs - .8f, yn - x); segDoor(F, x, 1.0f, g + .02f, 44.37f, 44.70f, .95f, M_GRANITE, GRB, {52, 40, 36}, 0, 43.7f, false, 0, 1); F.box({x - 1.0f, 0, g - .4f}, {x + 1.0f, 1, g + .04f}, M_GRANITE, GRB, NOB | 16); }
    for (float yy : {-70.22f, -67.30f, -64.36f}) torch(F, yn - yy, 0, 43.12f, .94f, 200);
    b.frame({0, 0, 0}); std::vector<vec2> p{{xs, yn}, {xs, Y1}}; b.tint = STD; b.sweep(p, false, {{0, -.05f}, {.05f, -.05f}, {.05f, .02f}, {.10f, .04f}, {.20f, .10f}, {.22f, .18f}, {.18f, .26f}, {.08f, .30f}, {.05f, .34f}, {0, .36f}}, ZBELT, M_LIMESTONE); F.wall(0, len, ZBELT + .2f, 47.12f, {}, 0, M_LIMESTONE, ST, .04f, .70f, 46.42f); F.box({-.02f, -.08f, 47.12f}, {len + .02f, .62f, 47.34f}, M_LIMESTONE, ST, 0); F.in(ST); b.quad({len, .55f, 45.3f}, {0, .55f, 45.3f}, {0, .55f, 47.2f}, {len, .55f, 47.2f}, M_LIMESTONE);
    F.in({150, 34, 34}); float g = w.groundZ(xs - .5f, -61.9f); b.cyl({.55f, -.12f, g}, {.55f, -.12f, g + .75f}, .055f, .055f, 10, M_PAINT); b.sphere({.55f, -.14f, g + .80f}, {.11f, .11f, .11f}, 10, M_PAINT); for (float q : {-.09f, .09f}) b.cyl({.55f + q, -.15f, g + .80f}, {.55f + q * 1.5f, -.34f, g + .76f}, .055f, .065f, 10, M_PAINT); b.tint = {};
}
void terrace(World& w) {                                                 // walls, gate piers with urns and the sunken areas between Dodge and the plaza steps
    MeshBuilder& b = w.st; const float xe = -50.0f, ys = -88.35f, yn = -73.2f; const Tint G = GRB;
    Fc S{{{X1, ys, 0}, 0, xe - X1}, w, b}, E{{{xe, ys, 0}, PI / 2, yn - ys}, w, b}; float xd = -52.9f - X1, g = w.groundZ(-52.9f, -89.4f);
    S.wall(0, xe - X1, 39.4f, 44.15f, {op(xd, 40.f, 44.15f, 1.8f)}, .5f, M_GRANITE, G, 0, CH, CZ); S.wall(0, xe - X1, 44.15f, 47.65f, {}, 0, M_GRANITE, G, 0, CH, CZ); segDoor(S, xd, .9f, g + .02f, 43.85f, 44.15f, .5f, M_GRANITE, G, WOODB, 0, 43.45f, false, 0, -1); S.box({xd - .9f, -.05f, g - .4f}, {xd + .9f, .5f, g + .04f}, M_GRANITE, G, NOB | 16);
    { MeshBuilder& m = b; S.in(); m.lathe({{0, -.16f}, {.18f, -.13f}, {.30f, -.05f}, {.34f, .02f}}, 18, {xd, -.36f, 44.42f}, M_LAMPGLOW); m.tint = BLK; m.lathe({{.37f, -.01f}, {.36f, .04f}, {.24f, .12f}, {.06f, .17f}, {0, .18f}}, 18, {xd, -.36f, 44.44f}, M_PAINT); m.cyl({xd, 0, 44.66f}, {xd, -.36f, 44.60f}, .022f, .022f, 6, M_IRON); light(w, fp(S.f, xd, -.45f, 44.2f), WARM, 900, 8); }
    E.wall(0, yn - ys, 39.4f, 47.35f, {}, 0, M_GRANITE, G, 0, CH, CZ);
    auto cop = [&](std::vector<vec2> p, bool cl, float zt, float th) { b.frame({0, 0, 0}); b.tint = G; b.sweep(p, cl, {{-th, -.02f}, {.06f, -.02f}, {.10f, .04f}, {.10f, .22f}, {.06f, .26f}, {-th - .06f, .26f}, {-th - .06f, 0}, {-th, -.02f}}, zt - .26f, M_GRANITE); b.sweep(p, cl, {{0, 0}, {.07f, .03f}, {.07f, .16f}, {0, .22f}}, 45.98f, M_GRANITE); };
    cop({{X1, ys}, {xe, ys}, {xe, yn}}, false, 47.85f, .45f); b.frame({0, 0, 0}); b.tint = G; b.quad({xe - .45f, yn, 41}, {xe - .45f, ys + .45f, 41}, {xe - .45f, ys + .45f, 47.7f}, {xe - .45f, yn, 47.7f}, M_GRANITE); b.quad({xe - .45f, ys + .45f, 41}, {X1, ys + .45f, 41}, {X1, ys + .45f, 47.7f}, {xe - .45f, ys + .45f, 47.7f}, M_GRANITE);
    for (float yc : {-88.05f, -83.0f}) {                                  // piers with garlanded urns
        const float xc = -50.2f, h = .90f; auto bx = [&](float r, float z0, float z1) { size_t v0 = b.v.size(); b.box({xc - r, yc - r, z0}, {xc + r, yc + r, z1}, M_GRANITE, 16); tag(b, v0, CH, CZ); }; b.frame({0, 0, 0}); b.tint = G; bx(h + .07f, 40.5f, 43.1f); bx(h, 43.1f, 48.35f); bx(h + .08f, 45.95f, 46.12f); bx(h + .06f, 48.35f, 48.48f); bx(h + .16f, 48.48f, 48.70f); bx(h + .06f, 48.70f, 48.78f); bx(h * .62f, 48.78f, 48.98f); w.put("urn_garland", {xc, yc, 48.98f}, 0, 0, 0, {118, 108, 102}, .86f); }
    // sunken areas, landing and the plant housing on it
    b.tint = STX; auto fl = [&](float x0, float y0, float x1, float y1, float z, Mat m) { b.quad({x0, y0, z}, {x1, y0, z}, {x1, y1, z}, {x0, y1, z}, m); }; fl(X1, ys, xe, yn, 42.0f, M_CONCRETE); b.tint = G; b.box({X1, -81.6f, 45.9f}, {xe - .4f, -76.2f, 46.3f}, M_GRANITE); b.quad({xe, yn, 41}, {X1, yn, 41}, {X1, yn, 46.6f}, {xe, yn, 46.6f}, M_GRANITE); b.quad({X1, yn - .3f, 41}, {xe, yn - .3f, 41}, {xe, yn - .3f, 47.2f}, {X1, yn - .3f, 47.2f}, M_GRANITE); b.box({X1, yn - .3f, 46.4f}, {xe - .4f, yn, 47.3f}, M_GRANITE, 16); b.tint = {92, 58, 60}; b.box({-54.1f, -79.4f, 46.3f}, {-51.55f, -76.4f, 49.75f}, M_PAINT, 16); b.tint = {78, 52, 54}; b.box({-54.2f, -79.5f, 49.75f}, {-51.45f, -76.3f, 49.95f}, M_PAINT); b.tint = {};
    // stair from the plaza up to the terrace: verdigris rails on both sides
    for (float y : {-73.0f, -68.75f}) { b.frame({0, 0, 0}); b.tint = G; const float t = .17f; std::vector<vec3> f{{-50.4f, y - t, 42.8f}, {-41.3f, y - t, 42.8f}, {-41.3f, y - t, 43.62f}, {-50.4f, y - t, 46.86f}}, k; for (auto it = f.rbegin(); it != f.rend(); ++it) k.push_back({it->x, y + t, it->z}); size_t v0 = b.v.size(); b.poly(f, M_GRANITE); b.poly(k, M_GRANITE); b.quad(f[1], {-41.3f, y + t, 42.8f}, {-41.3f, y + t, 43.62f}, f[2], M_GRANITE); tag(b, v0, CH, CZ); b.quad(f[3], f[2], {-41.3f, y + t, 43.62f}, {-50.4f, y + t, 46.86f}, M_GRANITE); }
    for (float y : {-72.75f, -69.15f}) { std::vector<vec3> p{{-50.9f, y, 46.6f}, {-50.1f, y, 46.6f}, {-41.6f, y, 43.42f}, {-41.2f, y, 43.42f}}; b.railing(p, .95f, M_VERDIGRIS, 1.7f, 1); }
}
}   // namespace
static void build(World& w) {
    Building* bl = hero(w, 1084457); if (!bl) return; bl->hero = true; parts(w); pane(w); MeshBuilder& b = w.st; Path all = rectPath(X0, Y0, X1, Y1); const float XM = L / 2;
    Fc S{{{X0, Y0, 0}, 0, L}, w, b}, E{{{X1, Y0, 0}, PI / 2, D}, w, b}, N{{{X1, Y1, 0}, PI, L}, w, b}, W{{{X0, Y1, 0}, -PI / 2, D}, w, b};
    // long sides
    for (Fc* F : {&S, &N}) {
        bool so = F == &S; std::vector<float> l, r; for (int k = 0; k < 4; k++) { l.push_back(XM + BAY[k]); r.push_back(XM + BAY[k + 9]); }
        wing(*F, 1.6f, XM - CEN, l, 0, [](int k) { return (k == 2 ? 1 : 0) | (k % 2 == 0 ? 4 : 0); }); wing(*F, XM + CEN, L - 1.6f, r, 0, [](int k) { return (k == 1 ? 1 : 0) | (k % 2 ? 4 : 0); }); centre(*F, XM, 1, so);
        if (so) {
            std::vector<Opening> lo, hi, clo, chi; for (int k = 0; k < 13; k++) { bool c = k > 3 && k < 9; if (k == 2 || k == 10) continue; (c ? clo : lo).push_back(op(XM + BAY[k], 40.0f, 41.63f, 1.36f)); (c ? chi : hi).push_back(op(XM + BAY[k], 43.34f, 45.18f, 1.36f)); }
            auto part = [&](std::vector<Opening>& v, float a, float c) { std::vector<Opening> q; for (auto& o : v) if (o.x > a && o.x < c) q.push_back(o); return q; };
            float zq = 43.05f; for (int e = 0; e < 3; e++) { float a = e == 0 ? 0 : e == 1 ? XM - CEN : XM + CEN, c = e == 0 ? XM - CEN : e == 1 ? XM + CEN : L, y = e == 1 ? -CFWD + .12f : 0; auto run = [&](float a, float c) { F->wall(a, c, 39.4f, zq, part(e == 1 ? clo : lo, a, c), .30f, M_GRANITE, GRB, y, CH, CZ); F->wall(a, c, zq, ZBELT + .05f, part(e == 1 ? chi : hi, a, c), .30f, M_GRANITE, GRB, y, CH, CZ); };
                if (e == 1) run(a, c); else { float d0 = XM + BAY[e ? 10 : 2] - .83f, d1 = d0 + 1.66f; run(a, d0); run(d1, c); F->wall(d0, d1, 43.5f, ZBELT + .05f, {}, 0, M_GRANITE, GRB, 0, CH, CZ); F->in(GRB); size_t v0 = b.v.size(); b.quad({d0, 0, 39.4f}, {d0, .6f, 39.4f}, {d0, .6f, 43.5f}, {d0, 0, 43.5f}, M_GRANITE); b.quad({d1, .6f, 39.4f}, {d1, 0, 39.4f}, {d1, 0, 43.5f}, {d1, .6f, 43.5f}, M_GRANITE); tag(b, v0, CH, CZ); }
                 if (e == 1) for (float x : {a, c}) { F->in(GRB); size_t v0 = b.v.size(); if (x == a) b.quad({x, 0, 39.4f}, {x, y, 39.4f}, {x, y, 46.3f}, {x, 0, 46.3f}, M_GRANITE); else b.quad({x, y, 39.4f}, {x, 0, 39.4f}, {x, 0, 46.3f}, {x, y, 46.3f}, M_GRANITE); tag(b, v0, CH, CZ); } }
            for (int k = 0; k < 13; k++) { float y = k > 3 && k < 9 ? -CFWD + .12f : 0; if (k != 2 && k != 10) { F->put("dg_base", XM + BAY[k], y, 44.26f, 1.36f, 1.84f, {}, bare(k, -1)); F->put("dg_area", XM + BAY[k], y, 40.855f, 1.36f, 1.55f, {}, bare(k + 20, -1)); } }
        }
    }
    // ends
    for (Fc* F : {&E, &W}) wing(*F, 1.8f, D - 1.8f, {D / 2 - 4.65f, D / 2, D / 2 + 4.65f}, 1, [](int k) { return (k == 1 ? 2 : 0) | (k == 1 ? 0 : 4); });
    for (int e = 0; e < 4; e++) corner(w, {e & 1 ? X1 : X0, e & 2 ? Y1 : Y0}, e & 1 ? -1.f : 1.f, e & 2 ? -1.f : 1.f, 1.68f, 1.85f);
    N.wall(0, L, 44.6f, ZBELT + .05f, {}, 0, M_GRANITE, GRB, 0, CH, CZ);
    { std::vector<Opening> q; for (float x : {D / 2 - 4.65f, D / 2, D / 2 + 4.65f}) q.push_back(op(x, 43.34f, 45.18f, 1.36f)); E.wall(0, D, 39.4f, ZBELT + .05f, q, .3f, M_GRANITE, GRB, 0, CH, CZ); int k = 40; for (auto& o : q) E.put("dg_base", o.x, 0, 44.26f, 1.36f, 1.84f, {}, bare(k++, -1)); }
    N.wall(L - 1.5f, L, 39.4f, 44.62f, {}, 0, M_GRANITE, GRB, 0, CH, CZ);          // the return behind the screen wall
    southFront(S, XM); northDoor(N, XM); theatre(W); linkWall(w); terrace(w);
    // belt, following the forward centre on the long sides
    { float a = X0 + XM - CEN, c = X0 + XM + CEN, y = Y0 - CFWD + .12f, yn = Y1 + CFWD - .12f; Path p; p.p = {{X0, Y0}, {a, Y0}, {a, y}, {c, y}, {c, Y0}, {X1, Y0}, {X1, Y1}, {c, Y1}, {c, yn}, {a, yn}, {a, Y1}, {X0, Y1}}; beltRun(w, p); }
    upperTrim(w, all);
    // roof
    hipRoof(w, all, ZEAVE - .02f, 1.0f, D / 2 - .02f, 3.50f, M_COPPER, M_COPPER, CU, CU);
    for (float x : {-106.f, -97.f, -88.f, -78.5f, -69.f}) { w.put("dg_dormer", {x, -85.3f, 70.34f}, 0); w.put("dg_dormer", {x, -75.05f, 70.34f}, PI); } w.put("dg_dormer", {-114.2f, -80.18f, 70.34f}, -PI / 2); w.put("dg_dormer", {-58.6f, -80.18f, 70.34f}, PI / 2);
    chimney(w, -91.5f, -75.5f, 69.6f, 72.9f, .9f, .55f); chimney(w, -82.0f, -75.5f, 69.6f, 72.9f, .9f, .55f); boxW(w, {-86.2f, -78.6f, 70.6f}, {-84.4f, -77.2f, 72.3f}, M_COPPERDARK, {}, 16);
    b.frame({0, 0, 0}); b.tint = {};
}
static Own reg({1084457}, build);
