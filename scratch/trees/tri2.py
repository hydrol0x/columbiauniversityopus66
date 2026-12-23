# solves trunk positions from bearings: fit(name, [(sec,u),...]) with least squares on angles, prints residual in pixels; one observation + foot v also allowed
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/trees'); from tk import *
def fit(name,obs,feet=None):
    A=[];b=[]
    for s,u in obs: c,d=ray(s,u,200); d=d[:2]/np.linalg.norm(d[:2]); n=np.array([-d[1],d[0]]); A.append(n); b.append(n@c[:2])
    A=np.array(A); b=np.array(b); w=np.ones(len(A)); x=np.linalg.lstsq(A,b,rcond=None)[0]
    for _ in range(6):
        w=np.array([1/max(1,np.linalg.norm(x-np.array(P[str(s)][:2]))) for s,u in obs]); x=np.linalg.lstsq(A*w[:,None],b*w,rcond=None)[0]
    r=[round(float((n@x-q)*z*v.focal(P[str(s)][5])),1) for n,q,z,(s,u) in zip(A,b,w,obs)]
    print('%-14s (%.1f, %.1f) %s  res px %s dist %s'%(name,x[0],x[1],gz(x[0],x[1],True),r,[round(1/z,1) for z in w])); return x
def proj(s,x,y,z=None):
    c=np.array(P[str(s)]); q=np.array([x,y,gz(x,y) if z is None else z])-c[:3]; r=v.basis(c[3],c[4],c[6])@q; f=v.focal(c[5]); return (round(float(320+f*r[0]/r[2]),0),round(float(180+f*r[1]/r[2]),0),round(float(r[2]),1)) if r[2]>.1 else None
def show(pts,secs):
    for p in pts: print(p,' '.join('%s:%s'%(s,proj(s,*p)[:2]) for s in secs if str(s) in P and proj(s,*p) and -60<proj(s,*p)[0]<700))
def at(s,u,y=None,x=None):      # where the bearing of pixel u crosses a line
    c,d=ray(s,u,200); t=(y-c[1])/d[1] if y is not None else (x-c[0])/d[0]; return (round(float(c[0]+t*d[0]),1),round(float(c[1]+t*d[1]),1),round(float(t*np.linalg.norm(d[:2])),1))
def top(s,u,w,x,y):   # height above the ground at x,y of the thing seen at pixel (u,w)
    c,d=ray(s,u,w); t=np.linalg.norm(np.array([x,y])-c[:2])/np.linalg.norm(d[:2]); return round(float(c[2]+t*d[2]-gz(x,y)),1)
