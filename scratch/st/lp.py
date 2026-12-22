# mean colours of the lion's parts, film | ours, linear ratio
import cv2,numpy as np
w=2560
for n,B in (('446',dict(flank=(1500,690,1640,760),ribs=(1480,730,1640,830),thigh=(1700,700,1840,820),mane=(1250,560,1400,760),leg=(1370,880,1420,980),plinth=(1500,1055,1900,1075))),('440',dict(face=(1610,540,1720,620),mane=(1780,560,1920,740),flank=(2060,640,2160,740),thigh=(2230,640,2280,820),plinth=(1700,1040,2300,1065))),('434',dict(cheek=(1040,480,1120,560),snout=(1010,540,1060,580),mane=(1300,560,1480,860)))):
    a=cv2.imread('L_%s.jpg'%n)
    for k,(x0,y0,x1,y1) in B.items():
        f,o=[t[y0:y1,x0:x1].reshape(-1,3)[:,::-1] for t in (a[:,:w],a[:,w:])]; l=lambda v:((v/255.)**2.2).mean(0); q=l(f)/l(o); print(n,k,'film',f.mean(0).round().astype(int),'ours',o.mean(0).round().astype(int),'ratio',q.round(2))
