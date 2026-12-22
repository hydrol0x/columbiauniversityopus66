import json,sys; from vid import *
d=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a148f8dad9e26a8b2/poses_mine.json'))['2346']
def W(u,v,x=-118.1): p=hit(d,(u,v),0,x); return '(%.2f %.2f)'%(p[1],p[2])
def S(u,v,y=103.): p=hit(d,(u,v),1,y); return '(%.2f %.2f)'%(p[0],p[2])
