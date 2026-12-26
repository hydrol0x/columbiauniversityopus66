from skin import *
R=[]
for n in "t10 t18 t19 t21 t13".split():
    s=get(n); u=s.p[:468,:2]; c0=(u.min(0)+u.max(0))/2; r=(u.max(0)-u.min(0)).max()*.7; x0,y0=np.maximum(0,(c0-r).astype(int)); x1,y1=(c0+r).astype(int); f=lambda a:cv2.resize(a[y0:y1,x0:x1],(500,500),interpolation=cv2.INTER_AREA); g3=lambda m:cv2.cvtColor((np.clip(m,0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR); R.append(np.vstack([f(s.im[...,::-1].copy()),f(g3(s.mask[...,5])),f(g3(s.mask[...,1])),f(g3(s.mask[...,3]))]))
cv2.imwrite(L+'v2.jpg',np.hstack(R))
