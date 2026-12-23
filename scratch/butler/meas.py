import json,sys,numpy as np
from und import vm
W,H=640,360
def cam(s,PF='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad09eb5e50d2a1910/poses_mine.json'): return json.load(open(PF))[str(s)]
def ray(c,u,v): return np.array([(u-W/2)/vm.focal(c[5]),(v-H/2)/vm.focal(c[5]),1])@vm.basis(c[3],c[4],c[6])
def ony(c,u,v,y): r=ray(c,u,v); t=(y-c[1])/r[1]; return c[0]+t*r[0],c[2]+t*r[2]
def onx(c,u,v,x): r=ray(c,u,v); t=(x-c[0])/r[0]; return c[1]+t*r[1],c[2]+t*r[2]
