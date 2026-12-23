import numpy as np
from scipy.optimize import least_squares
# world corner points: SW, W pav east corner, recess W, recess E? , E pav west corner, SE, NE
P={'SW':(-117.77,74.01),'Wp':(-100.10,74.12),'Wr':(-100.12,76.29),'Ep':(-71.95,73.76),'SE':(-54.74,73.87),'NE':(-54.9,None)}
obs={'A':{'SW':928,'Wp':1282,'Wr':1408,'Ep':2146,'SE':3034,'NE':4089},'B':{'SW':465,'Wp':709,'Wr':885,'Ep':1342,'SE':2062,'NE':4192}}
C={'A':2572,'B':2542}
def proj(c,x,y): cx,cy,yaw,f,u0=c; d=np.array([x-cx,y-cy]); F=np.array([np.cos(yaw),np.sin(yaw)]); R=np.array([np.sin(yaw),-np.cos(yaw)]); return u0+f*(d@R)/(d@F), d@F
def res(p,full=False):
    yn=p[0]; r=[]; out={}
    for i,k in enumerate('AB'):
        c=p[1+5*i:6+5*i].copy(); c[3]*=1000; c[4]*=1000
        for n,u in obs[k].items():
            x,y=P[n]; y=yn if y is None else y; q=proj(c,x,y)[0]; r.append((q-u)/5); out[k,n]=q-u
        r.append((c[4]-C[k])/60)
    return out if full else np.array(r)
p0=[99.4, -30,30,np.radians(125),5.,2.572, -35,55,np.radians(140),4.,2.542]
best=None
for a in (110,125,140):
  for b in (120,135,150):
    q=list(p0); q[3]=np.radians(a); q[8]=np.radians(b)
    s=least_squares(res,q,loss='soft_l1',max_nfev=4000)
    if best is None or s.cost<best.cost: best=s
s=best; print(s.cost); p=s.x; print('yn',p[0]);
for i in (0,1): c=p[1+5*i:6+5*i]; print(c[0],c[1],np.degrees(c[2]),c[3]*1000,c[4]*1000)
for k,v in res(p,True).items(): print(k,round(v,1))
np.save('cam1.npy',p)
print('---- fixed yn')
for Y in (97,98,99,99.4):
    best=None
    for a in (110,125,140):
      for b in (120,135,150):
        q=list(p0[1:]); q[2]=np.radians(a); q[7]=np.radians(b)
        s=least_squares(lambda t:res(np.r_[Y,t]),q,loss='soft_l1',max_nfev=4000)
        if best is None or s.cost<best.cost: best=s
    p=np.r_[Y,best.x]; print(Y,round(best.cost,1),[round(v,1) for v in res(p,True).values()]); 
    for i in (0,1): c=p[1+5*i:6+5*i]; print('  ',c[0],c[1],np.degrees(c[2]),c[3]*1000,c[4]*1000)
