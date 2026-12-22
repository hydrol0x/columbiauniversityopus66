import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
from scipy.optimize import least_squares
def ray(f,s,px,c=None,W=1920):
    c=c or cam(f,s); film.lens(f); film.size(3840,2160); k=3840/W; X,Y=px[0]*k,px[1]*k; fo=v.focal(c[5]); 
    if hasattr(v,'undist'): pass
    # numerical inverse of project (lens distortion)
    B=v.basis(c[3],c[4],c[6]); 
    def res(q): r=np.array([q[0],q[1],1.])@B; uv=v.project((np.array(c[:3])+10*r)[None],c)[0][0]; return uv-np.array([X,Y])
    q=least_squares(res,[(X-1920)/fo,(Y-1080)/fo]).x; r=np.array([q[0],q[1],1.])@B; return np.array(c[:3]),r/np.linalg.norm(r)
def tri(obs):
    A=np.zeros((3,3)); b=np.zeros(3); R=[ray(*o) for o in obs]
    for p,r in R: M=np.eye(3)-np.outer(r,r); A+=M; b+=M@p
    X=np.linalg.solve(A,b); return X,[np.linalg.norm(np.cross(X-p,r)) for p,r in R]
def plan(obs): # vertical line: plan intersection only
    A=np.zeros((2,2)); b=np.zeros(2); R=[ray(*o) for o in obs]
    for p,r in R: d=r[:2]/np.linalg.norm(r[:2]); M=np.eye(2)-np.outer(d,d); A+=M; b+=M@p[:2]
    X=np.linalg.solve(A,b); return X
def hit(f,s,px,p0,yaw,W=1920):
    p,r=ray(f,s,px,None,W); a=np.radians(yaw); n=np.array([-np.sin(a),np.cos(a),0]); d=np.array([np.cos(a),np.sin(a),0]); o=np.array([p0[0],p0[1],0]); t=np.dot(o-p,n)/np.dot(r,n); q=p+t*r; return q
if __name__=='__main__':
    for f in ('kid','feb21'): print(f,sorted(int(k) for k in film.poses(f) if (1150<int(k)<1200 if f=='kid' else 700<int(k)<740)))
    print('corner entr/poster',plan([('feb21',712,(482,700)),('kid',1160,(1062,690))]))
    print('corner drum/entr',plan([('feb21',712,(190,640)),('kid',1160,(917,650))]))
    print('poster S end',plan([('feb21',712,(791,650)),('kid',1160,(1322,650))]))
    print('entr/poster top',tri([('feb21',712,(484,567)),('kid',1160,(1062,572))]))
