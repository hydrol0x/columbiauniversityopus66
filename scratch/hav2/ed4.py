p='src/b_havemeyer.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n or (n==0 and c>0), (c,a[:100]); s=s.replace(a,b)
R('      // black between the dentils and where the gutter drips on the corona const float ct = EAVE + .68f;','      const float ct = EAVE + .68f;      // black between the dentils and where the gutter drips on the corona')
open(p,'w').write(s)
p='src/b_havemeyer_roof.cpp'; s=open(p).read()
R("//   slopes from 67.78 over the plane of the walls to 72.4 |","//   slopes of sheets 72 cm wide between battens, from 67.78 over the plane of the walls to 72.4 |")
R("const Tint UP{158, 186, 172}, GUT{92, 104, 98};","const Tint UP{158, 186, 172}, HS{116, 152, 138}, CKB{170, 150, 134};      // curbs, sides of the exhaust housings, brick of the stacks")
R("CU{255, 252, 244}","CU{246, 254, 238}"); R("GLZ{70, 72, 78}, BAR{196, 206, 204}","GLZ{98, 112, 108}, BAR{160, 180, 172}")
i=s.index("    mas::Mould g; g.o = .50f;"); j=s.index("crestPath(w, CR_HAVEMEYER, P, false, .545f, z + .17f, CU);",i)
s=s[:i]+"    mas::Mould g; g.o = .53f; g.z = .22f; g.p.front() = {.53f, .22f, {}, {}}; g.to(.50f, .42f).to(.46f, .47f).to(0, .69f); b.tint = CUS; mas::run(b, P, false, g, z, C); "+s[j:].replace("z + .17f, CU);","z + .12f, CU);",1)
R("the gutter behind it, the smooth foot of the slope","and behind it the smooth foot of the slope, closed over the gutter")
i=s.index("// one slope: a smooth strip of"); j=s.index("void sheetBox(",i)
s=s[:i]+'''// one slope: a welt along the eave, then sheets between battens; cream stains run down beside the stair tower and here and there. a, c: eave; d, e: top edge over c and a
Sheets laid(int seed, Tint t = CU) { Sheets q; q.seed = seed; q.t = t; q.seam = {214, 232, 220}; q.welt = {186, 206, 194}; q.sw = .034f; q.sh = .055f; q.stain = [](vec3 p, Tint t) { float k = .85f * smoothstep(102.f, 100.2f, p.y) * smoothstep(97.6f, 99.0f, p.y) * smoothstep(-106.f, -112.f, p.x), h = hashf(int(std::floor(p.x * 3.1f) * 57 + std::floor(p.y * 2.7f)), 21); if (h > .955f) k = std::max(k, .7f); return Tint{uint8_t(std::min(255.f, t.r * (1 + .06f * k))), uint8_t(t.g * (1 - .06f * k)), uint8_t(t.b * (1 - .24f * k))}; }; return q; }
void leaf(MeshBuilder& b, vec3 a, vec3 c, vec3 d, vec3 e, int seed) {
    sheets(b, a, c, d, e, laid(seed)); vec3 n = normalize(cross(c - a, d - a)); if (n.z < 0) { std::swap(a, c); std::swap(d, e); n = n * -1.f; } vec3 up = normalize(cross(n, normalize(c - a))), h = n * .026f, s = up * .05f; b.tint = CUS; b.quad(a + h, c + h, c + s + h, a + s + h, C); b.quad(a, c, c + h, a + h, C); b.quad(a + s + h, c + s + h, c + s, a + s, C);
}
void bead(MeshBuilder& b, vec3 a, vec3 c, float r = .03f, Tint t = CUS) { b.tint = t; b.tube({a + vec3{0, 0, r * .4f}, c + vec3{0, 0, r * .4f}}, r, 6, C); }
void hip(MeshBuilder& b, vec3 a, vec3 c) {                               // flat strip along a hip with a roll on it
    vec3 d = normalize(c - a), o = normalize(cross(d, {0, 0, 1})) * .15f, u{0, 0, .055f}, l{0, 0, -.018f}, f{0, 0, -.05f}; b.tint = {226, 240, 230}; b.quad(a + o + l, c + o + l, c + u, a + u, C); b.quad(a + u, c + u, c - o + l, a - o + l, C); b.tint = UP; b.quad(a + o + l + f, c + o + l + f, c + o + l, a + o + l, CP); b.quad(c - o + l + f, a - o + l + f, a - o + l, c - o + l, CP); bead(b, a + u, c + u, .045f, {232, 244, 236});
}
'''+s[j:]
# housing sides in even paint
i=s.index("void sheetBox("); j=s.index("// housing over the exhaust",i); k=s[i:j]; k=k.replace(", C);",", CP);"); s=s[:i]+k+s[j:]
R("sheetBox(b, x0, y0, x1, y1, zb, z1, UP, .66f);","sheetBox(b, x0, y0, x1, y1, zb, z1, HS, .66f);")
R("bool white = r.f() < .24f;","bool white = r.f() < .08f;"); R("h = .26f + .30f * r.f();","h = .16f + .24f * r.f();")
# chimneys
R("mas::Wall W(b, M_BRICK_WING, mas::vary(BK, hash2(id, int(k)), .03f)","mas::Wall W(b, M_BRICK_HALL, mas::vary(CKB, hash2(id, int(k)), .03f)")
R("mas::Mould().out(.04f).up(.09f).in(.015f).up(.14f).out(.03f).up(.04f).cavetto(.08f, .11f).ovolo(.10f, .10f).out(.05f).up(.17f).out(.02f).up(.05f).to(.25f, .80f).up(.10f).to(.0f, .92f)","mas::Mould().out(.03f).up(.24f).out(.02f).up(.05f).cavetto(.05f, .10f).ovolo(.06f, .10f).out(.03f).up(.20f).out(.01f).up(.04f).to(.14f, .82f).up(.08f).to(.0f, .92f)")
# slopes
for k,(a,b) in enumerate([("leaf(b, {W, S, z0}, {VW, S, z0}, pw, pw)",1),("leaf(b, {VE, S, z0}, {E, S, z0}, pe, pe)",2),("leaf(b, {VW, MS, z0}, {VE, MS, z0}, ve, vw)",3),("leaf(b, {VW, S, z0}, {VW, MS, z0}, vw, pw)",4),("leaf(b, {VE, MS, z0}, {VE, S, z0}, pe, ve)",5),("leaf(b, {E, S, z0}, {E, N, z0}, ne, pe)",6),("leaf(b, {W, CR, z0}, {W, S, z0}, pw, nw)",7),("leaf(b, {-99.4f, N, z0}, {E, N, z0}, ne, nw)",8)]): R(a,a[:-1]+", %d)"%b)
R("leaf(b, k0, k0, k1, nw); bead(b, k0 + vec3{.4f, -.4f, .22f}, nw, .022f);","sheets(b, std::vector<vec3>{k0, nw, k1}, {0, 1, 0}, laid(9)); bead(b, k0 + vec3{.4f, -.4f, .22f}, nw, .016f);")
R("b.tint = CU; slope(b, {W, CY, z0}, {W, CR, z0}, {TX, CR, 70.72f}, {TX, CY, 70.72f}); slope(b, {TX, TY, 70.72f}, {TX, CR, 70.72f}, {-108.3f, CR, 72.22f}, {-108.3f, TY, 72.22f});","sheets(b, {W, CY, z0}, {W, CR, z0}, {TX, CR, 70.72f}, {TX, CY, 70.72f}, laid(10)); sheets(b, {TX, TY, 70.72f}, {TX, CR, 70.72f}, {-108.3f, CR, 72.22f}, {-108.3f, TY, 72.22f}, laid(11));")
R("for (vec3 q : {pw, pe}) (void)q; bead(b, {W, S, z0}, pw); bead(b, {E, S, z0}, pe); bead(b, {E, N, z0}, ne); bead(b, {VW, S, z0}, pw); bead(b, {VE, S, z0}, pe);","hip(b, {W, S, z0}, pw); hip(b, {E, S, z0}, pe); hip(b, {E, N, z0}, ne); hip(b, {VW, S, z0}, pw); hip(b, {VE, S, z0}, pe);")
# dormer
i=s.index("    {   // dormer: copper cheeks"); j=s.index("    {   // the court end:",i)
s=s[:i]+'''    {   // dormer over Broadway: a splayed front of three lights (the middle one divided by a post), cheeks of dark sheet, a faceted roof whose ribs meet in a point and run back level into the slope
        const float zs = 68.62f, ze = 69.84f; const vec2 p[6] = {{-113.2f, 102.08f}, {-115.62f, 102.08f}, {-116.14f, 101.28f}, {-116.14f, 100.08f}, {-115.62f, 99.36f}, {-113.2f, 99.36f}}; const Tint FR{172, 204, 188}, PANE{128, 134, 130};
        for (int k = 0; k < 5; k++) { vec2 a = p[k], c = p[k + 1], d = c - a; float len = length(d), yaw = std::atan2(d.y, d.x); b.frame({a.x, a.y, 0}, yaw); if (k == 0 || k == 4) { b.tint = k ? Tint{96, 124, 112} : Tint{70, 84, 78}; b.quad({0, 0, 67.8f}, {len, 0, 67.8f}, {len, 0, ze}, {0, 0, ze}, CP); continue; }
            b.tint = HS; b.box({-.01f, -.02f, 67.6f}, {len + .01f, .04f, zs - .06f}, CP, 8); b.tint = FR; b.box({-.03f, -.07f, zs - .07f}, {len + .03f, .04f, zs}, CP, 8); b.box({-.01f, -.02f, ze - .17f}, {len + .01f, .04f, ze}, CP, 8); for (float x : {0.f, len - .10f}) b.box({x, -.03f, zs}, {x + .10f, .10f, ze - .17f}, CP, 8 | 16 | 32);
            b.tint = {40, 46, 44}; b.quad({.10f, .10f, zs}, {len - .10f, .10f, zs}, {len - .10f, .10f, ze - .17f}, {.10f, .10f, ze - .17f}, CP); int n = k == 2 ? 2 : 1; if (n == 2) { b.tint = {112, 84, 76}; b.box({len / 2 - .035f, .03f, zs}, {len / 2 + .035f, .10f, ze - .17f}, CP, 8 | 16 | 32); }
            for (int i = 0; i < n; i++) { float x0 = .10f + (len - .20f) * i / n + .07f, x1 = .10f + (len - .20f) * (i + 1) / n - .07f; b.tint = PANE; b.quad({x0, .092f, zs + .07f}, {x1, .092f, zs + .07f}, {x1, .092f, ze - .24f}, {x0, .092f, ze - .24f}, CP); } }
        b.frame({0, 0, 0}); const vec3 r{-114.35f, 100.72f, 70.64f}, g{-111.95f, 100.72f, 70.62f}, q[6] = {{-113.45f, 102.18f, ze}, {-115.66f, 102.18f, ze}, {-116.25f, 101.32f, ze}, {-116.25f, 100.04f, ze}, {-115.66f, 99.26f, ze}, {-113.45f, 99.26f, ze}}; const int C1[6] = {0, 7, 3, 9, 5, 0};
        for (int k = 0; k < 5; k++) { Tint t = mas::vary({232, 244, 230}, uint32_t(C1[k] * 31 + k), .06f); b.tint = t; if (k == 0) b.quad(q[0], q[1], r, g, C); else if (k == 4) b.quad(q[4], q[5], g, r, C); else b.tri(q[k], q[k + 1], r, C); vec3 u{0, 0, -.09f}; b.tint = {196, 216, 204}; b.quad(q[k] + u, q[k + 1] + u, q[k + 1], q[k], CP); if (k) bead(b, q[k], r, .020f, {220, 236, 226}); if (k && k < 4) { vec3 m = (q[k] + q[k + 1]) * .5f; bead(b, m, r, .014f, {220, 236, 226}); } } bead(b, r, g, .028f); }
'''+s[j:]
R("b.box({W - .14f, 99.9f, 67.55f}, {W + .06f, CY - .25f, 68.10f}, C); }","b.box({W - .14f, 99.9f, 67.55f}, {W + .06f, CY - .25f, 67.95f}, C); }")
open(p,'w').write(s)
