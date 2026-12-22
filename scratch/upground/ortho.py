# ortho.py OUTNAME x0 y0 x1 y1 ppm [secs a-b,...]: ground seen from above, joined from the film
# (uses video_match, runs on the rented machine)
from lib import *
def main(o,x0,y0,x1,y1,ppm,secs=None,far=14.):
    Z=gridz(); w,h=int((x1-x0)*ppm),int((y1-y0)*ppm); xs=x0+(np.arange(w)+.5)/ppm; ys=y1-(np.arange(h)+.5)/ppm; GX,GY=np.meshgrid(xs,ys); GZ=zat(GX,GY,Z)
    best=np.zeros((h,w),np.float32); out=np.zeros((h,w,3),np.uint8); src=np.zeros((h,w),np.int16)
    for s,c in sorted(P.items(),key=lambda t:int(t[0])):
        if secs and not any(a<=int(s)<=b for a,b in secs): continue
        if not(x0-far<c[0]<x1+far and y0-far<c[1]<y1+far): continue
        a0,a1=max(0,int((c[0]-far-x0)*ppm)),min(w,int((c[0]+far-x0)*ppm)); b0,b1=max(0,int((y1-c[1]-far)*ppm)),min(h,int((y1-c[1]+far)*ppm))
        if a1-a0<4 or b1-b0<4: continue
        gx,gy,gz=GX[b0:b1,a0:a1],GY[b0:b1,a0:a1],GZ[b0:b1,a0:a1]; F=v.basis(c[3],c[4],c[6]); d=np.stack([gx-c[0],gy-c[1],gz-c[2]],-1); q=d@F.T; v.W,v.H=3840,2160; f=v.focal(c[5]); zc=np.where(q[...,2]>.3,q[...,2],np.nan)
        U,V=q[...,0]/zc*f+1920,q[...,1]/zc*f+1080; r=np.linalg.norm(d,axis=-1); res=f/r*np.clip(-d[...,2]/r,0,1)
        ok=np.isfinite(U)&(U>8)&(U<3832)&(V>8)&(V<2152); res=np.where(ok,res,0).astype(np.float32); better=res>best[b0:b1,a0:a1]
        if better.sum()<50: continue
        i=und(img(s)); col=cv2.remap(i,np.nan_to_num(U,nan=-9).astype(np.float32),np.nan_to_num(V,nan=-9).astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
        out[b0:b1,a0:a1][better]=col[better]; best[b0:b1,a0:a1][better]=res[better]; src[b0:b1,a0:a1][better]=int(s)
    cv2.imwrite(o+'_raw.png',out); np.save(o+'_src.npy',src); grid(o+'.jpg',out.copy(),x0,y0,ppm,1 if ppm>=60 else 2 if ppm>30 else 5)
if __name__=='__main__':
    a=sys.argv; main(a[1],*map(float,a[2:7]),secs=[tuple(map(int,(q.split('-')*2)[:2])) for q in a[7].split(',')] if len(a)>7 else None)
