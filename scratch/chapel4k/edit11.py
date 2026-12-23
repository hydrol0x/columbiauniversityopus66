import re
def sub(p,L):
    s=open(p).read()
    for a,b,*n in L:
        c=s.count(a); assert c==(n[0] if n else 1),(p,a[:70],c); s=s.replace(a,b)
    open(p,'w').write(s)
P='src/b_stpauls_porch.cpp'
sub(P,[
 # doors nearly black-brown
 ('const Tint OAK{112, 122, 166}, OAKD{96, 104, 140};','const Tint OAK{93, 106, 141}, OAKD{80, 90, 118};'),
 ('b.tint = {100, 108, 146}; b.quad({x - hx + .058f, g','b.tint = {83, 93, 124}; b.quad({x - hx + .058f, g'),
 ('mas::vary({92, 80, 72}, uint32_t(r * 31 + k), .10f)','mas::vary({64, 54, 49}, uint32_t(r * 31 + k), .10f)'),
 ('zf + .20f, zt - .10f, 2, 4, .055f, yd + .03f, .085f, 0, 0);','zf + .20f, zt - .10f, 2, 4, .055f, yd + .03f, .085f, 0, 0); for (size_t k = v0; k < b.v.size(); k++) if (b.v[k].mat == M_WOOD) for (int c = 0; c < 3; c++) b.v[k].c[c] = uint8_t(b.v[k].c[c] * .84f);      // the side doors get less light'),
 ('W.put("sp_lamp", x, -.70f, 47.27f, {214, 214, 214})','W.put("sp_lamp", x, -.70f, 47.27f, {150, 188, 180})'),
 # niche: two rings and two stacks of headers all round it
 ('int o = K.open(xm, r, 47.32f, zs + r, .30f, r); K.rings(o, 2, .1f); K.build();','(void)K.open(xm, r, 47.32f, zs + r, .30f, r); const size_t k0 = b.v.size(); K.build(); dutch(b, k0, {{x0, xp - 1.03f}, {xp - 1.03f, xp + 1.03f}, {xp + 1.03f, x1}}, 54.03f); nicheFrame(b, xm, 47.32f, zs, r, .06f);'),
 ('static void pier(Wall& W, float x0, float x1, float xm, int s) {','''// Flemish bond with three-quarter bricks at the corners in place of closers (film, 892): the courses begin and end on a header or on three quarters of a stretcher.
// x: the strips of the front from edge to edge, the middle one sunk up to zt. i0: first vertex of the wall
static void dutch(MeshBuilder& b, size_t i0, const std::vector<vec2>& x, float zt) {
    const mas::Sheet s = mas::sheet(B); std::vector<vec2> u; for (size_t k = 0; k < x.size(); k++) { const float a = k ? std::ceil((u[k - 1].y + s.joint) / s.pair) * s.pair + s.pair / 6 + s.joint / 2 : s.pair / 6 + s.joint / 2; u.push_back({a, a + std::round((x[k].y - x[k].x - s.pair / 3 + s.joint) / (s.pair / 2)) * s.pair / 2 + s.pair / 3 - s.joint}); }
    for (size_t k = i0; k < b.v.size(); k++) { Vtx& q = b.v[k]; const vec3 n = unpackN(q.n); if (q.mat != B || q.ex[3] || n.x > -.9f) continue; const float X = PN - q.p.y; size_t i = 0; if (q.p.x > PX + .03f) i = 1; else if (X > (x[1].x + x[1].y) / 2) i = 2; const vec2 e = x[i]; 
        q.u = i != 1 && q.p.z > zt - .02f && X > x[1].x + .002f && X < x[1].y - .002f ? mixf(u[0].y, u[2].x, (X - x[1].x) / (x[1].y - x[1].x)) : mixf(u[i].x, u[i].y, (X - e.x) / (e.y - e.x)); q.ex[1] = 0; }
}
static void nicheFrame(MeshBuilder& b, float xm, float z0, float zs, float r, float y) {
    const float w = .100f, H = mas::sheet(B).course, y1 = y - .003f, y2 = y - .007f; auto mix2 = [](int k) { return hash2(k, 71) % 100 < 52 ? dark(k) : red(k); }; b.tint = MORT; for (int e = -1; e <= 1; e += 2) b.quad({std::min(xm + e * r, xm + e * (r + 2 * w)), y1, z0}, {std::max(xm + e * r, xm + e * (r + 2 * w)), y1, z0}, {std::max(xm + e * r, xm + e * (r + 2 * w)), y1, zs}, {std::min(xm + e * r, xm + e * (r + 2 * w)), y1, zs}, M_CONCRETE);
    const int N = 24; for (int k = 0; k < N; k++) { const float a = PI * k / N, c = PI * (k + 1) / N, R = r + 2 * w; auto P = [&](float q, float t) { return vec3{xm + q * std::cos(t), y1, zs + q * std::sin(t)}; }; b.quad(P(r, a), P(R, a), P(R, c), P(r, c), M_CONCRETE); }
    for (int g = 0; g < 2; g++) { const float q = r + g * w; const int n = int(std::round(PI * (q + w / 2) / H)); brickRing(b, xm, zs, q, q + w, 0, PI, n, y2, [&](int k) { return mix2(k * 3 + g * 401); }, .0055f); for (int k = 0; zs - (k + 1) * H > z0 - .01f; k++) for (int e = -1; e <= 1; e += 2) rect(b, xm + (e > 0 ? q : -q - w) + .001f, xm + (e > 0 ? q + w : -q) - .001f, zs - (k + 1) * H, zs - k * H, y2, mix2(k * 7 + g * 911 + e * 53)); }
}
static void pier(Wall& W, float x0, float x1, float xm, int s) {'''),
])
