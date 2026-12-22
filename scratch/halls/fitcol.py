import sys,json,numpy as np
from scipy.optimize import least_squares
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, video_match as v
MP=json.load(open(S+'halls/mypose.json')); F.lens('tour'); P={**F.poses('tour'),**MP}; F.size(3840,2160)
O={'1444':[1375,1462,1591,1722,1811,1513,1626],'1400':[2376,2436,2516,2620,2710,2753],'1576':[328,389,479,589,667,716]}
def proj(p,c,z=42.5): uv,d=v.project(np.array([[*q,z] for q in p]),c); return uv[:,0]
def res(t,N,off=True):
    phi,rc,cx,cy=t[:4]; a=phi+2*np.pi*np.arange(N)/N; p=np.stack([cx+rc*np.cos(a),cy+rc*np.sin(a)],1); r=[]
    for i,(s,o) in enumerate(O.items()):
        u=proj(p,P[s])+(t[4+i] if off else 0)
        for x in o: d=u-x; k=np.argmin(abs(d)); r.append(d[k])
    r=np.array(r); return np.concatenate([np.clip(r,-60,60),[ (rc-2.62)*30,(cx-85.95)*30,(cy+191.02)*30],np.array(t[4:])*.1])
for N in (8,10,12):
    best=None
    for ph in np.linspace(0,2*np.pi/N,16,endpoint=False):
        m=least_squares(res,[ph,2.62,85.95,-191.02,0,0,0],args=(N,),loss='soft_l1',f_scale=6)
        if best is None or m.cost<best.cost: best=m
    print(N,round(best.cost,1),best.x.round(3),'phase deg',np.degrees(best.x[0])%(360/N),res(best.x,N)[:19].round(0))
