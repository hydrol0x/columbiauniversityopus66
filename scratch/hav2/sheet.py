import sys,cv2,numpy as np,os
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
def sheet(out,film,ss,cols=6,w=320):
    h=w*9//16; T=[]
    for s in ss:
        p=f'{S}{film}/f_{s//2+1:04d}.jpg'
        if not os.path.exists(p): continue
        i=cv2.resize(cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_4),(w,h),interpolation=cv2.INTER_AREA); cv2.putText(i,f'{s}',(4,16),0,.5,(0,0,0),3); cv2.putText(i,f'{s}',(4,16),0,.5,(0,255,255),1); T.append(i)
    while len(T)%cols: T.append(np.zeros((h,w,3),np.uint8))
    cv2.imwrite(out,np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]),[1,85]); print(out,len(T))
a=sys.argv; sheet(a[1],a[2],range(int(a[3]),int(a[4]),int(a[5])))
