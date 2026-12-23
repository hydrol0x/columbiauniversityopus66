import cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'
def lin(c): c=c.astype(np.float64)/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def film(s): return cv2.imread(S+f'full/{s:04d}.png')[:,:640]
def ours(s,F=S+'full/'): return cv2.imread(F+f'{s:04d}.png')[:,640:]
def norm(p):   # flatten slow light, linear, luminance about 1
    l=lin(p)[...,::-1]; Y=l@[.2126,.7152,.0722]; m=cv2.GaussianBlur(Y,(0,0),Y.shape[0]/3); return l/m[...,None],Y/m
def stats(p,course):      # p BGR crop, near frontal, course in pixels
    l,Y=norm(p); h,w=Y.shape; W=np.outer(np.hanning(h),np.hanning(w)); W/=W.sum(); y=(np.arange(h))[:,None]; best=max(((abs((Y*W*np.exp(-2j*np.pi*(y/c+np.arange(w)[None]*t))).sum())*2,c,t) for c in np.linspace(course*.88,course*1.12,49) for t in np.linspace(-.02,.02,21)))
    ph=np.exp(-2j*np.pi*y/best[1])*np.ones((1,w)); D=Y*ph; z=cv2.GaussianBlur(D.real,(0,0),sigmaX=course*.9,sigmaY=course*1.1)+1j*cv2.GaussianBlur(D.imag,(0,0),sigmaX=course*.9,sigmaY=course*1.1); loc=float(np.median(np.abs(z)*2))
    b=cv2.GaussianBlur(Y,(0,0),course*.30); bb=b-cv2.GaussianBlur(Y,(0,0),course*3); lb=cv2.GaussianBlur(l,(0,0),course*.30); rg=np.log(lb[...,0]/lb[...,1]); bg=np.log(lb[...,2]/lb[...,1]); m=int(course)
    q=np.percentile(Y,[2,10,25,50,75,90,98]); return dict(loc=round(loc,3),joint=round(float(best[0]),3),course=round(best[1],2),unit=round(float(bb[m:-m,m:-m].std()),3),rg=round(float(rg.mean()),2),rgsd=round(float(rg.std()),3),bg=round(float(bg.mean()),2),bgsd=round(float(bg.std()),3),pct=q.round(2))
if __name__=='__main__':
    for nm,s,(x0,x1,y0,y1),c in [('avery near',760,(585,638,60,280),9.1),('avery',756,(285,375,150,300),4.1),('avery low',756,(285,375,230,320),4.1)]:
        a,b=film(s),ours(s); print(nm,'film',stats(a[y0:y1,x0:x1],c)); print(nm,'ours',stats(cv2.GaussianBlur(b,(0,0),.8)[y0:y1,x0:x1],c*(.92 if s==760 else 1.08)))
        cv2.imwrite(f'c_{s}.png',np.hstack([cv2.resize(q[y0:y1,x0:x1],None,fx=5,fy=5,interpolation=cv2.INTER_CUBIC) for q in (a,b)]))
