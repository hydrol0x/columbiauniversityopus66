from pnp import *
import json,pnp; pnp.WZ=8; pnp.ZC=42
WT,SPL=float(sys.argv[1]),float(sys.argv[2])
P1,XR=-138.92,-78.76
def g(k,u0,v0): return lambda x,y:(u0+x/k, v0+y/k)
def pts(m,edge,door,L=()):
    P=[]
    for z,(x,y) in zip((47.46,47.16,46.65,46.37,45.83,45.34),edge):
        u,v=m(x,y); P.append(((XR,P1,z),u,v))
    for X,(x,y) in zip((-81.805-1.05,-81.805+1.05),door): u,v=m(x,y); P.append(((X,P1-.055,45.46),u,v))
    for X,(x,y) in L: u,v=m(x,y); P.append((X,u,v))
    return P
# lid of the ledge on the south wall right of the podium: front edge of the nose at y=-137.35?, z 47.55; arch window of the brick: crown of the outer edge
m26=g(1.1,1900,500); m24=g(1.05,1900,700)
P26=pts(m26,[(1483,884),(1503,943),(1535,1032),(1556,1102),(1606,1213),(1637,1325)],[(735,1256),(1215,1273)])
P26+=[((-76.3+r,-137.07,z),*m26(x,y)) for r,z,x,y in ((0,52.27+1.02+SPL,1332,214),)]
WT_=WT; P26+=[((-79.76-.62,-138.17-.62,47.80),None,None)][:0]
c26=solve('tour:1926',P26)
P24=pts(m24,[(1542,1022),(1565,1080),(1610,1180),(1643,1242),(1712,1357)],[])
P24+=[((X,-137.155,54.67),*m24(x,y)) for X,x,y in ((-76.3-1.06,1150,287),(-76.3+1.06,1410,300))]
P24+=[((-76.3,-137.07,52.27+1.02+SPL),*m24(1320,370))]
m2=g(.95,0,300)
P24+=[((-94.09,P1,z),*m2(x,y)) for z,x,y in ((47.46,240,1190),(47.16,210,1243),(46.65,150,1333),(46.37,118,1388),(45.83,45,1500))]
P24+=[((-91.045+e,P1-.055,45.46),*m2(x,y)) for e,x,y in ((-1.05,445,1598),(1.05,920,1625))]
P24+=[((X,-137.155,54.67),*m2(x,y)) for X,x,y in ((-96.5-1.06,410,513),(-96.5+1.06,665,523),(-100.8+1.06,152,500))]
P24+=[((-96.5,-137.07,52.27+1.02+SPL),*m2(475,582))]
P24+=[((-94.75,-139.93,60.25),990,238.5),((-78.08,-139.93,60.25),2781,352)]
c24=solve('tour:1924',P24)

from scipy.optimize import least_squares
def free(q,pts,x0,fz,h=None):
    film.view(q); film.size(3840,2160)
    def full(p): return [p[0],p[1],p[2],p[3],p[4],p[6] if fz else x0[5],p[5]]
    def res(p):
        uv,d=film.v.project(np.array([a[0] for a in pts],float),full(p)); uv=np.asarray(uv); return np.r_[(uv-np.array([[a[1],a[2]] for a in pts])).ravel(),(p[2]-42)*5]
    s=least_squares(res,[*x0[:5],x0[6],x0[5]],loss='soft_l1',f_scale=10,x_scale=[1,1,1,20,20,20,20]); r=res(s.x); print('rms',np.sqrt((r**2).mean()).round(1),[round(float(v),3) for v in full(s.x)]); print(r[:-1].reshape(-1,2).round(0).tolist()); return full(s.x)
P=P24[:5]+P24[8:]+[]
print(len(P24)); P=[p for p in P24 if abs(p[0][2]-54.67)>.01]
free('tour:1924',P,c24,False); c=free('tour:1924',P,c24,True)
P2=[p for p in P if p[0][2]<53]; print('podium only'); free('tour:1924',P2,c24,False); free('tour:1924',P2,c24,True)
