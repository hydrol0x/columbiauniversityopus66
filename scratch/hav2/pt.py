import cv2,sys,numpy as np
# pt.py PIC x,y,r[:x,y,r] ...  mean RGB of film spot : our spot (pixels of the picture as shown at SCALE)
a=cv2.imread(sys.argv[1]); k=float(sys.argv[2])
for p in sys.argv[3:]:
    r=[]
    for q in p.split(':'):
        x,y,s=[float(t)*k for t in q.split(',')]; m=a[int(y-s):int(y+s),int(x-s):int(x+s)].reshape(-1,3).mean(0)[::-1]; r.append(m)
    print(p,[t.round().astype(int).tolist() for t in r],(r[0]/r[1]).round(2) if len(r)>1 else '')
