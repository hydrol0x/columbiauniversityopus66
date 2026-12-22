# facade square on: rect(out, sec, 'S', y, x0,x1,z0,z1, ppm) for walls facing south (seen from the south), 'E' for walls facing east at x
import sys,json,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/teachers/'; CAM=json.load(open(S+'cams2.json')); v.W,v.H=3840,2160; _c={}
def img(s):
    if s not in _c: _c[s]=cv2.imread(S+f'r{s}.jpg')
    return _c[s]
def rect(s,side,pl,a0,a1,z0,z1,ppm,grid=1,off=(0,0)):
    w,h=int((a1-a0)*ppm),int((z1-z0)*ppm); A,Z=np.meshgrid(a0+(np.arange(w)+.5)/ppm,z1-(np.arange(h)+.5)/ppm)
    P=np.stack([A,np.full_like(A,pl),Z],-1) if side in 'SN' else np.stack([np.full_like(A,pl),A,Z],-1); uv,d=v.project(P.reshape(-1,3),CAM[str(s)]); uv[d<1]=-9e3; m=(uv.reshape(h,w,2)-.5+np.array(off)).astype(np.float32)
    o=cv2.remap(img(s),m[...,0],m[...,1],cv2.INTER_CUBIC if ppm<60 else cv2.INTER_LANCZOS4)
    if side in 'NW' and side!='S': o=o[:,::-1]
    if grid:
        for g in np.arange(np.ceil(a0/grid)*grid,a1,grid): X=int((g-a0)*ppm); cv2.line(o,(X,0),(X,h),(0,255,255) if g%5==0 else (90,200,90),1); cv2.putText(o,'%g'%g,(X+2,12),0,.45,(255,255,255),2); cv2.putText(o,'%g'%g,(X+2,12),0,.45,(0,0,200),1)
        for g in np.arange(np.ceil(z0/grid)*grid,z1,grid): Yy=int((z1-g)*ppm); cv2.line(o,(0,Yy),(w,Yy),(0,255,255) if g%5==0 else (90,200,90),1); cv2.putText(o,'%g'%g,(2,Yy-2),0,.45,(255,255,255),2); cv2.putText(o,'%g'%g,(2,Yy-2),0,.45,(0,0,200),1)
    return o
if __name__=='__main__':
    a=sys.argv; o=rect(int(a[2]),a[3],*[float(q) for q in a[4:10]],grid=float(a[10]) if len(a)>10 else 1); cv2.imwrite(a[1],o,[1,92]); print(o.shape)
