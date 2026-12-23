import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
P=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad2a2e1538358379f/poses_mine.json'))
def ray(s,u,w):
    cam=P[str(s)]; f=v.focal(v.FOV); d=np.array([(u-320)/f,(w-180)/f]); q=d.copy()
    for _ in range(12): r2=(q**2).sum(); q=d/(1+v.K1*r2+v.K2*r2*r2)
    r=np.array([q[0],q[1],1])@v.basis(cam[3],cam[4],cam[6]); return np.array(cam[:3]),r/np.linalg.norm(r)
def meet(a,b):
    (p,d),(q,e)=ray(*a),ray(*b); A=np.stack([d,-e],1); t=np.linalg.lstsq(A,q-p,rcond=None)[0]; x,y=p+d*t[0],q+e*t[1]; return np.round((x+y)/2,2),round(float(np.linalg.norm(x-y)),2),np.round(t,1)
def ground(a,z): p,d=ray(*a); t=(z-p[2])/d[2]; return np.round(p+d*t,2)
if __name__=='__main__':
    print('W tent 96/144 first peak',meet((96,478,205),(144,537,197)),meet((96,490,203),(144,600,190)))
    print('E tent 96/150',meet((96,8,204),(150,8,192)),meet((96,30,205),(150,40,195)),meet((96,55,206),(150,45,196)))
    for s,u,w in ((150,75,216),(150,5,218),(154,45,218),(144,585,222),(144,515,222),(96,68,220)): print(s,u,ground((s,u,w),41.0))
