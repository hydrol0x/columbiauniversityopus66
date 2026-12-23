import cv2,numpy as np,sys
# gr.py OUT TAGS SEC X0 Y0 X1 Y1 [scale] [step]: crops with pixel rulers side by side
a=sys.argv; s=a[3]; x0,y0,x1,y1=map(int,a[4:8]); f=float(a[8]) if len(a)>8 else 1; st=int(a[9]) if len(a)>9 else 50; r=[]
for t in a[2].split(','):
    c=cv2.resize(cv2.imread(f'k4/tour_{s}_{t}.jpg')[y0:y1,x0:x1],None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC)
    for x in range((x0//st+1)*st,x1,st): u=int((x-x0)*f); cv2.line(c,(u,0),(u,10),(0,255,255),1); cv2.putText(c,str(x),(u+2,22),0,.42,(0,255,255),1)
    for y in range((y0//st+1)*st,y1,st): u=int((y-y0)*f); cv2.line(c,(0,u),(10,u),(0,255,255),1); cv2.putText(c,str(y),(12,u+4),0,.42,(0,255,255),1)
    r+=[c,np.zeros((c.shape[0],6,3),'u1')]
cv2.imwrite(a[1],np.hstack(r) if x1-x0<1.6*(y1-y0) else np.vstack([q for q in r if q.shape[1]>6]),[1,90])
