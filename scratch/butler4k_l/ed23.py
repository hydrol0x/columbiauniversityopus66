P='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4/'
def load(f): return open(P+f).read()
s=load('src/b_butler.cpp')
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('BK{138, 99, 102}','BK{164, 128, 132}')
r('ringAt(w, wng, false, {{.02f, -.50f}, {.02f, .60f}}, ZR);','ringAt(w, wng, false, {{0, 0}, {.02f, 0}, {.02f, WK - ZR - .06f}}, ZR);')
r('{ Fr q(w, g, T); q.m.box({e, .015f, ZB - .1f}, {g.len - e, .08f, 48.93f}, L, 8 | 16); }','{ Fr q(w, g, T); q.m.box({e, .015f, ZB - .1f}, {g.len - e, .08f, 48.93f}, L, 8 | 16); q.m.box({e, -.015f, 60.45f}, {g.len - e, .08f, ZR + .02f}, L, 8); }')
r('WTOP(-.2f) + .012f}, M_PAINT, {52, 50, 50}, 16)','WTOP(-.2f) + .012f}, M_PAINT, {30, 28, 28}, 16)')
# dirt on the mouldings of the middle bays
r('auto run = [&](float hw, float pr, float z0, float z1, int skip = 8) { q.m.box(','const Tint D0{206, 194, 178}, D1{182, 168, 150}, D2{154, 140, 124}; auto run = [&](float hw, float pr, float z0, float z1, int skip = 8) { q.m.box(')
r('run(1.17f, .10f, 56.50f, 56.56f);','q.m.tint = D2; run(1.17f, .10f, 56.50f, 56.56f); q.m.tint = D1;')
r('run(1.22f, .30f, 56.78f, 56.80f, 8 | 16);','run(1.22f, .30f, 56.78f, 56.80f, 8 | 16); q.m.tint = T;')
r('run(1.03f, .14f, 53.20f, 53.27f);','q.m.tint = D1; run(1.03f, .14f, 53.20f, 53.27f); q.m.tint = D0;')
r('run(.70f, .025f, 52.72f, 53.20f);','run(.70f, .025f, 52.72f, 53.20f); q.m.tint = T;')
r('run(1.15f, .26f, 52.29f, 52.36f); {','q.m.tint = D0; run(1.15f, .26f, 52.29f, 52.36f); {')
r('for (int k = 0; k + 1 < 6; k++) { const float p = cv[k].x, u = cv[k + 1].x','for (int k = 0; k + 1 < 6; k++) { q.m.tint = k < 1 ? D1 : k < 3 ? D2 : D1; const float p = cv[k].x, u = cv[k + 1].x')
r('for (auto e : {vec3{.31f, .035f, 0}, vec3{.20f, .055f, 0}, vec3{.08f, .035f, 0}}) { for','for (auto e : {vec3{.31f, .035f, 0}, vec3{.20f, .055f, 1}, vec3{.08f, .062f, 2}}) { q.m.tint = e.z == 0 ? T : e.z == 1 ? D0 : D1; for')
r('q.m.box({m - o - e.x, -e.y, z1}, {m + o + e.x, .02f, z1 + e.x}, L, 8); } }      // moulded frames','q.m.tint = e.z == 0 ? D0 : e.z == 1 ? D1 : D2; q.m.box({m - o - e.x, -e.y, z1}, {m + o + e.x, .02f, z1 + e.x}, L, 8); } } q.m.tint = D0;      // moulded frames')
r('w.put("butler_slimconsole", fp(f, m + s * 1.05f, -.005f, 56.52f), f.yaw, 0, 0, T, .95f);','w.put("butler_slimconsole", fp(f, m + s * 1.05f, -.005f, 56.52f), f.yaw, 0, 0, D0, .95f);')
r('for (int g = 0; g < 5; g++) { sp(gy[g][0], gy[g][1], a, b); group(w, f, a, b, 20 + g * 4 + east, true); }','''for (int g = 0; g < 5; g++) { sp(gy[g][0], gy[g][1], a, b); group(w, f, a, b, 20 + g * 4 + east, true); const float m = (a + b) / 2;      // shade and dirt that gather under the hood and run down the apron
        grime(w, f, m - 1.185f, m + 1.185f, 54.4f, 56.50f, -.0035f, 14, 8, T, [&](float u, float z) { const float t = clampf((z - 54.4f) / 2.1f, 0, 1), n = nz2(u * 5 + g * 9.f, z * 1.1f, 51), q = clampf(.10f + .55f * t * t + .35f * (n - .5f) * t, 0, .6f); return vec3{1 - .70f * q, 1 - .74f * q, 1 - .80f * q}; });
        grime(w, f, m - 1.185f, m + 1.185f, 52.48f, 53.20f, -.0035f, 24, 6, T, [&](float u, float z) { const float t = clampf((z - 52.48f) / .72f, 0, 1), e = clampf(1 - std::fabs(std::fabs(u - m) - .88f) / .22f, 0, 1), q = clampf(e * (.30f + .45f * t) + .22f * t * t + .25f * (nz1(u * 7 + g * 5.f, 52) - .4f) * t, 0, .7f); return vec3{1 - .50f * q, 1 - .53f * q, 1 - .57f * q}; }); }
    // the ledge along the sides is greyer than in front, its hollow brown; under it the wall is stained in runs of a metre and more (1586, 1606, 1666 s)
    grime(w, f, -.14f, f.len + .14f, ZL + .262f, ZL + .895f, -.152f, int(f.len / .35f), 4, T, [&](float u, float z) { const float t = clampf((z - ZL - .262f) / .633f, 0, 1), q = clampf(.10f + .38f * t * nz1(u * .9f, 61) + .22f * t * nz1(u * 4.3f, 62), 0, .6f); return vec3{1 - .60f * q, 1 - .54f * q, 1 - .56f * q}; });
    grime(w, f, 0, f.len, 46.56f, ZL + .01f, -.0035f, int(f.len / .22f), 8, T, [&](float u, float z) { const float t = clampf((ZL - z) / 1.0f, 0, 1), l = clampf(.10f + 1.25f * nz1(u * .8f, 63) * (.55f + .75f * nz1(u * 3.7f, 64)), .1f, 1.1f), q = clampf(1 - t / l, 0, 1), k = std::pow(q, .6f) * .55f; return vec3{1 - .56f * k, 1 - .52f * k, 1 - .46f * k}; });''')
r('ringAt(w, {{X1, YW}, {X1, YF}, {X0, YF}, {X0, YW}, {XW, YW}, {XW, YS}, {XE, YS}, {XE, YW}}, true, LEDGE(-1.60f), ZL, L, T);','ringAt(w, {{X1, YW}, {X1, YF}, {X0, YF}, {X0, YW}, {XW, YW}, {XW, YS}, {XE, YS}, {XE, YW}}, true, LEDGE(-1.60f), ZL, L, T); { auto lo = LEDGE(0); lo.resize(11); for (auto& q : lo) q.o += .0025f; ringAt(w, {{XE, YS}, {XE, YW}}, false, lo, ZL, L, {186, 166, 144}); ringAt(w, {{XW, YW}, {XW, YS}}, false, lo, ZL, L, {186, 166, 144}); }')
open(P+'src/b_butler.cpp','w').write(s)
s=load('src/area_lettering.cpp')
r('{{N[k][1], k < 8 ? .63f : .53f, 0, k < 8 ? -.315f : -.265f, W[k]}}, butler, M_LIMESTONE, INCISED, -.0025f, .014f); }','{{N[k][1], k < 8 ? .63f : .53f, 0, k < 8 ? -.315f : -.265f, W[k]}}, k < 8 ? butler : Tint{236, 226, 214}, M_LIMESTONE, INCISED, -.0025f, .014f); if (k > 7) for (auto& l : w.protos[size_t(w.proto(std::string("butler_n_") + N[k][0]))].lod) for (auto& v : l.v) v.ex[3] = 2; }')
open(P+'src/area_lettering.cpp','w').write(s)
s=load('tools/blender/b_butler_carved.py'); r('sideconsole(b, 0, 0, l); return b      #','sideconsole(b, 0, 0, l); return b.obj("slimconsole", 32)      #'); open(P+'tools/blender/b_butler_carved.py','w').write(s)
