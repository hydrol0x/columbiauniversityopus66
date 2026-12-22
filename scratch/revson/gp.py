import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/tools')
from video_match import *
import json
PF='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/poses_mine.json'
Kp=json.load(open(PF)); ZD=48.42
def ray(sec,u,v,sc=2.4,ox=0,oy=0):
    c=Kp[str(sec)]; u=ox+u/sc; v=oy+v/sc; d=np.array([(u-W/2)/focal(c[5]),(v-H/2)/focal(c[5]),1.])@basis(c[3],c[4],c[6]); return np.array(c[:3]),d
def G(sec,u,v,z=ZD,**k): o,d=ray(sec,u,v,**k); t=(z-o[2])/d[2]; p=o+d*t; return p.round(2)
def up(sec,foot,u,v,**k):   # height of the pixel above the vertical through foot (x,y)
    o,d=ray(sec,u,v,**k); t=np.dot(np.array(foot[:2])-o[:2],d[:2])/np.dot(d[:2],d[:2]); return round(float(o[2]+d[2]*t),2)
def VX(sec,u,v,x,**k): o,d=ray(sec,u,v,**k); return (o+d*((x-o[0])/d[0])).round(2)      # on plane x=
def VY(sec,u,v,y,**k): o,d=ray(sec,u,v,**k); return (o+d*((y-o[1])/d[1])).round(2)
