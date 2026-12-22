import cv2,numpy as np,sys
# tsheet.py OUT names...: each row whole tile | 1:1 crop | height crop | old layer
r=[]
for n in sys.argv[2:]:
    c=cv2.imread(f'tex/{n}_c.jpg');h=cv2.imread(f'tex/{n}_h.jpg');b=cv2.imread(f'tex_before/{n}_c.jpg');S=480;f=lambda q:cv2.resize(q,(S,S),interpolation=cv2.INTER_AREA)
    r.append(np.hstack([f(c),c[300:300+S,300:300+S],h[300:300+S,300:300+S],f(b) if b is not None else 0*f(c)]))
cv2.imwrite(sys.argv[1],np.vstack(r))
