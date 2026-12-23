# cameras of 240 and 256 from the block's own corners (ped.npy) into the world, written to poses_mine.json
import json,numpy as np
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/'; p=np.load('/tmp/claude-0/s/948675706019/scratchpad/st/ped.npy'); M=json.load(open(W+'poses_mine.json')); O=(-.15,-52.645-1.40*.664,45.249+(.68+1.24)*.664)
for n,q in (('240',p[:6]),('256',p[6:12])): M[n]=[round(float(a),4) for a in (q[0]+O[0],q[1]+O[1],q[2]+O[2],q[3],q[4],55.5,-q[5])]; print(n,M[n])
json.dump(M,open(W+'poses_mine.json','w'),indent=0)
