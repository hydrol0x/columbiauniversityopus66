"""pnp(sec, base image name, [(film u,v undistorted, render u,v)...]) -> pose from pixels of our own render whose depth is known"""
from geo import *
from scipy.optimize import least_squares
K=json.load(open(W+'/poses_mine.json'))
def pnp(s,ref,L,sp=6.,d='base',known=[]):
    cam=K[str(ref)]; z=np.load(f'{B}/{d}/{ref}_z.npy').astype(float); f=[];P=[]
    for a,b,c,e in L:
        y0,x0=int(round(e)),int(round(c)); w=z[max(0,y0-1):y0+2,max(0,x0-1):x0+2]; w=w[w>0]; q=np.median(w) if len(w) else 0; P.append(v.unproject(np.array([[c,e]],float),np.array([q]),cam)[0]); f.append((a,b)); 
    for a,b,p in known: f.append((a,b)); P.append(np.array(p,float))
    f=np.array(f,float); P=np.array(P); c0=np.array(K[str(s)] if str(s) in K else cam,float); 
    def res(q,full=False):
        cc=np.array([*q[:5],v.FOV,q[5]]); p,zz=v.project(P,cc); r=(p-f); 
        return r if full else np.r_[r.ravel(),(q[2]-c0[2])/ .3,(q[:2]-c0[:2])/sp]
    o=least_squares(res,[*c0[:5],c0[6]],loss='soft_l1',f_scale=2); q=o.x; print(s,'pose',np.round(q,2),'was',np.round(c0,1)); print(np.c_[f,np.round(res(q,True),1),np.round(P,1)]); PS[float(s)]=(np.array(q[:3]),v.basis(q[3],q[4],q[5]),'pnp'); return q
