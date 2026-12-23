import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
out,film,n,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); ids=[int(x) for x in sys.argv[5:]]
if len(ids)==3 and ids[2]<0: ids=list(range(ids[0],ids[1]+1,-ids[2]))
T=[]
for i in ids:
    im=cv2.imread(f'{S}{film}/f_{i:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_4)
    if im is None: continue
    im=cv2.resize(im,(w,w*9//16)); cv2.putText(im,str(i),(5,20),0,.6,(0,255,255),2); T.append(im)
while len(T)%n: T.append(T[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+n]) for k in range(0,len(T),n)]))
