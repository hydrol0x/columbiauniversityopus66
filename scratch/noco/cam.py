import sys,json; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/pupin')
from pose import *
E={}
def run(n,C,g):
    P=np.array([a for a,b in C],float); uv=np.array([(b[0]/4,b[1]/4) for a,b in C]); c,r=solve2(P,uv,g); print(n,c.round(2),np.abs(r).mean().round(2),r.round(1).tolist()); return list(map(float,c))
def proj(c,p): q,_=v.project(np.array(p,float).reshape(-1,3),c,v.K1); return (q*4).round(0)
# rolling shutter: the camera turns while the rows are read; two extra unknowns (pixels of drift across the frame height)
def pj(P,c,rs): p,z=v.project(P,c,v.K1); t=(p[:,1:2]-180)/360; return p+t*np.array(rs)[None,:],z
def runrs(n,C,g,lim=.02,fz=None):
    P=np.array([a for a,b in C],float); uv=np.array([(b[0]/4,b[1]/4) for a,b in C]); g=list(g); ix=[0,1,2,3,4,6]
    def cam(q): c=np.array(g,float); c[ix]=q[:6]; return c
    def f(q): p,_=pj(P,cam(q),q[6:8]); return np.concatenate([(p-uv).ravel(),q[6:8]*lim,[] if fz is None else [(q[2]-fz)*3]])
    s=least_squares(f,[g[i] for i in ix]+[0,0],loss='soft_l1',f_scale=1.); c=cam(s.x); p,_=pj(P,c,s.x[6:8]); r=p-uv
    print(n,c.round(2),'rs',s.x[6:8].round(1),np.abs(r).mean().round(2),r.round(1).tolist()); return list(map(float,c)),list(map(float,s.x[6:8]))
def orthors(img,c,rs,P,k=4):
    sh=P.shape[:2]; uv,z=pj(P.reshape(-1,3),c,rs); uv=uv.reshape(*sh,2); m=cv2.remap(img,(uv[...,0]*k-.5).astype(np.float32),(uv[...,1]*k-.5).astype(np.float32),cv2.INTER_CUBIC); m[z.reshape(sh)<.5]=0; return m
def planeX(x,Y0,Y1,Z0,Z1,ppm,flip=False):   # points of a wall x = const; columns run south to north (seen from the east)
    return np.stack(np.broadcast_arrays(np.float64(x),Y0+(np.arange(int((Y1-Y0)*ppm))+.5)[None,:]/ppm,Z1-(np.arange(int((Z1-Z0)*ppm))+.5)[:,None]/ppm),-1)
