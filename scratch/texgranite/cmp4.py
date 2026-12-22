from gl import *
import unwrap as U
from cmp2 import lin
m=campus(); m.tint=(196,182,180); m.stairs(45.3,-259.55,49.0,-254.7,38.02,40.23); m.tint=(255,)*3
a=[]
for s,(x0,y0,x1,y1) in ((168,(0,150,640,360)),(1662,(0,140,640,360)),(216,(180,220,640,360))):
    f=U.frame(s); c,h=render(m,U.K[str(s)]); F=lin(f[...,::-1]/255.)[y0:y1,x0:x1]; G=c[y0:y1,x0:x1]; w=h[y0:y1,x0:x1]>.99; L=np.array([.3,.59,.11]); k=np.median(F[w]@L)/np.median(G[w]@L); g=show(c,k); a.append(np.hstack([f[y0:y1,x0:x1],g[y0:y1,x0:x1]])[:, :]); r=np.median(F[w],0); q=np.median(G[w],0); print(s,round(k,2),(r/q/(r@L)*(q@L)).round(2)); a[-1]=cv2.resize(a[-1],(1600,int(a[-1].shape[0]*1600/a[-1].shape[1])),interpolation=cv2.INTER_CUBIC)
cv2.imwrite('v1.jpg',np.vstack(a))
