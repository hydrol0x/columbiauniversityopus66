# joint fit of the Broadway gate and of the cameras that see it. pixels are in UNDISTORTED 640x360 coordinates; raw ones are converted with und()
import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
from scipy.optimize import least_squares
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json')); F=v.focal(55.5); XM=-86.35; YD=-88.9; BAY=[-27.35,-23.05,-18.75,-14.45,-9.45,-4.72,0,4.72,9.45]
def und(u,w):
    d=np.array([(u-320)/F,(w-180)/F]); q=d.copy()
    for _ in range(20): r2=(q**2).sum(); q=d/(1+v.K1*r2+v.K2*r2*r2)
    return q*F+[320,180]
def zw(x): return float(np.interp(x,[-127,-95,-47],[40.05,40.55,41.7]))
def pj(c,X):
    uv,z=v.project(np.array([X],float),np.array([*c[:5],55.5,c[5]],float)); return uv[0] if z[0]>.1 else np.array([9e3,9e3])
def door(dx,z,o=0): return (XM+BAY[2]+dx+o,YD,z)
# --- surveyed points: (second, point, u, v) in undistorted pixels
KN={'2176':[(door(0,44.75),113.5,141),(door(0,43.16),111,164),(door(0,42.33,-2.25),69,185),(door(0,42.33,2.05),149.5,186.5),((XM+BAY[3],YD,44.26),185,157.5),((XM+BAY[4],YD,44.26),286,167),((-55.49,-89.5,67.56),426,49),((XM+BAY[3]+1.85,YD,42.33),210,187.5),((XM+BAY[3]+3.42,YD,42.33),227,188)]}
KN['2172']=[(door(0,44.75),549,131),(door(0,43.16),547,151),(door(0,42.33,-2.25),515,170),(door(0,42.33,2.05),592,170),((XM+BAY[1],YD,44.26),472.5,139),((XM+BAY[0],YD,44.26),411,143),((XM+BAY[3],YD,44.26),624,137.5)]
def pnp(s,free_dx=True,ks=None):
    k=KN[s]; c0=np.array([*P[s][:5],P[s][6]])
    def f(q):
        r=[]
        for X,u,w in k:
            X=np.array(X); 
            if free_dx and abs(X[0]-(XM+BAY[2]))<3 : X[0]+=q[6]
            a=pj(q[:6],X); r+= [a[0]-u,a[1]-w]
        r+=[(q[2]-zw(q[0])-1.6)*10,q[5]*.7]+([q[6]*2] if free_dx else []); return np.array(r)
    a=least_squares(f,np.r_[c0,0] if free_dx else c0,loss='soft_l1',f_scale=2,x_scale=[1,1,1,5,5,5]+([1] if free_dx else [])); return a.x,f(a.x)
if __name__=='__main__':
    for s in KN:
        for fd in (False,True):
            x,r=pnp(s,fd); print(s,'free door' if fd else 'fixed',np.round(x,2)); print('   ',np.round(r[:2*len(KN[s])].reshape(-1,2),1).tolist())
