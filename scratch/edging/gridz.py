# ground height raster of the present model from ground.bin (campus and streets) : gz.npy at 25 cm
import struct,numpy as np,sys
W=sys.argv[1]; d=open(W+'/assets/world/ground.bin','rb').read(); p=0; n=struct.unpack_from('<i',d,p)[0]; p+=4; T=[];names=[]
for k in range(n):
    l=d[p]; s=d[p+1:p+1+l].decode(); p+=1+l; t=struct.unpack_from('<i',d,p)[0]; p+=4; a=np.frombuffer(d,np.float32,t*9,p).reshape(-1,3,3); p+=t*36
    if s in('paint','crosswalk'): continue
    T.append(a)
T=np.concatenate(T); X0,Y0,ST=-320,-330,.25; H,Wd=int(740/ST),int(560/ST); Z=np.full((H,Wd),-1e9,np.float32)
ij=np.stack([(T[...,0]-X0)/ST,(T[...,1]-Y0)/ST],-1)
for t,q in zip(T,ij):
    x0,y0=np.floor(q.min(0)).astype(int); x1,y1=np.ceil(q.max(0)).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,Wd-1),min(y1,H-1)
    if x1<x0 or y1<y0: continue
    a,b,c=q.astype(float); A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if abs(A)<1e-9: continue
    gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
    u=((b[0]-gx)*(c[1]-gy)-(b[1]-gy)*(c[0]-gx))/A; v=((c[0]-gx)*(a[1]-gy)-(c[1]-gy)*(a[0]-gx))/A; w=1-u-v; m=(u>-.02)&(v>-.02)&(w>-.02); z=u*t[0,2]+v*t[1,2]+w*t[2,2]
    S=Z[y0:y1+1,x0:x1+1]; S[m]=np.maximum(S[m],z[m])
np.save('/tmp/claude-0/s/948675706019/scratchpad/edging/gz.npy',Z); print(Z.shape,(Z>-1e8).mean())
