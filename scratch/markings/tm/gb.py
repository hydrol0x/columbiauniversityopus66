import struct,subprocess
import numpy as np
def load(b):
    n=struct.unpack_from('<i',b,0)[0]; p=4; out={}
    for k in range(n):
        L=b[p]; p+=1; nm=b[p:p+L].decode(); p+=L; t=struct.unpack_from('<i',b,p)[0]; p+=4; out[nm]=np.frombuffer(b,np.float32,t*9,p).reshape(t,3,3); p+=t*36
    return out
def area(t): u=t[:,1,:2]-t[:,0,:2]; v=t[:,2,:2]-t[:,0,:2]; return .5*np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])
