import numpy as np,cv2,struct,sys
X='/tmp/claude-0/s/948675706019/scratchpad/texpaving/'
def load():
    d=open(X+'edge.bin','rb').read(); x0,y0,s=struct.unpack('fff',d[:12]); W,H=struct.unpack('ii',d[12:20]); return x0,y0,s,np.frombuffer(d[20:],'<u2').reshape(H,W,4)
def tris():
    d=open(X+'tris.bin','rb').read(); p=0; o={}
    for n in ('brick','deckbrick','tanpaver','bluestone','pupinpav'): k,=struct.unpack('i',d[p:p+4]); p+=4; o[n]=np.frombuffer(d[p:p+36*k],'<f4').reshape(-1,3,3); p+=36*k
    return o
if __name__=='__main__':
    x0,y0,s,m=load(); H,W=m.shape[:2]; z=4; im=np.full((H*z,W*z,3),40,np.uint8); P=lambda a:np.round((a[...,:2]-[x0,y0])/s*z*16).astype(np.int32)
    col=dict(brick=(90,90,200),deckbrick=(80,150,220),tanpaver=(120,190,210),bluestone=(200,120,60),pupinpav=(200,60,200))
    for n,t in tris().items():
        for q in P(t): cv2.fillConvexPoly(im,q,col[n],cv2.LINE_8,4)
    for j in range(H):
        for i in range(W):
            e=m[j,i]
            if e[0]==65535: continue
            c=np.array([x0+(i+.5)*s,y0+(j+.5)*s])
            for a,b,cc in ((e[0],e[1],(255,255,255)),(e[2],e[3],(0,255,255))):
                if a==65535: continue
                th=a*9.58766e-5; d=np.array([np.cos(th),np.sin(th)]); o=(int(b)&8191)*.001-4; f=c-np.array([-d[1],d[0]])*o
                if abs(o)<.36: cv2.line(im,tuple(P(f-d*.25).tolist()),tuple(P(f+d*.25).tolist()),cc,1,cv2.LINE_8,4)
    ns=(m[...,1]>>13)==2; k=np.kron(ns,np.ones((z,z),bool)); br=(im==np.array([90,90,200])).all(-1); im[br&k]=(120,60,170); im=im[::-1]
    a=[float(v) for v in sys.argv[1:5]] if len(sys.argv)>4 else [x0,y0,x0+W*s,y0+H*s]; c=im[int(H*z-(a[3]-y0)/s*z):int(H*z-(a[1]-y0)/s*z),int((a[0]-x0)/s*z):int((a[2]-x0)/s*z)]; print(c.shape); r=1500/max(c.shape); c=cv2.resize(c,None,fx=r,fy=r,interpolation=cv2.INTER_AREA if r<1 else cv2.INTER_NEAREST); cv2.imwrite(X+'map.jpg',c)
