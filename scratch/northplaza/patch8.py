R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def sub(f,pairs):
    s=open(R+f).read()
    for a,b,*n in pairs:
        n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+f,'w').write(s)
N='src/area_northplaza.cpp'; s=open(R+N).read()
i=s.index('    pier(-26.95f, 156.62f'); j=s.index('\n',i)
s=s[:i]+'    pier(-26.65f, 156.40f, -25.68f, 157.56f, 47.32f); pier(-26.68f, 159.52f, -25.66f, 160.72f, 47.345f);      // the ledge that runs on from the northern one and the planter behind it are in b_cepsr.cpp'+s[j:]
i=s.index("    // bed north of the ramp: brick wall under a broad cap"); j=s.index('\n',s.index('rimJoints',i))+1; s=s[:i]+s[j:]
open(R+N,'w').write(s)
sub(N,[
 ('stand("np_cube", -26.75f, 168.65f, 0); stand("np_chest", -26.65f, 174.9f, 0);','stand("np_cube", -27.20f, 167.60f, 0); stand("np_chest", -27.25f, 174.2f, 0);'),
 ('put("np_goldtree", -26.75f, 168.65f, 1.35f','put("np_goldtree", -27.20f, 167.60f, 1.35f'),
 ('put("np_lowherb", -26.75f + .38f * std::cos(k * .52f), 168.65f + .38f','put("np_lowherb", -27.20f + .38f * std::cos(k * .52f), 167.60f + .38f'),
 ('for (vec2 q : {vec2{-26.25f, 160.2f}, vec2{-36.55f, 145.8f}})','for (vec2 q : {vec2{-36.55f, 145.8f}})'),
 ('(y < 164.5f ? -25.1f : -25.74f) + g.range(-.1f, .1f), y, y > 165.6f ? g.range(.44f, .60f) : g.range(.62f, .84f)','(y < 164.5f ? -25.3f : -25.66f) + g.range(-.08f, .08f), y, y > 165.6f ? g.range(.50f, .62f) : g.range(.76f, .98f)'),
])
sub('tools/campus_layout.py',[('add("mulch", "cbed", R(-26.0, 160.8, -20.3, 173.4)); ',''),('(-26.45, 160.2), (-26.45, 156.95), (30.80, 156.86)','(-26.19, 160.30), (-26.08, 157.01), (30.80, 156.86)')])
sub('src/b_cepsr.cpp',[(' bed("plaza", -26.90f, 159.80f, -26.58f, 165.90f, 46.90f);','')])
