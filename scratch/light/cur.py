from post import *
from scipy.optimize import least_squares
ev=np.array([-5.2,-4.6,-4.2,-3.6,-3.0,-2.5,-2,-1.5,-1,-.5,0,.5,1,1.5,2,2.5,3,3.5,4.2]); code=np.array([8.5,10,13,18,27,36,48,60.5,74.5,89.5,105,121,138,155,170,185,208,234,253])
w=np.r_[np.ones(12),1,1,.8,.6,.35,.35,.6]
def T(x,p): a,b,k,n=p; y=x**a; return y*(1+k*y**n)/(y+b)
f=lambda p:(np.clip(T(2.**ev,p),0,1)*255-code)*w/np.maximum(code,20)**.5
r=least_squares(f,[.85,1.43,.0125,1.]); print(r.x); print(np.round(T(2.**ev,r.x)*255)); print(code)
