import cv2,numpy as np,sys
F='/tmp/claude-0/s/948675706019/scratchpad/all'; C='/tmp/claude-0/s/948675706019/scratchpad/chapelcourt/'
S=[int(x) for x in sys.argv[3:]]; n=int(sys.argv[2]); w,h=(640,360) if n==2 else (512,288)
im=[]
for s in S:
    a=cv2.resize(cv2.imread(f'{F}/f_{s//2+1:04d}.jpg'),(w,h),interpolation=cv2.INTER_AREA); cv2.putText(a,str(s),(6,h-8),0,.6,(0,255,255),2); im.append(a)
while len(im)%n: im.append(im[0]*0)
cv2.imwrite(C+sys.argv[1],np.vstack([np.hstack(im[k:k+n]) for k in range(0,len(im),n)]))
