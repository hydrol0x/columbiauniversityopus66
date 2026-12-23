from ov import *
from scipy.optimize import least_squares
T_=.06
def node(i,R,y=-195.97):
    c=1/np.hypot(1,T_); X0=-97.40+(i-1)*1.743*c; Z0=45+(i-1)*1.743*c*T_; z=(R+T_*(X0+T_*Z0+99.3))/(1+T_*T_); return (X0-T_*(z-Z0),y,z)
R={1:49.995,2:48.764,3:46.274,4:45.042,5:42.607,6:41.418}
lens('kid'); print('lens',v.FOV,v.K1); P=poses('kid'); print({k:np.round(P[k],2).tolist() for k in P if 2600<=int(k)<=2660})
a=1/.6786; b=1/.7308
OB={'2642':[(16,5,510*a,58*a),(16,6,455*a,395*a),(15,5,935*a,262*a),(15,6,905*a,520*a),(14,5,1215*a,395*a),(13,5,1415*a,480*a),(13,6,1405*a,665*a)],
'2646':[(14,6,178*b,322*b),(13,5,850*b,188*b),(13,6,818*b,482*b),(12,5,1235*b,320*b),(12,6,1208*b,592*b),(11,5,1505*b,447*b),(11,6,1497*b,672*b),(10,6,1697*b,727*b)]}
O=json.load(open('ba.json')) if glob.glob('ba.json') else {}
O.setdefault('kid',{})
for k,ob in OB.items():
    X=np.array([node(i,R[j]) for i,j,_,_ in ob]); U=np.array([q[2:] for q in ob]); best=None
    for x0 in (-66,-70,-74,-78):
        for yaw in (-140,-160,-120):
            f=lambda p:np.concatenate([(v.project(X,[p[0],p[1],p[2],p[3],p[4],v.FOV,p[5]])[0]-U).ravel()/6,[p[5]/1.5,(p[2]-41.2)/.8]])
            s=least_squares(f,[x0,-192.5,41.3,yaw,0,0],loss='soft_l1',max_nfev=400)
            if best is None or s.cost<best.cost: best=s
    p=best.x; c=[p[0],p[1],p[2],(p[3]+180)%360-180,p[4],v.FOV,p[5]]; print(k,np.round(c,2),'cost',round(best.cost,1),np.round((v.project(X,c)[0]-U)).tolist()); O['kid'][k]=[float(q) for q in c]
json.dump(O,open('ba.json','w'))
