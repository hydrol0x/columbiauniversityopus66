import numpy as np,cv2,sys
p=np.load('mudd/p.npy')
def hm(x0,x1,y0,y1,lo,hi,out,c=.25,s=5,mode='max',lab=4):
    m=(p[:,0]>x0)&(p[:,0]<x1)&(p[:,1]>y0)&(p[:,1]<y1); q=p[m]; q=q[np.argsort(q[:,2] if mode=='max' else -q[:,2])]; w=int((x1-x0)/c); h=int((y1-y0)/c); H=np.full((h,w),np.nan)
    H[((y1-q[:,1])/c).astype(int).clip(0,h-1),((q[:,0]-x0)/c).astype(int).clip(0,w-1)]=q[:,2]
    g=np.nan_to_num((H-lo)/(hi-lo),nan=0).clip(0,1)*255; im=cv2.applyColorMap(g.astype(np.uint8),cv2.COLORMAP_TURBO); im[np.isnan(H)]=0; im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST)
    for x in range(int(x0),int(x1)+1,lab): X=int((x-x0)/c*s); cv2.line(im,(X,0),(X,8),(255,255,255),1); cv2.putText(im,str(x),(X+2,20),0,.45,(255,255,255),1)
    for y in range(int(y0),int(y1)+1,2): Y=int((y1-y)/c*s); cv2.line(im,(0,Y),(8,Y),(255,255,255),1); cv2.putText(im,str(y),(10,Y+5),0,.4,(255,255,255),1)
    # print heights as numbers each 2 m
    for x in np.arange(x0+1,x1,2.):
        for y in np.arange(y0+1,y1,2.):
            a=H[int((y1-y)/c),int((x-x0)/c)]
            if not np.isnan(a): cv2.putText(im,f'{a:.1f}',(int((x-x0)/c*s)-14,int((y1-y)/c*s)+4),0,.33,(0,0,0),2); cv2.putText(im,f'{a:.1f}',(int((x-x0)/c*s)-14,int((y1-y)/c*s)+4),0,.33,(255,255,255),1)
    cv2.imwrite(out,im)
if __name__=='__main__':
    hm(34,116,170,198,82,104,'mudd4k/H1.png',s=6,c=.25)
    hm(26,56,160,200,45,54,'mudd4k/H2.png',s=10)
    hm(28,124,190,206,30,50,'mudd4k/H3.png',s=5)
