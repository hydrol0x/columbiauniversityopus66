import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad')
import tri,json,numpy as np
tri.P=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa033824f0eb7b3ea/poses_mine.json'))
from tri import *
def top(sec,u,v,x=None,y=None):   # height of pixel (u,v) on the vertical plane x=.. or y=..
    p,d=ray(sec,u,v); t=(x-p[0])/d[0] if x is not None else (y-p[1])/d[1]; return np.round(p+d*t,2)
def h(sec,u,v,foot):              # height of pixel (u,v) above foot point (x,y): nearest point of the ray in plan
    p,d=ray(sec,u,v); f=np.array(foot[:2]); t=np.dot(f-p[:2],d[:2])/np.dot(d[:2],d[:2]); return round(float(p[2]+d[2]*t),2)
