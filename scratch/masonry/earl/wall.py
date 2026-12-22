import sys,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa82c58ea578d56d0/tools')
import video_match as v; v.W,v.H=3840,2160
def load(f):
    P=json.load(open(S+f'refvid/{f}.poses.json')); v.FOV,v.K1,v.K2=json.load(open(S+'refvid/lens.json')).get(f,[55.5,-.08,.01]); return P
XC,YC=-86.5,.40
def hit(P,k,uv,o,n):   # plane through o (local xyz, z absolute) with normal n
    c=P[k]; C=np.array(c[:3],float); a=v.unproject(np.array([uv],float),np.ones(1),c)[0]; D=a-C; o=np.array([o[0]+XC,o[1]+YC,o[2]],float); n=np.array(n,float); q=C+D*((o-C)@n)/(D@n); return (q-[XC,YC,0]).round(3)
