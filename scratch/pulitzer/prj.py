from ba2 import *
import os
R=os.environ.get('RR','/home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2')
A=json.load(open('my2.json')); B=json.load(open(R+'/poses_mine.json'))
def pr(s,pts,K=A): return np.round(V.project(np.array(pts,float),K[str(s)],V.K1)[0],1).tolist()
