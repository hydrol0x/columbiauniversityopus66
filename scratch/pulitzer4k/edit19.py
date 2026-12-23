F='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/src/masonry.h'; s=open(F).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:120]); s=s.replace(a,b)
# ends: dark like the slope only at the very bottom, tone continues
R("up(left ? c0 : c0 - 1, 40, .5f, .85f, 210); up(left ? c0 - 1 : c0, 62, .3f, q.dirt * 1.6f, 120); up(left ? c0 - 2 : 1, 12, .1f, 1, 250);","up(left ? c0 : c0 - 1, 30, .2f, .9f, 230); up(left ? c0 - 1 : c0, 52, .1f, .62f, 200); up(left ? c0 - 2 : 1, 12, .1f, 1, 250);")
open(F,'w').write(s); print('ok')
