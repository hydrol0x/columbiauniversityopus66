# fin.py OUT RENDERJPG SEC : frame | render | blend from a rend.py 4-panel jpg
import cv2,sys,numpy as np
o=sys.argv[1]; R=[]
for a in sys.argv[2:]:
    i=cv2.imread(a); f=i[0:360,0:640]; r=i[360:720,0:640]; R.append(np.hstack([f,np.zeros((360,6,3),np.uint8),r]))
cv2.imwrite(o,np.vstack(R),[cv2.IMWRITE_JPEG_QUALITY,92])
