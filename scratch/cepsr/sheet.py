import sys,cv2,numpy as np,os
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
out,f,a,b,st,cols,w=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]); ims=[]
for s in range(a,b+1,st):
    p=f'{S}{f}/f_{s//2+1:04d}.jpg'
    if not os.path.exists(p): continue
    i=cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_4); h=int(w*i.shape[0]/i.shape[1]); i=cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(i,str(s),(6,22),0,.7,(0,0,0),4); cv2.putText(i,str(s),(6,22),0,.7,(0,255,255),2); ims.append(i)
while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out,np.vstack([np.hstack(ims[k:k+cols]) for k in range(0,len(ims),cols)]),[1,88]); print(out,len(ims))
