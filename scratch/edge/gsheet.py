import cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/edge/'; n=sys.argv[1]; c=lambda n,x0,y0,x1,y1:np.vstack([cv2.imread(S+'m4/'+n)[y0:y1,x0:x1],cv2.imread(S+'m4/'+n)[1080+y0:1080+y1,x0:x1]])
A=np.hstack([c('tour_0172.jpg',950,640,1590,1080),c('tour_0204.jpg',0,600,640,1040),c('tour_0420.jpg',500,640,1140,1080)]); g=[]
for i in range(1,7):
    x=cv2.imread(S+'g%s/a%d.jpg'%(n,i)); g.append(np.zeros((360,640,3),np.uint8) if x is None else cv2.resize(x,(640,360),interpolation=3))
cv2.imwrite(S+'gr.jpg',np.vstack([A,np.hstack(g[:3]),np.hstack(g[3:])]),[1,90])
