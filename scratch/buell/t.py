import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/buell/poses_b.json')); PP=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json'))
for k in PP: P.setdefault(k,PP[k])
def ray(s,u,w):
    cam=P[str(s)]; f=v.focal(v.FOV); d=np.array([(u-320)/f,(w-180)/f]); q=d.copy()
    for _ in range(12): r2=(q**2).sum(); q=d/(1+v.K1*r2+v.K2*r2*r2)
    r=np.array([q[0],q[1],1])@v.basis(cam[3],cam[4],cam[6]); return np.array(cam[:3]),r/np.linalg.norm(r)
def meet(a,b): (p,d),(q,e)=ray(*a),ray(*b); A=np.stack([d,-e],1); t=np.linalg.lstsq(A,q-p,rcond=None)[0]; x,y=p+d*t[0],q+e*t[1]; return np.round((x+y)/2,2),round(float(np.linalg.norm(x-y)),2)
def on(a,ax,val): p,d=ray(*a); t=(val-p[ax])/d[ax]; return np.round(p+d*t,2)
