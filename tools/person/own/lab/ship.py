# the corners of side A's shipped files (assets/person/face/*.bin) as corners of the model, so that any shape can be written with exactly their corners
from make import *
from scipy.spatial import cKDTree
def corners():
    f=L+'w/ship.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    g=G(); setup(); g.become(g.V0); g.look={}; A.wake(g); A.bite(g); eng,W,k,wh=A.join(g,g.V,_body()); eng=eng.copy(); g.become(g.V0); eng[(g.G['teeth']>.5)|(g.G['gums']>.5)|(g.G['tongue']>.5),0]-=.0018
    U=A.warp(g.U); skin=g.on('skin'); uvc={}      # corner -> its places in the picture
    N=Bin(FA+'face.bin'); out=[]
    for l in range(3):
        v,t,solid,e=N.r[l]; kind=v['x'][:,0]; idx=np.full(len(v),-1); d=np.full(len(v),9.)
        for name,sel in dict(skin=kind==0,mouth=kind==5,eye=kind==1,teeth=kind==4).items():
            ks=np.nonzero(sel)[0]
            if not len(ks): continue
            tm=skin if name=='skin' else np.ones(len(skin),bool) if name=='mouth' else ~skin; w=1000 if name!='skin' else 1; vv=g.T[tm].ravel(); uu=U[tm].reshape(-1,2); P=np.concatenate([eng[vv]*w,uu*30],1); q=np.concatenate([v['p'][ks]*w,v['uv'][ks]/65535.*30],1); dd,j=cKDTree(P).query(q); idx[ks]=vv[j]; d[ks]=np.linalg.norm(v['p'][ks]-eng[vv[j]],axis=1)*1000
        print(l,'lashes',(kind==2).sum(),'others',(kind==3).sum(),'off mm',np.percentile(d[idx>=0],[50,90,99,100]).round(4)); out.append(idx)
    pickle.dump(out,open(f,'wb')); return out
def _body():
    import make; make.setup(); return make._B
if __name__=='__main__':
    c=corners(); N=Bin(FA+'face.bin'); print([ (l,(c[l]>=0).sum()) for l in range(3)]); g=G()
    for l in range(3):
        k=N.r[l][0]['x'][:,0]; print({int(a):((k==a)&(c[l]>=0)).sum() for a in np.unique(k)})
