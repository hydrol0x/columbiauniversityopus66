# orths.py OUT film:SEC plane=x|y VALUE a0 a1 z0 z1 pxpm tick side : any vertical wall from any solved drone view. side=+1: a grows to the right
import sys,cv2,json,numpy as np; from orth import proj
def camd(q): f,s=q.split(':'); c=json.load(open(f'../refvid/{f}.poses.json'))[s]; return cv2.imread(f'../refvid/{f}/f_{int(s)//2+1 if f!="drone2" else int(s)//2+1:04d}.jpg') if f!='drone2' else cv2.imread(f'../refvid/{f}/f_{NUM(f,s):04d}.jpg'),np.array([*c[:5],c[6]]),1080/np.tan(np.radians(c[5]/2))
def NUM(f,s): return int(s)//2+1
if __name__=='__main__':
    o,q,pl,V,a0,a1,z0,z1,m,st,side=sys.argv[1:12]; V,a0,a1,z0,z1,m,st,side=map(float,(V,a0,a1,z0,z1,m,st,side)); i,c,f=camd(q); w=int((a1-a0)*m); h=int((z1-z0)*m); u,v=np.meshgrid(np.arange(w)+.5,np.arange(h)+.5); A=(a0+u/m if side>0 else a1-u/m).ravel(); Z=(z1-v/m).ravel(); V=np.full(w*h,V); P=np.stack([A,V,Z] if pl=='y' else [V,A,Z] if pl=='x' else [A,Z,V],1)
    p=proj(P,c,f,0).reshape(h,w,2).astype(np.float32)-.5; r=cv2.remap(i,p[...,0],p[...,1],cv2.INTER_CUBIC)
    t=np.ceil(a0/st)*st
    while t<a1: k=int((t-a0 if side>0 else a1-t)*m); cv2.line(r,(k,0),(k,14),(0,255,255),1); cv2.putText(r,'%g'%round(t,2),(k+2,12),0,.4,(0,255,255),1); t+=st
    t=np.ceil(z0/st)*st
    while t<z1: k=int((z1-t)*m); cv2.line(r,(0,k),(14,k),(0,255,255),1); cv2.putText(r,'%g'%round(t,2),(2,k-2),0,.4,(0,255,255),1); t+=st
    cv2.imwrite(o,r,[1,94])
