"""refresh the layout-only parts of features.json (points, hedges, walls) without re-draping the ground"""
import json,sys
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4ca3d5e7fca5c35f/tools'); import campus_layout as C
p='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4ca3d5e7fca5c35f/assets/world/features.json'; F=json.load(open(p)); n=lambda o: json.loads(json.dumps(o))
for k,v in (('points',C.P),('hedges',C.HEDGES),('walls',C.WALLS)): print(k,len(F[k]),len(v),sum(a!=b for a,b in zip(F[k],n(v)))); F[k]=n(v)
json.dump(F,open(p,'w'),separators=(',',':'))
