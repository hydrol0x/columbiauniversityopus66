R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def sub(f,pairs):
    s=open(R+f).read()
    for a,b,*n in pairs:
        n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('tools/campus_layout.py',[('STAIRS[-1]["tint"] = [196, 178, 176]','STAIRS[-1]["tint"] = [180, 170, 176]',2)])
U='src/area_uppercampus.cpp'
sub(U,[
 ('copedWall(w, p, .38f, zb, {zt}, B, BT, M_CONCRETE, COPE, .14f, .05f); };','copedWall(w, p, .38f, zb, {zt}, B, BT, CP, CPT, .14f, .05f); };'),
 ('auto& m = w.st; const Mat B = M_BRICK_RED; const Tint BT{208, 182, 180};\n    auto low','auto& m = w.st; const Mat B = M_BRICK_RED, CP = M_JURA; const Tint BT{208, 182, 180}, CPT{226, 220, 214};      // copings of smooth pale stone (578, 660)\n    auto low'),
 ('{31.33f, 176.04f, 47.42f}, M_CONCRETE, COPE)','{31.33f, 176.04f, 47.42f}, CP, CPT)'),
 ('{q.x + .54f, q.y + .49f, 47.42f}, M_CONCRETE, COPE)','{q.x + .54f, q.y + .49f, 47.42f}, CP, CPT)'),
 ('{31.28f, y + .565f, 47.32f}, M_CONCRETE, COPE)','{31.28f, y + .565f, 47.32f}, CP, CPT)'),
 ('{28.0f, y + .54f, 47.41f}, M_CONCRETE, COPE)','{28.0f, y + .54f, 47.41f}, CP, CPT)'),
 ('.92f, 45.9f, {47.3f}, B, BT, M_CONCRETE, COPE, .14f, .05f);','.92f, 45.9f, {47.3f}, B, BT, CP, CPT, .14f, .05f);'),
 ('t.ink = {74, 92, 72}; t.m = M_VERDIGRIS;','t.ink = {72, 104, 84}; t.m = M_PAINT;'),
 ('m.tint = {92, 116, 108};','m.tint = {58, 122, 102};'),
 ('{a.x + n.x, a.y + n.y, dz}, M_VERDIGRIS); };','{a.x + n.x, a.y + n.y, dz}, M_PAINT); };'),
 ('q.push_back({p.x, p.y, .004f}); m.poly(q, M_VERDIGRIS); }','q.push_back({p.x, p.y, .004f}); m.poly(q, M_PAINT); m.tint = {40, 84, 72}; for (float e : {-1.f, 1.f}) for (int k = 0; k < 7; k++) { const float x0 = e * (.03f + .042f * k), x1 = e * (.05f + .046f * k); bar({x0, -.24f}, {x1, .16f - .012f * k}, .0035f, .005f); } }'),
])
N='src/area_northplaza.cpp'
sub(N,[
 ('for (auto& q : std::vector<vec3>{{151.5f, .62f, .020f}, {152.2f, .95f, .026f}, {153.25f, .55f, .018f}, {153.9f, 1.0f, .022f}}) line({{34.56f, q.x}, {34.56f, q.x + q.y}}, q.z, C, {226, 224, 222}, .005f);',
  '''line({{34.565f, 151.42f}, {34.565f, 154.96f}}, .034f, C, {104, 96, 90}, .0035f); for (auto& q : std::vector<vec3>{{151.45f, .24f, .020f}, {151.71f, .33f, .025f}, {152.08f, .16f, .018f}, {152.31f, .10f, .014f}, {152.75f, .28f, .024f}, {153.05f, .22f, .018f}, {153.36f, .12f, .021f}, {153.72f, .09f, .013f}, {154.05f, .31f, .025f}, {154.39f, .21f, .020f}, {154.63f, .30f, .026f}}) line({{34.565f, q.x}, {34.567f, q.x + q.y}}, q.z, C, {206, 194, 188}, .0055f);
    quadW(w, {36.985f, 152.76f, 46.2845f}, {39.22f, 152.76f, 46.2845f}, {39.22f, 153.80f, 46.2845f}, {36.985f, 153.80f, 46.2845f}, C, {232, 208, 194}); line({{36.985f, 152.76f}, {37.4f, 152.78f}, {37.9f, 152.71f}, {39.2f, 152.76f}}, .006f, C, {104, 92, 86}, .006f); line({{36.985f, 153.80f}, {37.6f, 153.83f}, {38.2f, 153.77f}, {39.2f, 153.80f}}, .006f, C, {104, 92, 86}, .006f);      // broken mortar along the seal and a warmer patch behind it (676)'''),
 ('vec2{37.5f, 153.2f}, vec2{-30.8f, 155.3f}','vec2{37.55f, 153.02f}, vec2{-30.8f, 155.3f}'),
 ('M_PAINT, q.x < -30 ? Tint{128, 98, 100} : Tint{70, 64, 64}); }','M_PAINT, q.x < -30 ? Tint{128, 98, 100} : q.y == 153.02f ? Tint{116, 82, 80} : Tint{70, 64, 64}); }'),
 ('m.tint = {92, 84, 84}; std::vector<vec3> c;','m.tint = q.x > 20 ? Tint{120, 104, 98} : Tint{104, 70, 74}; std::vector<vec3> c;'),
 ('for (int k = 0; k < 5; k++) put("np_stalks", g.range(26.2f, 29.0f), g.range(163.3f, 164.2f), g.range(1.6f, 2.4f), {214, 196, 160});','for (int k = 0; k < 3; k++) put("np_stalks", 26.4f + .8f * k, 163.9f, g.range(1.3f, 1.8f), {196, 220, 176});'),
 ('turf({44.0f, 154.4f}, {44.0f, 152.0f}, 2);','turf({44.0f, 154.4f}, {44.0f, 152.0f}, 2); turf({40.6f, 158.55f}, {37.7f, 158.55f}, 5);'),
 ('{190, 200, 214}); } };','{160, 178, 206}); } };'),
])
