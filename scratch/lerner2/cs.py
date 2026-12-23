import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
def sheet(out,film,idx,cols=6,w=480):
    T=[]
    for i in idx:
        im=cv2.imread(f'{S}{film}/f_{i:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_4)
        if im is None: continue
        im=cv2.resize(im,(w,w*9//16),interpolation=cv2.INTER_AREA); cv2.putText(im,str((i-1)*2),(6,24),0,.8,(0,0,0),4); cv2.putText(im,str((i-1)*2),(6,24),0,.8,(0,255,255),2); T.append(im)
    while len(T)%cols: T.append(np.zeros_like(T[0]))
    cv2.imwrite(out,np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]),[1,88])
a=sys.argv; sheet(a[1],a[2],range(int(a[3]),int(a[4]),int(a[5]) if len(a)>5 else 1))
