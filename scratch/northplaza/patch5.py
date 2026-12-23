R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def sub(f,pairs):
    s=open(R+f).read()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('tools/campus_layout.py',[('(24.44, 145.33, 5, "Dogwood")','(24.44, 145.33, 3, "Dogwood")'),('(30.85, 156.70), (30.82, 149.60)','(30.80, 156.86), (30.82, 149.60)'),('(30.87, 159.99)','(30.82, 159.92)')])
U='src/area_uppercampus.cpp'
sub(U,[
 ('{{17.3f, 156.18f, 31.29f, 157.30f}, {17.3f, 159.47f, 31.22f, 162.55f}}','{{17.3f, 156.35f, 30.8f, 157.33f}, {17.3f, 159.47f, 30.8f, 162.55f}}'),
 ('{r[2], r[3] + hi * 1.6f, zt + .002f}, M_CONCRETE, {96, 94, 92}, 16); }' if False else '{x + .006f, r[3] + hi * 1.6f, zt + .002f}, M_CONCRETE, {96, 94, 92}, 16); }','{x + .006f, r[3] + hi * 1.6f, zt + .002f}, M_CONCRETE, {214, 216, 214}, 16); }\n    groundBox(w, {30.7f, 160.4f, 45.9f}, {31.21f, 162.55f, 47.09f}, B, BT, 16 | 32); groundBox(w, {30.7f, 160.4f, 47.08f}, {31.27f, 162.55f, 47.212f}, M_JURA, {226, 232, 232}, 0);'),
 ('for (float y : {156.70f, 159.99f}) groundBox(w, {30.30f, y - .56f, 47.205f}, {31.38f, y + .56f, 47.32f}, M_CONCRETE, COPE);','for (float y : {156.86f, 159.92f}) { groundBox(w, {30.28f, y - .52f, 45.9f}, {31.24f, y + .52f, 47.215f}, B, BT, 16 | 32); groundBox(w, {30.24f, y - .565f, 47.205f}, {31.28f, y + .565f, 47.32f}, M_CONCRETE, COPE); }'),
 ('for (float y : {156.70f, 149.0f}) { groundBox','for (float y : {156.76f, 149.0f}) { groundBox'),
 ('const Tint RG{206, 158, 156};','const Tint RG{178, 168, 170};'),('const vec3 a{26.94f, 156.27f, 47.40f}, c{27.90f, 157.13f, 47.40f}; const float h = .175f','const vec3 a{26.94f, 156.33f, 47.40f}, c{27.90f, 157.19f, 47.40f}; const float h = .155f'),
 ('const float z = 47.575f, x0 = 27.04f, x1 = 27.80f, y0 = 156.36f, y1 = 157.04f;','const float z = 47.555f, x0 = 27.04f, x1 = 27.80f, y0 = 156.42f, y1 = 157.10f;'),
 ('{vec2{16.4f, 21.35f}, vec2{22.4f, 29.75f}}','{vec2{16.4f, 22.0f}, vec2{23.05f, 29.9f}}'),('Z(x.y)}, .92f, M_IRON, 1.05f)','Z(x.y)}, .92f, M_IRON, 1.0f)'),
 ('m.tint = {150, 178, 168};','m.tint = {92, 116, 108};'),
 ('{{-.66f, -.56f, .78f, -.545f}, {-.66f, .605f, .78f, .62f}, {-.66f, -.56f, -.645f, .62f}, {.765f, -.56f, .78f, .62f}, {.78f, .355f, 1.27f, .37f}}','{{-.66f, -.56f, 1.14f, -.545f}, {-.66f, .605f, 1.14f, .62f}, {-.66f, -.556f, -.654f, .616f}}'),
 ('m.tint = {150, 196, 228}; const int n = 9;','m.tint = {70, 152, 208}; const int n = 9;'),
 ('{222, 233, 228}, .16f, .12f); }','{200, 230, 228}, .16f, .12f); }'),
])
N='src/area_northplaza.cpp'
sub(N,[
 ('{uint8_t(g - 34), uint8_t(g - 8), uint8_t(g + 6)}); }','{uint8_t(g + 12), uint8_t(g + 32), uint8_t(g + 44)}); }'),
 ('bin(0, 5.92f, 153.97f, 176);','bin(0, 5.70f, 153.98f, 176);'),
 ('caulk({{34.66f, y}, {35.95f, y}}); for (float y : {170.19f, 171.22f, 173.78f}) caulk({{31.74f, y}, {33.60f, y}}); caulk({{34.66f, 171.22f}, {34.66f, 173.78f}}); caulk({{38.34f, 163.92f}, {40.86f, 163.92f}}); caulk({{34.65f, 159.47f}, {37.25f, 159.47f}}); caulk({{34.66f, 159.5f}, {34.66f, 160.5f}}, .006f); caulk({{37.255f, 157.2f}, {37.255f, 159.4f}}); caulk({{41.96f, 159.48f}, {41.96f, 162.86f}}, .006f);',
  'caulk({{34.69f, y}, {35.95f, y}}); for (float y : {170.15f, 171.19f, 173.87f}) caulk({{31.74f, y}, {33.66f, y}}); caulk({{34.69f, 171.19f}, {34.69f, 173.87f}}); caulk({{38.41f, 163.96f}, {40.88f, 163.96f}}); caulk({{34.69f, 159.42f}, {37.15f, 159.42f}}, .005f); caulk({{34.69f, 157.15f}, {34.69f, 159.42f}}, .005f); caulk({{31.4f, 159.42f}, {33.65f, 159.42f}}); caulk({{31.4f, 157.15f}, {34.69f, 157.15f}}, .006f); caulk({{33.66f, 156.11f}, {34.69f, 156.11f}}, .004f); caulk({{41.92f, 159.42f}, {41.92f, 162.93f}}, .006f);'),
 ('for (float y : {171.22f, 173.78f}) caulk(','for (float y : {171.19f, 173.87f}) caulk('),
 ('leaf(V(.035f, .515f, .01f), V(.28f, -.297f, .35f), V(.353f, .43f, .083f), .016f); leaf(V(-.005f, .515f, -.02f), V(.268f, -.297f, .35f), V(-.097f, .43f, -.44f), .016f);','leaf(V(.035f, .515f, .01f), V(.28f, -.297f, -.35f), V(.353f, .43f, -.083f), .016f); leaf(V(-.005f, .515f, -.02f), V(.268f, -.297f, -.35f), V(-.097f, .43f, -.44f), .016f);'),
 ('{"np_goldtree", 7, 1.72f, 1.15f, .05f, 1.6f, .62f, .022f, 17, .60f, 3900, .062f, .036f, .40f, {92, 78, 68}, {{206, 168, 112}, {190, 148, 96}, {216, 182, 128}, {172, 130, 86}}','{"np_goldtree", 6, 1.72f, 1.45f, .05f, 1.7f, .58f, .022f, 20, .60f, 4300, .062f, .036f, .42f, {92, 78, 68}, {{190, 156, 114}, {176, 140, 100}, {200, 170, 128}, {160, 124, 90}}'),
 ('for (int k = 0; k < 9; k++) { const float y = 162.6f + .58f * k; put("np_yew", (y < 164.4f ? -25.0f : -25.72f) + g.range(-.1f, .1f), y, g.range(.72f, .92f), {130, 140, 132}); if (y < 164.2f) put("np_yew", -24.0f + g.range(-.1f, .1f), y + .1f, g.range(.8f, 1.0f), {130, 140, 132}); }',
  'for (int k = 0; k < 9; k++) { const float y = 163.7f + .44f * k; put("np_yew", (y < 164.5f ? -25.1f : -25.74f) + g.range(-.1f, .1f), y, g.range(.50f, .86f), {150, 160, 146}); if (y < 164.2f) put("np_yew", -24.0f + g.range(-.1f, .1f), y + .1f, g.range(.8f, 1.0f), {150, 160, 146}); }'),
 ('put("np_lowherb", p.x, p.y, g.range(.42f, .62f), {214, 226, 210}, z); }','if (k % 3) put("np_lowherb", p.x, p.y, g.range(.34f, .52f), {150, 150, 128}, z); }'),
 ('Tint{122, 82, 62} : k % 5 == 1 ? Tint{176, 122, 86} : Tint{152, 100, 72}','Tint{112, 84, 70} : k % 5 == 1 ? Tint{168, 128, 100} : Tint{142, 106, 84}'),('normalize(o + vec3{g.gauss(), g.gauss(), g.gauss()} * .45f), .021f, .017f','normalize(o + vec3{g.gauss(), g.gauss(), g.gauss()} * .45f), .018f, .015f'),
 ('for (int i = 0; i < 10; i++) { const vec3 c = mix(mid, p, g.f())','for (int i = 0; i < 4; i++) { const vec3 c = mix(mid, p, g.f())'),('.055f, .022f, mul(Tint{118, 84, 62}','.042f, .018f, mul(Tint{104, 82, 66}'),
 ('plant(w, "juniper", q[0], q[1], q[2], q[3], {150, 170, 176}','plant(w, "juniper", q[0], q[1], q[2], q[3], {186, 208, 206}'),
 ('vec2{1.95f, 3.75f}, vec2{2.55f, 3.55f}, vec2{1.95f, 4.35f}, vec2{2.65f, 4.25f}, vec2{3.2f, 3.6f}','vec2{1.45f, 3.80f}, vec2{2.05f, 3.72f}, vec2{2.65f, 3.55f}, vec2{2.35f, 4.05f}, vec2{3.2f, 3.35f}'),
])
s=open(R+N).read(); a='M_CONCRETE, {108, 104, 100}); }      // joints across both ramps'; print(s.count(a)); s=s.replace(a,'M_CONCRETE, {196, 196, 192}); }      // joints across both ramps'); open(R+N,'w').write(s)
