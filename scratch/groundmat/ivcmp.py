import cv2,numpy as np,sys
P='/tmp/claude-0/s/948675706019/scratchpad/'; G=P+'groundmat/'; n=sys.argv[1]
f=lambda s:cv2.resize(cv2.imread(P+f'all/f_{s//2+1:04d}.jpg'),(960,540),interpolation=cv2.INTER_CUBIC)
def crop(im,x,ytop,ybot):
    k=360/(ybot-ytop); h=1.15*(ybot-ytop); W=960/k; y0=int(ytop-.05*(ybot-ytop)); x0=int(max(0,min(x-W/2,960-W))); q=im[y0:min(540,int(y0+h)),x0:int(x0+W)]; return cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
R=cv2.imread(G+n+'/s42.jpg'); a=crop(f(42),797,386,503); b=crop(R,440,409,489); b2=crop(cv2.GaussianBlur(R,(0,0),1.3),440,409,489); w=min(x.shape[1] for x in (a,b,b2)); cv2.imwrite(G+'c25.jpg',np.vstack([a[:,:w],b[:,:w],cv2.resize(cv2.imread(G+n+'/s40.jpg')[330:540,:],(w,int(210*w/960)))]))
def scale(im):
    y=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(float); y-=cv2.GaussianBlur(y,(0,0),60); r=[(y[:,d:]*y[:,:-d]).mean()/(y*y).mean() for d in range(1,120)]; i=next(i for i,c in enumerate(r) if c<.5); return (i+1)*45/360
print('grain cm: film',scale(a[200:380,520:900]),'render',scale(b2[120:380,520:900]))
lin=lambda s:np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
def m(n,im,b):
    x0,y0,x1,y1=b; q=im[y0:y1,x0:x1].astype(np.float32); y=cv2.GaussianBlur(q@np.array([.11,.59,.3],np.float32),(0,0),1.5); q=q.reshape(-1,3)[:,::-1]/255.; l=lin(q).mean(0); print(f'{n:14s}',(q.mean(0)*255).round(),'lin',l.round(3),'R/G %.2f B/G %.2f'%(l[0]/l[1],l[2]/l[1]),'contrast %.2f'%(y.std()/y.mean()))
r=cv2.imread(G+n+'/s40.jpg')
for b in ((480,440,700,520),(130,430,260,500)): m('R40 %d,%d'%b[:2],r,b)
for b in ((480,440,700,500),(260,350,330,385),(500,500,660,530),(760,440,930,520)): m('R42 %d,%d'%b[:2],R,b)
