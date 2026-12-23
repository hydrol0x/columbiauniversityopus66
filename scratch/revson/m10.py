from zoom import zoom
import cv2,numpy as np
a=zoom(1100,40,30,360,260,4,20); b=zoom(1104,150,60,470,290,4,20); c=zoom(1116,0,0,240,230,4,20)
h=max(a.shape[0],b.shape[0],c.shape[0])
cv2.imwrite('q2.jpg',np.vstack([a,b]),[1,90]); cv2.imwrite('q3.jpg',c,[1,90]); print(a.shape,b.shape,c.shape)
