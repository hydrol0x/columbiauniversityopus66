from pnp import *
for c,fov in (([-35.27,37.12,47.09,196.19,8.6,-.66],55.5),([-20.6,43.68,47.07,197.68,7.07,-.18],45.5)):
    B=basis(*c[3:6]); f=H/2/math.tan(math.radians(fov)/2)
    def ray(u,v):
        d=np.array([(u-W/2)/f,(v-H/2)/f]); q=d.copy()
        for _ in range(30): r2=(q**2).sum(); q=d/(1+K1*r2+K2*r2*r2)
        return np.array([q[0],q[1],1])@B
    for n,(x,yb,yt) in dict(L1=(218,872,628),L2=(402,872,628),L3=(955,828,665),big=(645,912,170)).items():
        r=ray(385+x/6,100+yb/6); t=(45.75-c[2])/r[2]; P=np.array(c[:3])+r*t; r2=ray(385+x/6,100+yt/6); t2=np.hypot(*(r[:2]*t))/np.hypot(*r2[:2]); print(n,np.round(P,2),'top z',round(c[2]+r2[2]*t2,2),'dist',round(t,1))
