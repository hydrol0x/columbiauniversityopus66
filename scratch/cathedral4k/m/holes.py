# where has the block no ground at all? (ground.bin less what the program drops, plus close_ground.bin), on a grid of 0.25 m
import struct, numpy as np, sys
from scipy import ndimage
A='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f2e00db1d2079db/assets/world/'
def load(f):
    d=open(A+f,'rb').read(); p=4; G={}
    for _ in range(struct.unpack_from('<i',d,0)[0]):
        L=d[p]; nm=d[p+1:p+1+L].decode(); p+=1+L; t=struct.unpack_from('<i',d,p)[0]; p+=4; G[nm]=np.frombuffer(d,'<f4',t*9,p).reshape(-1,3,3); p+=t*36
    return G
tile=lambda cx,cy:(cx>(144 if -552<cy<-484 else 148)) and -416>cy>(-576 if cx<290 else -552) and cx<338-(cy+386)*.25
ins=lambda x,y:x>148.5 and -583<y<-386 and x<345.5-(y+386)*.25
X0,Y0,C=140.,-590.,.25; W,H=int(255/C),int(206/C); M=np.zeros((H,W),bool); Z=np.full((H,W),np.nan)
def draw(T):
    for t in T:
        a,b,c=t.astype(float); D=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(D)<1e-9: continue
        x0,x1=max(0,int((min(a[0],b[0],c[0])-X0)/C)),min(W-1,int((max(a[0],b[0],c[0])-X0)/C)+1); y0,y1=max(0,int((min(a[1],b[1],c[1])-Y0)/C)),min(H-1,int((max(a[1],b[1],c[1])-Y0)/C)+1)
        if x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(X0+(np.arange(x0,x1+1)+.5)*C,Y0+(np.arange(y0,y1+1)+.5)*C); u=((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/D; v=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/D; k=(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0001); M[y0:y1+1,x0:x1+1]|=k; z=a[2]+(b[2]-a[2])*u+(c[2]-a[2])*v; q=Z[y0:y1+1,x0:x1+1]; q[k]=np.fmax(q[k],z[k])
for n,T in load('ground.bin').items():
    c=T.mean(1); k=(c[:,0]>130)&(c[:,0]<400)&(c[:,1]>-600)&(c[:,1]<-376); T=T[k]; c=c[k]
    keep=[not(tile(np.floor(q[0]/4)*4+2,np.floor(q[1]/4)*4+2) or (n=='yard' and ins(q[0],q[1]))) for q in c]; draw(T[np.array(keep,bool)])
for n,T in load('close_ground.bin').items():
    if n!='closewall': draw(T)
L,n=ndimage.label(~M)
for k,s in enumerate(ndimage.find_objects(L),1):
    a=(L[s]==k).sum()*C*C
    if a>.4: print('hole %.1f m2  x %.1f..%.1f  y %.1f..%.1f'%(a,X0+s[1].start*C,X0+s[1].stop*C,Y0+s[0].start*C,Y0+s[0].stop*C))
np.save('/tmp/claude-0/s/948675706019/scratchpad/cathedral4k/m/gz.npy',Z)
