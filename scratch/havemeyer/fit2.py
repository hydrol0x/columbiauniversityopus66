import numpy as np
from scipy.optimize import least_squares
obs={'A':{'SW':926,'Wp':1290,'Wr':1404,'Ep':2154,'SE':3036,'NE':4085},'B':{'SW':469,'Wp':715,'Wr':881,'Ep':1345,'SE':2074,'NE':4188}}
C={'A':2572,'B':2542}
def proj(c,x,y): cx,cy,yaw,f,u0=c; d=np.array([x-cx,y-cy]); F=np.array([np.cos(yaw),np.sin(yaw)]); R=np.array([np.sin(yaw),-np.cos(yaw)]); return u0+f*(d@R)/(d@F), d@F
def cams(p): return [np.r_[p[i:i+3],p[i+3]*1000,p[i+4]*1000] for i in (4,9)]
def pts(p): yn,dr,xw,xe=p[:4]; return {'SW':(-117.77,73.95),'SE':(-54.74,73.95),'Wp':(xw,73.95),'Wr':(xw,73.95+dr),'Ep':(xe,73.95),'NE':(-54.8,yn)}
def res(p,full=False):
    P=pts(p); r=[(p[0]-99)/.5,(p[1]-2.3)/.2,(p[2]+100.2)/.25,(p[3]+72.1)/.25]; out={}
    for k,c in zip('AB',cams(p)):
        for n,u in obs[k].items(): q=proj(c,*P[n])[0]; r.append((q-u)/3); out[k,n]=q-u
        r.append((c[4]-C[k])/60)
    return out if full else np.array(r)
if __name__=='__main__':
    best=None
    for a in (125,140):
      for b in (135,150):
        q=[99,2.3,-100.2,-72.1,-20,35,np.radians(a),4.4,2.572,-11,52,np.radians(b),5.8,2.542]; s=least_squares(res,q,max_nfev=5000)
        if best is None or s.cost<best.cost: best=s
    p=best.x; print(best.cost,p[:4]); [print(c[0],c[1],np.degrees(c[2]),c[3],c[4]) for c in cams(p)]; print({k:round(v,1) for k,v in res(p,True).items()}); np.save('cam2.npy',p)
