from m3 import *
import cv2
D=S+'masonry/lew/'
def el(view,o,u,L,H,mm): im=strip(view,o,u,(0,0,1),L,H,mm)[::-1]; return im
def grid(im,mm,x0,z0,H,st=1):
    im=im.copy(); h,w=im.shape[:2]
    for k in range(int(w*mm/st)+1): x=int(k*st/mm); cv2.line(im,(x,0),(x,12),(0,255,255),2); cv2.putText(im,'%g'%(x0+k*st),(x+3,14),0,.5,(0,255,255),1)
    for k in range(int(H/.5)+1): y=h-int(k*.5/mm); cv2.line(im,(0,y),(12,y),(0,255,255),2); cv2.putText(im,'%.1f'%(z0+k*.5),(14,y),0,.45,(0,255,255),1)
    return im
a=grid(el('drone2:204',(-103.6,-16.92,61.8),(-1,0,0),11,4.2,.006),.006,3.6,61.8,4.2)
b=grid(el('drone2:204',(-103.6,-15.78,65.9),(-1,0,0),11,1.9,.006),.006,3.6,65.9,1.9)
c=grid(el('drone2:204',(-117.6,-49,61.8),(0,-1,0),11,4.2,.006),.006,32.08,61.8,4.2)
d=grid(el('drone2:204',(-118.75,-49,65.9),(0,-1,0),11,1.9,.006),.006,32.08,65.9,1.9)
cv2.imwrite(D+'m.jpg',np.vstack([b,a,d,c]))
