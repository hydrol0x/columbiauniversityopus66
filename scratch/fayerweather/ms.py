# ms.py A|B plane(x/y) val  u,v ... : pixels to metres
import sys,json,numpy as np; from bun import back
d=json.load(open('bun.json')); im=sys.argv[1]; pl=sys.argv[2]; val=d['g'][sys.argv[3]] if sys.argv[3] in d['g'] else float(sys.argv[3])
for a in sys.argv[4:]:
    u,v=map(float,a.split(',')); print(a,back(np.array(d[im]),im,(u,v),pl,val).round(2))
