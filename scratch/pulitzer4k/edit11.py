R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/'
F=R+'src/b_pulitzer.cpp'
s=open(F).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
# heights of the fourth floor and attic, sills
rep('Z4H = 62.68f, ZAT = 63.80f','Z4H = 62.85f, ZAT = 63.98f')
rep('m.box({-W3 - .27f, -.13f, -h3 - .15f}, {W3 + .27f, .26f, -h3}, LIM, 8)','m.box({-W3 - .27f, -.085f, -h3 - .135f}, {W3 + .27f, .26f, -h3}, LIM, 8)')
# undersides of the two cornices and the ceiling of the portico are pale paint-grey stone, not black
rep('auto part = [&](const std::vector<Prof>& pr, Tint t, float len, float soot, int sd) { std::vector<Prof> q = pr; for (Prof& a : q) a.z += ZSOF; b.frame({0, 0, 0}); b.tint = t; mas::stones(b, p.p, false, q, LIM,','auto part = [&](const std::vector<Prof>& pr, Tint t, float len, float soot, int sd, Mat mt = LIM) { std::vector<Prof> q = pr; for (Prof& a : q) a.z += ZSOF; b.frame({0, 0, 0}); b.tint = t; mas::stones(b, p.p, false, q, mt,')
rep('{.76f, 1.745f}}, {255, 242, 226}, 1.12f, .30f, 55);','{.76f, 1.745f}}, {200, 188, 176}, 1.12f, .30f, 55, M_PAINT);')
rep('auto part = [&](const std::vector<Prof>& pr, Tint t, float len, float soot, int sd) { std::vector<Prof> q = pr; for (Prof& a : q) a.z += ZBED; b.frame({0, 0, 0}); b.tint = t; mas::stones(b, up.p, true, q, LIM,','auto part = [&](const std::vector<Prof>& pr, Tint t, float len, float soot, int sd, Mat mt = LIM) { std::vector<Prof> q = pr; for (Prof& a : q) a.z += ZBED; b.frame({0, 0, 0}); b.tint = t; mas::stones(b, up.p, true, q, mt,')
rep('{.76f, 1.105f}}, {255, 236, 222}, 1.32f, .42f, 95);','{.76f, 1.105f}}, {236, 218, 210}, 1.32f, .26f, 95, M_PAINT);')
rep('b.quad({x0, D, zc}, {x1, D, zc}, {x1, bi, zc}, {x0, bi, zc}, LIM); b.quad({x0, bi, ZSOF}, {x1, bi, ZSOF}, {x1, yf, ZSOF}, {x0, yf, ZSOF}, LIM);','b.tint = {206, 194, 188}; b.quad({x0, D, zc}, {x1, D, zc}, {x1, bi, zc}, {x0, bi, zc}, M_PAINT); b.quad({x0, bi, ZSOF}, {x1, bi, ZSOF}, {x1, yf, ZSOF}, {x0, yf, ZSOF}, M_PAINT); b.tint = LS;')
# copper greener
rep('67.53f, {232, 236, 230}, M_COPPER);','67.53f, {214, 242, 216}, M_COPPER);'); rep('m.tint = {226, 232, 226};','m.tint = {204, 238, 210};',2)
# louvres: pale front edges over dark gaps
rep('m.tint = {150, 153, 160}; m.quad({xa, y - .070f, z}, {xb, y - .070f, z}, {xb, y - .03f, z + p * .46f}, {xa, y - .03f, z + p * .46f}, M_PAINT);','m.tint = {176, 179, 184}; m.quad({xa, y - .046f, z}, {xb, y - .046f, z}, {xb, y - .046f, z + p * .50f}, {xa, y - .046f, z + p * .50f}, M_PAINT);')
# frames of the great windows a little greyer, steel angles nearly black, blinds deeper
rep('MUL{226, 224, 221}','MUL{208, 207, 205}'); rep('PANEL{202, 198, 198}','PANEL{188, 185, 186}'); rep('STEELB{40, 54, 74}','STEELB{26, 32, 44}')
rep('Tint{uint8_t(84 * k), uint8_t(120 * k), uint8_t(118 * k)}','Tint{uint8_t(66 * k), uint8_t(100 * k), uint8_t(100 * k)}')
# the hall lamps no longer shine through the doors on to the reveals
rep('vec3 lit = fp(S, x, yp + 1.4f, 44.4f); light(w, lit, WARM, 420, 5);','vec3 lit = fp(S, x, yp + 2.3f, 44.2f); light(w, lit, WARM, 110, 3.2f);')
# plinth and ramp washed pale
rep('s.vary = .11f; s.warm = .04f; s.t = {244, 230, 212};','s.vary = .09f; s.warm = .03f; s.t = {255, 247, 236};')
rep('slope(xr, ZP, xe, zg, ys, yn, M_SLAB, GRY);','''{ slope(xr, ZP, xe, zg, ys, yn, M_SLAB, {}); b.v.resize(b.v.size() - 4); b.i.resize(b.i.size() - 6); const int NX_ = 26, NY_ = 8;      // the ramp is bleached and streaked by salt, yellow by the door (1898, 1902)
        auto wash = [&](float x, float y) { auto n = [&](float a, float c, int s) { int i = int(std::floor(a)), j = int(std::floor(c)); float u = a - i, v = c - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return mixf(mixf(hashf(i + s, j), hashf(i + 1 + s, j), u), mixf(hashf(i + s, j + 1), hashf(i + 1 + s, j + 1), u), v); }; float k = smoothstep(.25f, .75f, .6f * n(x * 1.3f, y * 1.7f, 311) + .4f * n(x * 3.1f, y * 4.3f, 911)), e = smoothstep(-77.6f, xr, x) * (.5f + .5f * k); return Tint{uint8_t(mixf(206, 255, k)), uint8_t(mixf(204, 255, k) - 16 * e), uint8_t(mixf(196, 255, k) - 60 * e)}; };
        for (int i = 0; i < NX_; i++) for (int j = 0; j < NY_; j++) { float xa = mixf(xr, xe, float(i) / NX_), xb = mixf(xr, xe, float(i + 1) / NX_), ya = mixf(ys, yn, float(j) / NY_), yb = mixf(ys, yn, float(j + 1) / NY_), za = mixf(ZP, zg, float(i) / NX_), zb = mixf(ZP, zg, float(i + 1) / NX_); const vec3 q[4] = {{xa, ya, za}, {xb, ya, zb}, {xb, yb, zb}, {xa, yb, za}}; b.quad(q[0], q[1], q[2], q[3], M_SLAB); for (int e = 0; e < 4; e++) { Tint t = wash(q[e].x, q[e].y); Vtx& v = b.v[b.v.size() - 4 + e]; v.c[0] = t.r; v.c[1] = t.g; v.c[2] = t.b; } } }''')
rep('const Tint GRN{248, 226, 198}, TRD{255, 230, 202}, GRY{222, 206, 202}','const Tint GRN{240, 222, 204}, TRD{255, 224, 196}, GRY{222, 206, 202}')
open(F,'w').write(s)
F=R+'tools/blender/columns.py'; s=open(F).read()
rep('def ionic_capital(','PLAIN = False      # True: no palmettes and a smooth abacus\ndef ionic_capital(')
i=s.index('# palmette where the volute springs'); j=s.index('if lod == 0:',i); s=s[:j]+'if lod == 0 and not PLAIN:'+s[j+12:]
i=s.index('# abacus: cavetto'); j=s.index('if lod == 0:',i); s=s[:j]+'if lod == 0 and not PLAIN:'+s[j+12:]
open(F,'w').write(s)
F=R+'tools/blender/b_pulitzer.py'; s=open(F).read()
rep('import columns as C\n','import columns as C; C.PLAIN = True\n'); rep('HS, .62, .520,','HS, .628, .542,'); rep('ao=.6, ground=False)','ao=.35 if "col" in name else .6, ground=False)')
open(F,'w').write(s); print('ok')
