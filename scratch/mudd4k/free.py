# free.py OUT.jpg x y z yaw pitch fov [x y z yaw pitch fov ...]  : our model from free viewpoints, 1600x900 each, stacked  (uses video_match, morningside)
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, numpy as np, cv2
a=[float(q) for q in sys.argv[2:]]; F.size(1600,900); F.lens('tour'); e=F.v.Engine(os.environ.get('TMPDIR','/tmp')+'/free%d'%os.getpid(),tex=2048,frames=14); o=[]
for k in range(0,len(a),6): r=e.shot('s%d'%k,a[k:k+6]+[0],os.environ.get('PRESET') or 'overcast'); o.append(r.rgb)
e.close(); cv2.imwrite(sys.argv[1],np.vstack(o),[cv2.IMWRITE_JPEG_QUALITY,88])
