import cv2,numpy as np,math,sys
from und import *
def ortho(s,yaw,pitch,roll,h,x0,x1,y0,y1,ppm=60):
    """ground-plane view: x forward (m), y left (m) in WORLD axes relative to camera; yaw deg"""
    a,b,r=(math.radians(q) for q in(yaw,pitch,roll));F=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]);u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r);S=np.cross(F,u0);S/=np.linalg.norm(S);B=np.stack([S,-np.cross(S,F),F])
    im=und(s,3);X,Y=np.meshgrid(np.arange(x0,x1,1/ppm),np.arange(y1,y0,-1/ppm));P=np.stack([X,Y,-h*np.ones_like(X)],-1)@B.T;z=P[...,2];u=P[...,0]/z*f+W/2;v=P[...,1]/z*f+H/2;u[z<.2]=-99
    o=cv2.remap(im,(u*3).astype(np.float32),(v*3).astype(np.float32),cv2.INTER_LINEAR,borderValue=(0,0,0));
    for k in np.arange(math.ceil(x0),x1): cv2.line(o,(int((k-x0)*ppm),0),(int((k-x0)*ppm),6),(0,255,255),1);cv2.putText(o,'%d'%k,(int((k-x0)*ppm)+2,12),0,.4,(0,255,255),1)
    for k in np.arange(math.ceil(y0),y1): cv2.line(o,(0,int((y1-k)*ppm)),(6,int((y1-k)*ppm)),(0,255,255),1);cv2.putText(o,'%d'%k,(8,int((y1-k)*ppm)+4),0,.4,(0,255,255),1)
    return o
if __name__=='__main__':
    cv2.imwrite('o192.jpg',ortho(192,132,-1,1.3,1.6,-5,1,-1,4,200))
    cv2.imwrite('o180.jpg',ortho(180,-18,1.2,0,1.6,1.5,7.5,-1.5,3.5,200))
