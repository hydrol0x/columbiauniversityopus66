# multi.py PREFIX "name view u v w [h]" ... : film | ours cut-outs of many views with one engine (runs morningside; TEX, FRAMES, SCALE=1 for full 4K)
import sys,os; S='/tmp/claude-0/s/948675706019/scratchpad/'
import importlib.util as iu; a=sys.argv[1:]; sys.argv=['film']; sp=iu.spec_from_file_location('film',S+'film.py'); F=iu.module_from_spec(sp); sp.loader.exec_module(F)
import numpy as np, cv2; v=F.v; p=a.pop(0); e=None; D=S+'steps4k/'
for q in a:
    t=q.split(); n=t[0]; f,s=F.view(t[1]); U,V,w=[int(float(x)) for x in t[2:5]]; h=int(float(t[5])) if len(t)>5 else w*3//4
    x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),max(0,2160-h)); u=F.film(f,s); F.size(3840,2160); e=e or v.Engine(os.environ.get('TMPDIR','/tmp')+'/multi%d'%os.getpid(),tex=int(os.environ.get('TEX','2048')),frames=int(os.environ.get('FRAMES','12')))
    r=e.shot('s',F.cam(f,s),F.preset(f,s)).rgb; o=[i[y:y+h,x:x+w] for i in (u,r)]
    cv2.imwrite(D+p+n+'_o.png',o[1]); o[1]=cv2.resize(o[1],(w,h)); cv2.imwrite(D+p+n+'.jpg',(np.vstack if w>1500 and h<w*.62 else np.hstack)(o),[1,93]); print(n,flush=True)
if e: e.close()
