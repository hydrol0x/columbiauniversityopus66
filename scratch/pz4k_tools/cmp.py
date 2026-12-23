"""cmp.py OUT.jpg DIR VIEW U V W [H]        film | ours from kept renders;  cmp.py OUT.jpg DIR VIEW ortho FACE C A0 A1 Z0 Z1 MM"""
import sys,os; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S); sys.path.insert(0,S+'/pz4k_tools')
import film, cv2, numpy as np
import sys as _s; _s.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/pz4k_tools'); import pzfix
out,d,q=sys.argv[1:4]; a=sys.argv[4:]; f,s=film.view(q); u=film.film(f,s); r=cv2.imread(f'{d}/{f}_{s}.jpg')
if a[0]=='ortho':
    from ortho import ortho,grid
    face=a[1]; C,a0,a1,z0,z1,mm=map(float,a[2:8]); c=film.cam(f,s); p=[grid(ortho(i,c,face,C,a0,a1,z0,z1,mm),face,a0,a1,z0,z1,mm) for i in (u,r)]
else:
    U,V,W=map(int,a[:3]); H=int(a[3]) if len(a)>3 else W*3//4; x=max(0,min(3840-W,U-W//2)); y=max(0,min(2160-H,V-H//2)); p=[i[y:y+H,x:x+W] for i in (u,r)]
o=np.hstack([p[0],np.zeros((p[0].shape[0],6,3),np.uint8),p[1]]) if p[0].shape[1]<=p[0].shape[0]*1.45 else np.vstack([p[0],np.zeros((6,p[0].shape[1],3),np.uint8),p[1]]); 
k=min(1,1900/max(o.shape[:2])) if '-full' not in a else 1; cv2.imwrite(out,cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) if k<1 else o,[1,92])
