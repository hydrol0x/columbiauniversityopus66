# top.py SEC,U,V,Y|xX ... : where the ray through a pixel crosses the plane y = Y (or x = X)
import sys,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv[1:]; sys.argv=['film.py','raw']
import film as f
v=f.v
for q in a:
    t=q.split(','); F,s=t[0].split(':') if ':' in t[0] else ('tour',t[0]); s=str(int(s)//2*2); f.lens(F); f.size(3840,2160); c=f.cam(F,s); C=np.array(c[:3]); p=v.unproject(np.array([[float(t[1]),float(t[2])]]),np.array([1.]),c)[0]-C
    ax=0 if t[3][0]=='x' else 1; k=(float(t[3].lstrip('x'))-C[ax])/p[ax]; print(q,np.round(C+p*k,2),'100 px = %.2f m'%(k*100/v.focal(c[5])))
