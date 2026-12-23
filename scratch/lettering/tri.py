import json,numpy as np
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/refvid/tour.poses.json'))
def ray(s,px,py):
    x,y,z,yaw,pit,fov,rol=P[str(s)]; f=1080/np.tan(np.radians(fov/2)); a,b,r=map(np.radians,(yaw,pit,rol))
    F=np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)]); R=np.array([np.sin(a),-np.cos(a),0]); U=np.cross(R,F)
    u,v=(px-1920)/f,(1080-py)/f; u,v=u*np.cos(r)-v*np.sin(r),u*np.sin(r)+v*np.cos(r)
    d=F+u*R+v*U; return np.array([x,y,z]),d/np.linalg.norm(d)
def meet(L):
    A=np.zeros((3,3));b=np.zeros(3)
    for o,d in L: Q=np.eye(3)-np.outer(d,d);A+=Q;b+=Q@o
    p=np.linalg.solve(A,b); return p.round(2),[round(float(np.linalg.norm((np.eye(3)-np.outer(d,d))@(p-o))),3) for o,d in L]
def on(z,o,d): t=(z-o[2])/d[2]; return (o+t*d).round(2)
