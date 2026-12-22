# rgb.py VIEW DIR  u v w h [u2 v2] : mean sRGB of film patch and of ours (own position if given)
import sys,cv2,numpy as np
P='/tmp/claude-0/s/948675706019/scratchpad/plaza/'; q=sys.argv[1].replace(':','_'); d=sys.argv[2]; a=list(map(int,sys.argv[3:]))
F=cv2.imread(P+'film/'+q+'.jpg'); M=cv2.imread(P+d+'/'+q+'.jpg')
u,v,w,h=a[:4]; u2,v2=(a[4:6] if len(a)>5 else (u,v))
f=F[v:v+h,u:u+w].reshape(-1,3)[:,::-1].mean(0); m=M[v2:v2+h,u2:u2+w].reshape(-1,3)[:,::-1].mean(0)
lin=lambda c:((c/255+.055)/1.055)**2.4
print('film',np.round(f),'ours',np.round(m),'gain',np.round(lin(f)/lin(m),2))
