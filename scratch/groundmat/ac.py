import cv2,numpy as np,sys
def ac(p,x0,y0,x1,y1,out,ppm=200):
    im=cv2.imread(p)[y0:y1,x0:x1].astype(np.float32).mean(-1);im-=cv2.GaussianBlur(im,(0,0),20);im/=np.sqrt(cv2.GaussianBlur(im*im,(0,0),25))+1;w=np.outer(np.hanning(im.shape[0]),np.hanning(im.shape[1]));im*=w
    F=np.fft.fft2(im,(1024,1024));A=np.fft.fftshift(np.fft.ifft2(abs(F)**2).real);A/=A.max();c=A[512-150:512+151,512-150:512+151];cv2.imwrite(out,cv2.resize((np.clip(c*2+.5,0,1)*255).astype(np.uint8),None,fx=3,fy=3))
    pk=(c==cv2.dilate(c,np.ones((9,9))))&(c>.03);ys,xs=np.where(pk);o=sorted([(-c[y,x],round((x-150)/ppm,3),round((150-y)/ppm,3)) for y,x in zip(ys,xs)])[:15];print([(round(-a,2),x,y,round(float(np.hypot(x,y)),3),round(float(np.degrees(np.arctan2(y,x)))) ) for a,x,y in o])
if __name__=='__main__':
    ac('o192.jpg',300,300,640,560,'ac1.png');ac('o192.jpg',560,80,800,300,'ac2.png')
    ac('o180.jpg',480,330,680,560,'ac3.png');ac('o180.jpg',830,170,1030,420,'ac4.png')
