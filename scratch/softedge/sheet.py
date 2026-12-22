import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
out,film,top,cols,w=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); T=[]
for s in sys.argv[6:]:
    i=cv2.imread(f'{S}{film}/f_{int(s)//2+1:04d}.jpg')
    if i is None: continue
    i=i[int(i.shape[0]*top):]; i=cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(i,s,(8,28),0,.8,(0,0,0),4); cv2.putText(i,s,(8,28),0,.8,(0,255,255),2); T.append(i)
while len(T)%cols: T.append(T[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]),[1,90])
