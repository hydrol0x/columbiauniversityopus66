from orth import *
import numpy as np
for sec,x0,x1 in ((380,10.9,13.4),(380,16.9,19.3),(380,-13,-11),(372,-13,-11),(372,-18.8,-17.0)):
    ortho(sec,'t.png',(0,69.5),(1,0),x0,x1,48.9,62,60,lines=False,gam=1.); g=cv2.cvtColor(cv2.imread('t.png'),6).astype(float); p=g.mean(1); b=cv2.GaussianBlur(p[:,None],(1,0),sigmaX=1,sigmaY=20)[:,0] if False else np.convolve(np.pad(p,30,'edge'),np.ones(61)/61,'valid'); d=p-b; z=62-(np.arange(len(p))+.5)/60
    k=[i for i in range(3,len(d)-3) if d[i]==d[i-3:i+4].min() and d[i]<-.35]; print(sec,x0,[(round(z[i],2),round(d[i],1)) for i in k])
