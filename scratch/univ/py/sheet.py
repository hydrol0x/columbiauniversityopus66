# sheet.py OUT W view[:u,v,w] ... : contact sheet of raw frames (distorted ok), labels
import sys,cv2,numpy as np
R='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
o,W,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[]
for q in sys.argv[4:]:
    p=q.split(':'); i=cv2.imread(f'{R}{p[0]}/f_{int(p[1])//2+1:04d}.jpg')
    if i is None: print('none',q); continue
    if i.shape[1]!=3840: i=cv2.resize(i,(3840,2160))
    if len(p)>2:
        u,w,s=map(int,p[2].split(',')); h=s*9//16; x=min(max(0,u-s//2),3840-s); y=min(max(0,w-h//2),2160-h); i=i[y:y+h,x:x+s]
    i=cv2.resize(i,(W,W*9//16),interpolation=cv2.INTER_AREA); cv2.putText(i,q,(8,26),0,.8,(0,0,0),4); cv2.putText(i,q,(8,26),0,.8,(0,255,255),2); I.append(i)
while len(I)%cols: I.append(np.zeros_like(I[0]))
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+cols]) for k in range(0,len(I),cols)]),[1,92])
