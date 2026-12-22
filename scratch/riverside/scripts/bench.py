import sys;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/riverside/scripts')
from ov import *
from scipy import ndimage as ndi
from shapely.ops import unary_union
import pickle
A=np.load('riverside/raw/pts.npy',mmap_mode='r');H=np.load('riverside/raw/hag.npy')
B=box(-640,-700,-300,700)
park=[g for g,p in layer('sidewalk') if g.intersects(box(-520,-700,-335,700))]
W=unary_union(park).buffer(0);wall=unary_union([g for g,p in layer('retaining') if g.intersects(B)])
road=unary_union([g for g,p in layer('roadbed') if g.intersects(B)]).buffer(0)
edge=W.boundary
X=np.array(A[:,0]);Y=np.array(A[:,1]);C=np.array(A[:,3])
m=(X>-520)&(X<-300)&(Y>-700)&(Y<700)&(H>.28)&(H<2.4)&(C!=7);x,y,h=X[m],Y[m],H[m]
res=.15;w,hh=int(220/res),int(1400/res);j=((x+520)/res).astype(int).clip(0,w-1);i=((y+700)/res).astype(int).clip(0,hh-1)
lo=np.zeros((hh,w),np.int32);hi=np.zeros((hh,w),np.int32);k=h<1.05;np.add.at(lo,(i[k],j[k]),1);k=(h>1.25);np.add.at(hi,(i[k],j[k]),1)
M=ndi.binary_closing(np.pad(lo>0,4),np.ones((3,3)),iterations=2)[4:-4,4:-4];L,n=ndi.label(M,np.ones((3,3)));print(n)
O=[]
for q,s in enumerate(ndi.find_objects(L),1):
    mm=L[s]==q;c=mm.sum()*res*res
    if c<.35 or c>8: continue
    ii,jj=np.nonzero(mm);px=(jj+s[1].start+.5)*res-520;py=(ii+s[0].start+.5)*res-700
    pts=np.stack([px,py],1).astype(np.float32);(cx,cy),(a,b),ang=cv2.minAreaRect(pts)
    if a<b: a,b=b,a;ang+=90
    a+=res;b+=res
    np_=lo[s][mm].sum();nh=hi[s][mm].sum()
    O.append((cx,cy,a,b,ang%180,c,int(np_),int(nh)))
print(len(O))
P=shapely.points([(o[0],o[1]) for o in O]);de=shapely.distance(edge,P);dw=shapely.distance(wall,P);inr=shapely.contains(road,P)
R=[]
for o,d,e,r in zip(O,de,dw,inr):
    if d>2.2 or e<.9 or r: continue
    if not(1.5<o[2]<9 and .3<o[3]<1.15): continue
    if o[7]>.25*o[6] or o[6]<8: continue
    # local edge direction
    p=shapely.Point(o[0],o[1]);best=None
    s=edge.intersection(p.buffer(3.2))
    aa=[]
    for r in rings(s):
        v=np.diff(r,axis=0);aa+=[(np.degrees(np.arctan2(b_,a_))%180,np.hypot(a_,b_)) for a_,b_ in v]
    if not aa: continue
    tot=np.sum([l*np.exp(2j*np.radians(t)) for t,l in aa]);ed=np.degrees(np.angle(tot))/2%180
    df=abs((o[4]-ed+90)%180-90)
    if df>18: continue
    R.append(o+(float(ed),float(d)))
print('cand',len(R));pickle.dump(R,open('riverside/raw/bench.pkl','wb'))
import collections
print(np.histogram([r[2] for r in R],bins=np.arange(1.5,9.5,.5)));print(np.histogram([r[3] for r in R],bins=np.arange(.3,1.2,.1)));print(np.histogram([r[1] for r in R],bins=np.arange(-700,701,50)))
