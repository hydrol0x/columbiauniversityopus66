import cv2,sys,numpy as np
out=sys.argv[1];cols=int(sys.argv[2]);w=int(sys.argv[3]);T=[]
for s in sys.argv[4:]:
    if '-' in s:
        a,b=s.split('-');st=4
        if ':' in b:b,st=b.split(':')
        L=range(int(a),int(b)+1,int(st))
    else:L=[int(s)]
    for t in L:
        im=cv2.imread(f'../all/f_{t//2+1:04d}.jpg');im=cv2.resize(im,(w,w*9//16),interpolation=cv2.INTER_AREA);cv2.putText(im,str(t),(4,16),0,.5,(0,255,255),1);T.append(im)
while len(T)%cols:T.append(T[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]))
