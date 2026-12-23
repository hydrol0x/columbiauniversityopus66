import cv2,numpy as np,sys; V=sys.argv[1]; H=sys.argv[2:]; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); sys.argv=['x']
import film as F
G='/tmp/claude-0/s/948675706019/scratchpad/glass2/'; f=cv2.resize(F.film(*F.view('kid:938')),(1920,1080),interpolation=3)
L=[('film',f)]+[(h,cv2.imread(G+V+'/kid_0938_%s.png'%h)) for h in H]; r=[]
for n,i in L: i=i[0:800,0:1250].copy(); cv2.putText(i,n,(12,40),0,1.2,(0,0,0),6); cv2.putText(i,n,(12,40),0,1.2,(255,255,255),2); r.append(i)
while len(r)%2: r.append(r[0]*0)
cv2.imwrite(G+'c2.jpg',np.vstack([np.hstack(r[k:k+2]) for k in range(0,len(r),2)]),[1,92])
