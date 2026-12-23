import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/trees'); from tri2 import *
from scipy.optimize import least_squares
f=v.focal(55.5); print('f',f)
hx,hy=54.6,-136.8
JJ=float(sys.argv[1])
pts=[((39.6,-210.0),191,1),((55.0,JJ),403,1),((hx,hy),270.5,1)]
import math
def u(p,q): a=q[2]; dx,dy=p[0]-q[0],p[1]-q[1]; r=dx*math.sin(a)-dy*math.cos(a); d=dx*math.cos(a)+dy*math.sin(a); return 320+f*r/d
def res(q): return [ (u(p,q)-w)*k for p,w,k in pts]+[(u((q[0],q[1]+1e5),q)-255)*1.5]
import math
s=least_squares(res,[46,-251,math.radians(79)]); q=s.x; print(q[:2],math.degrees(q[2]),[round(float(r),1) for r in s.fun])
import campus_layout as C
for t in C.TREES:
    d=(t[0]-q[0])*math.cos(q[2])+(t[1]-q[1])*math.sin(q[2])
    if 3<d<70 and 0<u(t,q)<640: print(t,'u=%.0f d=%.0f  oldpose %s'%(u(t,q),d,proj(1670,t[0],t[1])))
def line(U): a=q[2]-math.atan((U-320)/f); return a
for n,U in (('thin',219),('big',385),('multi',362)):
    a=line(U); print(n,[(round(q[0]+k*math.cos(a),1),round(q[1]+k*math.sin(a),1)) for k in range(10,60,5)])
