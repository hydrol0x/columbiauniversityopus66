# rc.py OUT DIR VIEW x y ux uy len z0 h mm [side]: wall square-on, film | ours (saved renders in DIR; '-' film only), metre ticks. x0 tick = 0 at the point
import sys,json,os; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, cv2, numpy as np
F.LENS['oct23']=[40,0,0]; OVER=json.load(open(S+'avcourt/over.json')); _p=F.poses; F.poses=lambda f:{**_p(f),**{k.split(':')[1]:c for k,c in OVER.items() if k.split(':')[0]==f}}
o,D,q=sys.argv[1:4]; x,y,ux,uy,L,z0,h,mm=map(float,sys.argv[4:12]); side=len(sys.argv)>12
f,s=F.view(q); p=f'{S}avcourt/film/{f}_{int(s):04d}.jpg'
if not os.path.exists(p): cv2.imwrite(p,F.film(f,s),[1,95])
I=[cv2.imread(p)]+([cv2.imread(f'{S}avcourt/{D}/{f}_{int(s):04d}.jpg')] if D!='-' else []); F.size(3840,2160); c=F.cam(f,s); W,H=int(L*1000/mm),int(h*1000/mm); X,Z=np.meshgrid(np.arange(W)*mm/1000,z0+h-np.arange(H)*mm/1000); P=np.stack([x+ux*X,y+uy*X,Z],-1).reshape(-1,3); u=F.v.project(P,c)[0].reshape(H,W,2).astype(np.float32)
R=[]
for i in I:
    r=cv2.remap(i,u[...,0],u[...,1],cv2.INTER_LANCZOS4)
    for k in range(int(L)+1): cv2.line(r,(int(k*1000/mm),0),(int(k*1000/mm),12 if k%5 else 24),(0,255,255),1); cv2.putText(r,str(k),(int(k*1000/mm)+2,24),0,.45,(0,255,255),1)
    for k in range(int(np.ceil(z0)),int(z0+h)+1): Y=int((z0+h-k)*1000/mm); cv2.line(r,(0,Y),(12,Y),(0,255,0),1); cv2.putText(r,str(k),(14,Y+5),0,.45,(0,255,0),1)
    R.append(r)
cv2.imwrite(o,np.hstack(R) if side else np.vstack(R),[1,92]); print(R[0].shape)
