# duo.py OUT X0 Y0 X1 Y1 Z PXM GRID SEC...: film plan beside our plan
import sys,cv2,numpy as np; from plan import warp
a=sys.argv; x0,y0,x1,y1,z,k,g=map(float,a[2:9]); R=[]
for s in a[9:]:
    r=[]; tg=['film','b']
    if ':' in s: s,t=s.split(':'); tg=['film']+t.split(',')
    for t in tg:
        o=warp(s,x0,y0,x1,y1,z,k,t,40); cv2.putText(o,s+' '+t,(6,18),0,.6,(0,255,255),2)
        for x in np.arange(np.ceil(x0/g)*g,x1,g): u=int((x-x0)*k); cv2.line(o,(u,0),(u,8),(0,255,255),1); cv2.putText(o,f'{x:g}',(u+2,o.shape[0]-4),0,.4,(0,255,255),1)
        for y in np.arange(np.ceil(y0/g)*g,y1,g): w=int((y1-y)*k); cv2.line(o,(0,w),(8,w),(0,255,255),1); cv2.putText(o,f'{y:g}',(10,w+4),0,.4,(0,255,255),1)
        r+=[o,np.full((o.shape[0],4,3),255,'u1')]
    R+=[np.hstack(r),np.full((4,sum(q.shape[1] for q in r),3),255,'u1')]
cv2.imwrite(a[1],np.vstack(R),[1,90]); print(np.vstack(R).shape)
