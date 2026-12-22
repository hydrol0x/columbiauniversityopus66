import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
o=sys.argv[1]; n=int(sys.argv[2]); W=int(sys.argv[3]); q=[]
for v in sys.argv[4:]:
    f,s=v.split(':'); i=cv2.imread(f'{S}{f}/f_{int(s)//2+1:04d}.jpg')
    if i is None: i=np.zeros((90,160,3),np.uint8)
    i=cv2.resize(i,(W,W*9//16),interpolation=cv2.INTER_AREA); cv2.putText(i,v,(6,26),0,.8,(0,0,0),4); cv2.putText(i,v,(6,26),0,.8,(0,255,255),2); q.append(i)
while len(q)%n: q.append(q[-1]*0)
cv2.imwrite(o,np.vstack([np.hstack(q[k:k+n]) for k in range(0,len(q),n)]),[1,88])
