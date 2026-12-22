"""flick.py : change of the ground from one walking frame to the next, after moving the picture with the ground"""
import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; X=S+'texpaving/'; W,H=1280,720; F.size(W,H)
C=[[float(a) for a in l.split()[2:9]] for l in open(X+'mv.txt') if l.strip()]; K=v.K1; v.K1=v.K2=0
for n in ('old','new'):
    I=[cv2.cvtColor(cv2.imread(f'{X}fin/{n}/mv/m{i:02d}.jpg'),cv2.COLOR_BGR2GRAY).astype(np.float32) for i in range(len(C))]; I=[((i/255+.055)/1.055)**2.4 for i in I]; R={'5 to 15 m':[],'15 to 40 m':[]}
    for i in range(len(C)-1):
        c,d=np.array(C[i]),np.array(C[i+1]); f=H/2/np.tan(np.radians(c[5])/2); u,w=np.meshgrid(np.arange(W)+.5,np.arange(H)+.5); r,up,fw=None,None,None
        P=[]; o=v.unproject(np.c_[u.ravel(),w.ravel()],np.ones(W*H),c)-c[:3]; t=-c[2]/np.minimum(o[:,2],-1e-4); G=c[:3]+o*t[:,None]; D=np.hypot(G[:,0]-c[0],G[:,1]-c[1]).reshape(H,W); uv,_=v.project(G,d); m=(uv.reshape(H,W,2)-.5).astype(np.float32); J=cv2.remap(I[i+1],m[...,0],m[...,1],cv2.INTER_CUBIC); e=np.abs(J-I[i])/np.maximum(cv2.GaussianBlur(I[i],(0,0),12),1e-3)
        x=G[:,0].reshape(H,W); k=(np.abs(u-W/2)<260)&(m[...,1]<H-3)
        for q,(a,b) in zip(R,((5,15),(15,40))): R[q].append(e[k&(D>a)&(D<b)&(o[:,2].reshape(H,W)<0)])
    print(n,{q:'mean %.2f %% p99 %.1f %%'%(np.concatenate(r).mean()*100,np.percentile(np.concatenate(r),99)*100) for q,r in R.items()})
