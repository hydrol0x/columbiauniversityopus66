import json,numpy as np
from scipy.optimize import least_squares
exec(open('fit500.py').read().split("far=[")[0])
allp=[p for p in A['P'] if p[5]>.28]
def res(c,det=0):
    n=['f%d'%i for i in range(len(allp)) for _ in (0,1)]; r=[]
    for p in allp: r+=list((cam(c,p[:3])-p[3:5])*.6)
    r+=list((cam(c,(-50.2,138.5,47.41))-(2671,1465)))+list((cam(c,(-50.2,138.5,47.03))-(2671,1508)))
    r.append((cam(c,(-56.9,132.45,47.0))-(1667,1518))[0]*.5)
    for q in ((1529,1745),(2988,1947)): r.append((gr(c,q)[1]-126.03)*150)
    r.append((c[2]-48.45)*40)
    return np.array(r)
best=None
for dx in (-1.5,0,1.5,3):
    s=least_squares(res,c0+np.r_[dx,0,0,0,0,0],loss='soft_l1',f_scale=4,x_scale=[1,1,.2,1,1,1]); print(dx,s.cost.round(1),s.x.round(3).tolist())
    if best is None or s.cost<best.cost: best=s
c=best.x; r=res(c); print('facades',r[:2*len(allp)].round(0).tolist()); print('rest',r[2*len(allp):].round(1).tolist())
P=dict(wallbaseL=(5,2014),wallbaseM=(400,1935),wallend=(845,1838),bed1=(980,1822),bin1=(1075,1840),bin2=(1300,1795),bin3=(1470,1752),boll=(570,1995),brickS1=(2300,2070),brickS2=(1625,1925),flagS1=(1690,2000),flagS2=(1250,1893),pl1=(2060,1740),pl2=(1545,1698),turn=(2900,1700))
print({k:gr(c,p,46.95).round(2).tolist()[:2] for k,p in P.items()})
print('bed corner',cam(c,(-52.68,127.35,46.99)).round(0))
