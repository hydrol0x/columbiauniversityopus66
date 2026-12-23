import cv2,numpy as np,json,math,os
H='/tmp/claude-0/s/948675706019/scratchpad/hav2/'
def halves(p):
    a=cv2.imread(p); h,w=a.shape[:2]; return (a[:,:w//2],a[:,w//2:]) if w>h else (a[:h//2],a[h//2:])
for v in ('V1','V2','V3','V4','V6','V7','V8','V9','V10'):
    f,n=halves(H+'c/'+v+'.jpg'); _,o=halves(H+'b/'+v+'.jpg')
    if o.shape!=n.shape: print(v,o.shape,n.shape); o=cv2.resize(o,(n.shape[1],n.shape[0]))
    s=min(1,1100/f.shape[1]); cv2.imwrite(H+'final_%s.jpg'%v,np.hstack([cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for i in (f,o,n)]),[1,88])
def bend(p):
    b=cv2.imread(p); m=json.load(open(H+'mycams.json'))['ph:2']; f=1080/math.tan(math.radians(m['cam'][5]/2)); k=m['k']; X,Y=np.meshgrid((np.arange(3840)+.5-1920)/f,(np.arange(2160)+.5-1080)/f); x,y=X.copy(),Y.copy()
    for _ in range(8): r=1+k*(x*x+y*y); x,y=X/r,Y/r
    return np.clip(cv2.remap(b,(x*f+1920-.5).astype(np.float32),(y*f+1080-.5).astype(np.float32),cv2.INTER_CUBIC).astype(float)*1.25,0,255).astype(np.uint8)
a=cv2.resize(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/userphotos/noco_corner_from_above.jpg'),(3840,2160),interpolation=cv2.INTER_CUBIC)
c=lambda i:cv2.resize(i[1120:2160,1060:3000],None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA)
cv2.imwrite(H+'final_photo.jpg',np.hstack([c(i) for i in (a,bend(H+'b/o_ph_2.jpg'),bend(H+'c/o_ph_2.jpg'))]),[1,90])
