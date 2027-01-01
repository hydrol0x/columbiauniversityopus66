// The Diana Center of Barnard College (BIN 1082348), Weiss/Manfredi 2010: a wedge of glass along Broadway. Storey-high panes of acid-etched
// orange-red glass stand between clear ones; on Broadway the clear ones climb in a diagonal from the pavement at the south to the top floor, where
// the stepped rooms lie one behind the other. Storeys, modules and the order of the panes were measured in the drone film (176-186 s, 20-40 px a metre).
#include "barnard.h"
#include "metaldoor.h"
using namespace bc;
namespace {
const float ZB[6] = {40.95f, 45.05f, 49.0f, 53.05f, 57.0f, 61.0f}, ZT = 62.55f, BH = .15f;      // middle of the bands, roof edge, half a band
const vec2 SW{-176.8f, 81.7f}, SE{-164.8f, 81.5f}, NE{-163.8f, 141.2f}, NW{-184.6f, 141.2f}, WM{-178.6f, 95.3f};
const Tint BAND{108, 76, 68}, RED{126, 65, 47}, JOINT{44, 30, 28}, OX{94, 40, 40}, FASC{206, 206, 200};
Tint red(Rng& g, float k = 1) { const float q = k * g.range(.94f, 1.06f), h = g.range(-3, 3); return mul({uint8_t(RED.r), uint8_t(RED.g + h), uint8_t(RED.b + h * .5f)}, q); }
void pane(Wall& f, float a, float b, float z0, float z1, Rng& g, float k = 1) { f.quad(a + .012f, b - .012f, z0 + .012f, z1 - .012f, 0, M_CARPAINT, red(g, k)); }
// red pane, divided over the bottom hopper line
void panel(Wall& f, float a, float b, float z0, float z1, float zh, Rng& g, float k = 1) { if (zh > z0) { pane(f, a, b, z0, zh, g, k); pane(f, a, b, zh, z1, g, k); } else pane(f, a, b, z0, z1, g, k); }
void clear(Wall& f, float a, float b, float z0, float z1, float zh, float cov, float lit, Rng& g) { const float e = .045f; if (zh > z0) { put(f, "bc_dim", a + e, b - e, z0 + e, zh - e * .7f, .012f, {}, g.f()); z0 = zh; } light(f, a + e, b - e, z0 + e * .7f, z1 - .03f, .012f, cov, lit, g); }
// kinds of a stretch: S red pane beside a dark slit, T slim red strips in clear glass, R red all over, C clear, F ground floor of fritted panes, B behind the glass box: nothing
struct Run { float to; char k; };
void storey(Wall& f, float L, int n, float z0, float z1, const std::vector<Run>& runs, Rng& g, float lit) {
    const float zh = z1 - z0 > 2.5f ? z0 + .75f : z0, p = L / n; f.quad(0, L, z0 - BH, z1 + BH, .02f, M_SASH, JOINT); size_t r = 0;
    for (int k = 0; k < n; k++) { const float a = p * k, b = a + p, m = a + p / 2; while (r + 1 < runs.size() && m > runs[r].to) r++; const char c = runs[r].k; if (c == 'B') continue;
        if (c == 'S') { const float s = b - p * .25f; panel(f, a, s, z0, z1, zh, g); if (z1 - z0 < 2.5f) pane(f, s, b, z0, z1, g, .8f); else clear(f, s, b, z0, z1, z0, 0, lit, g); }
        else if (c == 'T') { const float s = a + p * .26f; pane(f, a, s, z0, z1, g); clear(f, s, b, z0, z1, zh, cover(g, .3f, .3f), lit, g); }
        else if (c == 'R') { const float s = a + p * .4f; panel(f, a, s, z0, z1, zh, g); panel(f, s, b, z0, z1, zh, g, .94f); }
        else if (c == 'F') { pane(f, a, a + p * .5f, z0, z1, g, .74f); clear(f, a + p * .5f, b, z0, z1, z0, 0, lit, g); }
        else clear(f, a, b, z0, z1, zh, cover(g, .14f, .26f), lit, g); }
}
void band(Wall& f, float a, float b, float z) { f.box(a, b, -.035f, .03f, z - BH, z + BH, M_CARPAINT, BAND, 8); }
// south front: clear lights at measured places, the red between them cut into panes of two and three feet
void southStorey(Wall& f, float a0, float L, float z0, float z1, const std::vector<vec3>& lights, Rng& g) {      // light: from, to, how far its shade is down
    const float zh = z1 - z0 > 2.5f ? z0 + .75f : z0; f.quad(a0, L, z0 - BH, z1 + BH, .02f, M_SASH, JOINT); float x = a0; auto red = [&](float a, float b) { while (b - a > .04f) { float s = b - a > 1.15f ? ((int(a * 7) & 1) ? .914f : .61f) : b - a; if (b - a - s < .3f) s = b - a; panel(f, a, a + s, z0, z1, zh, g); a += s; } };
    for (auto& q : lights) { if (q.x < a0) continue; red(x, q.x); clear(f, q.x, q.y, z0, z1, zh, q.z, .25f, g); x = q.y; } red(x, L);
}
void box(World& w, Rng& g) {      // the glass box over the terrace and the gallery that runs from it along the west side
    const float z0 = 52.72f, z1 = 57.22f; const vec2 P[5] = {{-187.4f, 137.5f}, {-180.4f, 85.f}, {-180.4f, 78.1f}, {-172.9f, 78.1f}, {-172.9f, 81.64f}};
    for (int k = 0; k < 4; k++) { float L; Wall f = between(w, P[k], P[k + 1], &L); const int n = std::max(1, int(L / 1.27f + .5f)); const float a0 = z0 + .33f, a1 = z1 - .42f, zh = a0 + .80f;
        f.box(0, L, 0, .4f, z0, a0, M_SASH, FASC, 8 | 3); f.box(0, L, 0, .4f, a1, z1, M_SASH, FASC, 8 | 3); f.quad(0, L, a0, a1, .06f, M_SASH, {50, 66, 60});
        for (int i = 0; i < n; i++) { const float a = L * i / n, b = L * (i + 1) / n; light(f, a + .025f, b - .025f, zh + .02f, a1, .035f, k == 0 ? cover(g, .1f, .5f) : g.range(.76f, .84f), .3f, g, {92, 116, 104}); put(f, "bc_room", a + .025f, b - .025f, a0, zh - .02f, .035f, {}, roomSeed(g, g.i(3) ? 0 : 2)); } }
    const std::vector<vec2> U{{-187.4f, 137.5f}, {-180.4f, 85.f}, {-180.4f, 78.1f}, {-172.9f, 78.1f}, {-172.9f, 81.7f}, SW, WM, {-184.12f, 137.5f}}; roof(w, U, z1, M_ROOFTAR, {214, 216, 212}); soffit(w, U, z0, M_SASH, {150, 148, 142});
    Wall e = between(w, {-184.12f, 137.5f}, {-187.4f, 137.5f}); e.box(0, 3.28f, 0, .1f, z0, z1, M_SASH, FASC, 8);
}
void corner(World& w, Wall& s, Wall& e, Rng& g) {      // two-storey room behind the south-east corner, seen through: orange fins behind every mullion, lamps on long cords
    const float x0 = 4.2f, L = 12.0f, z0 = 40.95f, z1 = ZB[2] - BH, D = 7.6f; auto& m = w.st; const Tint WALL{150, 146, 136}, FLOOR{120, 116, 110}, FIN{190, 88, 48}, FR{34, 32, 32};
    s.flat(x0, L - .02f, .03f, D, z0 + .03f, M_SLAB, FLOOR); s.flat(x0, L - .02f, .03f, D, z1, M_SASH, {190, 188, 180}, false); s.quad(x0, L - .02f, z0, z1, D, M_SASH, WALL); s.side(x0, .03f, D, z0, z1, true, M_SASH, {150, 80, 56}); e.side(D, .03f, 6.f, z0, z1, false, M_SASH, WALL);
    s.box(x0 + 1.5f, L - 3.2f, D - 1.6f, D - .9f, z0, z0 + 1.05f, M_WOOD, {176, 150, 120}, 16);
    const int n = 5; const float p = (L - x0) / n; auto lights = [&](Wall& f, float a, float b, int k, bool south) { f.clear(a + .03f, b - .03f, z0, z1 - .02f, .015f, {196, 214, 208}); f.box(b - .035f, b + .035f, -.01f, .09f, z0, z1, M_SASH, FR, 8 | 48); if (south) f.box(b - .05f, b - .02f, .12f, .62f, z0, z1, M_SASH, FIN, 48); put(f, "bc_shade", a + .05f, b - .05f, z1 - (south && k == 0 ? 1.9f : .55f), z1, .04f, SHADE); for (float z : {ZB[1] + .05f, ZB[1] + .95f}) f.box(a, b, -.005f, .07f, z - .03f, z + .03f, M_SASH, FR, 8 | 3); };
    for (int k = 0; k < n; k++) lights(s, x0 + p * k, x0 + p * (k + 1), k, true); for (int k = 0; k < 5; k++) lights(e, 1.531f * k, 1.531f * (k + 1), k, false);
    s.box(x0 - .05f, x0 + .05f, -.01f, .06f, z0, z1, M_SASH, FR, 8 | 48); s.box(L - .06f, L + .012f, -.012f, .06f, z0, z1, M_SASH, FR, 48);
    for (int k = 0; k < 5; k++) { const float x = x0 + 1.1f + 1.55f * k, y = 1.5f + 1.3f * (k & 1), z = 46.0f + .5f * ((k * 3) % 4); s.box(x - .008f, x + .008f, y, y + .012f, z + 1.1f, z1, M_SASH, FR, 48); s.box(x - .04f, x + .04f, y - .04f, y + .04f, z, z + 1.1f, M_LAMPGLOW, {255, 214, 140}); } s.lampAt(8.f, 2.6f, 45.5f, {1.f, .80f, .55f}, 900, 9);
}
void broadway(World& w, Wall& f, float L, Rng& g) {
    const int n = 39; const float CX = 7.65f; const std::vector<std::vector<Run>> R{{{CX, 'B'}, {33.5f, 'C'}, {99, 'F'}}, {{CX, 'B'}, {31, 'C'}, {99, 'R'}}, {{14, 'S'}, {40, 'C'}, {48, 'S'}, {54, 'T'}, {99, 'S'}}, {{12.3f, 'T'}, {30, 'R'}, {51, 'C'}, {99, 'S'}}, {{34.5f, 'S'}, {44, 'C'}, {99, 'S'}}, {{99, 'S'}}};
    for (int k = 0; k < 6; k++) { const float z0 = ZB[k] + (k ? BH : -.9f), z1 = k < 5 ? ZB[k + 1] - BH : ZT; if (k > 1) { storey(f, L, n, z0, z1, R[k], g, .2f); continue; }
        // below 49 m the corner room is modelled, so nothing closes it; up to 16 m there is no floor line either
        Wall q = f.sub(CX, 0); std::vector<Run> r = R[k]; r.erase(r.begin()); for (auto& u : r) u.to -= CX; storey(q, L - CX, n - 5, k ? z0 : 40.3f, z1, r, g, .3f); }
    for (int k = 1; k < 6; k++) band(f, k == 1 ? 16.8f : 0, L, ZB[k]); f.box(CX, 16.8f, -.012f, .03f, ZB[1] - .04f, ZB[1] + .04f, M_SASH, DKFRAME, 8);
    f.box(0, L, -.06f, .05f, 34.5f, 40.33f, M_GRANITE_PALE, {150, 146, 144}, 8 | 16);
}
void west(World& w, Wall& f, float L, bool south, Rng& g) {      // campus side: clear ground floor with the entrance, red and clear in turn over it
    const int n = std::max(1, int(L / 1.524f + .5f)); const std::vector<Run> up[6] = {{{99, 'C'}}, {{L * .35f, 'S'}, {L * .7f, 'T'}, {99, 'S'}}, {{L * .5f, 'T'}, {99, 'S'}}, {{99, 'B'}}, {{L * .3f, 'S'}, {L * .55f, 'T'}, {99, 'S'}}, {{99, 'S'}}};
    for (int k = 0; k < 6; k++) { if (k == 3) continue; storey(f, L, n, ZB[k] + (k ? BH : -.2f), k < 5 ? ZB[k + 1] - BH : ZT, south && k < 3 ? std::vector<Run>{{99, 'S'}} : up[k], g, .3f); } for (int k = 1; k < 6; k++) if (k != 4 && k != 3) band(f, 0, L, ZB[k]); f.box(0, L, -.04f, .05f, 35.f, ZB[0] - .15f, M_GRANITE_PALE, {150, 146, 144}, 8 | 16);
    if (!south) for (float x : {L - 9.1f, L * .42f}) { f.box(x - 1.9f, x + 1.9f, -1.5f, 0, 43.75f, 43.95f, M_SASH, FASC, 8); for (int k = 0; k < 2; k++) { const float a = x - .95f + .95f * k; for (float e : {a + .03f, a + .92f}) f.box(e - .03f, e + .03f, -.03f, .02f, 41.0f, 43.4f, M_ALU, {150, 152, 154}, 8 | 48); f.box(a + (k ? .1f : .78f), a + (k ? .14f : .82f), -.09f, -.05f, 41.8f, 42.6f, M_ALU, {190, 192, 194}, 8); } }
}
void top(World& w, Rng& g) {
    const std::vector<vec2> P{SE, NE, NW, WM, SW}; roof(w, P, ZT - .12f, M_ROOFPALE, {240, 240, 238}); auto& m = w.st;
    for (size_t k = 0; k < P.size(); k++) { float L; Wall f = between(w, P[k], P[(k + 1) % P.size()], &L); f.box(0, L, -.03f, .12f, ZT - .12f, ZT + .06f, M_SASH, {132, 74, 62}, 16 | 3); }
    // penthouse, a glazed slot at its south-east corner
    const vec2 H[4] = {{-172.6f, 95.2f}, {-169.4f, 141.1f}, {-184.5f, 141.1f}, {-178.5f, 95.2f}}; const float z1 = 65.6f; for (int k = 0; k < 4; k++) { float L; Wall f = between(w, H[k], H[(k + 1) % 4], &L); f.quad(0, L, ZT - .12f, z1, 0, M_SASH, OX); const int n = int(L / 3.05f); for (int i = 1; i < n; i++) f.quad(L * i / n - .012f, L * i / n + .012f, ZT, z1 - .1f, -.004f, M_SASH, mul(OX, .55f)); f.box(0, L, -.06f, .1f, z1 - .16f, z1 + .05f, M_SASH, mul(OX, 1.15f), 16 | 3 | 8);
        if (k == 0) for (int i = 0; i < 3; i++) { put(f, "bc_dim", 3.6f + 1.4f * i, 4.95f + 1.4f * i, ZT + .1f, z1 - .5f, -.02f, {}, g.f()); } }
    roof(w, {H[0], H[1], H[2], H[3]}, z1 - .1f, M_ROOFPALE, {242, 242, 240});      // white sheet (drone2 110, 262) with two sunk louvres, three white fan houses, a lift head, a pump and its flue
    { const float zr = z1 - .1f; const Tint WH{226, 226, 222}, KB{150, 152, 152}; for (float y : {102.5f, 110.0f}) { const float x = -178.6f - (y - 102.5f) * .1f; uris::body(w, x, x + 2.3f, y, y + 5.6f, zr, zr + .30f, M_PAINT, KB); uris::body(w, x + .16f, x + 2.14f, y + .16f, y + 5.44f, zr + .30f, zr + .31f, M_PAINT, {34, 38, 42}); for (int i = 1; i < 12; i++) uris::body(w, x + .16f, x + 2.14f, y + .16f + .44f * i, y + .22f + .44f * i, zr + .31f, zr + .36f, M_PAINT, {92, 98, 102}); uris::body(w, x + 1.1f, x + 1.2f, y + .16f, y + 5.44f, zr + .31f, zr + .38f, M_PAINT, {120, 126, 128}); }
      const float U[3][4] = {{-175.4f, 101.0f, 2.1f, 1.5f}, {-176.4f, 120.6f, 2.4f, 1.6f}, {-174.6f, 118.0f, 1.3f, 1.2f}}; for (auto& u : U) { uris::body(w, u[0], u[0] + u[2], u[1], u[1] + u[3], zr, zr + 1.05f, M_PAINT, WH); for (int i = 0; i < 6; i++) uris::body(w, u[0] - .05f, u[0] + u[2] + .05f, u[1] - .05f, u[1] + u[3] + .05f, zr + .20f + .14f * i, zr + .26f + .14f * i, M_PAINT, mul(WH, .80f), 0); }
      uris::body(w, -176.6f, -171.2f, 135.6f, 140.4f, zr, zr + 1.0f, M_PAINT, KB); uris::body(w, -173.6f, -172.2f, 131.0f, 132.2f, zr, zr + .9f, M_PAINT, {66, 86, 100}); auto& q = w.st; q.frame({0, 0, 0}); q.tint = {150, 154, 156}; q.cyl({-171.9f, 132.8f, zr}, {-171.9f, 132.8f, zr + 2.6f}, .16f, .16f, 10, M_ALU); q.tint = {70, 72, 74}; for (vec2 c : {vec2{-175.9f, 106.6f}, vec2{-175.2f, 107.9f}, vec2{-174.4f, 125.0f}, vec2{-173.2f, 126.4f}, vec2{-180.6f, 128.f}}) { q.cyl({c.x, c.y, zr}, {c.x, c.y, zr + .32f}, .13f, .13f, 9, M_PAINT); q.cyl({c.x, c.y, zr + .30f}, {c.x, c.y, zr + .38f}, .24f, .24f, 9, M_PAINT); } q.tint = {}; }
    // the long bed on the street side (drone2 108 and 184, December): short turf in the south, tall russet grass in the middle, low brown cover behind it. In the warm half of the year the turf is green.
    { const std::vector<vec2> S{{-165.5f, 83.2f}, {-164.6f, 140.8f}, {-167.7f, 140.8f}, {-170.9f, 95.2f}, {-171.7f, 83.2f}};
      for (int warm = 0; warm < 2; warm++) { const size_t v0 = m.v.size(), i0 = m.i.size(); roof(w, S, ZT - .02f, warm ? M_LAWN : M_LITTER, warm ? Tint{214, 214, 176} : Tint{249, 228, 228}); Proto P; P.name = warm ? "diana_turf_warm" : "diana_turf_cold"; P.nlod = 1; P.dist[0] = 1e9f; P.radius = 31; const vec3 o{-168.2f, 112.f, ZT - .02f}; auto& L = P.lod[0]; L.v.assign(m.v.begin() + long(v0), m.v.end()); for (size_t q = i0; q < m.i.size(); q++) L.i.push_back(m.i[q] - uint32_t(v0)); for (auto& v : L.v) v.p = v.p - o; m.v.resize(v0); m.i.resize(i0); const std::string n = P.name; w.addProto(std::move(P)); w.put(n, o, 0, 0, 0, {}, 1); }
      Rng q(1348); for (float y = 104.2f; y < 139.6f; y += .92f) { const bool tall = y < 125.f; const float lo = mixf(-170.9f, -167.7f, (y - 95.2f) / 45.6f) + .6f, hi = -165.75f + (y - 88.f) * .017f; if (!tall && int(y * .5f) % 3 == 0) continue; /* bare strips between the rows of the northern part */
          for (float x = lo; x < hi; x += tall ? .98f : 1.2f) { const float b = (196 + q.i(44)) / 218.f; const bool red = hash2(int(x * 40), int(y * 40)) % 100 < 45; /* tan tufts and russet ones, much darker than the path beside them (film from the air, December) */ plant(w, "grass", x + q.range(-.22f, .22f), y + q.range(-.25f, .25f), tall ? q.range(.56f, .78f) : q.range(.34f, .50f), tall ? q.range(.95f, 1.45f) : q.range(.35f, .55f), {uint8_t(b * (red ? 152 : 166)), uint8_t(b * (red ? 135 : 162)), uint8_t(b * (red ? 147 : 162))}, ZT - .04f); } } }
    // guard rail along the edge and little white lights in it
    m.tint = {150, 150, 148}; std::vector<vec3> r{{-176.3f, 82.2f, ZT}, {-165.3f, 82.0f, ZT}, {-164.35f, 140.6f, ZT}}; m.railing(r, 1.05f, M_ALU, 2.4f, 0); m.tint = {};
    for (int k = 0; k < 12; k++) { const float y = 84 + 3.6f * k, x = mixf(-170.9f, -167.7f, (y - 95.2f) / 45.6f) - .16f /* between the walk and the bed (drone2 108) */; m.tint = {236, 236, 228}; m.box({x - .05f, y - .05f, ZT}, {x + .05f, y + .05f, ZT + .75f}, M_SASH, 16); m.box({x - .07f, y - .07f, ZT + .55f}, {x + .07f, y + .07f, ZT + .85f}, M_SASH); m.tint = {}; }
}
void build(World& w) {
    Building* b = hero(w, 1082348); if (!b) return; b->hero = true; b->surf.clear(); glass(w); core(w, {{-176.2f, 82.4f}, {-173.f, 82.4f}, {-173.f, 89.9f}, {-165.2f, 89.9f}, {-164.4f, 140.6f}, {-184.f, 140.6f}, {-178.f, 95.4f}}); Rng g(1348); float Ls, Le, Ln, Lw, Lv; Wall s = between(w, SW, SE, &Ls), e = between(w, SE, NE, &Le), n = between(w, NE, NW, &Ln), v = between(w, NW, WM, &Lw), u = between(w, WM, SW, &Lv);
    southStorey(s, 0, Ls, ZB[5] + BH, ZT, {{1.35f, 2.1f, 1}, {4.4f, 5.2f, 1}, {5.8f, 6.7f, 1}, {7.4f, 8.2f, 1}, {9.35f, 9.9f, 1}, {10.95f, 11.4f, 1}}, g); southStorey(s, 0, Ls, ZB[4] + BH, ZB[5] - BH, {{1.35f, 2.1f, 1}, {4.4f, 5.2f, .55f}, {5.8f, 6.7f, .97f}, {7.4f, 8.2f, 1}, {9.35f, 9.9f, .24f}, {10.95f, 11.4f, .22f}, {11.75f, Ls, 0}}, g);
    southStorey(s, 3.9f, Ls, ZB[3] + BH, ZB[4] - BH, {{3.92f, 4.6f, .58f}, {5.4f, 6.4f, .55f}, {6.9f, 7.7f, .56f}, {8.5f, 9.3f, .92f}, {10.0f, 11.1f, 1}, {11.6f, Ls - .05f, .95f}}, g); southStorey(s, 0, Ls, ZB[2] + BH, ZB[3] - BH, {{1.45f, 2.2f, .95f}, {4.5f, 5.4f, .2f}, {6.1f, 6.9f, .2f}, {7.6f, 8.5f, .2f}, {9.5f, 10.f, .2f}, {11.1f, 11.6f, .2f}, {11.8f, Ls, 0}}, g);
    southStorey(s, 0, 4.2f, ZB[1] + BH, ZB[2] - BH, {{.9f, 1.35f, .78f}, {2.4f, 2.9f, .7f}}, g); southStorey(s, 0, 4.2f, 40.7f, ZB[1] - BH, {{.95f, 1.8f, .97f}, {2.5f, 3.25f, .45f}}, g); s.box(3.42f, 3.95f, -.03f, .01f, 42.55f, 42.85f, M_ALU, {190, 184, 170}, 8);
    for (int k = 1; k < 6; k++) if (k != 3 && k != 4) band(s, 0, k == 1 ? 4.2f : Ls, ZB[k]); else band(s, 3.85f, Ls, ZB[k]);
    corner(w, s, e, g); broadway(w, e, Le, g); storey(n, Ln, 14, 40.3f, ZB[1] - BH, {{99, 'C'}}, g, .2f); for (int k = 1; k < 6; k++) { storey(n, Ln, 14, ZB[k] + BH, k < 5 ? ZB[k + 1] - BH : ZT, {{6, 'S'}, {12, k & 1 ? 'R' : 'T'}, {99, 'S'}}, g, .2f); band(n, 0, Ln, ZB[k]); } n.box(0, Ln, -.05f, .05f, 34.5f, 40.33f, M_GRANITE_PALE, {150, 146, 144}, 8 | 16);
    west(w, v, Lw, false, g); west(w, u, Lv, true, g); box(w, g); top(w, g);
}
// the paved terrace before the south front with its tables; laid after the lawn
void terrace(World& w) {
    { md::Spec d; d.name = "bc_dianadoor"; d.w = 1.34f; d.h = 2.31f; d.frame = .05f; d.fy = .02f; d.fd = .10f; d.stile = .085f; d.tint = {84, 62, 50}; d.ware = md::LONG; d.rows = {{.26f, d.h - .10f, dk::HOLE}}; md::put(w, d, {-170.26f, 81.61f, 41.08f}, 0); }      // the pair of glazed doors in the second bay of the south glass, for in_diana.cpp
    const float z = w.groundZ(-172, 78) + .02f; cafeTable(w, -171.9f, 77.6f, z, .3f); cafeTable(w, -168.2f, 76.4f, z, 1.1f); cafeTable(w, -175.4f, 76.0f, z, 2.0f);
    if (w.proto("bush") >= 0) for (int k = 0; k < 3; k++) { const float x = -186.2f + 1.9f * k, y = 93.0f, h = w.groundZ(x, y); uris::body(w, x - .62f, x + .62f, y - .32f, y + .32f, h, h + .62f, M_TERRACOTTA, {150, 92, 78}, 16 | 32); uris::slab(w, x - .57f, y - .27f, x + .57f, y + .27f, h + .55f, M_MULCH); w.put("bush", {x, y, h + .5f}, 1.3f * k, 0, 0, {120, 126, 116}, .72f, .3f * k); w.put("bush_core", {x, y, h + .5f}, 1.3f * k, 0, 0, {110, 110, 110}, .72f, .3f * k); } }
}
void bc::cafeTable(World& w, float x, float y, float z, float yaw) {
    if (w.proto("bc_table") < 0) { auto rod = [](MeshBuilder& b, vec3 a, vec3 c, float r, int n) { b.cyl(a, c, r, r, n, M_IRON, false); };
        Proto t; t.name = "bc_table"; t.nlod = 2; t.dist[0] = 22; t.dist[1] = 130; t.radius = 1; t.collide = true; Proto c; c.name = "bc_chair"; c.nlod = 2; c.dist[0] = 22; c.dist[1] = 110; c.radius = 1; c.collide = true;
        for (int l = 0; l < 2; l++) { MeshBuilder b; b.cyl({0, 0, .70f}, {0, 0, .72f}, .46f, .46f, l ? 8 : 22, M_IRON); for (int k = 0; k < 4; k++) { const float q = PI / 4 + PI / 2 * k; rod(b, {.36f * std::cos(q), .36f * std::sin(q), 0}, {.30f * std::cos(q), .30f * std::sin(q), .70f}, .014f, l ? 3 : 6); } t.lod[l].v = b.v; t.lod[l].i = b.i;
            MeshBuilder d; for (float e : {-.2f, .2f}) { rod(d, {e, -.2f, 0}, {e, -.2f, .64f}, .012f, l ? 3 : 6); rod(d, {e, .22f, 0}, {e, .24f, .84f}, .012f, l ? 3 : 6); if (!l) rod(d, {e, -.2f, .64f}, {e, .23f, .64f}, .012f, 6); } d.box({-.21f, -.21f, .43f}, {.21f, .22f, .445f}, M_IRON); if (l) d.box({-.2f, .22f, .5f}, {.2f, .235f, .83f}, M_IRON, 16); else { rod(d, {-.2f, .24f, .84f}, {.2f, .24f, .84f}, .012f, 6); for (int k = 0; k < 7; k++) rod(d, {-.15f + .05f * k, .22f, .44f}, {-.15f + .05f * k, .24f, .84f}, .005f, 4); } c.lod[l].v = d.v; c.lod[l].i = d.i; }
        w.addProto(std::move(t)); w.addProto(std::move(c)); }
    w.put("bc_table", {x, y, z}, yaw); for (int k = 0; k < 4; k++) { const float q = yaw + PI / 2 * k + .2f * h01(uint32_t(x * 10), uint32_t(k)), r = .90f + .22f * h01(uint32_t(y * 10), uint32_t(k)); w.put("bc_chair", {x + r * std::cos(q), y + r * std::sin(q), z}, q - PI / 2); }
}
static Own reg({1082348}, build);
static Own regT({}, terrace, 2);
