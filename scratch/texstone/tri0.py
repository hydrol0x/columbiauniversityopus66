import cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/'; r=[]
for s in sys.argv[2:]:
    a=cv2.imread(S+f'texstone/shots0/{int(s):04d}.png'); b=cv2.imread(S+f'texstone/shots/{int(s):04d}.png'); i=np.hstack([a[:,:640],a[:,640:],b[:,640:]]); cv2.putText(i,s+' film | before | after',(8,20),0,.6,(0,255,255),2); r.append(i)
cv2.imwrite(sys.argv[1],np.vstack(r),[cv2.IMWRITE_JPEG_QUALITY,92])
