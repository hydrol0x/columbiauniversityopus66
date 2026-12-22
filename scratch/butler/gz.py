import struct,numpy as np,sys
d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad09eb5e50d2a1910/assets/world/ground.bin','rb').read(); p=0
n=struct.unpack_from('<i',d,p)[0]; p+=4; G={}
for _ in range(n):
    k=d[p]; nm=d[p+1:p+1+k].decode(); p+=1+k; t=struct.unpack_from('<i',d,p)[0]; p+=4; G[nm]=np.frombuffer(d,'<f4',t*9,p).reshape(-1,3,3); p+=t*36
def gz(x,y):
    r=[]
    for nm,T in G.items():
        a,b,c=T[:,0],T[:,1],T[:,2]; D=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]); 
        with np.errstate(all='ignore'): u=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/D; v=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/D
        for i in np.where((u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0001))[0]: r.append((nm,round(float(u[i]*a[i,2]+v[i]*b[i,2]+(1-u[i]-v[i])*c[i,2]),3)))
    return r
if __name__=='__main__':
    for y in (-110,-118,-130,-160,-190,-196,-199,-201,-203,-206,-209.5): print(y,[gz(x,y) for x in (-35,-15,-.4,15,30,43)])
