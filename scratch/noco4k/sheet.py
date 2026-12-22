import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
o,f,a,b,st,cols,w=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8])
t=[]
for k in range(a,b+1,st):
    i=cv2.imread(f'{S}{f}/f_{k:04d}.jpg')
    if i is None: continue
    h=i.shape[0]*w//i.shape[1]; i=cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(i,str(k),(6,26),0,.8,(0,0,0),4); cv2.putText(i,str(k),(6,26),0,.8,(0,255,255),2); t.append(i)
while len(t)%cols: t.append(t[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(t[r:r+cols]) for r in range(0,len(t),cols)]),[1,90])
