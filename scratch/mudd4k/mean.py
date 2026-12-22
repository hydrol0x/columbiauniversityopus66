# mean.py PAIR.jpg name:u,v,w,h ...   mean colour film | ours of boxes given in the film half (1920x1080)
import cv2,sys,numpy as np
i=cv2.imread(sys.argv[1]).astype(float); H=i.shape[0]//2
for a in sys.argv[2:]:
    n,b=a.split(':'); u,v,w,h=map(int,b.split(','))
    f=i[v:v+h,u:u+w].mean((0,1))[::-1]; o=i[H+v:H+v+h,u:u+w].mean((0,1))[::-1]; print(f'{n:10s} film',np.round(f).astype(int),'ours',np.round(o).astype(int),'ratio',np.round(f/o,2))
