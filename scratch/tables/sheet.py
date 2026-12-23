import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'
def sheet(film,secs,out,w=480,cols=4):
    h=w*9//16; rows=-(-len(secs)//cols); im=np.zeros((rows*h,cols*w,3),np.uint8)
    for k,s in enumerate(secs):
        i=cv2.imread(f'{S}/refvid/{film}/f_{s//2+1:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_4)
        if i is None: continue
        i=cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(i,f'{s}',(4,18),0,.6,(0,0,0),3); cv2.putText(i,f'{s}',(4,18),0,.6,(0,255,255),1)
        y,x=k//cols*h,k%cols*w; im[y:y+h,x:x+w]=i
    cv2.imwrite(out,im,[1,88])
if __name__=='__main__':
    film,step,end=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); start=int(sys.argv[4]) if len(sys.argv)>4 else 0
    L=list(range(start,end,step)); n=28
    for k in range(0,len(L),n): sheet(film,L[k:k+n],f'{S}/tables/sh/{film}_{L[k]:04d}.jpg')
