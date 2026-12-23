import cv2,numpy as np,sys
F='/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'
def sheet(out,secs,cols=5,w=400):
    h=w*9//16; R=[]
    for s in secs:
        i=cv2.imread(F%(int(s)//2+1)); i=cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(i,str(s),(5,18),0,.6,(0,0,0),3); cv2.putText(i,str(s),(5,18),0,.6,(0,255,255),1); R.append(i)
    while len(R)%cols: R.append(np.zeros((h,w,3),np.uint8))
    cv2.imwrite(out,np.vstack([np.hstack(R[k:k+cols]) for k in range(0,len(R),cols)]),[1,88])
if __name__=='__main__':
    a,b,st=map(int,sys.argv[2:5]); sheet(sys.argv[1],range(a,b,st))
