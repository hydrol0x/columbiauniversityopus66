import math,numpy as np
def basis(y,p,r):
    a,b,c=map(math.radians,(y,p,r)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(c)+np.array([math.sin(a),-math.cos(a),0])*math.sin(c); R=np.cross(f,u0); R/=np.linalg.norm(R); return np.stack([R,-np.cross(R,f),f]) if False else np.stack([R,np.cross(f,R),f])
zo=[41.47+.73,44.46+.73,47.42+.86,50.29+.98,53.29+.98,56.31+.98,59.56+.96,62.66+.91,68.0]; zn=[41.56,44.56,47.69,50.73,53.74,56.72,59.78,62.90,67.2]
