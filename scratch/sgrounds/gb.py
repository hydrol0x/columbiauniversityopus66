import struct,numpy as np,sys
f=open('assets/world/ground.bin','rb').read(); o=4
n=struct.unpack_from('<i',f,0)[0]
P=[tuple(map(float,a.split(','))) for a in sys.argv[1:]]
for i in range(n):
    L=f[o]; s=f[o+1:o+1+L].decode(); o+=1+L
    c=struct.unpack_from('<i',f,o)[0]; o+=4; a=np.frombuffer(f,np.float32,c*9,o).reshape(-1,3,3); o+=c*36
    for p in P:
        A,B,C=a[:,0,:2],a[:,1,:2],a[:,2,:2]
        cr=lambda u,v:u[:,0]*v[:,1]-u[:,1]*v[:,0]
        q=np.array(p); d1=cr(B-A,q-A);d2=cr(C-B,q-B);d3=cr(A-C,q-C)
        m=((d1>=0)&(d2>=0)&(d3>=0))|((d1<=0)&(d2<=0)&(d3<=0))
        for t in np.where(m)[0]: print(p,s,a[t,:,2].round(3))
