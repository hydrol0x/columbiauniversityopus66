# pt.py VIEW name:x,y,w,h ... -> mean colour film | ours, R/B
import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
f,t=sys.argv[1].split(':'); F.lens(f); i=F.film(f,int(t)); r=cv2.imread(S+f'butler4k/o/{f}_{t}.jpg'); r=cv2.resize(r,(3840,2160)); i=cv2.resize(i,(3840,2160)) if i.shape[1]!=3840 else i
for a in sys.argv[2:]:
    n,b=a.split(':'); P=[tuple(map(int,q.split(','))) for q in b.split('/')]; (x,y,w,h)=P[0]; (x2,y2,w2,h2)=P[-1]
    m=lambda I,x,y,w,h: I[y:y+h,x:x+w].reshape(-1,3).mean(0)[::-1]
    p,q=m(i,x,y,w,h),m(r,x2,y2,w2,h2); print(f'{n:14s} film {p.round()} R/B {p[0]/p[2]:.2f} | ours {q.round()} R/B {q[0]/q[2]:.2f} | lum {p.mean()/q.mean():.2f}')
