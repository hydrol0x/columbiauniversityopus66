import numpy as np
from scipy.optimize import least_squares
from cam import basis
n=float('nan'); U0=1740.
def proj(P,p):
    q=(np.atleast_2d(np.array(P,float))-p[:3])@basis(p[3],p[4],p[5]).T
    return np.stack([q[:,0]/q[:,2]*p[6]+U0,q[:,1]/q[:,2]*p[6]+p[7]],1)
S=lambda a,b:(206.7+a*.72941,914.8+b*.72941)
PT=[]
def add(x,y,z,a,b,w=1): u,v=S(a,b); PT.append((x,y,z,u,v,w))
add(-98.8,-62.6,66.9,484,150); add(-118.7,-62.6,66.9,344,187); add(-98.8,-15.8,66.9,1184,243)
add(-100.,-61.4,60,484,275,1); add(-86.53,.47,79.5,1486,101); add(-108.76,-26,71.5,960,172,.3)
add(-105,-51,72.2,636,95,.5); add(-105,-27,72.2,1003,154,.5)
def zat(x,y,v,p):
    lo,hi=0,150
    for _ in range(45):
        m=(lo+hi)/2
        if proj((x,y,m),p)[0,1]>v: lo=m
        else: hi=m
    return (lo+hi)/2
def res(p,full=False):
    r=[]
    for k,(x,y,z,u,v,w) in enumerate(PT):
        q=proj((x,y,z),p)[0]; r+= [(q[0]-u)*w]+([(q[1]-v)*w] if k!=3 else [0])
    if full: return np.array(r)
    return np.array(r+[p[5]*2,p[4]*1.,(p[2]-43.6)*2])
def onx(u,v,x,p):
    r=np.array([(u-U0)/p[6],(v-p[7])/p[6],1.])@basis(p[3],p[4],p[5]); t=(x-p[0])/r[0]; q=p[:3]+r*t; return round(float(q[1]),2),round(float(q[2]),2)
def ony(u,v,y,p):
    r=np.array([(u-U0)/p[6],(v-p[7])/p[6],1.])@basis(p[3],p[4],p[5]); t=(y-p[1])/r[1]; q=p[:3]+r*t; return round(float(q[0]),2),round(float(q[2]),2)
if __name__=='__main__':
    best=None
    for x0,y0,yaw in ((0,-120,130),(-20,-140,120),(10,-110,140),(-10,-170,110)):
        s=least_squares(res,[x0,y0,43.6,yaw,3,0,3500,1200],loss='soft_l1',f_scale=2.,x_scale=[10,10,2,5,2,1,300,100]); 
        if best is None or s.cost<best.cost: best=s
        print(np.round(s.x,2),round(s.cost,2))
    np.save('ph2.npy',best.x); print(np.round(res(best.x,True).reshape(-1,2),1))
