"""ortho.py OUT.jpg VIEW FACE C A0 A1 Z0 Z1 MM [ours]   wall plane straightened in world metres. FACE S/N (plane y=C, A is x) E/W (plane x=C, A is y) G (ground z=C, A x, Z y). grid every metre, ticks .1"""
# runs on the graphics machine: uses video_match / morningside
import sys; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path.insert(0,S)
import film, cv2, numpy as np
import sys as _s; _s.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/pz4k_tools'); import pzfix
v=film.v
def ortho(img,c,face,C,a0,a1,z0,z1,mm):
    w=int((a1-a0)*1000/mm); h=int((z1-z0)*1000/mm); a=(np.arange(w)+.5)*mm/1000+a0; a=a if face in 'SEG' else a[::-1]; z=z1-(np.arange(h)+.5)*mm/1000
    A,Z=np.meshgrid(a,z); K=np.full_like(A,C); X=np.stack({'S':(A,K,Z),'N':(A,K,Z),'E':(K,A,Z),'W':(K,A,Z),'G':(A,Z,K)}[face],-1).reshape(-1,3)
    uv,d=v.project(X,c); m=(uv.reshape(h,w,2)-.5).astype(np.float32); m[(d.reshape(h,w)<.1)]=-9; return cv2.remap(img,m[...,0],m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
def grid(o,face,a0,a1,z0,z1,mm,f=1.):
    h,w=o.shape[:2]; px=lambda a:(a-a0 if face in 'SEG' else a1-a)*1000/mm
    s=1 if (a1-a0)>3 else .5 if (a1-a0)>1.2 else .1
    for a in np.arange(np.ceil(a0/s)*s,a1,s): x=int(px(a)); cv2.line(o,(x,0),(x,12),(0,255,255),2); cv2.putText(o,f'{a:g}' if s==1 else f'{a:.2f}',(x+2,24),0,.5,(0,0,0),3); cv2.putText(o,f'{a:g}' if s==1 else f'{a:.2f}',(x+2,24),0,.5,(0,255,255),1)
    s=.5 if (z1-z0)>3 else .1
    for z in np.arange(np.ceil(z0/s)*s,z1,s): y=int((z1-z)*1000/mm); cv2.line(o,(0,y),(14,y),(0,255,255),2); cv2.line(o,(w-14,y),(w,y),(0,255,255),2); cv2.putText(o,f'{z:.1f}',(16,y+5),0,.5,(0,0,0),3); cv2.putText(o,f'{z:.1f}',(16,y+5),0,.5,(0,255,255),1)
    return o
if __name__=='__main__':
    a=sys.argv[1:]; out,q,face=a[:3]; C,a0,a1,z0,z1,mm=map(float,a[3:9]); f,s=film.view(q); c=film.cam(f,s); r=[grid(ortho(film.film(f,s),c,face,C,a0,a1,z0,z1,mm),face,a0,a1,z0,z1,mm)]
    if len(a)>9: r.append(grid(ortho(film.shot(f,s,3840,2160).rgb,c,face,C,a0,a1,z0,z1,mm),face,a0,a1,z0,z1,mm))
    cv2.imwrite(out,np.hstack(r) if r[0].shape[1]<950 else np.vstack(r),[1,93]); print(out,r[0].shape)
