# GNM places -> a head in side A's format, quickly: what their build() does, with light and thickness of the corners taken over from the neutral head
from model import *
import pickle
_R=None; _B=None; _N=None
def setup():
    global _R,_B,_N
    if _R is None:
        import os; cwd=os.getcwd(); g=G(); _R=pickle.load(open(L+'gnm/gnm_head_v3.npz.ranges','rb')); p=L+'w/body.pkl'
        if os.path.exists(p): _B=pickle.load(open(p,'rb'))
        else: _B=A.Body(L+'mh/body.npz'); pickle.dump(_B,open(p,'wb'))
        g.body=_B; _N=Bin(L+'gen/face.bin')
    return _R,_B,_N
def eyes_apart(g,V): return [A.ball(g,s)[0] for s in (1,-1)]
def quick(V,look=None,lash=1.,lod=0,want_eng=False):
    """V: places of the model (finer ears included) as they are to be seen; -> Bin like object with one range"""
    g=G(); R,B,N=setup(); old=g.V; g.V=V; g.look=dict(lashes=lash); g.__dict__.pop('rim',None); eng,W,k,wh=A.join(g,V,B); eng[(g.G['teeth']>.5)|(g.G['gums']>.5)|(g.G['tongue']>.5),0]-=.0018; Nn=A.vnormals(eng,g.T); uvs,ui=R['uvs'],R['ui']; v0,t0,solid,_=N.r[lod]; VS=[]; I=[]; cnt=0
    for name,t,u in R['lods'][lod]:
        key,inv=np.unique(np.stack([t.ravel(),u.ravel()],1),axis=0,return_inverse=True); inv=inv.ravel(); v,uu=key[:,0],key[:,1]; d=v0[cnt:cnt+len(key)].copy(); d['p']=eng[v]; m={'skin':R['skinT'],'eye':R['front'],'mouth':R['mouthT'],'teeth':R['teethT']}[name]; T=A.tangents(eng,Nn,g.T[m],ui[m],uvs)[uu]; T-=(T*Nn[v]).sum(1,keepdims=True)*Nn[v]; T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-12); d['n']=A.packn(Nn[v]); d['t']=A.packn(T); VS.append(d); I.append(inv.reshape(-1,3)+cnt); cnt+=len(key)
    if lash>0 and lod<2:
        P,uv,t=A.lashes(g,[V],np.random.default_rng(5)); p=A.to_engine(P[0]); d=np.zeros(len(p),VT); d['p']=p; c0=A.to_engine(np.array([0,.30,.02])); o=p-c0; o/=np.linalg.norm(o,axis=1,keepdims=True); d['n']=A.packn(o); d['t']=A.packn(np.tile([0,1.,0],(len(o),1))); d['uv']=np.round(np.clip(uv,0,1)*65535); d['x'][:,0]=2; d['x'][:,1]=235; d['x'][:,2]=255; VS.append(d); I.append(t+cnt); cnt+=len(d)
    b=Bin.__new__(Bin); b.names=[]; b.look=N.look.copy() if look is None else np.array(look,'f4'); now=[A.ball(g,q)[0] for q in (1,-1)]; b.pivot=np.array([A.to_engine(c) for c in now],'f4'); b.r=[(np.concatenate(VS),np.concatenate(I).astype('u4'),0,None)]*3; b.eng=eng; b.wh=wh; b.k=k; g.V=old; return b
def ids(): g=G(); return np.array([s.startswith('head') for s in g.bn])
E_=None
def cam_engine(g2c):
    """4x4 from the engine's space (skull) to that of the model"""
    p=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1.]]); q=A.to_engine(p); M=np.eye(4); M[:3,3]=q[0]; M[:3,0]=q[1]-q[0]; M[:3,1]=q[2]-q[0]; M[:3,2]=q[3]-q[0]; return np.linalg.inv(M)
if __name__=='__main__':
    import time; g=G(); r=np.random.default_rng(1); m=ids(); R_=[]
    for k in range(6):
        c=r.normal(size=m.sum())*.9; V=g.settle(g.V0+np.tensordot(c,g.B[m],1)); t=time.time(); b=quick(V); print('build',time.time()-t); n=('arjun','jiwon','kwame','rosa','samira','tobin')[k]; h=Head(b,FA+n+'_c.jpg',FA+n+'_n.jpg'); b.look[1:3]*=.7; R_.append(np.vstack([b8(srgb(draw(h,*view(y,0),(420,420))[...,:3])) for y in (0,40)]))
    cv2.imwrite(L+'v.jpg',np.hstack(R_)[...,::-1])
