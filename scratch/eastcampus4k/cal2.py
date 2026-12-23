import json,numpy as np
from scipy.optimize import least_squares
import proj
from proj import px,PT
C=json.load(open('cams.json')); c0=np.array(C['1114'])
def back(u,v): return px(c0,(265.9,48-u/26,105.5-v/26))[0]
rows=[((75,184),(1748,180)),((75,882),(1747,872)),((75,741),(1747,734)),((75,467),(1747,456.5)),((75,325),(1747,317))]     # sills left and right
pts=[(back(*a),back(*b)) for a,b in rows]
def ppx(c,X):
    F=1080/np.tan(np.radians(c[5])/2); q=(np.atleast_2d(np.array(X,float))-c[:3])@proj.basis(*c[3:5],c[6]).T; return q[:,:2]/q[:,2:]*F+[1920,1080]
sig=np.array([1.5,1.5,.3,2,2,.4,1])
def res(q):
    c=c0+q[:7]; r=list(q[:7]/sig)
    for n,v in dict(SW=(3001,57),NW=(1674.4,332.8),HS=(3128,749.5)).items(): r+=list(ppx(c,PT[n])[0]-np.array(v))
    for k,(a,b) in enumerate(pts):
        z=q[7+k]
        for m in (a,b):   # row at height z: vertical error of the point along the wall
            y=q[7+len(pts)+2*k+(m is b)]; r+=list(ppx(c,(265.9,y,z))[0]-m)
        # columns share y
    n=7+len(pts); L=q[n::2]; Rr=q[n+1::2]; r+=list((L-L.mean())*18)+list((Rr-Rr.mean())*18); return np.array(r)
q0=np.concatenate([np.zeros(7),[105.5-(a[1]+b[1])/52 for a,b in rows],np.ravel([[48-a[0]/26,48-b[0]/26] for a,b in rows])])
s=least_squares(res,q0); print('d',s.x[:7].round(3)); print('sills',s.x[7:12].round(2)); r=res(s.x); print(np.abs(r).max(),r[7:13].round(2)); c=c0+s.x[:7]; print(c.round(3)); C['1114']=c.tolist(); json.dump(C,open('cams.json','w'))
