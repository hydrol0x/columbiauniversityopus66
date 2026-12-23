import cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/edging/'; n=[l.split()[0] for l in open(S+sys.argv[1])]
for k in range(0,len(n),4):
    I=[cv2.resize(cv2.imread(S+'r/'+q+'.jpg'),(1050,700),interpolation=cv2.INTER_AREA) for q in n[k:k+4]]
    while len(I)<4: I.append(np.zeros_like(I[0]))
    [cv2.putText(i,q,(8,30),0,1,(0,255,255),2) for i,q in zip(I,n[k:k+4])]; cv2.imwrite(S+f'q{k//4}.jpg',np.vstack([np.hstack(I[:2]),np.hstack(I[2:])]))
