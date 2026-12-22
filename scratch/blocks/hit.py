import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad')
import json,tri,numpy as np,os
from tri import ray
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a45786a44b843a08b'; tri.P.update(json.load(open(W+'/poses_mine.json')))
def hx(s,x,pts,off=(0,0),k=1):   # plane x=const: gives y,z ; pts in crop pixels /k + off
    r=[]
    for a,b in pts: p,d=ray(s,a/k+off[0],b/k+off[1]); t=(x-p[0])/d[0]; q=p+d*t; r.append((round(q[1],2),round(q[2],2)))
    return r
def hy(s,y,pts,off=(0,0),k=1):
    r=[]
    for a,b in pts: p,d=ray(s,a/k+off[0],b/k+off[1]); t=(y-p[1])/d[1]; q=p+d*t; r.append((round(q[0],2),round(q[2],2)))
    return r
