import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/southeast/poses.json'))
def ray(s,u,w):
    cam=P[str(s)]; f=v.focal(55.5); d=np.array([(u-320)/f,(w-180)/f]); q=d.copy()
    for _ in range(12): r2=(q**2).sum(); q=d/(1+v.K1*r2+v.K2*r2*r2)
    r=np.array([q[0],q[1],1])@v.basis(cam[3],cam[4],cam[6]); return np.array(cam[:3]),r/np.linalg.norm(r)
def meet(a,b):
    (p,d),(q,e)=ray(*a),ray(*b); A=np.stack([d,-e],1); t=np.linalg.lstsq(A,q-p,rcond=None)[0]; x,y=p+d*t[0],q+e*t[1]; return np.round((x+y)/2,2),round(float(np.linalg.norm(x-y)),2),np.round(t,1)
def g(s,items,k=2.4):
    for n,u,w,z in items: p,d=ray(s,u/k,w/k); t=(z-p[2])/d[2]; X=p+d*t; print(s,n,np.round(X[:2],2),'dist %.1f'%t)
def height(s,u,vb,vt,z,k=2.4):   # foot on level z at pixel vb: height of the top at vt
    p,d=ray(s,u/k,vb/k); t=(z-p[2])/d[2]; X=p+d*t; p,e=ray(s,u/k,vt/k); r=np.hypot(*(X-p)[:2])/np.hypot(*e[:2]); return np.round(X,2),round(float(p[2]+e[2]*r-z),2)
