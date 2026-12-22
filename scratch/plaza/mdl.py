import struct,sys,zlib,numpy as np
for n in sys.argv[1:]:
    b=open(f'/home/user/columbiauniversityopus66/.claude/worktrees/agent-abf2d63e7d6227ebd/assets/models/{n}.mdl','rb').read()
    print(n,len(b),b[:16])
