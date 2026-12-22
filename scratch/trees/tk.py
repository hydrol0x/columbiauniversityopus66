import sys,struct,json,numpy as np
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-acf33857333232c13'; sys.path.insert(0,R+'/tools'); import video_match as v
P=json.load(open(R+'/poses_mine.json'))
b=open(R+'/assets/world/ground.bin','rb').read(); p=0; T=[]; NM=[]
n=struct.unpack_from('<i',b,p)[0]; p+=4
for i in range(n):
    l=b[p]; s=b[p+1:p+1+l].decode(); p+=1+l; c=struct.unpack_from('<i',b,p)[0]; p+=4; a=np.frombuffer(b,np.float32,c*9,p).reshape(-1,3,3); p+=c*36; T.append(a); NM+=[s]*len(a)
T=np.concatenate(T).astype(float); NM=np.array(NM); lo=T[:,:,:2].min(1); hi=T[:,:,:2].max(1)
def gz(x,y,name=False):
    k=np.where((lo[:,0]<=x)&(hi[:,0]>=x)&(lo[:,1]<=y)&(hi[:,1]>=y))[0]; best=(-99,'')
    for i in k:
        a,b_,c=T[i]; d=(b_[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b_[1]-a[1])
        if abs(d)<1e-9: continue
        u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/d; w=((b_[0]-a[0])*(y-a[1])-(x-a[0])*(b_[1]-a[1]))/d
        if u>=-1e-6 and w>=-1e-6 and u+w<=1+1e-6: best=max(best,(a[2]+u*(b_[2]-a[2])+w*(c[2]-a[2]),NM[i]))
    return best if name else best[0]
def ray(s,u,w):
    cam=P[str(s)]; f=v.focal(cam[5]); r=np.array([(u-320)/f,(w-180)/f,1])@v.basis(cam[3],cam[4],cam[6]); return np.array(cam[:3]),r        # undistorted pixels
def foot(s,ul,ur,vf,z0=None):
    c,d=ray(s,(ul+ur)/2,vf); z=z0 if z0 is not None else c[2]-1.6
    if z0 is None:      # march to the first crossing of the ground
        t=.5; best=None
        while t<150:
            q=c+d*t; g=gz(q[0],q[1])
            if q[2]<=g+.02: best=t; break
            t*=1.02
        if best is None: return None
        q=c+d*best; z=gz(q[0],q[1]); 
        for _ in range(4): t=(z-c[2])/d[2]; q=c+d*t; g=gz(q[0],q[1]); z=g if g>-50 else z
    t=(z-c[2])/d[2]; q=c+d*t; w=(ur-ul)*t/v.focal(P[str(s)][5]); h=d[:2]/np.linalg.norm(d[:2]); q=q[:2]+h*w/2; return round(q[0],2),round(q[1],2),round(w,2),round(t,1),gz(q[0],q[1],True)[1]
_f={}
_foot=foot
def foot(*a):
    if a not in _f: _f[a]=_foot(*a)
    return _f[a]
def meet(a,b):
    (p,d),(q,e)=ray(*a),ray(*b); d=d/np.linalg.norm(d[:2]); e=e/np.linalg.norm(e[:2]); A=np.stack([d[:2],-e[:2]],1); t=np.linalg.solve(A,(q-p)[:2]); x=p+d*t[0]; return np.round(x,2),np.round(t,1)
