import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a3012a63aedbac5f7/tools'); import json,numpy as np
import video_match as V
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/dodge/poses_dodge.json'))
for s in ('2196','2198'):
    print(s,P[s])
    for z in (44.69,44.92,48.17):
        print(z,[tuple(np.round(np.array(V.project(np.array([[-117.8-u,-87.14,z]]),*[P[s]])[0]).ravel()[:2],0)) for u in (0,.3,.6,.9,1.2,1.6,2,2.4,2.8)])
