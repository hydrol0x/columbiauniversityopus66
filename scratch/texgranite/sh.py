import cv2,numpy as np,os,sys
S='/tmp/claude-0/s/948675706019/scratchpad/'; F=os.environ.get('FULL',S+'full/')
r=[]
for s in map(int,sys.argv[2].split(',')):
    p=F+f'{s:04d}.png'
    if os.path.exists(p): i=cv2.imread(p); cv2.putText(i,str(s),(5,20),0,.6,(0,255,255),2); r.append(i)
    else: print('no',s)
cv2.imwrite(sys.argv[1],np.vstack(r))
