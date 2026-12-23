import json,sys
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2/poses_mine.json'
def add(s,x,fov=55.5):
    P=json.load(open(W)); P[str(s)]=[round(float(v),3) for v in (*x[:5],fov,x[5])]; json.dump(dict(sorted(P.items(),key=lambda q:int(q[0]))),open(W,'w'),indent=0)
