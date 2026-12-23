"""osamp.py DIR VIEW FACE C  name:a0,a1,z0,z1 ...   mean colour of a patch on a wall plane, film | ours, and linear ratio"""
import sys,os; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S); sys.path.insert(0,S+'/pz4k_tools')
import film,cv2,numpy as np
import sys as _s; _s.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/pz4k_tools'); import pzfix
from ortho import ortho
d,q,face,C=sys.argv[1:5]; f,s=film.view(q); c=film.cam(f,s); u=film.film(f,s); r=cv2.imread(f'{d}/{f}_{s}.jpg'); L=lambda x:((x/255+.055)/1.055)**2.4
for a in sys.argv[5:]:
    n,p=a.split(':'); p=p.split('|'); o=[]
    for i,im in enumerate((u,r)):
        b=list(map(float,p[min(i,len(p)-1)].split(','))); t=ortho(im,c,face,float(C),*b,10).reshape(-1,3)[:,::-1]; o.append(np.median(t,0))
    print(f'{n:12s} film {o[0].astype(int)} ours {o[1].astype(int)} ratio {np.round(L(o[0])/np.maximum(L(o[1]),1e-4),2)}')
