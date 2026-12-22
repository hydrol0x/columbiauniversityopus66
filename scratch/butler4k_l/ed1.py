import re
p='src/b_butler.cpp'; s=open(p).read()
def R(a,b,n=None):
    global s
    c=s.count(a); assert c and (n is None or c==n),(c,a[:80]); s=s.replace(a,b)
R('T{242, 236, 229}, TW{234, 227, 219}','T{244, 236, 223}, TL{255, 248, 235}, TA{212, 203, 192}')
# ledge under the columns: .13 m proud of the wall
old='{{0, 0}, {.04f, .02f}, {.04f, .07f}, {.07f, .09f}, {.07f, .14f}, {.10f, .16f}, {.10f, .19f}, {.20f, .23f}, {.30f, .25f}, {.40f, .255f}, {.40f, .90f}, {.36f, .935f}, {-.02f, .945f}, {-1.60f, .955f}}, ZL, L, T)'
R(old,'LEDGE(-1.60f), ZL, L, T)',1)
R('{{0, 0}, {.04f, .02f}, {.04f, .07f}, {.07f, .09f}, {.07f, .14f}, {.10f, .16f}, {.10f, .19f}, {.20f, .23f}, {.30f, .25f}, {.40f, .255f}, {.40f, .90f}, {.36f, .935f}, {-.02f, .945f}, {-.4f, .955f}}, ZL, L, T)','LEDGE(-.4f), ZL, L, T)',1)
R('grime(w, f, -.38f, LN + .38f, ZL + .262f, ZL + .895f, -.402f,','grime(w, f, -.12f, LN + .12f, ZL + .262f, ZL + .895f, -.132f,',1)
# cornice: corona .10 further out
c1='{.22f, .29f}, {.78f, .30f}, {.78f, .52f}, {.82f, .54f}, {.82f, .58f}, {.86f, .62f}, {.92f, .74f}, {.96f, .90f}, {.96f, .98f}, {.90f, 1.0f}, {-.6f, 1.05f}}, ZK)'
pre='{{.02f, 0}, {.06f, .01f}, {.10f, .06f}, {.10f, .10f}, {.14f, .11f}, {.14f, .27f}, '
R(pre+c1,'CORN, ZK)',2)
R('leaves(w, {plan, true}, ZK + .61f, .815f, T, .8f)','leaves(w, {plan, true}, ZK + .61f, .905f, T, .8f)',1)
i=s.index('struct Pt { float a, o; };')
s=s[:i]+'''// measured by two views each (a level drone at 53 m, the steep one from the terrace at 1748): ledge edge y -209.87, reading-room wall -211.45, cornice edge -208.97
std::vector<Prof> LEDGE(float back) { return {{0, 0}, {.018f, .015f}, {.018f, .055f}, {.032f, .07f}, {.032f, .12f}, {.045f, .135f}, {.045f, .17f}, {.06f, .19f}, {.095f, .235f}, {.105f, .25f}, {.13f, .255f}, {.13f, .90f}, {.12f, .92f}, {-.02f, .945f}, {back, .955f}}; }
const std::vector<Prof> CORN{{.02f, 0}, {.06f, .01f}, {.10f, .06f}, {.10f, .10f}, {.14f, .11f}, {.14f, .27f}, {.22f, .29f}, {.87f, .30f}, {.87f, .52f}, {.91f, .54f}, {.91f, .58f}, {.95f, .62f}, {1.0f, .74f}, {1.03f, .90f}, {1.03f, .98f}, {.98f, 1.0f}, {-.6f, 1.05f}};
'''+s[i:]
# ground storey lighter
R('strip(w, f, 0, LN, ZG, ZL + .1f, g, L, T, 0, .38f, 1, nullptr)','strip(w, f, 0, LN, ZG, ZL + .1f, g, L, TL, 0, .38f, 1, nullptr)',1)
R('false, pr, zb);\n          std::vector<float> ed;','false, pr, zb, L, TL);\n          std::vector<float> ed;',1)
R('-.021f, int((x1 - x0) / .16f), 7, T,','-.021f, int((x1 - x0) / .16f), 7, TL,',1); R('-.0195f, int((x1 - x0) / .2f), 1, T,','-.0195f, int((x1 - x0) / .2f), 1, TL,',1)
R('fp(f, xd + s * (6.86f + 1.2115f * k), 0, 46.56f), PI, 0, 0, T)','fp(f, xd + s * (6.86f + 1.2115f * k), 0, 46.56f), PI, 0, 0, TL)',1)
R('const Tint RW{206, 195, 186}','const Tint RW{198, 187, 174}',1)
R('PI, 0, 0, {232, 225, 217}, 1, (k + .5f) / 14)','PI, 0, 0, {214, 205, 192}, 1, (k + .5f) / 14)',1)
R('clampf((z - 8.6f) / 1.6f, 0, 1)','clampf((z - 9.2f) / 1.3f, 0, 1)',1); R('(1 - .50f * q - g) * (i == 2 ? 1 - .04f * q : 1)','(1 - .34f * q - g) * (i == 2 ? 1 - .05f * q : 1)',1)
# attic
a=s.index('    // ---- attic: fifteen windows'); b=s.index('// ---- set-back upper block'); t=s[a:b]
t=t.replace('L, T, 0, .30f, 4)','L, TA, 0, .38f, 4)').replace('.32f, .035f);','.32f, .035f, TA);').replace('62.66f, 62.76f, .09f);','62.66f, 62.76f, .09f, TA);').replace('66.08f, .10f, T, 8 | 16 | 32)','66.08f, .10f, TA, 8 | 16 | 32)').replace('{208, 198, 188}','{168, 159, 150}').replace('{222, 213, 204}','{184, 175, 165}').replace('66.10f, L, T)','66.10f, L, TA)').replace('{-.45f, .4f}}, 66.08f)','{-.45f, .4f}}, 66.08f, L, TA)').replace('.055f, .14f, T)','.055f, .14f, TA)').replace('67.0f}, PI, 0, 0, T)','66.86f}, PI, 0, 0, {150, 143, 136})')
# soot: the top of the great cornice and the foot of the attic; the parapet's crown
t=t.rstrip(); assert t.endswith('}\n}'); t=t[:-3].rstrip()+'''
      auto soot = [](float u, float k) { return clampf(.30f + 1.1f * nz2(u * .9f, k * 2.1f, 21) - .55f * nz1(u * 3.7f, 22) + .35f * nz1(u * 9, 23), 0, 1); };
      grime(w, g, .02f, g.len - .02f, ZE + .02f, 63.22f, -.004f, 260, 4, TA, [&](float u, float z) { const float t = clampf((z - ZE) / .57f, 0, 1), q = soot(u, 1 + z) * (1 - t * t) * .75f + .20f * (1 - t); return vec3{1 - .78f * q, 1 - .78f * q, 1 - .76f * q}; });
      MeshBuilder& n = w.st; n.frame({0, 0, 0}); const int N = 300; for (int i = 0; i < N; i++) for (int k = 0; k < 4; k++) { const float x0 = mixf(X1 + .9f, X0 - .9f, float(i) / N), x1 = mixf(X1 + .9f, X0 - .9f, float(i + 1) / N), o[5] = {.99f, .70f, .35f, 0.f, -.32f}; auto P = [&](float x, int q) { return vec3{x, YF + o[q], ZK + 1.006f + .031f * (.99f - o[q])}; }; const size_t a = n.v.size(); n.tint = TA; n.quad(P(x0, k), P(x1, k), P(x1, k + 1), P(x0, k + 1), L); for (size_t c = a; c < n.v.size(); c++) { auto& v = n.v[c]; const float d = clampf((YF + .99f - v.p.y) / 1.1f, 0, 1), q = clampf(soot(v.p.x, d * 3) * (.55f + .5f * d) + .25f * d, 0, 1); for (int e = 0; e < 3; e++) v.c[e] = uint8_t(v.c[e] * (1 - .74f * q)); } } n.tint = {};
      grime(w, {{X1 + .02f, YA + .12f, 0}, PI, X1 - X0 + .04f}, .1f, X1 - X0 - .1f, 66.72f, 67.05f, -.004f, 200, 2, TA, [&](float u, float) { const float q = soot(u, 7) * .8f; return vec3{1 - .55f * q, 1 - .55f * q, 1 - .54f * q}; }); }
}
'''
s=s[:a]+t+s[b:]
# upper block a little deeper set windows
R('v, L, T, 0, .24f, 6)','v, L, T, 0, .30f, 6)',1)
# arched windows: dark rooms behind
R('q.m.v[k].ex[3] = 102;','q.m.v[k].ex[3] = 61;',1)
# roofs
R('PALE{176, 175, 176}, GREY{150, 153, 158}, RED{96, 47, 42}, REDL{124, 70, 62}','PALE{126, 124, 121}, GREY{142, 141, 141}, RED{74, 37, 32}, REDL{96, 53, 46}',1)
R('zr, zr, {186, 185, 187}, 2.9f)','zr, zr, {122, 121, 119}, 2.9f)',1); R('66.45f, {160, 165, 170}, 1.2f)','66.45f, {160, 159, 158}, 2.6f)',1); R('m.tint = {150, 172, 158}; const float a0','m.tint = {190, 172, 158}; const float a0',1)
open(p,'w').write(s)
p='shaders/facade.glsl'; s=open(p).read()
R('c = vec3(.45, .52, .53) * INTERIOR * .42;','c = vec3(.50, .52, .50) * INTERIOR * .46;',1); R('alb *= .30; emit *= mix(.45, 1.,','alb *= .12; emit *= mix(.15, 1.,',1)
open(p,'w').write(s)
