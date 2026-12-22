import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/uppercampus'); sys.path.insert(0,'tools')
import pic,cv2,numpy as np
o=sys.argv[1]; S=sys.argv[2:]; cv2.imwrite(o,np.vstack([(lambda c,s:(cv2.putText(c,s,(60,40),0,.8,(0,200,255),2),c)[1])(pic.one(s,None,2),s) for s in S]))
