import json,numpy as np
from scipy.optimize import least_squares
from proj import P,px,PT
C={1114:dict(SW=(3001,57),NW=(1674.4,332.8),HS=(3128,749.5)),1104:dict(SW=(2487,409),NW=(1293,557),HS=(2580,1019.5))}
sig=np.array([1.5,1.5,.3,3,3,.6])
out={}
for s,c in C.items():
    p0=np.array(P[str(s)]); 
    def full(q): r=p0.copy(); r[:5]+=q[:5]; r[6]+=q[5]; return r
    def res(q): r=full(q); return np.concatenate([(px(r,PT[n])[0]-np.array(v))/1.0 for n,v in c.items()]+[q/sig])
    q=least_squares(res,np.zeros(6)).x; r=full(q); out[str(s)]=r.tolist(); print(s,'d',q.round(3),'res',{n:(px(r,PT[n])[0]-np.array(v)).round(1).tolist() for n,v in c.items()},'cam',r.round(3))
json.dump(out,open('cams.json','w'))
