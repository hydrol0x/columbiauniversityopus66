import cv2,numpy as np,sys
def srgb(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def lit(pre,K,exp=1.9,sun=.35,L=(-.4,.75,.55)):
    c=lin(cv2.imread(pre+'_c.jpg')[...,::-1]/255.)*np.array(K); n=cv2.imread(pre+'_n.jpg')[...,::-1]/255.; nx,ny=n[...,0]*2-1,n[...,1]*2-1; nz=np.sqrt(np.clip(1-nx*nx-ny*ny,.05,1)); L=np.array(L)/np.linalg.norm(L)
    e=.62+.38*(ny*.85+nz*.15)+sun*np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1); return srgb(c*e[...,None]*exp)[::-1,:,::-1]*255
if __name__=='__main__':
    o=[]
    for pre,K in ((sys.argv[1],eval(sys.argv[2])),)+(((sys.argv[3],eval(sys.argv[4])),) if len(sys.argv)>4 and sys.argv[3]!='-' else ()):
        a=lit(pre,K); o.append(np.hstack([a[:900,:900],cv2.resize(a,(900,900),interpolation=cv2.INTER_AREA)]))
    cv2.imwrite(sys.argv[-1],np.vstack(o))
