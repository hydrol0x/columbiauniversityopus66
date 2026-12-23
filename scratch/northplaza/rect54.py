# ground of the owner's second photo from above: rect54.py OUT x0 y0 x1 y1 px [z]
import sys; A=sys.argv[1:]
exec(open('/tmp/claude-0/s/948675706019/scratchpad/northplaza/fit54.py').read().split("best=None")[0])
import cv2
c=np.array([-45.49,121.81,48.42,98.97,4.09,.65]); 
s0=least_squares(lambda c:np.concatenate([cam(c,P[:2]+(P[2]-(.06 if P[2]<47.2 else 0),))-q for P,q in pts]),c,loss='soft_l1',f_scale=6).x
L=json.load(open(S+'ownphotos/list.json')) if 'S' in globals() else json.load(open('/tmp/claude-0/s/948675706019/scratchpad/ownphotos/list.json')); im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/ownphotos/img/'+L[54][1])
x0,y0,x1,y1,s=map(float,A[1:6]); z=float(A[6]) if len(A)>6 else 46.99; X,Y=np.meshgrid(np.arange(x0,x1,1/s),np.arange(y1,y0,-1/s)); p=cam(s0,np.stack([X,Y,np.full_like(X,z)],-1)).astype(np.float32); r=cv2.remap(im,p[...,0],p[...,1],cv2.INTER_CUBIC)
for g in np.arange(np.ceil(y0*2)/2,y1,.5): b=int((y1-g)*s); cv2.line(r,(0,b),(10,b),(0,255,255),2); cv2.putText(r,f'{g:g}',(12,b+4),0,.45,(0,255,255),1)
for g in np.arange(np.ceil(x0),x1): a=int((g-x0)*s); cv2.line(r,(a,0),(a,8),(0,255,255),2); cv2.putText(r,f'{g:g}',(a+2,20),0,.45,(0,255,255),1)
cv2.imwrite(A[0],r); np.save('r54.npy',r)
