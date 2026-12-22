# from px import *: ray/ground/plane intersections for solved cameras (raw 4K pixels)
from place import *
def ray(f,s,u,w):
    c,L,_=FR[f,s]; v.FOV,v.K1,v.K2=L; fo=v.focal(c[5]); q=(np.array([u,w],float)-[1920,1080])/fo; p=q.copy()
    for _ in range(15): r2=(p**2).sum(); p=q/(1+v.K1*r2+v.K2*r2*r2)
    b=v.basis(c[3],c[4],c[6]); d=p[0]*b[0]+p[1]*b[1]+b[2]; return np.array(c[:3]),d/np.linalg.norm(d)
def onz(f,s,u,w,z): o,d=ray(f,s,u,w); return o+d*(z-o[2])/d[2]
def onx(f,s,u,w,x): o,d=ray(f,s,u,w); return o+d*(x-o[0])/d[0]
def ony(f,s,u,w,y): o,d=ray(f,s,u,w); return o+d*(y-o[1])/d[1]
def ground(f,s,u,w):
    z=gz(*ray(f,s,u,w)[0][:2])-0
    for _ in range(6): p=onz(f,s,u,w,z); z=gz(p[0],p[1])
    return p
def tri(*obs):
    A=np.zeros((3,3)); b=np.zeros(3); R=[]
    for f,s,u,w in obs: o,d=ray(f,s,u,w); M=np.eye(3)-np.outer(d,d); A+=M; b+=M@o; R.append((o,d))
    p=np.linalg.solve(A,b); return p,[float(np.linalg.norm((np.eye(3)-np.outer(d,d))@(p-o))) for o,d in R]
