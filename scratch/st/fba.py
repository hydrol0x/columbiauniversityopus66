import cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'
a=cv2.imread(S+'edge/g3/a.jpg'); film,before=a[:760],a[760:1520]
F=cv2.imread(S+'refvid/tour/f_0128.jpg'); G=cv2.resize(F,(1920,1080),interpolation=cv2.INTER_AREA); best=(-1,)
for w in range(400,1600,10):
    hh=w//2
    if hh>1078: break
    r=cv2.matchTemplate(G,cv2.resize(film,(w,hh),interpolation=cv2.INTER_AREA),cv2.TM_CCOEFF_NORMED); _,m,_,p=cv2.minMaxLoc(r)
    if m>best[0]: best=(m,w,hh,p)
print(best); _,w,hh,(x,y)=best
P=cv2.imread(S+'st/P_254.jpg'); aft=cv2.resize(P[y:y+hh,1920+x:1920+x+w],(1520,760),interpolation=cv2.INTER_CUBIC)
o=[]
for t,n in ((film,'film 254'),(before,'before (c5c22c2)'),(aft,'after')):
    t=t.copy(); cv2.putText(t,n,(12,40),0,1.1,(0,255,255),2,cv2.LINE_AA); o.append(t)
Q=cv2.imread(S+'st/P_240.jpg'); q=np.hstack([Q[520:1080,300:1430],Q[520:1080,2220:3350]]); q=cv2.resize(q,(1520,int(560*1520/2260))); cv2.putText(q,'film 240 | after',(12,34),0,.9,(0,255,255),2,cv2.LINE_AA)
cv2.imwrite(S+'statues/final_alma_pedestal.jpg',np.vstack(o+[q]),[1,90])
