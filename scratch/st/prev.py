"""quick look at sculpting volumes from any camera: surface points splatted with depth, lit by a sun and a sky, darkened in hollows"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/st'); import os; os.chdir('/tmp/claude-0/s/948675706019/scratchpad/st')
import math,numpy as np,cv2
from stublib import *
def basis(yaw,pitch,roll=0):
    a,b,r=[math.radians(q) for q in (yaw,pitch,roll)]; f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u=np.array([0,0,1.]); s=np.cross(f,u); s/=np.linalg.norm(s); d=-np.cross(s,f)
    s2=s*math.cos(r)+d*math.sin(r); d2=-s*math.sin(r)+d*math.cos(r); return np.stack([s2,d2,f])
def look(pos,at,fov,roll=0): v=np.subtract(at,pos); return tuple(pos)+(math.degrees(math.atan2(v[1],v[0])),math.degrees(math.atan2(v[2],np.hypot(v[0],v[1]))),fov,roll)
def surf(G):
    P,Q=G.nets(1); N=G.normal(P,G.h*1.2); e=.03; ao=np.clip(.5+.5*G.sample(P+N*e)/e,0,1); e=.09; ao2=np.clip(.35+.65*G.sample(P+N*e)/e,0,1); return P,N,ao*ao2
def shot(S,cam,w,h,sun=(-.5,-.6,.65),amb=.45,col=(1,1,1),gloss=.25,bg=(150,150,150),gam=.8):
    B=basis(cam[3],cam[4],cam[6] if len(cam)>6 else 0); F=h/2/math.tan(math.radians(cam[5])/2); im=np.full((h,w,3),bg,np.uint8).astype(np.float32); sun=np.array(sun,float); sun/=np.linalg.norm(sun); PX=[];PY=[];PZ=[];C=[]
    for q in S:
        P,N,ao=q[:3]; c=q[3] if len(q)>3 else np.ones((len(P),3))*.55; v=P-np.array(cam[:3]); d=np.linalg.norm(v,axis=1,keepdims=True); face=(N*v).sum(1)<.12*d[:,0]; p=v@B.T; ok=face&(p[:,2]>.05); p=p[ok]; N=N[ok]; ao=ao[ok]; c=c[ok]; v=v[ok]/d[ok]
        x=p[:,0]/p[:,2]*F+w/2; y=p[:,1]/p[:,2]*F+h/2; hv=sun-v; hv/=np.linalg.norm(hv,axis=1,keepdims=True); sp=np.clip((N*hv).sum(1),0,1)**22*gloss; l=(amb*(.55+.45*N[:,2])+(1-amb)*np.clip(N@sun,0,1))*(.25+.75*ao)
        PX.append(x);PY.append(y);PZ.append(p[:,2]);C.append((c*np.array(col)*l[:,None]+sp[:,None]*ao[:,None]))
    x=np.concatenate(PX);y=np.concatenate(PY);z=np.concatenate(PZ);c=np.clip(np.concatenate(C),0,1)**gam*255; r=max(1,int(math.ceil(getattr(shot,'h',.007)*F/np.median(z)*1.25))); X=[];Y=[];Z=[];I=[]
    xi=np.floor(x-r/2+.5).astype(int); yi=np.floor(y-r/2+.5).astype(int); zb=np.full(w*h,1e9,np.float32); idx=np.full(w*h,-1)
    o=np.argsort(-z)
    for a in range(r):
        for b in range(r):
            u=xi[o]+a; t=yi[o]+b; m=(u>=0)&(u<w)&(t>=0)&(t<h); k=t[m]*w+u[m]; oo=o[m]; last=np.full(w*h,-1); last[k]=oo; g=last>=0; g2=g.copy(); g2[g]=z[last[g]]<zb[g]; zb[g2]=z[last[g2]]; idx[g2]=last[g2]
    m=idx>=0; im=im.reshape(-1,3); im[m]=c[idx[m]][:,::-1]; return im.reshape(h,w,3).astype(np.uint8)
def crop(path,box,w,h): x0,y0,x1,y1=box; a=cv2.imread(path)[y0:y1,x0:x1]; return cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
