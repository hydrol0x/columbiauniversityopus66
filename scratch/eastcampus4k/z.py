# z.py OUT frame x y [w] ... : zoomed windows with a ruler, undistorted 4K pixels
import cv2,sys,numpy as np
o,W=sys.argv[1],int(sys.argv[2]); a=sys.argv[3:]; T=[]
for i in range(0,len(a),3):
    im=cv2.imread(f'und/{a[i]}.jpg'); X,Y=int(a[i+1]),int(a[i+2]); x,y=max(0,X-W//2),max(0,Y-W//2); c=im[y:y+W,x:x+W]; k=800//W; c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    st=10 if W<=120 else 20 if W<=200 else 50
    for q in range((x//st+1)*st,x+W,st): cv2.line(c,((q-x)*k,0),((q-x)*k,8),(0,0,255),2); cv2.putText(c,str(q),((q-x)*k+2,20),0,.45,(0,0,255),1)
    for q in range((y//st+1)*st,y+W,st): cv2.line(c,(0,(q-y)*k),(8,(q-y)*k),(0,0,255),2); cv2.putText(c,str(q),(10,(q-y)*k+4),0,.45,(0,0,255),1)
    cv2.putText(c,a[i],(300,780),0,.7,(0,0,255),2); T.append(c)
cv2.imwrite(o,np.hstack(T),[1,92])
