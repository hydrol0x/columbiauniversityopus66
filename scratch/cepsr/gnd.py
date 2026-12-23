import struct,numpy as np,sys
d=open('assets/world/ground.bin','rb').read(); p=0; n,=struct.unpack_from('<i',d,p); p+=4; G={}
for k in range(n):
    L=d[p]; p+=1; nm=d[p:p+L].decode(); p+=L; t,=struct.unpack_from('<i',d,p); p+=4; G[nm]=np.frombuffer(d,'<f4',t*9,p).reshape(-1,3,3); p+=t*36
def at(x,y):
    r=[]
    for nm,T in G.items():
        if not len(T): continue
        a,b,c=T[:,0,:2],T[:,1,:2],T[:,2,:2]; q=np.array([x,y])
        f=lambda u,v:(v[:,0]-u[:,0])*(q[1]-u[:,1])-(v[:,1]-u[:,1])*(q[0]-u[:,0])
        s1,s2,s3=f(a,b),f(b,c),f(c,a); m=((s1>=0)&(s2>=0)&(s3>=0))|((s1<=0)&(s2<=0)&(s3<=0))
        for i in np.where(m)[0]: r.append('%s@%.2f'%(nm[:9],T[i,:,2].mean()))
    return '+'.join(r) or '-'
