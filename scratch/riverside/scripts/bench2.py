import sys;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/riverside/scripts')
from ov import *
from scipy.signal import fftconvolve
from shapely.ops import unary_union
import pickle
A=np.load('riverside/raw/pts.npy',mmap_mode='r');H=np.load('riverside/raw/hag.npy')
B=box(-640,-700,-300,700)
W=unary_union([g for g,p in layer('sidewalk') if g.intersects(box(-520,-700,-335,700))]).buffer(0)
wall=unary_union([g for g,p in layer('retaining') if g.intersects(B)]);road=unary_union([g for g,p in layer('roadbed') if g.intersects(B)]).buffer(0)
edge=W.boundary;res=.15;x0,y0=-520,-705;w,hh=int(220/res),int(1410/res)
X=np.array(A[:,0]);Y=np.array(A[:,1]);C=np.array(A[:,3])
def ras(lo,hi):
    m=(X>x0)&(X<x0+220-.2)&(Y>y0)&(Y<y0+1410-.2)&(H>lo)&(H<hi)&(C!=7);R=np.zeros((hh,w),np.float32)
    np.add.at(R,(((Y[m]-y0)/res).astype(int),((X[m]-x0)/res).astype(int)),1);return R
lo=np.minimum(ras(.27,.98),3);up=np.minimum(ras(1.15,2.2),3);al=ras(-.5,.2)
def kern(th,L,Wd,ox=0,oy=0,n=33):
    r=np.arange(-n,n+1)*res;gx,gy=np.meshgrid(r,r);c,s=np.cos(th),np.sin(th);u=gx*c+gy*s-ox;v=-gx*s+gy*c-oy
    return ((abs(u)<L/2)&(abs(v)<Wd/2)).astype(np.float32)
best=np.full((hh,w),-9,np.float32);ang=np.zeros((hh,w),np.float32);N=np.zeros((hh,w),np.float32);U=np.zeros((hh,w),np.float32)
for k in range(18):
    th=np.radians(k*10);K=kern(th,2.3,.75);n=fftconvolve(lo,K[::-1,::-1],'same')
    e=[fftconvolve(lo,kern(th,.9,.75,s*1.9,0)[::-1,::-1],'same') for s in(1,-1)];sd=[fftconvolve(lo,kern(th,2.3,.6,0,s*.95)[::-1,::-1],'same') for s in(1,-1)]
    S=n-1.6*(e[0]+e[1])-.9*(sd[0]+sd[1]);u=fftconvolve(up,K[::-1,::-1],'same');S-=1.*u
    m=S>best;best[m]=S[m];ang[m]=k*10;N[m]=n[m];U[m]=u[m]
np.save('riverside/raw/b_best.npy',best)
from scipy.ndimage import maximum_filter
pk=(best==maximum_filter(best,int(1.8/res)))&(best>5)&(N>=7)
i,j=np.nonzero(pk);px=x0+(j+.5)*res;py=y0+(i+.5)*res;P=shapely.points(px,py)
d=shapely.distance(edge,P);dw=shapely.distance(wall,P);ir=shapely.distance(road,P);k=(d<2.6)&(ir>.6);print(pk.sum(),k.sum())
R=[]
for a in np.nonzero(k)[0]:
    q=edge.intersection(P[a].buffer(max(2.6,d[a]+1.5)));aa=[]
    for r in rings(q): v=np.diff(r,axis=0);aa+=[(np.arctan2(b_,a_),np.hypot(a_,b_)) for a_,b_ in v]
    if not aa: continue
    ed=np.degrees(np.angle(np.sum([l*np.exp(2j*t) for t,l in aa])))/2%180;t=ang[i[a],j[a]];df=abs((t-ed+90)%180-90)
    R.append(dict(x=px[a],y=py[a],a=float(t),ed=float(ed),df=float(df),s=float(best[i[a],j[a]]),n=float(N[i[a],j[a]]),u=float(U[i[a],j[a]]),d=float(d[a]),dw=float(dw[a]),inp=bool(W.contains(P[a]))))
pickle.dump(R,open('riverside/raw/bench2.pkl','wb'));print(len(R),sum(r['df']<=15 for r in R),sum(r['df']<=15 and r['dw']>.9 for r in R))
