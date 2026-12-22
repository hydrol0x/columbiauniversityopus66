src=open('run5.py').read().split("C,U,T=solve")[0]; exec(src)
import re
def sub(p): 
    for n,k in (('b5','-2*d'),('b6','-d'),('b7',''),('b8','+d'),('b9','+2*d')): 
        if isinstance(p,str): p=re.sub(n+r'\b','(c'+k+')',p)
    return p
pk2={s:[tuple(sub(a) if i==2 else a for i,a in enumerate(p)) for p in v] for s,v in pk.items()}
for k in ('b5','b6','b7','b8','b9'): un.pop(k)
un.update(c=-86.4,d=4.8)
for fov in (54.,55.5,57.,58.5):
    ba2.V.FOV=fov; C,U,T=solve(cams,pk2,un,pr); import math
    e=[math.hypot(*t[2]) for t in T]; print(fov,'rms %.2f'%(sum(x*x for x in e)/len(e))**.5,{k:round(float(v),2) for k,v in U.items()})
