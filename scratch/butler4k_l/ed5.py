p='src/b_butler.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
R('m.quad(at(r1, a, y), at(r1, a, 0), at(r1, b, 0), at(r1, b, y), mt); }','m.quad(at(r1, a, y), at(r1, a, .10f), at(r1, b, .10f), at(r1, b, y), mt); }')
R('{c, 57.45f, 60.50f, 1.70f, false}}, 0, K, .06f);','{c, 57.45f, 60.50f, 1.70f, false}}, 0, K, .06f); for (int s = -1; s <= 1; s += 2) q.m.box({s < 0 ? c - 1.70f : c + 1.69f, 0, 57.45f}, {s < 0 ? c - 1.69f : c + 1.70f, .08f, 60.50f}, L, (s < 0 ? 2 : 1) | 4 | 8 | 16 | 32);')
R('Fr q(w, f, T); q.m.box({a, -.02f, 56.37f}, {c, .1f, 57.03f}, L, 8 | 16);','Fr q(w, f, T); if (big) for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 2; k++) { q.m.tint = k ? BK : T; q.m.box({s < 0 ? m - h : m + h - .01f, 0, k ? 57.15f : ZB}, {s < 0 ? m - h + .01f : m + h, .08f, k ? 60.3f : 57.15f}, k ? K : L, (s < 0 ? 2 : 1) | 4 | 8 | 16 | 32); } q.m.tint = T; q.m.box({a, -.02f, 56.37f}, {c, .1f, 57.03f}, L, 8 | 16);')
R('flat(w, g, 0, g.len, ZB - .1f, ZR, L, T); g.o.z = ZG;','flat(w, g, s ? .10f : 0, g.len - (s ? 0 : .10f), ZB - .1f, ZC, L, T); flat(w, g, 0, g.len, ZC, ZR, L, T); g.o.z = ZG;')
R('{.80f, .93f}, {.52f, .97f}}, 71.42f);','{.80f, .93f}, {.52f, .97f}, {.47f, .97f}}, 71.42f);')
R('{-.62f, .80f}, {-.62f, 0}}, ZE); }','{-.62f, .80f}, {-.62f, 0}}, ZE); boxW(w, {s ? XW + .12f : XE - .62f, YS, ZE}, {s ? XW + .62f : XE - .12f, YS + .02f, ZE + .79f}, L, T, 16 | 32); }')
open(p,'w').write(s)
