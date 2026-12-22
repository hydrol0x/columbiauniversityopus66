import numpy as np,cv2,sys
S='/tmp/claude-0/s/948675706019/scratchpad'; q=np.load(S+'/northplaza/pts.npy')
def zmap(out,x0,y0,x1,y1,c,lo,hi,sc,mode='max',cap=60,g=5):
    w,h=int((x1-x0)/c),int((y1-y0)/c); Z=np.full((h,w),np.nan); m=(q[:,0]>x0)&(q[:,0]<x1)&(q[:,1]>y0)&(q[:,1]<y1)&(q[:,2]<cap)
    for x,y,z in q[m][:,:3]:
        i,j=int((x-x0)/c),int((y1-y)/c)
        if j<h and i<w and not (Z[j,i]>=z if mode=='max' else Z[j,i]<=z): Z[j,i]=z
    v=np.clip((Z-lo)/(hi-lo),0,1); im=cv2.applyColorMap((np.nan_to_num(v)*255).astype(np.uint8),cv2.COLORMAP_TURBO); im[np.isnan(Z)]=0; im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_NEAREST); k=sc/c
    for x in range(int(np.ceil(x0/g))*g,int(x1)+1,g): cv2.putText(im,str(x),(int((x-x0)*k)+2,12),0,.45,(255,255,255),1); cv2.line(im,(int((x-x0)*k),0),(int((x-x0)*k),im.shape[0]),(255,255,255),1)
    for y in range(int(np.ceil(y0/g))*g,int(y1)+1,g): cv2.putText(im,str(y),(0,int((y1-y)*k)-2),0,.45,(255,255,255),1); cv2.line(im,(0,int((y1-y)*k)),(im.shape[1],int((y1-y)*k)),(255,255,255),1)
    cv2.imwrite(out,im)
if __name__=='__main__':
    a=sys.argv; zmap(a[1],*map(float,a[2:9]),int(a[9]),a[10] if len(a)>10 else 'max',float(a[11]) if len(a)>11 else 60)
