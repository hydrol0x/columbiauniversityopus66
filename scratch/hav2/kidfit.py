import sys; sys.argv=['x']; sys.path.insert(0,'.'); import ort,cv2,numpy as np,json
from scipy.optimize import least_squares
F=ort.F; v=F.v; F.view('kid:744'); F.size(3840,2160)
def fit(name,pts,starts,fov=None):
    P=np.array([p[0] for p in pts],float); U=np.array([p[1] for p in pts],float); best=None
    for s0 in starts:
        def cc(a): return [a[0],a[1],a[2],a[3]*10,a[4]*10,58. if fov is None else a[6]*10,a[5]*10]
        def res(a): uv,d=v.project(P,cc(a)); r=((uv-U)/6).ravel(); return np.where(np.repeat(d,2)<.3,200,r)
        a0=[s0[0],s0[1],s0[2],s0[3]/10,s0[4]/10,s0[5]/10]+([5.8] if fov else [])
        s=least_squares(res,a0,loss='soft_l1')
        if best is None or s.cost<best[0]: best=(s.cost,cc(s.x))
    uv,_=v.project(P,best[1]); print(name,[round(float(x),2) for x in best[1]],'cost',round(best[0],2)); print((uv-U).round(0).tolist()); return [float(x) for x in best[1]]
def fitk(name,pts,s0,fk=None,rob='soft_l1'):
    P=np.array([p[0] for p in pts],float); U=np.array([p[1] for p in pts],float)
    def cc(a): return [a[0],a[1],a[2],a[3]*10,a[4]*10,fk[0] if fk else a[6]*10,a[5]*10]
    def k(a): return fk[1] if fk else a[7]
    def pr(P,c,kk):
        q=(P-np.array(c[:3]))@v.basis(c[3],c[4],c[6]).T; z=q[:,2]; xy=q[:,:2]/np.maximum(z,1e-3)[:,None]; r2=(xy**2).sum(-1,keepdims=True); return xy*(1+kk*r2)*v.focal(c[5])+[1920,1080],z
    def res(a): uv,d=pr(P,cc(a),k(a)); r=((uv-U)/6).ravel(); return np.where(np.repeat(d,2)<.3,200,r)
    a0=[s0[0],s0[1],s0[2],s0[3]/10,s0[4]/10,s0[5]/10]+([] if fk else [5.3,0.])
    s=least_squares(res,a0,loss=rob); uv,_=pr(P,cc(s.x),k(s.x)); print(name,[round(float(x),3) for x in cc(s.x)],'k',round(float(k(s.x)),4),'cost',round(s.cost,2)); print((uv-U).round(0).tolist()); return [float(x) for x in cc(s.x)],float(k(s.x)),pr
p744=[((-100.2,63.35,62.44),(1748,190)),((-100.0,63.55,47.62),(1752,1228)),((-117.36,63.35,62.44),(1826,540)),((-117.36,63.55,47.62),(1830,1226)),
((-100.22,73.95,63.0),(2468,163)),((-100.05,73.78,47.78),(2500,1216)),((-117.77,73.95,63.0),(2322,522)),((-117.77,73.75,47.78),(2296,1218)),((-100.22,76.44,63.0),(2640,163)),((-100.22,76.44,48.13),(2690,1195))]
y=76.14
p748=[((-100.22,73.95,63.0),(1258,850)),((-100.03,73.76,64.2),(1262,803)),((-99.64,73.37,67.48),(1283,612)),((-100.22,76.44,63.),(1427,903)),((-118.36,73.37,67.48),(997,1108)),
((-81.87,y,57.17),(2500,315)),((-80.65,y,57.17),(2692,165)),((-81.87,y,53.8),(2628,752)),((-80.65,y,53.8),(2862,612)),((-81.87,y,51.47),(2735,1212)),((-80.65,y,51.47),(3005,1085))]
