R0='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/src/'
F=R0+'masonry.h'; s=open(F).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:120]); s=s.replace(a,b)
R("up(left ? c0 : c0 - 1, 45, .1f, .5f, 170); up(left ? c0 - 1 : c0, 60, 0, q.dirt * 2, 110);","up(left ? c0 : c0 - 1, 35, -.2f, q.mid * .85f, 215); up(left ? c0 - 1 : c0, 50, -.2f, .16f + q.dirt * 2, 160);")
open(F,'w').write(s)
F=R0+'b_pulitzer.cpp'; s=open(F).read()
R("PINK{{200, 188, 178}, M_MARBLE,","PINK{{238, 224, 212}, M_MARBLE,"); R("PALEP{{193, 182, 173}, M_MARBLE,","PALEP{{230, 217, 206}, M_MARBLE,")
R("std::vector<Prof>{{0, 46.90f}, {0, 47.42f},","std::vector<Prof>{{0, 46.84f}, {0, 47.42f},")
R("b.tint = mas::vary(t, uint32_t(seed * 97 + int(k)), .055f); mas::run(b, q, false, M, z, LIM); } b.tint = {};","b.tint = mas::vary(t, uint32_t(seed * 97 + int(k)), .055f); mas::run(b, q, false, M, z, LIM); if (k) { b.tint = {92, 82, 74}; mas::run(b, {pt(s0 - gap), pt(s0)}, false, M, z, LIM); } } b.tint = {};")
open(F,'w').write(s); print('ok')
