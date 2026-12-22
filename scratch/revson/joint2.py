import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/tools')
from video_match import *
from scipy.optimize import least_squares
F=focal(55.5)
def proj(P,c): 
    global F
    d=(np.array(P,float)-c[:3])@basis(c[3],c[4],c[5]).T; x,y=d[0]/d[2],d[1]/d[2]; r2=min(x*x+y*y,1.5); m=LENS[0]*(1+LENS[1]*r2); return np.array([W/2+F*m*x,H/2+F*m*y]),d[2]
# shared: yt zt zb yg x1 zg0 zg1 zg2 zlow ystair x0
S0=np.array([-20.3,50.3,49.4,-18.0,182.0,53.3,54.95,58.25,63.3,-15.2,165]); LO=S0-[4,.6,.6,4,12,.8,1,1,2,3,12]; HI=S0+[4,.6,.6,4,12,.8,1,1,2,3,12]
C0={1100:[156,-19.5,50.1,4,6,0],1104:[161.7,-18.5,50.1,13.8,9.7,0],1116:[168,-17.5,50.1,-29,5,0]}
LENS=[1.,0.]
def res(v,verbose=False):
    LENS[:]=v[-2:]
    s=v[:11]; yt,zt,zb,yg,x1,g0,g1,g2,zl,ys,x0=s; r=[]; k=0; out=[]
    def pt(c,P,u,v_,w=1,n=''): 
        q,d=proj(P,c); e=(q-[u,v_])*w if d>0 else np.array([200,200.]); r.extend(e); out.append((n,np.round(e/w,1)))
    def ln(c,A,B,ps,w=1,n=''):   # image points must lie on the projected line A-B
        a,da=proj(A,c); b,db=proj(B,c)
        if da<.05 or db<.05: 
            r.extend([100]*len(ps)); return
        t=(b-a)/np.linalg.norm(b-a); nn=np.array([-t[1],t[0]]); e=[float((np.array(p)-a)@nn) for p in ps]; r.extend([x*w for x in e]); out.append((n,np.round(e,1)))
    for i,f in enumerate(C0):
        c=v[11+6*i:17+6*i]; X=c[0]; A=lambda y,z:((max(X+3,x1-8),y,z),(x1+20,y,z))
        T=lambda y,z:((X+4,y,z),(X+34,y,z))
        SW=(177.4,-17.6,48.42)
        if f==1100:
            pt(c,SW,247.5,259,1,'SW');
            pt(c,(267.35,46.8,102.9),127,63,1,'TL'); ln(c,(217.9,27.35,60),(217.9,27.35,88),[(80,0),(64,210)],1,'sipa'); ln(c,(232.95,40,zl),(232.95,0,zl),[(70,163),(290,162)],1,'low'); pt(c,(232.6,ys,66.3),303,145,1,'stair')
            pt(c,(x1,yg,g0),327,172,1,'galE'); pt(c,(x0,yg,g0),313,36,1,'galW'); ln(c,*T(yt,zt),[(367,223),(450,216)],1,'lip'); ln(c,*T(yt,zb),[(385,243),(640,317)],1,'bot')
        if f==1104:
            pt(c,SW,405,290,1,'SW');
            pt(c,(267.35,46.8,102.9),211,92,1,'TL'); pt(c,(267.35,-20,102.9),409.5,69,1,'TR'); ln(c,(217.9,27.35,60),(217.9,27.35,88),[(171.5,45),(161,250)],1,'sipa'); ln(c,(232.95,40,zl),(232.95,0,zl),[(165,187),(378,179)],1,'low'); pt(c,(232.6,ys,66.3),386.5,162,1,'stair')
            pt(c,(x1,yg,g0),466,184,1,'galE'); ln(c,*T(yg,g0),[(640,22),(553,104)],1,'g0'); ln(c,*T(yg,g1),[(456.5,165),(590,0)],1,'g1'); ln(c,*T(yg,g2),[(452,97),(492,0)],.5,'g2'); ln(c,*T(yt,zt),[(495,242),(640,245)],1,'lip'); ln(c,*T(yt,zb),[(505,259),(640,280)],1,'bot')
        if f==1116:
            pt(c,SW,178.5,282,1,'SW');
            pt(c,(267.35,-20,102.9),140,22,1,'TR'); ln(c,(232.95,40,zl),(232.95,0,zl),[(0,128),(82,132)],1,'low'); pt(c,(232.6,ys,66.3),95,121,1,'stair')
            pt(c,(x1,yg,g0),237,154,1,'galE'); ln(c,*T(yg,g0),[(615,0)],1,'g0'); ln(c,*T(yg,g1),[(236,125),(430,0)],1,'g1'); ln(c,*T(yt,zt),[(235,222),(640,220)],1,'lip'); ln(c,*T(yt,zb),[(240,240),(640,273)],1,'bot')
        r.append((c[2]-50.1)*25); r.append(c[5]*3)
    if verbose: print(out)
    r.extend([(v[-2]-1)*40,v[-1]*20]); r.extend(((s-S0)/np.array([.25,.15,.15,1,6,.3,.4,.6,1,.05,6])*1.0)); return np.array(r)
v0=np.concatenate([S0]+[np.array(C0[f],float) for f in C0]+[np.array([1.,0.])]); lo=np.concatenate([LO]+[np.array(C0[f])-[10,5,.5,12,8,4] for f in C0]+[np.array([.85,-.2])]); hi=np.concatenate([HI]+[np.array(C0[f])+[10,5,.5,12,8,4] for f in C0]+[np.array([1.15,.2])])
b=None
for y0 in (-19.5,-18.5,-17.5,-20.5):
    v1=v0.copy(); 
    for i in range(3): v1[12+6*i]=y0
    o=least_squares(res,v1,bounds=(lo,hi),loss='soft_l1',f_scale=3,max_nfev=400)
    if b is None or o.cost<b.cost: b=o
print('cost',b.cost); print(dict(zip('yt zt zb yg x1 g0 g1 g2 zl ystair x0'.split(),b.x[:11].round(2))))
for i,f in enumerate(C0): print(f,b.x[11+6*i:17+6*i].round(2))
print('lens',b.x[-2:]); res(b.x,True)
