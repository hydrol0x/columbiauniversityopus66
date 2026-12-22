import numpy as np
from scipy.optimize import least_squares
P=[(-51.29,-187.67,207),(-51.28,-174.83,363),(-51.2,-162.31,377.5),(-0.5,-15,498)]
def r(v):
    X,Y,yaw=v; out=[]
    for x,y,u in P:
        th=np.degrees(np.arctan2(y-Y,x-X)); out.append(((yaw-th)+0-np.degrees(np.arctan((u-320)/342.))))
    return out
for s in ((-48.6,-192,103),(-50,-195,100),(-47,-191,105)):
    q=least_squares(r,s); print(np.round(q.x,2),np.round(q.fun,2))
X,Y,yaw=q.x; eye=1.6; pitch=-2
f=342
def gnd(u,v,z=0.0):   # z height above ground
    p=np.radians(pitch); a=np.radians(yaw); F=np.array([np.cos(p)*np.cos(a),np.cos(p)*np.sin(a),np.sin(p)]); R=np.array([np.sin(a),-np.cos(a),0]); U=np.cross(R,F); d=F+R*(u-320)/f+U*(180-v)/f; t=(z-eye)/d[2]; return X+d[0]*t,Y+d[1]*t
for n,u,v,z in (('near block SW top',40,198,1.2),('near block SE top',330,190,1.2),('SE foot',335,355,0),('SW foot',55,350,0),('far hedge E end top',185,145,1.2),('near N corner right',392,170,1.2)): print(n,np.round(gnd(u,v,z),2))
