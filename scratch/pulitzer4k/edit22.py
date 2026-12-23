F='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/src/b_pulitzer.cpp'; s=open(F).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:120]); s=s.replace(a,b)
R("PINK{{255, 243, 229}, M_LIMESTONE, .085f, .03f, 1e9f, 0, 0, .02f}, PALEP{{253, 242, 234}, M_LIMESTONE, .06f, .02f, 1e9f, 0, 0, .02f};","PINK{{200, 188, 178}, M_MARBLE, .085f, .03f, 1e9f, 0, 0, .02f}, PALEP{{193, 182, 173}, M_MARBLE, .06f, .02f, 1e9f, 0, 0, .02f};      // smooth stone of the base: grey-pink marble with fine veins")
open(F,'w').write(s); print('ok')
