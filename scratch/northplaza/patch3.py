import re
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def sub(f,pairs):
    s=open(R+f).read()
    for a,b in pairs:
        assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('tools/campus_layout.py',[
 ('13, 16.6, 20.2, 23.8): add("bandx", "cepsr"','13, 16.6, 19.7, 23.2): add("bandx", "cepsr"'),
 ('add("ivy", "garden", poly((19.0, 147.4), (22.4, 148.3), (26.6, 148.1), (28.2, 146.6), (30.8, 146.2), (30.8, 142.6), (24.2, 142.6), (22.6, 143.6)))',
  'add("lawn", "garden", poly((17.9, 147.4), (18.4, 148.1), (19.5, 148.7), (21.3, 148.9), (26.8, 148.7), (28.0, 147.6), (28.9, 146.3), (30.8, 145.6), (30.8, 142.2), (23.6, 142.2), (21.9, 143.9))); add("mulch", "garden", Point(24.44, 145.33).buffer(1.05))      # level stone border towards the walk, lawn with one small tree (564, 568, 578)\nadd("limestone", "cepsr", poly((26.85, 149.75), (23.9, 149.8), (21.0, 150.0), (18.8, 149.9), (17.3, 149.3), (16.4, 148.7), (17.9, 147.4), (18.4, 148.1), (19.5, 148.7), (21.3, 148.9), (26.85, 148.7)))'),
 ('stair((27.4, 149.6, 27.9, 156.3), "W", "eland", "cepsr", "limestone"); stair((31.1, 146.6, 32.0, 156.3), "W", "eng", "eland", "limestone")',
  'stair((26.93, 149.5, 28.03, 156.2), "W", "eland", "cepsr", "limestone"); STAIRS[-1]["tint"] = [196, 178, 176]; stair((30.6, 146.6, 32.0, 156.2), "W", "eng", "eland", "limestone"); STAIRS[-1]["tint"] = [196, 178, 176]      # broad treads of pinkish stone (578, 580)'),
 ('(30.92, 156.52), (30.94, 149.45), (30.92, 145.84), (30.95, 159.95)','(30.85, 156.70), (30.82, 149.60), (30.92, 145.84), (30.87, 159.99)'),
 ('(-46.4, 142.1','(24.44, 145.33, 5, "Dogwood"), (-46.4, 142.1'),
])
sub('src/area_uppercampus.cpp',[
 # NE pier flush with the ledge
 ('groundBox(w, {30.05f, 174.70f, 45.9f}, {31.21f, 175.98f, 47.29f}, B, BT, 16 | 32); groundBox(w, {30.0f, 174.64f, 47.28f}, {31.27f, 176.04f, 47.42f}, M_CONCRETE, COPE);',
  'groundBox(w, {30.05f, 174.70f, 45.9f}, {31.275f, 175.98f, 47.29f}, B, BT, 16 | 32); groundBox(w, {30.0f, 174.64f, 47.28f}, {31.33f, 176.04f, 47.42f}, M_CONCRETE, COPE);'),
 ('{{17.3f, 156.35f, 31.0f, 157.33f}, {17.3f, 159.47f, 31.2f, 162.55f}}','{{17.3f, 156.18f, 31.29f, 157.24f}, {17.3f, 159.47f, 31.22f, 162.55f}}'),
 ('for (vec2 q : {vec2{30.9f, 156.85f}, vec2{31.2f, 160.1f}, vec2{30.95f, 149.5f}, vec2{31.4f, 145.6f}}) { groundBox(w, {q.x - .6f, q.y - .5f, 45.9f}, {q.x + .6f, q.y + .5f, 47.30f}, B, BT, 16 | 32); groundBox(w, {q.x - .67f, q.y - .57f, 47.28f}, {q.x + .67f, q.y + .57f, 47.42f}, M_CONCRETE, COPE); } low({{19.3f, 147.2f}, {22.4f, 148.4f}, {26.6f, 148.2f}, {28.2f, 146.7f}, {30.9f, 146.3f}, {30.9f, 142.5f}, {23.4f, 142.5f}}, 47.3f);',
  '''for (vec2 q : {vec2{30.82f, 149.58f}, vec2{31.4f, 145.6f}}) { groundBox(w, {q.x - .49f, q.y - .44f, 45.9f}, {q.x + .49f, q.y + .44f, 47.30f}, B, BT, 16 | 32); groundBox(w, {q.x - .54f, q.y - .49f, 47.28f}, {q.x + .54f, q.y + .49f, 47.42f}, M_CONCRETE, COPE); }
    for (float y : {156.70f, 159.99f}) groundBox(w, {30.30f, y - .56f, 47.205f}, {31.38f, y + .56f, 47.32f}, M_CONCRETE, COPE);      // flat caps under the lamps, laid on the ledges (572, 574, 582)
    // a course of brick and a cap at either end of the upper steps; on the northern one a bronze tablet on a block of rough red granite (572, 578)
    for (float y : {156.70f, 149.0f}) { groundBox(w, {26.85f, y - .48f, 46.7f}, {27.95f, y + .48f, 47.30f}, B, BT, 16 | 32); groundBox(w, {26.80f, y - .54f, 47.285f}, {28.0f, y + .54f, 47.41f}, M_CONCRETE, COPE); }
    { const Tint RG{206, 158, 156}; m.frame({0, 0, 0}); m.tint = RG; const vec3 a{26.94f, 156.27f, 47.40f}, c{27.90f, 157.13f, 47.40f}; const float h = .175f, e = .035f; const vec3 lo[4] = {a, {c.x, a.y, a.z}, c, {a.x, c.y, a.z}}, up[4] = {{a.x + e, a.y + e, a.z + h}, {c.x - e, a.y + e, a.z + h}, {c.x - e, c.y - e, a.z + h}, {a.x + e, c.y - e, a.z + h}}; for (int k = 0; k < 4; k++) m.quad(lo[k], lo[(k + 1) % 4], up[(k + 1) % 4], up[k], M_PINKGRANITE); m.quad(up[0], up[1], up[2], up[3], M_PINKGRANITE);
      const float z = 47.575f, x0 = 27.04f, x1 = 27.80f, y0 = 156.36f, y1 = 157.04f; m.tint = {92, 84, 84}; m.box({x0, y0, z}, {x1, y1, z + .012f}, M_BRONZE, 16); m.tint = {168, 146, 132}; for (int k = 0; k < 2; k++) { m.box({k ? x1 - .014f : x0, y0, z + .011f}, {k ? x1 : x0 + .014f, y1, z + .019f}, M_BRONZE, 16); m.box({x0, k ? y1 - .014f : y0, z + .011f}, {x1, k ? y1 : y0 + .014f, z + .019f}, M_BRONZE, 16); }
      m.tint = {140, 126, 118}; for (auto& r : std::vector<std::array<float, 4>>{{.135f, .16f, .52f, .022f}, {.30f, .06f, .62f, .070f}, {.43f, .20f, .48f, .024f}, {.56f, .12f, .56f, .022f}, {.63f, .16f, .52f, .022f}}) { int n = int(r[2] / (r[3] * .80f)); for (int k = 0; k < n; k++) if ((k * 7 + int(r[0] * 100)) % 9) { const float y = y1 - r[1] - r[3] * .80f * k; m.box({x0 + r[0], y - r[3] * .52f, z + .011f}, {x0 + r[0] + r[3], y, z + .015f}, M_BRONZE, 16); } } m.tint = {}; }      // its words cannot be read in the film: rows of raised marks
    copedWall(w, {{28.33f, 147.75f}, {29.4f, 146.72f}, {30.75f, 146.12f}}, .92f, 45.9f, {47.3f}, B, BT, M_CONCRETE, COPE, .14f, .05f); low({{30.9f, 145.2f}, {30.9f, 142.5f}, {28.5f, 142.5f}}, 47.3f);'''),
 ('for (float y : {157.5f, 159.45f}) { pipeRail(w, {18.0f, y, 47.18f}, {31.2f, y, 46.32f}, .92f, M_IRON, 1.9f); }',
  'for (float y : {157.40f, 159.40f}) for (auto& x : {vec2{16.4f, 21.35f}, vec2{22.4f, 29.75f}}) { auto Z = [](float q) { return 47.2f - .92f * clampf((q - 17.6f) / 14.f, 0, 1); }; pipeRail(w, {x.x, y, Z(x.x)}, {x.y, y, Z(x.y)}, .92f, M_IRON, 1.05f); }      // two lengths with a gap, posts every metre (572, 574)'),
 ('for (float y : {149.9f, 151.5f, 153.1f, 154.7f, 156.1f}) { pipeRail(w, {26.9f, y, 47.2f}, {28.35f, y, 46.8f}, .92f, M_IRON, 1.4f); pipeRail(w, {30.7f, y, 46.8f}, {32.4f, y, 46.28f}, .92f, M_IRON, 1.6f); }',
  'for (float y : {149.93f, 152.0f, 154.07f, 156.05f}) { pipeRail(w, {26.84f, y, 47.2f}, {28.6f, y, 46.8f}, .92f, M_IRON, 1.8f); pipeRail(w, {30.4f, y, 46.8f}, {32.25f, y, 46.28f}, .92f, M_IRON, 1.9f); }'),
 ('m.tint = {158, 152, 144}; for (; next','m.tint = {186, 181, 174}; for (; next'),
 ('t.ink = {104, 138, 110}','t.ink = {74, 92, 72}'),
 ('m.frame({35.76f, 153.19f, z + .009f}, -PI / 2); m.tint = {};','m.frame({35.76f, 153.19f, z + .009f}, -PI / 2); m.tint = {150, 178, 168};'),
])
s=open(R+'src/area_uppercampus.cpp').read()
print(s.count('M_VERDIGRIS); } m.frame({0, 0, 0}); }'))
