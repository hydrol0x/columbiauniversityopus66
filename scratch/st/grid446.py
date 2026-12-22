from lnp import *
c=cam(446); BIG=3840; f=film4(446,55.5,BIG,2160); B=basis(c[3],c[4],c[6]); F=1080/math.tan(math.radians(c[5]/2)); 
def pr(p): q=B@(np.array(p,float)-np.array(c[:3])); return q[0]/q[2]*F+BIG/2,q[1]/q[2]*F+1080
x0,y0=pr((.22,-1.5,3.05)); x1,y1=pr((.22,1.5,1.2)); x0,y0,x1,y1=[int(a) for a in (x0,y0,x1,y1)]; k=1800/(x1-x0); im=cv2.resize(f[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
for y in np.arange(-1.4,1.5,.1):
    a=pr((.22,y,3.05)); b=pr((.22,y,1.2)); cv2.line(im,(int((a[0]-x0)*k),int((a[1]-y0)*k)),(int((b[0]-x0)*k),int((b[1]-y0)*k)),(0,255,255) if abs(y*5-round(y*5))<.01 else (0,120,120),1); cv2.putText(im,'%.1f'%y,(int((a[0]-x0)*k),12),0,.4,(0,0,255),1)
for z in np.arange(1.2,3.05,.1):
    a=pr((.22,-1.5,z)); b=pr((.22,1.5,z)); cv2.line(im,(int((a[0]-x0)*k),int((a[1]-y0)*k)),(int((b[0]-x0)*k),int((b[1]-y0)*k)),(0,255,255) if abs(z*5-round(z*5))<.01 else (0,120,120),1); cv2.putText(im,'%.1f'%z,(2,int((a[1]-y0)*k)),0,.4,(0,0,255),1)
cv2.imwrite('g446.jpg',im); print(im.shape)
