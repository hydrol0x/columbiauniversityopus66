# ort.py SEC side(W/E/N/S) u0 u1 z0 z1 ppm out [plane offset]: rectify a sharpened still on a wall. u runs left to right as seen from outside, measured from the wall's middle; prints a 1 m grid
import sys,json,cv2,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
def cam(s):
    b=json.load(open('ba.json'))['C']; 
    if s in b: c=b[s]; return [*c[:5],55.5,c[5]]
    return json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json'))[s]
def ort(s,side,u0,u1,z0,z1,ppm,off=0.08,gam=.85,grid=1,c=None):
    im=cv2.imread('sr/%s.png'%s); k=im.shape[1]/640; c=c or cam(s); w,h=int((u1-u0)*ppm),int((z1-z0)*ppm); j,i=np.meshgrid(np.arange(w),np.arange(h)); U=u0+(j+.5)/ppm; Z=z1-(i+.5)/ppm
    if side=='W': X=np.full(U.shape,100.05-off); Y=-39.75-U
    if side=='E': X=np.full(U.shape,117.65+off); Y=-39.75+U
    if side=='N': Y=np.full(U.shape,-17.5+off); X=108.85-U
    if side=='S': Y=np.full(U.shape,-61.95-off); X=108.85+U
    p,d=v.project(np.stack([X,Y,Z],-1).reshape(-1,3),c,v.K1); p=p.reshape(h,w,2)*k-.5; r=cv2.remap(im,p[...,0].astype(np.float32),p[...,1].astype(np.float32),cv2.INTER_CUBIC); r[d.reshape(h,w)<.1]=0; r=(255*(r/255.)**gam).astype(np.uint8)
    for g in np.arange(np.ceil(u0/grid),np.ceil(u1/grid)): a=int((g*grid-u0)*ppm); cv2.line(r,(a,0),(a,h),(0,255,255) if g%5==0 else (0,140,140),1); cv2.putText(r,'%g'%(g*grid),(a+2,10),0,.4,(0,255,0),1)
    for g in np.arange(np.ceil(z0/grid),np.ceil(z1/grid)): a=int((z1-g*grid)*ppm); cv2.line(r,(0,a),(w,a),(0,255,255) if g%5==0 else (0,140,140),1); cv2.putText(r,'%g'%(g*grid),(2,a-2),0,.4,(0,255,0),1)
    return r
if __name__=='__main__': a=sys.argv; cv2.imwrite(a[8],ort(a[1],a[2],*map(float,a[3:8]),float(a[9]) if len(a)>9 else .08))
