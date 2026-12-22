import cv2,sys,numpy as np,os
from concurrent.futures import ThreadPoolExecutor as T
S='/tmp/claude-0/s/948675706019/scratchpad/'
def go(film,step,off=0,cols=4,rows=5,w=480,h=270):
    fs=sorted(os.listdir(S+'refvid/'+film)); n=len(fs); secs=list(range(off,2*n,step))
    def th(s):
        i=cv2.imread(f'{S}refvid/{film}/f_{s//2+1:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_4)
        if i is None: return np.zeros((h,w,3),np.uint8)
        i=cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(i,str(s),(6,24),0,.75,(0,0,0),4); cv2.putText(i,str(s),(6,24),0,.75,(0,255,255),2); return i
    with T(3) as ex: ims=list(ex.map(th,secs))
    for k in range(0,len(ims),cols*rows):
        g=ims[k:k+cols*rows]; g+= [np.zeros_like(g[0])]*(cols*rows-len(g)); cv2.imwrite(f'{S}railings/sh/{film}_{k//(cols*rows):02d}.jpg',np.vstack([np.hstack(g[r*cols:r*cols+cols]) for r in range(rows)]),[1,85])
    print(film,len(ims))
go(sys.argv[1],int(sys.argv[2]))
