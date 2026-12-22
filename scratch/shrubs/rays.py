import json,numpy as np,sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
P=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0fdb3174ee1dd13a/poses_mine.json'))
def ray(s,u,w):      # undistorted pixels
    c=P[str(s)]; f=v.focal(c[5]); d=np.array([(u-320)/f,(w-180)/f,1])@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),d/np.linalg.norm(d)
def meet(a,b):
    (p,d),(q,e)=ray(*a),ray(*b); A=np.stack([d,-e],1); t=np.linalg.lstsq(A,q-p,rcond=None)[0]; x,y=p+d*t[0],q+e*t[1]; return np.round((x+y)/2,2),round(float(np.linalg.norm(x-y)),2),np.round(t,1)
def plan(a,b):       # where two vertical planes cross (outline edges)
    (p,d),(q,e)=ray(*a),ray(*b); A=np.array([[d[0],-e[0]],[d[1],-e[1]]]); t=np.linalg.solve(A,(q-p)[:2]); return np.round(p[:2]+d[:2]*t[0],2),round(p[2]+d[2]*t[0],2),round(q[2]+e[2]*t[1],2)
def ground(a,z): p,d=ray(*a); t=(z-p[2])/d[2]; return np.round(p+d*t,2)
def at(a,dist): p,d=ray(*a); k=dist/np.hypot(d[0],d[1]); return np.round(p+d*k,2)
def aty(a,y): p,d=ray(*a); k=(y-p[1])/d[1]; return np.round(p+d*k,2)
def atx(a,x): p,d=ray(*a); k=(x-p[0])/d[0]; return np.round(p+d*k,2)
