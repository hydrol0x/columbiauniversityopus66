import cv2,numpy as np,sys
def go(n,boxes):
    u=cv2.imread('u_%s.png'%n).astype(float); r=cv2.imread('r_%s.png'%n).astype(float); idm=np.load('id_%s.npy'%n)[...,0].astype(int)-1
    for nm,(x0,x1,y0,y1) in boxes.items():
        w=np.zeros(idm.shape,bool); w[y0:y1,x0:x1]=1
        for m,mn,er in ((0,'brick',7),(4,'stone',7),(28,'sash',1),(11,'copper',3),(29,'glass',5),(30,'glass',5),(8+26,'x',3)):
            k=cv2.erode(((idm==m)&w).astype(np.uint8),np.ones((er,er)))>0
            if k.sum()<60: continue
            a=np.median(u[k],0)[::-1]; b=np.median(r[k],0)[::-1]; print('%-5s %-10s %-6s %5d foot %3d %3d %3d render %3d %3d %3d ratio %.2f %.2f %.2f'%(n,nm,mn,k.sum(),*a,*b,*((a/b)**2.2)))
go('522',{'E':(525,745,20,480),'E up':(525,745,20,120),'main':(130,520,20,190)}); go('509',{'E':(925,1110,130,480),'M':(600,900,190,500),'attic':(655,830,150,200),'dome':(715,775,102,130)})
