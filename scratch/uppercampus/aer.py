# shadow-lifted aerial with grid
import sys,cv2,numpy as np
sys.argv=[sys.argv[0]]+sys.argv[1:]
src=open('crop.py').read().split('\nif __name__')[0]; src='\n'.join(l for l in src.splitlines() if not l.startswith('crop(')) ; exec(src)
x0,y0,x1,y1,ppm=map(float,sys.argv[2:7]); im=crop(x0,y0,x1,y1,ppm).copy().astype(np.float32)/255
L=im.mean(2); B=cv2.GaussianBlur(cv2.bilateralFilter(L,9,.15,9),(0,0),ppm*.3); g=np.clip(.42/(B+.03),.8,5.5)[...,None]; im=np.clip(im*g*np.array([.8 ,1.0,1.1])**(np.clip(g-1.5,0,3)/3) ,0,1); im=(im*255).astype(np.uint8)
P=lambda x,y:(int((x-x0)*ppm),int((y1-y)*ppm)); st=int(sys.argv[7]) if len(sys.argv)>7 else 10
for g in range(int(x0//st)*st,int(x1)+1,st): cv2.line(im,P(g,y0),P(g,y1),(255,255,255),1); cv2.putText(im,str(g),(P(g,y1)[0]+2,12),0,.45,(0,255,0),1)
for g in range(int(y0//st)*st,int(y1)+1,st): cv2.line(im,P(x0,g),P(x1,g),(255,255,255),1); cv2.putText(im,str(g),(2,P(x0,g)[1]-2),0,.45,(0,255,0),1)
cv2.imwrite(sys.argv[1],im)
