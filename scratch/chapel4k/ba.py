from fit import *
from scipy.optimize import least_squares
b3=[40.01,-3.363,48.49,3.026,12.899,39.084,-1.054]
def B3(x,y): return tuple(v.project(np.array([[65.65+4.55,8.80-(3.2+x/150),56-y/150]]),b3)[0][0])
c900=cam('tour:900')
def B1(x,y): return tuple(v.project(np.array([[70.2,5.32-x/165,57.6-y/165]]),c900)[0][0])
def T2(x,y): return (900+x,150+y)
def T3(x,y): return (2300+x,y)
def N1(x,y): return tuple(v.project(np.array([[65.65,8.80-(14.6+x/220),55.2-y/220]]),cam('oct23:1344'))[0][0])
def C4(x,y): return tuple(v.project(np.array([[65.65,8.80-(12+x/340),56.6-y/340]]),c900)[0][0])
U0=9.10
# structure: names with initial, prior sigma
S0=dict(D=(4.55,.5),w=(1.24,.2),zo=(51.34,.2),zf=(46.50,.1),zt=(46.52,.1),zs=(46.81,.01),bx=(1.535,.1),bz=(51.57,.2),cx=(1.97,.2),cz=(50.75,.2),cp=(.05,.1),ax=(1.80,.2),az=(51.87,.2),pf=(-.15,.4),pw=(.66,.05),hz=(52.85,.4),hp=(.7,.4),hx=(2.35,.3),zp=(46.70,.1),po=(.12,.05))
K=list(S0)
obs=dict()
o=obs['tour:898']=[]
X=lambda d,u,z:(lambda s:(65.65+(d(s) if callable(d) else d),8.80-(U0+(u(s) if callable(u) else u)),z(s) if callable(z) else z))
back=lambda k=0.: (lambda s:s['D']-k)
pp=lambda s:s['D']-s['po']
for sx,(a,b,c_) in {-1:((390,510),(340,1590),(335,430)),1:((930,557),(918,1592),(990,487))}.items():
    o+=[(T2(*a),X(pp,lambda s,sx=sx:sx*s['w'],lambda s:s['zo'])),(T2(*b),X(pp,lambda s,sx=sx:sx*s['w'],lambda s:s['zt'])),(T2(*c_),X(pp,lambda s,sx=sx:sx*s['bx'],lambda s:s['bz']))]
o+=[(T2(225,612),X(lambda s:s['D']-s['cp'],lambda s:-s['cx'],lambda s:s['cz'])),(T2(1077,677),X(lambda s:s['D']-s['cp'],lambda s:s['cx'],lambda s:s['cz']))]
o+=[(T3(400,1636),X(back(.05),5.62-.05,lambda s:s['zs'])),(T3(1302,1768),X(0,5.62,46.81)),(T3(1447,1592),X(-.05,15.43-U0,47.27)),(T3(1310,1870),X(-.03,5.62-.03,lambda s:s['zf']))]
o+=[(T3(395,1995),X(lambda s:s['pf'],lambda s:1.85+s['pw'],lambda s:s['zf'])),(T3(395,1920),X(lambda s:s['pf'],lambda s:1.85+s['pw'],lambda s:s['zp'])),(T3(1108,1910),X(lambda s:s['pf'],lambda s:5.43-s['pw'],lambda s:s['zf'])),(T3(1105,1840),X(lambda s:s['pf'],lambda s:5.43-s['pw'],lambda s:s['zp']))]
o=obs['tour:900']=[]
for sx,(a,c_,e) in {-1:((722,1003),(677,945),(603,1097)),1:((1126,1003),(1172,943),(1240,1097))}.items():
    o+=[(B1(*a),X(pp,lambda s,sx=sx:sx*s['w'],lambda s:s['zo'])),(B1(*c_),X(pp,lambda s,sx=sx:sx*s['bx'],lambda s:s['bz'])),(B1(*e),X(lambda s:s['D']-s['cp'],lambda s,sx=sx:sx*s['cx'],lambda s:s['cz']))]
o+=[(C4(945,595),X(0,5.62,54.62)),(C4(1165,830),X(0,15.42-U0,54.03)),(C4(1500,285),X(0,16.46-U0,55.57)),(C4(950,375),X(-.10,5.62-.10,55.06))]
o=obs['oct23:1344']=[]
o+=[(B3(693,683),X(pp,lambda s:-s['w'],lambda s:s['zo'])),(B3(653,643),X(pp,lambda s:-s['bx'],lambda s:s['bz'])),(B3(1450,1342),X(back(.05),12.87-U0,lambda s:s['zs'])),(B3(1253,1438),X(lambda s:s['pf'],lambda s:1.85+s['pw'],lambda s:s['zf'])),(B3(1253,1408),X(lambda s:s['pf'],lambda s:1.85+s['pw'],lambda s:s['zp'])),(B3(1018,1438),X(lambda s:s['pf'],lambda s:1.85-s['pw'],lambda s:s['zf'])),(B3(1243,445),X(lambda s:s['D']-s['hp'],lambda s:s['hx'],lambda s:s['hz'])),(B3(595,778),X(lambda s:s['D']-s['cp'],lambda s:-s['cx'],lambda s:s['cz']))]
o+=[(N1(22,90),X(0,5.62,54.62)),(N1(30,1795),X(0,5.62,46.81)),(N1(183,222),X(0,15.42-U0,54.03)),(N1(185,1695),X(-.05,15.43-U0,47.27))]
Q=['tour:898','tour:900','oct23:1344']; C0=[cam(q) for q in Q]
def unpack(p): return [p[7*k:7*k+7] for k in range(len(Q))],dict(zip(K,p[7*len(Q):]))
def res(p,full=False):
    C,s=unpack(p); r=[]
    for q,c in zip(Q,C):
        P=np.array([f(s) for _,f in obs[q]]); uv,d=v.project(P,list(c)); r+=list(((uv-np.array([a for a,_ in obs[q]]))/ (2. if q[0]=='o' else 4.)).ravel())
    n=len(r); r+=[(s[k]-S0[k][0])/S0[k][1]*2 for k in K]+[(p[7*2+2]-47.8)*3]
    return (np.array(r[:n]),C,s) if full else np.array(r)
x0=np.array([x for c in C0 for x in c]+[S0[k][0] for k in K]); sc=np.array([.3,.3,.3,.5,.5,1,.5]*len(Q)+[.1]*len(K))
f=least_squares(res,x0,x_scale=sc,loss='soft_l1',f_scale=2.); r,C,s=res(f.x,True); i=0
for q,c in zip(Q,C):
    n=len(obs[q]); e=r[i:i+2*n].reshape(-1,2)*(2 if q[0]=='o' else 4); i+=2*n; print(q,np.round(c,3)); print(np.round(e).astype(int).tolist())
print({k:round(float(x),3) for k,x in s.items()})
P=poses(); 
import sys
if len(sys.argv)>1:
    for q,c in zip(Q,C): P[q]=[float(x) for x in c]
    json.dump(P,open(PF,'w'))
