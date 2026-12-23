import sys,numpy as np,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; F.lens('tour'); F.size(3840,2160)
from scipy.optimize import least_squares
o=[((66.21,-5.73,54.06),2231,925),((66.21,-5.73,47.02),2287,1950),((66.21,-2.15,54.06),1973,748),((66.21,-2.15,47.02),1984,None),((66.21,1.55,54.06),1562,425),((66.21,1.55,47.02),1466,None),((65.65,-9.40,54.60),2478,1000),((65.65,-5.92,54.60),2308,878),((65.65,-5.92,46.81),2378,1955),((64.95,-7.93,47.28),2548,1881),((64.95,-7.93,49.45),2525,1572)]
c0=np.array(F.cam('tour','892')); print('solver',c0.round(3)); P=np.array([a[0] for a in o])
LN=[((65.65,5.32),552,1700),((65.65,5.32),740,700),((65.65,6.03),205,1700),((65.65,6.03),425,800),((65.65,-9.40),2493,1200)]
def lines(p):
    r=[]
    for (X,Y),u,w in LN: q,_=v.project(np.array([[X,Y,47.],[X,Y,54.]]),p); t=(w-q[0,1])/(q[1,1]-q[0,1]); r.append(q[0,0]+t*(q[1,0]-q[0,0])-u)
    return r
def res(p,raw=False):
    q,_=v.project(P,p); r=[]
    for (X,u,w),k in zip(o,q): r+=[k[0]-u, 0 if w is None else k[1]-w]
    r+=lines(p); return np.array(r) if raw else np.concatenate([np.array(r)/4,(p-c0)/np.array([3,3,.6,20,20,.8,1.5])])
print(res(c0,True).round(0)); s=least_squares(res,c0,loss='soft_l1',x_scale=[1,1,1,3,3,1,1]); print(s.x.round(3)); print(res(s.x,True).round(0))
if len(sys.argv)>1: j=json.load(open(S+'chapel4k/poses.json')); j['tour:892']=[float(x) for x in s.x]; json.dump(j,open(S+'chapel4k/poses.json','w'))
