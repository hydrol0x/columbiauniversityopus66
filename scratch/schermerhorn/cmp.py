# cmp.py OUTDIR SEC... : pairs frame / render at 960x540 (vertical), using poses_mine.json
import sys,os,json,cv2,numpy as np
WT='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a6f2d64f811faa264'; sys.path.insert(0,WT+'/tools'); import video_match as vm
F='/tmp/claude-0/s/948675706019/scratchpad/all'; out=sys.argv[1]; os.makedirs(out,exist_ok=True); K=json.load(open(WT+'/poses_mine.json'))
fr=[(s,vm.undistort(cv2.imread(f'{F}/f_{int(s)//2+1:04d}.jpg'),55.5,vm.K1)) for s in sys.argv[2:]]
vm.W,vm.H=960,540; e=vm.Engine('/tmp/claude-0/s/948675706019/scratchpad/schermerhorn/eng',tex=1024,frames=6)
for s,u in fr:
    r=e.shot('s',K[s]).rgb; U=cv2.resize(u,(960,540),interpolation=cv2.INTER_CUBIC); cv2.imwrite(f'{out}/{s}.jpg',np.vstack([U,r]),[1,92])
e.close()
