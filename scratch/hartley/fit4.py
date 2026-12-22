import os; os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np, math, json
from scipy.optimize import least_squares
import ray as R
P=R.P; c0=list(P['1504'])
obs=[(87,55,98.45,-187.23),(352,31,98.4,-195.13),(176,30,117.45,-187.23),(274.5,25,117.4,-195.13)]
def res(p,full=False):
    c=list(c0);c[0]+=p[0];c[1]+=p[1];c[3]+=p[2];P['1504']=c;r=[]
    for u,v,x,y in obs:
        o,d=R.ray(1504,u,v);a=math.atan2(d[1],d[0]);b=math.atan2(y-o[1],x-o[0]);r.append(math.degrees(a-b))
    return np.array(r+[.05*p[0],.05*p[1]])
s=least_squares(res,[0,0,0]);print(s.x,res(s.x)); print(P['1504'])
for n,y,q in (('S',-187.23,[(133,60),(140,32),(143.5,5),(151,40),(156,18),(160,62),(163,47),(176,30)]),('N',-195.13,[(307,75),(313,75),(307,30),(313,8),(295,55),(299,40),(285,78),(287,63),(274.5,25),(334,20),(345,33)])):
    for u,v in q: print(n,u,v,np.round(R.hit(1504,f'y={y}',u,v),2))
