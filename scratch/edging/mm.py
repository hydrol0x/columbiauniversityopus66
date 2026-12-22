# mm.py OUT TAG W H SEC:U:V ... : film | ours, W x H cut-outs of the tour, stacked
import sys,cv2,numpy as np,subprocess
S='/tmp/claude-0/s/948675706019/scratchpad/'; src=open(S+'film.py').read(); exec(src.split("\ndef main(")[0])
o,t,w,h=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); R_=[]
for q in sys.argv[5:]:
    f='tour'; a=q.split(':'); 
    if not a[0].isdigit(): f=a.pop(0)
    s,U,V=a; U,V=int(U),int(V); x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),2160-h); r=[film(f,s)[y:y+h,x:x+w],cv2.imread(f'{S}edging/r/{t}_{f}_{s}.jpg')[y:y+h,x:x+w]]; k=840/w
    r=[cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) for i in r]; cv2.putText(r[0],s,(8,30),0,1,(0,255,255),2); R_.append(np.hstack([r[0],np.zeros((r[0].shape[0],5,3),np.uint8),r[1]]))
cv2.imwrite(S+'edging/'+o,np.vstack(R_),[1,92])
