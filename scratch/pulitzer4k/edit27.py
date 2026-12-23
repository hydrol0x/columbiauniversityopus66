R0='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/'
F=R0+'src/masonry.h'; s=open(F).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:140]); s=s.replace(a,b)
R("m); at(4, dn(.42f), .84f, .03f, 205); at(3, dn(.42f), .84f, .03f, 205);","m); const float vt = std::min(.84f, q.mid + .10f); at(4, dn(.42f), vt, .03f, 205); at(3, dn(.42f), vt, .03f, 205);")
open(F,'w').write(s)
F=R0+'src/b_pulitzer.cpp'; s=open(F).read()
R("RP{.052f, DEP, .055f, .050f, .024f, .015f, 0, .84f, .08f}","RP{.072f, DEP, .060f, .055f, .028f, .020f, 0, .54f, .06f}"); R("const float G = 0, DEP = .042f,","const float G = 0, DEP = .055f,")
R("{.11f, 1.28f}, {.15f, 1.29f}, {.17f, 1.31f}, {.215f, 1.37f}, {.235f, 1.41f}, {.235f, 1.50f}}","{.11f, 1.28f}, {.13f, 1.285f}, {.145f, 1.30f}, {.18f, 1.345f}, {.19f, 1.35f}, {.19f, 1.46f}}")
R("{.235f, 1.505f}, {.86f, 1.47f}, {.86f, 1.45f}, {.88f, 1.45f}}","{.19f, 1.46f}, {.86f, 1.445f}, {.86f, 1.43f}, {.88f, 1.43f}}"); R("{{.88f, 1.45f}, {.88f, 1.55f}, {.90f, 1.565f}}","{{.88f, 1.43f}, {.88f, 1.545f}, {.90f, 1.565f}}")
R("{q.x + n * .235f, q.y - c * .235f, ZSOF + 1.395f}","{q.x + n * .19f, q.y - c * .19f, ZSOF + 1.350f}"); R("m.box({-.052f, -.125f, 0}, {.052f, .01f, .115f}, LIM, 8);","m.box({-.052f, -.105f, 0}, {.052f, .01f, .105f}, LIM, 8);")
R("b.frame({c.x + o.x * .155f, c.y + o.y * .155f, ZSOF + 1.295f}","b.frame({c.x + o.x * .130f, c.y + o.y * .130f, ZSOF + 1.283f}"); R("{.036f, -.085f, .105f}, {-.036f, -.085f, .105f}","{.034f, -.062f, .068f}, {-.034f, -.062f, .068f}")
R("LIM, 2.4f, .22f, 57);      // its cap","LIM, .9f, .22f, 57);      // its cap"); R("(v.p.z > 47.6f ? .55f : .10f)","(v.p.z > 47.6f ? .95f : .30f)"); R("mixf(v.c[0], 158, m)","mixf(v.c[0], 150, m)"); R("mixf(v.c[2], 74, m)","mixf(v.c[2], 66, m)")
R('w.put("pz_col_s", fp(S, x, ya, ZA), S.yaw);','w.put("pz_col_s", fp(S, x, ya, ZA - .07f), S.yaw);')
open(F,'w').write(s)
F=R0+'tools/blender/b_pulitzer.py'; s=open(F).read(); R("H, HS = 10.65, 10.77 ","H, HS = 10.65, 10.84 "); open(F,'w').write(s); print('ok')
