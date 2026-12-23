# px.py SEC x y [groundz]: pinhole helper. prints distance, metres per 4K pixel at the trunk and where its foot lies; W(u,v,d) gives the point on the plane through the trunk facing the camera, d metres nearer
import sys,json,math,numpy as np
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7e6fca14f9f468f5'; sys.path.insert(0,R+'/tools'); import video_match as v
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/refvid/tour.poses.json')); L=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/refvid/lens.json')); v.W,v.H=3840,2160
def cam(s): v.FOV,v.K1,v.K2=L.get('tour',[55.5,-.08,.01]); return P[str(s)]
def basis(c):
    y,p=math.radians(c[3]),math.radians(c[4]); f=np.array([math.cos(y)*math.cos(p),math.sin(y)*math.cos(p),math.sin(p)]); return f
def fit(c,o):      # numeric rays from v.project
    f=basis(c); r0=np.array([f[1],-f[0],0]); r0/=np.linalg.norm(r0); u0=np.cross(r0,f); C=np.array(c[:3]); K=[]
    for q in (C+10*f,C+10*f+r0,C+10*f+u0): K.append(v.project(q[None],c)[0][0])
    A=np.array([K[1]-K[0],K[2]-K[0]]).T; return C,f,r0,u0,K[0],np.linalg.inv(A)
def W(c,foot,u,vv,d=0.):
    C,f,r0,u0,k0,Ai=fit(c,foot); a=Ai@(np.array([u,vv])-k0); ray=f*10+r0*a[0]+u0*a[1]; h=np.array([f[0],f[1],0]); h/=np.linalg.norm(h); t=(np.dot(np.array(foot)-C,h)-d)/np.dot(ray,h); return C+ray*t
if __name__=='__main__':
    s=sys.argv[1]; x,y,z=map(float,sys.argv[2:5]); c=cam(s); print('cam',[round(q,2) for q in c]); f=np.array([x,y,z]); print('foot at',v.project(f[None],c)[0][0]); print('dist',np.linalg.norm(f[:2]-np.array(c[:2])))
