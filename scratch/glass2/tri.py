# tri.py OUT VIEW x0 y0 x1 y1 VARIANT... : the same window (1920 px coordinates) of film | variants, side by side with names
import sys,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv[1:]; sys.argv=[sys.argv[0]]
import film as F
S='/tmp/claude-0/s/948675706019/scratchpad/glass2/'; o,q=a[:2]; x0,y0,x1,y1=map(int,a[2:6]); f,s=F.view(q); im=F.film(f,s); im=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA); L=[('film',im)]
for v in a[6:]: L.append((v,cv2.imread(S+v+f'/{f}_{int(s):04d}.png')))
r=[]
for n,i in L:
    c=i[y0:y1,x0:x1].copy(); l=(np.where(c/255.<.04045,c/255./12.92,((c/255.+.055)/1.055)**2.4)); cv2.putText(c,n,(10,34),0,1.1,(0,0,0),5); cv2.putText(c,n,(10,34),0,1.1,(255,255,255),2); r+=[c,np.zeros((c.shape[0],6,3),np.uint8)]
cv2.imwrite(o,np.hstack(r[:-1]),[1,93])
