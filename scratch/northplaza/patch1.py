import re
def sub(path,pairs):
    t=open(path).read()
    for a,b in pairs:
        assert t.count(a)==1,(path,t.count(a),a[:90]); t=t.replace(a,b)
    open(path,'w').write(t)
# ---- layout
sub('tools/campus_layout.py',[
 ('R(21, 162.6, 31.4, 164.4), R(27.9, 164.4, 31.4, 175.2)','R(21, 161.7, 30.56, 164.4), R(27.6, 164.4, 30.56, 175.6)'),
 ('add("lawn", "lawnbed", R(37.5, 146.7, 47.5, 159.3).difference(Point(35.2, 153).buffer(5.3, 32)))','add("lawn", "lawnbed", R(37.5, 146.7, 47.5, 159.3).difference(Point(36.30, 153.22).buffer(3.52, 32)))'),
 ('add("ivy", "cbed", Polygon(COPING_W + [(-3, 152), (-20, 140)])','add("concrete", "cbed", Polygon(COPING_W + [(-3, 152), (-20, 140)])'),
 ('add("ivy", "cbed", Polygon(COPING_E + [(20, 142), (4, 151)])','add("concrete", "cbed", Polygon(COPING_E + [(20, 142), (4, 151)])'),
 ('add("concrete", "ring", RC.buffer(27.0, 48)','add("bandx", "ring", RC.buffer(26.9, 48)'),
 ('STAIRS[-1]["tint"] = [214, 206, 200]','STAIRS[-1]["tint"] = [166, 164, 174]'),
 ('(-26.45, 160.2), (-26.45, 156.95)): pt("lamp", x, y, top=51.92)','(-26.45, 160.2), (-26.45, 156.95), (30.92, 156.52), (30.94, 149.45), (30.92, 145.84), (30.95, 159.95), (31.0, 175.35)): pt("lamp", x, y, top=51.26)'),
 ('for x, y in ((-15.8, 156.63), (16.62, 156.67), (30.92, 156.52), (30.94, 149.45), (30.92, 145.84), (30.95, 159.95), (30.83, 182.76), (36.92, 142.1)): pt("lamp", x, y, t="c", s=1.08)','for x, y in ((-15.8, 156.63), (16.62, 156.67), (36.92, 142.1)): pt("lamp", x, y, t="c", s=1.08)\npt("lamp", 30.83, 182.76, top=50.14)'),
])
# ---- upper campus objects
sub('src/area_uppercampus.cpp',[
 ('COPE{226, 220, 208}','COPE{234, 231, 226}'),
 ('const Mat B = M_BRICK_RED; const Tint BT{196, 150, 146};\n    auto low','const Mat B = M_BRICK_RED; const Tint BT{208, 182, 180};\n    auto low'),
 ('{zt}, B, BT, M_CONCRETE, COPE, .10f, .05f); };','{zt}, B, BT, M_CONCRETE, COPE, .14f, .05f); };'),
 ('    low({{21.2f, 162.7f}, {29.4f, 162.7f}, {31.5f, 162.7f}, {31.5f, 175.3f}, {28.0f, 175.3f}}, 47.75f);\n','''    // bed along Schapiro's east wall: high where the hydrangeas stand, then low; the broad ledge of the ramp goes on round the corner below it, up to the pier with the lamp (572, 640, 650, 652)
    low({{21.2f, 161.66f}, {25.2f, 161.66f}}, 47.85f); low({{25.2f, 161.66f}, {30.56f, 161.66f}, {30.56f, 175.66f}, {27.7f, 175.66f}}, 47.48f);
    { const Tint LS{226, 232, 232}; groundBox(w, {30.70f, 162.5f, 45.9f}, {31.21f, 174.72f, 47.09f}, B, BT, 16 | 32); groundBox(w, {30.70f, 162.5f, 47.08f}, {31.27f, 174.72f, 47.212f}, M_JURA, LS, 8); for (float y = 163.9f; y < 174; y += 1.52f) groundBox(w, {30.72f, y - .005f, 47.085f}, {31.274f, y + .005f, 47.2145f}, M_CONCRETE, {236, 236, 230}, 16);
      groundBox(w, {30.05f, 174.70f, 45.9f}, {31.21f, 175.98f, 47.29f}, B, BT, 16 | 32); groundBox(w, {30.0f, 174.64f, 47.28f}, {31.27f, 176.04f, 47.42f}, M_CONCRETE, COPE); }
'''),
 # round terrace
 ('copedWall(w, a, .40f, 45.9f, {47.88f}, B, BT, M_CONCRETE, COPE, .08f, .04f); { float run = 0, next = .6f;','copedWall(w, a, .50f, 45.9f, {47.62f}, B, BT, M_CONCRETE, COPE, .14f, .04f); { float run = 0, next = .11f;'),
 ('arc(RC, 26.8f, -7, 176, 78)','arc(RC, 26.75f, -7, 176, 78)'),
 ('m.box({-.03f, -.19f, 48.42f}, {L + .03f, .19f, 48.68f}, M_CONCRETE); m.tint = {206, 200, 186}; for (; next < run + L; next += 2.12f) m.box({next - run - .43f, -.13f, 47.88f}, {next - run + .43f, .13f, 48.42f}, M_CONCRETE, 16 | 32);','m.box({-.03f, -.08f, 48.42f}, {L + .03f, .30f, 48.68f}, M_CONCRETE); m.box({-.03f, -.06f, 47.60f}, {L + .03f, .34f, 47.87f}, M_CONCRETE, 16); m.tint = {158, 152, 144}; for (; next < run + L; next += 1.90f) m.box({next - run - .40f, -.02f, 47.86f}, {next - run + .40f, .24f, 48.42f}, M_CONCRETE, 16 | 32);'),
 # lift house
 ('{-27.6f, 135.0f, 50.22f}, M_BRICK_HALL, {176, 156, 168}, 16)','{-27.6f, 135.0f, 50.22f}, M_BRICK_HALL, {180, 176, 200}, 16)'),
 # bench and lawn wall
 ('low({{37.35f, 156.9f}, {37.35f, 159.2f}, {47.45f, 159.2f}, {47.45f, 146.6f}, {37.35f, 146.6f}, {37.35f, 149.1f}}, zc);','low({{37.35f, 156.6f}, {37.35f, 159.2f}, {47.45f, 159.2f}, {47.45f, 146.6f}, {37.35f, 146.6f}, {37.35f, 149.84f}}, zc);'),
 ('{35.4f, 181.6f, 10}, {35.1f, 185.2f, 40}, {35.4f, 177.6f, 70}, {32.4f, 180.0f, 25}','{35.6f, 183.25f, 10}, {35.9f, 179.4f, 40}, {35.7f, 176.2f, 70}'),
 ('{{-7.5f, 154.7f, 10}','{{-7.4f, 154.5f, 10}, {19.1f, 150.9f, 25}'),
])
t=open('src/area_uppercampus.cpp').read()
# sign, louvre and lights of the lift house
i=t.index('    { Wall f(w, -27.6f, 135.02f, PI); f.box(3.98f, 4.60f'); j=t.index('\n',i); old=t[i:j]
new=old
for a,b in (('f.box(3.98f, 4.60f, -.03f','f.box(4.50f, 5.12f, -.03f'),('4.12f + k * .075f, 4.18f + k * .075f','4.64f + k * .075f, 4.70f + k * .075f'),('{{4.30f, 48.60f, 4.36f, 48.72f}, {4.24f, 48.50f, 4.30f, 48.60f}, {4.32f, 48.44f, 4.46f, 48.50f}}','{{4.82f, 48.60f, 4.88f, 48.72f}, {4.76f, 48.50f, 4.82f, 48.60f}, {4.84f, 48.44f, 4.98f, 48.50f}}'),('f.quad(2.42f, 3.46f, 48.42f, 49.04f','f.quad(2.84f, 3.92f, 48.42f, 49.04f'),('f.box(2.42f, 3.46f, -.05f','f.box(2.84f, 3.92f, -.05f'),
  ('f.box(5.2f, 5.35f, -.14f, 0, 49.32f, 49.50f, M_LAMPGLOW); lightAt(w, f.at(5.27f, -.45f, 49.3f), INDOOR, 70, 4);','Wall g(w, -33.22f, 135.0f, -PI / 2); for (float u : {1.35f, 8.4f}) { g.box(u - .10f, u + .10f, -.16f, 0, 49.40f, 49.56f, M_PAINT, {40, 36, 38}); g.box(u - .08f, u + .08f, -.15f, -.01f, 49.37f, 49.40f, M_LAMPGLOW); lightAt(w, g.at(u, -.35f, 49.3f), INDOOR, 70, 4); }')):
    assert new.count(a)==1,(new.count(a),a); new=new.replace(a,b)
t=t.replace(old,new)
# curved bench: measured in 582 and 676
i=t.index('const Vec' if False else 'const vec3 C{35.2f, 153.0f, 46.28f}; const Tint GR'); j=t.index('      const float z = 46.292f; auto slab',i)
bench='''const vec3 C{36.30f, 153.22f, 46.28f}; const Tint GR{216, 196, 184}; const float XE = 37.0f - C.x;      // five blocks, cut off square in line with the brick wall (582, 676)
      const std::vector<vec2> P{{3.02f, -.1f}, {3.00f, .05f}, {2.93f, .38f}, {2.92f, .43f}, {2.95f, .465f}, {3.02f, .475f}, {3.27f, .455f}, {3.33f, .475f}, {3.365f, .53f}, {3.47f, 1.06f}, {3.485f, 1.085f}, {3.51f, 1.095f}, {3.59f, 1.095f}, {3.61f, 1.07f}, {3.61f, -.1f}}; const float a1 = 74.5f * PI / 180; m.frame({0, 0, 0}); m.tint = GR; std::vector<vec2> Q(P.rbegin(), P.rend()); m.lathe(Q, 52, C, M_GRANITE, -a1, a1, true);
      for (float e : {-1.f, 1.f}) { auto at = [&](size_t k, bool end) { const float a = end ? std::acos(XE / P[k].x) : a1; return C + vec3{P[k].x * std::cos(a), e * P[k].x * std::sin(a), P[k].y}; }; std::vector<vec3> q; for (size_t k = 0; k < P.size(); k++) { q.push_back(at(k, true)); if (k + 1 < P.size()) { if (e > 0) m.quad(at(k, false), at(k + 1, false), at(k + 1, true), at(k, true), M_GRANITE); else m.quad(at(k, true), at(k + 1, true), at(k + 1, false), at(k, false), M_GRANITE); } } if (e > 0) std::reverse(q.begin(), q.end()); 
        for (size_t k = 0; k + 1 < 7; k++) { const vec3 a = q[e > 0 ? q.size() - 1 - k : k], b = q[e > 0 ? q.size() - 2 - k : k + 1], c{a.x, C.y + e * 3.30f, 0}; if (e > 0) m.quad({c.x, c.y, a.z}, a, b, {c.x, c.y, b.z}, M_GRANITE); else m.quad(a, {c.x, c.y, a.z}, {c.x, c.y, b.z}, b, M_GRANITE); } (void)0; m.poly(q, M_GRANITE); }
      m.tint = {120, 108, 100}; for (int k = 1; k < 5; k++) { const float a = mixf(-76.7f, 76.7f, k / 5.f) * PI / 180, c = std::cos(a), s = std::sin(a); const vec3 u{c, s, 0}, t{-s * .005f, c * .005f, 0}; for (size_t q = 1; q + 1 < 13; q++) { const vec3 A = C + u * P[q].x + vec3{0, 0, P[q].y}, D = C + u * P[q + 1].x + vec3{0, 0, P[q + 1].y}, n = normalize(vec3{-u.x * (P[q + 1].y - P[q].y), -u.y * (P[q + 1].y - P[q].y), P[q + 1].x - P[q].x}) * .003f; m.quad(A - t + n, A + t + n, D + t + n, D - t + n, M_GRANITE); m.quad(A - t + n, D - t + n, D + t + n, A + t + n, M_GRANITE); } } m.tint = {};
'''
t=t[:i]+bench+t[j:]
# rail of the terrace over 120th Street now in area_northplaza.cpp
i=t.index(' m.tint = {236, 238, 240}; m.tube({{30.85f, 186, 47.26f}'); j=t.index('m.tint = {}; }',i); t=t[:i]+' '+t[j:]
open('src/area_uppercampus.cpp','w').write(t)
