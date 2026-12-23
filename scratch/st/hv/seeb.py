# seeb.py OUT.jpg views(b/f+name or free) [parts: h=head u=bust o=old model without head, O=old model whole] [H mm] : new parts together with the exported model
import sys,json,os,time,subprocess,importlib,numpy as np,cv2
D='/tmp/claude-0/s/948675706019/scratchpad/st/'; sys.path.insert(0,D); sys.path.insert(0,D+'hv'); import stublib; from sculptlib import *; import alma_head as a; from mdl import load
out,views,parts=sys.argv[1],sys.argv[2].split(','),sys.argv[3]; H=float(sys.argv[4]) if len(sys.argv)>4 else 2.; MESH=[]; W=900
def nets(G): P,Q=G.shell(); return P,G.normal(P),np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]).astype(np.int32)
R,t,k=a.place()
if 'h' in parts:
    f=D+'hv/head_%s.npz'%H; m=max(os.path.getmtime(a.__file__),0)
    if os.path.exists(f) and os.path.getmtime(f)>m and 'H' not in parts: z=np.load(f); MESH.append((z['P'],z['N'],z['T']))
    else:
        G=Grid(t+k*V(-150,-125,-150),t+k*V(150,160,245),H*k); a.sculpt(G,R,t,k); q=nets(G); np.savez(f,P=q[0],N=q[1],T=q[2]); MESH.append(q)
    MESH.append(a.extra(R,t,k))
if 'u' in parts: import alma_bust as b; importlib.reload(b); G=b.grid(H*.0016); b.sculpt(G); MESH.append(nets(G))
if 'o' in parts.lower():
    W_=D+'hv/old.mdl'; P,I,v=load(W_)[0]; P=P+np.array([0,1.40*.664,.385-1.659]); N=v[:,12:24].tobytes()
    q=v[:,12:16].view(np.int8).astype(float)[:,:3]; T=P[I]; c=T.mean(1); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); keep=np.ones(len(I),bool)
    if 'o' in parts: keep=~((c[:,2]>2.23)&(np.abs(c[:,0]+.01)<.24)&(c[:,1]>1.2)&~((np.abs(c[:,0])>.17)&(c[:,2]<2.30)))
    if 'u' in parts: P=b.aside(P); T=P[I]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    n=np.zeros_like(P); np.add.at(n,I.ravel(),np.repeat(fn,3,0)); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); MESH.append((P,n,I[keep].astype(np.int32)))
P=np.concatenate([m[0] for m in MESH]); N=np.concatenate([m[1] for m in MESH]); b_=np.cumsum([0]+[len(m[0]) for m in MESH]); T=np.concatenate([m[2]+o for m,o in zip(MESH,b_)]).astype(np.int32)
MF=json.load(open(D+'hv/cams.json')); MB=json.load(open(D+'hv/camsb.json')); C=[]
def cam(az,el,d,c):
    e,z=np.radians(el),np.radians(az); f=V(-math.sin(z)*math.cos(e),math.cos(z)*math.cos(e),math.sin(e)); r=unit(np.cross(f,V(0,0,1))); u=np.cross(r,f); o=np.array(c)-f*8; F_=W/d*8; return np.array([[F_,0,W/2],[0,F_,W/2],[0,0,1]])@np.c_[np.stack([r,-u,f]),-np.stack([r,-u,f])@o]
free=dict(front=(0,0,1.1,(0,1.4,2.2)),side=(90,0,1.1,(0,1.5,2.2)),sideL=(-90,0,1.1,(0,1.5,2.2)),q=(35,10,1.1,(0,1.4,2.2)),top=(0,-35,1.0,(0,1.4,2.2)),all=(20,8,3.2,(0,1.2,1.6)))
for v in views: C.append(np.array((MB if v[0]=='b' else MF)[v[1:]]) if v[1:] in MF else cam(*free[v]))
with open(D+'hv/in.bin','wb') as f: np.array([len(P),len(T),len(C)],np.int32).tofile(f); P.astype(np.float32).tofile(f); N.astype(np.float32).tofile(f); T.tofile(f); np.array(C).tofile(f)
subprocess.run([D+'hv/ras',str(W),str(W),D+'hv/in.bin',D+'hv/out.bin']); O=np.fromfile(D+'hv/out.bin',np.float32).reshape(len(C),W,W,4); rows=[]
for v,c,o in zip(views,C,O):
    n=o[...,:3]; n=n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-6); A3=c[:,:3]; y,x=np.mgrid[0:W,0:W]; d=np.linalg.solve(A3,np.stack([x.ravel()+.5,y.ravel()+.5,np.ones(W*W)])).T.reshape(W,W,3); d/=np.linalg.norm(d,axis=-1,keepdims=True); r=d-2*(d*n).sum(-1,keepdims=True)*n
    sun=unit(V(-.55,-.75,.62)) if v[1:] in('feb21248','kid206') else unit(V(.1,-.5,.9)); di=np.clip((n@sun),0,1); sp=np.clip(r@sun,0,1); sky=np.clip(.5+.5*r[...,2],0,1)*np.clip(.6-.4*r[...,1],0,1); I=.05+.16*di+.27*sky**2+.5*sp**18+.05*np.clip(n[...,2]*.5+.5,0,1); m=o[...,3]>0
    z=np.where(m,o[...,3],0).astype(np.float32); bl=cv2.GaussianBlur(z,(0,0),14)/np.maximum(cv2.GaussianBlur(m.astype(np.float32),(0,0),14),1e-3); I=I*np.clip(1-(z-bl)*6,.35,1.15); g=np.where(m,np.clip(I,0,1)**.6*235,60)[...,None].repeat(3,-1).astype(np.uint8)
    if v[1:] in MF: f=cv2.imread(D+'hv/%s_%s.png'%(v[0],v[1:])); rows.append(np.vstack([f,g]))
    else: rows.append(g)
a_=[r for r in rows if len(r)>W]; b_=[r for r in rows if len(r)==W]; b_=[np.vstack(b_[i:i+2]+[np.zeros((W,W,3),np.uint8)]*(2-len(b_[i:i+2]))) for i in range(0,len(b_),2)]; im=np.hstack(a_+b_); cv2.imwrite(out,im,[1,90]); print(im.shape,len(T))
