"""rend.py TAG secs...: engine renders from my solved cameras, kept with material and depth for later measuring"""
import sys, os, json, numpy as np, cv2
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2'; sys.path.insert(0,R+'/tools'); import video_match as vm
P='/tmp/claude-0/s/948675706019/scratchpad/pulitzer/'; vm.W,vm.H=960,540
K=json.load(open(R+'/poses_mine.json')); X=json.load(open(P+'extra.json')) if os.path.exists(P+'extra.json') else {}
e=vm.Engine('/tmp/claude-0/s/948675706019/scratchpad/pulitzer/eng',tex=512,frames=2); os.makedirs(P+'r',exist_ok=True)
for s in sys.argv[2:]:
    w=e.shot('s',(X.get(s) or K[s])); cv2.imwrite(f'{P}r/{sys.argv[1]}_{s}.png',w.rgb); np.savez_compressed(f'{P}r/{sys.argv[1]}_{s}.npz',id=w.id[...,0].astype(np.uint8),z=w.z.astype(np.float32)); print(s,flush=True)
e.close()
