# camera 14 again with the eye held at a height over the lawn
import refit as R, b4, json, numpy as np
from b4 import *
from scipy.optimize import least_squares
fv={'14':36.632,'08':18.435}
def fit(k,z,j,sz=.03):
    d=mkd([R.M.get(n,pr[n][0]) for n in names])
    def q(p,full=False):
        uv=pred(k,p[:7],p[7],d); e=np.array([[(uv[i,0]-o[3])*o[5],0 if o[4] is None else (uv[i,1]-o[4])*o[5]] for i,o in enumerate(O[k])]); return e if full else np.concatenate([e.ravel()/3,[(p[2]-z)/sz,(p[5]-fv[k])/.1,p[7]*1e3]])
    r=least_squares(q,np.r_[j[k],0],loss='soft_l1',x_scale=np.r_[[1]*7,.01]); e=q(r.x,True); return list(map(float,r.x[:7])),float(np.sqrt((e**2).mean())),e
if __name__=='__main__':
    j=json.load(open('cam.json'))
    for k in ('14','08'):
        for z in ((47.85,47.6,47.4,47.25) if k=='14' else (48.2,48.0,47.8,47.6)):
            c,r,e=fit(k,z,j); print(k,z,np.round(c,3).tolist(),'rms',round(r,2))
