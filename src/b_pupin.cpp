// Pupin Physics Laboratories (McKim, Mead & White 1925-27), on 120th Street at the north end of the campus.
// It carries the city's shared "no number" BIN, so it is found by name. Plan, levels and roof come from the 2017 lidar, the bays and all
// that is on the south front from the reference walk, seconds 484 to 524, laid flat with solved cameras.
//   plaza 46.9 | plinth 47.6 | plaza floor to the belt 51.1 | five storeys of 3.5 m, sills 51.1 to 65.1 | great belt 67.7-68.9 |
//   arched laboratories, two storeys to 74.1 | band 75.2-75.7 | attic windows to 77.75 | cornice 78.15-79.72 | hips 79.45 to 83.97
// 120th Street lies 10.8 m below the plaza: three more storeys show there, the lowest in stone.
#include "campus.h"
namespace {
const Mat B = M_BRICK_HALL, L = M_LIMESTONE, C = M_COPPER;
const float XC = -62.8f, XA = -90.65f, XB = -76.8f, YS = 179.85f, YM = 182.85f, YN = 199.15f, YNC = 198.75f, XNR = -76.5f;       // west half; the east is its mirror image about XC
const float ZP = 47.6f, ZB = 51.1f, ZM = 67.7f, ZA = 68.9f, ZT = 75.2f, ZF = 78.15f, ZE = 79.45f;
const float ROW[5] = {51.1f, 54.62f, 58.12f, 61.62f, 65.1f}, WH = 2.27f, HW = .76f;
const Tint BK{202, 178, 178}, ST{216, 210, 201}, STD{190, 182, 170}, WHT{226, 224, 216}, CU{178, 188, 178}, PAN{172, 174, 174}, CREAM{214, 208, 190}, UPL{136, 151, 167}, LOL{100, 125, 152}, SKY{96, 124, 156}, PALE{152, 167, 179}, WS{255, 255, 255}, DKC{255, 226, 236};
float mir(float x) { return 2 * XC - x; }

// ---- parts ---------------------------------------------------------------------------
// A vertex is anchor * half size + offset, so that one sash fits every opening without stretching its bars.
struct P { float a, o; };
struct Kit : MeshBuilder {
    uint8_t ti = 255, room = 0;
    uint32_t kv(float x, float y, float z, float ax, float az, vec3 n, Mat m) { Vtx t; t.p = {x, y, z}; t.n = packN(n); t.u = ax; t.v = az; t.c[0] = tint.r; t.c[1] = tint.g; t.c[2] = tint.b; t.mat = m; t.ex[0] = 128; t.ex[1] = ti; t.ex[2] = 255; t.ex[3] = room; v.push_back(t); return uint32_t(v.size() - 1); }
    void face(P x0, P x1, P z0, P z1, float y, Mat m) { vec3 n{0, -1, 0}; uint32_t a = kv(x0.o, y, z0.o, x0.a, z0.a, n, m), b = kv(x1.o, y, z0.o, x1.a, z0.a, n, m), c = kv(x1.o, y, z1.o, x1.a, z1.a, n, m), d = kv(x0.o, y, z1.o, x0.a, z1.a, n, m); i.insert(i.end(), {a, b, c, a, c, d}); }
    void side(P x, P z0, P z1, float y0, float y1, Mat m, bool right) { vec3 n{right ? 1.f : -1.f, 0, 0}; uint32_t a = kv(x.o, y0, z0.o, x.a, z0.a, n, m), b = kv(x.o, y1, z0.o, x.a, z0.a, n, m), c = kv(x.o, y1, z1.o, x.a, z1.a, n, m), d = kv(x.o, y0, z1.o, x.a, z1.a, n, m); if (right) i.insert(i.end(), {a, b, c, a, c, d}); else i.insert(i.end(), {a, c, b, a, d, c}); }
    void flat(P x0, P x1, P z, float y0, float y1, Mat m, bool up) { vec3 n{0, 0, up ? 1.f : -1.f}; uint32_t a = kv(x0.o, y0, z.o, x0.a, z.a, n, m), b = kv(x1.o, y0, z.o, x1.a, z.a, n, m), c = kv(x1.o, y1, z.o, x1.a, z.a, n, m), d = kv(x0.o, y1, z.o, x0.a, z.a, n, m); if (up) i.insert(i.end(), {a, b, c, a, c, d}); else i.insert(i.end(), {a, c, b, a, d, c}); }
    void bx(P x0, P x1, P z0, P z1, float y0, float y1, Mat m) { face(x0, x1, z0, z1, y0, m); side(x0, z0, z1, y0, y1, m, false); side(x1, z0, z1, y0, y1, m, true); flat(x0, x1, z1, y0, y1, m, true); flat(x0, x1, z0, y0, y1, m, false); }
};
void add(World& w, const char* n, Kit* k, int nlod, float d0, float d1, float d2, float rad = 1) { Proto p; p.name = n; p.nlod = nlod; p.dist[0] = d0; p.dist[1] = d1; p.dist[2] = d2; p.dist[nlod - 1] = 1e9f; p.radius = rad; for (int l = 0; l < nlod; l++) { p.lod[l].v = k[l].v; p.lod[l].i = k[l].i; } w.addProto(std::move(p)); }
// double-hung sash in a broad white frame; `shade` 1: blind behind the upper light, 2: behind both. The film shows those panes as bright as the sky, so the blind hangs in the pane and takes the daylight (car paint: a flat colour under a clear reflecting coat)
void sash(World& w, const char* n, int shade, Tint up = UPL, Tint lo = LOL) {
    Kit k[3]; const P A{-1, 0}, D{1, 0}, E{0, 0}; const float f = .10f, s = .055f;
    for (int l = 0; l < 3; l++) {
        Kit& b = k[l]; const Mat F = M_SASH;
        auto pane = [&](P x0, P x1, P z0, P z1, float y, bool drawn, Tint t) { b.ti = 0; b.tint = drawn ? t : Tint{}; b.face(x0, x1, z0, z1, y, drawn ? M_CARPAINT : M_GLASS); b.tint = {}; b.ti = 255; };
        if (l == 2) { b.face(A, D, A, D, .0f, F); pane({-1, f + s}, {1, -f - s}, {0, .035f}, {1, -f - s}, -.004f, shade > 0, up); pane({-1, f + s}, {1, -f - s}, {-1, f + s}, {0, -.035f}, -.004f, shade > 1, lo); continue; }
        b.bx(A, {-1, f}, A, D, -.03f, .10f, F); b.bx({1, -f}, D, A, D, -.03f, .10f, F); b.bx({-1, f}, {1, -f}, {1, -f}, D, -.03f, .10f, F); b.bx({-1, f}, {1, -f}, A, {-1, f}, -.03f, .10f, F);
        for (int u = 0; u < 2; u++) { P z0 = u ? P{0, -.03f} : P{-1, f}, z1 = u ? P{1, -f} : P{0, .035f}; float y0 = u ? .02f : .06f, y1 = y0 + .035f; if (l == 0) { b.bx({-1, f}, {-1, f + s}, z0, z1, y0, y1, F); b.bx({1, -f - s}, {1, -f}, z0, z1, y0, y1, F); b.bx({-1, f + s}, {1, -f - s}, z0, {z0.a, z0.o + .06f}, y0, y1, F); b.bx({-1, f + s}, {1, -f - s}, {z1.a, z1.o - .06f}, z1, y0, y1, F); }
            else { b.face({-1, f}, {-1, f + s}, z0, z1, y0, F); b.face({1, -f - s}, {1, -f}, z0, z1, y0, F); b.face({-1, f + s}, {1, -f - s}, z0, {z0.a, z0.o + .06f}, y0, F); b.face({-1, f + s}, {1, -f - s}, {z1.a, z1.o - .06f}, z1, y0, F); } }
        pane({-1, f}, {1, -f}, E, {1, -f}, .04f, shade > 0, up); pane({-1, f}, {1, -f}, {-1, f}, E, .08f, shade > 1, lo);
    }
    add(w, n, k, 3, 30, 95, 1e9f);
}
// parts built at true size round their own middle; hw and hh only tell the room shader how large the window is
void trueSize(Kit& b) { for (auto& v : b.v) { v.u = v.v = 0; v.ex[0] = 128; } }
// upper half of the great arched windows: panel at the floor between, single light, fan. Origin at the spring line. kind & 1: the fan is boarded, & 2: blind in the light below it
const float AR = .85f, ZS = 73.25f;                                     // radius and spring line of the arches
void fan(World& w, const char* n, int kind) {
    Kit k[3]; for (int l = 0; l < 3; l++) {
        Kit& b = k[l]; const Mat F = M_SASH; const float r = AR, z0 = -2.2f, z1 = -1.15f; int S = l == 0 ? 16 : l == 1 ? 10 : 6; auto bx = [&](float x0, float x1, float a, float c, float y0, float y1, Mat m) { if (l == 2) b.quad({x0, y0, a}, {x1, y0, a}, {x1, y0, c}, {x0, y0, c}, m); else b.box({x0, y0, a}, {x1, y1, c}, m, 8); };
        b.tint = PAN; bx(-r, r, z0, z1, .06f, .12f, F); b.tint = {}; if (l < 2) { b.tint = {186, 188, 188}; bx(-r + .16f, r - .16f, z0 + .22f, z1 - .16f, .035f, .07f, F); }
        b.tint = WHT; bx(-r, r, z0, z0 + .09f, -.01f, .12f, F); bx(-r, r, z1 - .06f, z1 + .10f, -.02f, .12f, F); bx(-r, -r + .10f, z1, 0, -.03f, .12f, F); bx(r - .10f, r, z1, 0, -.03f, .12f, F); bx(-r, r, -.07f, .07f, -.03f, .12f, F);
        auto Q = [&](float t, float q, float y) { return vec3{std::cos(t) * q, y, std::sin(t) * q}; };
        for (int s = 0; s < S; s++) { float a = PI * s / S, c = PI * (s + 1) / S; b.quad(Q(c, r - .11f, -.03f), Q(a, r - .11f, -.03f), Q(a, r, -.03f), Q(c, r, -.03f), F); if (l < 2) b.quad(Q(a, r - .11f, -.03f), Q(c, r - .11f, -.03f), Q(c, r - .11f, .10f), Q(a, r - .11f, .10f), F); }
        std::vector<vec3> lun; for (int s = 0; s <= S; s++) lun.push_back(Q(PI * s / S, r - .04f, .05f)); b.tint = kind & 1 ? CREAM : Tint{}; b.poly(lun, kind & 1 ? M_SASH : M_GLASS); b.tint = kind & 2 ? SKY : Tint{}; float y = l == 2 ? .02f : .06f; b.quad({-r + .09f, y, z1 + .09f}, {r - .09f, y, z1 + .09f}, {r - .09f, y, -.06f}, {-r + .09f, y, -.06f}, kind & 2 ? M_CARPAINT : M_GLASS); b.tint = {};
        if (!(kind & 1) && l < 2) { b.tint = WHT; for (float t : {PI / 3, 2 * PI / 3}) { vec3 d{std::cos(t), 0, std::sin(t)}, e{d.z * .025f, 0, -d.x * .025f}, a = d * .02f, c = d * (r - .08f); a.y = c.y = .02f; b.quad(a + e, c + e, c - e, a - e, F); } b.tint = {}; }
        trueSize(b); for (auto& v : b.v) v.ex[1] = 0, v.ex[2] = 255, v.ex[3] = 0; }
    add(w, n, k, 3, 32, 100, 1e9f, 2.4f);
}
void parts(World& w) {
    sash(w, "pu_sash", 0); sash(w, "pu_sash1", 1); sash(w, "pu_sash2", 2); sash(w, "pu_sash3", 2, UPL, PALE); fan(w, "pu_fan0", 0); fan(w, "pu_fan1", 1); fan(w, "pu_fan2", 2); fan(w, "pu_fan3", 3);
    { Kit k[2]; for (int l = 0; l < 2; l++) { Kit& b = k[l];          // window cooler: pale case, dark louvred back; origin at the middle of its foot, y = 0 on the glass
          b.tint = {104, 106, 108}; b.box({-.33f, -.34f, 0}, {.33f, .08f, .42f}, M_SASH, 8 | 4); b.quad({-.33f, -.34f, 0}, {.33f, -.34f, 0}, {.33f, -.34f, .42f}, {-.33f, -.34f, .42f}, M_SASH); b.tint = {34, 35, 37}; b.quad({-.28f, -.345f, .05f}, {.28f, -.345f, .05f}, {.28f, -.345f, .37f}, {-.28f, -.345f, .37f}, M_PAINT); b.tint = {40, 41, 42}; b.quad({-.33f, .0f, -.003f}, {.33f, 0, -.003f}, {.33f, -.34f, -.003f}, {-.33f, -.34f, -.003f}, M_PAINT);
          if (!l) { b.tint = {74, 76, 78}; for (int q = 0; q < 7; q++) b.quad({-.28f, -.349f, .066f + q * .044f}, {.28f, -.349f, .066f + q * .044f}, {.28f, -.347f, .078f + q * .044f}, {-.28f, -.347f, .078f + q * .044f}, M_PAINT); }
          trueSize(b); for (auto& v : b.v) v.ex[1] = 0, v.ex[2] = 255, v.ex[3] = 0; } add(w, "pu_cooler", k, 2, 40, 1e9f, 1e9f, .6f); }
}

// ---- walls ---------------------------------------------------------------------------
// what stands in the windows of the south front, bay by bay: '#' cooler, '%' cooler over a drawn shade, '-' shades down, 'b' half down, 'd' dark, 'o' lower light open, '.' as it comes
struct Look { const char *plaza, *row[5], *low, *fan, *attic; };
const Look WEST{"dd--", {"--bb", "#%%#", ".b##", "bb.#", "-b-b"}, "b#.#", ".#.#", "bb%#"}, MAIN{"dd..ddddd", {"%-%dd...#", "%-##d.dd-", "%#%%%%#--", "%%%%%%%--", "-------b-"}, ".%%%%%-%-", "bcc######", "#%%%%%%%%"}, EAST{"---%", {"dd##", "%%%-", "--b-", "----", "-b--"}, "o--%", "####", "%%%-"};
struct Side {
    World& w; MeshBuilder& b; Face f; std::vector<float> c, pier; const Look* look; Rng g; float zg; bool cl = true, cr = true;        // `cl`, `cr`: the wall ends at an outer corner; window centres; piers as pairs left, right; foot of the wall
    vec3 at(float x, float y, float z) const { return fp(f, x, y, z); }
    void in(Tint t = {}) { b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = t; }
    void box(float x0, float x1, float y0, float y1, float z0, float z1, Mat m, Tint t, int skip = 8) { in(t); b.box({x0, y0, z0}, {x1, y1, z1}, m, skip); }
    // wall band; `ledge` is the height of the moulding whose drips streak it, ch the course height of stone
    void wall(float x0, float x1, float z0, float z1, const std::vector<Opening>& op, float rev, Mat m, Tint t, float y, float ledge, float ch = 0) { in(t); size_t v0 = b.v.size(); b.wall(x0, x1, z0, z1, op, rev, m, y); streak(v0, ledge, ch); }
    void streak(size_t v0, float ledge, float ch) { for (size_t k = v0; k < b.v.size(); k++) { auto& v = b.v[k]; v.ex[0] = uint8_t(clampf((ledge - v.p.z) * (127 / 8.f), 0, 127)); if (ch > 0) { v.ex[3] = uint8_t(ch * 100); v.ex[1] = uint8_t(255 * (ZP / ch - std::floor(ZP / ch))); } } }
    void window(float x, float z0, float z1, float hw, char k, bool lintel, bool sill) {
        if (k == '.') { float q = g.f(); k = q < .10f ? '#' : q < .42f ? 'd' : q < .70f ? 'b' : '-'; } const bool cool = k == '#' || k == '%'; const char* n = k == '-' || k == '%' ? (z0 > ZM && z0 < ZT ? "pu_sash3" : "pu_sash2") : k == 'b' || k == '#' ? "pu_sash1" : "pu_sash"; const float zm = (z0 + z1) / 2;
        w.put(n, at(x, .13f, zm), f.yaw, hw, (z1 - z0) / 2, WHT, 1, g.f()); if (cool) { box(x - hw + .10f, x + hw - .10f, .125f, .15f, z1 - .56f, z1 - .10f, M_SASH, CREAM, 8 | 1 | 2); w.put("pu_cooler", at(x, .13f, z1 - .54f), f.yaw); }
        if (lintel) box(x - hw - .16f, x + hw + .16f, -.035f, .06f, z1, z1 + .21f, L, WS); if (sill) { box(x - hw - .08f, x + hw + .08f, -.075f, .16f, z0 - .17f, z0, L, WS); }
    }
    void row(float x0, float x1, float z0, float z1, float sill, float h, float hw, const char* k, bool lintel, bool stoneSill, float ledge, Mat m = M_BRICK_HALL, Tint t = BK, float y = 0, float ch = 0) { std::vector<Opening> q; for (float x : c) if (x > x0 && x < x1) q.push_back({x, sill, sill + h, hw}); wall(x0, x1, z0, z1, q, .18f, m, t, y, ledge, ch); for (size_t i = 0; i < c.size(); i++) if (c[i] > x0 && c[i] < x1) window(c[i], sill, sill + h, hw, k ? k[i] : '.', lintel, stoneSill); }
    void arches(float x0, float x1) {
        std::vector<Opening> q; for (float x : c) q.push_back({x, ZA, ZS + AR, AR, true}); wall(x0, x1, ZA, ZT, q, .20f, B, BK, 0, ZT);
        for (size_t i = 0; i < c.size(); i++) { const float x = c[i]; const char lo = look ? look->low[i] : '.', up = look ? look->fan[i] : g.f() < .4f ? '#' : '.'; window(x, ZA, 71.05f, AR, lo == 'o' ? 'd' : lo, false, false); const bool pale = look == &EAST || (look == &MAIN ? i > 2 && i != 5 : g.f() < .5f); w.put(std::string("pu_fan") + char('0' + (up == '#' || up == 'c' ? 1 : 0) + (pale ? 2 : 0)), at(x, .13f, ZS), f.yaw, AR, 1.5f, {}, 1, g.f()); if (up == '#') w.put("pu_cooler", at(x, .15f, ZS + .16f), f.yaw);
            // a course of headers round the arch, stone imposts and key
            in({182, 150, 150}); const int S = 14; for (int s = 0; s < S; s++) { float a = PI * s / S, d = PI * (s + 1) / S; auto Q = [&](float t, float r) { return vec3{x + r * std::cos(t), -.012f, ZS + r * std::sin(t)}; }; b.quad(Q(d, AR), Q(a, AR), Q(a, AR + .22f), Q(d, AR + .22f), B); }
            for (float u : {-1.f, 1.f}) { box(x + u * (AR + .11f) - .16f, x + u * (AR + .11f) + .16f, -.07f, .05f, ZS - .10f, ZS + .10f, L, WS); box(x + u * (AR + .11f) - .18f, x + u * (AR + .11f) + .18f, -.09f, .05f, ZS + .06f, ZS + .12f, L, WS); }
            in(WS); const float zk = ZS + AR - .02f; b.poly({{x - .10f, -.10f, zk}, {x + .10f, -.10f, zk}, {x + .15f, -.10f, zk + .62f}, {x - .15f, -.10f, zk + .62f}}, L); for (float u : {-1.f, 1.f}) { vec3 p{x + u * .10f, -.10f, zk}, r{x + u * .15f, -.10f, zk + .62f}, y{0, .12f, 0}; if (u > 0) b.quad(p, p + y, r + y, r, L); else b.quad(p + y, p, r, r + y, L); } b.box({x - .19f, -.14f, zk + .62f}, {x + .19f, .03f, zk + .74f}, L, 8); }
    }
    void piers() {
        for (size_t k = 0; k + 1 < pier.size(); k += 2) { const float y = -.10f, a = pier[k] < .02f && cl ? y : pier[k], e = pier[k + 1] > f.len - .02f && cr ? f.len - y : pier[k + 1]; for (int s = 0; s < 2; s++) { const float z0 = s ? 68.5f : zg, z1 = s ? ZF + .05f : ZM + .05f; wall(a, e, z0, z1, {}, 0, L, ST, y, z1, .48f); in(ST); size_t v0 = b.v.size(); b.quad({a, .02f, z0}, {a, y, z0}, {a, y, z1}, {a, .02f, z1}, L); b.quad({e, y, z0}, {e, .02f, z0}, {e, .02f, z1}, {e, y, z1}, L); streak(v0, z1, .48f); } }
    }
    void build() {                                                       // everything between the mouldings, which run round the whole house
        const float a = pier.empty() || pier[0] > .02f ? 0 : pier[1], e = pier.empty() || pier.back() < f.len - .02f ? f.len : pier[pier.size() - 2];
        if (zg > 45) { in(STD); size_t v0 = b.v.size(); b.box({cl ? -.12f : 0, -.12f, zg}, {f.len + (cr ? .12f : 0), .02f, ZP}, L, 8 | 16 | 32); streak(v0, ZP, .35f); }
        row(a, e, ZP, ZB, ZP + .02f, 2.25f, .74f, look ? look->plaza : nullptr, true, false, 50.8f);
        for (int k = 0; k < 5; k++) { const float z0 = k ? ROW[k] - .2f : ZB, z1 = k < 4 ? ROW[k + 1] - .2f : ZA; row(a, e, z0, z1, ROW[k] + (k ? 0 : .02f), WH, HW, look ? look->row[k] : nullptr, k < 4, k > 0, ZM); }
        arches(a, e); row(a, e, ZT, ZE, 75.72f, 2.03f, .75f, look ? look->attic : nullptr, false, false, ZF); piers();
    }
};
// 120th Street and the flanks go on downward: brick to 40.6, stone below
void lower(Side& s, float zStreet, bool stone) {
    const float a = s.pier.empty() || s.pier[0] > .02f ? 0 : s.pier[1], e = s.pier.empty() || s.pier.back() < s.f.len - .02f ? s.f.len : s.pier[s.pier.size() - 2];
    s.row(a, e, 43.8f, ZP, 44.03f, 2.27f, HW, nullptr, true, true, 47.4f); s.row(a, e, 40.6f, 43.8f, 40.68f, 2.27f, HW, nullptr, true, false, 47.4f);
    const float u0 = -.2f, u1 = s.f.len + .2f; if (stone) s.row(u0, u1, zStreet, 40.6f, 37.5f, 1.95f, .78f, nullptr, false, false, 40.4f, L, ST, -.20f, .60f); else s.wall(u0, u1, zStreet, 40.6f, {}, 0, L, ST, -.20f, 40.4f, .60f);
}

// ---- roof ----------------------------------------------------------------------------
// one slope of the hipped roof: eave a-b, upper edge d-c, standing seams running up it
void slope(MeshBuilder& b, vec3 p0, vec3 p1, vec3 p2, vec3 p3, bool seams = true) {
    b.quad(p0, p1, p2, p3, C); if (!seams) return; vec3 u = normalize(p1 - p0); vec3 n = normalize(cross(p1 - p0, p2 - p0)), up = cross(n, u); const float len = dot(p1 - p0, u), H = dot(p2 - p0, up), kl = dot(p3 - p0, u) / H, kr = dot(p2 - p1, u) / H; const float s0 = std::min(0.f, kl * H), s1 = std::max(len, len + kr * H);
    for (float s = s0 + .28f; s < s1 - .1f; s += .56f) { float h0 = 0, h1 = H; if (s < 0) h0 = std::max(h0, s / kl); else if (kl > 0) h1 = std::min(h1, s / kl); if (s > len) h0 = std::max(h0, (s - len) / kr); else if (kr < 0) h1 = std::min(h1, (s - len) / kr); if (h1 - h0 < .3f) continue;
        vec3 a = p0 + u * s + up * h0, c = p0 + u * s + up * h1, e = u * .016f, t = n * .045f; b.quad(a + e, c + e, c + t, a + t, C); b.quad(c - e, a - e, a + t, c + t, C); }
}
void dormer(World& w, MeshBuilder& b, Face f, float x, float y, Rng& g) {            // copper box with a pair of small sashes under a low hipped lid
    const float z0 = ZE - .1f, z1 = 81.38f; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = DKC; b.box({x - 1.3f, y, z0}, {x + 1.3f, y + 3.4f, z1}, M_COPPERDARK, 8 | 16 | 32); for (float u : {-.55f, .55f}) w.put("pu_sash", fp(f, x + u, y - .02f, 80.62f), f.yaw, .46f, .60f, {176, 178, 172}, 1, g.f());
    const float e = 1.52f, yf = y - .24f, yb = y + 4.4f; b.box({x - e, yf, z1}, {x + e, yb, z1 + .13f}, M_COPPERDARK, 32); b.tint = CU; const float zt = z1 + .13f, zr = 82.12f; vec3 r0{x, yf + 1.3f, zr}, r1{x, yb, zr}; b.tri({x - e, yf, zt}, {x + e, yf, zt}, r0, C); b.quad({x + e, yf, zt}, {x + e, yb, zt}, r1, r0, C); b.quad({x - e, yb, zt}, {x - e, yf, zt}, r0, r1, C);
}
void stack(World& w, float x, float y, float z, float hx, float hy) { MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = {186, 158, 156}; b.box({x - hx, y - hy, 79.8f}, {x + hx, y + hy, z - .30f}, B, 16); b.tint = STD; b.box({x - hx - .08f, y - hy - .08f, z - .55f}, {x + hx + .08f, y + hy + .08f, z - .42f}, L, 0); b.box({x - hx - .12f, y - hy - .12f, z - .30f}, {x + hx + .12f, y + hy + .12f, z - .12f}, L, 0); b.tint = {70, 68, 66}; b.box({x - hx + .2f, y - hy + .2f, z - .12f}, {x + hx - .2f, y + hy - .2f, z}, M_CONCRETE, 16); }
void roofs(World& w, Rng& g) {
    MeshBuilder& b = w.st; const float o = .60f, zE = ZE + .02f, zR = 83.97f, D = (zR - zE) / .64f, xW = XA - o, xR = XB + o, yS = YS - o, yM = YM - o, yN = YN + o, yC = YNC + o, xN = XNR + o, xA = -71.0f;
    for (int s = 0; s < 2; s++) {
        b.frame({0, 0, 0}); b.tint = CU; auto V = [&](float x, float y, float z) { return vec3{s ? mir(x) : x, y, z}; };
        auto sl = [&](vec2 p, vec2 q, vec2 r, vec2 t) { vec3 a = V(p.x, p.y, zE), c = V(q.x, q.y, zE), d = V(r.x, r.y, zR), e = V(t.x, t.y, zR); if (s) slope(b, c, a, e, d); else slope(b, a, c, d, e); };
        sl({xW, yS}, {xR, yS}, {xR - D, yS + D}, {xW + D, yS + D}); sl({xR, yS}, {xR, yM}, {xR - D, yM + D}, {xR - D, yS + D}); sl({xR, yM}, {xA, yM}, {xA, yM + D}, {xR - D, yM + D}); sl({xW, yN}, {xW, yS}, {xW + D, yS + D}, {xW + D, yN - D});
        sl({xN, yN}, {xW, yN}, {xW + D, yN - D}, {xN - D, yN - D}); sl({xN, yC}, {xN, yN}, {xN - D, yN - D}, {xN - D, yC - D}); sl({xA, yC}, {xN, yC}, {xN - D, yC - D}, {xA, yC - D});
        std::vector<vec3> t{V(xW + D, yS + D, zR), V(xR - D, yS + D, zR), V(xR - D, yM + D, zR), V(xA, yM + D, zR), V(xA, yC - D, zR), V(xN - D, yC - D, zR), V(xN - D, yN - D, zR), V(xW + D, yN - D, zR)}; if (s) std::reverse(t.begin(), t.end()); b.poly(t, C);
    }
    const Face S{{0, YS, 0}, 0, 1}, M{{0, YM, 0}, 0, 1}, N{{0, YN, 0}, PI, 1}, W{{XA, YN, 0}, -PI / 2, 1}, E{{mir(XA), YS, 0}, PI / 2, 1};
    dormer(w, b, S, -83.7f, .35f, g); dormer(w, b, S, -41.9f, .35f, g); dormer(w, b, M, -75.0f, .35f, g); dormer(w, b, M, -50.5f, .35f, g); for (float x : {83.5f, 41.7f}) dormer(w, b, N, x, .35f, g); for (float x : {75.0f, 50.5f}) dormer(w, b, N, x, .75f, g); for (float y : {186.2f, 193.0f}) { dormer(w, b, W, YN - y, .35f, g); dormer(w, b, E, y - YS, .35f, g); }
    for (vec2 p : {vec2{-88.6f, 195.3f}, vec2{-88.5f, 183.7f}, vec2{-78.6f, 195.4f}, vec2{-46.8f, 195.4f}}) stack(w, p.x, p.y, 84.2f, .8f, .8f); stack(w, -78.3f, 190.8f, 84.9f, .85f, .85f); stack(w, -46.5f, 190.9f, 85.4f, 1.2f, .6f);
}
void sweep(MeshBuilder& b, const std::vector<vec2>& p, const std::vector<Prof>& q, Mat m, Tint t, bool closed = true) { b.frame({0, 0, 0}); b.tint = t; b.sweep(p, closed, q, 0, m); b.tint = {}; }
void flat(MeshBuilder& b, float x0, float y0, float x1, float y1, float z, Mat m, Tint t) { b.frame({0, 0, 0}); b.tint = t; b.quad({x0, y0, z}, {x1, y0, z}, {x1, y1, z}, {x0, y1, z}, m); b.tint = {}; }
// attic over the middle, and what stands on it: lift house, cooling towers, the small white dome and the green one of the old observatory
void attic(World& w, Rng& g) {
    MeshBuilder& b = w.st; const float x0 = -71.0f, x1 = -54.6f, y0 = 183.0f, y1 = 198.7f, zr = 82.95f; const std::vector<vec2> P{{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}};
    for (int k = 0; k < 4; k++) { vec2 p = P[size_t(k)], q = P[size_t(k + 1) % 4]; Side s{w, b, {{p.x, p.y, 0}, k * PI / 2, length(q - p)}, {}, {}, nullptr, Rng(70 + k), ZE}; int n = k % 2 ? 4 : 5; for (int i = 0; i < n; i++) s.c.push_back(k == 0 ? XC - p.x + 3.13f * (i - 2) : k == 2 ? p.x - XC + 3.13f * (i - 2) : s.f.len * (i + .5f) / n); s.row(0, s.f.len, ZE - .3f, 83.3f, 80.5f, 1.9f, .54f, k == 0 ? "##b##" : nullptr, false, true, 83.2f); }
    sweep(b, P, {{0, 83.1f}, {.05f, 83.12f}, {.05f, 83.22f}, {.10f, 83.24f}, {.24f, 83.42f}, {.28f, 83.50f}, {.28f, 83.62f}, {.05f, 83.70f}, {.05f, 83.92f}}, L, {206, 210, 198}); sweep(b, P, {{.05f, 83.90f}, {.12f, 83.92f}, {.12f, 84.05f}, {-.30f, 84.05f}, {-.30f, zr}}, C, {150, 134, 134}); flat(b, x0, y0, x1, y1, zr, M_ROOFTAR, {});
    // lift house with its lantern, lean-to behind it
    b.tint = {176, 146, 144}; b.box({x0, 183.5f, zr}, {-67, 189.6f, 85.45f}, B, 16 | 32); b.tint = DKC; b.box({x0 - .15f, 183.35f, 85.45f}, {-66.85f, 189.75f, 85.8f}, M_COPPERDARK, 0); b.tint = {168, 172, 166}; b.box({-68.7f, 186.5f, 85.8f}, {-67.5f, 189.2f, 86.2f}, M_SASH, 16); b.tint = {214, 212, 206}; b.box({-70.45f, 183.44f, 84.25f}, {-67.8f, 183.52f, 85.15f}, M_SASH, 8); b.tint = {168, 172, 174}; for (int k = 0; k < 5; k++) b.quad({-70.35f, 183.43f, 84.33f + k * .16f}, {-67.9f, 183.43f, 84.33f + k * .16f}, {-67.9f, 183.43f, 84.36f + k * .16f}, {-70.35f, 183.43f, 84.36f + k * .16f}, M_SASH); b.tint = {176, 146, 144}; b.box({-69.6f, 191, zr}, {-67.4f, 195, 83.8f}, B, 16 | 32); for (float x : {-69.6f, -67.4f}) { vec3 p{x, 191, 83.8f}, q{x, 195, 83.8f}, r{x, 191, 85.6f}; if (x < -68) b.tri(q, p, r, B); else b.tri(p, q, r, B); } b.quad({-67.4f, 191, 83.8f}, {-69.6f, 191, 83.8f}, {-69.6f, 191, 85.6f}, {-67.4f, 191, 85.6f}, B); b.quad({-69.6f, 191, 83.8f}, {-67.4f, 191, 83.8f}, {-67.4f, 191, 85.6f}, {-69.6f, 191, 85.6f}, B); b.tint = CU; b.quad({-69.7f, 190.9f, 85.68f}, {-67.3f, 190.9f, 85.68f}, {-67.3f, 195.1f, 83.82f}, {-69.7f, 195.1f, 83.82f}, C);
    for (float y : {190.2f, 194.0f}) { b.tint = {196, 184, 162}; b.box({-58.5f, y, zr + .5f}, {-56.0f, y + 3.55f, 86.05f}, M_SASH, 0); b.tint = {70, 70, 68}; b.box({-58.55f, y + .25f, zr + .8f}, {-55.95f, y + 3.3f, 84.7f}, M_PAINT, 16 | 32 | 4 | 8); b.tint = {110, 108, 102}; for (float x : {-58.3f, -56.2f}) for (float q : {.2f, 3.3f}) b.box({x - .08f, y + q - .08f, zr}, {x + .08f, y + q + .08f, zr + .5f}, M_PAINT, 16 | 32); for (int k = 0; k < 4; k++) { vec3 c{-57.85f + 1.2f * (k % 2), y + .95f + 1.65f * (k / 2), 86.05f}; b.tint = {196, 184, 162}; b.lathe({{.56f, 0}, {.52f, .25f}, {.46f, .25f}, {.46f, .05f}}, 12, c, M_SASH); b.tint = {40, 40, 40}; b.lathe({{.46f, .08f}, {0, .08f}}, 12, c, M_PAINT); } }
    { const vec3 c{-57.2f, 185.5f, zr}; b.tint = {212, 212, 208}; b.lathe({{1.75f, 0}, {1.75f, 1.55f}, {1.82f, 1.56f}, {1.82f, 1.68f}}, 24, c, M_SASH); std::vector<vec2> q; for (int k = 0; k <= 8; k++) { float t = PI / 2 * k / 8; q.push_back({1.7f * std::cos(t), 1.68f + 1.67f * std::sin(t)}); } b.lathe(q, 24, c, M_SASH); }
    // the green dome: brick drum, flange with its shadow, ribbed copper shell, shutter over the slit
    const vec3 c{-62.67f, 187.5f, 0}; const float R = 4.0f, zs = 86.6f; const Tint DG{198, 214, 240}, DD{168, 184, 204}; b.frame({0, 0, 0}); b.tint = {190, 160, 160}; { size_t v0 = b.v.size(); b.lathe({{3.95f, zr}, {3.95f, 86.45f}}, 40, c, B); for (size_t k = v0; k < b.v.size(); k++) b.v[k].ex[0] = uint8_t(clampf((86.5f - b.v[k].p.z) * 15.9f, 0, 127)); } b.tint = {92, 104, 98}; b.lathe({{3.95f, 86.42f}, {4.10f, 86.46f}}, 40, c, C); b.tint = DD; b.lathe({{4.10f, 86.46f}, {4.14f, 86.50f}, {4.14f, 86.76f}, {4.04f, 86.82f}, {4.0f, 86.82f}}, 40, c, C);
    std::vector<vec2> q; for (int k = 0; k <= 14; k++) { float t = PI / 2 * k / 14; q.push_back({R * std::cos(t), zs + .2f + (R - .2f) * std::sin(t)}); } b.tint = DG; b.lathe(q, 48, c, C);
    auto D = [&](float az, float el, float r) { return vec3{c.x + r * std::cos(el) * std::cos(az), c.y + r * std::cos(el) * std::sin(az), zs + .2f + (r - .2f) * std::sin(el)}; }; b.tint = DD; for (int k = 0; k < 28; k++) { float a = 2 * PI * k / 28, h = .02f / R; for (int e = 0; e < 7; e++) { float t0 = 1.35f * e / 7, t1 = 1.35f * (e + 1) / 7, w0 = h / std::cos(t0), w1 = h / std::cos(t1); vec3 p0 = D(a - w0, t0, R), p1 = D(a + w0, t0, R), p2 = D(a + w1, t1, R), p3 = D(a - w1, t1, R), m0 = D(a, t0, R + .05f), m1 = D(a, t1, R + .05f); b.quad(p0, m0, m1, p3, C); b.quad(m0, p1, p2, m1, C); } }
    { const float hw = .68f; b.tint = {206, 222, 246}; const int n = 12; auto Z = [&](float t, float x, float r) { return vec3{c.x + x, c.y - r * std::cos(t), zs + .2f + (r - .2f) * std::sin(t)}; }; for (int k = 0; k < n; k++) { float t0 = .06f + 1.95f * k / n, t1 = .06f + 1.95f * (k + 1) / n; b.quad(Z(t0, -hw, R + .14f), Z(t0, hw, R + .14f), Z(t1, hw, R + .14f), Z(t1, -hw, R + .14f), C); for (float u : {-1.f, 1.f}) { float x = u * hw, y = u * (hw + .07f); vec3 a0 = Z(t0, x, R + .3f), a1 = Z(t1, x, R + .3f), b0 = Z(t0, y, R + .3f), b1 = Z(t1, y, R + .3f), d0 = Z(t0, y, R - .1f), d1 = Z(t1, y, R - .1f), e0 = Z(t0, x, R + .1f), e1 = Z(t1, x, R + .1f); if (u > 0) { b.quad(a0, b0, b1, a1, C); b.quad(b0, d0, d1, b1, C); b.quad(e0, a0, a1, e1, C); } else { b.quad(b0, a0, a1, b1, C); b.quad(d0, b0, b1, d1, C); b.quad(a0, e0, e1, a1, C); } } } }
    b.tint = {};
}

// ---- the glass porch on the plaza: deep blue-grey fascia, white frames, lit lobby with four doors under a little canopy, a dark wing to the east ----
void porch(World& w) {
    MeshBuilder& b = w.st; const Tint F{208, 214, 222}, FA{152, 164, 186}; const float zf = 46.92f, zc = 49.47f, zt = 50.5f, x0 = -67.4f, x1 = -57.8f, x2 = -51.9f, y0 = 176.05f, y1 = YM, y2 = 177.55f, y3 = 181.0f; b.frame({0, 0, 0});
    auto fascia = [&](float ax, float ay, float bx, float by, int skip) { b.tint = FA; b.box({ax, ay, zc}, {bx, by, zt}, M_SASH, skip | 16 | 32); b.tint = {128, 136, 150}; b.box({ax - .04f, ay - .04f, zt - .07f}, {bx + .04f, by, zt + .03f}, M_SASH, skip | 32); flat(b, ax, ay, bx, by, zt + .02f, M_ROOFTAR, {}); }; fascia(x0, y0, x1, y1, 8); fascia(x1, y2, x2, y3, 1);
    // what is seen through the panes carries its own light
    auto own = [&](vec3 p, vec3 q, vec3 r, vec3 s, Tint t, float e0, float e1, Mat m = M_SASH) { size_t v0 = b.v.size(); b.tint = t; b.quad(p, q, r, s, m); for (size_t k = 0; k < 4; k++) { auto& v = b.v[v0 + k]; v.ex[0] = uint8_t(255 * std::sqrt(k < 2 ? e0 : e1)); v.ex[1] = 40; v.ex[2] = 0; v.ex[3] = 0; } };
    const Tint WARMW{250, 226, 170}, TAN{196, 160, 112}; const float yb = y0 + 2.6f, zi = zc - .02f;
    own({x0, y0, zf + .02f}, {x1, y0, zf + .02f}, {x1, y1, zf + .02f}, {x0, y1, zf + .02f}, {150, 120, 90}, .10f, .10f); own({x1, y0, zi}, {x0, y0, zi}, {x0, y1, zi}, {x1, y1, zi}, WARMW, .22f, .22f); own({-65.4f, yb, zf}, {-60.8f, yb, zf}, {-60.8f, yb, zi}, {-65.4f, yb, zi}, WARMW, .55f, .95f); own({x0 + .1f, y0 + 1.1f, zf}, {-65.4f, y0 + 1.1f, zf}, {-65.4f, y0 + 1.1f, zi}, {x0 + .1f, y0 + 1.1f, zi}, TAN, .035f, .075f); own({-65.4f, y0, zf}, {-65.4f, yb, zf}, {-65.4f, yb, zi}, {-65.4f, y0, zi}, WARMW, .30f, .55f); own({-60.8f, yb, zf}, {-60.8f, y0, zf}, {-60.8f, y0, zi}, {-60.8f, yb, zi}, WARMW, .30f, .55f);
    for (float x : {-63.55f}) own({x - .45f, yb - .02f, zf + .1f}, {x + .45f, yb - .02f, zf + .1f}, {x + .45f, yb - .02f, 49.0f}, {x - .45f, yb - .02f, 49.0f}, {150, 130, 110}, .05f, .08f); own({-60.6f, y0 + .35f, zf}, {-58.2f, y0 + .35f, zf}, {-58.2f, y0 + .35f, zi}, {-60.6f, y0 + .35f, zi}, {246, 214, 140}, .10f, .16f); own({-59.75f, y0 + .33f, 48.1f}, {-59.0f, y0 + .33f, 48.1f}, {-59.0f, y0 + .33f, 48.95f}, {-59.75f, y0 + .33f, 48.95f}, {60, 50, 44}, .02f, .02f);
    own({x2, y2, zi}, {x1, y2, zi}, {x1, y3, zi}, {x2, y3, zi}, {90, 88, 86}, .004f, .004f); own({x1 + .02f, y2, zf + .02f}, {x2, y2, zf + .02f}, {x2, y3, zf + .02f}, {x1 + .02f, y3, zf + .02f}, {90, 84, 80}, .012f, .006f); own({x1, y3 - .1f, zf}, {x2, y3 - .1f, zf}, {x2, y3 - .1f, zi}, {x1, y3 - .1f, zi}, {74, 60, 60}, .010f, .006f);
    for (float x : {-64.4f, -63.1f, -61.8f}) { size_t v0 = b.v.size(); b.tint = {255, 244, 206}; b.quad({x + .5f, y0 + 1.1f, zi - .01f}, {x - .5f, y0 + 1.1f, zi - .01f}, {x - .5f, y0 + 1.4f, zi - .01f}, {x + .5f, y0 + 1.4f, zi - .01f}, M_SASH); for (size_t k = v0; k < b.v.size(); k++) { b.v[k].ex[0] = 255; b.v[k].ex[1] = 0; b.v[k].ex[2] = 0; b.v[k].ex[3] = 255; } }
    light(w, {-63.1f, 174.6f, 48.9f}, {1.f, .82f, .56f}, 900, 9); light(w, {-59.4f, 175.2f, 48.9f}, {1.f, .82f, .56f}, 300, 6); b.frame({0, 0, 0});
    auto screen = [&](vec2 p, vec2 q, const std::vector<float>& posts, float pw, float rail, bool dark) { vec2 d = q - p; const float len = length(d), yaw = std::atan2(d.y, d.x); b.frame({p.x, p.y, 0}, yaw); b.tint = F; for (float x : posts) b.box({x - pw, -.05f, zf}, {x + pw, .07f, zc}, M_SASH, 16 | 32); b.box({0, -.05f, zf}, {len, .07f, zf + .18f}, M_SASH, 16); b.box({0, -.05f, zc - .10f}, {len, .07f, zc}, M_SASH, 32); if (rail > 0) b.box({0, -.04f, rail - .05f}, {len, .06f, rail + .05f}, M_SASH, 0); b.frame({0, 0, 0}); b.tint = {}; const float za = zf + .15f, zb = zc - .05f; { w.gl.frame({0, 0, 0}); w.gl.tint = dark ? Tint{150, 158, 160} : Tint{232, 234, 226}; w.gl.quad({p.x, p.y, za}, {q.x, q.y, za}, {q.x, q.y, zb}, {p.x, p.y, zb}, M_GLASS); } };
    screen({x0, y0}, {-65.4f, y0}, {.08f, 1.0f, 1.92f}, .06f, 48.0f, false); screen({-65.4f, y0}, {-61.0f, y0}, {.10f, 1.15f, 2.20f, 3.25f, 4.30f}, .06f, 0, false); screen({-61.0f, y0}, {x1, y0}, {.3f, 1.7f, 3.1f}, .08f, 48.0f, false); screen({x0, y1}, {x0, y0}, {.1f, 2.3f, 4.5f, 6.7f}, .06f, 48.0f, true); screen({x1, y0}, {x1, y2}, {}, .06f, 48.0f, true); screen({x1, y2}, {x2, y2}, {1.45f, 2.9f, 4.35f, 5.8f}, .05f, 47.95f, true); screen({x2, y2}, {x2, y3}, {.1f, 1.75f, 3.35f}, .08f, 47.95f, true); screen({x2, y3}, {x1, y3}, {1.5f, 3.0f, 4.5f}, .05f, 47.95f, true);
    b.tint = F; b.box({-65.4f, y0 - .04f, 48.98f}, {-61.0f, y0 + .06f, 49.12f}, M_SASH, 0); for (float x : {-64.25f, -62.15f}) for (float s : {-1.f, 1.f}) { b.tint = {58, 60, 62}; b.box({x + s * .16f - .015f, y0 - .12f, 47.7f}, {x + s * .16f + .015f, y0 - .08f, 48.35f}, M_IRON, 0); }
    // round-fronted canopy over the doors
    b.tint = {190, 198, 210}; { std::vector<vec3> t, u; const int n = 12; for (int k = 0; k <= n; k++) { float a = PI + PI * k / n; t.push_back({-62.8f + 2.12f * std::cos(a), 175.3f + .7f * std::sin(a), 49.44f}); } t.push_back({-60.68f, y0, 49.44f}); t.push_back({-64.92f, y0, 49.44f}); for (size_t k = 0; k < t.size(); k++) u.push_back(t[t.size() - 1 - k] - vec3{0, 0, .34f}); b.poly(t, M_SASH); b.poly(u, M_SASH); for (size_t k = 0; k < t.size(); k++) { vec3 p = t[k], q = t[(k + 1) % t.size()], d{0, 0, -.34f}; b.quad(p + d, q + d, q, p, M_SASH); } }
    b.tint = {}; b.frame({0, 0, 0});
    // green site fence that stood east of it on the day of the tour
    { Proto p; p.name = "pu_hoard"; p.day = true; p.radius = 2; p.dist[0] = 1e9f; p.collide = true; MeshBuilder m; m.tint = {34, 62, 56}; m.box({0, 0, 0}, {2.44f, .05f, 2.3f}, M_PAINT); m.tint = {26, 48, 44}; m.box({-.045f, -.05f, 0}, {.045f, 0, 2.38f}, M_PAINT, 8); for (auto& v : m.v) { v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = 0; } p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p)); for (int k = 0; k < 4; k++) w.put("pu_hoard", {x2 + .15f + 2.44f * k, 178.0f, 46.9f}, 0); }
}
void entry(World& w, Side& s) {                  // the front door on 120th Street, between broad stone antae
    const float x = s.f.len / 2, z0 = 36.1f, zt = 40.0f; for (float u : {-1.f, 1.f}) { s.box(x + u * 1.85f - .42f, x + u * 1.85f + .42f, -.55f, -.18f, z0, zt, L, ST); s.box(x + u * 1.85f - .50f, x + u * 1.85f + .50f, -.62f, -.18f, z0, z0 + .45f, L, ST); s.box(x + u * 1.85f - .48f, x + u * 1.85f + .48f, -.62f, -.18f, zt - .28f, zt, L, ST); }
    s.box(x - 2.9f, x + 2.9f, -.55f, -.18f, zt, zt + .85f, L, ST); s.box(x - 3.05f, x + 3.05f, -.75f, -.1f, zt + .85f, zt + 1.0f, L, ST); s.box(x - 3.2f, x + 3.2f, -.90f, -.1f, zt + 1.0f, zt + 1.16f, L, ST);
    s.box(x - 1.43f, x + 1.43f, -.22f, -.19f, z0, zt, M_SASH, {40, 42, 42}); w.put("door_bronze", s.at(x, -.30f, z0 + 1.35f), s.f.yaw, 1.1f, 1.35f); w.put("win_fixed2", s.at(x, -.28f, z0 + 3.2f), s.f.yaw, 1.1f, .45f, {60, 62, 60}); text3d(w, "txt_pupin", s.at(x, -.56f, zt + .30f), s.f.yaw, {120, 114, 106}); { const vec3 o = s.at(0, -.55f, 0); for (float u : {-1.85f, 1.85f}) lanternSconce(w, {{o.x, o.y, 0}, s.f.yaw, s.f.len}, x + u, 38.6f, 1.1f); }
}

void build(World& w) {
    Building* self = nullptr; for (auto& q : w.bld) if (q.name == "Pupin Hall") self = &q; if (!self) { fprintf(stderr, "campus: Pupin Hall not found\n"); return; } self->hero = true;
    MeshBuilder& b = w.st; Rng g(4471); parts(w); const float xD = mir(XA), xE = mir(XB), xF = mir(XNR), PW = XB - XA, MW = xE - XB;
    auto even = [](float mid, float step, int n) { std::vector<float> c; for (int k = 0; k < n; k++) c.push_back(mid + step * (k - (n - 1) * .5f)); return c; };
    auto side = [&](float x, float y, float yaw, float len, std::vector<float> c, std::vector<float> pier, const Look* l, float zg, int seed) { return Side{w, b, {{x, y, 0}, yaw, len}, std::move(c), std::move(pier), l, Rng(uint64_t(seed)), zg}; };
    for (int s = 0; s < 2; s++) { Side p = side(s ? xE : XA, YS, 0, PW, even(PW / 2 + .02f - .02f * s, 2.85f, 4), {0, s ? 1.6f : 1.18f, PW - (s ? 1.18f : 1.6f), PW}, s ? &EAST : &WEST, 46.2f, 1 + s); p.cl = s; p.cr = !s; p.build(); } { Side m = side(XB, YM, 0, MW, even(MW / 2, 3.13f, 9), {}, &MAIN, 46.2f, 3); m.cl = m.cr = false; m.build(); }
    for (int s = 0; s < 2; s++) { Side r = side(s ? xE : XB, s ? YM : YS, s ? -PI / 2 : PI / 2, 3.0f, {}, s ? std::vector<float>{0, .75f, 2.05f, 3.0f} : std::vector<float>{0, .95f, 2.25f, 3.0f}, nullptr, 46.2f, 4 + s); r.cl = !s; r.cr = s; r.build(); }
    const float D = YN - YS; { Side e = side(xD, YS, PI / 2, D, even(D / 2, 3.65f, 4), {}, nullptr, 35.8f, 6); e.build(); lower(e, 35.8f, false); Side u = side(XA, YN, -PI / 2, D, even(D / 2, 3.65f, 4), {}, nullptr, 35.8f, 7); u.build(); lower(u, 35.8f, false); }
    const float NW = XNR - XA, NM = xF - XNR; { Side a = side(xD, YN, PI, NW, even(NW / 2, 2.85f, 4), {0, 1.2f, NW - 1.6f, NW}, nullptr, 35.8f, 8), c = side(XNR, YN, PI, NW, even(NW / 2, 2.85f, 4), {0, 1.6f, NW - 1.2f, NW}, nullptr, 35.8f, 9), m = side(xF, YNC, PI, NM, even(NM / 2, 3.13f, 9), {}, nullptr, 35.8f, 10); m.cl = m.cr = false; a.cl = false; c.cr = false; a.build(); lower(a, 35.8f, true); c.build(); lower(c, 35.8f, true); m.build(); lower(m, 35.8f, true); entry(w, m); }
    for (int s = 0; s < 2; s++) { Side r = side(s ? XNR : xF, s ? YNC : YN, s ? PI / 2 : -PI / 2, YN - YNC, {}, {}, nullptr, 35.8f, 0); r.wall(0, YN - YNC, 35.8f, ZE, {}, 0, L, ST, 0, ZF, .48f); }
    // mouldings, all the way round
    const std::vector<vec2> P{{XA, YS}, {XB, YS}, {XB, YM}, {xE, YM}, {xE, YS}, {xD, YS}, {xD, YN}, {xF, YN}, {xF, YNC}, {XNR, YNC}, {XNR, YN}, {XA, YN}};
    sweep(b, P, {{0, 47.42f}, {.15f, 47.44f}, {.20f, 47.50f}, {.20f, 47.6f}, {-.16f, 47.625f}}, L, ST);
    sweep(b, P, {{0, 50.78f}, {.14f, 50.80f}, {.21f, 50.90f}, {.23f, 51.03f}, {.23f, 51.10f}, {-.16f, 51.125f}}, L, ST);
    sweep(b, P, {{0, 67.66f}, {.15f, 67.70f}, {.15f, 68.10f}, {.11f, 68.12f}, {.11f, 68.20f}, {.20f, 68.27f}, {.32f, 68.40f}, {.36f, 68.44f}, {.36f, 68.60f}, {.26f, 68.66f}, {-.16f, 68.91f}}, L, ST);
    sweep(b, P, {{0, 75.18f}, {.13f, 75.20f}, {.13f, 75.54f}, {.18f, 75.60f}, {.18f, 75.70f}, {-.16f, 75.725f}}, L, ST);
    sweep(b, P, {{0, 78.12f}, {.13f, 78.15f}, {.13f, 78.36f}, {.16f, 78.38f}, {.16f, 78.60f}, {.24f, 78.70f}, {.26f, 78.76f}, {.48f, 78.80f}, {.52f, 78.82f}, {.52f, 79.06f}, {.55f, 79.10f}}, L, ST); sweep(b, P, {{.55f, 79.08f}, {.59f, 79.22f}, {.68f, 79.42f}, {.70f, 79.60f}, {.70f, 79.72f}, {.63f, 79.72f}, {.58f, 79.46f}, {-.2f, 79.46f}}, M_COPPERDARK, DKC);
    for (vec2 q : {vec2{XA - .5f, YS - .5f}, vec2{XB + .5f, YS - .5f}, vec2{xE - .5f, YS - .5f}, vec2{xD + .5f, YS - .5f}, vec2{xD + .5f, YN + .5f}, vec2{XA - .5f, YN + .5f}}) { b.tint = DKC; b.box({q.x - .15f, q.y - .15f, 79.6f}, {q.x + .15f, q.y + .15f, 79.92f}, M_COPPERDARK, 16); b.lathe({{.20f, 0}, {.02f, .22f}, {0, .22f}}, 4, {q.x, q.y, 79.92f}, M_COPPERDARK, PI / 4, PI / 4 + 2 * PI, false); }
    const std::vector<vec2> N0{{xD, YS + 12}, {xD, YN}, {xF, YN}, {xF, YNC}, {XC + 1.7f, YNC}}, N1{{XC - 1.7f, YNC}, {XNR, YNC}, {XNR, YN}, {XA, YN}, {XA, YS + 6}}; for (auto& q : {N0, N1}) { sweep(b, q, {{.20f, 40.40f}, {.30f, 40.44f}, {.30f, 40.56f}, {-.16f, 40.64f}}, L, ST, false); sweep(b, q, {{.38f, 35.8f}, {.38f, 37.0f}, {.30f, 37.08f}, {.18f, 37.10f}}, M_GRANITE, {206, 200, 192}, false); }
    b.frame({XB, YM, 0}); b.tint = {104, 94, 90}; b.box({.75f, -.155f, 67.72f}, {5.7f, -.10f, 68.09f}, M_CONCRETE, 8); b.tint = {214, 210, 202}; for (int k = 0; k < 6; k++) b.box({1.15f + k * .82f, -.165f, 67.86f}, {1.27f + k * .82f, -.15f, 67.96f}, M_CONCRETE, 8);      // where the facing of the great belt is off, its anchors showing
    roofs(w, g); attic(w, g); porch(w); b.tint = {}; b.frame({0, 0, 0});
}
static Own reg({}, build);
}
