p='src/b_dodge.cpp'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert a in s,'NOT FOUND: '+a[:120]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
sub('STD{204, 195, 188}','STD{220, 211, 203}'); sub('CU{255, 234, 234}','CU{246, 240, 236}')
# blinds a little warmer
sub('A{182, 194, 168}, B{196, 194, 172}, C{170, 188, 182}','A{196, 201, 166}, B{208, 202, 172}, C{184, 196, 180}')
# upper piers: twelve courses between string course and cornice
sub('ZW - .05f, ZCOR + .05f, .628f, 1.90f','ZW - .02f, ZCOR + .0f, .555f, 1.90f')
# string course: tall lower fillet, low sunk frieze
sub('run(mas::Mould().out(.055f).up(.05f).ovolo(.03f, .03f, 4).in(.05f), ZSTR, LM, ST); run(mas::Mould(), ZSTR, LM, ST); { mas::Mould f; f.o = .035f; f.p[0].o = .035f; f.up(.34f); run(f, ZSTR + .08f, LM, {176, 165, 155});','run(mas::Mould().out(.045f).up(.13f).out(.02f).ovolo(.03f, .03f, 4).in(.06f), ZSTR, LM, ST); { mas::Mould f; f.o = .035f; f.p[0].o = .035f; f.up(.27f); run(f, ZSTR + .16f, LM, {158, 148, 139});')
sub('b.box({-.05f, -.012f, ZSTR + .08f}, {.05f, .02f, ZSTR + .43f}, LM, NOB | 16 | 32);','b.box({-.045f, -.010f, ZSTR + .16f}, {.045f, .02f, ZSTR + .43f}, LM, NOB | 16 | 32);')
# cornice: taller bed moulding, close narrow dentils; plain gutter
i=s.index('    run(mas::Mould().out(.04f).up(.05f).ovolo(.05f, .06f, 5).up(.03f).out(.02f).reversa('); j=s.index('\n',i)
s=s[:i]+'''    run(mas::Mould().out(.045f).up(.10f).out(.02f).ovolo(.045f, .05f, 5).up(.02f).out(.02f).up(.06f).reversa(.05f, .08f, 5).out(.02f).up(.05f).in(.06f), ZCOR - .06f, LM, STD); { mas::Mould k; k.o = .14f; k.p[0].o = .14f; k.up(.40f); run(k, ZCOR + .30f, LM, {92, 86, 80}); k = mas::Mould(); k.o = .14f; k.p[0].o = .14f; k.out(.72f).drip(.02f, .015f).out(.03f).up(.165f).out(.015f).reversa(.05f, .06f, 4).up(.03f); run(k, ZCOR + .70f, LM, STD); }
    along(p, .205f, .14f, [&](vec2 q, float yaw) { b.frame({q.x, q.y, 0}, yaw); b.tint = STD; b.box({-.058f, -.10f, ZCOR + .32f}, {.058f, .02f, ZCOR + .70f}, LM, NOB | 32); }); b.frame({0, 0, 0});'''+s[j:]
sub('along(p, .115f, 1.065f,','along(p, .26f, 1.065f,')
# corners of the gutter: a smooth lobed piece round the corner between two scrolled brackets
i=s.index('    along(p, 7.2f, 1.09f, [&](vec2 q, float yaw) { w.put("dg_lion"'); j=s.index('\n}\n',i)
s=s[:i]+'''    for (vec2 q : p.p) { const float sx = q.x > (X0 + X1) / 2 ? 1.f : -1.f, sy = q.y > (Y0 + Y1) / 2 ? 1.f : -1.f, o = 1.10f, z = ZCOR + 1.14f; w.put("dg_scroll", {q.x + sx * .10f, q.y + sy * o, z}, sy > 0 ? PI : 0); w.put("dg_scroll", {q.x + sx * o, q.y + sy * .16f, z}, sx > 0 ? PI / 2 : -PI / 2);
        b.tint = CU; const vec3 C{q.x + sx * o, q.y + sy * o, 0}; for (int e = 0; e < 2; e++) { const vec3 d = e ? vec3{-sx, 0, 0} : vec3{0, -sy, 0}, in = e ? vec3{0, -sy * .05f, 0} : vec3{-sx * .05f, 0, 0}; auto h = [](float t) { return ZCOR + 1.62f + .21f * std::sqrt(std::max(0.f, 1 - t * t)) + (t > .55f && t < .95f ? .05f * std::sin(PI * (t - .55f) / .4f) : 0.f); }; const int n = 12; const float L = .74f; for (int k = 0; k < n; k++) { const float t0 = float(k) / n, t1 = float(k + 1) / n; const vec3 a = C + d * (L * t0), c = C + d * (L * t1); const vec3 a0{a.x, a.y, ZCOR + 1.30f}, c0{c.x, c.y, ZCOR + 1.30f}, a1{a.x, a.y, h(t0)}, c1{c.x, c.y, h(t1)}; b.quad(a0, c0, c1, a1, M_COPPER); b.quad(a0 + in, a1 + in, c1 + in, c0 + in, M_COPPER); b.quad(a1, c1, c1 + in, a1 + in, M_COPPER); } } } b.tint = {};'''+s[j:]
# lion -> scroll bracket
i=s.index('    {   // lion mask of the gutter'); j=s.index('    {   // big iron torch lantern',i)
s=s[:i]+'''    {   // scrolled bracket with a mask and a palmette, on the gutter beside every corner; the origin lies on the face of the gutter
        Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; b.tint = mas::shade(CU, .90f); b.box({-.15f, -.05f, 0}, {.15f, .05f, .40f}, M_COPPER); b.cyl({-.16f, -.05f, .07f}, {.16f, -.05f, .07f}, .055f, .055f, l ? 6 : 12, M_COPPER); b.cyl({-.17f, -.03f, .41f}, {.17f, -.03f, .41f}, .045f, .045f, l ? 6 : 12, M_COPPER); b.sphere({0, -.07f, .23f}, {.095f, .06f, .11f}, l ? 6 : 12, M_COPPER); if (!l) { b.sphere({0, -.125f, .20f}, {.045f, .03f, .035f}, 8, M_COPPER); for (int k = 0; k < 7; k++) { const float a = PI * (k + .5f) / 7 + PI; (void)a; b.sphere({.10f * std::cos(PI * k / 6), -.05f, .23f + .11f * std::sin(PI * k / 6)}, {.035f, .03f, .035f}, 6, M_COPPER); } } for (int k = 0; k < 5; k++) { const float a = PI * (.5f + (k - 2) * .20f); b.sphere({.12f * std::cos(a), 0, .45f + .12f * std::sin(a)}, {.045f, .035f, .055f}, l ? 5 : 8, M_COPPER); } b.tint = {}; } reg3(w, "dg_scroll", P, 60, 1e9f, 0, .7f, false); }
'''+s[j:]
# dormer: small lights set high in the facets, walls and roof pale
sub('m0 = k == 2 ? .20f : .16f, z0 = .22f, z1 = 1.14f;','m0 = k == 2 ? W / 2 - .30f : W / 2 - .27f, z0 = .42f, z1 = 1.14f;')
sub('reg3(w, "dg_dormer", P, 60, 1e9f, 0, 3.6f);','reg3(w, "dg_dormer", P, 60, 1e9f, 0, 3.6f); { Proto& q = w.protos[size_t(w.proto("dg_dormer"))]; for (auto& m : q.lod) for (auto& v : m.v) if (v.mat == M_COPPER) v.ex[1] = 255; }')
s=s.replace('w.put("dg_dormer", {x, Y0 + 1.35f, roofZ(1.35f)}, 0);','w.put("dg_dormer", {x, Y0 + 1.35f, roofZ(1.35f)}, 0, 0, 0, {}, 1, bare(int(-x), -1));').replace('w.put("dg_dormer", {x, Y1 - 1.35f, roofZ(1.35f)}, PI);','w.put("dg_dormer", {x, Y1 - 1.35f, roofZ(1.35f)}, PI, 0, 0, {}, 1, bare(int(-x) + 3, -1));').replace('roofZ(1.35f)}, -PI / 2);','roofZ(1.35f)}, -PI / 2, 0, 0, {}, 1, bare(5, -1));').replace('roofZ(1.35f)}, PI / 2);','roofZ(1.35f)}, PI / 2, 0, 0, {}, 1, bare(9, -1));')
sub('hipRoof(w, all, zr, .15f, D / 2 - .02f, 71.95f - zr, M_COPPER, M_COPPER, CU, CU);','{ const size_t v0 = b.v.size(); h96::copperHip(w, all, zr, .15f, D / 2 - .02f, 71.95f - zr, .52f, CU, .8f); for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[1] = 255; }      // washed almost white (ex[1])')
if '#include "hall1896.h"' not in s: s=s.replace('#include "masonry.h"','#include "masonry.h"\n#include "hall1896.h"',1)
# north entablature: no bosses, wall ornaments as sooty as the wall
sub('for (float o : COL) F.put("dg_boss", X(o), (south || std::fabs(o) < 8 ? yf : -.42f), ZEN + .60f, 0, 0, SOOT);','if (south) for (float o : COL) F.put("dg_boss", X(o), yf, ZEN + .60f, 0, 0, SOOT);      // the bosses are on the street front only')
sub('for (float s : {-1.f, 1.f}) { F.in(ST); disc(b, x + s * 1.72f','for (float s : {-1.f, 1.f}) { F.in(south ? mas::shade(ST, .86f) : mas::shade(ST, .68f)); disc(b, x + s * 1.72f')
open(p,'w').write(s)
p='shaders/metal.glsl'; s=open(p).read()
sub("rough = .74 + .16 * (q.rgh - .5) - .10 * brown; alb *= tint; }","rough = .74 + .16 * (q.rgh - .5) - .10 * brown; alb *= tint;\n              if (vE.y > .98) alb *= up > .10 ? vec3(1.62, 1.50, 1.40) : vec3(1.42, 1.24, 1.24); }      // ex[1] = 255: old sheet that has washed almost white (Dodge)")
open(p,'w').write(s)
