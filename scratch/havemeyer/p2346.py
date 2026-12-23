from pnp import *
n=float('nan'); t=1/3.
W=lambda y,z,u,v,x=-117.77:(x,y,z,u*t if u==u else n,v*t if v==v else n); S=lambda x,z,u,v,y=73.95:(x,y,z,u*t if u==u else n,v*t if v==v else n); M=lambda y,z,u,v:(-117.36,y,z,u*t if u==u else n,v*t if v==v else n)
xw=-117.77
pts=[W(73.95,64.2,874,290,xw-.2),W(73.95,55,882,n),W(98.64,60,603,n),W(98.64,64.2,602,323,xw-.2),W(86.0,57.17,718,433),W(86.0,53.7,718,492),W(86-7.0+.75,57.17,783,422),W(86+7,57.17,650,447),
 S(xw+3.9,57.17,903,420),S(xw+8.8,57.17,955,428),S(xw+13.7,57.17,998,443),S(xw+3.9,62.27,903,335),S(xw+8.8,62.27,955,350),S(xw+13.7,62.27,998,365),
 M(60.05,53.42+3.27,1082,365),M(60.05,53.3,1082,433),M(55.73,53.42+3.27,1168,345),M(55.73,53.3,1168,420),M(60.05,58.76+2.89,1082,260),M(60.05,58.6,1082,320),M(63.35,55,1042,n),M(23.43,53.42+3.27,n,n)]
pts=[p for p in pts if p[3]==p[3] or p[4]==p[4]]
best=None
import io,contextlib
for x0 in (-150,-165,-175):
  for y0 in (40,20,0):
    d=np.array([x0,y0,42,40,8,55.5,0.]); 
    with contextlib.redirect_stdout(io.StringIO()) as f: d=fit(2346,pts,d,save=False)
    r=cam.project([p[:3] for p in pts],d)-und(np.array([[p[3] if p[3]==p[3] else 320,p[4] if p[4]==p[4] else 100] for p in pts])); m=np.array([[p[3]==p[3],p[4]==p[4]] for p in pts]); e=np.abs(r[m]).mean()
    if best is None or e<best[0]: best=(e,d)
print(best[0]); fit(2346,pts,best[1])
