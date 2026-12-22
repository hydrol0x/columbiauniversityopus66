"""mm.py a.jpg name=x,y,w,h[;x2,y2] ... : mean colour of a patch of the film half and of ours (other place allowed), linear ratio film/ours"""
import sys,cv2,numpy as np
i=cv2.imread(sys.argv[1])[:,:,::-1]; W=(i.shape[1]-6)//2; lin=lambda c: np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
for q in sys.argv[2:]:
    n,r=q.split('='); a,*b=r.split(';'); x,y,w,h=map(int,a.split(',')); X,Y=map(int,b[0].split(',')) if b else (x,y)
    f=i[y:y+h,x:x+w].reshape(-1,3)/255.; o=i[Y:Y+h,W+6+X:W+6+X+w].reshape(-1,3)/255.; f,o=[np.median(k,0) for k in (f,o)]
    print(f'{n:12} film {(f*255).astype(int)} ours {(o*255).astype(int)} ratio {np.round(lin(f)/lin(o),2)}')
