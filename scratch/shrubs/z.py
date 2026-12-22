import cv2,sys,numpy as np
# z.py OUT W  sec:x0,y0,x1,y1 ...   crops enlarged to width W, two per row
out=sys.argv[1]; W=int(sys.argv[2]); S=[]
for a in sys.argv[3:]:
    s,b=a.split(':'); x0,y0,x1,y1=map(int,b.split(',')); i=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1))[y0:y1,x0:x1]; k=W/(x1-x0); i=cv2.resize(i,(W,int((y1-y0)*k)),interpolation=cv2.INTER_CUBIC); S.append(cv2.putText(i.copy(),s,(5,24),0,.8,(0,0,255),2))
rows=[]
for k in range(0,len(S),2):
    r=S[k:k+2]; h=max(q.shape[0] for q in r); r=[np.pad(q,((0,h-q.shape[0]),(0,0),(0,0))) for q in r]
    if len(r)<2: r.append(r[0]*0)
    rows.append(np.hstack(r))
cv2.imwrite(out,np.vstack(rows))
