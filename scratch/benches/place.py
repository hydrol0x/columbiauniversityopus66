import sys,json,math,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; from scipy.optimize import least_squares; from scipy.spatial import cKDTree
B=S+'benches/'; F.size(3840,2160); G=np.load(S+'furnald/gnd.npy'); KT=cKDTree(G[:,:2])
def gz(x,y):
    if 118<x<152 and -76<y<-8: return 48.42
    if -9<x<9 and -213<y<-205: return 41.18
    d,i=KT.query([x,y],k=9); return float(np.median(G[i,2]))
SRC=['tour','feb21','kid','drone1','drone2']; FR={}
for f in SRC:
    P=F.poses(f); D={s:g for s,g in json.load(open(B+'det/'+f+'.json'))}; F.lens(f); L=(v.FOV,v.K1,v.K2)
    for s,g in D.items():
        c=P.get(str(s))
        if c is not None: FR[f,s]=(np.array(c),L,[k for k in g if k[0]>.35])
KIND=dict(S2=(2.35,.68,.485),S3=(3.55,.68,.485),SL=(3.0,.75,.45),MB=(1.85,.62,.86),ML=(2.6,.62,.86),WB=(3.2,.6,.46),EX=(4,1,1),BB=(2.74,.72,.46),SP=(3.6,.6,.45),LB=(5.0,.6,.55),PW=(4.7,.95,1.15),WF=(2.5,.7,.9),SB=(2.4,.8,1.0))
def corners(x,y,z,yaw,L,D,H):
    a=math.radians(yaw); C,S_=math.cos(a),math.sin(a); o=[]
    for sx in(-1,1):
        for sy in(-1,1):
            for zz,kx,ky in((H,1,1),(H*.8,.97,.93),(0,.72,.9)): X,Y=sx*L/2*kx,sy*D/2*ky; o.append([x+X*C-Y*S_,y+X*S_+Y*C,z+zz])
    return np.array(o)
def proj(P,c,L): v.FOV,v.K1,v.K2=L; return v.project(P,c,v.K1)
def boxof(b,c,L,dim): uv,d=proj(corners(*b,*dim),c,L); return None if d.min()<.7 else (np.array([uv[:,0].min(),uv[:,1].min(),uv[:,0].max(),uv[:,1].max()]),d.mean())
def assoc(b,dim,gate,rmax=32):
    out=[]
    for (f,s),(c,L,g) in FR.items():
        if math.hypot(c[0]-b[0],c[1]-b[1])>(rmax if f[0]!='d' else 0): continue
        q=boxof(b,c,L,dim)
        if q is None: continue
        q,d=q; w,h=q[2]-q[0],q[3]-q[1]; cx,cy=(q[0]+q[2])/2,(q[1]+q[3])/2
        if not(-.2*w<cx<3840+.2*w and 0<cy<2160+.3*h): continue
        best=None
        for k in g:
            a=np.array(k[1:]); W,H_=a[2]-a[0],a[3]-a[1]; clip=(a[0]<12)+(a[2]>3828)+(a[3]>2150)
            e=math.hypot((a[0]+a[2])/2-cx,(a[1]+a[3])/2-cy)/max(w,60)
            r=abs(math.log(max(W,1)/w)) if not clip else 0
            if e<gate and r<.5 and (best is None or e+r*.5<best[0]): best=(e+r*.5,a,clip,k[0])
        if best: out.append((f,s,best[1],best[3],d))
    return out
def fit(b,kind,gates=(1.1,.6,.4),free=False,dimfree=False,verbose=True):
    dim=KIND[kind]; x,y,yaw=b; z=gz(x,y); A=[]
    for g in gates:
        A=assoc((x,y,z,yaw),dim,g)
        if len(A)<1: return None
        def res(q,out=False):
            R=[]; dd=dim if not dimfree else (q[3],q[4],q[5])
            for f,s,a,p,d in A:
                c,L,_=FR[f,s]; bb=boxof((q[0],q[1],z,yaw+q[2]*10),c,L,dd)
                if bb is None: R.append(np.zeros(4)); continue
                bb=bb[0]; k=1800/max(d,3)*.12; e=(bb-a)/k; e[0]*=a[0]>12 or bb[0]>12; e[2]*=a[2]<3828 or bb[2]<3828; e[3]*=a[3]<2150 or bb[3]<2150; R.append(e*min(1,p/.8))
            r=np.concatenate(R); return r.reshape(-1,4) if out else np.concatenate([r,[(q[0]-x)*.15,(q[1]-y)*.15,q[2]*(1 if free else 50)]+([(q[4]-dim[1])*30,(q[5]-dim[2])*30] if dimfree else [])])
        x0=[x,y,0]+(list(dim) if dimfree else []); r=least_squares(res,x0,loss='soft_l1'); q=r.x; E=res(q,True); x,y=q[0],q[1]; yaw+=q[2]*10; dim=dim if not dimfree else tuple(q[3:6]); z=gz(x,y)
    return dict(x=x,y=y,yaw=yaw,z=z,n=len(A),rms=float(np.sqrt((np.abs(E)**2).mean())),A=A,dim=dim)
