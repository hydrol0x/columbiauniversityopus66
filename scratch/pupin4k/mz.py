# mz.py OUT KEY W K U V U V ...: several zooms in one picture, with full-frame pixel ticks
import sys; sys.argv0=sys.argv; from cam import *
a=sys.argv; i=img(a[2]); w=int(a[3]); K=float(a[4]); P=np.array(a[5:],int).reshape(-1,2); T=[cut(i,u,v,w,K,w*3//4) for u,v in P]; n=2 if len(T)>1 else 1
while len(T)%n: T.append(T[0]*0)
cv2.imwrite(a[1],np.vstack([np.hstack([np.hstack([t,np.zeros((t.shape[0],8,3),np.uint8)]) for t in T[k:k+n]]) for k in range(0,len(T),n)]))
