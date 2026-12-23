import re
P='src/b_hartley.cpp'; s=open(P).read()
def sub(a,b,n=1):
    global s
    c=s.count(a)
    assert c>=1 and (n==0 or c==n),(c,a[:90]); s=s.replace(a,b)
def between(a,b,new):     # replace from the start of a up to the start of b
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
between('// Hartley Hall and Wallach Hall','#include','''// Hartley Hall and Wallach Hall (formerly Livingston), McKim, Mead & White, 1904-05: twin nine-storey dormitories on
// Van Amringe Quadrangle, joined by a two-storey gateway. The city's survey of the plan puts the main ranges a metre too far west,
// so walls, eaves, slopes, dormers and roof huts follow the 2017 lidar; storeys, bays, mouldings and ornament were measured in the
// walking footage (cameras of 1380, 1402, 1446, 1448, 1524 and 1526 s solved together with the lidar edges, about 5 cm).
// The two lower storeys stand proud of the brick, much on the avenue and little in the court. Wallach repeats Hartley 50.42 m
// further south, so everything is built from one description.
''')
between('const float XW = 98.5f','const Tint ST{','''const float XW = 98.54f, XB = 98.41f, XE = 117.10f, XF = 117.78f, NB = .28f, XM = 105.22f, XL = 98.72f, XG = 98.72f;     // brick of the wing fronts, their stone base, brick and base on the avenue, base at the ends, main range behind the lounge, lounge ends, gateway
const float PL = 40.70f, BLT = 45.46f, BLTH = 1.30f, STO = 48.85f, SB1 = 55.54f, SB2 = 57.74f, SM = 58.84f, ATT = 64.76f, SOF = 66.95f, GUT = 67.68f, RID = 71.45f;   // plinth, main cornice with its blocking course, start of the brick, sill band, head band, moulding, attic, soffit, foot of the roof at the wall line, ridge
''')
between('const Hall HA[2]','\n// ---- prototypes','''const Hall HA[2] = {{1084845, -144.84f, -156.80f, -175.10f, -186.92f, 0, "txt_hartley", 1}, {1082160, -195.26f, -207.22f, -225.52f, -237.34f, -50.42f, "txt_wallach", -1}};
const float YC = -166.0f, YM = -165.90f, YG = -191.12f;                                     // centre of the lounge arcade, of the main range, of the gateway (Hartley)
const float ARH = 7.03f, ARS = 3.95f;                                                       // half length of the arcade front, spacing of its arches
''')
sub('const float AW = 1.10f, AZ0 = 41.60f, AZS = 44.42f; ','const float AW = 1.08f, AZ0 = 40.80f, AZS = 43.77f; ')
sub('const float DZ0 = 40.12f;                                                                   // threshold (lidar: Hartley 40.12, Wallach .22 lower, the walk before them 39.50)','const float DZ0 = 40.06f;                                                                   // threshold (lidar: Hartley 40.08, Wallach .18 lower, the walk before them 39.45)')
sub('b.tint = {}; archFill(b, 0, -h2 + .05f, sp, r - .04f, .015f, M_GLASS, S); Mesh m = take(b);','Mesh m = take(b);')
sub('float g0 = -h2 + 2.30f, t0 = sp - .34f, t1 = sp - .02f;','float g0 = -h2 + 2.33f, t0 = sp - .20f, t1 = sp + .08f;')
# ---- fronts
between('// One street or court front.','std::vector<float> rel(','''// Stone storeys one and two of one front, up to the main cornice
void base(World& w, Face f, float z0, const std::vector<float>& ctr, int bin) {
    f.o.z = z0; FacadeSpec S; S.centers = ctr; S.sash = SW; S.seedBase = bin; Mat L = M_LIMESTONE; S.rows = levels(z0, {{PL, R(L, STD)}, {43.1f, R(L, ST, "win_dh", 1.10f, 1.48f, 40.82f, nullptr, false, .30f)}, {BLT + .4f, R(L, ST, "win_dh", 1.10f, 1.48f, 43.82f, nullptr, false, .30f)}}); facade(w, f, S);
}
// One front above the main cornice: a stone storey, five of brick, a stone attic. ctr: window columns; att: attic windows (x, half width); ql, qr: stone strips at the corners
void front(World& w, Face f, const std::vector<float>& ctr, const std::vector<vec2>& att, int bin, float ql, float qr) {
    const float z0 = 46.25f; f.o.z = z0; FacadeSpec S; S.centers = ctr; if (ctr.empty()) S.bay = 0; S.sash = SW; S.seedBase = bin; const float bw = 1.12f, rb = .13f;
    std::vector<std::pair<float, Row>> lv; Mat L = M_LIMESTONE, B = M_BRICK_HALL; const char* W = "win_dh", *T = "ha_sur";
    lv.push_back({STO, R(L, ST, W, 1.12f, 1.60f, 46.89f, nullptr, false, .30f)});
    lv.push_back({52.2f, R(B, BK, W, bw, 1.93f, 49.77f, T, false, rb)}); lv.push_back({55.2f, R(B, BK, W, bw, 1.88f, 52.80f, T, false, rb)}); lv.push_back({SB2 + .1f, R(B, BK, W, bw, 1.87f, SB1 + .25f, T, false, rb)}); lv.push_back({61.4f, R(B, BK, W, bw, 1.77f, SM + .06f, T, false, rb)}); lv.push_back({ATT, R(B, BK, W, bw, 1.67f, 62.07f, T, false, rb)});
    for (auto& r : lv) r.second.tt = SUR; S.rows = levels(z0, lv); facade(w, f, S);
    { FacadeSpec A; Face g = f; g.o.z = ATT; for (auto& a : att) A.centers.push_back(a.x); if (att.empty()) A.bay = 0; A.sash = SW; A.seedBase = bin + 7; A.rows = levels(ATT, {{SOF + .1f, R(L, ST, "", 1, .88f, 65.42f, nullptr, false, .16f)}}); A.mod = [att](const Face&, int, int k, int, Row& q) { q.ww = att[size_t(k)].y * 2; if (q.ww < .8f) { q.wh = .76f; q.sill += .06f; } }; facade(w, g, A); for (size_t k = 0; k < att.size(); k++) { float ww = att[k].y * 2, wh = ww < .8f ? .76f : .88f, z = (ww < .8f ? 65.48f : 65.42f) + wh / 2; bool small = ww < .56f; w.put("win_fixed", fp(g, att[k].x, .10f, z), g.yaw, ww / 2, wh / 2, SW, 1, small ? DARKS[k % 3] : SHADE[(k * 5 + size_t(bin)) % 4]); } }
    MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); size_t v0 = b.v.size(); b.tint = ST; if (ql > 0) b.box({-.045f, -.045f, STO}, {ql, .02f, ATT}, L, 8 | 1); if (qr > 0) b.box({f.len - qr, -.045f, STO}, {f.len + .045f, .02f, ATT}, L, 8 | 2); ashlarFix(b, v0, .76f);
    float x0 = ql, x1 = f.len - qr; b.tint = SUR; if (x1 - x0 > .5f) { b.box({x0, -.05f, SB1}, {x1, .02f, SB1 + .25f}, L, 8 | 3); b.box({x0, -.045f, SB2}, {x1, .02f, SB2 + .23f}, L, 8 | 3); for (float c : ctr) b.box({c - .56f, -.035f, SB2 + .33f}, {c + .56f, .02f, SM - .30f}, L, 8); }
    b.tint = {}; b.frame({0, 0, 0});
}
''')
# ---- roof
between('void stack(World& w','void roof(World& w','''void skylight(World& w, float x0, float y0, float x1, float y1, float zc, float ze, float zr) {      // glazed hip on a copper curb
    boxW(w, {x0, y0, zc}, {x1, y1, ze}, M_COPPER, {150, 168, 160}, 48); MeshBuilder& b = w.st; b.frame({0, 0, 0}); float xm = (x0 + x1) / 2, d = std::min(x1 - x0, y1 - y0) / 2; vec3 A{x0, y0, ze}, B{x1, y0, ze}, C{x1, y1, ze}, D{x0, y1, ze}, E{xm, y0 + d, zr}, F{xm, y1 - d, zr}; b.tint = {}; b.quad(B, C, F, E, M_GLASS); b.quad(D, A, E, F, M_GLASS); b.tri(A, B, E, M_GLASS); b.tri(C, D, F, M_GLASS);
    b.tint = {150, 168, 160}; for (auto& q : {std::pair<vec3, vec3>{E, F}, {A, E}, {B, E}, {C, F}, {D, F}}) b.cyl(q.first, q.second, .035f, .035f, 5, M_COPPER, false); int n = int((y1 - y0 - 2 * d) / .6f); for (int k = 0; k <= n; k++) { float y = y0 + d + (y1 - y0 - 2 * d) * k / std::max(1, n); b.cyl({x0, y, ze}, {xm, y, zr}, .02f, .02f, 4, M_COPPER, false); b.cyl({x1, y, ze}, {xm, y, zr}, .02f, .02f, 4, M_COPPER, false); } b.tint = {};
}
''')
sub('const float o = OV, xw = XW - o, xe = XE + o, xm = XM - o, yn = h.yN + o, ys = h.yS - o, a = h.yNi - o, c = h.ySi + o,','const float xw = XW, xe = XE, xm = XM, yn = h.yN, ys = h.yS, a = h.yNi, c = h.ySi,')
sub('xh = XW + 6.0f;','xh = XW + 5.95f;')
between('    b.tint = STD; b.sweep(p.p, true, {{0, -.20f}','}\n\n// ---- the lounge in the court','''    b.tint = STD; b.sweep(p.p, true, {{0, -.30f}, {.05f, -.28f}, {.06f, -.05f}, {.16f, 0}, {.84f, .02f}}, SOF, M_LIMESTONE);
    b.tint = {196, 212, 202}; b.sweep(p.p, true, {{.80f, .02f}, {.90f, .02f}, {.90f, .12f}, {.94f, .15f}, {.94f, .30f}, {.98f, .42f}, {1.05f, .56f}, {1.11f, .66f}, {1.11f, .80f}, {1.05f, .84f}, {.98f, .84f}, {.90f, .60f}, {.12f, .58f}, {0, GUT - SOF}}, SOF, M_COPPER); b.tint = {}; crestRow(w, p, SOF + .82f, .42f, .58f, "antefix_copper", {200, 216, 206}, 1.07f);
    // dormers: three on each end, a row on the Amsterdam slope, three over the court, one on each inner wing slope
    float rise = (RID - GUT) / (xe - xr); auto put = [&](float x, float y, int side, float up) { float z = GUT + rise * up - .02f; w.put("ha_dormer", {x, y, z}, side == 0 ? 0 : side == 1 ? PI / 2 : side == 2 ? PI : -PI / 2, 0, 0, {}, 1.1f); }; float dy = h.dy;
    for (float x : {104.7f, 108.0f, 111.2f}) { put(x, yn - 1.15f, 2, 1.15f); put(x, ys + 1.1f, 0, 1.1f); } for (float y : {-150.8f, -158.1f, -162.1f, -165.9f, -169.8f, -173.8f, -180.9f}) put(xe - 1.2f, y + dy, 1, 1.2f); for (float y : {-162.0f, -165.95f, -169.85f}) put(xm + .95f, y + dy, 3, .95f); put(103.9f, a + 1.1f, 0, 1.1f); put(103.9f, c - 1.1f, 2, 1.1f);
    // two glazed skylights along the ridge, small ones on the wings; a tall and a low bulkhead in the angles of the wings, the other way round on Wallach
    for (float y : {-162.1f, -169.6f}) skylight(w, 110.05f, y - 1.95f + dy, 112.25f, y + 1.95f + dy, 70.4f, 71.22f, 71.76f); for (float y : {-150.8f, -181.0f}) skylight(w, 101.05f, y - .85f + dy, 101.95f, y + .85f + dy, 68.8f, 69.95f, 70.26f); for (float y : {-158.3f, -173.1f}) boxW(w, {106.1f, y - .9f + dy, 68}, {106.7f, y + .9f + dy, 69.26f}, M_COPPERDARK, {130, 144, 136});
    const Tint DC{150, 168, 160}, DB{110, 104, 98}; const bool wal = dy != 0; auto hut = [&](float y0, float y1, float z) { boxTop(w, 106.65f, y0 + .35f, 108.95f, y1 - .35f, 69, z, M_COPPERDARK, z > 72 ? DC : DB); };
    if (!wal) { hut(-157.0f, -152.15f, 72.70f); hut(-180.0f, -178.05f, 72.40f); hut(-178.6f, -175.5f, 71.10f); } else { hut(-207.0f, -202.4f, 71.15f); hut(-230.5f, -225.7f, 72.70f); }
    b.tint = {120, 134, 126}; for (vec4 q : {vec4{112.75f, -155.9f, 71.95f, .8f}, vec4{116.35f, -167.4f + (wal ? 2.9f : 0.f), 72.35f, .55f}, vec4{112.4f, -175.8f, 72.33f, .8f}}) { vec3 v{q.x, q.y + dy, q.z - .08f}; float k = q.w; b.lathe({{.40f * k, -3.6f}, {.40f * k, -.40f}, {.56f * k, -.38f}, {.62f * k, -.30f}, {.62f * k, -.12f}, {.50f * k, -.02f}, {.26f * k, .06f}, {0, .08f}}, 14, v, M_COPPER); } b.tint = {};
''')
# ---- lounge
sub('{.03f, -.10f}, {.07f, -.05f}, {.07f, .02f}, {.10f, .045f}, {.13f, .045f}, {.13f, .02f}, {.29f, .02f}, {.30f, .05f}, {.335f, .08f}, {.37f, .09f}, {.40f, .09f}, {.40f, 0}};','{.03f, -.14f}, {.08f, -.08f}, {.09f, -.01f}, {.12f, .035f}, {.155f, .045f}, {.185f, .03f}, {.19f, .012f}, {.35f, .012f}, {.36f, .05f}, {.40f, .085f}, {.45f, .10f}, {.49f, .09f}, {.49f, 0}};')
s=s.replace('half + 3.75f','half + ARS').replace('half - 3.75f','half - ARS')
sub('yc = YC + h.dy, half = 6.55f;','yc = YC + h.dy, half = ARH;'); sub('dz = DZ0 - (h.dy < 0 ? .22f : 0);','dz = DZ0 - (h.dy < 0 ? .18f : 0);')
sub('{43.7f, R(L, LG, W, ww, 1.42f, 41.64f, nullptr, false, .30f)}, {top, R(L, LG, W, ww, 1.34f, 44.55f, nullptr, false, .30f)}','{43.1f, R(L, LG, W, ww, 1.47f, 40.81f, nullptr, false, .30f)}, {top, R(L, LG, W, ww, 1.45f, 43.82f, nullptr, false, .30f)}')
sub('wall(n, {h.yNi - (yc + 7.70f)}, 1.08f); wall(s, {yc - half - (yc - 7.42f)}, 1.08f); wall(faceOf(2, XW, XL, yc + half), {}, 0); wall(faceOf(0, XW, XL, yc - half), {}, 0); wall(faceOf(0, XW, XL, h.yNi), {}, 0); wall(faceOf(2, XW, XL, h.ySi), {}, 0);','wall(n, {h.yNi - (yc + 7.98f)}, 1.08f); wall(s, {yc - half - (yc - 7.98f)}, 1.08f); wall(faceOf(2, XB, XL, yc + half), {}, 0); wall(faceOf(0, XB, XL, yc - half), {}, 0); wall(faceOf(0, XB, XL, h.yNi), {}, 0); wall(faceOf(2, XB, XL, h.ySi), {}, 0);')
i=s.index('    // arcade: the wall is cut a little wider'); j=s.index('    b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = LG;\n    for (int k = 0; k < 3; k++)',i)
s=s[:i]+'''    // arcade: the wall is cut a little wider than the frames, the moulded reveal covers the cut; behind it lies the furnished lounge
    Face f = faceOf(3, yc - half, yc + half, XB); f.o.z = zb; const float cx[3] = {half - ARS, half, half + ARS}; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = LG;
    { size_t v0 = b.v.size(); std::vector<Opening> op; for (int k = 0; k < 3; k++) op.push_back({cx[k], k == 1 ? dz : AZ0, AZS + AW + .03f, AW + .03f, true}); b.wall(0, 2 * half, zb, top, op, .45f, L); ashlarFix(b, v0, .51f); for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[0] = uint8_t(clampf((top - b.v[i].p.z) * (127 / 8.f), 0, 127)); }
'''+s[j:]
sub('vec3 c = fp(f, cx[k], .33f, (zp + AZS + AW) / 2);','vec3 c = fp(f, cx[k], .36f, (zp + AZS + AW) / 2); if (k != 1) { MeshBuilder& g = w.gl; g.frame({f.o.x, f.o.y, 0}, f.yaw); g.tint = {214, 220, 226}; archFill(g, cx[k], AZ0 + .05f, AZS, AW - .04f, .375f, M_GLASS, 16); g.tint = {}; g.frame({0, 0, 0}); }')
sub('for (float x : {half - 5.60f, half - 1.90f, half + 1.90f, half + 5.60f}) { roundel(b, x, 45.62f, .25f); vec3 q = fp(f, x, 0, 43.21f); w.put("ha_lantern", q, f.yaw); light(w, fp(f, x, -.64f, 43.91f), WARM, 1500, 11); }','for (float x : {half - 5.82f, half - 1.95f, half + 1.95f, half + 5.82f}) { roundel(b, x, 44.93f, .25f); vec3 q = fp(f, x, 0, 42.54f); w.put("ha_lantern", q, f.yaw); light(w, fp(f, x, -.64f, 43.24f), WARM, 1500, 11); }')
sub('const float zt = BLT + BLTH, H = .60f; std::vector<vec2> o = {{-1.80f, 0}, {-1.80f, .12f}, {-1.74f, .20f}, {-1.62f, .22f}, {-1.50f, .32f}, {-1.45f, .46f}, {-1.45f, H - .10f}, {-1.50f, H - .08f}, {-1.50f, H}};','const float zt = BLT + BLTH - .01f, H = .80f; std::vector<vec2> o = {{-1.98f, 0}, {-1.98f, .10f}, {-1.92f, .18f}, {-1.79f, .20f}, {-1.68f, .30f}, {-1.62f, .46f}, {-1.62f, H - .10f}, {-1.68f, H - .08f}, {-1.68f, H}};')
s=s.replace('{half + it->x, -.16f, zt + it->y}','{half + it->x, -.035f, zt + it->y}').replace('b.box({half - 1.20f, -.185f, zt + .14f}, {half + 1.20f, -.15f, zt + H - .16f}, L, 8);','b.box({half - 1.25f, -.055f, zt + .16f}, {half + 1.25f, -.02f, zt + H - .18f}, L, 8); b.box({half - 1.74f, -.085f, zt + H - .075f}, {half + 1.74f, .30f, zt + H + .01f}, L);')
sub('fp(f, half - 1.86f, -.004f, 42.56f)','fp(f, half - 2.33f, -.004f, 41.81f)')
sub('boxW(w, {XW + .3f, h.ySi, 45.9f}, {XM, h.yNi, 46.15f}, M_ROOFTAR, W0, 16);','boxW(w, {XB + .3f, h.ySi, 46.0f}, {XM, h.yNi, 46.34f}, M_ROOFTAR, W0, 16); lobby(w, yc, h.dy != 0);')
sub('X2 = 7.40f;','X2 = 7.60f;')
sub('const Tint LG{222, 218, 210}; ','//LOBBY\nconst Tint LG{222, 218, 210}; ')
# ---- gateway
sub('y1 = HA[0].yS, r = 1.17f;','y1 = HA[0].yS - NB, r = 1.17f, GS = 43.77f;')
g0=s.index('void gateway(World& w)'); g1=s.index('// ---- planting against the walls'); G=s[g0:g1]
G=G.replace('y0 = HA[1].yN','y0 = HA[1].yN + NB').replace('AZS','GS').replace('XE - .1f','XF - .1f').replace('y2 = XE - XG','y2 = XF - XG').replace('XW, XG','XB, XG').replace('XE - .3f','XF - .3f').replace('44.42f','43.82f').replace('43.12f','GS - 1.30f').replace('43.30f','GS - 1.12f').replace('41.55f','GS - 2.87f').replace('42.98f','GS - 1.44f').replace('42.64f','GS - 1.78f').replace('45.9f','46.1f').replace('46.35f','46.5f')
s=s[:g0]+G+s[g1:]

sub('b.tint = {}; archFill(b, 0, -h2 + .3f, sp, r - .04f, .012f, M_GLASS, S); Mesh m = take(b);','Mesh m = take(b);')
sub('if (k != 1) { MeshBuilder& g = w.gl;','{ MeshBuilder& g = w.gl;'); sub('archFill(g, cx[k], AZ0 + .05f, AZS, AW - .04f, .375f, M_GLASS, 16);','archFill(g, cx[k], k == 1 ? DZ0 + .30f : AZ0 + .05f, AZS, AW - .04f, .375f, M_GLASS, 16);')
sub('//LOBBY\n','''// the common room behind the arches, seen through clear glass; its surfaces carry their own light (see b_avery.cpp and gbuffer.frag)
struct Room {
    MeshBuilder& m; std::vector<vec3> lamps; float day = .020f;
    void lit(size_t v0, float amb = .020f) { for (size_t i = v0; i < m.v.size(); i++) { auto& v = m.v[i]; vec3 n = unpackN(v.n); float e = amb; for (vec3 l : lamps) { vec3 d = l - v.p; float r2 = dot(d, d); e += .60f * std::max(.10f, dot(d, n) / std::sqrt(r2 + .01f)) / (r2 + 1.4f); } v.ex[0] = uint8_t(255 * std::sqrt(clampf(1 - std::exp(-e), 0, 1))); v.ex[1] = uint8_t(255 * std::sqrt(day)); v.ex[2] = v.ex[3] = 0; } }
    void quad(vec3 a, vec3 b, vec3 c, vec3 d, Tint t, float cell = 1.6f, Mat mt = M_SASH) { size_t v0 = m.v.size(); m.tint = t; int nu = std::max(1, int(length(b - a) / cell + .5f)), nv = std::max(1, int(length(d - a) / cell + .5f)); auto P = [&](int i, int j) { float u = float(i) / nu, q = float(j) / nv; return mix(mix(a, b, u), mix(d, c, u), q); }; for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) m.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), mt); m.tint = {}; lit(v0); }
    void box(vec3 a, vec3 b, Tint t, int skip = 16) { size_t v0 = m.v.size(); m.tint = t; m.box(a, b, M_SASH, skip); m.tint = {}; lit(v0); }
    void glow(size_t v0, float e) { for (size_t i = v0; i < m.v.size(); i++) { auto& v = m.v[i]; v.ex[0] = uint8_t(255 * std::sqrt(e)); v.ex[1] = v.ex[2] = 0; v.ex[3] = 255; } }
    void chandelier(vec3 c, float top) { size_t v0 = m.v.size(); m.tint = {120, 92, 50}; m.cyl({c.x, c.y, c.z}, {c.x, c.y, top}, .016f, .016f, 4, M_SASH, false); m.lathe({{0, -.16f}, {.07f, -.10f}, {.05f, .02f}, {.10f, .10f}, {.03f, .20f}}, 8, c, M_SASH); for (int k = 0; k < 8; k++) { float a = 2 * PI * (k + .5f) / 8, x = std::cos(a), y = std::sin(a); m.cyl({c.x + .05f * x, c.y + .05f * y, c.z}, {c.x + .40f * x, c.y + .40f * y, c.z + .02f}, .011f, .011f, 4, M_SASH, false); } m.tint = {}; lit(v0, .3f); v0 = m.v.size(); m.tint = {255, 240, 205}; for (int k = 0; k < 8; k++) { float a = 2 * PI * (k + .5f) / 8; m.lathe({{0, -.01f}, {.045f, .03f}, {.05f, .08f}, {.03f, .13f}, {0, .15f}}, 6, {c.x + .40f * std::cos(a), c.y + .40f * std::sin(a), c.z + .04f}, M_SASH); } m.tint = {}; glow(v0, .42f); }
};
void lobby(World& w, float yc, bool wal) {
    Room r{w.st, {}}; r.m.frame({0, 0, 0}); const float xa = XB + .47f, xb = XM - .05f, ya = yc - 6.95f, yb = yc + 6.95f, zf = DZ0 - (wal ? .18f : 0), zc = 45.62f; const Tint WALL{196, 178, 122}, CEIL{232, 220, 184}, TRIM{222, 214, 190}, OAK{92, 62, 42}, FLO{96, 66, 48}, SOFA{70, 58, 52};
    for (float y : {yc - ARS, yc + ARS}) r.lamps.push_back({xa + 3.2f, y, 43.15f}); r.lamps.push_back({xa + 3.2f, yc, 44.9f});
    r.quad({xa, ya, zf}, {xb, ya, zf}, {xb, yb, zf}, {xa, yb, zf}, FLO, 2.4f); r.quad({xa, yb, zc}, {xb, yb, zc}, {xb, ya, zc}, {xa, ya, zc}, CEIL, 1.2f); for (float y : {ya + .3f, yc - 2.1f, yc + 2.1f, yb - .3f}) r.box({xa, y - .20f, zc - .34f}, {xb, y + .20f, zc}, CEIL, 1 | 2 | 32); r.box({xb - .16f, ya, zc - .30f}, {xb, yb, zc}, TRIM, 2 | 4 | 8 | 32);
    auto wall = [&](vec2 a, vec2 b) { r.quad({a.x, a.y, zf + 1.15f}, {b.x, b.y, zf + 1.15f}, {b.x, b.y, zc}, {a.x, a.y, zc}, WALL, 1.2f); r.quad({a.x, a.y, zf}, {b.x, b.y, zf}, {b.x, b.y, zf + 1.15f}, {a.x, a.y, zf + 1.15f}, OAK, 2.4f); }; wall({xb, yb}, {xb, ya}); wall({xb, ya}, {xa, ya}); wall({xa, yb}, {xb, yb});
    for (float y : {yc - 6.2f, yc - 2.1f, yc + 2.1f, yc + 6.2f}) { r.box({xb - .14f, y - .24f, zf}, {xb, y + .24f, zc - .30f}, TRIM, 2 | 16 | 32); r.box({xb - .19f, y - .30f, zc - .52f}, {xb, y + .30f, zc - .30f}, TRIM, 2 | 32); } r.box({xb - .16f, yc - 1.05f, zf}, {xb, yc + 1.05f, zf + 2.75f}, TRIM, 2 | 16); r.box({xb - .18f, yc - .85f, zf}, {xb - .02f, yc + .85f, zf + 2.55f}, OAK, 2 | 16); for (int s = -1; s <= 1; s += 2) r.box({xb - .08f, yc + s * ARS - .75f, zf + 1.75f}, {xb, yc + s * ARS + .75f, zf + 2.95f}, {128, 96, 60}, 2);
    for (int s = -1; s <= 1; s += 2) { float y = yc + s * ARS; r.chandelier({xa + 3.2f, y, 43.0f}, zc); for (float e : {-1.3f, 1.3f}) { r.box({xa + .9f, y + e - .42f, zf}, {xa + 1.75f, y + e + .42f, zf + .44f}, SOFA); r.box({xa + .75f, y + e - .42f, zf}, {xa + .95f, y + e + .42f, zf + .88f}, SOFA); } r.box({xa + 2.7f, y - .9f, zf + .42f}, {xa + 3.6f, y + .9f, zf + .47f}, OAK); r.box({xa + 4.6f, y - 1.0f, zf}, {xa + 5.4f, y + 1.0f, zf + .82f}, SOFA); }
    { size_t v0 = r.m.v.size(); r.m.tint = {255, 238, 200}; for (float x : {xa + 1.5f, xa + 4.6f}) r.m.lathe({{0, -.12f}, {.14f, -.09f}, {.19f, 0}}, 10, {x, yc, zc}, M_SASH); r.m.tint = {}; r.glow(v0, .30f); }
}
''')
i=s.index('void build(World& w) {'); j=s.index('}\n}  // namespace',i)
s=s[:i]+'''void build(World& w) {
    protos(w); garden(w);
    // main cornice: bed mould, corona, weathered top, then a plain blocking course .6 thick
    const std::vector<Prof> belt = {{0, 0}, {.03f, 0}, {.05f, .05f}, {.10f, .09f}, {.12f, .13f}, {.12f, .17f}, {.37f, .19f}, {.37f, .23f}, {.40f, .25f}, {.40f, .44f}, {.43f, .47f}, {.47f, .58f}, {.47f, .66f}, {.44f, .69f}, {.08f, .82f}, {.03f, .82f}, {.03f, BLTH}, {-.57f, BLTH}, {-.57f, .80f}};
    for (auto& h : HA) {
        Building* q = hero(w, h.bin); if (!q) continue; q->hero = true; const float dy = h.dy, yNc = (h.yN + h.yNi) / 2, ySc = (h.ySi + h.yS) / 2, yM = YM + dy, bN = h.yN + NB, bS = h.yS - NB; const bool wal = dy != 0;
        auto zAt = [&](float x, float y) { return w.groundZ(x, y) - .6f; }; auto wing = [](float c) { return std::vector<float>{c - 3.90f, c - .97f, c + .97f, c + 3.90f}; }; auto wingA = [](float c) { return std::vector<vec2>{{c - 3.90f, .52f}, {c - 2.44f, .30f}, {c - .97f, .50f}, {c + .97f, .50f}, {c + 2.44f, .30f}, {c + 3.90f, .52f}}; };
        std::vector<float> M; for (float o : {0.f, 2.95f, 5.13f, 8.02f, -2.95f, -5.13f, -8.02f}) M.push_back(yM + o); std::vector<vec2> MA; for (float y : M) MA.push_back({y, .30f});
        const float xc = 107.9f; std::vector<float> E = M; for (float c : wing(yNc)) E.push_back(c); for (float c : wing(ySc)) E.push_back(c); std::vector<vec2> EA; for (float c : E) EA.push_back({c, .46f});
        // the stone base
        Face f = faceOf(3, h.yNi, bN, XB); base(w, f, std::min(zAt(97, bN - 1), zAt(97, h.yNi)), rel(f, wing(yNc)), h.bin); f = faceOf(3, bS, h.ySi, XB); base(w, f, std::min(zAt(97, bS), zAt(97, h.ySi)), rel(f, wing(ySc)), h.bin + 1);
        f = faceOf(1, bS, bN, XF); base(w, f, std::min(zAt(118.5f, bN), zAt(118.5f, bS)), rel(f, E), h.bin + 7); if (!wal) { f = faceOf(2, XB, XF, bN); base(w, f, std::min(zAt(98, bN + 1), zAt(117, bN + 1)), rel(f, wing(xc)), h.bin + 5); }
        // stone, brick and attic above it
        f = faceOf(3, h.yNi, h.yN, XW); front(w, f, rel(f, wing(yNc)), relA(f, wingA(yNc)), h.bin, .88f, .88f); f = faceOf(3, h.yS, h.ySi, XW); front(w, f, rel(f, wing(ySc)), relA(f, wingA(ySc)), h.bin + 1, .88f, .88f);
        f = faceOf(3, h.ySi, h.yNi, XM); front(w, f, rel(f, M), relA(f, MA), h.bin + 2, .21f, .21f); f = faceOf(0, XW, XM, h.yNi); front(w, f, {f.len - 1.87f}, {{f.len - 1.87f, .30f}}, h.bin + 3, .50f, .95f); f = faceOf(2, XW, XM, h.ySi); front(w, f, {1.87f}, {{1.87f, .30f}}, h.bin + 4, .95f, .50f);
        f = faceOf(2, XW, XE, h.yN); front(w, f, rel(f, wing(xc)), relA(f, wingA(xc)), h.bin + 5, .88f, .88f); f = faceOf(0, XW, XE, h.yS); front(w, f, rel(f, wing(xc)), relA(f, wingA(xc)), h.bin + 6, .88f, .88f); f = faceOf(1, h.yS, h.yN, XE); front(w, f, rel(f, E), relA(f, EA), h.bin + 7, .88f, .88f);
        // continuous mouldings: main cornice over the second storey, start of the brick, sill course of the seventh, foot of the attic
        MeshBuilder& b = w.st; b.frame({0, 0, 0}); Path o{{{XW, h.yS}, {XE, h.yS}, {XE, h.yN}, {XW, h.yN}, {XW, h.yNi}, {XM, h.yNi}, {XM, h.ySi}, {XW, h.ySi}}, true}; const float hy = ARH, yc = YC + dy; const std::vector<vec2> lo{{XB, h.yNi}, {XL, h.yNi}, {XL, yc + hy}, {XB, yc + hy}, {XB, yc - hy}, {XL, yc - hy}, {XL, h.ySi}, {XB, h.ySi}}; std::vector<vec2> p; const float gN = HA[1].yN + NB;
        if (!wal) p = {{XF - .1f, gN}, {XF - .1f, bS}, {XF, bS}, {XF, bN}, {XB, bN}}; else p = {{XG, bN}, {XB, bN}}; p.insert(p.end(), lo.begin(), lo.end()); if (!wal) for (vec2 v : {vec2{XB, bS}, vec2{XG, bS}, vec2{XG, gN}}) p.push_back(v); else for (vec2 v : {vec2{XB, bS}, vec2{XF, bS}, vec2{XF, bN}}) p.push_back(v);
        b.tint = ST; { size_t v0 = b.v.size(); b.sweep(p, false, belt, BLT, M_LIMESTONE); for (size_t i = v0; i < b.v.size(); i++) if (b.v[i].p.z > BLT + .80f) { b.v[i].c[0] = 214; b.v[i].c[1] = 210; b.v[i].c[2] = 202; } }
        b.sweep(o.p, true, {{0, 0}, {.05f, 0}, {.06f, .05f}, {.10f, .09f}, {.14f, .13f}, {.14f, .20f}, {0, .24f}}, STO - .24f, M_LIMESTONE); b.sweep(o.p, true, {{0, 0}, {.05f, 0}, {.07f, .06f}, {.14f, .12f}, {.17f, .13f}, {.17f, .26f}, {0, .30f}}, SM - .30f, M_LIMESTONE); b.sweep(o.p, true, {{0, 0}, {.05f, 0}, {.05f, .08f}, {.09f, .10f}, {.13f, .16f}, {.13f, .22f}, {0, .26f}}, ATT - .22f, M_LIMESTONE);
        boxW(w, {XE - .1f, bS + .2f, 46.6f}, {XF - .1f, bN - .2f, BLT + BLTH - .01f}, M_LIMESTONE, STD, 16); for (float y : {bS, h.yN}) boxW(w, {XB + .1f, y, 46.6f}, {XF - .1f, y + NB, BLT + BLTH - .01f}, M_LIMESTONE, STD, 16);
        b.frame({0, 0, 0}); b.tint = STD; const std::vector<Prof> pl = {{0, -2.6f}, {.05f, -2.6f}, {.05f, -.03f}, {0, 0}}; b.sweep({{XB + .3f, bN}, {XB, bN}, {XB, h.yNi}, {XL, h.yNi}}, false, pl, PL, M_LIMESTONE); b.sweep({{XL, h.ySi}, {XB, h.ySi}, {XB, bS}, {XB + .3f, bS}}, false, pl, PL, M_LIMESTONE); b.sweep({{XF, bS}, {XF, bN}}, false, {{0, -4}, {.06f, -4}, {.06f, -.03f}, {0, 0}}, PL, M_LIMESTONE); b.tint = {};
        lounge(w, h); roof(w, h);
    }
    gateway(w);
'''+s[j:]
open(P,'w').write(s)
