import struct,sys
import numpy as np
d=open('assets/world/buildings.bin','rb').read(); n=struct.unpack_from('<i',d)[0]; o=4; want=int(sys.argv[1]); zmin=float(sys.argv[2])
for _ in range(n):
    b,y,lv,z0,z1,cx,cy=struct.unpack_from('<iiiffff',d,o); o+=28
    for k in range(4): l=d[o]; o+=1+l
    m=struct.unpack_from('<i',d,o)[0]; o+=4
    for i in range(m):
        t=chr(d[o]); q=d[o+1]; o+=2; P=np.frombuffer(d,np.int16,q*3,o).reshape(-1,3)/100+[cx,cy,z0]; o+=q*6
        if b==want and t in sys.argv[3] and P[:,2].min()>zmin: print(t,' '.join('(%.1f,%.1f,%.1f)'%tuple(p) for p in P))
