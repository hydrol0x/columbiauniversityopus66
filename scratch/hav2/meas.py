import os,sys; os.environ['WT']='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a3b7f88ae307fb35d'; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hav2')
from me import *
import f2
def tri(*o):   # each: (view, axis, plane value, h, z) as read from an ort picture
    obs=[]
    for q,ax,val,h,z in o:
        P=[val,h,z] if ax=='x' else [h,val,z] if ax=='y' else [h,z,val]; uv,d=proj(q,P); obs.append((q,uv[0][0],uv[0][1]))
    return meet(*obs)
