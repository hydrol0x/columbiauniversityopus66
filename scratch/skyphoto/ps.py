# ps.py OUT cols width ids... : contact sheet of photographs (local only)
import sys,cv2,glob,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; out,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=[]; J=__import__('json').load(open(S+'ownphotos/list.json'))
for i in sys.argv[4:]:
    f=[S+'ownphotos/img/'+J[int(i)][1]]
    a=cv2.imread(f[0]); h=int(w*.75); k=min(w/a.shape[1],h/a.shape[0]); a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); b=np.zeros((h,w,3),np.uint8); b[:a.shape[0],:a.shape[1]]=a[:h,:w]; cv2.putText(b,i,(8,24),0,.8,(0,255,255),2); r.append(b)
while len(r)%c: r.append(np.zeros_like(r[0]))
cv2.imwrite(out,np.vstack([np.hstack(r[k:k+c]) for k in range(0,len(r),c)]),[1,88])
