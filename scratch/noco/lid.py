import numpy as np,cv2
p=np.load('pts.npy'); print(p[:3])
def hist(m,b=.25,lo=30,hi=112,mn=40):
    h,e=np.histogram(p[m][:,2],np.arange(lo,hi,b)); print([(round(float(q),2),int(c)) for q,c in zip(e,h) if c>mn])
x,y=p[:,0],p[:,1]
hist((x>-117)&(x<-99)&(y>143)&(y<198),mn=80)
print('south link'); hist((x>-113)&(x<-103)&(y>134)&(y<140.5),mn=8)
print('north link'); hist((x>-97)&(x<-91)&(y>190.5)&(y<196.5),mn=8)
def hm(x0,y0,x1,y1,c,z0,z1,out,s):
    w,hh=int((x1-x0)/c),int((y1-y0)/c); Z=np.full((hh,w),np.nan)
    i=((x-x0)/c).astype(int); j=((y1-y)/c).astype(int); k=(i>=0)&(i<w)&(j>=0)&(j<hh); o=np.argsort(p[k][:,2]); Z[j[k][o],i[k][o]]=p[k][o][:,2]
    v=np.clip((Z-z0)/(z1-z0),0,1); im=cv2.applyColorMap((np.nan_to_num(v)*255).astype(np.uint8),cv2.COLORMAP_TURBO); im[np.isnan(Z)]=0; im[Z<z0]=(60,60,60); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST); q=s/c
    for g in range(int(np.ceil(x0/5))*5,int(x1)+1,5): cv2.line(im,(int((g-x0)*q),0),(int((g-x0)*q),9999),(255,255,255),1); cv2.putText(im,str(g),(int((g-x0)*q)+2,12),0,.45,(255,255,255),1)
    for g in range(int(np.ceil(y0/5))*5,int(y1)+1,5): cv2.line(im,(0,int((y1-g)*q)),(9999,int((y1-g)*q)),(255,255,255),1); cv2.putText(im,str(g),(0,int((y1-g)*q)-2),0,.45,(255,255,255),1)
    cv2.imwrite(out,im)
hm(-121,130,-80,201,.25,98,109,'lid_roof.png',4); hm(-121,125,-78,201,.25,36,80,'lid_low.png',4)
