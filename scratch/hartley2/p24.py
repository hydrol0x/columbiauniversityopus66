import json,sys
from pnp2 import *
P0=json.load(open('t2.json')); yW=-216.32; ars,aw=3.91,1.0; k=1820/1786
def Q(X,Y): b=1820/1760; return (260+X*k/b/8, 220+(Y-1098)*k/b/8)
W=[];U=[];wt=[]
def a(u,p,w=1): U.append(u);W.append(p);wt.append(w)
lb,la=5.81,1.94
for (X1,t,X2,b),o in zip([(830,325,820,452),(1304,568,1302,655),(1520,680,1518,742),(1640,742,1640,795)],(lb,la,-la,-lb)): a((X1/4,t/4),(97.91,yW+o,43.54)); a((X2/4,b/4),(97.91,yW+o,42.99))
for X,Y,x,y,z in ((845,1012,98.68,yW+ars+aw,40.82),(1088,1005,98.68,yW+ars-aw,40.82),(1505,980,98.68,yW-ars+aw,40.82),(712,612,98.41,yW+lb,42.40),(1226,742,98.41,yW+la,42.4),(1467,803,98.41,yW-la,42.4),(1602,840,98.41,yW-lb,42.4)): a((X/4,Y/4),(x,y,z))
a((1300/4,104/4),(103.9,-225.54,51.9) if 0 else (103.9,-225.54,51.9),0)
nw=len(U)
S=[((1380,1540),(96.46,-218.3,40.05)),((1385,1700),(96.46,-218.3,39.47)),((1010,1685),(96.46,-213.6,40.05)),((1130,1630),(96.46,-214.8,40.05)),((1030,1960),(96.46,-213.6,39.42)),((1140,1880),(96.46,-214.8,39.42))]
for q,p in S: a(Q(*q),p,1)
W=np.array(W);U=np.array(U);wt=np.array(wt,float)
def run(fovfree,ws,c0):
    w=wt.copy(); w[nw:]*=ws
    def pj(t): F_=180/math.tan(math.radians(t[6])/2); d=(W-t[:3])@basis(t[3],t[4],t[5]).T; x=d[:,:2]/np.maximum(d[:,2:],.05); r2=(x*x).sum(1,keepdims=True); return x*(1+K1*r2+K2*r2*r2)*F_+[320,180]
    t0=np.array([*c0,55.5]); sd=np.array([3,3,1,20,20,6,8 if fovfree else .001])
    r=least_squares(lambda t: np.concatenate([((pj(t)-U)*w[:,None]).ravel(),(t-t0)/sd]),t0,loss='soft_l1',f_scale=1.5); e=pj(r.x)-U
    print('fov' if fovfree else '-',ws,np.round(r.x,2),'rms wall %.2f'%np.sqrt((e[:nw]**2)[wt[:nw]>0].mean()),'steps',np.round(e[nw:],0).tolist()); return r.x,e
c=P0['1524']; c0=[*c[:5],c[6]]
for ff in (0,1):
    for ws in (0,.3,1): t,e=run(ff,ws,c0)
print(np.round(e[:nw],1).tolist())
