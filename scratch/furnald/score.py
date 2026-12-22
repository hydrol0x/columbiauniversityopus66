# score.py DIR... : colour and structure score of saved renders against the footage, same measure as video_match.py rank
import sys,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a062b9b3c045035b3/tools')
import video_match as v
for d in sys.argv[1:]:
    o=[]
    for s in (1888,1914,1934,1938,1940,2014,2016,1954,1958):
        r=cv2.imread(f'{d}/f{s}.jpg')
        if r is None: continue
        u=v.undistort(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(s//2+1)),v.FOV,v.K1); c,e,_,_=v.score(u,r); o.append((s,c,e))
    print(d,' '.join('%d:%.1f/%.2f'%q for q in o),' mean %.1f / %.3f'%(np.mean([q[1] for q in o]),np.mean([q[2] for q in o])))
