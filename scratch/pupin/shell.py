import struct,sys,numpy as np,pickle
f=open('assets/world/buildings.bin','rb').read(); o=0
def rd(fmt):
    global o; r=struct.unpack_from('<'+fmt,f,o); o+=struct.calcsize('<'+fmt); return r
def s():
    global o; n=f[o]; r=f[o+1:o+1+n]; o+=1+n; return r.decode()
n,=rd('i')
for k in range(n):
    b=rd('iiiffff'); nm,mat,sty,ty=s(),s(),s(),s(); m,=rd('i'); S=[]
    for j in range(m):
        t=chr(f[o]); q=f[o+1]; o+=2; P=np.array(rd('%dh'%(3*q)),float).reshape(-1,3)/100+[b[5],b[6],b[3]]; S.append((t,P))
    if nm==sys.argv[1]:
        for t,P in S:
            if t!='W': print(t,len(P),' '.join('(%.1f,%.1f,%.1f)'%tuple(p) for p in P))
        for t,P in S:
            if t=='W': print('W',' '.join('(%.1f,%.1f)'%tuple(p[:2]) for p in P), 'z',P[:,2].min().round(1),P[:,2].max().round(1))
