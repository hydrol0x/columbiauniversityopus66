# pnp.py SEC "x y z yaw pitch" "u v X Y Z; u v X1 Y1 Z1 X2 Y2 Z2; ..."   pixels in the lens-corrected 640x360 picture; 5 numbers = point, 8 = point on a line, 4 = point on the vertical through X Y
# pnp.py q SEC "X Y Z; ..."  project ; pnp.py r SEC "u v Z; ..." where the ray meets height Z ; pnp.py w SEC "u v x=XX | y=YY" ray meets a wall plane
import sys,os,json,numpy as np; sys.path.insert(0,'tools'); import video_match as V
from scipy.optimize import least_squares
PF=os.environ['POSES']; load=lambda: json.load(open(PF))
def keep(s,cam): K=load(); K[str(s)]=[round(float(v),3) for v in cam]; json.dump(dict(sorted(K.items(),key=lambda q:int(q[0]))),open(PF,'w'),indent=0)
a=sys.argv[1:]
nums=lambda q: [float(v) for v in q.replace(',',' ').split()]
if a[0]=='q':
    c=np.array(load()[a[1]]); 
    for q in a[2].split(';'):
        P=np.array([nums(q)]); uv,z=V.project(P,c); print(q.strip(),'->',np.round(uv[0],1),'depth',round(z[0],1))
elif a[0] in 'rw' and len(a[0])==1:
    c=np.array(load()[a[1]]); B=V.basis(c[3],c[4],c[6]); f=V.focal(c[5])
    for q in a[2].split(';'):
        t=q.split(); u,v=float(t[0]),float(t[1]); r=np.array([(u-320)/f,(v-180)/f,1])@B
        ax,val=(2,float(t[2])) if a[0]=='r' else ({'x':0,'y':1}[t[2][0]],float(t[2][2:])); k=(val-c[ax])/r[ax]; p=c[:3]+r*k; print(q.strip(),'->',np.round(p,2),'dist',round(float(k*np.linalg.norm(r)),1))
else:
    s=a[0]; g=nums(a[1]); C=[nums(q) for q in a[2].split(';') if q.strip()]
    if len(g)==1: g=list(np.array(load()[str(int(g[0]))])[:5])
    zfix=float(a[3]) if len(a)>3 else None     # optional fixed eye height (absolute)
    def cam(p): return np.array([p[0],p[1],p[2],p[3],p[4],V.FOV,p[5]])
    def res(p):
        c=cam(p); R=[]
        for q in C:
            uv=np.array(q[:2])
            if len(q)==5: m,z=V.project(np.array([q[2:5]]),c); R+= list(m[0]-uv) if z[0]>.2 else [300,300]
            else:
                A=np.array([q[2:5],q[5:8]]) if len(q)==8 else np.array([[q[2],q[3],44],[q[2],q[3],64]]); 
                D=(A-c[:3])@V.basis(c[3],c[4],c[6]).T; n=np.cross(D[0],D[1]); f=V.focal(c[5]); d=np.array([(uv[0]-320)/f,(uv[1]-180)/f,1]); l=n[0]*d[0]+n[1]*d[1]+n[2]; R.append(l/np.hypot(n[0],n[1])*f)
        return np.array(R+[p[5]*2., 0 if zfix is None else (p[2]-zfix)*60])
    best=None
    for dy in (0,-8,8,-16,16):
        r=least_squares(res,[g[0],g[1],g[2],g[3]+dy,g[4],0],loss='soft_l1',f_scale=3,x_scale=[1,1,1,2,2,1])
        if best is None or r.cost<best.cost: best=r
    c=cam(best.x); e=res(best.x)[:-2]; print(f"{s}: x {c[0]:.2f} y {c[1]:.2f} z {c[2]:.2f} yaw {c[3]:.2f} pitch {c[4]:.2f} roll {c[6]:.2f} floor~{c[2]-1.6:.2f}  rms {np.sqrt((e**2).mean()):.2f}px  residuals",np.round(e,1)); keep(s,c)
