import cv2,numpy as np,sys
def sheet(secs,out,cols=4,w=480,crop=None):
    r=[]
    for s in secs:
        im=cv2.imread(f'../all/f_{s//2+1:04d}.jpg')
        if crop: im=im[crop[1]:crop[3],crop[0]:crop[2]]
        im=cv2.resize(im,(w,w*im.shape[0]//im.shape[1]),interpolation=cv2.INTER_CUBIC);cv2.putText(im,str(s),(6,20),0,.6,(0,255,255),2);r.append(im)
    while len(r)%cols:r.append(np.zeros_like(r[0]))
    cv2.imwrite(out,np.vstack([np.hstack(r[i:i+cols]) for i in range(0,len(r),cols)]),[1,90])
if __name__=='__main__': sheet(range(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])),sys.argv[1])
