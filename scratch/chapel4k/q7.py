from fit import *
import sys
q=sys.argv[1]; ax,val=int(sys.argv[2]),float(sys.argv[3])
for a in sys.argv[4:]: x,y=map(float,a.split(',')); p=on(q,(x,y),ax,val); print(a,'u',round(8.80-p[1],3),'x',round(p[0],3),'y',round(p[1],3),'z',round(p[2],3))
