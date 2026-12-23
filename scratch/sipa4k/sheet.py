import sys,cv2,numpy as np
out,film,a,b,st,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7])
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
ims=[]
for s in range(a,b+1,st):
    im=cv2.imread(f'{S}{film}/f_{s//2+1:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_2)
    if im is None: continue
    h=int(w*im.shape[0]/im.shape[1]); im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
    cv2.putText(im,f'{s}',(6,26),0,.8,(0,0,0),4); cv2.putText(im,f'{s}',(6,26),0,.8,(0,255,255),2); ims.append(im)
while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]),[1,85])
