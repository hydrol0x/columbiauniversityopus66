# grid.py OUT film:sec U V W : undistorted picture, with pixel ticks, 1900 wide
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,cv2,numpy as np
o=sys.argv[1]; R=[]
W0=int(__import__('os').environ.get('TW','1900')); ASP=float(__import__('os').environ.get('ASP','.45'))
for q in sys.argv[2:]:
    a=q.split(':'); f,s=a[0],a[1]; U,V,w=map(float,a[2:5]); F.lens(f)
    i=F.film(f,s) if f in F.LENS or f in('tour',) or True else None
    k=W0/w; H=int(W0*ASP); M=np.float32([[k,0,W0/2-U*k],[0,k,H/2-V*k]]); t=cv2.warpAffine(i,M,(W0,H),flags=cv2.INTER_CUBIC); st=50 if w<1300 else 100
    for u in range(int((U-w/2)//st+1)*st,int(U+w/2),st): x=int((u-U)*k+W0/2); cv2.line(t,(x,0),(x,14),(0,255,255),1); cv2.putText(t,str(u),(x+2,12),0,.42,(0,255,255),1)
    for v in range(int((V-H/k/2)//st+1)*st,int(V+H/k/2),st): y=int((v-V)*k+H/2); cv2.line(t,(0,y),(14,y),(0,255,255),1); cv2.putText(t,str(v),(2,y-2),0,.42,(0,255,255),1)
    cv2.putText(t,q,(60,30),0,.6,(0,255,0),1); R.append(t)
cv2.imwrite(o,np.vstack(R),[1,92])
