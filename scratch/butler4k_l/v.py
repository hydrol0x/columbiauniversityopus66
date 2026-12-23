# v.py OUT VIEW x0 y0 w h [scale]: film over ours at the same crop (4K film pixels); render resized to 3840
import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
o,v,x,y,w,h=sys.argv[1:7]; x,y,w,h=map(int,(x,y,w,h)); s=float(sys.argv[7]) if len(sys.argv)>7 else 1
f,t=v.split(':'); F.lens(f); i=F.film(f,int(t)); r=cv2.imread(S+f'butler4k/o/{f}_{t}.jpg'); i=cv2.resize(i,(3840,2160)) if i.shape[1]!=3840 else i; r=cv2.resize(r,(3840,2160),interpolation=cv2.INTER_CUBIC) if r.shape[1]!=3840 else r
a=[q[y:y+h,x:x+w] for q in (i,r)]; k=np.hstack(a) if h>w*.9 else np.vstack(a); cv2.imwrite(o,cv2.resize(k,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),[1,92])
