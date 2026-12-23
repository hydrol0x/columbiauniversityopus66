# sheet.py OUT W COLS VARIANTS VIEW[@x0,y0,x1,y1] ... : for every view the film and the variants (comma list) side by side, W px wide each, rows of COLS views
import sys,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv[1:]; sys.argv=[sys.argv[0]]
import film as F
S='/tmp/claude-0/s/948675706019/scratchpad/glass2/'; o=a[0]; W=int(a[1]); C=int(a[2]); V=a[3].split(','); T=[]
for q in a[4:]:
    q,_,r=q.partition('@'); f,s=F.view(q); im=cv2.resize(F.film(f,s),(1920,1080),interpolation=cv2.INTER_AREA); x0,y0,x1,y1=map(int,r.split(',')) if r else (0,0,1920,1080); L=[(q+' film',im)]+[(v,cv2.imread(S+v+f'/{f}_{int(s):04d}.png')) for v in V]; c=[]
    for n,i in L:
        i=np.zeros((1080,1920,3),np.uint8) if i is None else i; i=cv2.resize(i[y0:y1,x0:x1],(W,int(W*(y1-y0)/(x1-x0))),interpolation=cv2.INTER_AREA); cv2.putText(i,n,(6,20),0,.6,(0,0,0),4); cv2.putText(i,n,(6,20),0,.6,(255,255,255),1); c+=[i]
    T.append(np.hstack(c))
R=[]
for k in range(0,len(T),C):
    r=T[k:k+C]; h=max(t.shape[0] for t in r); r=[np.vstack([t,np.zeros((h-t.shape[0],t.shape[1],3),np.uint8)]) for t in r]; r+=[np.zeros_like(r[0])]*(C-len(r)); w=[]
    for t in r: w+=[t,np.zeros((h,8,3),np.uint8)]
    R.append(np.hstack(w[:-1])); 
m=max(r.shape[1] for r in R); cv2.imwrite(o,np.vstack([np.hstack([r,np.zeros((r.shape[0],m-r.shape[1],3),np.uint8)]) for r in R]),[1,88])
