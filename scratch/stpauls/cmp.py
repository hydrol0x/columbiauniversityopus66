"""cmp.py OUT SCALE SEC[:x0,y0,x1,y1] ... : footage | render, optional crop in 640x360 pixels; SCALE multiplies the picture size"""
import sys, os, json, types
R = '/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae107356632990aab'
sys.path.insert(0, R + '/tools'); sys.modules.setdefault('onnxruntime', types.ModuleType('onnxruntime'))
import video_match as V, numpy as np, cv2
C = '/tmp/claude-0/s/948675706019/scratchpad/stpauls'; F = os.environ['FRAMES']; K = json.load(open(os.environ['POSES']))
S = float(sys.argv[2]); W0, H0 = 640, 360; rows = []; U = {}
for a in sys.argv[3:]:
    s = a.split(':')[0]; U[s] = V.undistort(cv2.imread(f'{F}/f_{int(s) // 2 + 1:04d}.jpg'), V.FOV, V.K1)
V.W, V.H = int(W0 * S), int(H0 * S)
eng = V.Engine(C + '/work', tex=int(os.environ.get('TEX', '512')), frames=int(os.environ.get('FR', '2'))); done = {}
for a in sys.argv[3:]:
    s, _, c = a.partition(':'); 
    if s not in done: done[s] = eng.shot('s', np.array(K[s])).rgb.copy()
    u = cv2.resize(U[s], (V.W, V.H), interpolation=cv2.INTER_CUBIC); w = done[s]; cv2.imwrite(f'{C}/work/r_{s}.png', w); cv2.imwrite(f'{C}/work/f_{s}.png', u)
    if c: x0, y0, x1, y1 = [int(float(q) * S) for q in c.split(',')]; u, w = u[y0:y1, x0:x1], w[y0:y1, x0:x1]
    p = np.hstack([u, np.zeros((u.shape[0], 6, 3), np.uint8), w]); cv2.putText(p, s, (6, p.shape[0] - 8), 0, .6, (0, 255, 255), 2); rows.append(p)
m = max(p.shape[1] for p in rows); rows = [cv2.copyMakeBorder(p, 0, 6, 0, m - p.shape[1], cv2.BORDER_CONSTANT) for p in rows]
cv2.imwrite(sys.argv[1], np.vstack(rows)); eng.close()
