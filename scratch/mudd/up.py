import sys,cv2,numpy as np
sys.path.insert(0,'tools'); import video_match as V
r=[]
for s in sys.argv[2:]:
    a=V.undistort(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)),V.FOV,V.K1); a=cv2.resize(a,None,fx=2.4,fy=2.4,interpolation=cv2.INTER_CUBIC)
    for x in range(0,640,40): cv2.line(a,(int(x*2.4),0),(int(x*2.4),6 if x%80 else 864),(0,255,255),1); cv2.putText(a,str(x),(int(x*2.4)+2,16),0,.4,(0,0,255),1)
    for y in range(0,360,40): cv2.line(a,(0,int(y*2.4)),(6 if y%80 else 1536,int(y*2.4)),(0,255,255),1); cv2.putText(a,str(y),(2,int(y*2.4)+12),0,.4,(0,0,255),1)
    r.append(a)
cv2.imwrite(sys.argv[1],np.vstack(r))
