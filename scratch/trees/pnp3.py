import sys; sys.path.insert(0,'.')
from pnp import *
np.set_printoptions(suppress=True)
def P3(ref,c,e):
    cam=K[str(ref)]; z=np.load(f'{B}/base/{ref}_z.npy').astype(float); y0,x0=int(e),int(c); w=z[y0-1:y0+2,x0-1:x0+2]; w=w[w>0]; return v.unproject(np.array([[c,e]],float),np.array([np.median(w)]),cam)[0]
def fit(s,L,xy,tag):
    f=np.array([a[:2] for a in L],float); P=np.array([a[2] for a in L]); zf=gz(*xy)
    def res(q,full=False):
        cc=np.array([xy[0],xy[1],zf+q[3],q[0],q[1],v.FOV,q[2]]); p,zz=v.project(P,cc); r=p-f; return r if full else np.r_[r.ravel(),(q[3]-1.6)/.1]
    c0=K[str(s)]; o=least_squares(res,[c0[3],c0[4],c0[6],1.6],loss='soft_l1',f_scale=2); return o.cost,o.x,res(o.x,True)
L434=[(153,132,P3(434,154,133)),(211,228,P3(434,208,228)),(453,205,P3(434,437,209)),(463,281,P3(434,445,277)),(509,182,P3(434,485,190)),(458,241,P3(434,441,242))]
L436=[(301,144,P3(436,299,147)),(57,185,P3(436,71,183)),(567,158,P3(436,562,168)),(566,232,P3(436,551,237)),(570,275,P3(436,557,284)),(589,232,P3(436,574,240)),(592,153,P3(436,584,168))]
if __name__=='__main__':
    for s,L in ((434,L434),(436,L436)):
        print(s); 
        for y in range(54,68,2): print(y,' '.join('%6.1f'%fit(s,L,(x,y),0)[0] for x in range(-52,-37,2)))
