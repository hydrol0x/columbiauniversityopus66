# sheet.py OUT W a.jpg b.jpg ... : stack pictures scaled to W wide
import sys,cv2,numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/steps4k/'; W=int(sys.argv[2]); o=[]
for n in sys.argv[3:]:
    i=cv2.imread(D+n+('' if '.' in n else '.jpg')); i=cv2.resize(i,None,fx=W/i.shape[1],fy=W/i.shape[1],interpolation=cv2.INTER_AREA); cv2.putText(i,n,(8,24),0,.8,(0,255,255),2); o.append(i)
cv2.imwrite(D+sys.argv[1],np.vstack(o),[1,92])
