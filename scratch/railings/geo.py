import sys,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ab50b650a88b29f02'
sys.path.insert(0,R+'/tools'); sys.path.insert(0,S); import video_match as v
import film as F
def setup(q):
    q=q if ':' in q else 'tour:'+q
    f,s=F.view(q); F.size(3840,2160); return f,s,F.cam(f,s)
_c={}
def img(q):
    if q not in _c:
        f,s=F.view(q); _c[q]=F.film(f,s)
    return _c[q]
def proj(q,P):
    f,s,c=setup(q); uv,d=v.project(np.array(P,float).reshape(-1,3),c); return uv,d
def ray(q,U,V):
    f,s,c=setup(q); r=np.array([(U-v.W/2)/v.focal(c[5]),(V-v.H/2)/v.focal(c[5]),1])@v.basis(c[3],c[4],c[6]); return np.array(c[:3]),r/np.linalg.norm(r)
def onz(q,U,V,z): p,r=ray(q,U,V); return p+r*(z-p[2])/r[2]
def ony(q,U,V,y): p,r=ray(q,U,V); return p+r*(y-p[1])/r[1]
def onx(q,U,V,x): p,r=ray(q,U,V); return p+r*(x-p[0])/r[0]
def meet(*L):
    A=np.zeros((3,3)); b=np.zeros(3); rs=[ray(*l) for l in L]
    for p,r in rs: M=np.eye(3)-np.outer(r,r); A+=M; b+=M@p
    X=np.linalg.solve(A,b); return X.round(2),[round(float(np.linalg.norm((np.eye(3)-np.outer(r,r))@(X-p))),2) for p,r in rs]
def htop(q,foot,U,V):   # height of the point at pixel U V standing over ground point foot
    p,r=ray(q,U,V); d=np.linalg.norm(foot[:2]-p[:2]); return p[2]+r[2]*d/np.linalg.norm(r[:2])
def over(out,q,segs,u,w,W,H,s=None,lab=True,col=(0,255,255)):     # segs: list of polylines (3D); points as 1-lists
    i=img(q).copy()
    for k,g in enumerate(segs):
        uv,d=proj(q,g); d=np.atleast_1d(d)
        for a in range(len(uv)):
            if d[a]<.3: continue
            if len(uv)==1: cv2.drawMarker(i,tuple(int(t) for t in uv[a]),col,cv2.MARKER_CROSS,24,2); 
            if a and d[a-1]>.3: cv2.line(i,tuple(int(t) for t in uv[a-1]),tuple(int(t) for t in uv[a]),col,2,cv2.LINE_AA)
        if lab and d[0]>.3: cv2.putText(i,str(k),tuple(int(t)+6 for t in uv[0]),0,.8,(80,80,255),2)
    x=min(max(0,u-W//2),3840-W); y=min(max(0,w-H//2),2160-H); c=i[y:y+H,x:x+W]
    if s: c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    # pixel rulers
    k=s or 1
    for t in range((x//200+1)*200,x+W,200): cv2.putText(c,str(t),(int((t-x)*k),14),0,.45,(0,255,0),1); cv2.line(c,(int((t-x)*k),16),(int((t-x)*k),24),(0,255,0),1)
    for t in range((y//200+1)*200,y+H,200): cv2.putText(c,str(t),(0,int((t-y)*k)),0,.45,(0,255,0),1)
    cv2.imwrite(out,c,[1,92])
_z=None
def gnd(q,U,V):      # model surface under a pixel (from the index), then the exact ray on that height
    global _z
    f,s=F.view(q)
    if _z is None: _z=np.load(S+'refvid/index.npz')
    k=list(_z[f+'_s']).index(int(s)); X=_z[f+'_x'][k]; z=float(np.nanmedian(X[max(0,int(V/24)-1):int(V/24)+2,max(0,int(U/24)-1):int(U/24)+2,2])); return onz(q,U,V,z)
