# measured crowns: watershed of the 2017 lidar canopy seeded at our trunks -> width, height, base, centre offset for each tree of the layout
import json,numpy as np,cv2
from scipy import ndimage as ni
S='/tmp/claude-0/s/948675706019/scratchpad/'; W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07/'
P=np.array(np.load(S+'seasons/canopy.npy')); P=P[(P[:,4]==1)|(P[:,4]==2)]; g=P[P[:,4]==2]; r=.4; nx,ny=int(380/r),int(660/r)
def cell(a): return ((a[:,1]+330)/r).astype(int).clip(0,ny-1),((a[:,0]+190)/r).astype(int).clip(0,nx-1)
z=np.zeros((ny,nx)); n=np.zeros((ny,nx)); np.add.at(z,cell(g),g[:,2]); np.add.at(n,cell(g),1); w=ni.gaussian_filter(n,3); gz=ni.gaussian_filter(z,3)/np.maximum(w,1e-6); far=w<.02; idx=ni.distance_transform_edt(far,return_distances=False,return_indices=True); gz=gz[tuple(idx)]
v=P[P[:,4]==1]; j,i=cell(v); h=v[:,2]-gz[j,i]; k=(h>1.3)&(h<32); v,j,i,h=v[k],j[k],i[k],h[k]; multi=(v[:,3]%10)>1
a=np.zeros((ny,nx)); b=np.zeros((ny,nx)); np.add.at(a,(j,i),multi); np.add.at(b,(j,i),1); veg=(ni.gaussian_filter(a,1.2)/np.maximum(ni.gaussian_filter(b,1.2),1e-6)>.42)&(b>0); veg=ni.binary_closing(veg,iterations=1)
H=np.zeros((ny,nx),np.float32); np.maximum.at(H,(j,i),h); H=np.where(veg,H,0); Hs=ni.gaussian_filter(ni.maximum_filter(H,3),1.0)*(ni.maximum_filter(H,3)>1.3)
F=json.load(open(W+'assets/world/features.json')); T=F['trees']; M=np.zeros((ny,nx),np.int32); M[Hs<=1.2]=1
for q,t in enumerate(T):
    x,y=t[0],t[1]
    if abs(x)<189 and abs(y)<329: c=(int((x+190)/r),int((y+330)/r)); cv2.circle(M,c,2,q+2,-1)
im=cv2.cvtColor((255-np.clip(Hs*10,0,255)).astype(np.uint8),cv2.COLOR_GRAY2BGR); L=M.copy(); cv2.watershed(im,L); np.save(S+'seasons/ws.npy',L)
lab=L[j,i]; ok=veg[j,i]; out={}; oo=np.argsort(lab[ok]); vl=lab[ok][oo]; vv=v[ok][oo]; hh=h[ok][oo]
for q,t in enumerate(T):
    s,e=np.searchsorted(vl,[q+2,q+3])
    if e-s<60: continue
    x,y=t[0],t[1]; p=vv[s:e]; hq=hh[s:e]; top=np.percentile(hq,99); area=(L==q+2).sum()*r*r; R=np.sqrt(area/np.pi); cx,cy=p[:,0].mean()-x,p[:,1].mean()-y; m=hq>top*.12; prof=[]
    for f in np.arange(.05,1,.1):
        u=p[(hq>top*(f-.05))&(hq<=top*(f+.05))]; prof.append(float(np.percentile(np.hypot(u[:,0]-x-cx,u[:,1]-y-cy),80)) if len(u)>4 else 0.)
    out[q]=dict(x=x,y=y,sp=t[3],dbh=t[2],h=float(top),R=float(R),base=float(np.percentile(hq[m],3)),cx=float(cx),cy=float(cy),n=int(e-s),prof=[round(a,1) for a in prof])
json.dump(out,open(S+'seasons/crowns.json','w')); print(len(out),'of',len(T))
