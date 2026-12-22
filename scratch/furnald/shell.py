import struct,sys,numpy as np
b=open('/home/user/columbiauniversityopus66/assets/world/buildings.bin','rb').read(); o=0
n,=struct.unpack_from('<i',b,o); o+=4; want=set(map(int,sys.argv[1:]))
for _ in range(n):
    bin_,yr,lv,z0,z1,cx,cy=struct.unpack_from('<iiiffff',b,o); o+=28; S=[]
    for k in range(4): l=b[o]; S.append(b[o+1:o+1+l].decode('utf8','replace')); o+=1+l
    m,=struct.unpack_from('<i',b,o); o+=4; surf=[]
    for k in range(m):
        t=chr(b[o]); c=b[o+1]; o+=2; q=np.frombuffer(b,'<i2',c*3,o).reshape(c,3)/100.; o+=c*6; surf.append((t,q+[cx,cy,z0]))
    if bin_ in want:
        print(bin_,S,yr,lv,z0,z1,cx,cy)
        for t,q in surf:
            if t=='W': 
                i=np.unique(np.round(q[:,:2],2),axis=0); print('W z %.2f..%.2f'%(q[:,2].min(),q[:,2].max()),i.tolist(),len(q))
            else: print(t,np.round(q,2).tolist())
