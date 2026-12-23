import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hav2')
from rf import *
# pp.py OUT VIEW R u,w u,w ...   crops with pixel grid
f,s=F.view(A[1]); F.size(3840,2160); i=F.film(f,s); r=int(A[2]); Z=440//(2*r)
def C(u,w):
    a=cv2.copyMakeBorder(i,r,r,r,r,cv2.BORDER_CONSTANT)[w:w+2*r,u:u+2*r]; a=cv2.resize(a,(440,440),interpolation=cv2.INTER_CUBIC)
    for k in range(0,440,88): cv2.putText(a,str(u-r+k*2*r//440),(k,12),0,.4,(0,0,255),1); cv2.putText(a,str(w-r+k*2*r//440),(0,k+24),0,.4,(255,0,0),1); cv2.line(a,(k,0),(k,440),(0,200,200),1); cv2.line(a,(0,k),(440,k),(0,200,200),1)
    return a
L=[tuple(map(int,p.split(','))) for p in A[3:]]; n=4; L+= [(-r,-r)]*(-len(L)%n) if len(L)%n else []
L=[C(*p) if p[0]>=0 else np.zeros((440,440,3),np.uint8) for p in L]
cv2.imwrite(O+A[0],np.vstack([np.hstack(L[k:k+n]) for k in range(0,len(L),n)]))
