import zlib,numpy as np,sys
def rd(p):
    b=open(p,'rb').read(); n,st=np.frombuffer(b[:8],np.uint32); t=np.frombuffer(zlib.decompress(b[8:]),np.uint8).reshape(st,-1); return np.cumsum(t,axis=1,dtype=np.uint8).T.reshape(-1)
for p in sys.argv[1:]:
    d=rd(p); h=np.frombuffer(d[:12].tobytes(),np.int32); q=d[48:].reshape(-1,6); lum=np.where(q[:,3]>0,2.**(q[:,3]/16.-12),0).reshape(h[2],h[1],h[0]); print(p[-22:],h,'lum percentiles',np.percentile(lum[lum>0],(5,50,95)).round(3) if (lum>0).any() else 0,'share zero',(lum==0).mean().round(3)); x,y=int((61.4+190)/2),int((-.5+330)/2); print('  column over the chapel porch',lum[:14,y,x].round(3), 'r',(q[:,4].reshape(h[2],h[1],h[0])[:8,y,x]/255).round(2)) if h[0]>200 else 0
