import sys,os,types,cv2,numpy as np
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae107356632990aab'; sys.path.insert(0,R+'/tools'); sys.modules.setdefault('onnxruntime',types.ModuleType('onnxruntime'))
import video_match as V
C='/tmp/claude-0/s/948675706019/scratchpad/stpauls'; V.W,V.H=640,360; e=V.Engine(C+'/work',tex=512,frames=2); O=[]
for a in sys.argv[2:]: O.append(e.shot('s',np.array([float(q) for q in a.split(',')])).rgb.copy())
if len(O)&1: O.append(O[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(O[i:i+2]) for i in range(0,len(O),2)])); e.close()
