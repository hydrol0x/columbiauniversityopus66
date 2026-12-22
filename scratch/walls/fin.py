import cv2,numpy as np,sys,os
W='/tmp/claude-0/s/948675706019/scratchpad/walls/'; A='/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'
def lab(im,t): im=im.copy(); cv2.putText(im,t,(10,30),0,.8,(0,0,0),4); cv2.putText(im,t,(10,30),0,.8,(255,255,255),2); return im
for s in sys.argv[1:]:
    v=cv2.resize(cv2.imread(A%(int(s)//2+1)),(960,540),interpolation=cv2.INTER_CUBIC); T=[lab(v,f'video {s} s')]
    for d,t in (('p_old','before'),('p_new','now')):
        if os.path.exists(W+f'{d}/p{s}.jpg'): T.append(lab(cv2.imread(W+f'{d}/p{s}.jpg'),t))
    cv2.imwrite(W+f'final_{s}.jpg',np.concatenate(T,1),[1,90])
