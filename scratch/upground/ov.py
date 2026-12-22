# ov.py OUT name|air x0 y0 x1 y1 ppm : outlines of outl.py over a mosaic (name: nb ce ch av ke nw te w1) or the aerial
import sys,cv2,numpy as np,subprocess,os
from outl import *
J=dict(nb=(-20,28,46,62,40),ce=(12,-50,46,20,40),ch=(40,-20,120,20,30),av=(40,14,106,80,30),ke=(40,-76,122,-38,30),nw=(-60,40,-30,80,40),te=(-26,-62,46,-28,30))
out,src=sys.argv[1:3]; x0,y0,x1,y1,ppm=map(float,sys.argv[3:8])
if src=='air':
    subprocess.run(['python3','oc.py','upground/tmp_air.jpg',*sys.argv[3:8]],cwd='..'); im=cv2.imread('tmp_air.jpg')
else:
    a=cv2.imread(src+'_raw.png'); X0,Y0,X1,Y1,p=J[src]; M=np.float32([[ppm/p,0,(X0-x0)*ppm],[0,ppm/p,(y1-Y1)*ppm]]); im=cv2.warpAffine(a,M,(int((x1-x0)*ppm),int((y1-y0)*ppm)))
    for g in range(int(np.ceil(x0)),int(x1)+1): cv2.line(im,(int((g-x0)*ppm),0),(int((g-x0)*ppm),im.shape[0]),(200,200,200) if g%5==0 else (90,90,90),1); cv2.putText(im,str(g),(int((g-x0)*ppm)+2,12),0,.4,(0,255,0),1) if g%5==0 else 0
    for g in range(int(np.ceil(y0)),int(y1)+1): cv2.line(im,(0,int((y1-g)*ppm)),(im.shape[1],int((y1-g)*ppm)),(200,200,200) if g%5==0 else (90,90,90),1); cv2.putText(im,str(g),(2,int((y1-g)*ppm)-2),0,.4,(0,255,0),1) if g%5==0 else 0
for c,col in LINES: cv2.polylines(im,[np.int32([[(x-x0)*ppm,(y1-y)*ppm] for x,y in c])],False,col,2,cv2.LINE_AA)
cv2.imwrite(out,im,[1,90])
