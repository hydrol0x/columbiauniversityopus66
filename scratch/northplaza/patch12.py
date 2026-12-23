R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def sub(f,pairs):
    s=open(R+f).read()
    for a,b,*n in pairs:
        n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('src/area_northplaza.cpp',[
 ('{.062f, .560f}, {.060f, .69f}}','{.062f, .560f}, {.060f, .635f}}'),
 ('const Tint LT{176, 250, 240}, DK{92, 140, 132};','const Tint LT{164, 236, 252}, DK{84, 126, 134};'),
 ('m.tint = {226, 255, 250}; for (int h','m.tint = {206, 250, 255}; for (int h'),
 ('bin(2, -41.83f, 158.22f, 90); bin(1, -41.83f, 159.15f, 90); bin(0, -41.83f, 160.08f, 90);','bin(2, -41.88f, 157.96f, 90); bin(1, -41.90f, 158.92f, 90); bin(0, -41.92f, 159.87f, 90);'),
])
s=open(R+'src/area_northplaza.cpp').read(); i=s.index('    { Rng g(19); const int n = 22;'); j=s.index('    const float az = 117.8f',i)
s=s[:i]+'''    { Rng g(19); const int n = 46, H = 8; std::vector<vec3> r[H]; auto lump = [&](float a, float h) { return .012f * std::sin(3 * a + 1) + .006f * std::sin(5 * a + 4 * h) + .007f * std::sin(9 * a + 11 * h) + .005f * std::sin(14 * a - 17 * h + 2); }; for (int l = 0; l < H; l++) for (int k = 0; k < n; k++) { const bool in = l && l < H - 1; const float h = float(l) / (H - 1), a = 2 * PI * (k + (in ? g.range(-.3f, .3f) : 0)) / n, q = .276f + .020f * std::sin(PI * std::min(h * 1.15f, 1.f)) + lump(a, h) + (in ? g.range(-.0065f, .0045f) : 0); r[l].push_back(O + vec3{q * std::cos(a), q * std::sin(a), .286f + .162f * h + (in ? g.range(-.007f, .007f) : 0)}); }
      m.tint = {112, 116, 112}; for (int l = 0; l + 1 < H; l++) for (int k = 0; k < n; k++) { const int e = (k + 1) % n; if (g.f() < .5f) { m.tri(r[l][k], r[l][e], r[l + 1][e], M_GRANITE); m.tri(r[l][k], r[l + 1][e], r[l + 1][k], M_GRANITE); } else { m.tri(r[l][k], r[l][e], r[l + 1][k], M_GRANITE); m.tri(r[l][e], r[l + 1][e], r[l + 1][k], M_GRANITE); } }
      std::vector<vec3> t; for (auto& q : r[H - 1]) t.push_back(q + (O + vec3{0, 0, .455f} - q) * .05f); for (int k = 0; k < n; k++) { const int e = (k + 1) % n; m.quad(r[H - 1][k], r[H - 1][e], t[e], t[k], M_GRANITE); } m.tint = {160, 166, 158}; m.poly(t, M_GRANITE); }
'''+s[j:]; open(R+'src/area_northplaza.cpp','w').write(s)
sub('shaders/gbuffer.frag',[
 ('g0 = .0019 + .0032 * lift;','g0 = .0031 + .0030 * lift;'),
 ('alb = q * gr * mix(1., .86 + .28 * h1, seen) * mix(vec3(1.), mix(vec3(.96, 1., 1.05), vec3(1.07, 1., .92), h2), seen); alb *= 1. - .30 * smoothstep(.62, .92, vnoise(vP.xy * vec2(1.1, .35) + 23.));',
  'alb = q * gr * mix(1., .925 + .15 * h1, seen) * mix(vec3(1.), mix(vec3(.975, 1., 1.03), vec3(1.035, 1., .96), h2), seen); alb *= 1. - .20 * smoothstep(.60, .92, vnoise(vec2(vP.x * 2.3 + sid.y, vP.y * .8))) - .13 * smoothstep(.016, .0, d.x);'),
])
