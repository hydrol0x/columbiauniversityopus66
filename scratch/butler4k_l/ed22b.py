P='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4/'
def load(f): return open(P+f).read()
s=load('src/b_butler.cpp')
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('strip(w, g, e, g.len - e, ZB - .1f, 52.6f, r1, K, BK, .06f, .24f, 52, "butler_key");','strip(w, g, e, g.len - e, ZB - .1f, 52.6f, r1, K, BK, .06f, .24f, 52, "butler_key0");')
r('const float x = g.len / 2 + (k - 9) * 3.19f, h = k == 0 || k == 18 ? .35f : .92f; block(w, g, x - h, x + h, 60.02f, 60.30f, .0f); }',
  '''// brick piers stand proud of the window bays, on a stone foot and under a moulded cap (drone1 at 22 s)
        const float x = g.len / 2 + (k - 9) * 3.19f, h0 = k == 0 ? std::min(.76f, x - e) : .76f, h1 = k == 18 ? std::min(.76f, g.len - e - x) : .76f; { Fr q(w, g, BK); q.m.box({x - h0, -.07f, 48.88f}, {x + h1, .08f, 60.05f}, K, 8 | 16 | 32); q.m.tint = T; q.m.box({x - h0, -.075f, ZB - .1f}, {x + h1, .08f, 48.88f}, L, 8 | 16); }
        for (auto z : {vec3{60.02f, 60.10f, .10f}, vec3{60.10f, 60.28f, .075f}, vec3{60.28f, 60.36f, .12f}, vec3{60.36f, 60.46f, .15f}}) block(w, g, x - h0 - (z.z - .07f), x + h1 + (z.z - .07f), z.x, z.y, z.z); }
    { Fr q(w, g, T); q.m.box({e, .015f, ZB - .1f}, {g.len - e, .08f, 48.93f}, L, 8 | 16); }''')
open(P+'src/b_butler.cpp','w').write(s)
s=load('tools/blender/b_butler_carved.py'); r('# ---- side door (east 1606 s','''def slimconsole(l): b = new("LIMESTONE", (250, 243, 231)); sideconsole(b, 0, 0, l); return b      # the same bracket by itself, for the hoods of the middle windows; origin at the top on the wall

# ---- side door (east 1606 s'''); open(P+'tools/blender/b_butler_carved.py','w').write(s)
