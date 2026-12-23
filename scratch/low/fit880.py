import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/low'); from ud import vm; import numpy as np
from scipy.optimize import least_squares
P=np.array([(29.95,17.35,68.14,1175,150),(29.75,17.15,63.35,1168,290),(29.4,16.8,61.0,1160,362),(29.8,17.1,50.57,1160,695),(29.65,14.55,48.35,1085,782),(29.95,-17.35,68.14,107,150),(29.75,-17.15,63.35,122,295),(29.4,-16.8,61.0,125,365),(17.3,30.1,68.14,1340,298)],float)
q=np.c_[(P[:,3]/2+90)/2,P[:,4]/4]
for free in (0,1,2):
    def pr(p): return vm.project(P[:,:3],[p[0],p[1],p[2],p[3],p[4],p[6] if free else vm.FOV,p[5]])[0]
    r=least_squares(lambda p:np.r_[(pr(p)-q).ravel(),(p[2]-47.8)*(0 if free!=1 else 5)],[75,15,47.8,180,3,0,55.5],x_scale=[10,10,1,1,1,1,5]); print(free,np.round(r.x,2)); print(np.round((pr(r.x)-q)*4,0).tolist())
