import sys,json,math,cv2,numpy as np
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f7f89f7e59fa8ec'; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,W+'/tools'); import video_match as v
K=json.load(open(S+'poses_pool.json'))
def frame(s): return v.undistort(cv2.imread(S+f'all/f_{s//2+1:04d}.jpg'),v.FOV,v.K1)
def side(s,x0,x1,y0,y1,x):   # elevation profile check: draw where step edges fall
    pass
def unwrap(s,x0,y0,x1,y1,z0,z1,n,xa,xb,r=.02,img=None):
    i=frame(s) if img is None else img; X=np.arange(xa,xb,r); rise=(z1-z0)/n; run=(y1-y0)/n; rows=[]
    for k in range(n-1,-1,-1):      # top step first: tread then riser
        za=z0+k*rise; ya=y0+k*run
        for t in np.arange(run-r/2,0,-r): rows.append((ya+t,za+rise))
        for t in np.arange(rise-r/2,0,-r): rows.append((ya,za+t))
    Y=np.array(rows); P=np.stack([np.broadcast_to(X[None],(len(Y),len(X))),np.broadcast_to(Y[:,:1],(len(Y),len(X))),np.broadcast_to(Y[:,1:],(len(Y),len(X)))],-1).reshape(-1,3)
    q=v.project(P,K[str(s)]); uv=(q[0] if isinstance(q,tuple) else q).reshape(len(Y),len(X),2).astype(np.float32)-.5; return cv2.remap(i,uv[...,0],uv[...,1],cv2.INTER_CUBIC,borderValue=(0,0,0))
if __name__=='__main__':
    n=int(sys.argv[2]); a=unwrap(int(sys.argv[1]),-20.8,-61.7,19.8,-56.82,43.501,45.24,n,float(sys.argv[3]),float(sys.argv[4])); a=cv2.resize(a,None,fx=1,fy=2); cv2.imwrite(sys.argv[5],np.clip(a*1.3,0,255).astype(np.uint8)); print(a.shape)
