import struct,numpy as np
d=open('/home/user/columbiauniversityopus66/assets/world/ground.bin','rb').read(); n,=struct.unpack_from('<i',d,0); o=4; G={}
for _ in range(n):
    k=d[o]; o+=1; nm=d[o:o+k].decode(); o+=k; t,=struct.unpack_from('<i',d,o); o+=4; G[nm]=np.frombuffer(d,np.float32,t*9,o).reshape(-1,3,3); o+=t*36
def at(x,y):
    r=[]
    for nm,T in G.items():
        a,b,c=T[:,0],T[:,1],T[:,2]; A=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); A=np.where(abs(A)<1e-9,1e-9,A)
        u=((b[:,0]-x)*(c[:,1]-y)-(b[:,1]-y)*(c[:,0]-x))/A; v=((c[:,0]-x)*(a[:,1]-y)-(c[:,1]-y)*(a[:,0]-x))/A; w=1-u-v; m=(u>=0)&(v>=0)&(w>=0)
        if m.any(): r.append(nm)
    return ','.join(sorted(set(r))) or '-'
