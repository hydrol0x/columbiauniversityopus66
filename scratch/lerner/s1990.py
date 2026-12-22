from pnp import *
save(1968,[-92.17,-181.91,41.1,-96.47,12.91,-1.15])
k=1280/1500; YG=-196.30; YN=-195.95; XB=-69.75; XE=-54.42; pw=(99.30-69.75)/17
bx=[-124,-118.3,-110,-99.3,-95,-85,-70,0]; bz=[38.08,38.12,38.32,38.70,39.02,39.72,40.2,40.2]; base=lambda x:float(np.interp(x,bx,bz))
P0=[((XB,YN,55.79),(463,107)),((XE,YN,55.79),(393,232))]
rl=((-70.,-195.2,41.12),(-85.,-195.2,40.64)); top=((XB,YG,55.12),(XB-9*pw,YG,55.12-.9*pw))
L0=[(*V(XB,YN),(437,467)),(*V(XE,YN),(378,440)),(*top,(500,60)),(*top,(540,5))]+[(*rl,(q[0],q[1])) for q in ((750,538),(875,563),(1060,598),(640,518))]
jx=[(632,1300),(690,1300),(765,1300),(840,1300),(935,1300),(1075,1300),(1290,1300)]
best=None
for s in range(5,14):
  L=L0+[(*V(XB-(i+s)*pw,YG),(x*k,(yy-843)*k)) for i,(x,yy) in enumerate(jx)]
  for g in ([-88,-190.5,41.2,-20,8,0],[-84,-190.5,41.3,-10,8,0]):
    def zc(c): return base(c[0])
    P=np.array([p for p,_ in P0],float); uv=np.array([q for _,q in P0],float)
    def res(c):
        r=list((proj(P,c)-uv).ravel())
        for A,B,q in L:
            a,b=proj([A,B],c); d=b-a; n=np.array([-d[1],d[0]])/np.linalg.norm(d); r.append(float(np.dot(np.array(q)-a,n)))
        return list(np.arctan(np.array(r)/25)*25)+[(c[2]-base(c[0])-1.62)*20,c[5]]
    for dx in (-3,0,3):
        g0=np.array(g,float); g0[0]+=dx; q=least_squares(res,g0,x_scale=[1,1,.3,1,1,1])
        if best is None or q.cost<best[0]: best=(q.cost,s,q.x,res(q.x))
print(best[0],best[1],np.round(best[2],2),np.round(best[3],1)); save(1990,best[2])
