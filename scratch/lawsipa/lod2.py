import struct,numpy as np
W='/tmp/claude-0/s/948675706019/scratchpad/lawsipa/'
def load(box=None):
    d=open(W+'buildings.bin','rb').read(); p=0; out=[]
    def g(f): 
        nonlocal p; r=struct.unpack_from('<'+f,d,p); p+=struct.calcsize('<'+f); return r if len(r)>1 else r[0]
    def st(): 
        nonlocal p; n=d[p]; s=d[p+1:p+1+n].decode('latin1'); p+=1+n; return s
    n=g('i')
    for _ in range(n):
        b=g('iii'); z0,z1,cx,cy=g('ffff'); nm=[st() for _ in range(4)]; m=g('i'); S=[]
        for _ in range(m): t=chr(g('B')); k=g('B'); q=np.frombuffer(d,'<i2',3*k,p).reshape(k,3)*.01+[cx,cy,z0]; p+=6*k; S.append((t,q))
        if box is None or (box[0]<cx<box[2] and box[1]<cy<box[3]): out.append((b[0],nm[0],S))
    return out
