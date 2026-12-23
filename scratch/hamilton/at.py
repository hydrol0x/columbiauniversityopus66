import json,numpy as np,sys
from ba import basis,F
C={int(k):np.array(v) for k,v in json.load(open('ba.json'))['cams'].items()}
def at(f,u,v,Y):
    c=C[f]; r=basis(*c[3:]).T@np.array([(u-320)/F,(v-180)/F,1]); t=(Y-c[1])/r[1]; p=c[:3]+t*r; return p[0]-86.3,p[2]
