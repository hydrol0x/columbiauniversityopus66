import cv2,numpy as np
def grid(i,x0,y1,ppm):
    for k in range(int(np.ceil(x0)),int(x0+i.shape[1]/ppm)+1):
        x=int((k-x0)*ppm); cv2.line(i,(x,0),(x,i.shape[0]),(0,255,255) if k%5 else (0,0,255),1); cv2.putText(i,str(k),(x+2,12),0,.42,(0,255,0),1)
    for k in range(int(np.floor(y1)),int(y1-i.shape[0]/ppm)-1,-1):
        y=int((y1-k)*ppm); cv2.line(i,(0,y),(i.shape[1],y),(0,255,255) if k%5 else (0,0,255),1); cv2.putText(i,str(k),(2,y-2),0,.42,(0,255,0),1)
    return i
