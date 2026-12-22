"""fits every zebra crossing of the city map to the aerial: band along the traffic, bars across. Writes cross.json and overlays"""
import sys,os,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; os.chdir(S); sys.path[:0]=[S,S+'markings']
import crop as C, osmx
M=C.mosaic(); PPM=12
def samp(X,Y):
    a,b=C.loc2sp(X,Y); u=(a-C.X0)*2-.5; w=(8*C.T-(b-C.Y0))*2-.5; x0,y0=int(u.min())-2,int(w.min())-2; I=np.ascontiguousarray(M[max(0,y0):int(w.max())+3,max(0,x0):int(u.max())+3]); return cv2.remap(I,(u-max(0,x0)).astype(np.float32),(w-max(0,y0)).astype(np.float32),cv2.INTER_CUBIC) if I.size else None
from scipy.ndimage import gaussian_filter1d as g1, uniform_filter1d as u1
R=[]; n=0
W=[(e,L) for e,L in osmx.ways() if e.get('tags',{}).get('footway')=='crossing' and -480<L[:,0].min() and L[:,0].max()<440 and -760<L[:,1].min() and L[:,1].max()<640]
for e,L in W:
    a,b=L[0],L[-1]
    if np.hypot(*(b-a))<4: continue
    ax=abs(b[0]-a[0])>abs(b[1]-a[1]); 
    if abs(a[0])<460 and a[0]>-330: d=np.array([1.,0]) if ax else np.array([0,1.])       # the grid stands square
    else: d=(b-a)/np.hypot(*(b-a))
    if d@(b-a)<0: a,b=b,a
    m=(a+b)/2; ln=abs(d@(b-a))/2+1.5; nn=np.array([-d[1],d[0]]) if ax else np.array([1.,0]); s=np.arange(-ln,ln,1/PPM); t=np.arange(-7,7,1/PPM); X=m[0]+np.outer(np.ones(len(t)),s)*d[0]+np.outer(t,np.ones(len(s)))*nn[0]; Y=m[1]+np.outer(np.ones(len(t)),s)*d[1]+np.outer(t,np.ones(len(s)))*nn[1]
    I=samp(X,Y)
    if I is None: continue
    g=I.astype(float).mean(2); loc=g1(g,PPM*.8,1)+8; h=(g-loc)/loc; best=None
    for p in np.arange(.75,1.5,.01):
        w=np.exp(-2j*np.pi*s/p); c=np.abs(u1((h*w).real,1,axis=1).mean(1)+1j*(h*w).imag.mean(1)); c=g1(c,3); k=c.max()
        if best is None or k>best[0]: best=(k,p,c)
    k,p,c=best; th=c>k*.5; i=int(c.argmax()); lo=hi=i
    while lo>0 and th[lo-1]: lo-=1
    while hi<len(t)-1 and th[hi+1]: hi+=1
    pr=h[lo:hi+1].mean(0); ph=np.angle((pr*np.exp(-2j*np.pi*s/p)).sum()); 
    R.append(dict(id=e['id'],ax=int(ax),x=float(m[0]),y=float(m[1]),lo=float(t[lo]),hi=float(t[hi]),p=float(p),k=float(k),ph=float((-ph/(2*np.pi)*p)%p*-1 if 0 else (ph/(2*np.pi)*-p)),s0=float(-ln),s1=float(ln),d=d.tolist(),mk=e['tags'].get('crossing:markings')))
json.dump(R,open('markings/cross.json','w'))
for r in sorted(R,key=lambda r:(round(r['x']/60),r['y'])): print(r['id'],'EW' if r['ax'] else 'NS',f"m {r['x']:.1f} {r['y']:.1f} band {r['lo']:.2f}..{r['hi']:.2f} = {(r['y'] if r['ax'] else r['x'])+r['lo']:.2f}..{(r['y'] if r['ax'] else r['x'])+r['hi']:.2f} pitch {r['p']:.2f} strength {r['k']:.3f}",r['mk'])
