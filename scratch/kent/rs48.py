from ray import *
from scipy.optimize import least_squares
Y=-72.03; xw=55.03
A=[((xw+.03,Y-.03,48.24),280,108),((xw+.03,Y-.03,48.76),279,51),((56.5,Y,48.24),110,93),((56.5,Y,48.76),109,8),((xw,Y,47.72+.0),284,161),((56.5,Y,47.72),112,163),((54.93,-71.93,47.50),297,189),((56.5,-72.0,47.51),113,201),((56.92,-72.1,48.2),12,95),((56.92,-72.1,47.55),21,205),((56.92,-72.1,48.7),9,15)]
X=np.array([a for a,_,_ in A]); uv=np.array([(u,w) for _,u,w in A],float); cam=lambda q:[q[0],q[1],q[2],q[3],q[4],v.FOV,q[5]]
f=lambda q:np.concatenate([(v.project(X,cam(q),0)[0]-uv).ravel(),[q[5]*.3]])
best=None
for y0 in (-170,-155,-140):
    r=least_squares(f,[58.5,-69.5,47.7,y0,-2,0],loss='soft_l1')
    if best is None or r.cost<best.cost: best=r
r=best; print(np.round(r.x,2),'rms',np.sqrt((f(r.x)**2).mean())); print(np.round(f(r.x)[:-1].reshape(-1,2),1).tolist()); P['1248']=cam(list(r.x))
print('wallfoot corner on y=-72.0',onu('1248',297,272,1,-72.0),'joint2 corner',onu('1248',296,211,1,-72.0),'joint3',onu('1248',240,267,1,-72.0),'back edge 200,292',onu('1248',200,296,1,-72.0))
for p in (.3,.4,.5,.6): print(p,'nose top x=',onu('1248',355,278,0,55.1-p),'y=',onu('1248',355,278,1,-72.1+p),'nosebot',onu('1248',348,291,0,55.1-p),'bluebot',onu('1248',348,313,0,55.1-p))
for z in (45.95,46.05,46.1): print(z,'bluebot',onu('1248',348,313,2,z),'blueE',onu('1248',285,357,2,z),'paleout',onu('1248',418,315,2,z),'paleE',onu('1248',362,358,2,z))
import json; json.dump(P['1248'],open('p1248.json','w'))
