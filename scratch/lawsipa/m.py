# measuring in the refined cameras. Points are display pixels of a full frame shown 2576 wide (scale 3840/2576) unless k given
import json,math,numpy as np
W='/tmp/claude-0/s/948675706019/scratchpad/lawsipa/'; P=json.load(open(W+'tour.poses.json')); F=1080/math.tan(math.radians(55.5)/2); SC=3840/2576
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def ray(s,u,v,k=SC): c=P[str(s)]; d=np.array([(u*k-1920)/F,(v*k-1080)/F,1])@basis(c[3],c[4],c[6]); return np.array(c[:3]),d/np.linalg.norm(d)
def M(*a,k=SC):
    A=np.zeros((3,3)); b=np.zeros(3); R=[ray(s,u,v,k) for s,u,v in a]
    for p,d in R: Q=np.eye(3)-np.outer(d,d); A+=Q; b+=Q@p
    X=np.linalg.solve(A,b); return np.round(X,2),[round(float(np.linalg.norm(np.cross(X-p,d))),3) for p,d in R]
def on(s,u,v,ax,val,k=SC): p,d=ray(s,u,v,k); i='xyz'.index(ax); return np.round(p+d*(val-p[i])/d[i],2)
def px(s,X,k=SC): c=P[str(s)]; q=(np.array(X,float)-c[:3])@basis(c[3],c[4],c[6]).T; return np.round((q[:2]/q[2]*F+[1920,1080])/k,1)
