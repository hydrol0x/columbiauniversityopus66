# ort.py SEC side a0 a1 z0 z1 ppm out [frac second offset]: rectify frame on wall; a = y (W/E) or x (S/N)
import sys,json,cv2,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
PL={'W':('x',100.65),'E':('x',117.78),'S':('y',17.17),'N':('y',63.46),'WC':('x',100.09),'EC':('x',118.2)}
def ort(s,side,a0,a1,z0,z1,ppm,c,img=None,grid=1,plane=None):
    im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(float(s))//2+1)) if img is None else img; k=im.shape[1]/640
    ax,val=PL[side]; val=plane or val; w,h=int(abs(a1-a0)*ppm),int((z1-z0)*ppm); j,i=np.meshgrid(np.arange(w),np.arange(h)); U=a0+(j+.5)/ppm*np.sign(a1-a0); Z=z1-(i+.5)/ppm
    P=np.stack([np.full(U.shape,val),U,Z] if ax=='x' else [U,np.full(U.shape,val),Z],-1).reshape(-1,3)
    p,d=v.project(P,c,v.K1); p=p.reshape(h,w,2)*k-.5; r=cv2.remap(im,p[...,0].astype(np.float32),p[...,1].astype(np.float32),cv2.INTER_CUBIC); r[d.reshape(h,w)<.1]=0
    if grid:
        lo,hi=sorted((a0,a1))
        for g in np.arange(np.ceil(lo),hi): q=int(abs(g-a0)*ppm); cv2.line(r,(q,0),(q,h),(0,255,255) if g%5==0 else (0,140,140),1); cv2.putText(r,'%g'%g,(q+2,10),0,.35,(0,255,0),1)
        for g in np.arange(np.ceil(z0),z1): q=int((z1-g)*ppm); cv2.line(r,(0,q),(w,q),(0,255,255) if g%5==0 else (0,140,140),1); cv2.putText(r,'%g'%g,(2,q-2),0,.35,(0,255,0),1)
    return r
def pose(s): return json.load(open('poses.json'))[str(s)]
if __name__=='__main__': a=sys.argv; r=ort(a[1],a[2],*map(float,a[3:8]),pose(a[1])); r=(255*(r/255.)**.8).astype(np.uint8); cv2.imwrite(a[8],r)
