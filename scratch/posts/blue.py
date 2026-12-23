import cv2,numpy as np
F='/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'; C=[]
for i in range(1,1177):
    im=cv2.imread(F%i); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); m=((hsv[...,0]>100)&(hsv[...,0]<118)&(hsv[...,1]>150)&(hsv[...,2]>70)).astype(np.uint8); m[:40,560:]=0
    n,l,st,c=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3))))
    for k in range(1,n):
        x,y,w,h,a=st[k]
        if 18<a<1500 and w<45 and h<60 and .3<w/h<2.2 and a>.35*w*h:
            r=im[max(0,y-3):y+h+3,max(0,x-6):x+w+6]; h2=cv2.cvtColor(r,cv2.COLOR_BGR2HSV); red=((h2[...,1]>90)&((h2[...,0]<8)|(h2[...,0]>170))).sum(); wh=((h2[...,1]<50)&(h2[...,2]>150)).sum(); C.append((i,x,y,w,h,a,red,wh))
C=[c for c in C if c[6]>3 and c[7]>3]; print(len(C)); T=[]
for i,x,y,w,h,a,r,wh in C[:200]:
    im=cv2.imread(F%i); cx,cy=x+w//2,y+h//2; p=cv2.copyMakeBorder(im,40,40,40,40,cv2.BORDER_CONSTANT)[cy:cy+80,cx:cx+80]; p=cv2.resize(p,(120,120)); cv2.putText(p,str((i-1)*2),(2,12),0,.42,(0,255,255),1); T.append(p)
while len(T)%15: T.append(np.zeros((120,120,3),np.uint8))
cv2.imwrite('blue.jpg',np.vstack([np.hstack(T[i:i+15]) for i in range(0,len(T),15)]))
