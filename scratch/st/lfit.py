import json,sys,numpy as np; from scipy.optimize import least_squares
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path[:0]=['/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools']
import video_match as v
P={}
for n in ('feb21','kid','tour'): P.update({('' if n=='feb21' else n)+k:c for k,c in json.load(open(S+'refvid/%s.poses.json'%n)).items()})
u=1.1211
T={'428':(273.1797,178.453,12.90426,0,0),'434':(192.71926,178.5386,7.849378,1106,0),'438':(113.94355,169.36395,5.258926,0,829),'440':(158.2736,156.067288,4.34596,1106,829),'kid706':(314.858,156.7485,7.57701,0,0),'kid708':(278.01286,139.81976,5.645486,1106,0),'tour430':(132.95548,104.10831,3.707467,1106,829)}
D={'428':dict(n=(903,388)),'434':dict(n=(1950,402),r=(2090,392),l=(1197,403)),'438':dict(n=(712,1275),r=(926,1256),l=(95,1263)),'440':dict(n=(1634,1312),r=(1922,1293),l=(1206,1277)),'kid706':dict(n=(580,438),r=(825,430),l=(187,417),L=(172,713),R=(840,808)),'kid708':dict(n=(1692,452),r=(1960,436),l=(1436,418),L=(1415,690),R=(1972,820)),'tour430':dict(n=(1467,1348),r=(1795,1320),l=(1280,1262),L=(1260,1513))}
def pts(q): 
    cx,cy,yaw,L,W,z,zf=q; e=np.array([np.cos(yaw),np.sin(yaw)]); n=np.array([-e[1],e[0]]); c=np.array([cx,cy]); f=lambda a,b: np.r_[c+e*a*L+n*b*W,z]
    g=lambda a,b: np.r_[c+e*a*1.525+n*b*.56,zf]; return dict(n=f(1,-1),r=f(1,1),l=f(-1,-1),L=g(-1,-1),R=g(1,1))
def pj(k,p,d): 
    c=list(P[k]); c[3]+=d[0]; c[4]+=d[1]; c[2]+=d[2]; c[0]+=d[3]; c[1]+=d[4]; return v.project(p[None],c,v.K1 if k[0]=='t' else 0.)[0][0]
def res(q,full=0):
    B=pts(q[:7]); r=[]; o=q[7:].reshape(-1,5) if len(q)>7 else np.zeros((len(D),5)); lst=[]
    for i,k in enumerate(D):
        x0,y0,f,ox,oy=T[k]
        for a,(X,Y) in D[k].items():
            m=np.array([x0+(X-ox)*u/f,y0+(Y-oy)*u/f]); d=pj(k,B[a],o[i])-m; r+=list(d); lst.append((k,a,np.round(d,2)))
    if full: [print(*t) for t in lst]
    return np.r_[np.array(r),(np.array([q[3]-1.32,q[4]-.42]))*150,(o*np.array([2.5,2.5,20,4,4])).ravel() if len(q)>7 else []]
q0=np.array([-48.69,61.40,0.,1.33,.42,47.37,46.18]); s=least_squares(res,q0,loss='soft_l1'); print('fixed poses',np.round(s.x,3),np.degrees(s.x[2])); res(s.x,1)
s=least_squares(res,np.r_[q0,np.zeros(5*len(D))]); print('free pan/tilt/height',np.round(s.x[:7],3),np.degrees(s.x[2])); print(np.round(s.x[7:].reshape(-1,5),2)); res(s.x,1)
