P='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4/'
f=P+'src/b_butler.cpp'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
s=s.replace('{196, 168, 156}','{250, 200, 184}')
r('{.20f, .15f}, {.87f, .16f}}, CORN{{','{.20f, .15f}}, CSOF{{.20f, .15f}, {.45f, .154f}, {.87f, .16f}}, CORN{{')
r('ringAt(w, blk, false, CBED, ZK, L, BED);','ringAt(w, blk, false, CBED, ZK, L, {150, 138, 127}); ringAt(w, blk, false, CSOF, ZK, L, {255, 242, 228});')
r('q.m.tint = {112, 103, 94}; q.m.box({xd - XP, y0, ZC}','q.m.tint = {214, 202, 190}; q.m.box({xd - XP, y0, ZC}')
open(f,'w').write(s)
