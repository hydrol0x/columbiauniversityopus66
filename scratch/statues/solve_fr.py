from al import *
rec=pycolmap.Reconstruction('fr_sfm/0'); C=cams(rec); K1,K2,F=-.08,.01,180/math.tan(math.radians(55.5/2))
def ray(n,u,v):
    d=np.array([(u-320)/F,(v-180)/F]); q=d.copy()
    for _ in range(12): r2=(q**2).sum(); q=d/(1+K1*r2+K2*r2*r2)
    R,c=C[n]; r=R.T@np.array([q[0],q[1],1]); return c,r/np.linalg.norm(r)
def tri(obs):
    A=np.zeros((3,3)); b=np.zeros(3)
    for o in obs: c,r=ray(*o); M=np.eye(3)-np.outer(r,r); A+=M; b+=M@c
    x=np.linalg.solve(A,b); e=[]
    for n,u,v in obs:
        R,c=C[n]; q=R@(x-c); p=q[:2]/q[2]; r2=(p**2).sum(); p=p*(1+K1*r2+K2*r2*r2)*F+[320,180]; e.append(np.hypot(*(p-[u,v])))
    return x,np.round(e,2)
if __name__=='__main__':
    earl=tri([(13096,301.2,145),(13156,313.8,125.8),(13216,410.7,95.8),(13036,157.2,132.5)]); base=tri([(12797,377.5,237),(12857,413.3,225.8)]); top=tri([(12797,373.3,3),(12857,411.7,3)]) ; print(earl,base)
    np.savez('fr_pts.npz',earl=earl[0],base=base[0])
