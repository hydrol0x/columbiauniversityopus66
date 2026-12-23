import cv2,numpy as np
from cam import *
def plan(img,name,z,x0,x1,y0,y1,s,out):
    i=cv2.imread(img); H=int((y1-y0)/s); W=int((x1-x0)/s)
    X,Y=np.meshgrid(x0+(np.arange(W)+.5)*s,y1-(np.arange(H)+.5)*s)
    c=[(0,0),(W-1,0),(W-1,H-1),(0,H-1)]; src=np.float32(c); dst=np.float32([px(name,(X[v,u],Y[v,u],z),k=1) for u,v in c])
    M=cv2.getPerspectiveTransform(src,dst); r=cv2.warpPerspective(i,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    for g in range(int(np.ceil(x0/2))*2,int(x1)+1,2): cv2.line(r,(int((g-x0)/s),0),(int((g-x0)/s),H),(0,255,255) if g%10==0 else (90,200,200),1); cv2.putText(r,str(g),(int((g-x0)/s)+2,12),0,.4,(0,255,0),1)
    for g in range(int(np.ceil(y0/2))*2,int(y1)+1,2): v=int((y1-g)/s); cv2.line(r,(0,v),(W,v),(0,255,255) if g%10==0 else (90,200,200),1); cv2.putText(r,str(g),(2,v-2),0,.4,(0,255,0),1)
    cv2.imwrite(out,r,[1,88])
if __name__=='__main__':
    plan('r1_276.jpg','d276',43.7,212,233,-91,-55,.025,'pl276.jpg')
    plan('r1_270.jpg','d270',43.75,216,233,-70,-41,.025,'pl270.jpg')
