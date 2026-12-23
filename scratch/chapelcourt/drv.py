"""drv.py solve|keep|show ...: like video_match solve, but writes one picture per frame as soon as it is ready"""
import sys, os, json, time, math
sys.path.insert(0, '/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4ca3d5e7fca5c35f/tools')
import video_match as V, numpy as np, cv2
C = '/tmp/claude-0/s/948675706019/scratchpad/chapelcourt'; F = os.environ['FRAMES']; PF = os.environ['POSES']
load = lambda: json.load(open(PF)) if os.path.exists(PF) else {}
def keep(s, cam): K = load(); K[str(s)] = [round(float(v), 3) for v in cam]; json.dump(dict(sorted(K.items(), key=lambda q: int(q[0]))), open(PF, 'w'), indent=0)
pic = lambda s: cv2.imread(f'{F}/f_{int(s) // 2 + 1:04d}.jpg')
mode = sys.argv[1]; pre = 'overcast'; t0 = time.time()
eng = V.Engine(C + '/work', tex=int(os.environ.get('TEX', '256')), frames=int(os.environ.get('FR', '1')))
for q in sys.argv[2:]:
    v = q.split(); s = int(v[0]); img = pic(s)
    if mode == 'solve':
        g = [float(x) for x in v[1:]]; z = 1.7; cam = [g[0], g[1], z, g[2], g[3] if len(g) > 3 else 6, V.FOV]
        r = V.solve(eng, img, cam, k=V.K1, name='s', rounds=int(os.environ.get('ROUNDS', '2'))); cam = r['cam']; e = cam[2] - r['view'].ground; ok = r['ok'] and .8 < e < 2.8
        print(f"{s} {'OK' if ok else 'NOT SOLVED'} {r['inl']}/{r['n']} med {r['res']:.1f}px x {cam[0]:.2f} y {cam[1]:.2f} z {cam[2]:.2f} yaw {cam[3]:.1f} pitch {cam[4]:.1f} roll {cam[6]:.1f} eye {e:.2f} t {time.time()-t0:.0f}", flush=True)
        if r['inl'] > 40: keep(s, cam)
        w = r['view'] if os.environ.get('LAST') else eng.shot('s', cam)
    elif mode == 'hand':          # x y yaw pitch [roll] with eye 1.6 above ground
        g = [float(x) for x in v[1:]]; w = eng.shot('s', [g[0], g[1], 1.6, g[2], g[3], V.FOV, g[4] if len(g) > 4 else 0]); cam = w.cam.copy(); cam[3] = math.degrees(cam[3]); cam[4] = math.degrees(cam[4]); cam[6] = math.degrees(cam[6]); cam[5] = V.FOV; keep(s, cam); print(s, np.round(cam, 2), 'ground', w.ground)
    else: cam = np.array(load()[str(s)]); w = eng.shot('s', cam)
    u = V.undistort(img, V.FOV, V.K1); cv2.imwrite(f'{C}/m_{s}.jpg', np.vstack([np.hstack([u, w.rgb]), np.hstack([V.overlay(u, w), cv2.addWeighted(u, .5, w.rgb, .5, 0)])])); print('wrote', s, f'{time.time()-t0:.0f}s', flush=True)
eng.close()
