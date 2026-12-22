import sys;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/riverside/scripts')
from ov import *
from scipy.ndimage import gaussian_filter,maximum_filter,uniform_filter,binary_dilation
from scipy.spatial import cKDTree
A=np.load('riverside/raw/pts.npy',mmap_mode='r');H=np.load('riverside/raw/hag.npy');X=np.array(A[:,0]);Y=np.array(A[:,1]);C=np.array(A[:,3])
x0,y0,res=-600,-705,.25;w,hh=int(300/res),int(1410/res)
ok=(X>x0)&(X<x0+299.9)&(Y>y0)&(Y<y0+1409.9)&(C!=7)
occ=np.zeros((hh,w),np.float32);tot=np.zeros((hh,w),np.float32)
for a in np.arange(1.2,6.2,.5):
    m=ok&(H>=a)&(H<a+.5);R=np.zeros((hh,w),bool);i,j=((Y[m]-y0)/res).astype(int),((X[m]-x0)/res).astype(int);R[i,j]=1;np.add.at(tot,(i,j),1)
    occ+=binary_dilation(R,np.ones((3,3)))
ring=uniform_filter((tot>0).astype(np.float32),9)     # local clutter 2.25 m
S=occ-6*ring*1.0+gaussian_filter(tot,1)*.15
pk=(S==maximum_filter(S,int(2.0/res)))&(occ>=6)
i,j=np.nonzero(pk);tx,ty=x0+(j+.5)*res,y0+(i+.5)*res;print('trunk cands',len(tx))
T=json.load(open('riverside/raw/trees.geojson'))['features'];K=[]
for f in T:
    p=f['properties'];g=f.get('geometry') or p['location'];x,y=ll2loc(*g['coordinates'][:2])
    if -600<x<-300 and -700<y<700 and p.get('tpstructure')=='Full' and p.get('tpcondition')!='Dead': K.append((x,y,float(p.get('dbh') or 0)))
K=np.array(K);t=cKDTree(np.c_[tx,ty])
for lo,hi in((3,8),(8,14),(14,22),(22,60)):
    k=K[(K[:,2]>=lo)&(K[:,2]<hi)];d,_=t.query(k[:,:2]);print(lo,hi,len(k),'within 1m',(d<1).mean().round(2),'2m',(d<2).mean().round(2),'3m',(d<3).mean().round(2),'median',np.median(d).round(2))
r=np.random.RandomState(0).uniform((-460,-300),(-400,100),(2000,2));d,_=t.query(r);print('random within 1,2',(d<1).mean(),(d<2).mean())
np.save('riverside/raw/trunk.npy',np.c_[tx,ty,S[i,j],occ[i,j]])
