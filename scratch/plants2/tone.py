# tone.py TAG KEY x0,y0,x1,y1 ...  mean colour of the same share of the cut-out (0..1) in film, before and now
import sys,cv2,numpy as np
O='/tmp/claude-0/s/948675706019/scratchpad/plants2/o/'; T=sys.argv[1]; k=None
for a in sys.argv[2:]:
    if ',' not in a: k=a; continue
    x0,y0,x1,y1=[float(v) for v in a.split(',')]; r=[]
    for t in ('film','a',T):
        i=cv2.imread(O+f'{k}_{t}.jpg'); h,w=i.shape[:2]; c=i[int(y0*h):int(y1*h),int(x0*w):int(x1*w)].reshape(-1,3)[:,::-1].astype(float); r.append('%3d %3d %3d (sd %2d)'%(*c.mean(0),c.mean(1).std()))
    print(k,a,' | '.join(r))
