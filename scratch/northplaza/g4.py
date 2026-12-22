import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
PT=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/refvid/tour.poses.json')); PM=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/poses_mine.json'))
F4=1080/np.tan(np.radians(55.5)/2)
def cam(s,mine=False): return (PM if mine else PT)[str(s)]
def ray(s,u,w,mine=False):
    c=cam(s,mine); r=np.array([(u-1920)/F4,(w-1080)/F4,1])@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),r/np.linalg.norm(r)
def G(s,u,w,z,mine=False): p,d=ray(s,u,w,mine); return np.round(p+d*(z-p[2])/d[2],2)
def onx(s,u,w,x,mine=False): p,d=ray(s,u,w,mine); return np.round(p+d*(x-p[0])/d[0],2)
def ony(s,u,w,y,mine=False): p,d=ray(s,u,w,mine); return np.round(p+d*(y-p[1])/d[1],2)
def H(s,u,w0,w1,z,mine=False):   # height of something whose foot is at (u,w0) on level z and whose top is at (u,w1)
    q=G(s,u,w0,z,mine); p,d=ray(s,u,w1,mine); t=np.linalg.norm((q-p)[:2])/np.linalg.norm(d[:2]); return round(float(p[2]+d[2]*t-z),2),q
def tri(obs,mine=False):
    A=np.zeros((3,3)); b=np.zeros(3)
    for s,u,w in obs: p,d=ray(s,u,w,mine); M=np.eye(3)-np.outer(d,d); A+=M; b+=M@p
    X=np.linalg.solve(A,b); return X.round(2),[round(float(np.linalg.norm(np.cross(X-ray(s,u,w,mine)[0],ray(s,u,w,mine)[1]))),2) for s,u,w in obs]
def C(U,V,W): k=W/909.; return lambda x,y:(U-W/2+x*k, V-W*9/32+y*k)      # picture of cc.py as shown (909 px wide halves; y from the top of the row)
