import numpy as np,cv2
P=np.load('/tmp/claude-0/s/948675706019/scratchpad/cathedral4k/m/pts.npy')
def sec(xs,y0,y1,z0,z1,s,ax=0,t=''):
    k=np.zeros(len(P),bool)
    for a,b in xs: k|=(P[:,ax]>a)&(P[:,ax]<b)
    o=1-ax; q=P[k&(P[:,o]>y0)&(P[:,o]<y1)&(P[:,2]>z0)&(P[:,2]<z1)]; W=int((y1-y0)*s);H=int((z1-z0)*s); im=np.zeros((H,W,3),np.uint8); im[np.clip(((z1-q[:,2])*s).astype(int),0,H-1),np.clip(((q[:,o]-y0)*s).astype(int),0,W-1)]=(255,255,255)
    for y in range(int(np.ceil(y0)),int(y1)+1):
        if y%5==0: cv2.line(im,(int((y-y0)*s),0),(int((y-y0)*s),H),(100,60,0),1); cv2.putText(im,str(y),(int((y-y0)*s)+1,10),0,.35,(0,255,255),1)
    for z in range(int(z0),int(z1)):
        if z%2==0: cv2.line(im,(0,int((z1-z)*s)),(W if z%10==0 else 6,int((z1-z)*s)),(100,60,0),1); cv2.putText(im,str(z),(1,int((z1-z)*s)-1),0,.33,(0,255,0),1)
    cv2.putText(im,t,(30,H-6),0,.45,(255,255,255),1); return im
def plan(x0,x1,y0,y1,z0,z1,s):
    q=P[(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)&(P[:,2]>z0)&(P[:,2]<z1)]
    im=np.zeros((int((y1-y0)*s),int((x1-x0)*s)),np.float32); i=((q[:,0]-x0)*s).astype(int); j=((y1-q[:,1])*s).astype(int); j=np.clip(j,0,im.shape[0]-1); i=np.clip(i,0,im.shape[1]-1); np.add.at(im,(j,i),1); im=np.clip(im*110,0,255).astype(np.uint8); im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
    for x in range(int(x0),int(x1)+1):
        if x%5==0: cv2.line(im,(int((x-x0)*s),0),(int((x-x0)*s),im.shape[0]),(90,60,0) if x%10 else (0,120,120),1); cv2.putText(im,str(x),(int((x-x0)*s)+2,10),0,.38,(0,255,255),1)
    for y in range(int(y0),int(y1)+1):
        if y%5==0: cv2.line(im,(0,int((y1-y)*s)),(im.shape[1],int((y1-y)*s)),(90,60,0),1); cv2.putText(im,str(y),(2,int((y1-y)*s)-2),0,.35,(0,255,0),1)
    cv2.putText(im,f'z {z0}-{z1}',(60,int((y1-y0)*s)-5),0,.45,(255,255,255),1); return im
