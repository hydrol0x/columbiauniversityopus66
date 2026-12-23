# z.py OUT q@U,V[,w] ... : native cut-outs round U V with a pixel scale; 4 to a row
import sys,cv2,numpy as np
from gp import *
from tmark import gz2,F,v,tables,_z
import math
C={}; R=[]
for a in sys.argv[2:]:
    q,r=a.split('@'); r=list(map(int,r.split(','))); U,V=r[:2]; w=r[2] if len(r)>2 else 480; h=w*5//8
    if q not in C: f,s=F.view(q); C[q]=F.film(f,s)
    u=C[q]; u=np.pad(u,((400,400),(400,400),(0,0))); c=u[V-h//2+400:V-h//2+h+400,U-w//2+400:U-w//2+w+400].copy(); k=480/w; c=cv2.resize(c,(480,300),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
    st=50 if w<=600 else 100
    for g in range((U-w//2)//st*st+st,U+w//2,st): x=int((g-U+w//2)*k); cv2.line(c,(x,0),(x,5),(0,255,255),1); cv2.putText(c,str(g),(x-14,17),0,.38,(0,255,255),1,cv2.LINE_AA)
    for g in range((V-h//2)//st*st+st,V+h//2,st): y=int((g-V+h//2)*k); cv2.line(c,(0,y),(5,y),(0,255,255),1); cv2.putText(c,str(g),(8,y+4),0,.38,(0,255,255),1,cv2.LINE_AA)
    cv2.putText(c,q,(350,290),0,.55,(0,0,0),4); cv2.putText(c,q,(350,290),0,.55,(80,255,80),1,cv2.LINE_AA); R.append(c)
while len(R)%4: R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[k:k+4]) for k in range(0,len(R),4)]),[1,92])
