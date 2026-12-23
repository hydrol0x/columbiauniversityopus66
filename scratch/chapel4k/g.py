# g.py OUT VIEW ax ay cx cy depth x0 x1 z0 z1 ppm [tick]: like ort.py but ticks at the rim only (each 10 cm, long each 50) with faint dotted metre lines
import sys,cv2,numpy as np; sys.argv,a=[sys.argv[0]],sys.argv[1:]
import ort
ax,ay,cx,cy,d,x0,x1,z0,z1,ppm=map(float,a[2:12]); o=ort.wall(a[1],(ax,ay),(cx,cy),d,x0,x1,z0,z1,ppm,False); h,w=o.shape[:2]
def t(p,q,txt=None,org=None):
    cv2.line(o,p,q,(0,255,255),1)
    if txt: cv2.putText(o,txt,org,0,.45,(0,0,0),3); cv2.putText(o,txt,org,0,.45,(0,255,0),1)
for k in range(int(np.ceil(x0*10-1e-6)),int(x1*10)+1):
    x=int((k/10-x0)*ppm); L=16 if k%5==0 else 7; t((x,0),(x,L)); t((x,h-1),(x,h-L))
    if k%5==0: cv2.putText(o,f'{k/10:g}',(x+2,26),0,.45,(0,0,0),3); cv2.putText(o,f'{k/10:g}',(x+2,26),0,.45,(0,255,0),1); o[::12,min(x,w-1)]=(0,255,255)
for k in range(int(np.ceil(z0*10-1e-6)),int(z1*10)+1):
    y=int(h-(k/10-z0)*ppm); L=16 if k%5==0 else 7; t((0,y),(L,y)); t((w-1,y),(w-L,y))
    if k%5==0: cv2.putText(o,f'{k/10:g}',(18,y+4),0,.45,(0,0,0),3); cv2.putText(o,f'{k/10:g}',(18,y+4),0,.45,(0,255,0),1); o[min(max(y,0),h-1),::12]=(0,255,255)
cv2.imwrite(a[0],o,[1,93])
