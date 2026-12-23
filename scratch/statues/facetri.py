from solve_fr import *
import os,glob
import toloc as T
f=min(glob.glob('fr/n*.png'),key=lambda p:abs(int(os.path.basename(p)[1:-4])-12960)); n0=int(os.path.basename(f)[1:-4]); print(n0, n0 in C, 13336 in C)
def loc(X): # sfm->world->local
    W=T.s*np.atleast_2d(X)@T.R.T+T.tt; return T.w2l(W)[0]
a,b=13036,13096
ob={'nose tip':[(a,247.5,133.7),(b,321.2,151.2),(n0,251,67.5)],'eyeL':[(a,296,121),(b,361.2,137.5),(n0,278.7,63.7)],'lipU':[(a,250,152.5),(b,325,167.5),(n0,251,80)],'cornerL':[(a,287.5,162.5),(b,357.5,177.5),(n0,275,105)],
'lipLow':[(a,252.5,171),(b,330,186),(n0,247.5,115)],'chin':[(a,262.5,191),(b,331,197.5),(n0,249,132)],'earL':[(a,362.5,117.5),(b,431,123.7)]}
for k,o in ob.items(): x,e=tri(o); print(k,loc(x).round(3),e)
# cloud near rays for each view
from scipy.spatial import cKDTree
Q=np.load('lion_q.npz')['Q']
for k,o in ob.items():
    for q in o:
        c,r=ray(*q); c1,c2=loc(c),loc(c+r); d=(c2-c1)/np.linalg.norm(c2-c1); t=(Q-c1)@d; e=np.linalg.norm(Q-c1-t[:,None]*d,axis=1); g=(e<.012)&(t>0); 
        if g.any(): i=np.nonzero(g)[0][np.argsort(t[g])[:max(1,g.sum()//3)]]; print('  ',k,q[0],Q[i].mean(0).round(3),'n',g.sum())
