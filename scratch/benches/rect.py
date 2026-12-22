exec(open('ba2.py').read()); import cv2
D='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
def top(n,fr,x0,x1,y0,y1,z,ppm=200,out='r.jpg'):
    c=dict(zip(N,C))[n]; f,k1,ff,p,_=V[n]; im=cv2.imread(D+fr); w,h=int((x1-x0)*ppm),int((y1-y0)*ppm); gx,gy=np.meshgrid(x0+(np.arange(w)+.5)/ppm,y1-(np.arange(h)+.5)/ppm); A=np.stack([gx,gy,np.full_like(gx,z)],-1).reshape(-1,3); X=(A-c[3:6])@Ro.from_rotvec(c[:3]).as_matrix().T; xy=X[:,:2]/X[:,2:]; r2=(xy**2).sum(1,keepdims=True); uv=(xy*(1+k1*r2)*f*c[6]+[1920,1080]).reshape(h,w,2).astype(np.float32); t=cv2.remap(im,uv[...,0],uv[...,1],cv2.INTER_CUBIC)
    for i in range(int((x1-x0)*10)+1): cv2.line(t,(int(i*ppm/10),h-1),(int(i*ppm/10),h-(20 if i%5 else 40)),(0,255,255),1)
    for i in range(int((y1-y0)*10)+1): cv2.line(t,(0,h-int(i*ppm/10)),(20 if i%5 else 40,h-int(i*ppm/10)),(0,255,255),1)
    cv2.imwrite(out,t)
top('oct1912','oct23/f_0957.jpg',-1.6,1.4,-1.6,.6,0,400,'r1.jpg')
def top2(n,im,x0,x1,y0,y1,ppm,out):
    c=dict(zip(N,C))[n]; f,k1,ff,p,_=V[n]; w,h=int((x1-x0)*ppm),int((y1-y0)*ppm); gx,gy=np.meshgrid(x0+(np.arange(w)+.5)/ppm,y1-(np.arange(h)+.5)/ppm); A=np.stack([gx,gy,np.zeros_like(gx)],-1).reshape(-1,3); X=(A-c[3:6])@Ro.from_rotvec(c[:3]).as_matrix().T; xy=X[:,:2]/X[:,2:]; r2=(xy**2).sum(1,keepdims=True); uv=(xy*(1+k1*r2)*f*c[6]+[1920,1080]).reshape(h,w,2).astype(np.float32); t=cv2.remap(im,uv[...,0],uv[...,1],cv2.INTER_CUBIC); cv2.imwrite(out,t); g=cv2.cvtColor(t,6).astype(float); g-=cv2.GaussianBlur(g,(0,0),ppm*.05); g=np.clip(g,-30,30); F_=np.abs(np.fft.fft2(g,s=(2048,2048)))**2; ac=np.fft.ifft2(F_).real; ac/=ac[0,0]; m=int(.45*ppm); a=np.fft.fftshift(ac)[1024-m:1024+m,1024-m:1024+m]; from scipy.ndimage import maximum_filter; pk=np.argwhere((a==maximum_filter(a,size=int(.03*ppm)))&(a>.05)); pk=sorted([(round(float(a[y,x]),2),round((x-m)/ppm,3),round((m-y)/ppm,3)) for y,x in pk if (x>m or (x==m and y<m))],reverse=True)[:14]; print(n,pk)
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as Fm; Fm.lens('tour')
top2('oct1912',cv2.imread(D+'oct23/f_0957.jpg'),-1.4,1.4,-1.7,-.5,400,'r2.jpg')
top2('tour440',Fm.film('tour','440'),-1.2,1.2,-1.6,-.4,400,'r3.jpg')
top2('tour276',Fm.film('tour','276'),-1.4,1.2,-1.8,-1.0,400,'r4.jpg')
