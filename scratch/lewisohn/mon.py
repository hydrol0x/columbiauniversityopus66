import cv2,numpy as np,sys,glob,os
d='/tmp/claude-0/s/948675706019/scratchpad/lewisohn/r_'+sys.argv[1]; c=int(sys.argv[2]) if len(sys.argv)>2 else 2; s=float(sys.argv[3]) if len(sys.argv)>3 else 1
T=[]
for l in open(d+'/list.txt'):
    n=l.split()[0]
    if len(sys.argv)>4 and n not in sys.argv[4].split(','): continue
    im=cv2.imread(f'{d}/{n}.jpg'); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); cv2.putText(im,n,(6,24),0,.8,(0,255,255),2); T.append(im)
while len(T)%c: T.append(np.zeros_like(T[0]))
cv2.imwrite(d+'/m.jpg',np.vstack([np.hstack(T[k:k+c]) for k in range(0,len(T),c)]),[1,90])
