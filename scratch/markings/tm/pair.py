import cv2,numpy as np,sys
# pair.py OUT NAME x y w h ...: film beside ours, crops of the 4K pictures
S='/tmp/claude-0/s/948675706019/scratchpad/markings/'; o=sys.argv[1]; a=sys.argv[2:]; R=[]
while a:
    n=a.pop(0); x,y,w,h=[int(a.pop(0)) for _ in range(4)]; R.append(np.hstack([cv2.resize(cv2.imread(f'{S}{d}/{n}.jpg')[y:y+h,x:x+w],(1000,1000*h//w),interpolation=cv2.INTER_AREA if w>1000 else cv2.INTER_CUBIC) for d in ('film','after')]))
cv2.imwrite(o,np.vstack(R),[1,92])
