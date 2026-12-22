# list solved views of all films that contain a point, by px per metre (no visibility test)
import sys,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S)
import film as f
v=f.v
P=np.array([[float(q) for q in sys.argv[1:4]]])
for fl in sys.argv[4].split(','):
    f.lens(fl); f.size(3840,2160); p=f.poses(fl); r=[]
    for s,c in p.items():
        uv,d=v.project(P,c); u,w=uv[0]
        if d[0]>.5 and 0<u<3840 and 0<w<2160: r.append((v.focal(c[5])/np.linalg.norm(P[0]-np.array(c[:3])),int(s),int(u),int(w),round(c[0]),round(c[1]),round(c[2])))
    r.sort(reverse=True); print(fl,len(r)); [print('  %4.0f px/m  s %d  at %d %d  cam %s'%(a[0],a[1],a[2],a[3],a[4:])) for a in r[:int(sys.argv[5])]]
