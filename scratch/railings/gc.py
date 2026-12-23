# gc.py OUT cellw SEC,U,V,W,H ...: crops of undistorted film with pixel ticks
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/railings'); from geo import *
o,cw=sys.argv[1],int(sys.argv[2]); C=[]
for q in sys.argv[3:]:
    s,U,V,W,H=q.split(','); U,V,W,H=map(int,(U,V,W,H)); i=img(s if ':' in s else 'tour:'+s); x=max(0,U-W//2); y=max(0,V-H//2); c=cv2.resize(i[y:y+H,x:x+W],(cw,int(cw*H/W)),interpolation=cv2.INTER_CUBIC); k=cw/W; st=50 if W<=700 else 100 if W<1500 else 200
    for u in range(x-x%st+st,x+W,st): cv2.line(c,(int((u-x)*k),0),(int((u-x)*k),6),(0,255,255),1); cv2.putText(c,str(u),(int((u-x)*k)-12,18),0,.35,(0,255,255),1)
    for u in range(y-y%st+st,y+H,st): cv2.line(c,(0,int((u-y)*k)),(6,int((u-y)*k)),(0,255,255),1); cv2.putText(c,str(u),(8,int((u-y)*k)+4),0,.35,(0,255,255),1)
    cv2.putText(c,q,(60,34),0,.45,(0,255,0),1); C.append(c)
h=max(c.shape[0] for c in C); n=2 if len(C)>1 else 1; C=[np.vstack([c,np.zeros((h-c.shape[0],cw,3),np.uint8)]) for c in C]
while len(C)%n: C.append(np.zeros((h,cw,3),np.uint8))
cv2.imwrite(o,np.vstack([np.hstack(C[k:k+n]) for k in range(0,len(C),n)]),[1,92])
