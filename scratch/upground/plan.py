# plan view of film ground: plan.py OUT z tour_sec,x0,y0,x1,y1 ...   2 cm per pixel -> 100 px per m
import sys,cv2,numpy as np
from vis import *
import subprocess
def frame(t):
    import glob
    subprocess.run(['python3','../film.py','crop','_f.png','tour:%s'%t,'1920','1080','3840','2160'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); return cv2.imread('_f.png')
O=[]
z=float(sys.argv[2])
for a in sys.argv[3:]:
    t,x0,y0,x1,y1=[float(q) for q in a.split(',')]; t=int(t); im=frame(t); s=im.shape[1]/3840
    px=np.array([[600,1900],[3200,1900],[900,1500],[2900,1500]],np.float32); g=np.array([P(t,u,v,z) for u,v in px],np.float32)
    k=130; dst=np.array([[(x-x0)*k,(y1-y)*k] for x,y in g],np.float32); H=cv2.getPerspectiveTransform((px*s).astype(np.float32),dst); o=cv2.warpPerspective(im,H,(int((x1-x0)*k),int((y1-y0)*k)))
    for i in range(int(x1-x0)+1): cv2.putText(o,'%g'%(np.ceil(x0)+i),(int((np.ceil(x0)+i-x0)*k),14),0,.45,(0,255,255),1); cv2.line(o,(int((np.ceil(x0)+i-x0)*k),16),(int((np.ceil(x0)+i-x0)*k),26),(0,255,255),1)
    for i in range(int(y1-y0)+1): cv2.putText(o,'%g'%(np.ceil(y0)+i),(0,int((y1-np.ceil(y0)-i)*k)),0,.45,(0,255,255),1)
    O.append(o)
h=max(o.shape[0] for o in O); O=[cv2.copyMakeBorder(o,0,h-o.shape[0],0,6,cv2.BORDER_CONSTANT) for o in O]; cv2.imwrite(sys.argv[1],np.hstack(O)); print(O[0].shape)
