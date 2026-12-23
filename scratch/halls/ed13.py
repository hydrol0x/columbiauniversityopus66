p='src/b_johnjay.cpp'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
rep('q.tint = {196, 146, 72}; q.fc({-1, 0}, {1, 0}, {-1, 0}, {1, 0}, 0, M_SIGN);','q.tint = {150, 116, 66}; q.fc({-1, 0}, {1, 0}, {-1, 0}, {1, 0}, 0, M_SIGN);')
rep('hw, (top - zb) / 2, {168, 164, 160}, 1, .5f);','hw, (top - zb) / 2, door ? Tint{140, 138, 140} : Tint{205, 200, 190}, 1, .5f);')
rep('NV{70, 78, 106};','NV{60, 65, 80};'); rep('const Tint ND{52, 58, 80};','const Tint ND{46, 50, 62};')
rep('T{222, 226, 226}','T{240, 236, 234}')
rep('size_t v0 = b.v.size(); b.box({x0, PF, 40.83f}, {x1, .02f, 45.60f}, L, sk); b.box({x0, PF - .012f, 40.40f}, {x1, .02f, 40.83f}, L, 8 | 16); ashlar(b, v0, .545f, 40.47f);','size_t v0 = b.v.size(); b.box({x0, PF, 40.83f}, {x1, .02f, 45.60f}, L, sk); b.box({x0, PF - .012f, 40.40f}, {x1, .02f, 40.83f}, L, 8 | 16); halls::mortar(b, v0);')
a=s.index('b.tint = T; b.lathe({{.185f, -.0f}'); e=s.index('addM(w, "jj_disc", m, 2',a); s=s[:a]+'''b.tint = T; const float P[7][2] = {{.185f, 0}, {.183f, .020f}, {.17f, .032f}, {.15f, .032f}, {.138f, .022f}, {.135f, .010f}, {0, .010f}}; const int N = l ? 12 : 28; for (int k = 0; k < N; k++) for (int q = 0; q < 6; q++) { auto V = [&](int u, int i) { float a = 2 * PI * i / N; return vec3{P[u][0] * std::cos(a), -P[u][1], P[u][0] * std::sin(a)}; }; b.quad(V(q + 1, k), V(q, k), V(q, k + 1), V(q + 1, k + 1), L); } b.tint = {}; } '''+s[e:]
rep('SK{150, 140, 136}, SK2{124, 118, 116};','SK{162, 152, 148}, SK2{146, 138, 134};')
rep('f.yaw, 0, 0, {206, 204, 198}, h - r - p);','f.yaw, 0, 0, {176, 168, 160}, h - r - p);')
rep('return .09f + .30f * std::pow(1 - std::min(1.f, u / 1.45f), 2.2f); };','return .13f + .46f * std::pow(1 - std::min(1.f, u / 1.45f), 1.9f); };')
s=s.replace('zp + ph + .24f}, {.16f, .10f, .22f}, 14, L)','zp + ph + .36f}, {.17f, .12f, .25f}, 14, L)').replace('zp + ph + .50f - .035f','zp + ph + .70f - .035f').replace('zp + ph + .40f}, {c + .14f, .08f, zp + ph + .455f}','zp + ph + .58f}, {c + .14f, .08f, zp + ph + .635f}').replace('zp + ph + .60f}, {.03f, .03f, .045f}','zp + ph + .80f}, {.03f, .03f, .045f}').replace('zp + ph + .17f + r * std::sin(e)','zp + ph + .26f + r * std::sin(e)')
rep('{92, 176, 72}','{78, 146, 62}'); rep('{44, 104, 176}); note(g1 - .13f','{38, 84, 142}); note(g1 - .13f')
rep('PANE{164, 192, 208}','PANE{150, 178, 196}')
open(p,'w').write(s)
