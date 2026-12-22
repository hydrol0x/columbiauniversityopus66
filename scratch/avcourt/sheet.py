import cv2,numpy as np,sys
P='/tmp/claude-0/s/948675706019/scratchpad/avcourt/pv/'; o=sys.argv[1]; L=sys.argv[2:]; R=[]
for n in L:
    i=cv2.imread(P+n+'.png'); h,w=i.shape[:2]; k=640/max(h,w); i=cv2.resize(i,None,fx=k,fy=k); c=np.zeros((640,640,3),np.uint8); c[:i.shape[0],:i.shape[1]]=i; R.append(c)
while len(R)%3: R.append(R[0]*0)
cv2.imwrite(P+'../c/'+o,np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R),3)]))
