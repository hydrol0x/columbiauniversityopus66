import sys,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/law4k'); import film as F
o=sys.argv[1]; r=[]
for a in sys.argv[2:]:
    q,c=a.split('='); x,y,w,h=map(int,c.split(',')); f,s=F.view(q); i=F.film(f,s)[y:y+h,x:x+w]; i=cv2.resize(i,(960,int(h*960/w)),interpolation=cv2.INTER_CUBIC); cv2.putText(i,a,(8,24),0,.7,(0,255,255),2); r.append(i)
rows=[]
for k in range(0,len(r),2):
    p=r[k:k+2]; p=p if len(p)==2 else p+[p[0]*0]; h=max(i.shape[0] for i in p); rows.append(np.hstack([cv2.copyMakeBorder(i,0,h-i.shape[0],0,0,cv2.BORDER_CONSTANT) for i in p]))
cv2.imwrite(o,np.vstack(rows),[1,90])
