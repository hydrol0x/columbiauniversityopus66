import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/refvid/'; o=sys.argv[1]; R=[]
for q in sys.argv[2:]:
    f,s,u,v,w=q.split(':'); u,v,w=int(u),int(v),int(w); i=cv2.imread('%s%s/f_%04d.jpg'%(S,f,int(s)//2+1)); h=w*9//16; x=min(max(0,u-w//2),3840-w); y=min(max(0,v-h//2),2160-h); i=cv2.resize(i[y:y+h,x:x+w],(960,540),interpolation=cv2.INTER_AREA if w>960 else cv2.INTER_CUBIC); cv2.putText(i,q,(8,26),0,.8,(0,255,255),2); R.append(i)
while len(R)%2: R.append(R[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R),2)]),[1,90])
