import cv2,numpy as np,sys
# qq.py OUT DIRS n...: film | dirs
o,D=sys.argv[1],sys.argv[2].split(','); r=[]
for n in sys.argv[3:]:
    row=[]
    for k,d in enumerate(D):
        i=cv2.imread(f'{d}/{n}.png'); w=i.shape[1]//2
        if k==0: a=i[:,:w].copy(); cv2.putText(a,n,(8,24),0,.7,(0,255,255),2); row.append(a)
        row.append(i[:,w:])
    r.append(np.hstack(row))
m=np.vstack(r); f=min(1,1900/m.shape[1]); cv2.imwrite(o,cv2.resize(m,None,fx=f,fy=f,interpolation=cv2.INTER_AREA),[1,93])
