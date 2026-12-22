import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lewisohn')
import numpy as np, math
from scipy.optimize import least_squares
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll));f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]);u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r);s=np.cross(f,u0);s/=np.linalg.norm(s);return np.stack([s,-np.cross(s,f),f])
U0=2583.; n=float('nan')
class Cam:
    def __init__(s,p,u0=U0): s.p=np.array(p,float); s.u0=u0; s.B=basis(*s.p[3:6])
    def proj(s,P): q=(np.atleast_2d(np.array(P,float))-s.p[:3])@s.B.T; return np.stack([q[:,0]/q[:,2]*s.p[6]+s.u0,q[:,1]/q[:,2]*s.p[6]+s.p[7]],1)
    def ray(s,u,v): return np.array([(u-s.u0)/s.p[6],(v-s.p[7])/s.p[6],1.])@s.B
    def on(s,ax,val,u,v): r=s.ray(u,v); t=(val-s.p[ax])/r[ax]; return s.p[:3]+r*t
C=(-86.53,.47); R=8.39
def tang(c,p,side,r,cx=C):       # u of the silhouette of a vertical cylinder
    d=np.array(cx)-p[:2]; D=np.hypot(*d); a=math.atan2(d[1],d[0])+side*math.asin(r/D); L=math.sqrt(D*D-r*r); return c.proj([(p[0]+L*math.cos(a),p[1]+L*math.sin(a),68.7)])[0,0]
if __name__=='__main__':
    PT=[(*C,79.5,2745,746,1),(-66.18,.36,63.04,3445,1407,1),(-66.18,-5.55,60.87,2970,1600,1),(-66.18,6.08,60.87,3885,1674,1),(-68.1,-6.54,60.5,2803,1633,1)]
    def res(p,full=False):
        c=Cam(p); r=[]
        for x,y,z,u,v,w in PT:
            q=c.proj([(x,y,z)])[0]; r+=[(q[0]-u)*w,(q[1]-v)*w*.6]
        r+=[tang(c,p,1,R)-3297 if 0 else tang(c,p,-1,R)-3297]
        if not full: r+=[p[5]*20,p[4]*8,(p[7]-2022)*.005]
        return np.array(r)
    best=None
    for x0,y0,yaw in ((-30,-35,140),(-40,-25,140),(-25,-20,155),(-35,-45,125)):
        for f in (5000,8000):
            s=least_squares(res,[x0,y0,48,yaw,0,0,f,2300],loss='soft_l1',f_scale=4,x_scale=[10,10,5,5,1,1,500,100])
            print(np.round(s.x,2),round(s.cost,1))
            if best is None or s.cost<best.cost: best=s
    np.save('ph3.npy',best.x); print(np.round(res(best.x,True),1))
