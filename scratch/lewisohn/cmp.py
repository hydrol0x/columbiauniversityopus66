# cmp.py RDIR SEC... : video frame beside render r_RDIR/s<SEC>.jpg
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lewisohn')
from cam import *
D='/tmp/claude-0/s/948675706019/scratchpad/lewisohn/r_'+sys.argv[1]; T=[]
for s in sys.argv[2:]:
    r=cv2.imread(f'{D}/s{s}.jpg'); u=cv2.resize(undistort(frame(int(s)),2,1.0),(r.shape[1],r.shape[0]),interpolation=cv2.INTER_CUBIC); T.append(np.hstack([u,r]))
cv2.imwrite(D+'/cmp.jpg',np.vstack(T),[1,90])
