import sys; sys.path.insert(0,'.')
import numpy as np, json, math
from scipy.optimize import least_squares
from cmp import basis
F=180/math.tan(math.radians(55.5)/2)
def pj(c,X):
    R=basis(c[3],c[4],c[5]); d=R@(np.asarray(X,float)-np.array(c[:3])); return np.array([320+F*d[0]/d[2],180+F*d[1]/d[2]])
def lin(c,X,ax,row,val):
    # coordinate ax of X so that the projection has u or v = val
    R=basis(c[3],c[4],c[5]); w=(val-(320 if row==0 else 180))/F; a=R[row]-w*R[2]; d=np.array(X,float)-np.array(c[:3]); d[ax]=0; X=list(X); X[ax]=c[ax]-(a@d)/a[ax]; return X,pj(c,X)
XC=-86.43; W3=.71;  Y0=-137.05; YW=-136.85
names=['s','ya','rb','rt','spr','hw','php','ym',"dd"]
p0=[4.45,-137.81,.60,.49,52.2,1.25,.40,-136.4,10.1]
J=[]; z=47.66
while z<57: J+= [z+.43, z+.72]; z+=.72
# observations: silhouettes (col index, side, v, u)
SIL=[(0,-1,[(100,161.5),(120,149),(140,136.5),(160,124),(180,111.5),(200,100),(220,88.5),(235,80)]),(0,1,[(100,189),(120,179.5),(140,169.5),(160,160),(180,151),(200,142),(220,133)]),
 (1,-1,[(110,250),(130,246),(150,242),(170,236),(190,230.5),(210,226),(230,221)]),(1,1,[(100,278),(120,275.5),(140,272),(160,269),(180,265.5),(200,261.5),(220,259),(240,255.5)]),
 (3,1,[(130,466.5),(150,477.5),(170,488.5),(190,498.5),(210,509),(230,519.5),(250,529)]),(3,-1,[(120,437),(140,444.5)])]
PJ=[(136,228,49.82),(138,219,50.25),(140,213,50.54),(144,204,50.97),(146,199,51.26),(151,191,51.69),(153,185.5,51.98),(157,178,52.41),(159,173,52.70),(162,166.5,53.13),(165,162,53.42),(169,155.7,53.85),(170,151.5,54.14),(174,145.3,54.57),(175,142,54.86),(178,136,55.29),(180,132,55.58),(183,126.7,56.01),(185,123,56.30)]
# right pilaster joints (u,v): col 4 left part r4g
PR=[(484,259,49.10-0),(480,250,49.53),(476,243.5,49.82),(473,234,50.25),(472,228,50.54),(468,219,50.97),(466,214,51.26),(463,205,51.69),(461,201,51.98),(457,192.5,52.41),(455,188,52.70),(453,180.5,53.13),(450,176.5,53.42)]
def model(q,side): pass
def res(t,full=False):
    c=t[:6]; s,ya,rb,rt,spr,hw,php,ym,dd=t[6:]; BXL=XC-dd; BXR=XC+dd; r=[]; lab=[]
    for k,sd,L in SIL:
        cx=XC+(k-1.5)*s
        for v,u in L:
            # find z on tangent line whose projection has row v: iterate
            zz=52.
            for _ in range(4):
                rad=rb+(rt-rb)*(min(max(zz,47),59)-48.2)/10.2; dx,dy=c[0]-cx,c[1]-ya; L2=math.hypot(dx,dy); a=math.atan2(dy,dx); b=math.acos(max(-1,min(1,rad/L2)))
                P=[(cx+rad*math.cos(a+e*b),ya+rad*math.sin(a+e*b)) for e in (-1,1)]; uv=[pj(c,(P[i][0],P[i][1],zz)) for i in (0,1)]; i=(0 if uv[0][0]<uv[1][0] else 1) if sd<0 else (0 if uv[0][0]>uv[1][0] else 1)
                X,q0=lin(c,[P[i][0],P[i][1],zz],2,1,v); zz=X[2]
            r.append((q0[0]-u)*.7); lab.append(('sil',k,sd,v))
    for u,v,z in PJ+PR:
        # joint is horizontal at pilaster face: solve x for u, compare v
        y=YW-.14; x=-92.9 if u<320 else -79.9
        X,_=lin(c,[x,y,z],0,0,u); x=X[0]
        r.append(pj(c,(x,y,z))[1]-v); lab.append(('J',z,u))
    # pilaster->wall step
    for u,v in ((149,205),(159,179),(176,146),(138,229)):
        x=XC-1.5*s+php; zz=52.
        X,_=lin(c,[x,YW-.07,zz],2,1,v); zz=X[2]
        r.append((pj(c,(x,YW-.07,zz))[0]-u)*.7); lab.append(('step',u,v))
    ac=XC-4.5
    for u,v in ((168,196),(158,218),(148,241)):
        x=ac-hw; zz=52.
        X,_=lin(c,[x,YW,zz],2,1,v); zz=X[2]
        r.append(pj(c,(x,YW,zz))[0]-u); lab.append(('jamb',u,v))
    th=np.linspace(0,math.pi,60); A=np.array([pj(c,(ac+hw*math.cos(a),YW,spr+hw*math.sin(a))) for a in th])
    for u,v in ((209,165.5),(180,175.5),(173.5,183),(191,168),(222,168.5),(230,173)):
        d=np.hypot(A[:,0]-u,A[:,1]-v); i=int(d.argmin()); i=min(max(i,1),58); t2=A[i+1]-A[i-1]; n=np.array([-t2[1],t2[0]])/np.hypot(*t2); r.append(float((A[i]-(u,v))@n)); lab.append(('arch',u,v))
    for u,v in ((200,195),(193.5,216),(184.5,240),(181,254)):
        zz=51.
        _,q=lin(c,[ac,ym,zz],2,1,v)
        r.append((q[0]-u)*.8); lab.append(('mull',u,v))
    # fixed levels known from the north side
    for u,v,y,z in ((107,105,YW,57.52),(135,105.5,YW,57.52),(485,124.5,YW,57.52),(510,126,YW,57.52),(5,10.3,-137.55,68.57),(320,30.5,-137.55,68.57),(635,49.3,-137.55,68.57),(71,140,YW-.05,54.72),(117,142,YW-.05,54.72),(500,161.5,YW-.05,54.72),(539,164,YW-.05,54.72)):
        X,q=lin(c,[XC,y,z],0,0,u); r.append(q[1]-v); lab.append(('lev',u,z))
    for u,v,x in ((94,121.5,BXL-W3),(520.5,143.5,BXR+W3)):
        X,q=lin(c,[x,YW,56.],2,1,v); r.append(q[0]-u); lab.append(('win3 jamb',u,x))
    # soft priors
    r+= [(s-4.45)*3,(ym+136.4)*2,(dd-10.1)*3]; lab+=[("prior","s"),("prior","ym"),("prior","dd")]
    return (np.array(r),lab) if full else np.array(r)
P=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2/poses_mine.json'))['1924']
t0=np.array(P[:5]+[P[6]]+p0); sc=np.array([.3]*3+[1]*3+[.1,.2,.05,.05,.1,.1,.05,.1,1])
s=least_squares(res,t0,x_scale=sc,loss='soft_l1',f_scale=1.5,max_nfev=60)
r,l=res(s.x,True); print('cam',s.x[:6].round(3),'was',P); print({n:round(float(v),3) for n,v in zip(names,s.x[6:])}); print('rms',np.sqrt((r**2).mean()))
for a,b in zip(l,r):
    if abs(b)>1.2: print(a,round(float(b),2))
json.dump(list(map(float,s.x)),open('port2.json','w'))
