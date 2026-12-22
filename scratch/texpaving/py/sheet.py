import cv2,numpy as np,sys
X='/tmp/claude-0/s/948675706019/scratchpad/texpaving/'
out=sys.argv[1]; L=[]
for s in map(int,sys.argv[2].split(',')):
    a=cv2.imread(X+f'shots/{s:04d}.png'); b=cv2.imread(X+f'../full/{s:04d}.png')
    b=np.zeros((360,640,3),np.uint8) if b is None else b[:,640:]
    r=np.hstack([a[:,:640],b,a[:,640:]])[130:]; cv2.putText(r,str(s),(5,20),0,.7,(0,255,255),2); L.append(r)
cv2.imwrite(X+out,np.vstack(L),[1,90])
