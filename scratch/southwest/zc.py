import numpy as np, sys
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa033824f0eb7b3ea/tools'); import campus_layout as C
g=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy'); g=g[(abs(g[:,0])<120)&(g[:,1]>-262)&(g[:,1]<-117)]
xs=[-59,-56,-53,-50,-47,-43,-39,-32,-24,-16,-7,0,7,16,24,32,39,43]
print('y     '+' '.join('%6d'%x for x in xs))
for y in list(range(-258,-120,6)):
    r=[]
    for x in xs:
        s=g[(abs(g[:,0]-x)<1.5)&(abs(g[:,1]-y)<1.5),2]
        r.append('%5.2f '%np.median(s)+('%+.2f'%(np.median(s)-C.z_south(x,y))) if len(s)>2 else '    -     ')
    print(y,' '.join(r))
