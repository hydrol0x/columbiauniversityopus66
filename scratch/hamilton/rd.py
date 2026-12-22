import struct,numpy as np,sys
A='assets/world/'
d=open(A+'terrain.bin','rb').read(); p=0; G=[]
for _ in range(2):
    x0,y0,st,w,h=struct.unpack_from('<fffii',d,p); p+=20; z=np.frombuffer(d,'<f4',w*h,p).reshape(h,w); p+=4*w*h; G.append((x0,y0,st,z))
def T(x,y,g=0): x0,y0,st,z=G[g]; return z[int(round((y-y0)/st)),int(round((x-x0)/st))]
def blds():
    d=open(A+'buildings.bin','rb').read(); p=4; n=struct.unpack_from('<i',d)[0]
    for _ in range(n):
        b=struct.unpack_from('<iiiffff',d,p); p+=28; S=[]
        for _ in range(4): l=d[p]; S.append(d[p+1:p+1+l]); p+=1+l
        m=struct.unpack_from('<i',d,p)[0]; p+=4; F=[]
        for _ in range(m):
            t=chr(d[p]); k=d[p+1]; p+=2; q=np.frombuffer(d,'<i2',k*3,p).reshape(k,3)*.01+[b[5],b[6],b[3]]; p+=6*k; F.append((t,q))
        yield b,S,F
if __name__=='__main__':
    print([(g[0],g[1],g[2],g[3].shape) for g in G])
    for y in (-116,-119,-138,-140,-142,-144,-146,-148,-150,-152,-154,-156,-158,-160,-165): print(y,' '.join('%.2f'%T(x,y) for x in (58,66,72,76,80,84.6,88,92,96,99)))
    for b,S,F in blds():
        if b[0]==1084846:
            print(b,S)
            for t,q in F: print(t,len(q),'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),q[:,2].min(),q[:,2].max()), np.round(q,2).tolist() if t=='R' and len(q)<12 else '')
