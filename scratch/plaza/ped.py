import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,numpy as np,video_match as v
from scipy.optimize import least_squares
# name: (level, corner) corner L = SE, C = NE, R = NW
O={'kid:2096':dict(BtL=(2321,1239.5),BtC=(2562.4,1238),BtR=(2711.7,1249),BbL=(2321,1296),BbC=(2566,1299.5),BbR=(2713,1306.8),CtL=(2269.8,1304.6),CtC=(2568.3,1312),CtR=(2766.6,1314.9),CbL=(2272,1339),CbC=(2568,1353.7),DbL=(2307,1496),DbC=(2568.3,1536.6),DbR=(2722,1511),GL=(2284.4,1511),GC=(2584.4,1551),GR=(2744,1527.8),TL=(2198.8,1551),TR=(2828.8,1569.5)),
'kid:2100':dict(BtL=(1109,1190.6),BtC=(1547,1175.5),BtR=(1957.5,1192),BbL=(1109,1320),BbC=(1544,1324),BbR=(1960,1311.8),CtL=(975.5,1353),CtC=(1537.5,1367),CtR=(2077.4,1327),CbC=(1543,1468.9),CbL=(1030.6,1435.8),DbL=(1074.6,1772),DbC=(1547,1951),DbR=(1990.6,1740),GL=(1023.7,1829.8),GC=(1551,1988),GR=(2038.8,1772),TL=(821,1944),TR=(2208,1840.8)),
'tour:1252':dict(BtL=(1023,703.7),BtC=(1468,698.8),BtR=(1764.6,717),BbL=(1023,811),BbC=(1470.7,825.6),BbR=(1767,822),CtL=(907,837.8),CtC=(1490,852.4),CtR=(1858.5,842.7),CbC=(1492.7,933),CbL=(931.7,908.5),CbR=(1812,898.8),DbL=(1014.6,1191.5),DbC=(1480.5,1295),DbR=(1785,1161),GL=(978,1218),GC=(1492.7,1319.5),GR=(1815.9,1185),TL=(809.8,1325.6),TC=(1535,1472),TR=(1937.8,1225.6),PC=(1511,1578))}
X1,Y1=50.65,-73.05
def pts(d):
    Lx,Ly,bi,co,cb,g,to,zct,zcb,zdb,zg,zt,po,zp,zbb=d
    lev=dict(Bt=(-bi,47.80),Bb=(-bi,zbb),Ct=(co,zct),Cb=(cb,zcb),Db=(0,zdb),G=(g,zg),T=(to,zt),P=(po,zp))
    P={}
    for k,(o,z) in lev.items(): P[k+'L']=(X1+o,Y1-Ly-o,z); P[k+'C']=(X1+o,Y1+o,z); P[k+'R']=(X1-Lx-o,Y1+o,z)
    return P
V=list(O); c0=[]
for q in V: f,s=F.view(q); F.size(3840,2160); c=F.cam(f,s); c0+=list(c[:5])+[c[6]]
fov={q:F.cam(*F.view(q))[5] for q in V}
d0=[1.15,1.25,.02,.15,.12,.05,.35,47.54,47.34,46.65,46.58,46.38,.33,46.15,47.55]
def res(p,full=False):
    d=p[:15]; P=pts(d); r=[]
    for i,q in enumerate(V):
        c=p[15+6*i:21+6*i]; B=v.basis(c[3],c[4],c[5]); fo=v.focal(fov[q])
        for k,(u,w) in O[q].items():
            e=B@(np.array(P[k])-c[:3]); r+=[(1920+fo*e[0]/e[2]-u),(1080+fo*e[1]/e[2]-w)]
    pr=[(d[14]-47.55)*400,(d[2]-.02)*300,(d[7]-47.535)*400]
    return np.array(r+pr)
s=least_squares(res,np.array(d0+c0),loss='soft_l1',f_scale=3,x_scale=np.array([.1]*15+[1,1,1,5,5,1]*3))
n='Lx Ly blockin capout capbot lip torus zct zcb zdieb zlip ztorus plinthout zplinth zblockb'.split()
for a,b in zip(n,s.x[:15]): print(a,round(float(b),3),end='  ')
print(); r=res(s.x); i=0
for j,q in enumerate(V): m=len(O[q])*2; print(q,np.round(s.x[15+6*j:21+6*j],2),'was',np.round(c0[6*j:6*j+6],2),'rms',round(float(np.sqrt((r[i:i+m]**2).mean())),2)); i+=m
c=s.x[27:33]; B=v.basis(c[3],c[4],c[5]); fo=v.focal(fov['tour:1252'])
def ry(U,V_): d=np.array([(U-1920)/fo,(V_-1080)/fo,1])@B; return d
def pl(ax,val,U,V_): d=ry(U,V_); return c[:3]+d*((val-c[ax])/d[ax])
print('rail foot1',pl(2,46.28,1742.7,1542.7).round(3)); y=pl(2,46.28,1742.7,1542.7)[1]
for n,U,V_ in (('foot2',1953.7,1523),('foot3',2086.6,1523),('end ball',1657,1094),('bend',1789,1041.5),('top1',1742.7,1062),('top2',1953.7,1123),('top3',2100,1190)): print(n,pl(1,y,U,V_).round(3))
# right-hand rail (south side of N pedestal) feet and pedestal N
from numpy import array
