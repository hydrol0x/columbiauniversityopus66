import post as p,numpy as np,sys
# glo.py "SEC u v".. : lamp from the globe only (4.88 over the ground; eye height from pose or EYE)
import os
H=float(os.environ.get('H','4.88'))
for a in sys.argv[1:]:
    t=a.split(); s=int(t[0]); q,d=p.ray(s,float(t[1]),float(t[2])); h=np.hypot(*d[:2]); D=10
    for _ in range(40): X=q[:2]+d[:2]/h*D; z=p.gz(*X)+H; D=.5*D+.5*max(1,(z-q[2])/(d[2]/h))
    print(a,np.round(X,1),'D %.1f'%D)
