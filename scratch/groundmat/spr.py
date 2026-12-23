import sys;sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-aab7b486a5c4a4244/tools');sys.argv=['x','','/tmp/claude-0/s/948675706019/scratchpad/groundmat/tex'];sys.dont_write_bytecode=True
import cook_ground as G,numpy as np,cv2
rg=np.random.default_rng(1);r=[]
A=[G.yewshoot(rg,300,.2,54.) for _ in range(3)]+[G.lobed(rg,300,.25,45,G.IVYL,(.2,.3,.12),(.45,.53,.3))]+[G.lobed(rg,300,.25,55,G.OVAL,(.27,.37,.13),(.42,.5,.24)),G.lobed(rg,300,.5,95,G.PLANE,(.44,.32,.2),(.52,.41,.27),13.,.3,.25)]
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/groundmat/spr.jpg',np.clip(np.vstack([np.hstack([(q[...,2::-1]+.9*(1-q[...,3:4])) for q in A]),np.hstack([np.dstack([.5-q[...,5]*.4,.5-q[...,6]*.4,q[...,4]*.08]) for q in A])]),0,1)*255)
