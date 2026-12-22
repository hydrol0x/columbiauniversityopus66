from pnp import *
raw=[(('S',3.30,1.77,0),663,605,1),(('S',3.30,7.435,0),665,240,1),(('S',5.90,7.435,0),832,255,1),(('S',8.575,7.435,0),990,270,1),(('S',11.25,7.435,0),1140,280,1),(('S',0,3,0),447,560,0),(('W',42.24,-3.9,.34),420,955,1),(('W',37.92,-3.9,.34),380,993,1),(('W',42.24,1.77,0),416,625,1),(('W',37.92,1.77,0),374,650,0),(('S',-.56,-1.1,.56),440,790,1),(('S',3.3,0,0),663,722,1)]
P0=np.array([face(*p[0]) for p in raw],float); uv=np.array([(230+p[1]/5,p[2]/5) for p in raw],float); W=np.array([[1,p[3]] for p in raw]); 
for ff in (0,1):
    best=None
    for x in (-119,-121,-124):
      for y in (-20,-10,0):
        f=lambda v:np.append(((proj(P0,v[:6],v[6] if ff else FOV)-uv)*W).ravel(),[0,(v[6]-52)*.05]); r=least_squares(f,[x,y,-4.6,80,3,0,52],loss='soft_l1',f_scale=1)
        if best is None or r.cost<best.cost: best=r
    r=best; e=np.hypot(*f(r.x)[:-2].reshape(-1,2).T); print(ff,round(r.cost,1),np.round(r.x,2),'z',round(r.x[2]+47.62,2),np.round(e,1)); c=r.x[:6]; fv=r.x[6] if ff else FOV
    for y in (1128,): 
        for z in (-6.0,-6.3,-6.6,-6.9,-7.2): print(z,np.round(proj(np.array([face('W',45.88,z,.34)]),c,fv)[0]*5-[1150,0],0),end=' ')
    print()
