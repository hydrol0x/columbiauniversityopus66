# ov.py OUT VIEW x y w h k  < lines "x y z x y z ... [# label]" in world metres; draws them over the film
import sys,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, cv2, numpy as np
F.LENS['oct23']=[40,0,0]; OVER=json.load(open(S+'avcourt/over.json')); _p=F.poses; F.poses=lambda f:{**_p(f),**{k.split(':')[1]:c for k,c in OVER.items() if k.split(':')[0]==f}}
o,q=sys.argv[1:3]; x,y,w,h=map(int,sys.argv[3:7]); k=float(sys.argv[7]); f,s=F.view(q); i=F.film(f,s); F.size(3840,2160); c=F.cam(f,s); I=cv2.resize(i[y:y+h,x:x+w],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
C=[(0,0,255),(0,255,255),(255,255,0),(0,255,0),(255,0,255)]
for n,l in enumerate(sys.stdin):
    if not l.strip(): continue
    P=np.array([float(t) for t in l.split('#')[0].split()]).reshape(-1,3); u=(F.v.project(P,c)[0]-[x,y])*k; cv2.polylines(I,[np.round(u*8).astype(np.int32).reshape(-1,1,2)],False,C[n%5],1,cv2.LINE_AA,3)
cv2.imwrite(o,I,[1,92])
