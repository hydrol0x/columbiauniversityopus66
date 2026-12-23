import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/sgrounds/'
d,out,*L=sys.argv[1:]; ims=[]
for s in L:
    i=cv2.imread(f'{S}{d}/tour_{int(s):04d}.jpg'); a,b=i[:1080],i[1080:]
    f=lambda x: cv2.resize(x[230:1080],(960,425),interpolation=cv2.INTER_AREA)
    k=np.vstack([f(a),f(b)]); cv2.putText(k,s,(6,26),0,.9,(0,255,255),2); ims.append(k)
if len(ims)%2: ims.append(ims[0]*0)
cv2.imwrite(S+out,np.vstack([np.hstack(ims[i:i+2]) for i in range(0,len(ims),2)]),[1,90])
