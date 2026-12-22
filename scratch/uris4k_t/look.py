# look.py OUT W view x y z [view x y z]... : crops around predicted positions, cross at the prediction
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/uris4k_t'); from ob import *
o,W=sys.argv[1],int(sys.argv[2]); a=sys.argv[3:]; q=[]
for k in range(0,len(a),4):
    v0=a[k]; P=[float(t) for t in a[k+1:k+4]]; uv,z=proj([P],cam(v0)); u,w=uv[0]; i=img(v0); p=cv2.copyMakeBorder(i,W,W,W,W,cv2.BORDER_CONSTANT); x,y=int(u)+W,int(w)+W
    if z[0]<0 or not(W//2<x<3840+W*3//2 and W//2<y<2160+W*3//2): c=np.zeros((W,W,3),np.uint8); x0=y0=0
    else: x0,y0=x-W//2,y-W//2; c=p[y0:y0+W,x0:x0+W].copy(); cv2.drawMarker(c,(W//2,W//2),(0,0,255),cv2.MARKER_CROSS,30,1)
    x0-=W; y0-=W; t=max(1,round(460/W)); c=cv2.resize(c,None,fx=t,fy=t,interpolation=cv2.INTER_CUBIC)
    for g in range(-x0%50,W,50): cv2.line(c,(g*t,0),(g*t,8),(0,255,0),1); cv2.putText(c,str(x0+g),(g*t+2,20),0,.4,(0,200,0),1)
    for g in range(-y0%50,W,50): cv2.line(c,(0,g*t),(8,g*t),(0,255,0),1); cv2.putText(c,str(y0+g),(10,g*t+4),0,.4,(0,200,0),1)
    cv2.putText(c,v0+' '+','.join(a[k+1:k+4]),(4,c.shape[0]-6),0,.5,(0,255,255),1); q.append(c)
n=4
while len(q)%n: q.append(q[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(q[k:k+n]) for k in range(0,len(q),n)]),[1,92])
