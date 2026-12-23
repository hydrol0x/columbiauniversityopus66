# cmp.py NAME u v w h scale : owner's photograph over/beside ours (bent like the photograph), 4K pixels
import sys,cv2,numpy as np,json,math,os
C='/tmp/claude-0/s/948675706019/scratchpad/hav2/c/'; n=sys.argv[1]; u,v,w,h=map(int,sys.argv[2:6]); s=float(sys.argv[6]) if len(sys.argv)>6 else 1
if not os.path.exists(C+'ob.jpg') or os.path.getmtime(C+'ob.jpg')<os.path.getmtime(C+'o_ph_2.jpg'):
    b=cv2.imread(C+'o_ph_2.jpg'); m=json.load(open(C+'../mycams.json'))['ph:2']; f=1080/math.tan(math.radians(m['cam'][5]/2)); k=m['k']; X,Y=np.meshgrid((np.arange(3840)+.5-1920)/f,(np.arange(2160)+.5-1080)/f); x,y=X.copy(),Y.copy()
    for _ in range(8): r=1+k*(x*x+y*y); x,y=X/r,Y/r
    cv2.imwrite(C+'ob.jpg',cv2.remap(b,(x*f+1920-.5).astype(np.float32),(y*f+1080-.5).astype(np.float32),cv2.INTER_CUBIC),[1,95])
a=cv2.resize(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/userphotos/noco_corner_from_above.jpg'),(3840,2160),interpolation=cv2.INTER_CUBIC); b=cv2.imread(C+'ob.jpg')
b=np.clip(b.astype(float)*float(os.environ.get('GAIN','1.25')),0,255).astype(np.uint8)
c=lambda i:cv2.resize(i[v:v+h,u:u+w],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); cv2.imwrite(C+n+'.jpg',(np.hstack if w<h*1.5 else np.vstack)([c(a),c(b)]),[1,93])
