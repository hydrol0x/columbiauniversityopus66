# tb.py "q U V [q U V ...]" ... : crossing of the bearings in plan (least squares), with the miss
import sys
from gp import *
for a in sys.argv[1:]:
    t=a.split(); A=[];b=[]
    for i in range(0,len(t),3):
        q,U,V=t[i],float(t[i+1]),float(t[i+2]); o,d=ray(q,U,V); n=np.array([-d[1],d[0]])/math.hypot(d[0],d[1]); A.append(n); b.append(n@np.array(o[:2]))
    A,b=np.array(A),np.array(b); x,*_=np.linalg.lstsq(A,b,rcond=None); print(a,'=>',np.round(x,2),'miss',np.round(A@x-b,2))
