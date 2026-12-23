# spacing of roof seams: a slope rectified through the solved camera, averaged up the slope, autocorrelation of the profile
import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S); import film as F,numpy as np,cv2; v=F.v
def run(name,view,A,B,up,s0,s1,out=True):
    f,s=F.view(view); im=F.film(f,s); F.size(3840,2160); c=F.cam(f,s); R=v.basis(c[3],c[4],c[6]); fo=v.focal(c[5])
    A,B,up=map(lambda q:np.array(q,float),(A,B,up)); L=np.linalg.norm(B-A); u=(B-A)/L; w=up/np.linalg.norm(up); mm=.02
    X,Y=np.meshgrid(np.arange(0,L,mm),np.arange(s0,s1,mm)); P=A+u*X[...,None]+w*Y[...,None]-np.array(c[:3]); q=P@R.T
    U=(q[...,0]/q[...,2]*fo+v.W/2).astype(np.float32); V=(q[...,1]/q[...,2]*fo+v.H/2).astype(np.float32); ok=(q[...,2]>0)&(U>0)&(U<v.W-1)&(V>0)&(V<v.H-1)
    r=cv2.remap(im,U,V,cv2.INTER_LINEAR); 
    if out: cv2.imwrite(S+'/texmetal/seam_%s.jpg'%name,cv2.flip(r,0))
    g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype(float); g[~ok]=np.nan; p=np.nanmedian(g,0); k=~np.isnan(p); p=p[k]
    if len(p)<200: print(name,'not in view',len(p)); return
    p=p-cv2.GaussianBlur(p[None],(0,0),25)[0]; p/=p.std(); n=len(p); ac=[(p[:n-d]*p[d:]).mean() for d in range(1,110)]; pk=[(round(a,2),round((i+1)*mm*100)) for i,a in enumerate(ac) if 2<i<107 and a>ac[i-1] and a>ac[i+1] and a>.12]
    print(name,view,'len %.0f m'%(len(p)*mm),'autocorrelation peaks (r, cm):',sorted(pk,reverse=True)[:6])
if __name__=='__main__':
    # Kent long south-west slope and Hamilton slopes: eave line, direction up the slope
    X0,X1,Y0,Y1=55.1,117.7,-88.88,-72.1; HD=(Y1-Y0)/2; 
    for vw in('drone1:46','drone1:74','drone2:46','drone2:74','drone2:96'):
        run('kentW_'+vw.replace(':','_'),vw,(X0-1,Y0,68.28),(X0-1,Y1,68.28),(HD+1,0,3.5),1.,3.)
        run('kentN_'+vw.replace(':','_'),vw,(X0+6,Y1+1,68.28),(X0+36,Y1+1,68.28),(0,-HD-1,3.5),1.,6.)
