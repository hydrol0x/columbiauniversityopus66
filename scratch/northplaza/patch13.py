R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def sub(f,pairs):
    s=open(R+f).read()
    for a,b,*n in pairs:
        n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('src/world.cpp',[('{M_WOOD, 1.6f, -.80f, 0, .5f, .555f, 1.447f, 3.14f, 40}','{M_WOOD, 1.6f, -.80f, 0, .5f, .511f, 1.273f, 2.42f, 40}')])
sub('src/area_northplaza.cpp',[
 ('KTOP{222, 206, 196}, DARKB{116, 84, 92}','KTOP{140, 120, 116}, DARKB{186, 180, 200}'),
 ('mul(Tint{118, 128, 140}, c)','mul(Tint{166, 180, 196}, c)'),
 ('M_PAINT, {206, 206, 200}, 16); } }','M_PAINT, {128, 128, 122}, 16); } }'),
 ('KTOP, .012f, .055f, .025f); rimJoints(w, p, z - .066f, 1.22f, .025f);','KTOP, .010f, .045f, .008f); rimJoints(w, p, z - .055f, 1.22f, .008f);'),
 ('LT{164, 236, 252}, DK{84, 126, 134};','LT{96, 186, 204}, DK{44, 84, 90};'),
 ('m.tint = {206, 250, 255}; for (int h','m.tint = {150, 232, 246}; for (int h'),
 ('vec2{-55.4f, 149.5f}, vec2{-80.2f, 149.5f}, vec2{-70.1f, 149.5f}','vec2{-55.2f, 150.1f}, vec2{-80.0f, 150.2f}, vec2{-69.9f, 150.15f}'),
 ('    m.tint = DK; m.cyl(C + D * (R + .004f)','''    // black specks of corrosion, mostly toward the left wing
    { Rng g(31); m.tint = {22, 34, 34}; for (int k = 0; k < 190; k++) { const float f = -1.5f + 3.0f * std::pow(g.f(), 1.4f), s = g.range(-.48f, .48f) * W, q = .0012f + .0045f * std::pow(g.f(), 3.f), a = g.range(0, 6.28f); const vec3 n = out(f) * -1.f, u = cross(A, n), o = P(R - .0011f, f, s); vec3 v[4]; for (int i = 0; i < 4; i++) v[i] = o + u * (q * std::cos(a + i * PI / 2) * g.range(.7f, 1.3f)) + A * (q * std::sin(a + i * PI / 2) * g.range(.7f, 1.4f)); face(v[0], v[1], v[2], v[3], n, n, {0, 0}, {q, q}, M_VERDIGRIS); } }
    m.tint = DK; m.cyl(C + D * (R + .004f)'''),
])
