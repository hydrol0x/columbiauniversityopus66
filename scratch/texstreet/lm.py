import cv2,glob,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; r=[]
for p in sys.argv[2:]:
    f=glob.glob(S+'loc/img/*'+p+'*'); i=cv2.imread(f[0]) if f else None
    if i is None: print('no',p); continue
    h,w=i.shape[:2]; i=cv2.resize(i,(620,int(620*h/w)),interpolation=cv2.INTER_AREA); i=i[-420:]; i=np.pad(i,((420-i.shape[0],0),(0,0),(0,0))); cv2.putText(i,p,(5,15),0,.5,(0,255,255),1); r.append(i)
while len(r)%3: r.append(r[0]*0)
cv2.imwrite(S+'texstreet/'+sys.argv[1],np.vstack([np.hstack(r[k:k+3]) for k in range(0,len(r),3)]))
