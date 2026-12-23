import cv2,numpy as np,sys
# crp.py OUT zoom cols  n:x:y:w:h ...
def cr(d,n,x,y,w,h,z):
    im=cv2.imread(d+'/n%06d.png'%n)[y:y+h,x:x+w]; im=cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC)
    for k in range(0,w,10): cv2.line(im,(k*z,0),(k*z,6 if k%50 else 14),(0,255,255),1); 
    for k in range(0,h,10): cv2.line(im,(0,k*z),(6 if k%50 else 14,k*z),(0,255,255),1)
    cv2.putText(im,f'{n} {x},{y}',(20,30),0,.6,(0,255,255),2); return im
if __name__=='__main__':
    d=sys.argv[1]; z=int(sys.argv[3]); c=int(sys.argv[4]); T=[cr(d,*map(int,a.split(':')),z) for a in sys.argv[5:]]; h=max(t.shape[0] for t in T); w=max(t.shape[1] for t in T); T=[cv2.copyMakeBorder(t,0,h-t.shape[0],0,w-t.shape[1],0) for t in T]
    while len(T)%c: T.append(T[0]*0)
    cv2.imwrite(sys.argv[2],np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]))
