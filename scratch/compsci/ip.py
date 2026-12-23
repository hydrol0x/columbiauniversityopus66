# ip.py VIEW PLANEX  u v  u v ... : wall point (y,z) on plane x=PLANEX for film pixels
import sys; sys.path.insert(0,'.'); import fx,numpy as np; F=fx.F; v=F.v
from scipy.optimize import fsolve
q=sys.argv[1]; X=float(sys.argv[2]); a=list(map(float,sys.argv[3:])); f,t=F.view(q); F.film(f,t); c=F.cam(f,t)
for i in range(0,len(a),2):
    s=fsolve(lambda p:v.project(np.array([[X,p[0],p[1]]]),c)[0][0]-np.array(a[i:i+2]),(165,42)); print('%.0f,%.0f -> y %.2f z %.2f'%(a[i],a[i+1],s[0],s[1]))
