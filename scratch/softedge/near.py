"""near.py film:sec u v [r]: ground point under a pixel and the edges around it"""
import sys,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F,math
f,s=F.view(sys.argv[1]); F.size(3840,2160); c=F.cam(f,s); u,v=float(sys.argv[2]),float(sys.argv[3]); r=float(sys.argv[4]) if len(sys.argv)>4 else 1.
print('cam',c)
x,y,z,yaw,pitch,fov,roll=c[:7]
E=np.fromfile(S+'softedge/edges.bin',np.float32).reshape(-1,12)
cy,sy,cp,sp=[g(math.radians(q)) for q in (yaw,pitch) for g in (math.cos,math.sin)]
fw=np.array([cy*cp,sy*cp,sp]); rt=np.array([sy,-cy,0]); up=np.cross(rt,fw); a=math.radians(roll); rt,up=rt*math.cos(a)+up*math.sin(a),up*math.cos(a)-rt*math.sin(a)
fl=1080/math.tan(math.radians(fov)/2); d=fw+rt*(u-1920)/fl-up*(v-1080)/fl
gz=float(sys.argv[5]) if len(sys.argv)>5 else None
o=np.array([x,y,z]); best=None
for k in range(1,4000):
    p=o+d*k*.01
    if gz is None: gz=z-1.6
    if p[2]<=gz: best=p; break
print('point',best,d,fw,up,fl)
if best is not None:
    P=best[:2]; A=E[:,0:2]; B=E[:,2:4]; ab=B-A; t=np.clip(((P-A)*ab).sum(1)/np.maximum((ab**2).sum(1),1e-9),0,1); D=np.hypot(*(A+ab*t[:,None]-P).T)
    for i in np.argsort(D)[:14]:
        if D[i]<r: print(round(float(D[i]),3),[round(float(q),3) for q in E[i][:10]])
