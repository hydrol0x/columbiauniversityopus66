import re
P='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4/'
f=P+'src/b_butler.cpp'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# constants and the profile of the wings
r("float CTOP(float o) {","""// the wings and the back have a smaller cornice at another height, without dentils or leaves (1586 s against the wall at x 39.5, outline against the sky at 1662 s): drip .50 m out at 61.36, tip .82 m at 62.17, a parapet to 63.06
const float WK = 61.15f, WP = 62.20f;
const std::vector<Prof> WBED{{.02f, -.10f}, {.035f, -.09f}, {.035f, -.02f}, {.06f, .02f}, {.10f, .08f}, {.14f, .15f}, {.14f, .20f}, {.49f, .21f}}, WCORN{{.48f, .21f}, {.50f, .215f}, {.50f, .58f}, {.535f, .60f}, {.535f, .655f}, {.56f, .67f}, {.60f, .73f}, {.70f, .83f}, {.79f, .93f}, {.82f, .97f}, {.82f, 1.03f}, {.78f, 1.045f}, {-.2f, 1.085f}};
float WTOP(float o) { return WK + 1.045f + .0408f * (.78f - o); }
float CTOP(float o) {""")
# kit: splayed keystones, with and without a sill; the brick panels between the top windows
a=s.index('    { Kt k[2]; for (int l = 0; l < 2; l++) { Kt& q = k[l]; q.bx({-1, -.07f}, {1, .07f}, {-1, -.13f}'); b=s.index('\n',a)
s=s[:a]+"""    for (int v = 0; v < 2; v++) { Kt k[2]; for (int l = 0; l < 2; l++) { Kt& q = k[l]; if (!v) q.bx({-1, -.08f}, {1, .08f}, {-1, -.175f}, {-1, .0f}, -.075f, .12f, L);      // sill, and a wedge of a keystone
          const float y = -.045f; const Pt z0{1, 0}, z1{1, .37f}; auto K4 = [&](Pt a, float ya, Pt az, Pt b, float yb, Pt bz, Pt c, float yc, Pt cz, Pt d, float yd, Pt dz, vec3 n) { q.q4(q.kv(a, ya, az, n, L), q.kv(b, yb, bz, n, L), q.kv(c, yc, cz, n, L), q.kv(d, yd, dz, n, L)); }; const Pt a{0, -.12f}, b{0, .12f}, c{0, .165f}, d{0, -.165f};
          K4(a, y, z0, b, y, z0, c, y, z1, d, y, z1, {0, -1, 0}); K4(b, y, z0, b, .06f, z0, c, .06f, z1, c, y, z1, {.99f, 0, -.12f}); K4(a, .06f, z0, a, y, z0, d, y, z1, d, .06f, z1, {-.99f, 0, -.12f}); K4(d, y, z1, c, y, z1, c, .06f, z1, d, .06f, z1, {0, 0, 1}); K4(a, .24f, z0, b, .24f, z0, b, y, z0, a, y, z0, {0, 0, -1}); }
      addKit(w, v ? "butler_key0" : "butler_key", k, 2, 40, 420, 0); }
    {   // a frame of dark sunk headers, two staggered rows wide, .86 x 2.0 m, laid into the brick between the windows of the top row (1586 s). Origin at its middle
        Proto p; p.name = "butler_weave"; p.nlod = 2; p.dist[0] = 55; p.dist[1] = 170; p.radius = 1.2f; p.shadow = false; for (int l = 0; l < 2; l++) { MeshBuilder m; m.tint = {126, 104, 104}; auto dot = [&](float x, float z, float hw, float hh) { m.quad({x - hw, -.003f, z - hh}, {x + hw, -.003f, z - hh}, {x + hw, -.003f, z + hh}, {x - hw, -.003f, z + hh}, M_CONCRETE); };
          if (l) m.tint = {150, 118, 116}; for (int s = -1; s <= 1; s += 2) { if (l) { dot(s * .36f, 0, .055f, .99f); dot(0, s * .93f, .30f, .04f); continue; } for (int k = 0; k < 28; k++) for (int c = 0; c < 2; c++) if ((k + c) % 2 == 0) dot(s * (.30f + .11f * c), -.99f + .0733f * k, .040f, .024f); for (int k = 0; k < 5; k++) for (int c = 0; c < 2; c++) dot(-.22f + .11f * k + .055f * c - .0275f, s * (.88f + .0733f * c), .040f, .024f); }
          for (auto& v : m.v) { v.ex[1] = 255; v.u = v.v = 0; } p.lod[l].v = m.v; p.lod[l].i = m.i; } w.addProto(std::move(p)); }
    {   // small tablet with a wreathed crown under the middle top window: .51 x .46 m, relief worn soft
        Proto p; p.name = "butler_tablet"; p.nlod = 1; p.dist[0] = 160; p.radius = .5f; p.shadow = false; MeshBuilder m; m.tint = {196, 184, 172}; const float a = .255f, b = .23f; m.quad({-a, -.004f, -b}, {a, -.004f, -b}, {a, -.004f, b}, {-a, -.004f, b}, L); m.tint = {232, 222, 210}; for (int s = -1; s <= 1; s += 2) { m.box({s * a - .018f, -.024f, -b}, {s * a + .018f, .0f, b}, L, 8); m.box({-a, -.024f, s * b - .018f}, {a, .0f, s * b + .018f}, L, 8); }
        m.tint = {214, 202, 190}; for (int s = -1; s <= 1; s += 2) { std::vector<vec3> c; for (int k = 0; k <= 9; k++) { const float t = -PI / 2 + PI * .80f * k / 9; c.push_back({s * .135f * std::cos(t), -.016f, -.035f + .115f * std::sin(t)}); } m.tube(c, .028f, 6, L); m.tube({{s * .03f, -.018f, -.15f}, {s * .10f, -.020f, -.185f}, {s * .19f, -.012f, -.165f}}, .016f, 5, L); } for (int k = 0; k < 5; k++) { const float t = PI * (.15f + .70f * k / 4); m.tube({{.05f * std::cos(t), -.018f, .055f}, {.115f * std::cos(t), -.026f, .07f + .10f * std::sin(t)}}, .020f, 5, L); } m.box({-.075f, -.034f, .03f}, {.075f, 0, .062f}, L, 8);
        for (auto& v : m.v) { v.ex[1] = 255; v.ex[3] = 2; } p.lod[0].v = m.v; p.lod[0].i = m.i; w.addProto(std::move(p)); }"""+s[b:]
# groups of windows
r('br{{52.2f, R(K, BK, "butler_dh", 1.2f, 2.31f, 48.86f, tr, false, .24f)}, ','br{{52.2f, R(K, BK, "butler_dh", 1.2f, 2.31f, 48.86f, "butler_key0", false, .24f)}, ')
r('q.m.box({m - .80f, -.05f, 57.15f}, {m + .80f, .1f, 57.42f}, L, 8 | 16);                                                              // block under the top window',
  '''q.m.box({a, 0, ZB}, {c, .1f, 48.86f}, L, 8 | 16);                                  // the brick of the lowest row starts at the window foot, plain stone under it
    q.m.box({m - .66f, -.05f, 57.03f}, {m + .66f, .1f, 57.33f}, L, 8 | 16); q.m.box({m - .70f, -.075f, 57.33f}, {m + .70f, .1f, 57.375f}, L, 8); q.m.box({m - .73f, -.10f, 57.375f}, {m + .73f, .1f, 57.42f}, L, 8);                                                              // block and moulded sill under the top window, a tablet on the band
    w.put("butler_tablet", fp(f, m, -.021f, 56.70f), f.yaw, 0, 0, T); for (int s = -1; s <= 1; s += 2) w.put("butler_weave", fp(f, m + s * 1.43f, .058f, 58.50f), f.yaw, 0, 0, BK);
    q.m.poly({{m - .12f, -.085f, 55.35f}, {m + .12f, -.085f, 55.35f}, {m + .15f, -.085f, 55.74f}, {m - .15f, -.085f, 55.74f}}, L); for (int s = -1; s <= 1; s += 2) { const vec3 p0{m + s * .12f, -.085f, 55.35f}, p1{m + s * .15f, -.085f, 55.74f}, h{0, .1f, 0}; if (s > 0) q.m.quad(p0, p0 + h, p1 + h, p1, L); else q.m.quad(p0 + h, p0, p1, p1 + h, L); } q.m.quad({m - .12f, .24f, 55.35f}, {m + .12f, .24f, 55.35f}, {m + .12f, -.085f, 55.35f}, {m - .12f, -.085f, 55.35f}, L);''')
# side wall: frieze, pier capitals
r('q.m.box({0, 0, 60.27f}, {f.len, .3f, ZR + .05f}, L, 8 | 32); }','q.m.box({0, 0, 60.10f}, {f.len, .3f, ZR + .05f}, L, 8 | 32); }')
r('q.m.box({a - (corner ? 0 : .04f), -.10f, 59.95f}, {b + (corner ? 0 : .04f), .1f, 60.3f}, L, 8); };',
  '''const float e = corner ? 0 : 1; for (auto z : {vec3{59.76f, 59.81f, .085f}, vec3{59.85f, 59.95f, .10f}, vec3{59.95f, 60.02f, .125f}, vec3{60.02f, 60.11f, .15f}}) q.m.box({a - e * (z.z - .06f), -z.z, z.x}, {b + e * (z.z - .06f), .1f, z.y}, L, 8); q.m.box({a + .12f, -.072f, 59.56f}, {b - .12f, .1f, 59.585f}, L, 8); q.m.box({a + .12f, -.072f, 59.64f}, {b - .12f, .1f, 59.665f}, L, 8); };''')
# cornice: front block and wings apart
r('ringAt(w, plan, true, {{.02f, -.05f}, {.02f, ZK - ZR}}, ZR); ringAt(w, plan, true, CBED, ZK, L, BED); ringAt(w, plan, true, CORN, ZK); teeth(w, {plan, true}, ZK + .035f, .12f, .155f, .085f, .05f, .10f, BEDD); leaves(w, {plan, true}, ZK + .485f, .905f, {200, 190, 178}, .5f); soots(w);',
  '''const std::vector<vec2> blk{{X1, YW - .3f}, {X1, YF}, {X0, YF}, {X0, YW - .3f}}, wng{{X0, YW}, {XW, YW}, {XW, YS}, {-30.95f, YS}, {-30.95f, YS - .30f}, {29.80f, YS - .30f}, {29.80f, YS}, {XE, YS}, {XE, YW}, {X1, YW}};
    ringAt(w, blk, false, {{.02f, -.05f}, {.02f, ZK - ZR}}, ZR); ringAt(w, blk, false, CBED, ZK, L, BED); ringAt(w, blk, false, CORN, ZK); teeth(w, {blk, false}, ZK + .035f, .12f, .155f, .085f, .05f, .10f, BEDD); leaves(w, {blk, false}, ZK + .485f, .905f, {200, 190, 178}, .5f);
    ringAt(w, wng, false, {{.02f, -.50f}, {.02f, .60f}}, ZR); ringAt(w, wng, false, WBED, WK, L, {206, 188, 170}); ringAt(w, wng, false, WCORN, WK); boxW(w, {XW + .1f, YS - .25f, 61.7f}, {XE - .1f, -260.0f, WTOP(-.2f)}, L, {150, 142, 134}, 16); soots(w);''')
a=s.index('    { const char* we[5]'); b=s.index('\n',a)
s=s[:a]+'''    {   // ten names in two lines, dots between them: read and placed along the east wall at 1586, 1544 and 1548 s; the west line is laid out alike
        const char* ea[5] = {"goethe", "voltaire", "milton", "shakespeare", "cervantes"}; const float ey[5] = {-222.91f, -227.97f, -233.07f, -239.33f, -246.48f}, ed[4] = {-225.35f, -230.76f, -235.33f, -243.27f}; const char* we[5] = {"horace", "tacitus", "st_augustine", "aquinas", "dante"}; const float wy[5] = {-224.80f, -229.62f, -236.12f, -242.68f, -247.18f}, wd[4] = {-227.15f, -232.07f, -240.17f, -245.20f}; const float z = 60.77f; const Tint ink{122, 112, 100};
        for (int k = 0; k < 5; k++) { text3d(w, std::string("butler_n_") + ea[k], {XE + .036f, ey[k], z}, PI / 2); text3d(w, std::string("butler_n_") + we[k], {XW - .036f, wy[k], z}, -PI / 2); }
        MeshBuilder& m = w.st; for (int e = 0; e < 2; e++) for (int k = 0; k < 4; k++) { m.frame({e ? XE + .036f : XW - .036f, e ? ed[k] : wd[k], z}, e ? PI / 2 : -PI / 2); m.tint = ink; m.tri({-.06f, 0, -.05f}, {.06f, 0, -.05f}, {0, 0, .06f}, L); } m.frame({0, 0, 0}); m.tint = {}; }'''+s[b:]
r('''std::vector<vec2>{{X0, YW}, {XW, YW}, {XW, YS}} : std::vector<vec2>{{XE, YS}, {XE, YW}, {X1, YW}}; ringAt(w, q, false, {{-.12f, -.12f}, {-.12f, .62f}, {-.06f, .64f}, {-.06f, .78f}, {-.62f, .80f}, {-.62f, 0}}, ZE); boxW(w, {s ? XW + .12f : XE - .62f, YS - .004f, ZE}, {s ? XW + .62f : XE - .12f, YS + .02f, ZE + .79f}, L, T, 16 | 32); }''',
  '''std::vector<vec2>{{X0, YW}, {XW, YW}, {XW, -251.8f}} : std::vector<vec2>{{XE, -251.8f}, {XE, YW}, {X1, YW}}; ringAt(w, q, false, {{.05f, -.12f}, {.05f, .70f}, {.075f, .72f}, {.075f, .84f}, {-.40f, .86f}, {-.40f, -.45f}}, WP); }''')
# weathering of the wings
r('grime(w, f, 0, f.len, 61.20f, 61.575f, -.0245f,','if (S[j].par) grime(w, f, 0, f.len, 60.66f, 61.045f, -.0225f, std::max(2, int(f.len / .28f)), 6, T, [&](float u, float z) { const float t = clampf((61.045f - z) / .385f, 0, 1), r = clampf(.30f + .75f * nz1(u * .55f + n0, 9) + .45f * (nz1(u * 2.3f + n0, 10) - .5f), .15f, 1), q = std::pow(clampf(1 - t / (.30f + .70f * r), 0, 1), .8f) * (.26f + .18f * r); return vec3{1 - .80f * q, 1 - .92f * q, 1 - 1.05f * q}; });\n        else grime(w, f, 0, f.len, 61.20f, 61.575f, -.0245f,')
r('const float o[4] = {.97f, .60f, .25f, -.11f}, e0 = j == 2 ? 0.f : -.9f','const float o[4] = {.775f, .56f, .34f, .06f}, e0 = j == 2 ? 0.f : -.9f')
r('return vec3{clampf(x, -o[q] * (e0 < 0), f.len + o[q] * (e1 > f.len)), -o[q], CTOP(o[q]) + .006f}; };','return vec3{clampf(x, -o[q] * (e0 < 0), f.len + o[q] * (e1 > f.len)), -o[q], WTOP(o[q]) + .006f}; };')
r('const float d = clampf((-p.y + .1f) / 1.1f, 0, 1), q = clampf(so(p.x + n0, d * 3) * (.5f + .5f * d) + .25f * d, 0, 1); for (int g = 0; g < 3; g++) m.v[v].c[g] = uint8_t(m.v[v].c[g] * (1 - .72f * q)); }','const float d = clampf((-p.y - .05f) / .72f, 0, 1), q = clampf(so(p.x + n0, d * 3) * .55f + .30f + .25f * (1 - d), 0, 1); for (int g = 0; g < 3; g++) m.v[v].c[g] = uint8_t(m.v[v].c[g] * (1 - .62f * q)); }')
r('grime(w, {fp(f, 0, .12f, 0), f.yaw, f.len}, .13f, f.len - .13f, ZE - .07f, ZE + .61f, -.004f, int(f.len / .4f), 3, T, [&](float u, float z) { const float t = clampf((z - ZE) / .62f, 0, 1)','grime(w, {fp(f, 0, -.05f, 0), f.yaw, f.len}, 0, f.len, WP + .025f, WP + .695f, -.004f, int(f.len / .4f), 4, T, [&](float u, float z) { const float t = clampf((z - WP) / .70f, 0, 1)')
r('const float o[4] = {.775f','const float o[4] = {.775f')
r('q = clampf(so(u * 1.4f + n0, z * .4f) * (.75f - .45f * t) + .12f, 0, 1); return vec3{1 - .60f * q, 1 - .60f * q, 1 - .58f * q}; }); }','q = clampf(so(u * 1.4f + n0, z * .4f) * (.75f - .45f * t) + .12f + (t < .05f ? .45f : 0.f), 0, 1); return vec3{1 - .60f * q, 1 - .60f * q, 1 - .58f * q}; }); }')
# south: its cornice is part of the ring now
a=s.index('ringAt(w, p, false, {{.02f, -.10f}, {.02f, ZK - ZR}}, ZR);\n    ringAt(w, p, false, CBED'); b=s.index('\n}',a); s=s[:a]+s[b:]
r('pr}, 0, pr, 36.0f, ZK + .9f, L, T);','pr}, 0, pr, 36.0f, WK + .9f, L, T);')
# pavilions: wall up to the smaller cornice
a=s.index('void pavilion('); b=s.index('\n}',a); p=s[a:b]; assert p.count('ZK')==3; s=s[:a]+p.replace('ZK','WK + .4f')+s[b:]
# lower roofs of the wings (survey 61.6 to 62.0)
a=s.index('void roofs(World& w)'); b=s.index('\n}',a); p=s[a:b]
for x,y in (('62.75f, 62.70f','61.98f, 61.95f'),('62.70f, 62.70f','61.95f, 61.95f'),('62.74f','61.96f'),('62.80f','62.02f'),('62.45f','61.85f')):
    print(x,p.count(x)); p=p.replace(x,y)
s=s[:a]+p+s[b:]
r('s ? YA : YU, ZE - .1f}, s ? -PI / 2 : PI / 2, YA - YU}','s ? YA : YU, 61.85f}, s ? -PI / 2 : PI / 2, YA - YU}'); r('flat(w, h, 0, h.len, ZE - .1f, 66.10f, L, TA);','flat(w, h, 0, h.len, 61.85f, 66.10f, L, TA);')
# side door colours
r('w.put("butler_sidedoor", fp(f, x, 0, zd), f.yaw, 0, 0, T);','w.put("butler_sidedoor", fp(f, x, 0, zd), f.yaw, 0, 0, {240, 238, 236});')
r('0, 0, {252, 226, 96});','0, 0, {255, 236, 60});')
r('const Tint wall{205, 170, 74}, oak{122, 82, 44}, dark{88, 56, 32}, pan{146, 100, 52};','const Tint wall{190, 150, 40}, oak{98, 62, 28}, dark{72, 44, 22}, pan{112, 72, 30};'); r('{168, 120, 66}','{120, 78, 34}')
r('q.m.tint = {96, 86, 80}; for (int k = 0; k < std::min(n, 6)','q.m.tint = {130, 118, 110}; for (int k = 0; k < std::min(n, 6)')
r('x + s * 2.82f, -1.57f','x + s * 2.85f, -1.57f')
open(f,'w').write(s)
f=P+'src/area_lettering.cpp'; s=open(f).read()
r('3.77f, 4.5f, 4.9f, 7.8f, 5.1f, 3.7f, 4.3f, 5.5f, 4.3f, 7.6f, 6.4f};','3.77f, 3.75f, 3.95f, 7.10f, 4.05f, 3.00f, 3.76f, 4.46f, 3.55f, 7.00f, 5.60f};')
r('{{N[k][1], .63f, 0, -.315f, W[k]}}, butler, M_LIMESTONE, INCISED, -.0025f, .014f); }','{{N[k][1], k < 8 ? .63f : .50f, 0, k < 8 ? -.315f : -.25f, W[k]}}, butler, M_LIMESTONE, INCISED, -.0025f, .014f); }')
r('those of the sides follow in proportion','those of the sides, .50 m high, on the walking tour at 1586 s (GOETHE to CERVANTES); the west follows in proportion')
open(f,'w').write(s)
