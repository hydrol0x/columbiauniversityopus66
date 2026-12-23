# sh4.py OUT film:s0-s1/step cols width  : contact sheet
import cv2,numpy as np,sys,os
o,sp,c,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); h=w*9//16; I=[]
for q in sp.split(','):
    f,r=q.split(':'); r,st=(r.split('/')+['2'])[:2]; a,b=(r.split('-')+[r])[:2]
    for s in range(int(a),int(b)+1,int(st)):
        p=f'/tmp/claude-0/s/948675706019/scratchpad/refvid/{f}/f_{s//2+1:04d}.jpg'
        if os.path.exists(p): I.append(cv2.putText(cv2.resize(cv2.imread(p),(w,h),interpolation=cv2.INTER_AREA),f'{f}:{s}',(4,h-6),0,.45,(0,255,255),1,cv2.LINE_AA))
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]),[1,86])
