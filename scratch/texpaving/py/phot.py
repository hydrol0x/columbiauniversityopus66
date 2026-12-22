import cv2,numpy as np,sys
X='/tmp/claude-0/s/948675706019/scratchpad/texpaving/'
p=cv2.imread(X+'ph/r1.png')[200:760,:860]; mm=.2065/247*1000
o=cv2.imread(sys.argv[1]); 
def rs(o,T): k=T*1000/o.shape[0]/mm; return np.tile(cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),(2,2,1))
O=cv2.GaussianBlur(rs(o,1.16814),(0,0),1.6/mm)
L=lambda x:np.log(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32)/255+.02)
def bands(x): l=L(x); return np.round([(cv2.GaussianBlur(l,(0,0),s/mm)-cv2.GaussianBlur(l,(0,0),s*2.2/mm))[60:-60,60:-60].std() for s in (3,7,15,30,70)],4)
def dark(x): l=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY); f=x.reshape(-1,3).astype(float); q=l.ravel()<np.percentile(l,4); m=np.median(f,0); d=np.median(f[q],0)/m; return d[::-1].round(2)
a,b=bands(p),bands(O); print('photo',a,'ours',b,'ratio',(b/a).round(2),'darkest 4% rgb rel. photo',dark(p),'ours',dark(O))
g=lambda x:np.clip(x*(150/x.mean((0,1))),0,255).astype(np.uint8); cv2.imwrite(X+'c1.jpg',np.hstack([g(p)[:560,:860],g(O)[:560,:1000]]),[1,92])
