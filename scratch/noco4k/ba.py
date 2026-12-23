from g import *
from scipy.optimize import least_squares
P0=dict(XE=-97.85,YS=139.7,XW=-117.95,YN=199.5,XG=-97.2,YG=138.75,YH=173.1,XC=-105.2,zb=59.36,zt=99.3,zl=53.2,p=5.7,zf=104.3,zr=105.35)
for k,y in enumerate(PY[1:-1],1): P0[f'e{k}']=y; P0[f'w{k}']=y
P0['s1']=-111.3; P0['s2']=-105.0
SIG=dict(XE=.5,YS=.5,XW=.15,YN=.15,XG=.2,YG=.2,YH=1,XC=1,zb=.3,zt=.3,zl=.25,p=.05,zf=.4,zr=.2)
L=lambda j:('zl',j)
OBS={
'tour:526':[('XE','YS','zr',1323,108),('XG','YG','zt',1275,231),('XE','e1','zf',1515,171),('XE','e2','zf',1695,213),('XE','e3','zf',1867,255),('XE','e4','zf',2029,297),('XE','e5','zf',2184,336),('XE','e6','zf',2334,375),('XE','e7','zf',2468,405),
  ('XE','e6',L(8),2332,494),('XE','e7',L(8),2474,527),('XE','e6',L(7),2338,622),('XE','e7',L(7),2483,655),('XE','e6',L(6),2345,750),('XE','e7',L(6),2492,783),('XE','e6',L(5),2350,880),('XE','e6',L(4),2356,1015),
  ('XE','e2',L(0),1597,1632),('XE','e3',L(0),1812,1648),('XE','e4',L(0),2017,1662),('XG','YH','zt',2191,450),('XE','YN','zr',2727,465)],
'drone1:184':[('XG','YG','zb',585,1297),('XG','YH','zb',1412,872),('XE','e1',L(0),845,1385),('XE','e2',L(0),1012,1282),('XE','e3',L(0),1163,1192),('XE','e4',L(0),1297,1105),('XE','e5',L(0),1418,1040),
  ('XE','e6',L(4),1487,312),('XE','e6',L(3),1493,500),('XE','e6',L(2),1501,677),('XE','e6',L(1),1509,835),('XE','e6',L(0),1517,990),('XE','e5',L(3),1393,527),('XE','e5',L(2),1404,700),('XE','e5',L(1),1413,865)],
'drone2:108':[('XW','YS','zr',2722,192),('XE','YS','zr',3281,178),('XW','YS',L(8),2714,388),('XW','YS',L(7),2711,551),('XW','YS',L(6),2708,711),('XW','YS',L(5),2706,868),('XW','YS',L(4),2703,1027),('s1','YS','zf',2914,224),('s2','YS','zf',3089,218),
  ('s1','YS',L(8),2910,380),('s1','YS',L(7),2908,543),('s1','YS',L(6),2906,703),('s1','YS',L(5),2903,863),('XC','YG','zt',3089,378),('XG','YG','zt',3308,371),('XW','YN','zr',2452,368)],
'drone2:112':[('XW','YN','zr',2800,120),('XW','YN',L(7),2800,524),('XW','YN',L(6),2797,702),('XW','w8',L(6),2860,703),('XW','w7',L(6),2932,704),('XW','w6',L(6),3011,707),('XW','w5',L(6),3104,709),('XW','w4',L(6),3222,712),('XW','w3',L(6),3362,714),('XW','w2',L(6),3540,717),('XW','w1',L(6),3765,723),
  ('XW','w1',L(5),3744,1099),('XW','w2',L(5),3526,1050),('XW','w3',L(5),3350,1010),('XW','w4',L(5),3210,978),('XW','w5',L(5),3097,952),('XW','w5',L(8),3114,217),('XW','w4',L(8),3238,178),('XW','w3',L(8),3385,133),('XW','w2',L(8),3569,75),('XW','w6',L(2),2990,1558),('XW','w5',L(2),3082,1630),('XW','w4',L(2),3192,1722),('XW','w3',L(2),3326,1829),('XW','w2',L(2),3492,1965)],
'kid:938':[('XE','e1',L(0),462,1150),('XE','e2',L(0),890,1157),('XE','e3',L(0),1250,1166),('XG','YH','zb',1838,913),('XE','e6',L(2),2050,745),('XE','e6',L(1),2065,945),('XE','e6',L(0),2075,1175),('XE','e5',L(2),1835,708),('XE','e5',L(3),1822,490)],
'feb21:576':[('XG','YH','zt',2316,503),('XE','e6',L(8),2497,590),('XE','e6',L(7),2522,775),('XE','e6',L(6),2537,970),('XE','e6',L(5),2555,1175),('XE','e6',L(4),2577,1393),('XE','e6',L(3),2600,1620),('XE','e6',L(2),2627,1860),('XE','e7',L(8),2680,640),('XE','e7',L(7),2698,845),('XE','e7',L(6),2718,1030),('XE','e7',L(5),2745,1225),('XE','e5',L(4),2378,1352),('XE','e5',L(3),2402,1597),('XE','e5',L(2),2420,1845),('XE','YN','zr',2982,622)],
}
# drop doubtful

K=list(P0); V=list(OBS); C0={q:np.array(F.cam(*F.view(q)),float) for q in V}
FOVs={q:F.LENS[q.split(':')[0]][0] for q in V}
def unpack(x): p=dict(zip(K,x[:len(K)])); c={q:C0[q]+x[len(K)+7*i:len(K)+7*i+7] for i,q in enumerate(V)}; return p,c
CS=np.array([2,2,1.,1.,1.,.4,1.])
def val(p,t): return p['zl']+p['p']*t[1] if isinstance(t,tuple) else p[t]
def res(x,full=False):
    p,c=unpack(x); r=[]
    for q in V:
        F.size(3840,2160); X=np.array([[val(p,o[0]),val(p,o[1]),val(p,o[2])] for o in OBS[q]]); uv,_=v.project(X,c[q]); e=(uv-np.array([o[3:5] for o in OBS[q]]))/4; r.append(e)
    if full: return r
    return np.concatenate([np.concatenate(r).ravel()]+[[(p[k]-P0[k])/SIG.get(k,1.) for k in K]]+[(x[len(K):].reshape(-1,7)/CS).ravel()])
s=least_squares(res,np.r_[[P0[k] for k in K],np.zeros(7*len(V))],loss='soft_l1',x_scale='jac',max_nfev=400)
p,c=unpack(s.x)
for k in K: print(f'{k} {p[k]:.2f} ({p[k]-P0[k]:+.2f})',end='  ')
print()
for q,e in zip(V,res(s.x,True)): print(q,'shift',np.round(c[q]-C0[q],2),'rms px',round(float(np.sqrt((e**2).mean()))*4,1)); 
for q,e in zip(V,res(s.x,True)):
    for o,d in zip(OBS[q],e):
        if np.abs(d).max()*4>9: print('  bad',q,o,np.round(d*4,1))
json.dump({q:list(map(float,c[q])) for q in V},open(MY,'w'))
