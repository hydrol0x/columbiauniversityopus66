import sys;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/riverside/scripts')
from ov import *
from scipy.ndimage import gaussian_filter,maximum_filter,grey_closing,median_filter
from scipy.spatial import cKDTree
D=np.load('riverside/raw/dsm05.npy');Z=np.load('riverside/raw/dem05.npy')
H=np.where(D>-50,D-np.nan_to_num(Z,nan=0.),0);H=np.clip(np.nan_to_num(H),0,45)
H=median_filter(np.maximum(H,grey_closing(H,3)),3);np.save('riverside/raw/chm05.npy',H.astype(np.float32))
G=gaussian_filter(H,1.6)
out=[]
for r in range(4,13):  # window radius cells => 2..6 m
    lo,hi=(r-4)*3.2+4,(r-3)*3.2+4
    yy,xx=np.mgrid[-r:r+1,-r:r+1];fp=xx*xx+yy*yy<=r*r
    m=(G==maximum_filter(G,footprint=fp))&(G>=lo)&((G<hi)|(r==12));i,j=np.nonzero(m);out+=[(j_*.5-660,i_*.5-720,float(H[i_,j_])) for i_,j_ in zip(i,j)]
P=np.array(out);print(len(P));np.save('riverside/raw/crowns.npy',P)
T=json.load(open('riverside/raw/trees.geojson'))['features'];K=[]
for f in T:
    p=f['properties'];g=f.get('geometry') or p['location'];x,y=ll2loc(*g['coordinates'][:2])
    if -600<x<-300 and -700<y<700 and p.get('tpstructure')=='Full' and p.get('tpcondition')!='Dead': K.append((x,y,float(p.get('dbh') or 0)))
K=np.array(K);t=cKDTree(P[:,:2]);
for lo,hi in((3,8),(8,14),(14,22),(22,60)):
    k=K[(K[:,2]>=lo)&(K[:,2]<hi)];d,i=t.query(k[:,:2]);print(lo,hi,len(k),'2m',(d<2).mean().round(2),'4m',(d<4).mean().round(2),'med',np.median(d).round(2),'height med',np.median(P[i[d<4],2]).round(1))
v=V(-520,0,-360,200,6,20)
for p in P: v.pt(p[0],p[1],(255,255,0),max(2,int(p[2]/4)),1)
for k in K: v.pt(k[0],k[1],(0,255,255),4,-1)
v.save('riverside/tmp/a.jpg')
