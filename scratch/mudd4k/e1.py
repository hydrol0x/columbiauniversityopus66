import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k'); from rect import *
V=[('feb21',708),('feb21',712),('feb21',716),('feb21',720),('kid',1160),('kid',1180)]
o=[rect(f,s,(46.0,166.5),0,-.3,6.5,45.8,50.6,7.5,.5) for f,s in V]
cv2.imwrite(S+'mudd4k/e1.jpg',np.vstack([np.hstack(o[k:k+2]) for k in (0,2,4)]))
o=[rect(f,s,(52.0,167.0),-90,0,7.2,45.8,50.6,7.5,.5) for f,s in V]
cv2.imwrite(S+'mudd4k/e1p.jpg',np.vstack([np.hstack(o[k:k+2]) for k in (0,2,4)]))
