import cv2,numpy as np,sys,os
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
f,a,b,st,n,w,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),sys.argv[7]
q=[]
for s in range(a,b,st):
    p=f'{S}{f}/f_{s//2+1:04d}.jpg'
    if not os.path.exists(p): continue
    i=cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_4); i=cv2.resize(i,(w,w*9//16),interpolation=cv2.INTER_AREA); q.append(cv2.putText(i,f'{s}',(4,20),0,.6,(0,255,255),2))
while len(q)%n: q.append(q[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(q[i:i+n]) for i in range(0,len(q),n)]))
