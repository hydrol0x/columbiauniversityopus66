# at_y.py Y "view U V" ... : x where the bearing meets y = Y
import sys
from gp import *
Y=float(sys.argv[1])
for a in sys.argv[2:]:
    q,U,V=a.split(); o,d=ray(q,float(U),float(V)); t=(Y-o[1])/d[1]; p=o+d*t; print('%-24s x %.2f z %.2f t>0 %s cam %.1f %.1f %.1f'%(a,p[0],p[2],t>0,*o))
