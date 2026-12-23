# cls.py x0 y0 x1 y1 n : surfaces and heights along a line of the cooked ground
import struct,numpy as np,sys
d=open('assets/world/ground.bin','rb').read(); p=0; n=struct.unpack_from('<i',d,p)[0]; p+=4; T={}
for k in range(n):
    l=d[p]; s=d[p+1:p+1+l].decode(); p+=1+l; t=struct.unpack_from('<i',d,p)[0]; p+=4; T[s]=np.frombuffer(d,np.float32,t*9,p).reshape(-1,3,3); p+=t*36
x0,y0,x1,y1=map(float,sys.argv[1:5]); N=int(sys.argv[5])
for i in range(N+1):
    x=x0+(x1-x0)*i/N; y=y0+(y1-y0)*i/N; o=[]
    for s,A in T.items():
        a,b,c=A[:,0],A[:,1],A[:,2]; D=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); D=np.where(abs(D)<1e-9,1e9,D)
        u=((b[:,0]-x)*(c[:,1]-y)-(b[:,1]-y)*(c[:,0]-x))/D; v=((c[:,0]-x)*(a[:,1]-y)-(c[:,1]-y)*(a[:,0]-x))/D; w=1-u-v; m=(u>=0)&(v>=0)&(w>=0)
        for z in (u*a[:,2]+v*b[:,2]+w*c[:,2])[m]: o.append(f'{s} {z:.3f}')
    print(f'{x:.2f} {y:.2f}',o)
