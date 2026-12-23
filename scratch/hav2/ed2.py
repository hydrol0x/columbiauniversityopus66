p='src/b_chandler.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n or (n==0 and c>0), (c,a[:90]); s=s.replace(a,b)
# roof
R(".drip(.02f, .015f).out(.03f).up(.15f).out(.012f).up(.04f).in(.1f), 75.04f, L); b.tint = CU; mas::run(b, U, true, mas::Mould().to(.30f, 0).to(.385f, 0).up(.03f).cyma(.055f, .20f).up(.09f).out(.01f).up(.03f).to(.36f, .37f).to(.30f, .33f).to(-.42f, .52f).to(-.50f, .60f), 75.33f, C);",
  ".drip(.02f, .015f).out(.03f).up(.22f).out(.012f).up(.04f).in(.1f), 75.04f, L); { size_t v0 = b.v.size(); (void)v0; } b.tint = mas::shade(MINT, .82f); mas::run(b, U, true, mas::Mould().to(.30f, 0).to(.385f, 0).up(.03f).cyma(.055f, .13f).up(.09f).out(.01f).up(.03f).to(.36f, .30f).back(), 75.41f, CP); b.tint = CU; mas::run(b, U, true, mas::Mould().to(.36f, 0).to(.30f, -.02f).to(.05f, .10f).to(.05f, .135f).to(-.02f, .15f).to(-.42f, .20f).to(-.50f, .24f), 75.70f, C);")
i=s.index("    const float z0 = 75.93f, sl = .46f"); j=s.index("    std::vector<vec3> pl, pr;",i)
s=s[:i]+'''    const float z0 = 75.93f, sl = .46f, D = 4.75f, zp = 78.06f; std::vector<vec2> E, I; for (size_t k = 0; k < U.size(); k++) { E.push_back(off(U, k, -.50f)); I.push_back(off(U, k, ov - D)); } float z1 = z0 + (D - ov - .5f) * sl;
    for (size_t k = 0; k < U.size(); k++) {      // sheets 66 cm wide and 1.45 m long, their pale cross welts stepping up from column to column; over the gutter a course of short sheets between two welts
        size_t j = (k + 1) % U.size(); vec3 a{E[k].x, E[k].y, z0}, c{E[j].x, E[j].y, z0}, d{I[j].x, I[j].y, z1}, e{I[k].x, I[k].y, z1}, u = normalize(c - a), nn = normalize(cross(u, normalize(vec3{-u.y, u.x, sl}))); const float len = length(c - a); Sheets q; q.pitch = .66f; q.len = 1.45f; q.stag = 3; q.t = CU; q.seam = {226, 240, 230}; q.welt = {196, 222, 206}; q.wm = CP; q.sw = .022f; q.sh = .035f; q.ww = .055f; q.seed = 40 + int(k); q.vary = .045f; sheets(b, a, c, d, e, q);
        b.tint = {182, 210, 194}; vec3 h = nn * .02f, in = normalize(vec3{-u.y, u.x, sl}); if (len > 1.f) { b.quad(a + h, c + h, c + h + in * .05f, a + h + in * .05f, CP); b.quad(a, c, c + h, a + h, CP); }
        b.tint = {200, 224, 208}; b.tube({a + nn * .02f, e + nn * .02f}, .045f, 6, CP);
        vec3 t{0, 0, .72f}; b.tint = MINT; b.quad(e, d, d + t, e + t, CP); vec3 o{u.y, -u.x, 0}; int m = std::max(1, int(length(d - e) / .33f)); for (int g = 0; g <= m; g++) { vec3 p = mix(e, d, float(g) / m), w = u * .018f; b.tint = {126, 170, 152}; b.quad(p - w + o * .025f, p + w + o * .025f, p + w + o * .025f + t, p - w + o * .025f + t, CP); b.tint = mas::shade(MINT, .8f); b.quad(p - w, p - w + o * .025f, p - w + o * .025f + t, p - w + t, CP); b.quad(p + w + o * .025f, p + w, p + w + t, p + w + o * .025f + t, CP); }      // ribbed curb round the roof plant
        b.tint = {60, 78, 70}; b.quad(e + o * .03f, d + o * .03f, d + o * .03f + vec3{0, 0, .05f}, e + o * .03f + vec3{0, 0, .05f}, CP); b.tint = {150, 188, 170}; b.quad(e + o * .04f + vec3{0, 0, .64f}, d + o * .04f + vec3{0, 0, .64f}, d + o * .04f + t, e + o * .04f + t, CP); }
'''+s[j:]
R('pl[j].z}, {J[k].x, J[k].y, pl[k].z}, C); b.quad({J[k].x, J[k].y, pl[k].z}, {J[j].x, J[j].y, pl[j].z}, {J[j].x, J[j].y, zp}, {J[k].x, J[k].y, zp}, C);','pl[j].z}, {J[k].x, J[k].y, pl[k].z}, CP); b.quad({J[k].x, J[k].y, pl[k].z}, {J[j].x, J[j].y, pl[j].z}, {J[j].x, J[j].y, zp}, {J[k].x, J[k].y, zp}, CP);')
R('const Mat L = M_LIMESTONE, B = M_BRICK_HALL, C = M_COPPER;','const Mat L = M_LIMESTONE, B = M_BRICK_HALL, C = M_COPPER, CP = M_PAINT;')
# plant
i=s.index("    for (float x : {-112.45f, -105.85f}) for (float y : {110.2f"); j=s.index("    for (float y : {115.6f, 125.4f, 128.f})",i)
s=s[:i]+'''    for (float x : {-112.45f, -105.85f}) for (float y : {116.89f, 120.02f, 123.15f, 126.84f}) { float e = x < -109 ? -1.f : 1.f; auto strip = [&](float o, float w, float za, float zb, Tint t) { b.tint = t; b.box({std::min(x, x + e * o), y - w, za}, {std::max(x, x + e * o), y + w, zb}, M_PAINT); }; strip(.02f, .035f, zp + .3f, zt, {150, 146, 142}); uint32_t h = hash2(int(y * 10), int(x)); strip(.025f, .022f, zp + .5f + hashf(int(h), 1), zt - .1f - .5f * hashf(int(h), 2), {128, 92, 66}); strip(.045f, .05f, zt - .12f, zt + .05f, {116, 112, 108}); }      // joints of the casing, rusting
    b.tint = {112, 116, 120}; b.box({-112.48f, 111.52f, 78.93f}, {-112.45f, 112.82f, 79.60f}, M_PAINT); b.tint = {74, 78, 82}; for (int k = 0; k < 8; k++) b.box({-112.50f, 111.56f, 78.97f + k * .078f}, {-112.45f, 112.78f, 79.0f + k * .078f}, M_PAINT); b.tint = {176, 182, 190}; for (float x : {-111.2f, -107.1f}) for (float y : {116.89f, 120.02f, 123.15f, 126.84f}) b.box({x - 1.2f, y - .02f, zt}, {x + 1.2f, y + .02f, zt + .015f}, M_PAINT);
'''+s[j:]
R('w.put("chd_stack", {x, 110.05f + k * 1.93f, zt}, k * 1.3f, 0, 0, WHT);','w.put("chd_stack", {x, 110.08f + k * 1.85f, zt}, 0, 0, 0, WHT);')
R('b.cyl({-109.05f, 108.6f, zt}, {-109.05f, 108.6f, zt + 1.5f}, .17f, .17f, 12, M_PAINT); b.cyl({-109.05f, 108.6f, zt + 1.5f}, {-109.05f, 108.6f, zt + 2.35f}, .20f, .07f, 12, M_PAINT);','for (float y : {108.65f, 117.03f}) { b.cyl({-109.05f, y, zt}, {-109.05f, y, zt + 1.90f}, .13f, .13f, 12, M_PAINT); b.cyl({-109.05f, y, zt + 1.86f}, {-109.05f, y, zt + 2.45f}, .16f, .05f, 12, M_PAINT); } b.tint = {206, 170, 118}; b.cyl({-109.05f, 109.2f, zt}, {-109.05f, 109.2f, zt + 1.15f}, .12f, .12f, 10, M_PAINT); b.tint = WHT;')
# north front, court side
R("we.insert(we.begin(), AX - 3 * PITCH - .05f - NOTY);","we.insert(we.begin(), AX - 3 * PITCH - .02f - NOTY);")
R("N{{{EX, NY, 0}, PI, EX - WX}, {}, {{0, pc}, {EX - WX - pc, EX - WX}}, 38.f, 0, true, true};","N{{{EX, NY, 0}, PI, EX - WX}, {9.925f - 3.95f, 9.925f, 9.925f + 3.95f}, {{0, pc}, {3.05f, 4.13f}, {15.72f, 16.80f}, {EX - WX - pc, EX - WX}}, 38.f, 0, true, true, false, {{pc, 3.05f}, {16.80f, EX - WX - pc}}};")
# south parts
R("{ V.leave(q.x, q.y, 72.67f, 72.87f); b.tint = ST; mas::block(b, q.x, q.y, 72.67f, 72.87f, UP, .025f, .004f, L); }","{ V.leave(q.x, q.y, IMP, IMP + .26f); b.tint = ST; mas::block(b, q.x, q.y, IMP, IMP + .26f, UP, .025f, .004f, L); }")
R("74.32f","FR + .02f",0); R(".back(), 73.83f, L)",".back(), FR - .47f, L)",2); R("V.rainZ = 74.3f","V.rainZ = FR",0)
R("b.tint = ST; b.box({UP - .13f, UP - .13f, 74.30f}, {f.len + .3f, UP + .1f, 75.06f}, L, 1 | 2 | 16);","frieze(b, f, UP - .16f, f.len + .3f, {x});")
R("b.box({-105.3f, SY + o, 74.30f}, {NOTX - o, SY + UP + .1f, 75.06f}, L, 1 | 16); b.box({NOTX - UP - .1f, SY + UP + .1f, 74.30f}, {NOTX - o, NOTY + o, 75.06f}, L, 4 | 16); b.box({NOTX - UP - .1f, NOTY + o, 74.30f}, {EX - o, NOTY + UP + .1f, 75.06f}, L, 1 | 16 | 2);",
  "(void)o; frieze(b, {{-105.3f, SY, 0}, 0, 0}, 0, NOTX + 105.3f - o, {}); frieze(b, {{NOTX, SY, 0}, PI / 2, 0}, o, NOTY - SY + o, {1.75f}); frieze(b, {{NOTX, NOTY, 0}, 0, 0}, -o, EX - NOTX - o, {});")
R("0, mas::Mould().out(.05f).up(.30f).out(.07f).up(.12f).slope(-.12f, .05f), 63.46f, L);","0, mas::Mould().out(.05f).up(.30f).out(.07f).up(.12f).slope(-.12f, .05f), 63.29f, L);")
open(p,'w').write(s)
