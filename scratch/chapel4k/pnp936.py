import sys,numpy as np,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; F.lens('tour'); F.size(3840,2160)
from scipy.optimize import least_squares
m=86.415
names='A B C D E F G G2 H'.split(); U=np.array([(936,1037),(746,995),(986,193),(817,12),(995,58),(1295,1217),(1103,1204),(1068,1201),(1348,1302)],float)
def pts(D,R): return np.array([(m+2.735,-12.7+D,47.57),(m+1.745,-12.7+D,47.57),(m+2.735,-12.7+D,49.93),(m+1.745,-12.7+D,49.93),(m+2.735,-12.7+D,50.41),(92.37,-12.70,46.83),(m+R,-12.70,46.83),(m+R,-12.7+D,46.83),(92.52,-12.85,46.42)])
def cam(p): return [p[0],p[1],p[2],p[3],p[4],55.5,p[5]]
def res(p): q,_=v.project(pts(p[6],p[7]),cam(p)); return np.concatenate([((q-U)/4).ravel(),[(p[7]-3.55)*20]])
best=None
for D in (.1,.3,.55):
  for x in (80,82,84):
    for y in (-17,-15.5,-14.5):
      s=least_squares(res,[x,y,46.9,1,5,0,D,3.55],loss='soft_l1')
      if best is None or s.cost<best.cost: best=s
print(best.cost,best.x.round(3)); print(dict(zip(names,np.round(v.project(pts(*best.x[6:8]),cam(best.x))[0]-U,1).tolist())))
