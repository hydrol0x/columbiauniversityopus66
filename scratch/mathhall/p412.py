from pnp import *
F={0:1.77,1:7.435,2:12.585,3:17.12}; rec=-.30
raw=[(0,37.92,868,712),(0,42.24,1022,712),(0,30.41,585,718),(0,27.74,490,718),(0,33.09,684,716),(0,15.13,62,722),(0,17.8,149,720),(1,37.92,845,520),(1,42.24,1005,512),(1,30.41,582,528),(1,27.74,485,532),(1,33.09,671,520),(1,15.13,62,545),(1,17.8,143,540),(2,37.92,840,340),(2,42.24,1005,330),(2,30.41,573,356),(2,27.74,482,362),(2,17.8,146,372),(3,15.13,57,235)]
pts=[(('E',s,F[t],0 if s>34.6 else rec),(385+x/6,100+y/6)) for t,s,x,y in raw]
P0=np.array([face(*p[0]) for p in pts],float); uv=np.array([p[1] for p in pts],float)
for ff in (0,1):
    f=lambda v:(proj(P0,v[:6],v[6] if ff else FOV)-uv).ravel(); r=least_squares(f,[-60,40,-1,180,3,0,FOV],loss='soft_l1',f_scale=1,x_scale=[1,1,1,1,1,1,1]); e=np.hypot(*f(r.x).reshape(-1,2).T); print(np.round(r.x,2),'z abs',round(r.x[2]+47.62,2),'rms %.2f'%np.sqrt((e**2).mean()),np.round(e,1))
print('--- height fixed'); 
for ff in (0,1):
  for g in ([-60,40],[-45,40]):
    f=lambda v:np.append((proj(P0,v[:6],v[6] if ff else FOV)-uv).ravel(),[(v[2]+.55)*5]); r=least_squares(f,g+[-.5,180,3,0,FOV],loss='soft_l1',f_scale=1,x_scale=[1,1,1,1,1,1,1]); e=np.hypot(*f(r.x)[:-1].reshape(-1,2).T); print(np.round(r.x,2),'z abs',round(r.x[2]+47.62,2),'rms %.2f'%np.sqrt((e**2).mean()),np.round(e,1))
# 454 s
raw=[(0,37.92,118,1140),(0,42.24,295,1143),(1,37.92,122,905),(1,42.24,293,905),(2,37.92,130,700),(2,42.24,298,700),(3,37.92,133,530),(3,42.24,303,520)]
import sys
