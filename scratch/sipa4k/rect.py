# top view of film and ours: rect.py OUT VIEW x0 y0 x1 y1 pxperm z
import sys,json; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/sipa4k'); from ba import *
import cv2
out,view=sys.argv[1:3]; x0,y0,x1,y1,s,z=map(float,sys.argv[3:9]); B=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/sipa4k/ba.json'))['c']; c=np.array(B[view])
a=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/sipa_big/u_'+view.replace(':','_')+'.png'); print(None if a is None else a.shape)
p=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/sipa4k/p1/%s_%04d.jpg'%(view.split(':')[0],int(view.split(':')[1])))
C=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; I=np.float32([proj(c,(*q,z)) for q in C]); W,H=int((x1-x0)*s),int((y1-y0)*s); O=np.float32([(0,H),(W,H),(W,0),(0,0)])
r=[]
if a is not None: k=a.shape[1]/3840; r.append(cv2.warpPerspective(a,cv2.getPerspectiveTransform(I*k,O),(W,H)))
h=p[1080:] ; k=1920/3840; r.append(cv2.warpPerspective(h,cv2.getPerspectiveTransform(np.float32(I*k),O),(W,H)))
cv2.imwrite(out,np.hstack(r))
