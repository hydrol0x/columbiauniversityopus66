"""cmp.py OUT SEC... : photo | render rows at the stored camera"""
import sys, os, json
sys.path.insert(0, '/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4ca3d5e7fca5c35f/tools')
import types; sys.modules.setdefault('onnxruntime', types.ModuleType('onnxruntime'))
import video_match as V, numpy as np, cv2
C = '/tmp/claude-0/s/948675706019/scratchpad/chapelcourt'; F = os.environ['FRAMES']; K = json.load(open(os.environ['POSES']))
eng = V.Engine(C + '/work', tex=int(os.environ.get('TEX', '256')), frames=int(os.environ.get('FR', '1'))); R = []
for s in sys.argv[2:]:
    u = V.undistort(cv2.imread(f'{F}/f_{int(s) // 2 + 1:04d}.jpg'), V.FOV, V.K1); w = eng.shot('s', np.array(K[s])); cv2.putText(u, s, (6, 350), 0, .6, (0, 255, 255), 2); R.append(np.hstack([u, w.rgb])); cv2.imwrite(sys.argv[1], np.vstack(R)); print(s, flush=True)
eng.close()
