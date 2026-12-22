import sys,numpy as np,cv2; from scipy.spatial import cKDTree
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f7f89f7e59fa8ec'; sys.path.insert(0,W+'/tools'); import cook_walls as C; C.SCAN='src'; from band import *
from cook_walls import blurw
import os
N=C.N=int(os.environ.get('NN',2048))
def noise(*a,**k): k.setdefault('size',N); return C.noise(*a,**k)

def cells(mm,cell,seed,warp=.25,k=1,jit=.5,ay=1.):
    """periodic Voronoi cells of about `cell` mm: index, offset to the centre in mm, distance to the nearest and the second centre"""
    r=np.random.default_rng(seed); T=N*mm; n=int(round(T/cell)); ny=int(round(T/cell*ay)); g=np.stack(np.meshgrid(np.arange(n),np.arange(ny)),-1).reshape(-1,2).astype(np.float64); P=((g+.5+r.uniform(-jit,jit,g.shape))*T/np.array([n,ny]))%T
    yy,xx=np.mgrid[0:N,0:N].astype(np.float32)*mm; w=min(N//4,max(8,int(T/cell*1.6))); xx=(xx+noise(w,seed+1,4,.6)*cell*warp)%T; yy=(yy+noise(w,seed+2,4,.6)*cell*warp)%T
    d,i=cKDTree(P*[1,ay],boxsize=[T,T*ay]).query(np.stack([xx.ravel(),yy.ravel()*ay],1)%[T,T*ay],k=max(k,1),workers=2); i0=(i if k==1 else i[:,0]).reshape(N,N); o=np.stack([xx,yy],-1)-P[i0]; o=(o+T/2)%T-T/2
    return i0,o.astype(np.float32),(d.reshape(N,N) if k==1 else d.reshape(N,N,k)).astype(np.float32),len(P)
def granite2(T,seed,big=10.,share=(.45,.45,.10),cols=None,matrix=(.55,.35),bio=.05,biomm=2.4,clump=13.,grain=.10):
    mm=T/N; r=np.random.default_rng(seed)
    i1,o1,_,n1=cells(mm,big,seed+10,.10); a=r.uniform(0,np.pi,n1)[i1]; ex=r.uniform(.34,.62,n1)[i1]*big; ey=r.uniform(.26,.48,n1)[i1]*big; u=np.abs(o1[...,0]*np.cos(a)+o1[...,1]*np.sin(a))/ex; v=np.abs(-o1[...,0]*np.sin(a)+o1[...,1]*np.cos(a))/ey; q=(u**3+v**3)**(1/3)+.13*noise(260,seed+3,3,.7); feld=np.clip((1-q)*big*.35/mm*.6+.5,0,1)
    k1=r.choice(len(share),n1,p=np.array(share)/sum(share)); C1=np.array(cols['feld'])[k1]*np.exp(r.normal(0,.07,n1))[:,None]
    i2,o2,_,n2=cells(mm,big*.42,seed+20,.22); k2=r.random(n2); C2=np.where((k2<matrix[0])[:,None],np.array(cols['quartz'])*np.exp(r.normal(0,.11,n2))[:,None],np.array(cols['plag'])*np.exp(r.normal(0,.08,n2))[:,None])
    f=feld[...,None]; c=C2[i2]*(1-f)+C1[i1]*f
    i3,o3,_,n3=cells(mm,biomm,seed+30,.35,ay=1.55); T_=N*mm; cnt=np.maximum(np.bincount(i3.ravel(),minlength=n3),1); av=lambda x:np.bincount(i3.ravel(),x.ravel(),minlength=n3)/cnt
    cl=noise(int(T_/clump),seed+31,2,.8,ax=.62)+.22*noise(int(T_/70),seed+32,3); edge=np.exp(-((q-1)/.22)**2); s=av(cl+.9*edge-.5*feld)+r.normal(0,.30,n3); t0,t1=np.quantile(s[cnt>1],(1-bio*1.5,1-bio*.35)); k=np.clip((s-t0)/(t1-t0),0,1)**.8
    m=blurw(k[i3].astype(np.float32),.62); sh=np.exp(r.normal(0,.35,n3))[i3]; c=np.exp(np.log(c)*(1-m[...,None])+np.log(np.array(cols['bio'])*sh[...,None])*m[...,None])
    h=noise(int(T_/2.2),seed+4,3,.75)*.5+noise(int(T_/7),seed+5,2)*.35; c=c*np.exp(grain*(noise(int(T_/1.7),seed+6,3,.8)))[...,None]
    return c.astype(np.float32),m,feld,h
WH=dict(feld=[(.66,.655,.64),(.67,.62,.585),(.62,.58,.51)],plag=(.66,.655,.64),quartz=(.545,.555,.565),bio=(.055,.055,.052))
if __name__=='__main__':
    c,m,f,h=granite2(.537*N,5,cols=WH,**eval('dict('+(sys.argv[1] if len(sys.argv)>1 else '')+')')); print('cover',m.mean(),f.mean()); im=(C.srgb(c)*255).astype(np.uint8); j=cv2.resize(im,None,fx=.537/1.1,fy=.537/1.1,interpolation=cv2.INTER_AREA); print('new ',bands(j,1.1).round(3),hist(j,1.1)); 
    ph=cv2.imread('ph/12463u.tif')[...,::-1][3525:3925,800:1500]; k=j[:400,:700] if N>1500 else np.pad(j,((0,0),(0,300),(0,0)),mode='wrap')[:400,:700]*(ph.mean()/j.mean()); cv2.imwrite('cmp1.jpg',np.clip(np.vstack([ph,k]),0,255).astype(np.uint8)[...,::-1])
