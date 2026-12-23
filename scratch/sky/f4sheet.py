import cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/sky/'; d=sys.argv[1]; out=sys.argv[2]
def boost(i): f=i.astype(np.float32); m=cv2.GaussianBlur(f,(0,0),90); return np.clip((f-m)*3+m*.0+128,0,255).astype(np.uint8)
R=[]
for s in sys.argv[3:]:
    i=cv2.imread(f'{S}{d}/tour_{int(s):04d}.jpg'); 
    if i is None: i=cv2.imread(f'{S}{d}/tour_{s}.jpg')
    h=i.shape[0]//2; a,b=i[:h],i[-h:]; a,b=[cv2.resize(x,(960,540),interpolation=cv2.INTER_AREA)[:400] for x in (a,b)]; cv2.putText(a,s,(8,30),0,.9,(0,0,255),2); R.append(np.hstack([a,b]))
cv2.imwrite(S+out,np.vstack(R),[1,92])
