# rect.py OUT FACE sec a0 a1 z0 z1 ppm [depth] : elevation seen from outside. N: t from +a0(east,left) ... uses x; W/E: y. Lines every metre.
import sys,json,cv2,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad'
B=json.load(open(S+'/kent/ba.json'))['C']
def cam(s): c=B[s]; return [c[0],c[1],c[2],c[3],c[4],v.FOV,c[5]]
def rect(face,sec,a0,a1,z0,z1,ppm,dp=0.,grid=True,c=None):
    img=cv2.imread(f'{S}/all/f_{int(sec)//2+1:04d}.jpg'); w=int(abs(a1-a0)*ppm); h=int((z1-z0)*ppm); A=a0+(np.arange(w)+.5)/ppm*np.sign(a1-a0); Zs=z1-(np.arange(h)+.5)/ppm; A,Zs=np.meshgrid(A,Zs)
    X={'N':(A,np.full_like(A,-72.1-dp)),'S':(A,np.full_like(A,-88.85+dp)),'W':(np.full_like(A,55.1+dp),A),'E':(np.full_like(A,117.7-dp),A)}[face]
    P=np.stack([X[0],X[1],Zs],-1).reshape(-1,3); uv,z=v.project(P,c or cam(sec),v.K1); uv=uv.reshape(h,w,2).astype(np.float32); o=cv2.remap(img,uv[...,0]-.5,uv[...,1]-.5,cv2.INTER_CUBIC,borderValue=(40,40,40)); o[(z<.5).reshape(h,w)]=40
    if o.mean()<90: o=np.clip(o.astype(float)*1.35,0,255).astype(np.uint8)
    if grid:
        for k in range(int(np.ceil(min(a0,a1))),int(max(a0,a1))+1):
            x=int((k-a0)*np.sign(a1-a0)*ppm); cv2.line(o,(x,0),(x,8 if k%5 else 16),(0,255,255),1); cv2.putText(o,str(k),(x+2,20),0,.4,(0,255,255),1)
        for k in range(int(np.ceil(z0)),int(z1)+1):
            y=int((z1-k)*ppm); cv2.line(o,(0,y),(w if k%5==0 else 10,y),(0,255,255),1); cv2.putText(o,str(k),(2,y-2),0,.4,(0,255,255),1)
    return o
if __name__=='__main__':
    a=sys.argv; cv2.imwrite(a[1],rect(a[2],a[3],*[float(q) for q in a[4:8]],float(a[8]),float(a[9]) if len(a)>9 else 0))
