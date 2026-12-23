from pnp import *
def base(x): return float(np.interp(x,[-124,-118.3,-110,-99.3,-95,-85,-70,0],[38.08,38.12,38.32,38.7,39.02,39.72,40.2,40.2]))
def gr(p,c,up=0):
    d=ray(p,c); t=0.5
    while t<80:
        q=c[:3]+d*t
        if q[2]<base(q[0])+up: return np.round(q,2).tolist()
        t+=.02
    return None
for dz in (0,-.5):
    c=load(1990).copy(); c[2]+=dz; print('1990 z',c[2])
    for n,p in dict(wallbase0=(0,675),w1baseEnd=(155,527),w2base=(207,502),pale1=(136,713),pale2=(215,539),blue1=(620,632),blue2=(380,502),rail=(620,560)).items(): print(' ',n,gr(p,c))
    print('  w1 top', gr((0,585),c,.45),gr((159,506),c,.45))
c=load(1966); k=1500/620.
for n,p in dict(kNW=(1195,1350-677),kbase=(0,1370-677),kSW=(1255,960-677),hoopS=(0,960-677),hoopS2=(1165,975-677),blue=(1500,945-677),blue0=(0,875-677),post=(1268,1100-677),band1=(1500,1075-677),band2=(1500,1125-677)).items(): print('1966',n,gr((p[0]/k,p[1]/k+420),c))
