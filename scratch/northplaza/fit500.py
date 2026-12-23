import sys,json,numpy as np
from scipy.optimize import least_squares
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F; v=F.v
A=json.load(open('a500.json')); c0=np.array(A['cam']); f=1080/np.tan(np.radians(c0[5]/2)); c0=np.r_[c0[:5],c0[6]]
B=lambda c:v.basis(c[3],c[4],c[5])
def cam(c,P): q=(np.asarray(P,float)-c[:3])@B(c).T; return np.stack([q[...,0]/q[...,2]*f+1920,q[...,1]/q[...,2]*f+1080],-1)
def gr(c,p,z=46.965): d=np.array([(p[0]-1920)/f,(p[1]-1080)/f,1.])@B(c); return np.array(c[:3])+d*(z-c[2])/d[2]
far=[(p[:3],p[3:5]) for p in A['P'] if p[1]>165 and p[5]>.28]
near=[((-50.2,138.5,47.41),(2671,1465)),((-50.2,138.5,47.03),(2671,1508))]; wl=[(1529,1745),(2988,1947)]
def res(c,w=1):
    r=[]
    for P,q in far: r+=list((cam(c,P)-q)*.5)
    for P,q in near: r+=list(cam(c,P)-q)
    for q in wl: r.append((gr(c,q)[1]-126.03)*150*w)
    return np.array(r)
print('start',np.abs(res(c0)).round(0).tolist())
for w in (1,0):
    s=least_squares(res,c0,args=(w,),loss='soft_l1',f_scale=4); c=s.x; print('w',w,c.round(3).tolist(),'cost',round(s.cost,1),res(c,1).round(1).tolist())
    pt=dict(white1=(1529,1745),white2=(2988,1947),brickS1=(2300,2070),brickS2=(1625,1925),flagS1=(1690,2000),flagS2=(1250,1893),wallend=(845,1838),wallcorn=(915,1830),plankN1=(2060,1740),plankN2=(1545,1698),bin1=(1075,1840),bin2=(1300,1795),bin3=(1470,1752),boll=(570,1995),tower=(1667,1518),turn=(2900,1700),pl=(850,1835))
    for n,p in pt.items(): print('  ',n,gr(c,p).round(2).tolist()[:2],end=';')
    print()
json.dump(list(map(float,c)),open('c500.json','w'))
