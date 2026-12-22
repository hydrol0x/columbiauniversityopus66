"""gal.py OUT w VIEW x0 y0 W H ... : film crops stacked (undistorted 4K pixels), each scaled to w wide"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,cv2,numpy as np
o,w=sys.argv[1],int(sys.argv[2]); a=sys.argv[3:]; R=[]
for i in range(0,len(a),5):
    q=a[i]; x,y,W,H=map(int,a[i+1:i+5]); f,s=F.view(q); im=F.film(f,s)[max(0,y):y+H,max(0,x):x+W]; im=cv2.resize(im,(w,int(im.shape[0]*w/im.shape[1])),interpolation=cv2.INTER_AREA if W>w else cv2.INTER_CUBIC); cv2.putText(im,q,(6,22),0,.7,(0,255,255),2); R.append(im)
cv2.imwrite(o,np.vstack(R))
