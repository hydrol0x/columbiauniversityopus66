"""joint solve of cameras + shared levels from hand picks"""
import math, json, sys, numpy as np
from scipy.optimize import least_squares
W,H=640,360; K1,K2=-.08,.01; FOV=55.5; f=H/2/math.tan(math.radians(FOV)/2)
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); fw=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(fw,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,fw),fw])
def project(P,cam):
    q=(np.asarray(P,float)-np.array(cam[:3]))@basis(cam[3],cam[4],cam[5]).T; z=q[:,2]; xy=q[:,:2]/np.maximum(z,1e-2)[:,None]; r2=(xy**2).sum(-1,keepdims=True); return xy*(1+K1*r2+K2*r2*r2)*f+[W/2,H/2],z
def solve(picks,init,levels,ground,verbose=True,fixedz=None):
    """picks: {sec:[(u,v,X,Y,level|float,w)]}; init {sec:(x,y,yaw,pitch)}; levels {name:guess}; ground(x,y)->z"""
    secs=sorted(picks); names=sorted(levels)
    x0=[]
    for s in secs: x,y,yw,p=init[s]; x0+= [x,y,1.65,yw,p,0]
    x0+= [levels[n] for n in names]
    n0=6*len(secs)
    def cams(v): return {s:[v[6*i],v[6*i+1],ground(v[6*i],v[6*i+1])+v[6*i+2],*v[6*i+3:6*i+6]] for i,s in enumerate(secs)}
    def res(v):
        C=cams(v); L=dict(zip(names,v[n0:])); r=[]
        for i,s in enumerate(secs):
            P=[[a[2],a[3],L[a[4]] if isinstance(a[4],str) else a[4]] for a in picks[s]]; uv,z=project(P,C[s]); d=uv-np.array([[a[0] if a[0] is not None else 0,a[1] if a[1] is not None else 0] for a in picks[s]]); w=np.array([a[5] if len(a)>5 else 1 for a in picks[s]])[:,None]; d=d*w
            for j,a in enumerate(picks[s]):
                if a[0] is None: d[j,0]=0
                if a[1] is None: d[j,1]=0
                if z[j]<.3: d[j]=100
            r+=list(d.ravel()); r+= [(v[6*i+2]-1.65)*15, v[6*i+5]*.5]
        return np.array(r)
    o=least_squares(res,x0,loss='soft_l1',f_scale=1.5,x_scale=np.array(([1,1,.05,1,1,1]*len(secs))+[1]*len(names)),max_nfev=4000); C=cams(o.x); L=dict(zip(names,o.x[n0:]))
    if verbose:
        print('cost',round(o.cost,2)); 
        for s in secs:
            P=[[a[2],a[3],L[a[4]] if isinstance(a[4],str) else a[4]] for a in picks[s]]; uv,_=project(P,C[s]); print(s,[round(q,2) for q in C[s]]); print('   ',' '.join(f"({uv[j][0]-(a[0] if a[0] is not None else uv[j][0]):.1f},{uv[j][1]-(a[1] if a[1] is not None else uv[j][1]):.1f})" for j,a in enumerate(picks[s])))
        print({k:round(v,2) for k,v in L.items()})
    return C,L
def lerp(x,xs,ys): return float(np.interp(x,xs,ys))
def gwalk(x,y): return lerp(x,[-127,-95,-47,-21,0,45,122],[40.05,40.55,41.7,41.97,42.1,42.38,42.5])
def save(C,path='poses_dodge.json'):
    import os; d=json.load(open(path)) if os.path.exists(path) else {}
    for s,c in C.items(): d[str(s)]=[*c[:5],FOV,c[5]]
    json.dump(d,open(path,'w'),indent=0)
