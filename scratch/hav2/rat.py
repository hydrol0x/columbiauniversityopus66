# rat.py PIC K name:x,y,w,h:x,y,w,h ...  median sRGB film, ours and the linear ratio film/ours (pixels as shown, K = scale to the picture)
import cv2,numpy as np,sys
lin=lambda c:np.where(c/255<=.04045,c/255/12.92,((c/255+.055)/1.055)**2.4)
a=cv2.imread(sys.argv[1])[...,::-1].astype(float); k=float(sys.argv[2])
for s in sys.argv[3:]:
    n,p,q=s.split(':'); r=[]
    for t in (p,q): x,y,w,h=map(float,t.split(',')); r.append(np.median(a[int((y-h)*k):int((y+h)*k),int((x-w)*k):int((x+w)*k)].reshape(-1,3),0))
    print('%-16s'%n,r[0].astype(int),r[1].astype(int),(lin(r[0])/lin(r[1])).round(2))
