# hit.py [FILM:]SEC,U,V[,Z] ... : what the ray through a 4K film pixel meets in the model (from the index), and where it crosses the level Z; h=.. height above that point per 100 px
import sys,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv[1:]; sys.argv=['film.py','raw']
import film as f
v=f.v; z=np.load(f.REF+'index.npz')
for q in a:
    t=q.split(','); F,s=t[0].split(':') if ':' in t[0] else ('tour',t[0]); s=str(int(s)//2*2); f.lens(F); f.size(3840,2160); c=f.cam(F,s); U,V=float(t[1]),float(t[2]); C=np.array(c[:3])
    p=v.unproject(np.array([[U,V]]),np.array([1.]),c)[0]-C; p/=np.linalg.norm(p); ss=list(z[F+'_s']); out=''
    if int(s) in [int(x) for x in ss]: i=[int(x) for x in ss].index(int(s)); X=z[F+'_x'][i,min(89,int(V/24)),min(159,int(U/24))]; out='model %s dist %.1f'%(np.round(X,2),np.linalg.norm(X-C))
    if len(t)>3: k=(float(t[3])-C[2])/p[2]; g=C+p*k; out+=' | level %s: %.2f %.2f dist %.1f, 100 px = %.2f m'%(t[3],g[0],g[1],k,k*100/v.focal(c[5]))
    print(q,'cam',np.round(C,1),out)
