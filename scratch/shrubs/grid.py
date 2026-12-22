import sys,json,cv2,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
P=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0fdb3174ee1dd13a/poses_mine.json')); S='/tmp/claude-0/s/948675706019/scratchpad/'
def und(s): return v.undistort(cv2.imread(S+'all/f_%04d.jpg'%(int(s)//2+1)),v.FOV,v.K1)
def proj(p,s):
    uv,z=v.project(np.array(p,float).reshape(-1,3),P[str(s)]); return uv,z
def grid(s,box,z,step,crop,K,posts=()):
    """box x0,y0,x1,y1 at height z, drawn on the undistorted frame, enlarged K times"""
    x0,y0,x1,y1=box; cx0,cy0,cx1,cy1=crop; im=cv2.resize(und(s)[cy0:cy1,cx0:cx1],None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)
    def pt(p):
        uv,zz=proj(p,s); return None if zz[0]<.4 else (int((uv[0][0]-cx0)*K),int((uv[0][1]-cy0)*K))
    def line(a,b,c,t=1):
        n=12; q=[pt([a[i]+(b[i]-a[i])*k/n for i in range(3)]) for k in range(n+1)]
        for p,r in zip(q,q[1:]):
            if p and r and max(map(abs,p+r))<20000: cv2.line(im,p,r,c,t,cv2.LINE_AA)
    xs=np.arange(x0,x1+1e-3,step); ys=np.arange(y0,y1+1e-3,step)
    for i,x in enumerate(xs): line((x,y0,z),(x,y1,z),(0,255,255) if i%2==0 else (0,150,150)); 
    for j,y in enumerate(ys): line((x0,y,z),(x1,y,z),(255,255,0) if j%2==0 else (150,150,0))
    for i,x in enumerate(xs):
        for j,y in enumerate(ys):
            if i%2 or j%2: continue
            p=pt((x,y,z)); 
            if p and 0<=p[0]<im.shape[1] and 0<=p[1]<im.shape[0]: cv2.putText(im,'%g,%g'%(round(x,2),round(y,2)),p,0,.38,(255,255,255),1,cv2.LINE_AA)
    for (x,y,h) in posts:
        line((x,y,z),(x,y,z+h),(0,0,255),2)
    return im
