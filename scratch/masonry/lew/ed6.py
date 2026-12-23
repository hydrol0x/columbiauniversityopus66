p='src/b_lewisohn.cpp'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
sub('x0 = -109.95f, x1 = -106.6f, y0 = -24.5f, y1 = -19.1f, t = .11f;','x0 = -110.45f, x1 = -107.10f, y0 = -24.0f, y1 = -19.1f, t = .11f;')
sub('b.quad(P(x0, y0, t), P(x1, y0, t), P(x1, y1, t), P(x0, y1, t), M_COPPER); b.quad(P(x0, y1, t), P(x1, y1, t), P(x1, y1, -.05f)','b.quad(P(x0, y0, t), P(x1, y0, t), P(x1, y1, t), P(x0, y1, t), M_COPPER); for (size_t i = b.v.size() - 4; i < b.v.size(); i++) b.v[i].ex[3] = 67; b.quad(P(x0, y1, t), P(x1, y1, t), P(x1, y1, -.05f)')
# finials at the seams of the gutter
i=s.index('for (int f = 0; f < 2; f++) { b.frame({-.83f, .0f, .745f}'); e=s.index('b.frame({0, 0, 0}); b.tint = {}; }, 45, 120',i)
s=s[:i]+'''b.lathe({{.085f, 0}, {.050f, .04f}, {.060f, .08f}, {.115f, .15f}, {.135f, .22f}, {.110f, .30f}, {.060f, .37f}, {.030f, .41f}, {.036f, .44f}, {0, .49f}}, l ? 6 : 10, {0, 0, 0}, C); if (l < 2) { for (int k = -1; k <= 1; k++) leaf(b, {k * .02f, .02f}, k * .42f, .30f, .045f, .10f, -k * .75f, C); for (int e = -1; e <= 1; e += 2) b.sphere({e * .15f, 0, .05f}, {.052f, .045f, .052f}, 6, C); } '''+s[e:]
# dormer: three wide sashes in a dark frame, dark apron, steeper roof
i=s.index('    { const float y = -39.15f, h = 2.3f, xf = -101.5f'); e=s.index('    for (vec2 v : {vec2{-114.96f',i)
s=s[:i]+'''    { const float y = -39.15f, h = 2.25f, xf = -101.5f, zs = 68.30f, zh = 69.36f, d = 69.48f, o = .28f, zr = 70.95f, xb = XE + .92f - (zr - ZCOR - .20f) / (4.70f / 9.71f); const Tint DK{70, 66, 62}; b.frame({0, 0, 0}); b.tint = {118, 116, 106}; b.box({xf - 4.2f, y - h, 67.3f}, {xf, y + h, d}, M_COPPERDARK, 1 | 16 | 32);
      for (float e : {-h + .06f, -.74f, .74f, h - .06f}) boxW(w, {xf - .02f, y + e - .07f, zs}, {xf + .07f, y + e + .07f, zh}, M_COPPERDARK, DK); boxW(w, {xf - .02f, y - h - .06f, zs - .10f}, {xf + .13f, y + h + .06f, zs}, M_COPPER, {206, 218, 204}); boxW(w, {xf - .02f, y - h, zh}, {xf + .08f, y + h, d}, M_COPPERDARK, DK);
      for (int k = -1; k <= 1; k++) { const float yc = y + k * 1.465f, hw = k ? .655f : .665f; w.put("lw_pane", {xf + .01f, yc, (zs + zh) / 2}, PI / 2, hw, (zh - zs) / 2, ST, 1, h96::clearRoom(.1f)); for (float u : {-1.f, 1.f}) boxW(w, {xf, yc + u * (hw - .03f) - .03f, zs}, {xf + .045f, yc + u * (hw - .03f) + .03f, zh}, M_SASH, SASH); for (float z : {zs + .03f, zs + .42f, zh - .03f}) boxW(w, {xf, yc - hw, z - .025f}, {xf + .045f, yc + hw, z + .025f}, M_SASH, SASH); }
      b.frame({0, 0, 0}); b.tint = {}; vec3 E0{xf + o, y - h - o, d}, E1{xf + o, y + h + o, d}, R0{xf - 2.2f, y, zr}, R1{xb, y, zr}, B0{xb + 3.0f, y - h - o, d}, B1{xb + 3.0f, y + h + o, d}; b.tri(E0, E1, R0, M_COPPER); b.quad(E1, B1, R1, R0, M_COPPER); b.quad(B0, E0, R0, R1, M_COPPER); b.box({xb + 3, y - h - o, d - .10f}, {xf + o, y + h + o, d}, M_COPPER, 1 | 32); }
'''+s[e:]
open(p,'w').write(s)
