R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def sub(f,pairs):
    s=open(R+f).read()
    for a,b,*n in pairs:
        n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('src/area_northplaza.cpp',[
 ('(90 - 23.5f * k) * PI / 180; return e + o * (.08f + R','(90 - 21.f * k) * PI / 180; return e + o * (.115f + R'),
 ('m.tube(p, .025f, 8, M_IRON);','m.tube(p, .025f, 10, M_IRON);'),
 ('m.tint = {150, 116, 70}; m.tube({a + U + vec3{0, 0, .0075f}, b + U + vec3{0, 0, .0075f}}, .0195f, 8, M_BRONZE);','m.tint = {112, 90, 62}; m.tube({a + U + vec3{0, 0, .0085f}, b + U + vec3{0, 0, .0085f}}, .0178f, 10, M_BRONZE);'),
 ('pier(-26.65f, 156.40f, -25.68f, 157.56f, 47.32f);','pier(-26.62f, 156.47f, -25.70f, 157.56f, 47.32f);'),
 ('    for (float y : {150.38f, 152.33f','''    // a flat ring of bright metal under every lamp that stands on a brick pier (516, 536, 572 to 580)
    for (auto& q : std::vector<vec3>{{-40.90f, 132.02f, 47.428f}, {-36.83f, 138.89f, 47.30f}, {-29.69f, 146.06f, 47.30f}, {-26.2f, 149.6f, 47.30f}, {-26.19f, 160.30f, 47.345f}, {-26.08f, 157.01f, 47.32f}, {30.80f, 156.86f, 47.32f}, {30.82f, 149.60f, 47.42f}, {30.92f, 145.84f, 47.42f}, {30.82f, 159.92f, 47.32f}, {31.0f, 175.35f, 47.42f}}) { m.frame({0, 0, 0}); m.tint = {208, 210, 212}; m.lathe({{.238f, -.01f}, {.236f, .010f}, {.226f, .015f}, {.10f, .020f}}, 28, q, M_ALU); m.tint = {}; }
    for (float y : {150.38f, 152.33f'''),
])
