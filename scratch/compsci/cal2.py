import sys; sys.path.insert(0,'.'); import json,numpy as np
D=json.load(open('cams.json')); D['oct23:1070']=[143.24,-16.81,50.04,100.12,3.45,34.5,-1.35]; json.dump(D,open('cams.json','w'))
import fx; F=fx.F; v=F.v
from scipy.optimize import least_squares
f=lambda x,y:(1990+x/8,1170+y/8)
A=[('raised N',(117.95,168.05,54.82),f(447,212)),('lower N',(117.95,171.05,52.4),f(499,700)),('small N',(117.95,173.3,49.5),f(534,1000)),('podium S',(118.6,173.3,45.6),f(633,1500)),('podium N top',(118.7,199.1,47.15),f(1030,1248)),('mudd NE',(112.2,195.9,56.6),f(228,60)),('ledge N',(118.35,173.3,46.2),f(578,1437))]
q="oct23:1070"; fr,t=F.view(q); F.film(fr,t); c0=np.array(F.cam(fr,t),float); X=np.array([a[1] for a in A],float); U=np.array([a[2] for a in A],float)
print('prior', (v.project(X,c0)[0]-U).round(1).tolist())
for name,s in (('angles only',(1e-3,1e-3,1e-3,1,1,1e-3,1)),('angles+fov',(1e-3,1e-3,1e-3,1,1,1,.5)),('pos .4',(.4,.4,.2,1,1,.7,.5)),('pos 1',(1,1,.4,1,1,1,.5))):
  s=np.array(s)
  for keep in (range(7),[0,1,2,3,4,6]):
    k=list(keep); r=lambda d:np.concatenate([(v.project(X[k],c0+d*s)[0]-U[k]).ravel()/1.5,d])
    o=least_squares(r,np.zeros(7),loss='soft_l1'); c=c0+o.x*s; print(name,k,c.round(2).tolist()); print('   ',(v.project(X,c)[0]-U).round(1).tolist())
