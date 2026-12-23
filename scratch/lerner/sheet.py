import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'
out=sys.argv[1]; cols=int(sys.argv[2]); w=int(sys.argv[3]); secs=[int(x) for x in sys.argv[4:]]
t=[]
for s in secs:
    im=cv2.imread(f'{S}/all/f_{s//2+1:04d}.jpg'); im=cv2.resize(im,(w,w*9//16),interpolation=cv2.INTER_AREA if w<640 else cv2.INTER_CUBIC); cv2.putText(im,str(s),(6,20),0,.6,(0,0,255),2); t.append(im)
while len(t)%cols: t.append(np.zeros_like(t[0]))
cv2.imwrite(out,np.vstack([np.hstack(t[i:i+cols]) for i in range(0,len(t),cols)]),[1,90])
