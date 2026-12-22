import sys,numpy as np,math; import lensfit as L; v=L.v; D,ss=L.D,L.ss; np.set_printoptions(precision=3,suppress=True,linewidth=200)
for s in ss:
    P=D[f'P{s}'].astype(float); u=D[f'u{s}'].astype(float); c=D[f'c{s}']; f0=v.focal(c[5]); best=None
    for k in (0,-.08,-.2,-.3):
        t,r=L.fit(P,u,np.array([*c[:5],c[6]]),np.array([f0*(1-k/3),k,0,0,0,0,0]),[6,7],40)
        if best is None or (r<3).sum()>best[1]: best=(t,(r<3).sum(),np.median(r),len(r))
    t=best[0]; print(s,'fov %.1f k1 %.3f'%(2*math.degrees(math.atan(180/t[6])),t[7]),'inl %d of %d med %.2f'%(best[1],best[3],best[2]),'pos',t[:3].round(1),'yaw %.0f'%t[3])
