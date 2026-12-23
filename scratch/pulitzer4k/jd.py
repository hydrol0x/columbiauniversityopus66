# darkness of the horizontal joints: scan columns in a rectangle, local minima against the median of the stone around
from cr import *
def L(i): return ((i[...,::-1].astype(float)/255.)**2.2)@np.array([.21,.72,.07])
def joints(i,r,sm=3):
    x0,y0,x1,y1=r; v=[]; w=[]
    for x in range(x0,x1,12):
        p=L(i[y0:y1,x-sm:x+sm+1]).mean(1); n=len(p)
        for k in range(45,n-45):
            s=p[k-40:k+41]; m=np.median(np.r_[s[:22],s[-22:]])
            if p[k]==s.min() and p[k]<.72*m: v.append(p[k]/m); w.append(((s/m)<(1+p[k]/m)/2).sum())
    return len(v), np.round(np.percentile(v,[25,50,75]),2) if v else None, np.median(w) if w else None
def both(v,tag,rf,ro):
    f,s=v.split(':'); a=cv2.resize(film.film(f,s),(3840,2160)); b=cv2.imread(f'../pz4k_r/{tag}/{f}_{s}.jpg'); print(v,'film',*joints(a,rf),'| ours',*joints(b,ro))
