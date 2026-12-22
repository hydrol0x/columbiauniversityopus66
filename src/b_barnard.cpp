// Barnard Hall (Arnold W. Brunner with Buchman & Fox, 1917), BIN 1082351, with Barnard College's main gate, the fence along Broadway and the yard between them.
// Everything here was measured from three frames of the reference walk solved together (seconds 2282, 2299, 2316) and checked against the city's lidar and aerial. Heights are true NAVD88:
//   yard 41.8 | portico floor 42.7 | ground floor arches to 47.7 | first floor 49.3-51.1 | second floor 52.75-55.9 | belt 57.4-58.5 | attic 58.6-61.15 | entablature 61.95, copper gutter to 64.2
// Front: 4 + 3 + 4 bays, the three in the middle behind four smooth Corinthian columns. Ends: 3 bays. Limestone piers on the four corners.
// The survey in assets/world has the ground here up to 1.7 m too low; barnardGround() lifts it to the lidar before the paving is laid.
#include "campus.h"
namespace {
const float X1 = -186.0f, X0 = -202.7f, Y0 = -22.75f, Y1 = 23.95f, YC = .60f, L = Y1 - Y0, D = X1 - X0;       // brick faces
const float ZG = 41.4f, ZW = 42.45f, ZBELT = 57.4f, ZATT = 58.5f, ZENT = 61.95f, ZROOF = 62.6f, ZP = 42.70f;
const Tint ST{226, 222, 214}, STD{208, 203, 194}, STX{146, 141, 134}, PS{236, 224, 200}, PSD{214, 202, 178}, BK{252, 208, 206}, DK{40, 44, 44}, TAN{178, 140, 98}, CU{240, 222, 216}, BLK{255, 255, 255};
const float BAY[11] = {-20.40f, -16.88f, -13.36f, -9.84f, -4.92f, 0, 4.92f, 9.84f, 13.36f, 16.88f, 20.40f}, COL[4] = {-7.38f, -2.46f, 2.46f, 7.38f};
enum { NOB = 8 };                                                       // boxes never show the side that is in the wall
// ---- parts, built at real size round the middle of their opening --------------------------
struct Part { MeshBuilder k[3]; int n = 3; };
void reg3(World& w, const char* name, Part& p, float d0, float d1, float d2, float rad, bool shadow = true, bool collide = false) {
    Proto q; q.name = name; q.nlod = p.n; q.dist[0] = d0; q.dist[1] = d1; q.dist[2] = d2; q.radius = rad; q.shadow = shadow; q.collide = collide;
    for (int l = 0; l < p.n; l++) { for (auto& v : p.k[l].v) { v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = 0; } q.lod[l].v = p.k[l].v; q.lod[l].i = p.k[l].i; } w.addProto(std::move(q));
}
void sash(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int l, float fr = .06f) {     // double-hung pair; y = outer face of the frame
    const Tint t = DK; float zm = (z0 + z1) / 2, g = y + .05f; b.tint = {};
    if (l == 2) { b.quad({x0, g, z0}, {x1, g, z0}, {x1, g, z1}, {x0, g, z1}, M_GLASS); b.tint = t; auto q = [&](float a, float c, float d, float e) { b.quad({a, y, d}, {c, y, d}, {c, y, e}, {a, y, e}, M_SASH); }; q(x0, x1, zm - .04f, zm + .04f); q(x0, x0 + fr, z0, z1); q(x1 - fr, x1, z0, z1); q(x0, x1, z0, z0 + fr); q(x0, x1, z1 - fr, z1); b.tint = {}; return; }
    b.quad({x0, g, zm}, {x1, g, zm}, {x1, g, z1}, {x0, g, z1}, M_GLASS); b.quad({x0, g + .045f, z0}, {x1, g + .045f, z0}, {x1, g + .045f, zm}, {x0, g + .045f, zm}, M_GLASS); b.tint = t;
    b.box({x0, y, z0}, {x0 + fr, y + .1f, z1}, M_SASH, NOB | 16 | 32 | 1); b.box({x1 - fr, y, z0}, {x1, y + .1f, z1}, M_SASH, NOB | 16 | 32 | 2); b.box({x0, y, z0}, {x1, y + .1f, z0 + fr * 1.3f}, M_SASH, NOB | 16 | 1 | 2); b.box({x0, y, z1 - fr}, {x1, y + .1f, z1}, M_SASH, NOB | 32 | 1 | 2);
    float s = .045f, a = x0 + fr, c = x1 - fr; b.box({a, y + .025f, zm - .035f}, {c, y + .07f, zm + .035f}, M_SASH, NOB | 1 | 2);
    if (l == 0) for (int u = 0; u < 2; u++) { float yy = y + (u ? .025f : .07f), q0 = u ? zm : z0 + fr, q1 = u ? z1 - fr : zm; b.box({a, yy, q0}, {a + s, yy + .03f, q1}, M_SASH, NOB | 1 | 16 | 32); b.box({c - s, yy, q0}, {c, yy + .03f, q1}, M_SASH, NOB | 2 | 16 | 32); if (!u) b.box({a, yy, q0}, {c, yy + .03f, q0 + s * 1.5f}, M_SASH, NOB | 1 | 2 | 16); }
    b.tint = {};
}
void fixedLight(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int l, Mat gm = M_GLASS, float fr = .05f) {
    b.tint = {}; b.quad({x0, y + .05f, z0}, {x1, y + .05f, z0}, {x1, y + .05f, z1}, {x0, y + .05f, z1}, gm); b.tint = DK; int sk = l == 2 ? NOB | 1 | 2 | 16 | 32 : NOB; b.box({x0, y, z0}, {x0 + fr, y + .08f, z1}, M_SASH, sk | 1 | 16 | 32); b.box({x1 - fr, y, z0}, {x1, y + .08f, z1}, M_SASH, sk | 2 | 16 | 32); b.box({x0, y, z0}, {x1, y + .08f, z0 + fr}, M_SASH, sk | 1 | 2 | 16); b.box({x0, y, z1 - fr}, {x1, y + .08f, z1}, M_SASH, sk | 1 | 2 | 32); b.tint = {};
}
struct Ring { float r, zs, y; };                                         // surface lofted between rings that run up one jamb, round the arch and down the other
void archLoft(MeshBuilder& b, const std::vector<Ring>& R, float zb, int S, Mat m, bool jambs = true) {
    for (size_t q = 0; q + 1 < R.size(); q++) {
        Ring A = R[q], B = R[q + 1]; float dr = B.r - A.r, dy = B.y - A.y, len = std::sqrt(dr * dr + dy * dy); if (len < 1e-5f) continue; float nr = -dy / len, ny = dr / len; uint32_t base = uint32_t(b.v.size()); int n = 0;
        auto pt = [&](float ca, float sa, bool foot) { for (int e = 0; e < 2; e++) { const Ring& G = e ? B : A; b.vert({ca * G.r, G.y, foot ? zb : G.zs + sa * G.r}, {ca * nr, ny, sa * nr}, 0, 0, m); } n++; };
        if (jambs) pt(1, 0, true); for (int s = 0; s <= S; s++) { float a = PI * s / S; pt(std::cos(a), std::sin(a), false); } if (jambs) pt(-1, 0, true);
        for (int s = 0; s + 1 < n; s++) { uint32_t o = base + s * 2; for (auto t : {std::array<uint32_t, 3>{o, o + 1, o + 2}, std::array<uint32_t, 3>{o + 2, o + 1, o + 3}}) { vec3 p0 = b.v[t[0]].p, p1 = b.v[t[1]].p, p2 = b.v[t[2]].p, nn = unpackN(b.v[t[0]].n) + unpackN(b.v[t[1]].n) + unpackN(b.v[t[2]].n); if (dot(cross(p1 - p0, p2 - p0), nn) < 0) std::swap(t[1], t[2]); b.i.insert(b.i.end(), {t[0], t[1], t[2]}); } }
    }
}
void halfDisc(MeshBuilder& b, float r, float zs, float y, Mat m, int S) { std::vector<vec3> p; for (int s = 0; s <= S; s++) { float a = PI * s / S; p.push_back({r * std::cos(a), y, zs + r * std::sin(a)}); } b.poly(p, m); }
void prismX(MeshBuilder& b, const std::vector<vec2>& p, float y0, float y1, Mat m) {     // outline (x, z) counter-clockwise from the front, front at y0
    std::vector<vec3> f; for (vec2 q : p) f.push_back({q.x, y0, q.y}); b.poly(f, m); for (size_t k = 0; k < p.size(); k++) { vec2 a = p[k], c = p[(k + 1) % p.size()]; b.quad({c.x, y0, c.y}, {a.x, y0, a.y}, {a.x, y1, a.y}, {c.x, y1, c.y}, m); }
}
const Mat LM = M_LIMESTONE;
// the glass shader picks blinds and lights from a hash of the seed; hardly a window of the hall was lit in the walk, so the seeds are searched: 0 bare, 1 with a blind, never lit
float dim(int k) { auto h11 = [](float p) { p = p * .1031f - std::floor(p * .1031f); p *= p + 33.33f; p *= p + p; return p - std::floor(p); }; float s = .137f + .0173f * float(k); bool blind = k * 7 % 10 < 4; for (int i = 0; i < 60000; i++, s += .01713f) { s -= std::floor(s); float b = h11((s * 911 + 1) * 2.17f), r = h11((s * 911 + 1) * 1.93f); if (r < .35f && (blind ? b < .55f : b > .62f && b < .84f)) break; } return s; }
void pane(World& w) {                                                    // sheet of glass sized by the instance, so that its seed can be chosen
    Proto q; q.name = "bn_pane"; q.nlod = 1; q.dist[0] = 1e9f; q.radius = 1.6f; q.shadow = false; MeshBuilder b; b.quad({-1, 0, -1}, {1, 0, -1}, {1, 0, 1}, {-1, 0, 1}, M_GLASS); const float U[4] = {-1, 1, 1, -1}, V[4] = {-1, -1, 1, 1}; for (int k = 0; k < 4; k++) { b.v[k].p = {0, 0, 0}; b.v[k].u = U[k]; b.v[k].v = V[k]; } q.lod[0].v = b.v; q.lod[0].i = b.i; w.addProto(std::move(q));
    Proto h; h.name = "bn_archglass"; h.nlod = 1; h.dist[0] = 900; h.radius = 3; h.shadow = false; MeshBuilder m; std::vector<vec3> p{{-1.22f, 0, -2.515f}, {1.22f, 0, -2.515f}}; for (int s = 0; s <= 16; s++) { float a = PI * s / 16; p.push_back({1.22f * std::cos(a), 0, 1.295f + 1.22f * std::sin(a)}); } m.poly(p, M_GLASS); for (auto& v : m.v) { v.u = v.v = 0; v.ex[3] = 102; } h.lod[0].v = m.v; h.lod[0].i = m.i; w.addProto(std::move(h));      // the lobby drawn by the glass shader, lamps on
}
void parts(World& w) {
    const float REV = .20f;
    {   // attic: plain opening in the brick, small stone key running up into the architrave
        Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; sash(b, -.64f, .64f, -1.25f, 1.25f, REV - .08f, l); b.tint = ST; if (l < 2) prismX(b, {{-.11f, 1.22f}, {.11f, 1.22f}, {.17f, 2.05f}, {-.17f, 2.05f}}, -.07f, .02f, LM); else b.quad({-.11f, -.05f, 1.22f}, {.11f, -.05f, 1.22f}, {.17f, -.05f, 2.05f}, {-.17f, -.05f, 2.05f}, LM); b.tint = {}; } reg3(w, "bn_attic", P, 35, 110, 1e9f, 2.3f); }
    {   // second floor: flat stone lintel under a moulded cap with eared ends, stone sill
        Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; const float a = .725f, h = 1.575f; sash(b, -a, a, -h, h, REV - .08f, l); b.tint = ST; prismX(b, {{-a - .10f, h}, {a + .10f, h}, {a + .27f, h + .36f}, {-a - .27f, h + .36f}}, -.05f, .02f, LM); b.quad({-a, -.05f, h}, {-a, REV - .08f, h}, {a, REV - .08f, h}, {a, -.05f, h}, LM);
            if (l < 2) { b.box({-a - .32f, -.10f, h + .36f}, {a + .32f, .02f, h + .46f}, LM, NOB); b.box({-a - .38f, -.17f, h + .46f}, {a + .38f, .02f, h + .56f}, LM, NOB); b.tint = STD; b.box({-a - .45f, -.24f, h + .56f}, {a + .45f, .02f, h + .70f}, LM, NOB); } else { b.box({-a - .42f, -.19f, h + .38f}, {a + .42f, .02f, h + .70f}, LM, NOB); }
            b.tint = ST; b.box({-a - .22f, -.12f, -h - .17f}, {a + .22f, REV, -h}, LM, NOB); b.tint = {}; } reg3(w, "bn_second", P, 35, 110, 1e9f, 2.6f); }
    {   // first floor: small, brick head, stone sill
        Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; const float a = .625f, h = .9f; sash(b, -a, a, -h, h, REV - .08f, l); b.tint = ST; b.box({-a - .18f, -.11f, -h - .15f}, {a + .18f, REV, -h}, LM, NOB); b.tint = {}; } reg3(w, "bn_first", P, 35, 110, 1e9f, 1.5f); }
    {   // ground floor: three lights under a transom, blind stone tympanum in a brick arch above
        Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; const float a = 1.05f, h = 1.75f; for (int k = 0; k < 3; k++) { float x0 = -a + 2 * a * k / 3 - (k ? .02f : 0), x1 = -a + 2 * a * (k + 1) / 3 + (k < 2 ? .02f : 0); if (l < 2) { fixedLight(b, x0, x1, -h, h - .95f, REV - .08f, l); fixedLight(b, x0, x1, h - .87f, h, REV - .08f, l); } } if (l == 2) { b.quad({-a, REV - .03f, -h}, {a, REV - .03f, -h}, {a, REV - .03f, h}, {-a, REV - .03f, h}, M_GLASS); b.tint = DK; for (float x : {-a, -a / 3, a / 3, a}) b.quad({x - .05f, REV - .08f, -h}, {x + .05f, REV - .08f, -h}, {x + .05f, REV - .08f, h}, {x - .05f, REV - .08f, h}, M_SASH); }
            b.tint = DK; b.box({-a, REV - .12f, h - .97f}, {a, REV, h - .85f}, M_SASH, NOB | 1 | 2); int S = l == 0 ? 24 : l == 1 ? 14 : 8; b.tint = ST; halfDisc(b, a, h + .12f, -.02f, LM, S); if (l < 2) { b.tint = STD; archLoft(b, {{a, h + .12f, -.02f}, {a, h + .12f, -.05f}, {a - .09f, h + .12f, -.05f}, {a - .12f, h + .12f, -.02f}}, h + .12f, S, LM, false); } b.tint = ST; b.box({-a - .06f, -.07f, h}, {a + .06f, REV - .06f, h + .12f}, LM, NOB); b.box({-a - .12f, -.11f, -h - .18f}, {a + .12f, REV, -h}, LM, NOB); b.tint = {}; } reg3(w, "bn_ground", P, 35, 110, 1e9f, 3.1f); }
    for (int v = 0; v < 2; v++) {   // first floor of the centre: stone frame with crossettes under a pediment; the middle one is carved
        Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; const float a = .61f, h = .87f; b.tint = {}; for (int e = 0; e < 2; e++) sash(b, e ? .04f : -a, e ? a : -.04f, -h, h, REV - .08f, l, .05f); b.tint = DK; b.box({-.06f, REV - .11f, -h}, {.06f, REV, h}, M_SASH, NOB | 16 | 32); b.tint = ST;
            float s = a + .36f, t = h + .34f; for (int e = -1; e <= 1; e += 2) { float x0 = e < 0 ? -s : a, x1 = e < 0 ? -a : s; b.box({x0, -.07f, -h}, {x1, REV - .08f, t}, LM, NOB | 16 | 32); if (l < 2) { float i0 = e < 0 ? -a - .10f : a, i1 = i0 + .10f; b.box({i0, -.11f, -h}, {i1, -.06f, h + .10f}, LM, NOB | 16); float ex = e < 0 ? -s - .08f : s; b.box({ex, -.07f, h - .30f}, {ex + .08f, .02f, t}, LM, NOB); } }
            b.box({-a, -.07f, h}, {a, REV - .08f, t}, LM, NOB | 1 | 2 | 32); if (l < 2) b.box({-a, -.11f, h}, {a, -.06f, h + .10f}, LM, NOB | 1 | 2); b.box({-s - .10f, -.14f, -h - .32f}, {s + .10f, REV, -h - .14f}, LM, NOB); b.box({-s, -.09f, -h - .14f}, {s, REV, -h}, LM, NOB);
            const float pw = s + .16f, z0 = t, zc = t + .13f, za = t + .72f; b.tint = STD; b.box({-pw + .06f, -.12f, z0}, {pw - .06f, .02f, zc - .05f}, LM, NOB); b.box({-pw, -.20f, zc - .05f}, {pw, .02f, zc + .03f}, LM, NOB); b.tint = ST; b.tri({-pw + .1f, -.05f, zc}, {pw - .1f, -.05f, zc}, {0, -.05f, za - .06f}, LM);
            b.tint = STD; float q = .13f; for (int e = -1; e <= 1; e += 2) { vec3 A{e * pw, 0, zc + .02f}, C{0, 0, za}; auto at = [&](vec3 p, float y, float dz) { return vec3{p.x, y, p.z + dz}; }; vec3 a0 = at(A, -.20f, 0), c0 = at(C, -.20f, 0), a1 = at(A, -.20f, q), c1 = at(C, -.20f, q), a2 = at(A, .02f, q), c2 = at(C, .02f, q), a3 = at(A, -.05f, 0), c3 = at(C, -.05f, 0); if (e < 0) { b.quad(a0, c0, c1, a1, LM); b.quad(a1, c1, c2, a2, LM); b.quad(a3, c3, c0, a0, LM); } else { b.quad(c0, a0, a1, c1, LM); b.quad(c1, a1, a2, c2, LM); b.quad(c3, a3, a0, c0, LM); } }
            if (v && l < 2) { b.tint = ST; b.sphere({0, -.07f, zc + .24f}, {.17f, .08f, .20f}, 12, LM); for (int e = -1; e <= 1; e += 2) for (int k = 0; k < 3; k++) b.sphere({e * (.26f + .17f * k), -.06f, zc + .17f - .035f * k}, {.10f, .05f, .09f - .02f * k}, 8, LM); }
            b.tint = {}; } reg3(w, v ? "bn_pediC" : "bn_pedi", P, 35, 110, 1e9f, 2.4f); }
    {   // second floor of the centre: two sash pairs with a broad dark post filling the bay, stone sill across
        Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; const float a = 1.50f, h = 1.45f; sash(b, -a + .10f, -.15f, -h, h, REV, l); sash(b, .15f, a - .10f, -h, h, REV, l); b.tint = DK; b.box({-.16f, REV - .08f, -h}, {.16f, REV + .12f, h}, M_SASH, NOB | 16 | 32); for (int e = -1; e <= 1; e += 2) b.box({e < 0 ? -a : a - .12f, REV - .04f, -h}, {e < 0 ? -a + .12f : a, REV + .12f, h}, M_SASH, NOB | 16 | 32); b.tint = ST; b.box({-a - .16f, -.12f, -h - .17f}, {a + .16f, REV + .1f, -h}, LM, NOB); b.tint = {}; } reg3(w, "bn_pair", P, 35, 110, 1e9f, 2.6f); }
    {   // stone archivolt of the three ground floor arches; z = 0 is the portico floor
        Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; b.tint = ST; const float r = 1.22f, zs = 3.81f; int S = l == 0 ? 28 : l == 1 ? 16 : 10; float R = 1.53f; if (l < 2) archLoft(b, {{R, zs, .02f}, {R, zs, -.10f}, {R - .06f, zs, -.13f}, {R - .10f, zs, -.13f}, {R - .12f, zs, -.08f}, {r + .06f, zs, -.07f}, {r, zs, -.04f}, {r, zs, .40f}}, zs, S, LM, false); else archLoft(b, {{R, zs, .02f}, {R, zs, -.10f}, {r, zs, -.06f}, {r, zs, .40f}}, zs, S, LM, false);
            for (int e = -1; e <= 1; e += 2) { float x0 = e < 0 ? -R : r, x1 = e < 0 ? -r : R; b.box({x0, -.09f, 0}, {x1, .40f, zs}, LM, NOB | 16 | 32); if (l < 2) b.box({x0 - .04f, -.15f, zs - .20f}, {x1 + .04f, .40f, zs}, LM, NOB); b.box({x0 - .05f, -.14f, 0}, {x1 + .05f, .40f, .34f}, LM, NOB | 16); } b.tint = {}; } reg3(w, "bn_archivolt", P, 40, 120, 1e9f, 5.2f); }
    {   // topiary ball on a stem in a square lead planter
        Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; b.tint = {58, 60, 60}; b.box({-.27f, -.27f, 0}, {.27f, .27f, .50f}, M_PAINT, 16); b.box({-.30f, -.30f, .44f}, {.30f, .30f, .52f}, M_PAINT); b.tint = {120, 104, 84}; b.cyl({0, 0, .5f}, {0, 0, .7f}, .035f, .03f, 6, M_BARK_SMOOTH, false); b.tint = {60, 74, 54}; b.sphere({0, 0, 1.0f}, {.47f, .47f, .47f}, l ? 10 : 18, M_HEDGE); b.tint = {}; } reg3(w, "bn_topiary", P, 40, 1e9f, 0, 1.6f, true, true); }
}
// ---- walls ---------------------------------------------------------------------------------
void tag(MeshBuilder& b, size_t v0, float ch, float z0) { float ph = z0 / ch - std::floor(z0 / ch); for (size_t i = v0; i < b.v.size(); i++) { b.v[i].ex[3] = uint8_t(clampf(ch * 100, 1, 255)); b.v[i].ex[1] = uint8_t(ph * 255); } }     // ashlar: course height and phase for the wall shader
struct Fc { Face f; World& w; MeshBuilder& b;
    void in(Tint t = {}) { b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = t; }
    void put(const char* n, float x, float y, float z, float W = 0, float H = 0, Tint t = {}, float seed = -1) { static int n0 = 0; if (seed < 0 && W > 0) seed = dim(n0++); w.put(n, fp(f, x, y, z), f.yaw, W / 2, H / 2, t, 1, seed); }
    void wall(float x0, float x1, float z0, float z1, const std::vector<Opening>& op, float rev, Mat m, Tint t, float y = 0, float ch = 0, float cz = 0) { in(t); size_t v0 = b.v.size(); b.wall(x0, x1, z0, z1, op, rev, m, y); if (ch > 0) tag(b, v0, ch, cz); }
    void box(vec3 a, vec3 c, Mat m, Tint t, int skip = NOB) { in(t); b.box(a, c, m, skip); }
};
Opening op(float x, float z0, float z1, float W, bool arch = false) { Opening o; o.x = x; o.z0 = z0; o.z1 = z1; o.hw = W / 2; o.arch = arch; return o; }
const Mat BM = M_BRICK_HALL;
void wing(Fc& F, float x0, float x1, const std::vector<float>& c, int mid = -1) {     // brick bays between the corner pier and the portico; mid: bay with the balcony door on the ends
    std::vector<Opening> A, B, C, Q; for (size_t k = 0; k < c.size(); k++) { A.push_back(op(c[k], 43.05f, 46.55f, int(k) == mid ? 1.1f : 2.1f)); if (int(k) == mid) { A.back().z0 = 42.5f; A.back().z1 = 45.0f; } B.push_back(int(k) == mid ? op(c[k], 48.25f, 51.2f, 1.1f) : op(c[k], 49.3f, 51.1f, 1.25f)); C.push_back(op(c[k], 52.75f, 55.9f, 1.45f)); Q.push_back(op(c[k], 58.65f, 61.15f, 1.28f)); }
    F.wall(x0, x1, ZG, ZW, {}, 0, LM, ST, -.08f, .5f, ZG); F.box({x0, -.12f, ZW - .02f}, {x1, .02f, ZW + .14f}, LM, ST, NOB | 1 | 2);
    F.wall(x0, x1, ZW, 48.0f, A, .20f, BM, BK); F.wall(x0, x1, 48.0f, 52.0f, B, .20f, BM, BK); F.wall(x0, x1, 52.0f, ZBELT + .1f, C, .20f, BM, BK); F.wall(x0, x1, ZATT - .1f, ZENT + .1f, Q, .20f, BM, BK);
    for (size_t k = 0; k < c.size(); k++) { F.put("bn_attic", c[k], 0, 59.90f, 1.28f, 2.5f); F.put("bn_second", c[k], 0, 54.325f, 1.45f, 3.15f);
        if (int(k) != mid) { F.put("bn_first", c[k], 0, 50.2f, 1.25f, 1.8f); F.put("bn_ground", c[k], 0, 44.80f, 2.1f, 3.5f); if (F.w.proto("bn_key") >= 0) F.put("bn_key", c[k], 0, 48.1f); continue; }
        MeshBuilder& b = F.b; float x = c[k]; F.in(); sash(b, x - .55f, x + .55f, 48.25f, 51.2f, .12f, 1); b.quad({x - .55f, .18f, 42.5f}, {x + .55f, .18f, 42.5f}, {x + .55f, .18f, 45.f}, {x - .55f, .18f, 45.f}, M_DARK);
        b.tint = ST; for (int e = -1; e <= 1; e += 2) b.box({e < 0 ? x - .87f : x + .55f, -.09f, 48.1f}, {e < 0 ? x - .55f : x + .87f, .12f, 51.5f}, LM, NOB); b.box({x - .55f, -.09f, 51.2f}, {x + .55f, .12f, 51.5f}, LM, NOB | 1 | 2); b.box({x - .97f, -.20f, 51.5f}, {x + .97f, .02f, 51.68f}, LM, NOB);
        for (int e = -1; e <= 1; e += 2) { std::vector<vec3> t; for (int s = 0; s <= 10; s++) { float a = PI * 1.9f * s / 10, r = .24f - .015f * s; t.push_back({x + e * (.34f + r * std::cos(a) * .9f), -.10f, 51.92f + r * std::sin(a)}); } b.tube(t, .055f, 5, LM); } b.sphere({x, -.10f, 51.95f}, {.13f, .09f, .22f}, 10, LM);      // broken scroll pediment
        b.tint = STD; b.box({x - 1.25f, -.95f, 48.0f}, {x + 1.25f, .02f, 48.2f}, LM, NOB); for (float q : {-.95f, .95f}) b.poly({{x + q - .09f, 0, 47.3f}, {x + q - .09f, -.75f, 48.0f}, {x + q - .09f, 0, 48.0f}}, LM), b.poly({{x + q + .09f, 0, 48.0f}, {x + q + .09f, -.75f, 48.0f}, {x + q + .09f, 0, 47.3f}}, LM), b.quad({x + q - .09f, 0, 47.3f}, {x + q + .09f, 0, 47.3f}, {x + q + .09f, -.75f, 48.0f}, {x + q - .09f, -.75f, 48.0f}, LM);
        b.tint = {}; b.railing({{x - 1.2f, 0, 48.2f}, {x - 1.2f, -.9f, 48.2f}, {x + 1.2f, -.9f, 48.2f}, {x + 1.2f, 0, 48.2f}}, .95f, M_IRON, 1.2f, 10); }
}
void centre(Fc& F, float xc) {                                           // three bays behind the columns, platform and steps, portico
    MeshBuilder& b = F.b; World& w = F.w; const float H = 7.95f; auto X = [&](float o) { return xc + o; }; std::vector<Opening> A, B, C; const float bo[3] = {-4.92f, 0, 4.92f};
    for (float o : bo) { A.push_back(op(X(o), ZP, 47.73f, 2.44f, true)); B.push_back(op(X(o), 49.4f, 51.14f, 1.22f)); C.push_back(op(X(o), 52.87f, 55.77f, 3.0f)); }
    F.wall(X(-H), X(H), ZP - .1f, 48.7f, A, .40f, BM, BK); F.wall(X(-H), X(H), 48.7f, 52.5f, B, .20f, BM, BK); F.wall(X(-H), X(H), 52.5f, 56.2f, C, .32f, BM, BK); std::vector<Opening> Q; for (float o : bo) Q.push_back(op(X(o), 58.65f, 61.15f, 1.28f)); F.wall(X(-H), X(H), ZATT - .1f, ZENT + .1f, Q, .20f, BM, BK);
    for (int k = 0; k < 3; k++) { float x = X(bo[k]); F.put("bn_archivolt", x, 0, ZP); F.put(k == 1 ? "bn_pediC" : "bn_pedi", x, 0, 50.27f, 1.22f, 1.74f); F.put("bn_pair", x, 0, 54.32f, 3.0f, 2.9f); F.put("bn_attic", x, 0, 59.90f, 1.28f, 2.5f); if (w.proto("bn_key") >= 0) F.put("bn_key", x, 0, 48.52f);
        // lit hall behind dark bars: a thick bar at the springing, one below it, two uprights and a leaf pair in the middle bay
        const float r = 1.22f, zs = ZP + 3.81f, y = .30f; F.in(); F.put("bn_archglass", x, y + .06f, ZP + 2.515f, 2 * r, 5.03f);
        b.tint = DK; b.box({x - r, y - .10f, zs - .17f}, {x + r, y + .08f, zs}, M_SASH, NOB | 1 | 2); b.box({x - r, y - .06f, 45.22f}, {x + r, y + .08f, 45.34f}, M_SASH, NOB | 1 | 2); b.box({x - r, y - .06f, ZP}, {x - r + .08f, y + .08f, zs}, M_SASH, NOB | 1 | 16 | 32); b.box({x + r - .08f, y - .06f, ZP}, {x + r, y + .08f, zs}, M_SASH, NOB | 2 | 16 | 32); b.box({x - r, y - .06f, ZP}, {x + r, y + .08f, ZP + .16f}, M_SASH, NOB | 1 | 2 | 16);
        std::vector<vec3> tp; for (int s = 0; s <= 16; s++) { float a = PI * s / 16; tp.push_back({x + (r - .04f) * std::cos(a), y, zs + (r - .04f) * std::sin(a)}); } b.tube(tp, .05f, 4, M_SASH);
        for (float u : {-.42f, .42f}) { b.box({x + u - .035f, y - .04f, zs}, {x + u + .035f, y + .07f, zs + std::sqrt(r * r - u * u)}, M_SASH, NOB | 16 | 32); b.box({x + u - .035f, y - .04f, 45.34f}, {x + u + .035f, y + .07f, zs - .17f}, M_SASH, NOB | 16 | 32); if (k != 1) b.box({x + u - .04f, y - .04f, ZP}, {x + u + .04f, y + .07f, 45.22f}, M_SASH, NOB | 16 | 32); }
        if (k == 1) { b.tint = {92, 56, 36}; for (int e = -1; e <= 1; e += 2) { float a0 = e < 0 ? x - r + .08f : x + .01f, a1 = e < 0 ? x - .01f : x + r - .08f; for (float q : {a0, a1 - .15f}) b.box({q, y - .04f, ZP}, {q + .15f, y + .04f, 45.22f}, M_WOOD, NOB | 16 | 32); b.box({a0, y - .04f, ZP}, {a1, y + .04f, ZP + .32f}, M_WOOD, NOB | 1 | 2 | 16); b.box({a0, y - .04f, 45.05f}, {a1, y + .04f, 45.22f}, M_WOOD, NOB | 1 | 2 | 32); b.box({a0, y - .04f, 43.62f}, {a1, y + .04f, 43.76f}, M_WOOD, NOB | 1 | 2); } }
        light(w, fp(F.f, x, -.7f, 45.6f), WARM, 300, 5.f); }
    for (float o : COL) { float x = X(o); F.box({x - .56f, -.16f, ZP}, {x + .56f, .02f, 54.5f}, LM, PS, NOB | 16 | 32); F.box({x - .66f, -.22f, ZP}, {x + .66f, .02f, 43.3f}, LM, PS, NOB | 16); F.box({x - .62f, -.22f, 54.5f}, {x + .62f, .02f, 54.62f}, LM, PS); F.box({x - .58f, -.18f, 54.62f}, {x + .58f, .02f, 55.5f}, LM, PSD); F.box({x - .68f, -.27f, 55.5f}, {x + .68f, .02f, 55.8f}, LM, PS); }      // responds
    // platform and six steps
    const float yc = -1.65f, yp = -2.75f, hw = 9.1f; F.box({X(-hw), yp, ZG}, {X(hw), .3f, ZP}, M_GRANITE, {236, 232, 226}, NOB | 16); for (int k = 1; k < 6; k++) F.box({X(-hw), yp - .33f * k, ZG}, {X(hw), yp - .33f * (k - 1), ZP - .15f * k}, M_GRANITE, {236, 232, 226}, NOB | 16);
    for (float o : COL) { F.put("col_corinthian_barnard", X(o), yc, ZP, 0, 0, PS); if (o != 0) F.put("bn_topiary", X(o) + (o < 0 ? .55f : -.0f) + (o < -5 ? .1f : 0), -3.02f + .3f, ZP); }
    // entablature of the portico: two fasciae, letter frieze, brackets under a deep cornice that has gone brown
    const float yf = yc - .55f; Path e = facePath(F.f, {{X(-H), .1f}, {X(-H), yf}, {X(H), yf}, {X(H), .1f}}); b.frame({0, 0, 0}); b.tint = PS; b.sweep(e.p, false, {{-.02f, 0}, {.0f, 0}, {.0f, .24f}, {.04f, .25f}, {.04f, .48f}, {.08f, .51f}, {.11f, .58f}, {.02f, .60f}, {.02f, 1.34f}, {.06f, 1.36f}}, 55.73f, LM);
    b.tint = TAN; b.sweep(e.p, false, {{.06f, 1.36f}, {.10f, 1.44f}, {.14f, 1.52f}, {.14f, 1.92f}, {.74f, 1.96f}, {.74f, 2.24f}, {.78f, 2.28f}, {.82f, 2.40f}, {.90f, 2.62f}, {.90f, 2.72f}, {.82f, 2.77f}}, 55.73f, LM);
    F.in(TAN); for (float x = X(-H) + .1f; x < X(H) + .05f; x += (2 * H - .2f) / 21) b.box({x - .12f, yf - .66f, 57.30f}, {x + .12f, yf - .1f, 57.66f}, LM, NOB | 32); for (float s : {-1.f, 1.f}) for (float y = yf + .35f; y < -.2f; y += .72f) { float a = X(s * H), c = a + s * .66f; b.box({std::min(a, c), y - .12f, 57.30f}, {std::max(a, c), y + .12f, 57.66f}, LM, 32); }
    F.in(PSD); b.quad({X(-H), yf, 55.74f}, {X(-H), .1f, 55.74f}, {X(H), .1f, 55.74f}, {X(H), yf, 55.74f}, LM);       // soffit
    F.in(PS); for (float o : COL) b.box({X(o) - .5f, yf + .02f, 55.5f}, {X(o) + .5f, .1f, 55.76f}, LM, NOB | 32); F.in({150, 146, 138}); b.quad({X(-H) - .84f, yf - .84f, ZATT}, {X(H) + .84f, yf - .84f, ZATT}, {X(H) + .84f, .05f, ZATT + .12f}, {X(-H) - .84f, .05f, ZATT + .12f}, M_COPPER);
    if (w.proto("bn_text") >= 0) w.put("bn_text", fp(F.f, xc, yf - .015f, 56.70f), F.f.yaw, 0, 0, {128, 122, 114});
    for (float o : {-4.92f, 0.f, 4.92f}) light(w, fp(F.f, X(o), -1.2f, 54.6f), WARM, 300, 5.f);      // floodlit soffit
}
void corner(World& w, float cx, float cy, float sx, float sy) {          // limestone pier round a corner; sx, sy point into the building
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); auto bx = [&](float o, float ln, float z0, float z1, Tint t, int sk, float ch) { vec2 a{cx - sx * o, cy - sy * o}, d{cx + sx * ln, cy + sy * ln}; b.tint = t; size_t v0 = b.v.size(); b.box({std::min(a.x, d.x), std::min(a.y, d.y), z0}, {std::max(a.x, d.x), std::max(a.y, d.y), z1}, LM, sk); if (ch > 0) tag(b, v0, ch, z0); };
    bx(.12f, 1.48f, ZW, ZBELT + .1f, ST, 16 | 32, .45f); bx(.12f, 1.48f, ZATT - .1f, ZENT + .1f, ST, 16 | 32, .45f); bx(.18f, 1.54f, ZG, ZW + .1f, ST, 16, .5f); b.tint = {};
}
void hall(World& w) {
    Building* B = hero(w, 1082351); if (!B) return; B->hero = true; parts(w);
    // the back wing keeps the survey's outline; brick with a stone band, not seen in the walk
    dress(w, *B, [&](const WallFace& f, FacadeSpec& S) { S.seedBase = 1351; vec2 d{std::cos(f.f.yaw), std::sin(f.f.yaw)}; float mx = f.f.o.x + d.x * f.f.len / 2, len = f.f.len, H = f.z1; if (mx > X0 - .4f && f.z0 < 60) { S.seedBase = -1; return true; } S.sash = SASHD; S.ct = LS; if (len < 3 || H - f.z0 < 5) { S.rows = levels(f.z0, {{H, R(BM, BK)}}); return true; } S.bay = 3.6f; S.margin = 1.2f; std::vector<std::pair<float, Row>> lv; if (f.z0 < 41.5f) lv.push_back({42.2f, R(LM, LS)}); for (float s : {43.6f, 49.2f, 53.0f, 58.8f}) if (s + 2.4f < H) lv.push_back({s == 43.6f ? 48.f : s == 49.2f ? 52.f : s == 53.f ? 57.4f : 62.f, R(BM, BK, "win_dh", 1.3f, s == 49.2f ? 1.9f : 2.5f, s, "tr_sill")}); lv.push_back({H, R(BM, BK)}); S.rows = levels(f.z0, lv); return true; }, BM, BK, M_ROOFTAR, W0);
    MeshBuilder& b = w.st; const float cw = 1.40f;
    { Fc F{{{X1, Y0, 0}, PI / 2, L}, w, b}; float c = YC - Y0; std::vector<float> l, r; for (int k = 0; k < 4; k++) l.push_back(c + BAY[k]), r.push_back(c + BAY[k + 7]); wing(F, cw, c - 7.95f, l); wing(F, c + 7.95f, L - cw, r); centre(F, c); }
    const float s = 4.45f, m = D / 2; { Fc F{{{X1, Y1, 0}, PI, D}, w, b}; wing(F, cw, D - cw, {m - s, m, m + s}, 1); } { Fc F{{{X0, Y0, 0}, 0, D}, w, b}; wing(F, cw, D - cw, {m - s, m, m + s}, 1); }
    { Fc F{{{X0, Y1, 0}, -PI / 2, L}, w, b}; wing(F, cw, 7.2f, {3.2f}); wing(F, L - 7.3f, L - cw, {L - 3.2f}); }
    for (int e = 0; e < 4; e++) corner(w, e & 1 ? X1 : X0, e & 2 ? Y1 : Y0, e & 1 ? -1.f : 1.f, e & 2 ? -1.f : 1.f);
    Path p = rectPath(X0 - .08f, Y0 - .08f, X1 + .08f, Y1 + .08f); b.frame({0, 0, 0}); b.tint = ST; b.sweep(p.p, true, {{-.1f, 0}, {.07f, 0}, {.07f, .24f}, {.10f, .26f}, {.10f, .50f}, {.15f, .56f}}, ZBELT, LM); b.tint = STD; b.sweep(p.p, true, {{.15f, .56f}, {.26f, .66f}, {.36f, .72f}, {.36f, .86f}, {.41f, .94f}, {.41f, 1.0f}, {-.1f, 1.10f}}, ZBELT, LM);
    b.tint = ST; b.sweep(p.p, true, {{-.1f, 0}, {.05f, 0}, {.05f, .17f}, {.09f, .19f}, {.09f, .36f}, {.14f, .42f}, {.14f, .80f}}, ZENT, LM); b.tint = STD; b.sweep(p.p, true, {{.14f, .80f}, {.42f, .82f}, {.46f, .90f}, {.50f, 1.0f}, {.78f, 1.02f}, {.78f, 1.22f}, {.82f, 1.26f}}, ZENT, LM);
    for (int k = 0; k < 4; k++) { vec2 a = p.p[size_t(k)], c = p.p[size_t(k + 1) % 4], d = normalize(c - a); float len = length(c - a), yaw = std::atan2(d.y, d.x); if (std::fabs(yaw + PI / 2) < .1f) continue; int n = int(len / .235f); b.frame({a.x, a.y, 0}, yaw); b.tint = ST; for (int i = 0; i <= n; i++) { float x = mixf(.08f, len - .08f, float(i) / n); b.box({x - .075f, -.36f, ZENT + .50f}, {x + .075f, -.13f, ZENT + .80f}, LM, NOB | 32); } }
    b.frame({0, 0, 0}); b.tint = CU; b.sweep(p.p, true, {{.80f, 1.24f}, {.84f, 1.28f}, {.85f, 1.46f}, {.89f, 1.56f}, {.89f, 1.92f}, {.94f, 2.0f}, {.98f, 2.12f}, {.98f, 2.25f}, {.60f, 2.25f}, {.60f, 1.7f}, {-.1f, 1.6f}}, ZENT, M_COPPER); b.tint = {};
    for (int k = 0; k < 4; k++) { vec2 a = p.p[size_t(k)], c = p.p[size_t(k + 1) % 4], d = normalize(c - a), o{d.y, -d.x}; float yaw = std::atan2(d.y, d.x); a = a - d * .90f; c = c + d * .90f; int n = std::max(1, int(length(c - a) / 4.75f + .5f)); for (int i = 0; i <= n; i++) { vec2 q = a + (c - a) * (float(i) / n) + o * .90f; w.put("antefix_copper", {q.x, q.y, 64.12f}, yaw, 0, 0, CU, 1.55f); } }
}
}
// ---- main gate, fence, booth ---------------------------------------------------------------
namespace {
const float FX = -164.5f, GY = .43f;                                     // fence line; middle of the gate
const Tint GS{190, 184, 180}, GSD{170, 164, 160}, JT{92, 88, 88};                        // pale pink-grey stone of the piers
void solid(World& w, float x0, float y0, float x1, float y1, float z0, float z1) {     // collision box without a drawn surface
    vec3 c[4] = {{x0, y0, z0}, {x1, y0, z0}, {x1, y1, z0}, {x0, y1, z0}}, U{0, 0, z1 - z0}; for (int k = 0; k < 4; k++) { vec3 a = c[k], b = c[(k + 1) & 3]; for (vec3 q : {a, b, b + U, a, b + U, a + U}) w.colTri.push_back(q); }
}
void fenceParts(World& w) {
    {   // .99 m of iron fence, six round pickets with collars and spear heads; z = 0 is the top of the stone kerb, y = 0 the middle
        Part P; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; const float H = 2.71f, W = .99f; for (int k = 0; k < 6; k++) { float x = -W / 2 + W * (k + .5f) / 6; if (l == 2) { b.quad({x - .018f, 0, 0}, {x + .018f, 0, 0}, {x + .018f, 0, H + .3f}, {x - .018f, 0, H + .3f}, M_IRON); b.quad({x + .016f, 0, 0}, {x - .016f, 0, 0}, {x - .016f, 0, H + .3f}, {x + .016f, 0, H + .3f}, M_IRON); continue; }
                b.cyl({x, 0, 0}, {x, 0, H + .08f}, .0165f, .0165f, l ? 3 : 6, M_IRON, false); if (l == 0) { b.sphere({x, 0, H + .055f}, {.027f, .027f, .024f}, 7, M_IRON); b.sphere({x, 0, H - .06f}, {.025f, .025f, .022f}, 6, M_IRON); }
                b.lathe(l ? std::vector<vec2>{{.012f, H + .07f}, {.040f, H + .18f}, {0, H + .44f}} : std::vector<vec2>{{.012f, H + .07f}, {.024f, H + .11f}, {.042f, H + .175f}, {.036f, H + .25f}, {.012f, H + .37f}, {0, H + .44f}}, l ? 4 : 7, {x, 0, 0}, M_IRON); }
            for (float z : {.10f, H}) if (l < 2) b.box({-W / 2, -.022f, z - .02f}, {W / 2, .022f, z + .02f}, M_IRON, 1 | 2); else { b.quad({-W / 2, -.01f, z - .025f}, {W / 2, -.01f, z - .025f}, {W / 2, -.01f, z + .025f}, {-W / 2, -.01f, z + .025f}, M_IRON); b.quad({W / 2, .01f, z - .025f}, {-W / 2, .01f, z - .025f}, {-W / 2, .01f, z + .025f}, {W / 2, .01f, z + .025f}, M_IRON); } }
        reg3(w, "bn_fence", P, 14, 45, 400, 1.7f); }
}
float fz(World& w, float y) { return w.groundZ(-163.3f, y); }
void run(World& w, float a, float c, bool stone) {                       // kerb wall and pickets from a to c along the street
    MeshBuilder& b = w.st; int n = std::max(1, int((c - a) / .99f + .5f)); const float h = stone ? .50f : .10f; b.frame({0, 0, 0}); int m = std::max(1, int((c - a) / 4 + .5f)); Mat mt = stone ? LM : M_BRICK_RED;
    for (int k = 0; k < m; k++) { float y0 = mixf(a, c, float(k) / m), y1 = mixf(a, c, float(k + 1) / m), z = std::min(fz(w, y0), fz(w, y1)), zt = (fz(w, a) + (fz(w, c) - fz(w, a)) * (k + .5f) / m) + h; b.tint = stone ? GS : Tint{225, 215, 215}; b.box({FX - .20f, y0, z - .3f}, {FX + .20f, y1, zt}, mt, 16); if (stone) { b.box({FX - .26f, y0, zt}, {FX + .26f, y1, zt + .06f}, mt); b.quad({FX + .26f, y0, zt + .06f}, {FX + .26f, y1, zt + .06f}, {FX + .14f, y1, zt + .18f}, {FX + .14f, y0, zt + .18f}, mt); b.quad({FX - .26f, y1, zt + .06f}, {FX - .26f, y0, zt + .06f}, {FX - .14f, y0, zt + .18f}, {FX - .14f, y1, zt + .18f}, mt); b.quad({FX + .14f, y0, zt + .18f}, {FX + .14f, y1, zt + .18f}, {FX - .14f, y1, zt + .18f}, {FX - .14f, y0, zt + .18f}, mt); } } b.tint = {};
    for (int k = 0; k < n; k++) { float y = mixf(a, c, (k + .5f) / n), z = mixf(fz(w, a), fz(w, c), (k + .5f) / n) + h + (stone ? .18f : 0); w.put("bn_fence", {FX, y, z}, PI / 2, 0, 0, {}, stone ? 1 : .86f); } solid(w, FX - .1f, a, FX + .1f, c, fz(w, (a + c) / 2) - .3f, fz(w, (a + c) / 2) + 3.f);
}
void lamp(World& w, float x, float y, float z, float dir) {              // glass lantern on a scrolled bracket that springs along the fence, with the hanging B
    if (w.proto("bn_lantern") >= 0) w.put("bn_lantern", {x, y, z}, dir > 0 ? PI : 0); light(w, {x + .1f, y + dir * .74f, z + .72f}, WARM, 360, 8);
}
void fencePier(World& w, float y, int lampDir) {                         // square pier of seven courses, moulded cap, ball
    MeshBuilder& b = w.st; float z = fz(w, y); const float r = .38f; b.frame({FX, y, z}); b.tint = GS; b.box({-.52f, -.52f, -.3f}, {.52f, .52f, .52f}, LM, 16 | 32);
    b.sweep({{-r, -r}, {r, -r}, {r, r}, {-r, r}}, true, {{.14f, .52f}, {.14f, .56f}, {.09f, .62f}, {.02f, .70f}, {0, .72f}}, 0, LM); size_t v0 = b.v.size(); for (int k = 0; k < 7; k++) { float a = .72f + k * .433f; b.box({-r, -r, a + (k ? .008f : 0)}, {r, r, a + .425f}, LM, 16 | 32); if (k) { b.tint = STX; b.box({-r + .015f, -r + .015f, a - .01f}, {r - .015f, r - .015f, a + .01f}, LM, 16 | 32); b.tint = GS; } } (void)v0;
    b.sweep({{-r, -r}, {r, -r}, {r, r}, {-r, r}}, true, {{-.02f, 3.745f}, {.02f, 3.75f}, {.03f, 3.80f}, {.03f, 3.83f}, {.09f, 3.90f}, {.115f, 3.95f}, {.115f, 4.02f}, {-.16f, 4.10f}, {-r, 4.10f}}, 0, LM); b.lathe({{.20f, 4.08f}, {.17f, 4.12f}, {.13f, 4.15f}}, 20, {0, 0, 0}, LM); b.sphere({0, 0, 4.40f}, {.28f, .28f, .28f}, 28, LM); b.tint = {}; b.frame({0, 0, 0}); (void)r;
    if (lampDir) lamp(w, FX + .10f, y + lampDir * (r + .005f), z + 2.85f, float(lampDir));
}
void gatePier(World& w, float y, float out, bool plaque) {               // channelled pier with a raised panel to the street and a slimmer attached one on the fence side (out = +1 north)
    MeshBuilder& b = w.st; const float cx = -164.40f, z = 41.50f, r = .64f, ch = .434f; b.tint = GS; b.frame({cx, y, z}); auto sq = [&](float R, float zz, float z1, int sk = 16 | 32) { b.box({-R, -R, zz}, {R, R, z1}, LM, sk); };
    sq(r + .14f, -.3f, .44f); b.sweep({{-r, -r}, {r, -r}, {r, r}, {-r, r}}, true, {{.14f, .44f}, {.13f, .50f}, {.05f, .56f}, {.0f, .60f}}, 0, LM);
    b.tint = JT; sq(r - .035f, .58f, 4.66f); b.tint = GS; for (int k = 0; k < 9; k++) { float a = .60f + k * ch + .022f, c = .60f + (k + 1) * ch - .022f; sq(r, a, c, 0); }
    b.tint = JT; for (int k = 0; k < 9; k++) { float a = .60f + k * ch + .022f, c = .60f + (k + 1) * ch - .022f, u = k % 2 ? .20f : -.26f; for (float t : {u, k % 2 ? -.44f : .40f}) { if (k < 5) b.box({r - .01f, t - .009f, a}, {r + .0015f, t + .009f, c}, LM, 1); b.box({-r - .0015f, t - .009f, a}, {-r + .01f, t + .009f, c}, LM, 2); b.box({t - .009f, -r - .0015f, a}, {t + .009f, -r + .01f, c}, LM, 8); b.box({t - .009f, r - .01f, a}, {t + .009f, r + .0015f, c}, LM, 4); } } b.tint = GS;
    // street face: sunk frame with a smooth raised panel and a block under it
    b.box({r - .05f, -.40f, 3.42f}, {r + .035f, .40f, 4.48f}, LM, 1); b.tint = GSD; b.box({r + .03f, -.31f, 3.50f}, {r + .05f, .31f, 4.40f}, LM, 1); b.tint = GS; b.box({r + .04f, -.25f, 3.56f}, {r + .075f, .25f, 4.34f}, LM, 1); b.box({r - .05f, -.44f, 3.05f}, {r + .06f, .44f, 3.36f}, LM, 1);
    if (w.proto("bn_relief") >= 0) w.put("bn_relief", {cx + r + .072f, y, z + 3.95f}, PI / 2, 0, 0, GS);
    b.sweep({{-r, -r}, {r, -r}, {r, r}, {-r, r}}, true, {{-.03f, 4.50f}, {.03f, 4.50f}, {.03f, 4.58f}, {.05f, 4.62f}, {.05f, 4.86f}, {.08f, 4.88f}, {.10f, 4.95f}, {.17f, 5.02f}, {.17f, 5.12f}, {.21f, 5.18f}, {.21f, 5.25f}, {-.30f, 5.36f}, {-r, 5.36f}}, 0, LM);
    b.box({-.31f, -.31f, 5.33f}, {.31f, .31f, 5.42f}, LM, 16); b.box({-.25f, -.25f, 5.42f}, {.25f, .25f, 5.52f}, LM, 16); if (w.proto("bn_pine") >= 0) w.put("bn_pine", {cx, y, z + 5.50f}, 0, 0, 0, GS); else b.sphere({0, 0, 5.85f}, {.22f, .22f, .36f}, 16, LM);
    // attached pier
    const float o0 = out > 0 ? r - .02f : -r - .80f, o1 = out > 0 ? r + .80f : -r + .02f, s = .47f; b.box({-s - .10f, o0, -.3f}, {s + .10f, o1 + (out > 0 ? .10f : 0), .44f}, LM, 16); if (out < 0) b.box({-s - .10f, o0 - .10f, -.3f}, {s + .10f, o0, .44f}, LM, 16);
    b.tint = JT; b.box({-s + .03f, o0 + (out < 0 ? .03f : 0), .4f}, {s - .03f, o1 - (out > 0 ? .03f : 0), 4.0f}, LM, 16 | 32); b.tint = GS; for (int k = 0; k < 8; k++) b.box({-s, o0, .60f + k * ch - .16f * (k == 0) + .022f}, {s, o1, .60f + (k + 1) * ch - .022f}, LM);
    b.box({-s - .05f, o0 - (out < 0 ? .05f : 0), 4.05f}, {s + .05f, o1 + (out > 0 ? .05f : 0), 4.18f}, LM); b.box({-s - .12f, o0 - (out < 0 ? .12f : 0), 4.18f}, {s + .12f, o1 + (out > 0 ? .12f : 0), 4.32f}, LM); b.box({-s - .02f, o0, 4.32f}, {s + .02f, o1, 4.40f}, LM, 16);
    if (plaque) { b.tint = {200, 170, 120}; b.box({r - .02f, -.24f, 1.75f}, {r + .025f, .24f, 2.35f}, M_BRONZE, 1); } b.tint = {}; b.frame({0, 0, 0});
    lamp(w, -164.05f, y + out * (r + .79f), z + 2.88f, out);
}
void booth(World& w) {                                                   // guard booth on the pavement in front of the north side gate
    MeshBuilder& b = w.st; const float x0 = -163.98f, x1 = -162.66f, y0 = 2.62f, y1 = 4.97f, z = w.groundZ(-162.4f, 3.8f), e = z + 2.42f; const Tint N{26, 27, 28}, F{38, 39, 40}; b.frame({0, 0, 0});
    b.tint = {190, 188, 182}; b.box({x0 - .1f, y0 - .1f, z - .2f}, {x1 + .1f, y1 + .1f, z + .10f}, M_CONCRETE, 16); b.tint = N; b.box({x0 + .03f, y0 + .03f, z + .1f}, {x1 - .03f, y1 - .03f, e}, M_PAINT, 16 | 32);
    for (float x : {x0, x1 - .10f}) for (float y : {y0, y1 - .10f}) { b.tint = F; b.box({x, y, z + .1f}, {x + .10f, y + .10f, e}, M_PAINT, 16 | 32); } b.tint = F; for (float h : {.10f, 1.02f, 2.22f}) b.box({x0 + .01f, y0 + .01f, z + h}, {x1 - .01f, y1 - .01f, z + h + (h > 2 ? .20f : .10f)}, M_PAINT, 16 | 32);
    // glazing on the street and the two ends, door at the south end of the street side
    const float g0 = z + 1.20f, g1 = z + 2.12f, gm = (g0 + g1) / 2, gh = (g1 - g0) / 2; auto glass = [&](float x, float y, float yaw, float hw, float zc, float hh, int k) { w.put("bn_pane", {x, y, zc}, yaw, hw, hh, {}, 1, dim(k * 10 + 2)); };
    glass((x0 + x1) / 2, y0 + .012f, 0, .46f, gm, gh, 2); glass((x0 + x1) / 2, y1 - .012f, PI, .46f, gm, gh, 3); const float w0 = 3.50f, w1 = 4.02f;
    b.tint = F; b.box({x1 - .02f, 4.14f, z + .1f}, {x1 + .012f, 4.25f, e}, M_PAINT, 1 | 16 | 32); b.tint = N; b.box({x1 - .02f, 3.34f, z + .12f}, {x1 + .02f, 4.12f, z + 2.16f}, M_PAINT, 1); glass(x1 + .026f, (w0 + w1) / 2, PI / 2, .25f, gm - .02f, gh - .02f, 4); b.tint = {150, 146, 142}; for (float y : {w0, w1 - .024f}) b.box({x1 + .02f, y, g0}, {x1 + .044f, y + .024f, g1 - .02f}, M_PAINT, 1); for (float q : {g0, gm - .02f, g1 - .044f}) b.box({x1 + .02f, w0, q}, {x1 + .044f, w1, q + .026f}, M_PAINT, 1); for (float y : {4.09f, 4.12f}) b.box({x1 + .012f, y, z + .12f}, {x1 + .03f, y + .010f, z + 2.16f}, M_PAINT, 1); b.tint = {}; b.box({x1 + .02f, 3.38f, z + 1.02f}, {x1 + .06f, 3.43f, z + 1.12f}, M_CHROME, 1);
    auto notice = [&](float a, float c, float d, float e1, Tint t) { b.tint = t; b.quad({x1 + .024f, a, z + d}, {x1 + .024f, c, z + d}, {x1 + .024f, c, z + e1}, {x1 + .024f, a, z + e1}, M_SIGN); }; notice(3.00f, 3.24f, 1.16f, 1.72f, {34, 42, 64}); notice(4.42f, 4.62f, 1.30f, 1.62f, {28, 36, 60}); notice(3.02f, 3.25f, .58f, .90f, {120, 134, 140}); b.tint = {206, 214, 190}; b.quad({x0 + .86f, y0 - .006f, z + 1.32f}, {x0 + 1.12f, y0 - .006f, z + 1.32f}, {x0 + 1.12f, y0 - .006f, z + 1.62f}, {x0 + .86f, y0 - .006f, z + 1.62f}, M_SIGN);
    // hipped metal roof with standing seams
    const float a0 = x0 - .16f, a1 = x1 + .16f, c0 = y0 - .16f, c1 = y1 + .16f, xm = (a0 + a1) / 2, zr = e + .68f, r0 = c0 + .84f, r1 = c1 - .84f; b.tint = {44, 47, 50}; const Mat M = M_CARPAINT; b.box({a0, c0, e - .02f}, {a1, c1, e + .08f}, M_PAINT); const float ze = e + .08f; vec3 A{a0, c0, ze}, B{a1, c0, ze}, C{a1, c1, ze}, Dd{a0, c1, ze}, R0{xm, r0, zr}, R1{xm, r1, zr}; b.quad(B, C, R1, R0, M); b.quad(Dd, A, R0, R1, M); b.tri(A, B, R0, M); b.tri(C, Dd, R1, M);
    auto seam = [&](vec3 p, vec3 q) { b.cyl(p, q, .016f, .016f, 4, M, false); }; seam(A, R0); seam(B, R0); seam(C, R1); seam(Dd, R1); seam(R0, R1); for (int k = 1; k < 7; k++) { float y = mixf(c0, c1, k / 7.f), u = y < r0 ? (y - c0) / (r0 - c0) : y > r1 ? (c1 - y) / (c1 - r1) : 1; for (int s = 0; s < 2; s++) seam({s ? a1 : a0, y, ze}, {mixf(s ? a1 : a0, xm, u), y, mixf(ze, zr, u)}); } for (int s = 0; s < 2; s++) seam({xm, s ? c1 : c0, ze}, {xm, s ? r1 : r0, zr}); b.tint = {};
}
void gate(World& w) {
    const float z = w.groundZ(-164.3f, GY); gatePier(w, 5.70f, 1, false); gatePier(w, -4.84f, -1, true); booth(w);
    if (w.proto("bn_gate") >= 0) w.put("bn_gate", {-164.45f, GY, z}, PI / 2); if (w.proto("bn_leaf") >= 0) { w.put("bn_leaf", {-164.45f, GY - 2.13f, z}, PI / 2); w.put("bn_leaf", {-164.45f, GY + 2.13f, z}, PI / 2 + PI + .62f); } if (w.proto("bn_side") >= 0) for (float s : {-1.f, 1.f}) w.put("bn_side", {-164.45f, GY + s * 3.35f, z}, PI / 2);
    for (float s : {-1.f, 1.f}) solid(w, -164.5f, s < 0 ? GY - 4.5f : GY + 2.13f, -164.4f, s < 0 ? GY + .02f : GY + 4.5f, z, z + 3); { vec2 h{-164.45f, GY + 2.13f}, d{-std::sin(.62f), -std::cos(.62f)}, t = h + d * 2.1f; vec3 A{h.x, h.y, z}, B{t.x, t.y, z}, U{0, 0, 3}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q); }
    const float ps[3] = {14.4f, 21.9f, 29.4f}; for (int s = -1; s <= 1; s += 2) { auto Y = [&](float y) { return s > 0 ? y : 2 * GY - y; }; float last = s > 0 ? 7.16f : Y(7.10f); for (int k = 0; k < 3; k++) { float y = Y(ps[k]), a = std::min(last, y - s * .38f), c = std::max(last, y - s * .38f); run(w, a, c, true); fencePier(w, y, k == 0 ? s : k == 2 ? -s : 0); last = y + s * .38f; } }
    for (float y = 29.95f; y < 79; y += 9.8f) { float y1 = std::min(79.5f, y + 9.8f), g = fz(w, y); run(w, y, y1, false); MeshBuilder& b = w.st; b.frame({FX, y, g}); b.box({-.05f, -.05f, 0}, {.05f, .05f, 3.0f}, M_IRON, 16); b.frame({0, 0, 0}); }
}
// ---- ground --------------------------------------------------------------------------------
// what the lidar shows, on a coarse grid; rows from south to north, columns from the hall to the fence
const float TX[6] = {-203, -191, -185, -178, -172, -166}, TY[15] = {-34, -20, -8, 4, 10, 16, 22, 28, 34, 40, 46, 58, 70, 82, 94};
const float TZ[15][6] = {{42.0f, 41.9f, 41.9f, 41.9f, 41.9f, 41.5f}, {42.0f, 41.9f, 41.9f, 41.87f, 41.85f, 41.6f}, {42.0f, 42.0f, 41.95f, 41.78f, 41.72f, 41.6f}, {42.0f, 42.0f, 41.95f, 41.77f, 41.68f, 41.6f}, {42.0f, 42.0f, 41.95f, 41.79f, 41.72f, 41.62f}, {42.0f, 42.0f, 42.0f, 41.87f, 41.78f, 41.7f}, {41.9f, 41.95f, 42.0f, 41.85f, 41.73f, 41.72f}, {41.4f, 41.55f, 41.69f, 41.66f, 41.75f, 41.72f}, {41.1f, 41.2f, 41.3f, 41.5f, 41.58f, 41.65f}, {41.0f, 41.2f, 41.22f, 41.28f, 41.32f, 41.58f}, {40.85f, 41.18f, 41.18f, 41.17f, 41.16f, 41.5f}, {40.75f, 41.03f, 40.95f, 41.04f, 41.12f, 41.33f}, {40.65f, 41.0f, 40.9f, 41.08f, 41.10f, 41.12f}, {40.8f, 40.83f, 40.83f, 40.95f, 41.15f, 40.95f}, {40.8f, 40.8f, 40.83f, 40.8f, 40.8f, 40.5f}};
float yardZ(float x, float y) { x = clampf(x, TX[0], TX[5] - .001f); y = clampf(y, TY[0], TY[14] - .001f); int i = 0, j = 0; while (x >= TX[i + 1]) i++; while (y >= TY[j + 1]) j++; float u = (x - TX[i]) / (TX[i + 1] - TX[i]), v = (y - TY[j]) / (TY[j + 1] - TY[j]); return mixf(mixf(TZ[j][i], TZ[j][i + 1], u), mixf(TZ[j + 1][i], TZ[j + 1][i + 1], u), v); }
float streetLift(float x, float y) {                                     // the west half of Broadway is also too low here, most at the gate; fades out over the median
    static const float Y[] = {-78, -74, -62, -50, -38, -26, -14, -2, 10, 22, 34, 46, 58, 70, 84, 96}, V[] = {0, .16f, .47f, .72f, .82f, .86f, .88f, .83f, .78f, .67f, .54f, .32f, .13f, .10f, .08f, 0}; if (y <= Y[0] || y >= Y[15]) return 0; int k = 0; while (y >= Y[k + 1]) k++; float d = mixf(V[k], V[k + 1], (y - Y[k]) / (Y[k + 1] - Y[k]));
    float f = x < -160 ? mixf(1.30f, 1, clampf((x + 164) / 4, 0, 1)) : x < -156 ? mixf(1, .84f, (x + 160) / 4) : x < -147 ? mixf(.84f, .70f, (x + 156) / 9) : .70f * (1 - smoothstep(-147.f, -134.f, x)); return d * f;
}
float lift(const World& w, float x, float y) {
    if (x < -226 || x > -134 || y < -78 || y > 96) return 0; float s = streetLift(std::max(x, -164.f), y); if (x >= -163.6f) return s;
    float in = smoothstep(-36.f, -29.f, y) * (1 - smoothstep(86.f, 95.f, y)) * smoothstep(-226.f, -203.f, x), g = w.groundZ(x, y), yd = mixf(s * smoothstep(-226.f, -180.f, x), yardZ(x, y) - g, in); return mixf(yd, s, smoothstep(-165.6f, -163.6f, x));
}
void cutTris(std::vector<SurfTri>& v, vec2 nr, float c, bool keep = false) {      // split along a line; keep: drop what lies on the positive side
    std::vector<SurfTri> o; for (auto& t : v) { vec3 p[3] = {t.a, t.b, t.c}; float d[3]; int neg = 0, pos = 0; for (int k = 0; k < 3; k++) { d[k] = p[k].x * nr.x + p[k].y * nr.y - c; if (std::fabs(d[k]) < 1e-3f) d[k] = 0; neg += d[k] < 0; pos += d[k] > 0; } if (!pos || (!neg && !keep)) { o.push_back(t); continue; } if (!neg) continue; std::vector<vec3> A, B; for (int k = 0; k < 3; k++) { int q = (k + 1) % 3; if (d[k] <= 0) A.push_back(p[k]); if (d[k] >= 0) B.push_back(p[k]); if (d[k] * d[q] < 0) { vec3 x = mix(p[k], p[q], d[k] / (d[k] - d[q])); A.push_back(x); B.push_back(x); } } for (auto* P : {&A, &B}) { if (keep && P == &B) break; for (size_t k = 2; k < P->size(); k++) o.push_back({(*P)[0], (*P)[k - 1], (*P)[k]}); } } v.swap(o);
}
void lay(World& w, const char* s, const std::vector<vec2>& p, float dz) {      // convex outline, counter-clockwise, draped over the ground in 2 m pieces
    std::vector<SurfTri> q; float x0 = 1e9f, x1 = -1e9f, y0 = 1e9f, y1 = -1e9f; for (vec2 a : p) x0 = std::min(x0, a.x), x1 = std::max(x1, a.x), y0 = std::min(y0, a.y), y1 = std::max(y1, a.y); for (size_t k = 2; k < p.size(); k++) q.push_back({{p[0].x, p[0].y, 0}, {p[k - 1].x, p[k - 1].y, 0}, {p[k].x, p[k].y, 0}});
    for (float x = std::floor(x0 / 2) * 2 + 2; x < x1; x += 2) cutTris(q, {1, 0}, x); for (float y = std::floor(y0 / 2) * 2 + 2; y < y1; y += 2) cutTris(q, {0, 1}, y); for (auto& t : q) for (vec3* v : {&t.a, &t.b, &t.c}) v->z = w.groundZ(v->x, v->y) + dz; auto& g = w.ground[s]; g.insert(g.end(), q.begin(), q.end());
}
Json num(float v) { Json j; j.t = Json::Num; j.n = v; return j; }
}
void barnardGround(World& w) {                                           // called by loadWorld in place of the plain patches it used to lay here
    if (!owned(1082351)) return;
    for (auto& kv : w.ground) { if (kv.first.compare(0, 3, "rp_") == 0) continue; std::vector<SurfTri> o, q; o.reserve(kv.second.size()); for (auto& t : kv.second) { bool in = std::max({t.a.x, t.b.x, t.c.x}) > -226 && std::min({t.a.x, t.b.x, t.c.x}) < -134 && std::max({t.a.y, t.b.y, t.c.y}) > -78 && std::min({t.a.y, t.b.y, t.c.y}) < 96; (in ? q : o).push_back(t); } if (q.empty()) continue;
        while (!q.empty()) { SurfTri s = q.back(); q.pop_back(); vec3 p[3] = {s.a, s.b, s.c}; int m = 0; float L2 = 0; for (int k = 0; k < 3; k++) { vec3 e = p[(k + 1) % 3] - p[k]; float l = e.x * e.x + e.y * e.y; if (l > L2 + 1e-4f) L2 = l, m = k; } if (L2 > 3.2f * 3.2f) { vec3 a = p[m], b = p[(m + 1) % 3], d = p[(m + 2) % 3], h = (a + b) * .5f; q.push_back({a, h, d}); q.push_back({h, b, d}); continue; } for (vec3* v : {&s.a, &s.b, &s.c}) v->z += lift(w, v->x, v->y); o.push_back(s); } kv.second.swap(o); }
    { std::vector<vec3> o; for (size_t k = 0; k + 3 < w.curbFaces.size(); k += 4) { vec3 q[4] = {w.curbFaces[k], w.curbFaces[k + 1], w.curbFaces[k + 2], w.curbFaces[k + 3]}; bool in = q[0].x > -230 && q[0].x < -130 && q[0].y > -110 && q[0].y < 130; int n = in ? std::max(1, int(length(q[1] - q[0]) / 3 + .99f)) : 1; for (int i = 0; i < n; i++) { vec3 e[4] = {mix(q[0], q[1], float(i) / n), mix(q[0], q[1], float(i + 1) / n), mix(q[3], q[2], float(i + 1) / n), mix(q[3], q[2], float(i) / n)}; if (in) for (vec3& v : e) v.z += lift(w, v.x, v.y); o.insert(o.end(), e, e + 4); } } w.curbFaces.swap(o); }
    w.buildGroundIndex();
    lay(w, "lawn", {{-191, 31}, {-166.2f, 31}, {-166.2f, 79}, {-191, 79}}, .05f); lay(w, "lawn", {{-179.6f, 5}, {-168.4f, 5}, {-168.4f, 28}, {-179.6f, 28}}, .05f); lay(w, "ivy", {{-182, -27}, {-168.4f, -27}, {-168.4f, -4}, {-182, -4}}, .05f);
    lay(w, "mulch", {{-168.5f, 5.2f}, {-164.7f, 5.2f}, {-164.7f, 30}, {-168.5f, 30}}, .055f); lay(w, "mulch", {{-168.5f, -28.8f}, {-164.7f, -28.8f}, {-164.7f, -4.3f}, {-168.5f, -4.3f}}, .055f); lay(w, "mulch", {{-168.2f, 30}, {-164.7f, 30}, {-164.7f, 79}, {-168.2f, 79}}, .06f);
    for (float s : {-1.f, 1.f}) { float a = s < 0 ? -22.6f : 10.2f, b = s < 0 ? -9.0f : 23.8f; lay(w, "ivy", {{-186.2f, a}, {-182, a}, {-182, b}, {-186.2f, b}}, .06f); }
    lay(w, "brick", {{-196.5f, 30}, {-191.2f, 30}, {-191.2f, 97}, {-196.5f, 97}}, .06f); lay(w, "brick", {{-191.2f, 28}, {-179.6f, 28}, {-179.6f, 31}, {-191.2f, 31}}, .07f); lay(w, "brick", {{-182, 10.7f}, {-179.6f, 10.7f}, {-179.6f, 28}, {-182, 28}}, .07f);
    lay(w, "brick", {{-186, -10}, {-174.6f, -9.2f}, {-174.6f, 10.7f}, {-186, 10.7f}}, .08f); lay(w, "brick", {{-174.6f, -8.8f}, {-172.8f, -3.4f}, {-172.8f, 5.4f}, {-174.6f, 5.8f}}, .08f); lay(w, "brick", {{-172.8f, -3.4f}, {-164.3f, -4.2f}, {-164.3f, 5.1f}, {-172.8f, 5.4f}}, .08f);
    // trees and evergreens inside the fence, from the frames at 2282, 2316, 2320 and 2338 and the aerial
    auto tree = [&](float x, float y, float dbh, const char* sp) { Tree t; t.p = {x, y, w.groundZ(x, y)}; t.dbh = dbh; t.species = sp; w.trees.push_back(t); }; tree(-167.2f, 12.3f, .74f, "pin oak"); tree(-168.0f, 21.6f, .56f, "pin oak"); tree(-167.1f, -9.3f, .82f, "pin oak"); tree(-169.6f, -18.4f, .46f, "pin oak"); tree(-176.5f, 60, .40f, "northern red oak");
    for (auto& kv : w.feat.o) if (kv.first == "conifers") { auto ever = [&](float x, float y, float h, const char* id) { Json j; j.t = Json::Arr; j.a = {num(x), num(y), num(h)}; if (id) { Json s; s.t = Json::Str; s.s = id; j.a.push_back(s); } kv.second.a.push_back(j); };
        ever(-169.6f, 17.4f, 2.4f, "yew"); if (kv.second.a.size() % 2) ever(-170.8f, 25.4f, 2.2f, "yew"); ever(-177.6f, 32.4f, 10.6f, nullptr); ever(-171.8f, 9.6f, 1.9f, "yew"); ever(-171.4f, 47.4f, 15.0f, nullptr); }
}
namespace {
void build(World& w) { pane(w); hall(w); fenceParts(w); gate(w); }
}
static Own reg({1082351}, build);
namespace {
void shrubs(World& w) {                                                  // dark clipped and loose evergreens behind the fence, along the walk and under the windows
    Rng g(1351); if (w.proto("bush") < 0) return; auto put = [&](float x, float y, float h, uint8_t b) { float sd = g.f(), yaw = g.f() * 6; vec3 p{x, y, w.groundZ(x, y) - .03f}; w.put("bush", p, yaw, 0, 0, {b, uint8_t(b + 6), b}, h / 1.25f, sd); w.put("bush_core", p, yaw, 0, 0, {b, b, b}, h / 1.25f, sd); };
    auto D = [&] { return uint8_t(120 + g.i(70)); }; auto row = [&](float x, float y0, float y1, float step, float h0, float h1, float bare) { for (float y = y0; y < y1; y += step * g.range(.8f, 1.2f)) { bool trunk = false; for (auto& t : w.trees) trunk |= std::fabs(t.p.x - x) < 1 && std::fabs(t.p.y - y) < .75f; if (!trunk && g.f() > bare) put(x + g.range(-.3f, .3f), y, g.range(h0, h1), D()); } };      // loose hedge of low evergreens, taller and thinner north of the last pier
    row(-166.7f, 7.6f, 30.5f, .95f, .60f, 1.15f, .04f); row(-168.3f, 7.8f, 30, 1.5f, .8f, 1.35f, .3f); row(-166.7f, -28.5f, -7.2f, .95f, .60f, 1.15f, .04f); row(-168.3f, -28, -7.6f, 1.5f, .8f, 1.35f, .3f); row(-166.8f, 32, 78, 1.5f, .8f, 1.7f, .12f); row(-168.4f, 33, 60, 2.2f, 1.2f, 2.1f, .3f);
    for (float s : {-1.f, 1.f}) for (float k = 0; k < 12; k += 1.9f) put(-184.5f, YC + s * (11.0f + k), g.range(.8f, 1.15f), D()); for (float y = 12; y < 27; y += 2.6f) put(-178.7f, y, g.range(.6f, .95f), D());
}
}
static Own reg2({}, shrubs, 2);
