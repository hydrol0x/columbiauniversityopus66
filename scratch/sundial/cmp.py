# video_match morningside : film | ours round the sundial, from fitted cameras.  cmp.py OUTDIR WALKZ view[@preset] ...   view: tour:150 or oct23:2090
import sys,os,cv2,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path[:0]=[S,S+'sundial']
import film as F, json; v=F.v
from fit2 import fr,N,un
x2=np.load(S+'sundial/fit2.npy'); g2=un(x2); import tcam
def lc(f,s):
    if f=='tour':
        if s in('148','150'): return tcam.cam(s)
        a,b=tcam.cam('150'),np.array(F.poses('tour')['150'],float); p=np.array(F.poses('tour')[s],float); d=p-b; return [*(np.array(a[:3])+d[:3]),*p[3:]]
    if s in fr: q=x2[N+6*fr.index(s):][:6]; return [q[0],q[1],q[2],q[3]*57.3,q[4]*57.3,g2['fov'],q[5]*57.3]
OX,OY=-.45,-120.72; out,W0=sys.argv[1],float(sys.argv[2]); os.makedirs(out,exist_ok=True); F.size(3840,2160); e=v.Engine(os.environ.get('TMPDIR','/tmp')+'/film%d'%os.getpid(),tex=2048,frames=14)
for q in sys.argv[3:]:
    q,_,pre=q.partition('@'); 
    if q.startswith('free:'): c=[float(t) for t in q[5:].split(',')]; f,s='free',q[5:].replace(',','_'); u=None
    else: f,s=q.split(':'); c=lc(f,s); F.lens(f); u=F.film(f,s)
    w=[c[0]+OX,c[1]+OY,c[2]+W0,*c[3:]]; r=e.shot('s',w,pre or (F.preset(f,s) if f=='tour' else 'overcast')); im=r.rgb
    T=np.linspace(0,6.28,60); P=np.concatenate([np.stack([1.95*np.cos(T)+OX,1.95*np.sin(T)+OY,0*T+z+W0],1) for z in(-.1 if c[1]>0 else -.7,.63)]); uv,d=v.project(P,w); uv=uv[d>.3]; x0,y0=np.maximum(uv.min(0),0).astype(int); x1,y1=np.minimum(uv.max(0),[3840,2160]).astype(int)
    for (X,Y) in ((1.4,1.55),(0,-3.4)):
        a,dd=v.project(np.array([[OX+X,OY+Y,W0]]),w); a=a[0]
        if dd[0]>.3 and 0<a[0]<3840 and 0<a[1]<2160: print(q,'surface near',X,Y,v.unproject(a[None],np.array([r.z[int(a[1]),int(a[0])]]).astype(float),w)[0].round(3))
    L=[i[y0:y1,x0:x1] for i in (u,im) if i is not None]; p=np.vstack(L) if (x1-x0)>1.2*(y1-y0) else np.hstack(L); cv2.imwrite(f'{out}/{f}_{s}.jpg',p,[1,92]); print(f'{out}/{f}_{s}.jpg',p.shape,(x0,y0,x1,y1),flush=True)
e.close()
