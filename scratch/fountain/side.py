# side.py OUT VIEW x y w h outw TAG ... : film | tags, same cut-out
import sys,cv2,numpy as np; F='/tmp/claude-0/s/948675706019/scratchpad/fountain/'; o,q=sys.argv[1:3]; x,y,w,h,W=map(int,sys.argv[3:8]); n=q.replace(':','_'); t=[]
for g in ['film']+sys.argv[8:]:
    p=F+('u_%s.jpg'%n if g=='film' else 'c_%s_%s.jpg'%(n,g)); im=cv2.imread(p)
    if im is None: continue
    if im.shape[1]!=3840: im=cv2.resize(im,(3840,2160))
    im=cv2.resize(im[y:y+h,x:x+w],(W,W*h//w),interpolation=cv2.INTER_AREA if w>W else cv2.INTER_CUBIC); cv2.putText(im,g,(8,24),0,.7,(0,0,0),4); cv2.putText(im,g,(8,24),0,.7,(0,255,255),2); t.append(im)
cv2.imwrite(o,np.hstack(t) if w<=h*1.6 or len(t)>2 else np.vstack(t),[1,93])
