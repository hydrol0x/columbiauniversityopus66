// Low Memorial Library (McKim, Mead & White, 1897) from within: the vestibule with Pallas Athena among the signs of the zodiac, the ambulatory, the Rotunda up to its dome, the gallery over the columns and a stair to it.
// After the published descriptions (Landmarks Preservation Commission LP-1118 of 1981 and the nomination of 1987 as quoted by others, WikiCU, Columbia College Today): the Rotunda is an octagon 73 ft across, its plaster dome 105.5 ft above the
// floor and painted the blue of the sky; sixteen columns of green Connemara marble, 29 ft high with base and capital, bases of black Belgian marble, gilt bronze capitals of the Ionic order; four great lunettes; statues of Euripides, Demosthenes,
// Sophocles and Augustus Caesar on the gallery; a floor of red, rust, grey and beige marble in octagons; Istrian marble in halls and steps; twelve signs of the zodiac in bronze round the bust of Athena; Zeus and Apollo beside the door.
// Walls, windows and the door stand where src/b_low.cpp has them. What no text tells is kept in the constants below, to be set right after photographs.
#include "inside_kit.h"
using namespace inside;
namespace {
// ---- levels
const float AF = 50.35f;                 // floor of vestibule and ambulatory, as the porch outside
const float STEPS = 3, SR = .16f;        // the Rotunda lies three steps lower
const float RF = AF - STEPS * SR;        // 49.87
const float COLH = 8.84f;                // 29 ft: columns with base and capital
const float ENTH = 1.75f;                // entablature over them
const float GF = AF + COLH + ENTH;       // 60.94: floor of the gallery
const float ZS = 67.95f;                 // where the great arches spring: foot of the lunettes
const float DOME = RF + 32.16f;          // 105.5 ft over the floor
// ---- plan, from the middle of the Rotunda (0, 0)
const float R0 = 11.13f;                 // half of 73 ft
const float AH = 6.55f, PF = 1.0f;       // half a great arch; the front of a pier beside it
const float C1 = AH + PF;                // corner of the octagon: (C1, R0)
const float OUTW = 16.05f;               // outer wall of the ambulatory, and the foot of the lunettes
const float CUT = 9.2f;                  // its corners are cut from (CUT, OUTW) to (OUTW, CUT)
const float YCOL = R0 + .58f, RCOL = .46f; const float XCOL[4] = {-3.93f, -1.31f, 1.31f, 3.93f};
const float RB = std::sqrt(R0 * R0 + C1 * C1), ZR = ZS + C1;      // the ball the pendentives are cut from; the ring under the dome
const float XC = -.15f, YB = -27.5f, DW = 2.86f, DH = 6.53f;      // the great door (b_low.cpp)
const float VX0 = XC - 4.6f, VX1 = XC + 4.6f, VY0 = -26.9f, VY1 = -17.0f, VH = 10.65f;      // vestibule
const float SX0 = 8.0f, SX1 = 16.2f, SY0 = -26.9f, SY1 = -17.0f, SW = 1.7f;                // stair hall in the south-east corner, breadth of the stair
// ---- stone and metal
const Look WALL = look::ISTRIAN.tint({222, 214, 198}), TRIM = look::ISTRIAN.tint({230, 224, 210}), GREEN = look::CONNEMARA.tint({72, 92, 76}), BLACKM = look::NERO, GILT = look::GILT, CEIL = look::CEILING.tint({226, 220, 206}), PLAST = look::WHITE.tint({224, 217, 202}), BLUE{fin(F_SKYDOME), {112, 142, 176}}, BRZ = look::BRONZE;
const Look FRED = look::ROUGE.args(2, 0), FRUST = look::RUST.args(6, 0).tint({172, 122, 92}), FGREY = look::BARDIGLIO.tint({138, 136, 132}), FBEIGE = look::BOTTICINO.tint({196, 180, 152});
vec2 turn(vec2 p, int q) { for (int k = 0; k < q; k++) p = {-p.y, p.x}; return p; }      // by quarters, anticlockwise
std::vector<vec2> octagon(float r, float c) { return {{-c, -r}, {c, -r}, {r, -c}, {r, c}, {c, r}, {-c, r}, {-r, c}, {-r, -c}}; }
std::vector<vec2> shrunk(float d) { const float t = std::tan(PI / 8); return octagon(R0 - d, C1 - d * t * (R0 / R0)); }
// a bust on its pedestal: what is above the shoulders of a figure that stands on the campus already, in another stone
void bust(Kit& k, vec3 p, float yaw, const char* from, float z0, float size, vec2 mid, const Look& stone, const Look& ped, float ph, const char* name, float wide = 9) {
    const int id = k.model(from, name, [=](Vtx& v) { vec3 q{v.p.x - mid.x, v.p.y - mid.y, v.p.z - z0}; v.ex[3] = 0; if (q.z < 0) q.z = 0, v.ex[3] = 77; const float h = .24f, t = std::min(1.f, q.z / h), most = wide * (.42f + .58f * std::sqrt(1 - (1 - t) * (1 - t))), r = std::hypot(q.x, q.y); if (r > most) q.x *= most / r, q.y *= most / r, v.ex[3] = 77; v.p = q * size; v.mat = uint8_t(stone.m); v.c[0] = stone.t.r; v.c[1] = stone.t.g; v.c[2] = stone.t.b; v.ex[0] = uint8_t(stone.a0); v.ex[1] = 0; return true; }, {12, 1e9f}, {0, 0, 0}, std::string(from) == "alma_mater" ? 1 : 0); k.put(id, p + vec3{0, 0, ph + .16f}, yaw);
    k.frame(p, yaw); k.slab({-.36f, -.36f, 0}, {.36f, .36f, .10f}, ped); k.slab({-.26f, -.26f, .10f}, {.26f, .26f, ph - .08f}, ped, 48); k.frame({0, 0, 0}); k.soft(true); k.frame(p, yaw); const std::vector<vec2> q{{-.26f, -.26f}, {.26f, -.26f}, {.26f, .26f}, {-.26f, .26f}}; const Mat m = k.use(ped); k.sweep(q, true, {{0, 0}, {.08f, 0}, {.08f, .03f}, {.05f, .05f}, {.03f, .09f}, {0, .11f}}, .10f, m); k.sweep(q, true, {{0, 0}, {.03f, .02f}, {.05f, .05f}, {.09f, .06f}, {.09f, .10f}, {0, .10f}}, ph - .18f, m); k.slab({-.35f, -.35f, ph - .08f}, {.35f, .35f, ph}, ped); k.frame(p, 0); k.turned({{.15f, ph}, {.16f, ph + .02f}, {.10f, ph + .06f}, {.09f, ph + .10f}, {.14f, ph + .16f}, {0, ph + .16f}}, {0, 0, 0}, 20, stone); k.soft(false); k.frame({0, 0, 0});
}
void vestibule(Kit& k, int rot) {
    const int me = k.room("Vestibule", {{{VX0, VY0, AF}, {VX1, VY1, AF + VH}}}, {XC, -19.2f, AF + 1.7f}); (void)me; k.entrance({XC, YB}, 0, DW, AF, AF + DH, 2, 2.68f, .22f, -2, 2.62f);
    k.opening({XC, (VY1 - OUTW) / 2 - .0f}, 0, 6.6f, AF, AF + COLH, me, rot, false, WALL);
    for (float s : {-1.f, 1.f}) k.column({XC + s * 1.45f, (VY1 - OUTW) / 2, AF}, COLH, RCOL, 1, look::CONNEMARA.tint({84, 106, 82}), GILT, BLACKM);      // the pair that is Connemara by every account
    WallLook w; w.field = WALL.args(4, 14); w.base = .34f; w.torus = true; w.baseLook = BLACKM; w.crown = 0; k.walls(rect(VX0, VY0, VX1, VY1), AF, AF + VH, w);
    const auto path = k.roomPath(rect(VX0, VY0, VX1, VY1)); const float ez = AF + 7.55f; k.entablature(path, ez + 1.29f, 1.1f, TRIM, WALL);
    for (float s : {-1.f, 1.f}) for (float y : {VY0 + .55f, -23.55f, -20.35f, VY1 - .55f}) k.pilaster({s < 0 ? VX0 : VX1, y}, s * -PI / 2, .72f, .14f, AF, ez + 1.29f, 1, WALL, GILT, BLACKM, 7);
    // the coffered ceiling with gilt flowers
    k.coffers({VX0, VY0}, {VX1, VY1}, AF + VH - .001f, 5, 5, .34f, .30f, CEIL, BLUE.tint({126, 140, 158}), true);
    // floor: white marble with the zodiac round the pedestal
    const vec2 c{XC, (VY0 + VY1) / 2}; std::vector<vec2> ring, in; const float R = 3.15f; for (int e = 0; e < 48; e++) { const float a = e * 2 * PI / 48; ring.push_back({c.x + R * std::cos(a), c.y + R * std::sin(a)}); in.push_back({c.x + .95f * std::cos(a), c.y + .95f * std::sin(a)}); } const auto room = rect(VX0, VY0, VX1, VY1);
    k.border(room, AF, 0, .42f, FGREY); k.border(room, AF, .42f, .52f, BLACKM); k.floor(rect(VX0 + .52f, VY0 + .52f, VX1 - .52f, VY1 - .52f), AF, look::CARRARA.tint({214, 212, 206}).args(0, 6), {ring}); k.border(ring, AF, 0, .10f, BLACKM); k.border(ring, AF, .10f, .34f, FRED); k.border(ring, AF, .34f, .40f, BLACKM);
    for (int e = 0; e < 12; e++) { const float a0 = (e - .5f) * PI / 6, a1 = (e + .5f) * PI / 6; const Look z{fin(F_ZODIAC), {255, 255, 255}, e, 0}; const float am = e * PI / 6; k.skin(4, 2, [&](float u, float t) { const float a = mixf(a0, a1, u), r = mixf(.95f, R - .40f, t); return vec3{c.x + r * std::cos(a), c.y + r * std::sin(a), AF}; }, [&](float u, float t) { const float a = mixf(a0, a1, u) - am, r = mixf(.95f, R - .40f, t); return vec2{r * std::sin(a) * -1.f * -1.f / .62f * .75f, (r * std::cos(a) - 1.92f) * -1.f / .62f * .75f}; }, z, {c.x, c.y, AF + 5}); k.soft(true); k.bent({{c.x + .95f * std::cos(a0), c.y + .95f * std::sin(a0), AF - .004f}, {c.x + (R - .40f) * std::cos(a0), c.y + (R - .40f) * std::sin(a0), AF - .004f}}, .008f, look::BRASS, 6); k.soft(false); }
    k.floor(in, AF + .001f, BLACKM); bust(k, {c.x, c.y, AF}, 0, "alma_mater", 2.93f, .98f, {0, .62f}, look::CARRARA, GREEN, 1.35f, "low_athena", .37f);
    for (float s : {-1.f, 1.f}) bust(k, {XC + s * 3.2f, VY0 + .95f, AF}, PI, s < 0 ? "rp_kossuth" : "hamilton", s < 0 ? 2.0f : 3.32f, 1.9f, {0, 0}, BRZ, FGREY, 1.25f, s < 0 ? "low_zeus" : "low_apollo", .36f);
    k.chandelier({XC, c.y, AF + VH + .3f}, 3.6f, .95f, 12, 30000, BRZ, 1); for (float s : {-1.f, 1.f}) { k.sconce({XC + s * 4.60f, -21.95f, AF + 2.7f}, s * -PI / 2, 1400, BRZ, 1); k.bench({XC + s * 4.2f, -21.95f, AF}, s * -PI / 2, 1.9f, look::OAKDARK, false); }
    k.exitSign({XC, VY0 + .03f, AF + 3.55f}, PI);
}
void rotunda(Kit& k, int rot) {
    k.in(rot);
    // ---- the four arms: colonnade, ambulatory behind it, gallery above, great arch and lunette
    Frame lun; lun.step = 1.2f; lun.bar = .035f; lun.sash = look::PAINTW.tint({196, 194, 188}); lun.casing = TRIM; lun.reveal = PLAST; lun.wide = .30f; lun.sill = false; lun.at = .62f; for (int q = 0; q < 4; q++) { const vec2 at = turn({0, -16.75f}, q); k.window(at, q * PI / 2, 13.04f, ZS, ZS + 6.52f, lun, true, .62f); }
    // the piers: octagon inside, their backs towards the ambulatory
    const float B0 = 12.75f, B1 = 8.15f; for (int q = 0; q < 4; q++) {
        auto T = [&](float x, float y) { return turn({x, y}, q); }; auto V = [&](float x, float y, float z) { const vec2 p = T(x, y); return vec3{p.x, p.y, z}; }; const float yaw = q * PI / 2;      // the arm to the south, turned
        // pier to the left of the arm: from the reveal of the arch round the octagon to the next arm, and its back
        const std::vector<vec2> front{T(AH, -B0), T(AH, -R0), T(C1, -R0), T(R0, -C1), T(R0, -AH), T(B0, -AH)}; std::vector<vec2> f = front; std::reverse(f.begin(), f.end());      // the room on the right hand
        const vec2 mid = (T(C1, -R0) + T(R0, -C1)) * .5f; const float dy = yaw + PI / 4 + PI; DoorLook d; d.leaf = look::OAKDARK; d.casing = TRIM; d.wide = .22f; d.leaves = 2; d.panels = 3; d.transom = .7f; k.door(mid, dy, 1.75f, RF + STEPS * SR, 2.9f, d);
        WallLook w; w.field = WALL.args(4, 13); w.base = .42f; w.torus = true; w.baseLook = BLACKM; k.walls({T(R0, -AH), T(R0, -C1), T(C1, -R0), T(AH, -R0)}, RF, ZS, w, false); std::vector<vec2> a{T(B0, -AH), T(R0, -AH)}, b{T(AH, -R0), T(AH, -B0)}; WallLook w2 = w; k.walls(a, AF, ZS, w2, false); k.walls(b, AF, ZS, w2, false); k.walls({T(AH, -B0), T(B1, -B0), T(B0, -B1), T(B0, -AH)}, AF, AF + COLH + .95f, w2, false);
        k.walls({T(AH, -B0), T(AH, -OUTW)}, GF, ZS, w2, false); k.walls({T(OUTW, -AH), T(B0, -AH)}, GF, ZS, w2, false);
        // steps down into the Rotunda, between the piers
        const vec3 s0 = V(0, -R0 + STEPS * .36f, 0); (void)s0; for (int e = 0; e < int(STEPS); e++) { const float y = -R0 + (STEPS - e) * .36f; const vec3 lo = V(-AH, -R0 - .02f, RF + e * SR), hi = V(AH, y, RF + (e + 1) * SR); k.slab(lo, hi, TRIM.args(4, 18), 16); }
        // columns with their entablature; the soffit of the ambulatory
        for (float x : XCOL) { const vec2 p = T(x, -YCOL); k.column({p.x, p.y, AF}, COLH, RCOL, 1, GREEN, GILT, BLACKM, false, yaw); }
        const float e0 = R0 + .20f, e1 = YCOL + (YCOL - e0); const std::vector<vec2> ef{T(-AH, -e0), T(AH, -e0)}, eb{T(AH, -e1), T(-AH, -e1)}; k.entablature({ef[1], ef[0]}, AF + COLH, ENTH, TRIM, WALL, false); { const Mat m = k.use(TRIM); k.quad(V(-AH, -e0, AF + COLH), V(AH, -e0, AF + COLH), V(AH, -e1, AF + COLH), V(-AH, -e1, AF + COLH), m); } k.walls({eb[1], eb[0]}, AF + COLH, AF + COLH + .95f, [] { WallLook z; z.field = TRIM; z.base = 0; return z; }(), false);
        // gallery: floor, balustrade, back wall with books, the arch above it
        { std::vector<vec2> g{T(-AH, -OUTW), T(AH, -OUTW), T(AH, -e0 + .30f), T(-AH, -e0 + .30f)}; k.floor(g, GF, look::STRIPS.tint({150, 104, 66}).args(0, 70)); k.railing({V(AH, -e0 - .05f, GF), V(-AH, -e0 - .05f, GF)}, 1.0f, 2, TRIM, TRIM); }
        for (float s : {-1.f, 1.f}) { const vec2 p = T(s * 3.55f, -OUTW + .02f); k.bookcase({p.x, p.y, GF}, yaw + PI, 3.6f, 3.1f, look::OAKDARK, .36f); } DoorLook gd; gd.leaf = look::OAKDARK; gd.casing = TRIM; gd.wide = .18f; k.door(T(0, -OUTW), yaw + PI, 1.05f, GF, 2.3f, gd);
        WallLook bw; bw.field = PLAST; bw.base = .2f; bw.baseLook = look::OAKDARK; k.walls({T(AH, -OUTW), T(-AH, -OUTW)}, GF, ZS + 6.9f, bw, false);
        k.coveredArch(T(0, -OUTW), yaw, AH, ZS, OUTW - R0, CEIL, 15, 4, PLAST.tint({206, 200, 190})); k.archivolt(T(0, -R0 - .0f), yaw + PI, AH, ZS, {{0, 0}, {0, .05f}, {.26f, .05f}, {.28f, .09f}, {.56f, .09f}, {.58f, .13f}, {.76f, .13f}, {.80f, .17f}, {.86f, .22f}, {.96f, .24f}, {C1 - AH + .05f, .24f}, {C1 - AH + .05f, -.3f}}, TRIM);
        // impost: the moulding from which arches and pendentives rise
        k.moulding({T(B0, -AH), T(R0, -AH), T(R0, -C1), T(C1, -R0), T(AH, -R0), T(AH, -B0)}, ZS - .62f, prof::cornice(.62f, .40f), TRIM, false); k.moulding({T(OUTW, -AH), T(B0, -AH)}, ZS - .62f, prof::cornice(.62f, .40f), TRIM, false); k.moulding({T(AH, -B0), T(AH, -OUTW)}, ZS - .62f, prof::cornice(.62f, .40f), TRIM, false);
        k.moulding({T(R0, -AH), T(R0, -C1), T(C1, -R0), T(AH, -R0)}, AF + COLH, prof::architrave(.52f), TRIM, false); k.moulding({T(R0, -AH), T(R0, -C1), T(C1, -R0), T(AH, -R0)}, AF + COLH + 1.01f, prof::cornice(.735f, .60f), TRIM, false);
        // a sunk panel over the door of the pier, its letters gilt
        { const vec2 u = normalize(T(R0, -C1) - T(C1, -R0)), n{-u.y, u.x}; const vec2 a2 = mid - u * 1.75f + n * .012f, b2 = mid + u * 1.75f + n * .012f; (void)a2; (void)b2; k.panelled(mid + u * 1.8f + n * .02f, mid - u * 1.8f + n * .02f, 62.1f, 66.6f, 1, 1, WALL, .06f, .34f); }
        // pendentive: a piece of the ball between two arches
        k.skin(44, 14, [&](float u, float t) { const float a = u * PI / 2, m = std::max(std::sin(a), std::cos(a)), r = std::min(RB, R0 / m), lo = ZS + std::sqrt(std::max(0.f, RB * RB - r * r)), z = mixf(lo, ZR, t), q2 = std::sqrt(std::max(0.f, RB * RB - (z - ZS) * (z - ZS))); return V(q2 * std::cos(a), -q2 * std::sin(a), z); }, [&](float u, float t) { return vec2{u * 20, t * 8}; }, PLAST, {0, 0, ZS});
        // a gilt wreath of laurel on it
        { const vec3 o = V(8.72f, -8.72f, 71.55f), n = normalize(vec3{0, 0, ZS} - o), s = normalize(cross(n, {0, 0, 1})), up = cross(s, n); std::vector<vec3> c; for (int e = 0; e <= 28; e++) { const float a = e * 2 * PI / 28; c.push_back(o + s * (.78f * std::cos(a)) + up * (.78f * std::sin(a)) + n * .05f); } k.soft(true); k.bent(c, .06f, GILT, 8); for (int e = 0; e < 56; e++) { const float a = e * 2 * PI / 56; const vec3 d = s * std::cos(a) + up * std::sin(a), t = up * std::cos(a) - s * std::sin(a); const vec3 b2 = o + d * (.78f + (e & 1 ? .05f : -.05f)) + n * .07f; k.skin(2, 3, [&](float u, float v) { const float x = 2 * u - 1; return b2 + (t * (.19f * v) + d * ((e & 1 ? .10f : -.10f) * v) + n * (.05f * std::sin(v * PI))) + d * (x * .045f * std::sin(PI * std::min(1.f, v + .12f))); }, nullptr, GILT, o + n * 9); } k.soft(false); }
        // ambulatory: outer wall with doors, floor, ceiling
        WallLook ow; ow.field = WALL.args(4, 13); ow.base = .34f; ow.torus = true; ow.baseLook = BLACKM; DoorLook od; od.leaf = look::OAKDARK; od.casing = TRIM; od.wide = .20f; od.leaves = 2; od.panels = 3; od.transom = .6f; if (q) { k.door(T(0, -OUTW), yaw + PI, 1.7f, AF, 2.9f, od); for (float s : {-4.4f, 4.4f}) k.door(T(s, -OUTW), yaw + PI, 1.1f, AF, 2.9f, DoorLook{look::OAKDARK, TRIM, .18f, 1, 3, false, .6f, look::BRASS}); } k.door(T((CUT + OUTW) / 2, -(CUT + OUTW) / 2), yaw + PI / 4 + PI, 1.5f, AF, 2.9f, od);
        k.walls({T(OUTW, -CUT), T(CUT, -OUTW), T(-CUT, -OUTW)}, AF, AF + COLH + .95f, ow, false);
        { const float cz = AF + COLH + .95f; const std::vector<vec2> z{T(-AH, -OUTW), T(AH, -OUTW), T(AH, -e1), T(-AH, -e1)}; std::vector<vec2> lo = z; vec2 p0 = z[0], p1 = z[0]; for (auto& p : z) p0 = {std::min(p0.x, p.x), std::min(p0.y, p.y)}, p1 = {std::max(p1.x, p.x), std::max(p1.y, p.y)}; const bool side = q & 1; k.coffers(p0, p1, cz, side ? 3 : 10, side ? 10 : 3, .22f, .26f, CEIL, CEIL.tint({214, 206, 190}), false); k.ceiling({T(AH, -OUTW), T(CUT, -OUTW), T(OUTW, -CUT), T(OUTW, -AH), T(B0, -AH), T(B0, -B1), T(B1, -B0), T(AH, -B0)}, cz, CEIL); }
        k.floor({T(-AH, -OUTW), T(AH, -OUTW), T(AH, -R0), T(-AH, -R0)}, AF, TRIM.args(4, 9)); k.floor({T(AH, -OUTW), T(CUT, -OUTW), T(OUTW, -CUT), T(OUTW, -AH), T(B0, -AH), T(B0, -B1), T(B1, -B0), T(AH, -B0)}, AF, TRIM.args(4, 9)); k.border({T(-AH + .4f, -R0 - 1.5f), T(-AH + .4f, -OUTW + .5f), T(AH - .4f, -OUTW + .5f), T(AH - .4f, -R0 - 1.5f)}, AF + .002f, 0, .16f, FRUST);
        // lamps: a lantern in each bay of the walk, candelabra of bronze at the piers, light hidden behind the ring
        for (float x : {-5.24f, 0.f, 5.24f}) { const vec2 p = T(x, -14.1f); k.globe({p.x, p.y, AF + COLH + .95f}, 3.4f, .24f, 2600, BRZ, WARMC); } { const vec2 p = T(11.1f + 1.45f, -(11.1f + 1.45f)); k.globe({p.x, p.y, AF + COLH + .95f}, 3.4f, .24f, 2600, BRZ, WARMC); }
        for (float s : {-1.f, 1.f}) { const vec2 p = T(s * (C1 + .55f), -(R0 - 1.25f)); k.standard({p.x, p.y, RF}, 3.3f, 6, 5200, BRZ); } for (float s : {-2.6f, 2.6f}) { const vec2 p = T(s, -OUTW + 1.0f); k.light({p.x, p.y, ZS - .3f}, 5200, 1, WARMC, .3f); }
        // benches along the walk
        for (float s : {-2.2f, 2.2f}) if (q) { const vec2 p = T(s, -OUTW + .32f); k.bench({p.x, p.y, AF}, yaw + PI, 1.7f, look::OAKDARK, true); }
    }
    // ---- ring and dome
    { std::vector<vec2> c; for (int e = 0; e < 96; e++) { const float a = -e * 2 * PI / 96; c.push_back({R0 * std::cos(a), R0 * std::sin(a)}); } k.moulding(c, ZR - .30f, {{-.35f, 0}, {.02f, .02f}, {.05f, .08f}, {.10f, .12f}, {.10f, .30f}, {.14f, .32f}, {.14f, .40f}, {-.2f, .41f}}, TRIM); k.moulding(c, ZR + .10f, {{.10f, 0}, {.06f, .02f}, {.06f, .62f}, {.02f, .63f}}, BLUE.tint({150, 150, 146})); k.moulding(c, ZR + .72f, prof::cornice(.62f, .52f), TRIM); k.dentilRow(c, ZR + .82f, .11f, .08f, TRIM); for (int e = 0; e < 48; e++) { const float a = e * 2 * PI / 48 + PI / 48; k.soft(true); const vec3 d{std::cos(a), std::sin(a), 0}; const vec3 o = d * (R0 - .09f) + vec3{0, 0, ZR + .41f}; k.rod(o + d * .05f, o - d * .02f, .16f, GILT, 16); k.ball(o - d * .02f, .07f, GILT, 10); k.soft(false); }
      const float zd = ZR + 1.34f; k.soft(true); k.turned({{R0 - .50f, zd}, {R0 + .02f, zd + .001f}}, {0, 0, 0}, 96, TRIM, 2 * PI, 0); k.soft(false); k.dome({0, 0}, R0 - .06f, zd - .05f, DOME - zd + .05f, BLUE, 96, 22); k.soft(true); k.turned({{0, DOME - .10f}, {.5f, DOME - .11f}, {.62f, DOME - .07f}, {.70f, DOME - .10f}, {.80f, DOME - .02f}}, {0, 0, 0}, 40, GILT, 2 * PI, 0); k.soft(false);
      for (int e = 0; e < 16; e++) { const float a = (e + .5f) * PI / 8; k.light({(R0 - .28f) * std::cos(a), (R0 - .28f) * std::sin(a), zd + .10f}, 7000, 1, {1.f, .90f, .78f}, .22f); } }
    // ---- the floor: octagons of grey, red, rust and beige round a star
    { const float D[] = {0, .55f, .67f, 1.75f, 1.87f, 4.2f, 4.32f, 5.3f, 5.42f}; const Look L[] = {FGREY, BLACKM, FBEIGE, FRED, FRUST, BLACKM, FBEIGE, FRED}; for (int e = 0; e < 8; e++) k.border(shrunk(D[e]), RF, 0, D[e + 1] - D[e], L[e]); const std::vector<vec2> in = shrunk(5.42f); const size_t n = in.size(); for (size_t e = 0; e < n; e++) { const vec2 a = in[e], b = in[(e + 1) % n], m = (a + b) * .5f; for (int s = 0; s < 2; s++) { const vec2 p = s ? m : a, q = s ? b : m; const Mat t = k.use((int(e) * 2 + s) & 1 ? FGREY : FBEIGE); const float f = .26f; k.quad({p.x * f, p.y * f, RF}, {p.x, p.y, RF}, {q.x, q.y, RF}, {q.x * f, q.y * f, RF}, t); k.tri({0, 0, RF}, {p.x * f, p.y * f, RF}, {q.x * f, q.y * f, RF}, k.use((int(e) * 2 + s) & 1 ? BLACKM : FRED)); } } k.soft(true); for (float r : {1.48f, 1.60f}) { std::vector<vec3> c; for (int e = 0; e <= 64; e++) c.push_back({r * std::cos(e * PI / 32), r * std::sin(e * PI / 32), RF - .004f}); k.bent(c, .008f, look::BRASS, 5); } k.soft(false); }
    // ---- statues over the northern columns: Euripides, Demosthenes, Sophocles, Augustus Caesar
    for (int e = 0; e < 4; e++) { const std::string f = "cath_saint" + std::to_string(e & 1 ? 3 : 0); const int id = k.model(f, "low_statue" + std::to_string(e & 1), [](Vtx& v) { v.mat = F_MARBLE; v.c[0] = 226; v.c[1] = 220; v.c[2] = 206; v.ex[0] = 4; v.ex[1] = 0; return true; }, {15, 40, 1e9f}); const vec2 p{XCOL[e], YCOL - .10f}; k.slab({p.x - .42f, p.y - .40f, GF}, {p.x + .42f, p.y + .40f, GF + 1.12f}, TRIM); k.put(id, {p.x, p.y, GF + 1.12f}, 0); }
    // ---- what stands about: the visitors' desk in the walk, chairs for a reading
    k.reception({-3.9f, -13.6f, AF}, PI / 2, 2.6f, look::OAKDARK, look::NERO); k.chair({-5.0f, -13.6f, AF}, PI / 2, 2, {40, 42, 48});
}
void stairs(Kit& k, int rot) {
    const int st = k.room("South-east stair", {{{SX0 - 1.3f, SY0, AF}, {SX1, SY1, AF + 14.2f}}}, {(SX0 + SX1) / 2, (SY0 + SY1) / 2, AF + 5}); const float x0 = SX0 - 1.3f; WallLook w; w.field = PLAST; w.dado = 0; w.base = .24f; w.torus = true; w.baseLook = FGREY; w.crown = .3f; w.crownKind = 1;
    k.opening({7.85f, (SY1 - OUTW) / 2}, 0, 1.5f, AF, AF + 3.0f, st, rot, false, TRIM); const float n = 16, rise = ENTH > 0 ? (GF - AF) / (4 * n) : .165f, run = .30f, L = n * run, tx = SX0 + SW + L + SW; (void)tx;
    Frame f; f.nx = 2; f.ny = 4; f.casing = TRIM; f.reveal = PLAST; f.at = .36f; f.sash = look::PAINTW; k.window({16.75f, -25.30f}, PI / 2, 1.7f, 51.47f, 55.19f, f); k.window({16.75f, -25.30f}, PI / 2, 1.5f, 57.80f, 60.42f, f);
    const int up = k.room("Passage to the gallery", {{{AH + .55f, -OUTW, GF}, {10.6f, -12.9f, GF + 3.6f}}}); k.in(st); k.opening({SX0 + SW / 2, (SY1 - OUTW) / 2}, 0, 1.3f, GF, GF + 2.5f, st, up, false, TRIM); k.in(up); k.opening({AH + .275f, -14.6f}, PI / 2, 1.2f, GF, GF + 2.5f, up, rot, false, TRIM);
    k.in(st); k.walls(rect(x0, SY0, SX1, SY1), AF, AF + 14.2f, w); k.floor(rect(x0, SY0, SX1, SY1), AF, look::TERRAZZO.tint({186, 178, 164}).args(0, 12)); k.ceiling(rect(x0, SY0, SX1, SY1), AF + 14.2f, CEIL);
    StairLook s; s.tread = TRIM; s.riser = TRIM; s.side = PLAST; s.under = PLAST; s.left = 1; s.right = 3; s.rail = look::OAKDARK; const float h = n * rise, a = SX0, b = SX0 + SW, c = b + L, d = c + SW, y3 = SY1 - 1.7f, y2 = y3 - SW, y1 = y2 - L, y0 = y1 - SW; (void)y0;
    // round an open well: south along the west side, east, north, west
    { StairLook s1 = s; s1.right = 1; k.stair({(a + b) / 2, y2, AF}, PI, SW, int(n), rise, run, s1); } k.stair({b, (y0 + y1) / 2, AF + h}, -PI / 2, SW, int(n), rise, run, s); k.stair({(c + d) / 2, y1, AF + 2 * h}, 0, SW, int(n), rise, run, s); k.stair({c, (y2 + y3) / 2, AF + 3 * h}, PI / 2, SW, int(n), rise, run, s);
    auto landing = [&](float X0, float Y0, float X1, float Y1, float z) { k.slab({X0, Y0, z - .24f}, {X1, Y1, z}, TRIM); }; landing(a, y0, b, y1, AF + h); landing(c, y0, d, y1, AF + 2 * h); landing(c, y2, d, y3, AF + 3 * h); landing(a, y2, b, y3, AF + 4 * h); landing(x0, y2 - .0f, a, SY1, GF); landing(a, y3, b + .2f, SY1, GF);
    k.railing({{b - .07f, y2 + .02f, GF}, {a - .0f, y2 + .02f, GF}, {x0, y2 + .02f, GF}}, .95f, 1, look::OAKDARK); k.railing({{b + .16f, SY1, GF}, {b + .16f, y3 + .04f, GF}, {b - .05f, y3 + .04f, GF}}, .95f, 1, look::OAKDARK);
    k.globe({(b + c) / 2, (y1 + y2) / 2, AF + 14.2f}, 4.2f, .22f, 3200, BRZ, WARMC); k.globe({(b + c) / 2, (y1 + y2) / 2, AF + 14.2f}, 9.8f, .22f, 3200, BRZ, WARMC);
    k.in(up); WallLook u; u.field = PLAST; u.base = .18f; u.baseLook = look::OAKDARK; u.crown = .18f; const auto r = rect(AH + .55f, -OUTW, 10.6f, -12.9f); k.walls(r, GF, GF + 3.6f, u); k.floor(r, GF, look::STRIPS.tint({150, 104, 66}).args(0, 70)); k.ceiling(r, GF + 3.6f, CEIL); k.globe({8.8f, -14.4f, GF + 3.6f}, .7f, .15f, 1500, BRZ, WARMC); k.noticeBoard({10.59f, -14.4f, GF + 1.1f}, -PI / 2, 1.5f, 1.0f, 8);
}
void build(Kit& k) { k.lampsByDay = .75f; const int rot = k.room("Rotunda", {{{-R0, -R0, RF}, {R0, R0, DOME}}, {{-OUTW, -OUTW, AF - .5f}, {OUTW, OUTW, ZS + 6.6f}}}, {0, 0, RF + 2.2f}); vestibule(k, rot); stairs(k, rot); rotunda(k, rot); }
Reg reg("low", "Low Memorial Library", build);
}
