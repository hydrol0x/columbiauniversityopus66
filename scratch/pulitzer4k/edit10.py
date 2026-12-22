F='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/src/b_pulitzer.cpp'
s=open(F).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); assert s.count(a)==1,a[:80]; s=s[:i]+new+s[j:]
rep('r.sill + r.wh / 2 + z - z0)','r.sill + r.wh / 2 + z)')
rep('Tint{uint8_t(96 * k), uint8_t(134 * k), uint8_t(130 * k)}','Tint{uint8_t(84 * k), uint8_t(120 * k), uint8_t(118 * k)}')
# fan of five rays, no hub; curtains in folds
rep('for (int k = 1; k < 8; k++) { float g = PI * k / 8, c = std::cos(g)','for (int k = 1; k < 6; k++) { float g = PI * k / 6, c = std::cos(g)'); rep('m.quad(o + d * .16f - n, o + d * t - n, o + d * t + n, o + d * .16f + n, M_SASH); }      // rays of the fanlight','m.quad(o - n, o + d * t - n, o + d * t + n, o + n, M_SASH); } }      // rays of the fanlight')
cut('            for (int k = 0; k < 8; k++) { float g = PI * k / 8, h = PI * (k + 1) / 8; auto P = [&](float r, float q)','    else {\n        const float p0','        }\n')
rep('{ gl(-x1, -x1 + .40f, z0, st, BLIND); gl(x1 - .20f, x1, z0, st, BLIND);','{ for (int k = 0; k < 6; k++) { gl(-x1 + .072f * k, -x1 + .072f * k + .050f + .012f * (k & 1), z0, st, BLIND); if (k < 3) gl(x1 - .072f * k - .055f, x1 - .072f * k, z0, st, BLIND); }')
rep('const float p = l ? .152f : .076f;','const float p = .076f;'); rep('m.tint = {108, 110, 116}; m.quad({xa, y - .070f, z}','m.tint = {150, 153, 160}; m.quad({xa, y - .070f, z}'); rep('{xb, y - .02f, z + p * .52f}, {xa, y - .02f, z + p * .52f}, M_PAINT);','{xb, y - .03f, z + p * .46f}, {xa, y - .03f, z + p * .46f}, M_PAINT);')
rep('m.tint = {40, 41, 44}; archPane(m, x1, std::min(za, sp)','m.tint = {26, 27, 30}; archPane(m, x1, std::min(za, sp)')
rep(': kind ? Tint{104, 122, 112} : Tint{98, 128, 98};',': kind ? Tint{96, 116, 104} : Tint{76, 98, 74};'); rep('const Tint t = south ? Tint{104, 142, 138}','const Tint t = south ? Tint{82, 118, 116}'); rep('(sp + R - ZA) / 2, {104, 142, 138}, 1,','(sp + R - ZA) / 2, {82, 118, 116}, 1,'); rep('(W1z - W0z) / 2, {72, 100, 96}, 1,','(W1z - W0z) / 2, {48, 70, 68}, 1,')
# rope flatter, strands more slanted; splay in two tones; carved blocks at crown and 45 degrees
rep('R = .088f, h = sp - z0','R = .080f, h = sp - z0'); rep('const float pitch = .150f; const int per = l ? 2 : 6, Q = l ? 3 : 6,','const float pitch = .125f; const int per = l ? 2 : 6, Q = l ? 3 : 6,'); rep('(l ? .34f : .75f) * q / Q','(l ? .67f : 1.15f) * q / Q'); rep('.80f + .20f * std::sqrt(key(j, q))','.88f + .12f * std::sqrt(key(j, q))')
rep('mx({118, 108, 96}, {252, 242, 230}, smoothstep(.10f, .75f, c[e]))','mx({142, 130, 116}, {250, 240, 228}, smoothstep(.05f, .60f, c[e]))')
rep('{.070f, DEEP - .155f}, {SPL - .045f, .055f}, {SPL - .045f, .0f}','{.070f, DEEP - .155f}, {.24f, .188f}, {SPL - .045f, .055f}, {SPL - .045f, .0f}'); rep('out = l ? 2 : 7; archStrip','out = l ? 2 : 8; archStrip')
rep('return q >= in && q < out ? mx({252, 242, 232}, {172, 162, 148}, d)','return q >= in && q < out ? mx({252, 242, 232}, !l && q == in ? Tint{150, 140, 126} : Tint{204, 194, 180}, d)')
cut('        if (dark) { m.tint = {112, 102, 90};','        else { const int k = l ? 6 : 10;',r'''        if (dark) {      // a raised block of stone with a dark carved flower
            const float e = .040f, h = r * 1.02f; auto K = [&](int q, float u, float o) { static const float X[4] = {-1, 1, 1, -1}, Y[4] = {-1, -1, 1, 1}; return W(-X[q & 3] * r * u, Y[q & 3] * h * u, o); }; m.tint = {214, 202, 186}; for (int q = 0; q < 4; q++) { m.quad(K(q, 1, 0), K(q + 1, 1, 0), K(q + 1, .96f, e), K(q, .96f, e), LIM); m.quad(K(q, .96f, e), K(q + 1, .96f, e), K(q + 1, .74f, e), K(q, .74f, e), LIM); } m.tint = {92, 83, 73}; for (int q = 0; q < 4; q++) m.quad(K(q, .74f, e), K(q + 1, .74f, e), K(q + 1, .60f, .004f), K(q, .60f, .004f), LIM); m.quad(K(0, .60f, .004f), K(1, .60f, .004f), K(2, .60f, .004f), K(3, .60f, .004f), LIM);
            for (int q = 0; q < 5; q++) { float g = PI / 2 + 2 * PI * q / 5, c = std::cos(g), s = std::sin(g); auto L = [&](float x, float w, float o) { return W(-(c * x - s * w), s * x + c * w, o); }; const float a = r * .74f; m.tint = q & 1 ? Tint{150, 139, 124} : Tint{118, 108, 95}; m.tri(L(.01f, 0, .045f), L(a * .62f, -r * .30f, .030f), L(a, 0, .046f), LIM); m.tri(L(.01f, 0, .045f), L(a, 0, .046f), L(a * .62f, r * .30f, .030f), LIM); } }
''')
rep('ros({AA * d.x, sp + AA * d.y}, d, .125f, true); }','ros({AA * d.x, sp + AA * d.y}, d, k == 2 ? .155f : .130f, true); }')
# leaves of the strings larger and darker
rep('disc(-.23f, .02f, .080f, -.006f, LS); disc(-.23f, .01f, .050f, -.009f, {62, 54, 48}); disc(-.23f, .02f, .022f, -.014f, {170, 156, 140}); m.tint = {56, 48, 42}; m.tri({.23f, -.005f, -.10f}, {.33f, -.005f, .11f}, {.13f, -.005f, .11f}, LIM);','disc(-.23f, .01f, .105f, -.006f, LS); disc(-.23f, .0f, .078f, -.009f, {50, 43, 38}); disc(-.23f, .02f, .036f, -.018f, {170, 156, 140}); m.tint = {46, 40, 35}; m.quad({.13f, -.005f, -.13f}, {.33f, -.005f, -.13f}, {.40f, -.005f, .14f}, {.06f, -.005f, .14f}, LIM);')
rep('m.quad({-.275f, -.006f, -.03f}, {-.185f, -.006f, -.03f}, {-.185f, -.006f, .055f}, {-.275f, -.006f, .055f}, LIM); m.tri({.23f, -.006f, -.10f}, {.34f, -.006f, .10f}, {.12f, -.006f, .10f}, LIM);','m.tint = {70, 62, 54}; m.quad({-.30f, -.006f, -.06f}, {-.16f, -.006f, -.06f}, {-.16f, -.006f, .07f}, {-.30f, -.006f, .07f}, LIM); m.quad({.14f, -.006f, -.13f}, {.32f, -.006f, -.13f}, {.38f, -.006f, .12f}, {.08f, -.006f, .12f}, LIM);')
rep('w.put("pz_leaves", {q.x, q.y, z0 + .345f}, yaw, 0, 0, LS); });','w.put("pz_leaves", {q.x, q.y, z0 + .345f}, yaw, 0, 0, LS); });'); rep('along(p, .90f, .06f,','along(p, .86f, .06f,')
rep('b.frame({0, 0, 0}); b.tint = {214, 200, 182}; mas::stones(b, p.p, p.closed, {{0, z0}','b.frame({0, 0, 0}); b.tint = {164, 148, 130}; mas::stones(b, p.p, p.closed, {{0, z0}')
# roundels in low relief
rep('{{1.f, 0}, {.97f, .035f}, {.86f, .045f}, {.78f, .030f}, {.76f, .006f}, {0, .002f}}, 20, LIM)','{{1.f, 0}, {.98f, .012f}, {.93f, .018f}, {.88f, .010f}, {.86f, .002f}, {0, .002f}}, 24, LIM); m.tint = {186, 172, 154}; for (int k = 0; k < 22; k++) { float g = 2 * PI * k / 22, c = std::cos(g), s = std::sin(g); auto P = [&](float r, float t) { return vec3{r * c - t * s, -.020f, r * s + t * c}; }; m.tri(P(.29f, -.030f), P(.385f, .012f), P(.30f, .034f), LIM); }'); rep('{{1.f, 0}, {.90f, .04f}, {.76f, .004f}, {0, .002f}}, 12, LIM)','{{1.f, 0}, {.93f, .015f}, {.84f, .002f}, {0, .002f}}, 14, LIM)'); rep('m.tint = LSD; mas::ell(m, 0, 0, .35f, .35f','m.tint = {238, 226, 212}; mas::ell(m, 0, 0, .35f, .35f'); rep('m.tint = {206, 192, 174}; mas::ell','m.tint = {226, 213, 197}; mas::ell')
# entablature less deep, paler undersides
rep('part({{.31f, 1.74f}, {.86f, 1.77f}, {.86f, 1.745f}, {.88f, 1.745f}}, {240, 222, 200}, 1.12f, .55f, 55); part({{.88f, 1.745f}, {.88f, 1.98f}, {.92f, 2.01f}, {.93f, 2.06f}, {.98f, 2.16f}, {1.00f, 2.20f}, {1.00f, 2.27f}, {0, 2.34f}}, {150, 138, 122}, 1.6f, .55f, 56);','part({{.31f, 1.74f}, {.74f, 1.77f}, {.74f, 1.745f}, {.76f, 1.745f}}, {255, 242, 226}, 1.12f, .30f, 55); part({{.76f, 1.745f}, {.76f, 1.98f}, {.80f, 2.01f}, {.81f, 2.06f}, {.86f, 2.16f}, {.88f, 2.20f}, {.88f, 2.27f}, {0, 2.34f}}, {132, 124, 112}, 1.6f, .55f, 56);')
rep('part({{.29f, 1.10f}, {.735f, 1.13f}, {.735f, 1.105f}, {.76f, 1.105f}}, {176, 158, 138}, 1.32f, .55f, 95);','part({{.29f, 1.10f}, {.735f, 1.13f}, {.735f, 1.105f}, {.76f, 1.105f}}, {255, 236, 222}, 1.32f, .42f, 95);')
open(F,'w').write(s); print('ok')
