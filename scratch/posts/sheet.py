import cv2,numpy as np,sys
F='/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'
a,b,st,cols=map(int,sys.argv[2:6]); w=int(sys.argv[6]) if len(sys.argv)>6 else 320; h=w*9//16; ims=[]
for s in range(a,b,st):
    im=cv2.imread(F%(s//2+1))
    if im is None: break
    im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(im,str(s),(3,14),0,.45,(0,255,255),1); ims.append(im)
while len(ims)%cols: ims.append(np.zeros((h,w,3),np.uint8))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]),[1,90])
