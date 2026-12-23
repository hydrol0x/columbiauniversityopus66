# gt.py x0 y0 x1 y1 : ground triangles touching the box
import struct,sys,numpy as np
d=open('assets/world/ground.bin','rb').read(); n=struct.unpack_from('<i',d,0)[0]; o=4; x0,y0,x1,y1=map(float,sys.argv[1:5])
for _ in range(n):
    l=d[o]; o+=1
    nm=d[o:o+l].decode(); o+=l; k=struct.unpack_from('<i',d,o)[0]; o+=4; a=np.frombuffer(d,np.float32,k*9,o).reshape(-1,3,3); o+=k*36
    m=(a[:,:,0].max(1)>x0)&(a[:,:,0].min(1)<x1)&(a[:,:,1].max(1)>y0)&(a[:,:,1].min(1)<y1)
    for t in a[m]: print(nm,t.round(3).tolist())
