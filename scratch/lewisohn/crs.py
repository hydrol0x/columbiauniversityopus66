from cam import *
from scipy.optimize import least_squares
def fit(lines,x0=300,s=2.8,known={'J1':44.12,'J3':42.35},gslope=0.006):
    names=[k for k in lines if k not in known]
    pts=[(k,300+u/s-0,v/s) for k,L in lines.items() for u,v in L]
    # wall x=0 plane, camera at x=-D, y=0, looking north(+y) yaw 90; wall on the right
    def res(q):
        D,zc,yaw,pit,roll=q[:5]; Z=dict(known); Z.update(zip(names,q[5:]))
        c=[-D,0,zc,yaw,pit,55.5,roll]; r=[]
        for k,u,v in pts:
            d=ray(u,v,c); t=D/d[0]; y=d[1]*t; z=zc+d[2]*t; zz=Z[k]+(gslope*(y-6) if k=='G' else 0)
            # pixel error: reproject same y with z target
            p=project([(0,y,zz)],c)[0]; r.append(p[1]-v)
        return np.array(r+[(roll)/1.5*1.0,(zc-Z['G']-1.4)*.5])
    b=least_squares(res,[2.5,42.2,88,6,0]+[{'J2':43.2,'J4':41.4,'J5':40.9,'G':40.7}[n] for n in names],loss='soft_l1')
    J=b.jac; cov=np.linalg.pinv(J.T@J); sd=np.sqrt(np.diag(cov))
    print('D %.2f zc %.2f yaw %.1f pitch %.1f roll %.1f'%tuple(b.x[:5]),{n:(round(float(v),2),round(float(e),2)) for n,v,e in zip(names,b.x[5:],sd[5:])},'rms %.2f'%np.sqrt((res(b.x)**2).mean()))
fit({'J1':[(440,222),(600,88),(255,383)],'J2':[(620,258),(950,72),(260,460),(435,362)],'J3':[(625,467),(950,392),(300,550)],'J4':[(200,648),(440,682),(950,740)],'J5':[(200,712),(435,782),(950,970)],'G':[(430,835),(610,925)]})
fit({'J1':[(383,330),(878,20)],'J2':[(458,432),(952,262)],'J3':[(398,603),(952,585)],'J4':[(398,775),(952,950)],'G':[(378,826),(748,1005)]})
