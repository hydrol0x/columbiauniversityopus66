R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def sub(f,pairs):
    s=open(R+f).read()
    for a,b,*n in pairs:
        n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('tools/campus_layout.py',[
 ('def z_wramp(x, y):  return lerp(x, [-27.3, -16], [46.92, 47.2])','def z_wramp(x, y):  return lerp(x, [-26.6, -16], [46.9, 47.2])'),
 ('R(-27.3, 157.35, -16, 159.6)); add("bandx", "wramp", R(-27.3, 157.35, -26.05, 159.6))','R(-26.6, 157.35, -16, 159.6)); add("bandx", "wramp", R(-26.6, 157.35, -25.05, 159.6))'),
 ('-26.15 if y > 160 else -27.2','-26.15 if y > 160 else -26.6'),
 ('add("ivy", "garden", R(-28.5, 123.4, -20, 157.5)','add("mulch", "garden", R(-28.5, 123.4, -20, 157.5)'),
 ('((-40.48, 131.77),','((-40.92, 132.06),') if False else ('(-40.48, 131.77)','(-40.90, 132.02)'),
])
U='src/area_uppercampus.cpp'
sub(U,[('t.ink = {72, 104, 84};','t.ink = {50, 80, 64};')])
N='src/area_northplaza.cpp'
s=open(R+N).read(); a='const Tint BT{196, 128, 116}, CAP{236, 230, 214}; const Mat B = M_BRICK_RED;'; assert s.count(a)==1
i=s.index(a); j=s.index('// one-storey head of the lift',i); blk=s[i:j]
print(blk.count('C, CAP'))
blk=blk.replace('B, BT, C, CAP','B, BT, M_JURA, CAP').replace(a,'const Tint BT{196, 128, 116}, CAP{228, 220, 206}; const Mat B = M_BRICK_RED;')
blk=blk.replace('boxW(w, {-33.95f, 133.95f, 47.30f}, {-33.2f, 134.65f, 47.40f}, C, CAP);','boxW(w, {-41.38f, 131.44f, 47.30f}, {-40.40f, 132.43f, 47.428f}, M_JURA, CAP);')
s=s[:i]+blk+s[j:]; open(R+N,'w').write(s)
sub(N,[
 ('vec2{-30.8f, 155.3f}, vec2{-28.3f, 159.0f}','vec2{-30.57f, 155.95f}, vec2{-27.05f, 158.75f}'),
 ('q.x < -30 ? Tint{128, 98, 100}','q.x < -30 ? Tint{100, 82, 84}'),
 ('6, 1.72f, 1.45f, .05f, 1.7f, .58f, .022f, 20, .60f, 4300, .062f, .036f, .42f','6, 1.72f, 1.45f, .05f, 1.7f, .58f, .022f, 24, .60f, 7600, .066f, .040f, .40f'),
 ('k % 3 == 1 ? Tint{206, 186, 156} : Tint{}','k % 3 == 1 ? Tint{180, 200, 164} : Tint{}'),
 ('g.range(.50f, .86f), {150, 160, 146}','y > 165.6f ? g.range(.44f, .60f) : g.range(.62f, .84f), {150, 160, 146}'),
])
s=open(R+N).read(); i=s.index('    for (int k = 0; k < 132; k++) { const int c ='); j=s.index('\n    for (int k = 0; k < 10; k++) { const float x = -23.6f',i)
new='''    for (int k = 0; k < 230; k++) { const int c = k < 40 ? 0 : k < 56 ? 1 : k < 140 ? 2 : 3; const float x = c == 0 ? g.range(-31.8f, -28.9f) : c == 1 ? g.range(-36.2f, -35.0f) : c == 2 ? g.range(-28.9f, -25.0f) : g.range(-28.6f, -18.6f), y = c == 0 ? g.range(135.4f, 138.3f) : c == 1 ? g.range(135.0f, 138.4f) : c == 2 ? g.range(138.4f, 145.4f) : g.range(145.6f, 149.2f); if (c == 3 && y - 145.6f > (x + 28.6f) * .9f + 1.2f) continue; if (length(vec2{x + 24.1f, y - 147.5f}) < .5f || length(vec2{x + 20.7f, y - 147.7f}) < .5f) continue;
        const float u = g.f(); const uint8_t d = uint8_t(g.i(36)); if (u < .50f) put("np_lowherb", x, y, g.range(.8f, 1.3f), {uint8_t(150 + d), uint8_t(146 + d), 96}); else if (u < .86f) plant(w, "haze", x, y, g.range(.28f, .42f), g.range(.28f, .50f), {uint8_t(176 + d), uint8_t(168 + d), 134}, w.groundZ(x, y)); else put(c == 1 ? "np_drystalks" : "np_stalks", x, y, g.range(.55f, .85f), {176, 190, 150}); }'''
s=s[:i]+new+s[j:]; s=s.replace('put("np_lowherb", x, y, g.range(1.8f, 2.6f), {206, 255, 230}); }','put("np_lowherb", x, y, g.range(1.4f, 2.0f), {168, 176, 120}); }')
s=s.replace('g.range(.24f, .40f), {uint8_t(200 + g.i(40)), 255, 110});','g.range(.24f, .40f), {uint8_t(170 + g.i(40)), 220, 100});')
a='    for (vec3 q : {vec3{-35.6f, 130.7f, .50f}'; assert s.count(a)==1
s=s.replace(a,'    for (int k = 0; k < 170; k++) { const float x = g.range(-43.0f, -34.8f), y = g.range(125.6f, 131.8f); if (x < -40.7f && y > 129.2f) continue; if (length(vec2{x + 40.9f, y - 132.02f}) < .8f) continue; put("np_liriope", x, y, g.range(.9f, 1.4f), {255, uint8_t(236 + g.i(18)), 196}); }\n'+a)
open(R+N,'w').write(s)
