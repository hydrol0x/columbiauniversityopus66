import sys; sys.path.insert(0,'.')
import cmp,numpy as np
s,x0,y0,x1,y1=sys.argv[1],*map(int,sys.argv[2:6]); a,c=cmp.render(s); H,W=a.shape[:2]; R=cmp.basis(c[3],c[4],c[6]); f=H/2/np.tan(np.radians(c[5])/2)
m=(a[...,8]>=999)&(a[...,0]<1e8); ys,xs=np.nonzero(m[y0:y1,x0:x1]); 
for i in np.linspace(0,len(xs)-1,min(len(xs),8)).astype(int):
    x,y=xs[i]+x0,ys[i]+y0; d=R.T@np.array([(x+.5-W/2)/f,(y+.5-H/2)/f,1]); print((x,y),(np.array(c[:3])+d*a[y,x,0]).round(2),a[y,x,1:9].round(2))
