import cv2,numpy as np,math,json
W,H=640,360; F=H/2/math.tan(math.radians(55.5)/2)
def pnp(P,U,x0,y0,z):
    P=np.array(P,float); U=np.array([(a/z+x0-W/2,b/z+y0-H/2) for a,b in U]); K=np.array([[F,0,0],[0,F,0],[0,0,1.]]); c=P.mean(0)
    ok,r,t=cv2.solvePnP(P-c,U,K,None,flags=cv2.SOLVEPNP_SQPNP); ok,r,t=cv2.solvePnP(P-c,U,K,None,r,t,True,cv2.SOLVEPNP_ITERATIVE); R,_=cv2.Rodrigues(r); C=(-R.T@t).ravel()+c
    pr=cv2.projectPoints(P-c,r,t,K,None)[0][:,0]; e=np.linalg.norm(pr-U,axis=1); f=R[2]; yaw=math.degrees(math.atan2(f[1],f[0])); pit=math.degrees(math.asin(f[2])); s0=np.array([f[1],-f[0],0]); s0/=np.linalg.norm(s0); d=np.cross(f,s0); roll=math.degrees(math.atan2(np.dot(R[0],np.cross(s0,f)),np.dot(R[0],s0)))
    return C,yaw,pit,roll,R,e
def cast(sol,u,v,x0,y0,z,axis,val):
    C,_,_,_,R,_=sol; d=np.array([(u/z+x0-W/2)/F,(v/z+y0-H/2)/F,1])@R; return C+d*((val-C[axis])/d[axis])
