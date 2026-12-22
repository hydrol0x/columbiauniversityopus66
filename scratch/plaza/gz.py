import json,sys,struct
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-abf2d63e7d6227ebd/tools')
import campus_layout as C
from shapely.geometry import Point
for a in sys.argv[1:]:
    x,y=map(float,a.split(',')); r=None
    for s,z,g in C.layers() if callable(getattr(C,'layers',None)) else C.L if hasattr(C,'L') else []:
        if g.contains(Point(x,y)): r=(s,z)
    print(a,r)
