import os,sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; os.chdir(S); sys.path.insert(0,S)
import crop as C
G=(255*(np.arange(256)/255.)**.6).astype(np.uint8)
def tick(I,x0,y0,x1,y1,ppm,sx,sy):
    for g in np.arange(np.ceil(x0/sx)*sx,x1,sx): u=int((g-x0)*ppm); cv2.line(I,(u,0),(u,6),(0,255,255),1); cv2.putText(I,f'{g:g}',(u+1,14),0,.36,(0,255,255),1)
    for g in np.arange(np.ceil(y0/sy)*sy,y1,sy): v=int((y1-g)*ppm); cv2.line(I,(0,v),(6,v),(255,255,0),1); cv2.putText(I,f'{g:g}',(8,v+4),0,.36,(0,255,255),1)
    return I
def crop(x0,y0,x1,y1,ppm): return cv2.LUT(C.crop(x0,y0,x1,y1,ppm),G)
def rows(o,x0,x1,Y,h,ppm): cv2.imwrite(o,np.vstack([np.vstack([tick(crop(x0,y-h,x1,y+h,ppm),x0,y-h,x1,y+h,ppm,10,5),np.zeros((4,int((x1-x0)*ppm),3),np.uint8)]) for y in Y]),[1,92])
def cols(o,X,ys,w,ppm):
    P=[]
    for x in X:
        for y0,y1 in ys: I=tick(crop(x-w,y0,x+w,y1,ppm),x-w,y0,x+w,y1,ppm,5,5); P+=[I,np.zeros((I.shape[0],6,3),np.uint8)]
    cv2.imwrite(o,np.hstack(P),[1,92])
if __name__=='__main__':
    Y=[-592,-509,-429,-349,-270,-190,-104.5,61,141,216,300,381]
    rows('markings/ewW.jpg',-340,-115,Y,9,10); rows('markings/ewE.jpg',-120,125,Y[:7],9,10); rows('markings/ewE2.jpg',-120,125,[216,300,381,460],9,10); rows('markings/ewF.jpg',115,310,Y,9,12)
