import cv2,und,sys,numpy as np
out=[]
for a in sys.argv[2:]:
    s,x0,y0,x1,y1=[int(v) for v in a.split(',')]; im=cv2.resize(und.und(s),(1280,720),interpolation=cv2.INTER_AREA) if und.und(s).shape[1]<1280 else und.und(s); k=im.shape[1]/1280; c=im[int(y0*k):int(y1*k),int(x0*k):int(x1*k)]; c=cv2.resize(c,(1500,int(1500*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_CUBIC); c=np.clip(c.astype(np.float32)*1.25,0,255).astype(np.uint8); out.append(c)
cv2.imwrite(sys.argv[1],np.vstack(out),[1,88])
