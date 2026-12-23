p='src/b_lewisohn.cpp'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
# crest: dark ground, flatter rolls
sub('const int n = l ? 8 : 16; b.box({-.33f, -.24f, -.42f}','const int n = l ? 8 : 16; b.tint = {120, 112, 105}; mas::ell(b, 0, .50f, 1.75f, .52f, {{1, .0f}, {.96f, .03f}, {0, .04f}}, 20, L); mas::ell(b, 0, .62f, .80f, .74f, {{1, .0f}, {.96f, .05f}, {0, .06f}}, 16, L); b.tint = {}; b.box({-.33f, -.24f, -.42f}')
sub('roll(b, e * .46f, 1.10f, .21f, .30f, n + 4, L); roll(b, e * .98f, .24f, .20f, .30f, n + 4, L); roll(b, e * 1.92f, .46f, .15f, .18f, n + 4, L);','roll(b, e * .46f, 1.08f, .19f, .20f, n + 4, L); roll(b, e * .98f, .24f, .18f, .17f, n + 4, L); roll(b, e * 1.90f, .46f, .15f, .13f, n + 4, L);')
sub('    keys(M, c - 2.35f, 2); keys(M, c + 2.35f, 2);\n','')
# entablature of the arched window: returns over the pilasters, the beam between them deep in the shade
i=s.index('    std::vector<vec2> en{{c - 2.16f, 0}'); e=s.index('\n',i)
s=s[:i]+'''    const std::vector<vec2> en{{c - 2.16f, 0}, {c - 2.16f, -.20f}, {c + 2.16f, -.20f}, {c + 2.16f, 0}}; for (float q : {-1.f, 1.f}) { const float a = q < 0 ? c - 2.16f : c + hw - .02f, d = q < 0 ? c - hw + .02f : c + 2.16f; M.mould({{a, .4f}, {a, -.20f}, {d, -.20f}, {d, .4f}}, {{0, 0}, {.03f, 0}, {.03f, .10f}, {.05f, .12f}, {.05f, .24f}, {.09f, .31f}, {.09f, .36f}}, 59.23f); }
    M.mould(en, {{.0f, .36f}, {.20f, .37f}, {.20f, .47f}, {.25f, .57f}, {.25f, .60f}, {0, .63f}}, 59.23f); M.in(SOOT); M.b.quad({c - 2.4f, .45f, 59.59f}, {c + 2.4f, .45f, 59.59f}, {c + 2.4f, -.4f, 59.59f}, {c - 2.4f, -.4f, 59.59f}, L); M.b.quad({c - hw, .12f, 59.21f}, {c + hw, .12f, 59.21f}, {c + hw, .12f, 59.60f}, {c - hw, .12f, 59.60f}, L); M.b.quad({c - hw, .45f, 59.21f}, {c + hw, .45f, 59.21f}, {c + hw, .12f, 59.21f}, {c - hw, .12f, 59.21f}, L); M.in(); M.b.quad({c - 2.2f, -.2f, 59.86f}, {c + 2.2f, -.2f, 59.86f}, {c + 2.2f, .45f, 59.86f}, {c - 2.2f, .45f, 59.86f}, L);'''+s[e:]
# window over the porch: cornice no wider than its frame; larger cartouche
sub('l2{{c - 1.80f, 0}, {c - 1.80f, -.06f}, {c + 1.80f, -.06f}, {c + 1.80f, 0}}','l2{{c - 1.46f, 0}, {c - 1.46f, -.06f}, {c + 1.46f, -.06f}, {c + 1.46f, 0}}')
sub('M.box({c - 1.42f, -.05f, 56.72f}, {c + 1.42f, .02f, 57.10f}, L, mas::shade(ST, .5f));','M.box({c - 1.42f, -.05f, 56.72f}, {c + 1.42f, .02f, 57.10f}, L, mas::shade(ST, .40f));')
sub('M.put(cs.c_str(), c, -.12f, 62.02f, 0, 0, ST, .60f);','M.put(cs.c_str(), c, -.17f, 61.98f, 0, 0, ST, .96f);')
sub('mas::leaf(M.b, {s * (.36f + .22f * k), .02f + .02f * k}, s * (1.1f + .3f * k), .52f - .09f * k, .11f, .14f, s * (.5f - .5f * k), L); mas::leaf(M.b, {s * .40f, -.10f}, s * (1.9f + .2f * k), .40f - .06f * k, .07f, .10f, -s * .5f, L);','mas::leaf(M.b, {s * (.42f + .20f * k), .10f - .04f * k}, s * (.9f + .3f * k), .62f - .10f * k, .14f, .18f, s * (.6f - .5f * k), L); mas::leaf(M.b, {s * .44f, -.12f}, s * (1.8f + .3f * k), .58f - .08f * k, .11f, .15f, -s * .6f, L);')
# name in the frieze: cut, in the colour of the stone; door of light oak; dark window
sub('{172, 164, 148}, 1.38f','{190, 183, 167}, 1.38f'); sub('M_WOOD, {255, 206, 142}, 8); }','M_PAINT, {176, 128, 74}, 8); }'); sub('M_WOOD, {236, 186, 124}, 8)','M_PAINT, {164, 118, 68}, 8)')
sub('M.put("lw_pane", c, .22f, 50.62f, .96f, .82f);','w.put("lw_pane", fp(M.f, c, .22f, 50.62f), M.f.yaw, .96f, .82f, ST, 1, .5349f);')
sub('M.put("lw_pane", c, .30f, (47.64f + zt) / 2, hw, (zt - 47.64f) / 2);','w.put("lw_pane", fp(M.f, c, .30f, (47.64f + zt) / 2), M.f.yaw, hw, (zt - 47.64f) / 2, ST, 1, .5349f);')
open(p,'w').write(s)
