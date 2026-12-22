import numpy as np, tr; from scipy.optimize import least_squares
# vertical axis pixels (u,v) and torus tangents (u at v) per view
ax={'tour:198':(2201,960),'tour:200':(2036,960),'tour:202':(2167,1110),'tour:206':(1558,930)}
ed={'tour:198':[(1907,1193,-1)],'tour:200':[(2374,1230,1)],'tour:202':[(1770,1420,-1),(2582,1420,1)],'tour:206':[(805,1490,-1),(2213,1470,1)]}
def hd(q,u,v): o,d=tr.ray(q,u,v); return o,np.arctan2(d[1],d[0])
def f(p,all=False):
    x,y,r=p; R=[]
    for q,(u,v) in ax.items(): o,a=hd(q,u,v); b=np.arctan2(y-o[1],x-o[0]); R.append(np.hypot(x-o[0],y-o[1])*np.sin(b-a))
    for q,L in ed.items():
        for u,v,s in L: o,a=hd(q,u,v); b=np.arctan2(y-o[1],x-o[0]); D=np.hypot(x-o[0],y-o[1]); R.append(D*np.sin(b-a)*s-r)   # right edge: heading smaller than centre
    return np.array(R)
s=least_squares(f,[-23.5,-71,2.6]); print(s.x,np.round(s.fun,3))
for y in (-70.9,-71.25): 
    s=least_squares(lambda p:f([p[0],y,p[1]]),[-23.5,2.6]); print(y,s.x,np.round(s.fun,3))
