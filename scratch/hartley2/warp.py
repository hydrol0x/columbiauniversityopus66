# warp.py IN.json OUT.json SEC... : carry poses fitted to the first model over to the new one (window centres old -> new, PnP by least squares)
import os; os.environ["OPENBLAS_NUM_THREADS"]="1"
import json,sys,numpy as np,math
from scipy.optimize import least_squares
def basis(y,p,r):
    a,b,c=map(math.radians,(y,p,r)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(c)+np.array([math.sin(a),-math.cos(a),0])*math.sin(c); R=np.cross(f,u0); R/=np.linalg.norm(R); return np.stack([R,-np.cross(R,f),f]) if False else np.stack([R,np.cross(f,R),f])
zo=[41.47+.73,44.46+.73,47.42+.86,50.29+.98,53.29+.98,56.31+.98,59.56+.96,62.66+.91,68.0]; zn=[41.56,44.56,47.69,50.73,53.74,56.72,59.78,62.90,67.2]
P=[]
for d in (0,-50.42):
    for a,b in zip(zo,zn):
        for co,cn in ((-150.97,-150.82),(-180.55,-181.01)):
            for oo,on in ((-4.03,-3.9),(-1.05,-.97),(1.05,.97),(4.03,3.9)): P.append(((98.5,co+d+oo,a),(98.5,cn+d+on,b),0))
        if a>47:
            for oo,on in ((0,0),(2.6,2.95),(4.64,5.13),(7.25,8.02),(-2.6,-2.95),(-4.64,-5.13),(-7.25,-8.02)): P.append(((104.2,-165.07+d+oo,a),(105.22,-165.9+d+on,b),0))
    for oo,on in ((-3.75,-3.95),(0,0),(3.75,3.95)):
        for a,b in ((41.6,40.8),(45.5,44.85),(46.9,46.2)): P.append(((98.5,-165.4+d+oo,a),(98.4,-166+d+on,b),0))
O=np.array([p[0] for p in P]); N=np.array([p[1] for p in P]); src=json.load(open(sys.argv[1])); out=json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else {}
F=180/math.tan(math.radians(55.5)/2)
def pj(c,X): q=(X-np.array(c[:3]))@basis(c[3],c[4],c[5]).T; return q
for s in sys.argv[3:]:
    c=(list(src[s])+[0])[:7]; c=np.array(c[:5]+[c[6]]); q=pj(c,O); px=q[:,:2]/np.maximum(q[:,2:],.1)*F; v=(q[:,2]>1)&(abs(px[:,0])<330)&(abs(px[:,1])<190); 
    def f(t): q=pj(t,N[v]); return np.concatenate([(q[:,:2]/np.maximum(q[:,2:],.1)*F-px[v]).ravel()*.3,(t-c)*np.array([.5,.5,.5,.05,.05,.2])])
    r=least_squares(f,c,loss='soft_l1'); print(s,v.sum(),np.round(r.x,2),'rms',round(float(np.sqrt((r.fun[:2*v.sum()]**2).mean())/.3),2)); out[s]=[*map(float,r.x[:5]),55.5,float(r.x[5])]
json.dump(out,open(sys.argv[2],'w'))
