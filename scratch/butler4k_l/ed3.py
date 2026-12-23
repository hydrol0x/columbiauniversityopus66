p='src/b_butler.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
R('w.put("console", fp(f, m + s * (h - .13f), .0f, 54.98f), f.yaw, 0, 0, T, .88f);','w.put("butler_console", fp(f, m + s * (h - .13f), -.02f, 55.0f), f.yaw, 0, 0, T, .75f);')
R('{ Fr q(w, f, T); q.m.box({0, -.09f, ZB - .25f}, {f.len, .15f, ZB + .02f}, L, 8 | 16); }','{ Fr q(w, f, T); q.m.box({0, -.09f, ZB - .25f}, {f.len, .15f, ZB + .02f}, L, 8 | 16); q.m.box({0, 0, 60.27f}, {f.len, .3f, ZR + .05f}, L, 8 | 32); }')
# the spring line of the pavilion arches had a floor across it, seen from above and below
R('q.m.wall(c - R2, c + R2, 48.95f, zs, {{c, 48.95f, zs, R1, false}}, .42f, L, -.02f);','q.m.wall(c - R2, c - R1, 48.95f, zs, {}, 0, L, -.02f); q.m.wall(c + R1, c + R2, 48.95f, zs, {}, 0, L, -.02f); for (int s = -1; s <= 1; s += 2) q.m.box({s < 0 ? c - R1 - .06f : c + R1, -.02f, 48.95f}, {s < 0 ? c - R1 : c + R1 + .06f, .42f, zs}, L, (s < 0 ? 1 : 2) | 4 | 8 | 16 | 32);')
R('if (s) std::reverse(c.begin(), c.end()); else std::reverse(c.begin(), c.end()), std::reverse(c.begin(), c.end()); m.poly(c, M_COPPER);','if (!s) std::reverse(c.begin(), c.end()); m.poly(c, M_COPPER);')
s=s.replace('.16f, .16f, 8, M_PAINT, false)','.16f, .16f, 8, M_PAINT, true)')
open(p,'w').write(s)
