def sub(p,L):
    s=open(p).read()
    for a,b,*n in L:
        c=s.count(a); assert c==(n[0] if n else 1),(p,a[:80],c); s=s.replace(a,b)
    open(p,'w').write(s)
p='src/b_stpauls.cpp'; s=open(p).read()
i=s.index('    { const float zg = gz, y0 = -1.46f, h = .15f, X = 3.66f, C = 2.22f;'); j=s.index('for (float x : {-1.50f, -1.16f, 1.16f, 1.50f})',i); q=s[i:j]
q=q.replace('C = 2.22f; auto ring','C = 1.54f; const Tint SB{206, 198, 186}; auto ring').replace('float z, Tint t = ST)','float z, Tint t = SB)').replace('b.tint = ST;','b.tint = SB;').replace('zg + .67f, ST)','zg + .67f, SB)').replace('y0 + .12f, 5, true)','y0 + .12f, 7, true)').replace('SEAT{236, 208, 190}','SEAT{226, 202, 186}').replace('m - 1.95f, x1 = m + 1.95f','m - 1.48f, x1 = m + 1.48f').replace('m - 1.90f, m + 1.90f','m - 1.44f, m + 1.44f')
s=s[:i]+q+s[j:].replace('for (float x : {-1.50f, -1.16f, 1.16f, 1.50f})','for (float x : {-1.20f, -.90f, .90f, 1.20f})',1).replace('b.tint = {196, 182, 170}; for (int k = 0; k < 5; k++) { const float yc','b.tint = {206, 198, 186}; for (int k = 0; k < 5; k++) { const float yc',1)
open(p,'w').write(s)
sub(p,[('W.put("sp_winarch", m, y0 - .07f, 56.80f, FR);','W.put("sp_winarch", m, y0 - .07f, 56.80f, {236, 222, 214});'),
 ('A.slab(x - 1.31f, x + 1.31f, 49.46f, 49.74f, .15f);','A.slab(x - 1.31f, x + 1.31f, 49.46f, 49.74f, .15f, {232, 218, 208});'),
 ('W.ring(x, zs, 1.05f, 1.31f, -.09f, .02f, ST, L, S);','W.ring(x, zs, 1.05f, 1.31f, -.09f, .02f, {216, 202, 193}, L, S);'),
 ('A.strip(-AEND, AEND, ZC, 59.72f, Y, BK, B);','A.strip(-AEND, AEND, ZC, 59.72f, Y, BKU, B);'),
 ('const int NX = 11, NZ = 34;','const int NX = 15, NZ = 46;'),
 ('if (n > .9f || n < 1e-4f)','if (n > .7f || n < 1e-4f)'),
 ('- .0022f); } if (c.size() < 3)','- .0016f); } if (c.size() < 3)'),
 ('uint8_t((c * .82f + gy * .18f) * l * .80f)','uint8_t(std::min(255.f, (c * 1.12f - gy * .12f) * l * .92f))')])
