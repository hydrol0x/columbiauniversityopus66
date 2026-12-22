import numpy as np
from scipy.optimize import least_squares
c=lambda x,y:(x/.62+950,y/.62+1100); z1=lambda x,y:(x/1.6+1080,y/1.6+1850); z2=lambda x,y:(x/1.6+1680,y/1.6+1900); z3=lambda x,y:(x/1.1+1700,y/1.1+1200)
P=[]
def add(X,Y,Z,u,v,w=1): P.append((X,Y,Z,u,v,w))
add(-29.75,-17.3,None,1135,None); add(29.92,-17.3,None,c(1807,0)[0],None)
add(-17.09,-30.0,None,c(399,0)[0],None); add(17.32,-30.1,None,c(1530,0)[0],None)
add(-14.6,-30.76,None,1733.6,None); add(14.04,-30.78,None,3275.5,None)
add(-10.22,-17.1,None,1700+382/1.1,None); add(10.18,-17.1,None,1700+1392/1.1,None)
add(-17.45,-9.78,None,1700+85/1.1,None); add(17.27,-9.8,None,1700+1684/1.1,None)
H={}
# levels seen on two planes: same Z, unknown ('a','b','c'); left side points with X known (yaw matters)
add(-28,-17.3,67.46,None,1947,2); add(-16.9,-30.0,67.46,None,c(0,428)[1],2)
add(-28,-17.3,'s',None,z1(0,453)[1],2); add(-16.8,-29.9,'s',None,z1(0,243)[1],2)
add(-28,-17.3,'c',None,z1(0,620)[1],2); add(-16.8,-29.9,'c',None,z1(0,437)[1],2)
add(28,-17.3,67.46,None,c(0,533)[1],2); add(16.9,-30.0,67.46,None,c(0,438)[1],2)
add(28,-17.3,'s',None,c(0,653)[1],2); add(17,-29.9,'s',None,c(0,571)[1],2)
add(-9.8,-17.1,77.11,None,z3(0,322)[1]); add(9.8,-17.1,77.11,None,z3(0,336)[1]); add(-17.,-9.8,77.11,None,z3(0,430)[1]); add(17.,-9.8,77.11,None,z3(0,443)[1])
K=['s','c']
def model(p,X,Y,Z):
    cx,cy,f,d,xc,zc,yaw,ps,pc=p; dy=Y-(-30.1-d); Z={'s':ps,'c':pc}.get(Z,Z)
    x=(X if X is not None else 0)-xc; ca,sa=np.cos(yaw),np.sin(yaw); xr=x*ca-dy*sa; yr=x*sa+dy*ca
    return cx+f*xr/yr, cy-f*((Z if Z is not None else 0)-zc)/yr
def res(p):
    r=[]
    for X,Y,Z,u,v,w in P:
        U,V=model(p,X,Y,Z)
        if u is not None: r.append((U-u)*w)
        if v is not None: r.append((V-v)*w)
    r.append((p[5]-45.5)*4)
    return r
s=least_squares(res,[2500,2938,4285,80.8,0,45.2,0,63,60],x_scale=[100,100,100,1,1,1,.01,1,1])
def inv(u,v,Y,p=s.x):
    cx,cy,f,d,xc,zc,yaw=p[:7]; a=(u-cx)/f; dy=Y+30.1+d; ca,sa=np.cos(yaw),np.sin(yaw)
    x=dy*(a*ca+sa)/(ca-a*sa); yr=x*sa+dy*ca; return round(float(x+xc),3), round(float(zc-(v-cy)*yr/f),3)
if __name__=='__main__':
    print(np.round(s.x,3)); 
    for q in P: U,V=model(s.x,*q[:3]); print(q[:3],q[3] and round(U-q[3],1),q[4] and round(V-q[4],1))
